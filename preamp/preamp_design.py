#!/usr/bin/env python3
"""Size the low-frequency shelf preamp (preamp/README.md) against OUR measurements.

Nothing here is a datasheet exercise. The three inputs are all from the archive:

  * the ADC chain's own floor  -- the shorted-input day, 2026-09-24 (jday 267)
  * the in-service total floor -- the day before, geophone attached (jday 266)
  * the biggest signals we have actually recorded -- every local day-file, run
    through the candidate preamp's transfer function to see what it would clip

The ground's own noise CANNOT be had from (in-service - shorted): below ~1.5 Hz the
shorted night is as loud as the live one, so all that difference says is "the ground
is somewhere under the electronics". Instead it comes from three Raspberry Shakes
within ~10 km on the same night (AM network, fetched once into analysis/data/shakes/),
each converted to ground velocity through its own published response and back to
volts at OUR terminals through station/SS.OAKM1.xml. A Shake's own electronics put a
floor under its estimate, so this is an upper bound on the ground, and the predicted
improvement is a lower bound. Sites differ a lot above ~2 Hz (cultural noise); below
it they agree to ~2x, which is the band this preamp is for.

Topology (see the doc): the front half of a three-op-amp in-amp. Each half is a
non-inverting stage; one Rg spans the two inverting inputs; each feedback leg is
Rf || Cf. Differential gain

    G(s) = 1 + 2 Zf / Rg,   Zf = Rf / (1 + s Rf Cf)

so G = 1 + 2Rf/Rg at DC, falls as 1/f above fp = 1/(2 pi Rf Cf), and settles at
exactly 1 at high frequency. Common-mode gain is 1 whatever the parts do, so the
two halves need not be matched for CMRR -- only for gain.

ASSUMPTION THE HEADROOM SIM RESTS ON: the ~2.9 mV DC offset seen only with the
geophone attached is the ADS1256's unbuffered input current flowing in the 375 ohm
coil (the shorting box is 0 ohm, and it reads ~0.19 mV). A preamp with pA input
current would remove it, so the sim de-means each day before applying the gain.
The bench test in the doc checks this with a 390 ohm dummy before anything is built.

The headroom sim is CONSERVATIVE below ~2 Hz: the recorded counts there are mostly
the ADC's own noise, which a real preamp would not amplify, but the sim does.

    direnv exec . python preamp/preamp_design.py --plot       # the chosen design
    direnv exec . python preamp/preamp_design.py --grid --no-headroom
    direnv exec . python preamp/preamp_design.py --rf 28e3 --cf 4.7e-6   # try parts

Defaults are the BOM's parts: OPA2388, Rg 4.02k, Rf 38.3k, Cf 4.7 uF.
"""
import argparse
import glob
import os
import sys

import numpy as np
import obspy
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "analysis", "data")
OUT_PNG = os.path.join(HERE, "design.png")

V_PER_COUNT = 2.5 * 2 / (64 * (2 ** 23 - 1))   # 9.31 nV at PGA 64, Vref 2.5 V
FS_COUNTS = 2 ** 23 - 1
KT4 = 4 * 1.380649e-23 * 300.0                 # 4kT at a warm garage, V^2/(Hz ohm)
SHORTED_DAY, LIVE_DAY = 267, 266
SHAKES = ("R6F04", "R0121", "R5E7C")            # nearest first; R5E7C is a noisy house
SHAKE_FILE = os.path.join(DATA, "shakes", "AM.{sta}.EHZ.20260923T0600-night.mseed")
SHAKE_XML = os.path.join(DATA, "shakes", "AM.{sta}.night.xml")
OUR_XML = os.path.join(ROOT, "station", "SS.OAKM1.xml")
QUIET = (6, 13)                                # UTC hours: 23:00-06:00 PDT
CAL_STEP_V = 2.5 / 249e3 * 375                 # injector: 10 uA held across the coil
BANDS = {"surface 0.03-0.1": (0.03, 0.1), "P 0.5-1.6": (0.5, 1.6),
         "1-3": (1.0, 3.0), "3-7": (3.0, 7.0), "8-15": (8.0, 15.0)}
NOTCH = (0.98, 1.10)


def day_file(jd):
    hits = glob.glob(os.path.join(DATA, f"SS.OAKM1.00.EHZ.D.2026.{jd:03d}.mseed"))
    return hits[0] if hits else None


def load(jd):
    st = obspy.read(day_file(jd))
    st.merge(method=1, fill_value="interpolate")
    return st[0]


