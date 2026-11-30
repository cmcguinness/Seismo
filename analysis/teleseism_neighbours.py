#!/usr/bin/env python3
"""teleseism_neighbours.py — how did the Raspberry Shakes around us see the same teleseism?

Written for the M7.4 Aleutians of 2026-11-30, the station's second teleseism. Our P wave
was 3.49x its pre-event level (teleseism_p.py). The obvious question for a hobby station
is how that compares with the hobby stations next door, so this asks the Raspberry Shake
FDSN service for every AM station within --radius degrees and runs the SAME statistic on
each one: P+25…P+85 s RMS over the median pre-event level, 0.5–1.6 Hz with our
0.98–1.10 Hz notch (applied to everyone, so the band is identical even though the Shakes
do not have our line). A ratio needs no calibration, so counts are fine.

It also fetches each instrument's published response, because the result is explained
by it: a Shake's electronics extend its 4.5 Hz geophone down to ~0.5 Hz, and ours does
not. That is a measured fact about two responses, not a claim about which noise floor is
lower -- see the figure's caption in readme/news.md for how far it goes.

Outputs (into reports/, then copy to dashboard/catches/ for the site):
    teleseism-<date>-neighbours.png   response curves + P ratio vs distance
    teleseism-<date>-three-views.png  P band and surface-wave band, ours / Shake / HOPS
    teleseism-<date>-raypaths.png     the P, PP and PcP paths through the Earth

    analysis/.venv/bin/python analysis/teleseism_neighbours.py \
        --origin 2026-11-30T03:07:41 --lat 51.769 --lon 177.149 --depth 10

Shake waveforms are cached in analysis/data/shakes/ (gitignored) so reruns are offline.
Station codes only: Shake metadata is public, but these are people's houses, so the
figures name no owners and give distances, not coordinates.
"""
import argparse
import warnings
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from obspy import UTCDateTime, read, read_inventory
from obspy.clients.fdsn import Client
from obspy.geodetics import gps2dist_azimuth, kilometers2degrees
from obspy.taup import TauPyModel

from eventcheck import STA_LAT, STA_LON
from helicorder import day_path
from teleseism_p import Ratios, P_BAND, LINE_NOTCH, REF, REF_CLIENT

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
CACHE = Path(__file__).resolve().parent / "data" / "shakes"
SURF_BAND = (0.03, 0.1)          # 10-33 s periods: where a teleseism's surface waves live
OURS_C, SHAKE_C, REF_C = "#c2410c", "#2563eb", "#15803d"   # site copper / blue / green


def fetch_shakes(P, radius, t0, t1):
    c = Client("RASPISHAKE", timeout=60)
    inv = c.get_stations(network="AM", latitude=STA_LAT, longitude=STA_LON, maxradius=radius,
                         starttime=P, endtime=P + 600, level="response", channel="EHZ,SHZ")
    CACHE.mkdir(parents=True, exist_ok=True)
    out = []
    for net in inv:
        for sta in net:
            ch = sta[0]
            f = CACHE / f"AM.{sta.code}.{ch.code}.{P.strftime('%Y%m%dT%H%M')}.mseed"
            try:
                if not f.exists():
                    st = c.get_waveforms("AM", sta.code, "00", ch.code, t0, t1)
                    st.write(str(f), format="MSEED")
                st = read(str(f))
                st.merge(fill_value="interpolate")
            except Exception:
                continue                       # no data for this window: offline that night
            tr = st[0]
            if tr.stats.endtime - tr.stats.starttime < (t1 - t0) * 0.9:
                continue
            km = gps2dist_azimuth(STA_LAT, STA_LON, sta.latitude, sta.longitude)[0] / 1e3
            out.append(dict(code=sta.code, km=km, tr=tr, resp=ch.response))
    return sorted(out, key=lambda d: d["km"])