def quiet_psd(jd, nseg_s=200):
    """Median-Welch PSD (V^2/Hz) over the quiet night hours of one day."""
    tr = load(jd)
    t0 = tr.stats.starttime
    day0 = obspy.UTCDateTime(t0.year, t0.month, t0.day)
    x = tr.slice(day0 + QUIET[0] * 3600, day0 + QUIET[1] * 3600)
    x.detrend("linear")
    fs = x.stats.sampling_rate
    f, p = signal.welch(x.data.astype(float) * V_PER_COUNT, fs=fs,
                        nperseg=int(nseg_s * fs), average="median")
    return f[1:], p[1:]


def shake_grounds(f):
    """Each Shake's quiet-night ground noise, as V^2/Hz at our geophone terminals."""
    from obspy import read_inventory
    ours = read_inventory(OUR_XML).get_response("SS.OAKM1.00.EHZ",
                                                 obspy.UTCDateTime(2026, 9, 23))
    h_ours = np.abs(ours.get_evalresp_response_for_frequencies(f, output="VEL")) * V_PER_COUNT
    out = {}
    for sta in SHAKES:
        if not os.path.exists(SHAKE_FILE.format(sta=sta)):
            print(f"   (no cached night for {sta}; skipped)")
            continue
        st = obspy.read(SHAKE_FILE.format(sta=sta))
        st.merge(method=1, fill_value="interpolate")
        tr = st[0]
        tr.detrend("linear")
        fs = tr.stats.sampling_rate
        ff, p = signal.welch(tr.data.astype(float), fs=fs, nperseg=int(200 * fs),
                             average="median")
        resp = read_inventory(SHAKE_XML.format(sta=sta)).get_response(
            tr.id, tr.stats.starttime)
        h = np.abs(resp.get_evalresp_response_for_frequencies(ff[1:], output="VEL"))
        out[sta] = np.interp(f, ff[1:], p[1:] / h ** 2) * h_ours ** 2
    return out


def gain(f, rg, rf, cf):
    zf = rf / (1 + 2j * np.pi * f * rf * cf)
    return 1 + 2 * zf / rg


def preamp_noise(f, rg, rf, cf, en, i_n, r_src=375.0):
    """Input-referred differential noise PSD of the stage itself, V^2/Hz."""
    g = gain(f, rg, rf, cf)
    zf = rf / (1 + 2j * np.pi * f * rf * cf)
    amps = 2 * en ** 2                                   # two op-amps, uncorrelated
    r_g = KT4 * rg
    r_f = 2 * (KT4 / rf) * np.abs(zf) ** 2 / np.abs(g) ** 2
    cur = 2 * (i_n * r_src / 2) ** 2                     # each input sees ~half the coil
    return amps + r_g + r_f + cur


def band_rms(f, p, lo, hi, notch=None):
    sel = (f >= lo) & (f < hi)
    if notch:
        sel &= ~((f >= notch[0]) & (f <= notch[1]))
    return float(np.sqrt(np.trapezoid(p[sel], f[sel])))


def design(gdc, fp, rg):
    rf = (gdc - 1) * rg / 2
    cf = 1 / (2 * np.pi * rf * fp)
    return rf, cf


def from_parts(rg, rf, cf):
    """(gdc, fp) for real part values."""
    return 1 + 2 * rf / rg, 1 / (2 * np.pi * rf * cf)


def iir(gdc, fp, rg, fs=100.0):
    """Bilinear digital twin of G(s), for running day-files through the preamp."""
    rf, cf = design(gdc, fp, rg)
    # G(s) = (s + wz) / (s + wp)  with wp = 1/(Rf Cf), wz = wp * gdc
    wp = 1 / (rf * cf)
    wz = wp * gdc
    b, a = signal.bilinear([1, wz], [1, wp], fs=fs)
    return b, a


def headroom(days, gdc, fp, rg):
    """Worst |output| as a fraction of full scale over the given day-files."""
    b, a = iir(gdc, fp, rg)
    worst = []
    for jd in days:
        tr = load(jd)
        x = tr.data.astype(float)
        clipped = np.abs(x) > 0.95 * FS_COUNTS          # glitches, + 1 s either side
        if clipped.any():
            clipped = np.convolve(clipped, np.ones(201), "same") > 0
        x = x - np.median(x)
        y = signal.lfilter(b, a, x)
        y[clipped] = 0
        worst.append((float(np.max(np.abs(y))) / FS_COUNTS,
                      float(np.max(np.abs(x[~clipped]))) / FS_COUNTS, jd))
    return worst


def available_days():
    out = []
    for p in sorted(glob.glob(os.path.join(DATA, "SS.OAKM1.00.EHZ.D.2026.*.mseed"))):
        jd = int(p.rsplit(".", 2)[-2])
        # the shorting box (267, and 268 to 05:21Z): anything recorded then was made
        # INSIDE the ADC chain, which a preamp would not amplify -- 268 04:07Z reads
        # 109% at x30 in the sim and is exactly that
        if jd not in (SHORTED_DAY, SHORTED_DAY + 1):
            out.append(jd)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rg", type=float, default=4.02e3, help="gain resistor, ohm")
    ap.add_argument("--rf", type=float, default=38.3e3, help="feedback R (each half)")
    ap.add_argument("--cf", type=float, default=4.7e-6, help="feedback C (each half), F")
    ap.add_argument("--gdc", type=float, help="instead of --rf/--cf: gain at DC ...")
    ap.add_argument("--fp", type=float, help="... and shelf pole, Hz")
    ap.add_argument("--en", type=float, default=7.0e-9,
                    help="op-amp noise, V/rtHz each (OPA2388: 7.0)")
    ap.add_argument("--in", dest="i_n", type=float, default=0.1e-12,
                    help="op-amp current noise, A/rtHz (OPA2388: 0.1 pA)")
    ap.add_argument("--grid", action="store_true", help="also sweep gdc x fp")
    ap.add_argument("--no-headroom", action="store_true",
                    help="skip the day-file sim (it reads every local day)")
    ap.add_argument("--plot", action="store_true", help=f"write {OUT_PNG}")
    a = ap.parse_args()
    if (a.gdc is None) != (a.fp is None):
        ap.error("--gdc and --fp go together")
    if a.gdc is None:
        a.gdc, a.fp = from_parts(a.rg, a.rf, a.cf)
    for name in ("rg", "rf", "cf", "gdc", "fp", "en"):
        if getattr(a, name) <= 0:
            ap.error(f"--{name} must be positive")
    if a.gdc <= 1:
        ap.error("--gdc must exceed 1")
    for jd in (SHORTED_DAY, LIVE_DAY):
        if not day_file(jd):
            sys.exit(f"missing analysis/data day-file {jd}")

    f, p_adc = quiet_psd(SHORTED_DAY)
    _, p_live = quiet_psd(LIVE_DAY)
    grounds = shake_grounds(f)
    if not grounds:
        sys.exit("no Shake nights cached -- see the docstring")
    ref = SHAKES[0] if SHAKES[0] in grounds else next(iter(grounds))
    p_ground = grounds[ref]
    # today's floor = ground + our electronics; the live night is the measurement,
    # and where it sits below ground+ADC the two nights simply differed
    p_now = np.maximum(p_live, p_ground)

    def floors(gdc, fp, rg, pg=None):
        pg = p_ground if pg is None else pg
        rf, cf = design(gdc, fp, rg)
        g2 = np.abs(gain(f, rg, rf, cf)) ** 2
        p_amp = preamp_noise(f, rg, rf, cf, a.en, a.i_n)
        p_new = pg + p_amp + p_adc / g2
        return p_new, p_amp, g2

    rf, cf = design(a.gdc, a.fp, a.rg)
    p_new, p_amp, g2 = floors(a.gdc, a.fp, a.rg)
    print(f"design: Rg {a.rg:.0f}  Rf {rf:.0f}  Cf {cf * 1e6:.2f} uF  "
          f"(G_DC {a.gdc:g}, fp {a.fp:g} Hz, unity by ~{a.gdc * a.fp:.1f} Hz)")
    for fq in (0.05, 0.3, 1.0, 2.0, 4.5, 10, 20):
        g = abs(gain(np.array([fq]), a.rg, rf, cf))[0]
        print(f"   |G| at {fq:>5g} Hz = {g:6.2f}")
    print(f"preamp input-referred at 1 Hz: "
          f"{np.sqrt(np.interp(1.0, f, p_amp)) * 1e9:.1f} nV/rtHz")
    print(f"calibrator step: {CAL_STEP_V * 1e3:.2f} mV x {a.gdc:g} = "
          f"{CAL_STEP_V * a.gdc / (FS_COUNTS * V_PER_COUNT) * 100:.0f}% of full scale")
    print()
    print(f"ground = {ref} (other Shakes in the last columns)")
    print(f"{'band':>17} {'ADC':>7} {'ground':>7} {'now':>7} {'with':>7} {'better':>7}"
          + "".join(f" {k:>7}" for k in grounds if k != ref) + "   nV RMS at the terminals")
    for name, (lo, hi) in BANDS.items():
        nt = NOTCH if name.startswith("P") else None
        r = [band_rms(f, p, lo, hi, nt) * 1e9 for p in (p_adc, p_ground, p_now, p_new)]
        alt = []
        for k, pg in grounds.items():
            if k == ref:
                continue
            pn_k = floors(a.gdc, a.fp, a.rg, pg)[0]
            alt.append(band_rms(f, np.maximum(p_live, pg), lo, hi, nt)
                       / band_rms(f, pn_k, lo, hi, nt))
        print(f"{name:>17} {r[0]:7.0f} {r[1]:7.0f} {r[2]:7.0f} {r[3]:7.0f} "
              f"{r[2] / r[3]:6.2f}x" + "".join(f" {x:6.2f}x" for x in alt))

    if a.grid:
        print("\nP-band and surface-band floor improvement, and DC-step % FS:")
        print(f"{'gdc':>5} {'fp':>5} {'Cf uF':>7} {'P':>6} {'surf':>6} {'3-7':>6} {'cal%':>5}")
        for gdc in (5, 10, 15, 20, 30, 50):
            for fp in (0.2, 0.5, 1.0, 2.0):
                pn, _, _ = floors(gdc, fp, a.rg)
                _, c = design(gdc, fp, a.rg)
                imp = [band_rms(f, p_now, *BANDS[k], NOTCH if k[0] == "P" else None)
                       / band_rms(f, pn, *BANDS[k], NOTCH if k[0] == "P" else None)
                       for k in ("P 0.5-1.6", "surface 0.03-0.1", "3-7")]
                cal = CAL_STEP_V * gdc / (FS_COUNTS * V_PER_COUNT) * 100
                print(f"{gdc:5g} {fp:5g} {c * 1e6:7.2f} {imp[0]:5.2f}x {imp[1]:5.2f}x "
                      f"{imp[2]:5.2f}x {cal:5.0f}")

    if not a.no_headroom:
        days = available_days()
        w = headroom(days, a.gdc, a.fp, a.rg)
        w.sort(reverse=True)
        print(f"\nheadroom over {len(w)} day-files (worst output, % of full scale):")
        for out, raw, jd in w[:6]:
            print(f"   day {jd:03d}: {out * 100:5.1f}%   (bare geophone today {raw * 100:4.1f}%)")

    if a.plot:
        plot(f, p_adc, grounds, p_live, p_amp, g2, a)