def rel_sens(resp, f):
    h = np.abs(resp.get_evalresp_response_for_frequencies(f, output="VEL"))
    return h / h.max()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--origin", required=True, help="UTC origin time, ISO")
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--depth", type=float, required=True, help="km")
    ap.add_argument("--radius", type=float, default=0.6, help="Shake search radius, degrees")
    a = ap.parse_args()

    o = UTCDateTime(a.origin)
    km = gps2dist_azimuth(STA_LAT, STA_LON, a.lat, a.lon)[0] / 1e3
    deg = kilometers2degrees(km)
    model = TauPyModel("iasp91")
    P = o + model.get_travel_times(a.depth, deg, ["P"])[0].time
    t0, t1 = P - 700, P + 1500
    tag = o.strftime("%Y-%m-%d")

    st = read(str(day_path(P.strftime("%Y.%j"))))
    st.merge(fill_value="interpolate")
    ours = st[0].slice(t0, t1)
    rs = Client(REF_CLIENT, timeout=90).get_waveforms(*REF, t0, t1, attach_response=True)
    rs.merge(fill_value="interpolate")
    rs.remove_response(output="VEL")
    hops = rs[0]
    shakes = fetch_shakes(P, a.radius, t0, t1)

    def p_ratio(tr):
        return Ratios(tr, P_BAND, LINE_NOTCH).ratio(P + 25, P + 85, P)

    def s_ratio(tr):    # surface waves: the loudest 60 s in P+600…P+1400 over pre-event
        R = Ratios(tr, SURF_BAND)
        return max(R.rms(P + s, P + s + 60) for s in range(600, 1400, 30)) / R.pre(P)

    us_p, us_s = p_ratio(ours), s_ratio(ours)
    ho_p, ho_s = p_ratio(hops), s_ratio(hops)
    print(f"{'station':8s} {'km':>6s} {'P ratio':>8s} {'surf ratio':>10s}")
    print(f"{'OAKM1':8s} {0:6.1f} {us_p:8.2f} {us_s:10.2f}")
    print(f"{'HOPS':8s} {60:6.1f} {ho_p:8.2f} {ho_s:10.2f}")
    for s in shakes:
        s["p"], s["s"] = p_ratio(s["tr"]), s_ratio(s["tr"])
        print(f"{s['code']:8s} {s['km']:6.1f} {s['p']:8.2f} {s['s']:10.2f}")
    ps = np.array([s["p"] for s in shakes])
    print(f"Shakes n={len(ps)}: P ratio {ps.min():.2f}–{ps.max():.2f}, median {np.median(ps):.2f}; "
          f"{int((ps < us_p).sum())} below ours")

    # --- figure 1: why, then what -------------------------------------------------------
    f = np.logspace(np.log10(0.02), np.log10(40), 300)
    our_resp = read_inventory(str(ROOT / "station" / "SS.OAKM1.xml"))[0][0][0].response
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(12, 4.8))
    ax0.axvspan(*SURF_BAND, color="0.92")
    ax0.axvspan(*P_BAND, color="0.85")
    ax0.text(np.sqrt(SURF_BAND[0] * SURF_BAND[1]), 1.6, "surface\nwaves", ha="center",
             va="bottom", fontsize=9, color="0.3")
    ax0.text(np.sqrt(P_BAND[0] * P_BAND[1]), 1.6, "the P wave\nwe measured", ha="center",
             va="bottom", fontsize=9, color="0.3")
    ax0.loglog(f, rel_sens(shakes[0]["resp"], f), color=SHAKE_C, lw=2,
               label="Raspberry Shake (EHZ, published response)")
    ax0.loglog(f, rel_sens(our_resp, f), color=OURS_C, lw=2, label="this station (bare 4.5 Hz geophone)")
    ax0.set_ylim(1e-5, 6)
    ax0.set_xlabel("frequency, Hz")
    ax0.set_ylabel("sensitivity, fraction of its own best")
    ax0.set_title("Same kind of sensor, different electronics", loc="left", fontsize=10)
    ax0.legend(fontsize=8, loc="lower right")
    ax0.grid(True, which="major", color="0.9", lw=0.6)

    ax1.scatter([s["km"] for s in shakes], ps, s=45, color=SHAKE_C, edgecolor="white",
                lw=1.5, zorder=3, label=f"Raspberry Shakes within {a.radius * 111:.0f} km (n={len(ps)})")
    ax1.scatter([0.5], [us_p], s=90, color=OURS_C, edgecolor="white", lw=1.5, zorder=4,
                label="this station")
    ax1.scatter([60], [ho_p], s=90, marker="D", color=REF_C, edgecolor="white", lw=1.5, zorder=4,
                label="BK.HOPS, a research broadband")
    ax1.annotate(f"{us_p:.1f}×", (0.5, us_p), xytext=(6, -4), textcoords="offset points", fontsize=9)
    ax1.annotate(f"{ho_p:.1f}×", (60, ho_p), xytext=(-8, 6), textcoords="offset points",
                 fontsize=9, ha="right")
    ax1.axhline(1, color="0.6", lw=0.8)
    ax1.set_yscale("log")
    ax1.set_ylim(0.8, 40)
    ax1.set_xlabel("distance from this station, km")
    ax1.set_ylabel("P wave ÷ background, 0.5–1.6 Hz")
    ax1.set_title("Everyone heard it. We were second from the bottom", loc="left", fontsize=10)
    ax1.legend(fontsize=8, loc="upper right")
    ax1.grid(True, which="major", color="0.9", lw=0.6)
    fig.tight_layout()
    out1 = REPORTS / f"teleseism-{tag}-neighbours.png"
    fig.savefig(out1, dpi=130)

    # --- figure 2: three instruments, two bands ---------------------------------------
    near = shakes[0]
    rows = [(f"BK.HOPS (broadband, 60 km)", hops, REF_C),
            (f"AM.{near['code']} (Raspberry Shake, {near['km']:.0f} km)", near["tr"], SHAKE_C),
            ("SS.OAKM1 (this station)", ours, OURS_C)]
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw=dict(width_ratios=[1, 1.6]))
    for ax, band, notch, (a0, a1), title in [
            (ax0, P_BAND, LINE_NOTCH, (P - 90, P + 240),
             "The P wave, 0.5–1.6 Hz. Each trace scaled to its own peak"),
            (ax1, SURF_BAND, None, (P - 300, P + 1500),
             "10–33 s periods, the surface waves. Ours is only its own background")]:
        for i, (lab, tr, c) in enumerate(rows):
            R = Ratios(tr.slice(a0 - 400, a1 + 60) if band == P_BAND else tr, band, notch)
            # rebuild the filtered trace for plotting, scaled to its own pre-event RMS
            x, ts = R.x, R.t0
            rel = (ts - P) + np.arange(len(x)) / R.sr       # s after P
            keep = (rel >= a0 - P) & (rel <= a1 - P)
            # Each trace scaled to its OWN peak in the window, so all three are the same
            # height and the thickness of the stretch before P IS the noise-to-signal
            # ratio: a fat lead-in means the wave barely cleared the background.
            y = x[keep] / np.abs(x[keep]).max()
            ax.plot(rel[keep] / 60, y - 2.6 * i, color=c, lw=0.5)
            ax.text(((a0 - P) / 60), -2.6 * i + 1.08, lab, fontsize=8, va="bottom", color="0.2")
        ax.axvline(0, color="0.4", lw=0.8, ls="--")
        ax.text(0.05, 1.45, "P arrives", color="0.3", fontsize=8, va="bottom")
        ax.set_yticks([])
        ax.set_ylim(-6.4, 1.75)
        ax.set_xlabel("minutes after the P wave arrived (03:15:43 UTC)")
        ax.set_title(title, loc="left", fontsize=10)
        for sp in ("left", "right", "top"):
            ax.spines[sp].set_visible(False)
    fig.tight_layout()
    out2 = REPORTS / f"teleseism-{tag}-three-views.png"
    fig.savefig(out2, dpi=130)

    # --- figure 3: ray paths ------------------------------------------------------------
    arr = model.get_ray_paths(a.depth, deg, phase_list=["P", "PP", "PcP"])
    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(projection="polar"))
    R_E, R_CMB, R_ICB = 6371, 3480, 1220
    th = np.linspace(0, 2 * np.pi, 400)
    ax.fill_between(th, 0, R_E, color="#f3e8dc")
    ax.fill_between(th, 0, R_CMB, color="#e9d3bd")
    ax.fill_between(th, 0, R_ICB, color="#dcbc9c")
    seen = {}
    style = {"P": ("#c2410c", 2.2), "PP": ("#7c3aed", 1.4), "PcP": ("#2563eb", 1.4)}
    for ar in arr:
        if ar.name in seen:
            continue
        seen[ar.name] = ar
        c, lw = style[ar.name]
        ax.plot(ar.path["dist"], R_E - ar.path["depth"], color=c, lw=lw,
                label=f"{ar.name}: {ar.time / 60:.0f} min {ar.time % 60:.0f} s")
    ax.plot([0], [R_E], marker="*", ms=16, color="#b91c1c", zorder=5)
    ax.plot([np.radians(deg)], [R_E], marker="v", ms=11, color="0.1", zorder=5)
    ax.text(0, R_E + 450, "Aleutians\nM7.4", ha="center", fontsize=9)
    ax.text(np.radians(deg), R_E + 650, "Santa Rosa", ha="center", fontsize=9)
    ax.text(np.radians(180), R_CMB * 0.55, "outer core\n(liquid)", ha="center", fontsize=8, color="0.35")
    ax.text(np.radians(180), (R_E + R_CMB) / 2, "mantle", ha="center", fontsize=8, color="0.35")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_ylim(0, R_E + 900)
    ax.set_axis_off()
    ax.legend(loc="lower center", fontsize=9, frameon=False, bbox_to_anchor=(0.5, -0.04))
    ax.set_title(f"{km:,.0f} km along the surface, {deg:.1f}° of arc", fontsize=10)
    fig.tight_layout()
    out3 = REPORTS / f"teleseism-{tag}-raypaths.png"
    fig.savefig(out3, dpi=130)
    print("wrote", out1, out2, out3, sep="\n  ")


if __name__ == "__main__":
    main()