def plot(f, p_adc, grounds, p_live, p_amp, g2, a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
    nv = lambda p: np.sqrt(p) * 1e9
    ax1.loglog(f, np.sqrt(g2), color="#2563eb", lw=2)
    ax1.set(xlabel="frequency (Hz)", ylabel="differential gain",
            title=f"The shelf: x{a.gdc:.0f} below {a.fp:.2g} Hz, x1 by ~{a.gdc * a.fp:.0f} Hz")
    ax1.set_xlim(0.02, 50)
    ax1.grid(True, which="both", alpha=0.25)
    ax2.loglog(f, nv(p_live), color="#6b7280", lw=1.2, label="today, geophone attached")
    ax2.loglog(f, nv(p_adc), color="#c2410c", lw=1.2, label="today, shorted (the ADC chain)")
    for k, pg in grounds.items():
        ax2.loglog(f, nv(pg), color="#15803d", lw=1.6 if k == SHAKES[0] else 0.8,
                   alpha=1 if k == SHAKES[0] else 0.5,
                   label=f"ground, via Shake {k}" if k == SHAKES[0] else
                   (f"other nearby Shakes" if k == SHAKES[1] else None))
    ax2.loglog(f, nv(p_amp + p_adc / g2), color="#2563eb", lw=2,
               label="electronics with the preamp")
    ax2.set(xlabel="frequency (Hz)", ylabel="nV/√Hz at the geophone terminals",
            title="Today the electronics hide the ground below 2 Hz")
    ax2.set_xlim(0.02, 50)
    ax2.grid(True, which="both", alpha=0.25)
    ax2.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=130)
    print(f"wrote {os.path.relpath(OUT_PNG)}")


if __name__ == "__main__":
    main()
