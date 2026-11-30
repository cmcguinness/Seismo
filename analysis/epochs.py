#!/usr/bin/env python3
"""epochs.py — every configuration change that makes data non-comparable.

WHY THIS EXISTS. Comparing across a configuration change has produced a wrong answer
roughly once a week, and three times on 2026-08-12/13 alone:

  - The M2.5 St Helena sat in the amplitude CALIBRATION as a 5.6x outlier until someone
    noticed it predated the 60 -> 100 sps switch by twelve hours.
  - The "V1 electronics floor" (2026-08-03) was used to conclude "the site contributes
    0.02 uV, siting is closed" -- and published to the About page -- when three changes
    had landed after it was measured. The station later read BELOW that floor, which is
    impossible unless the instrument changed.
  - The ~20 Hz resonance was compared across a floor change and a mount change that
    happened three weeks apart, and the table implied three configurations when there
    were two.

`signatures.json` already refuses to apply a signature outside its epoch. This is the
same discipline for everything else.

AFFECTS tags say WHAT a change invalidates, so a comparison is only blocked when it
matters:
    amplitude  absolute scale: sensitivity, gain, front-end wiring
    noise      the noise floor: siting, coupling, power, shielding
    lines      narrow spectral lines only (resonances); band powers unaffected
    timing     sample rate or clock behaviour
    glitch     ADC glitch/despiker statistics only
    detection  what lands in events.log: trigger band, thresholds, classifier

Times are UTC. Where STATUS records only a date, the time is 00:00 and marked approx --
treat a comparison that straddles such a boundary as unsafe, not merely suspect.

    from epochs import crossed
    crossed("2026-08-11T21:35", "2026-08-13T15:30", "amplitude")
"""
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# MASKED INTERVALS -- data that is NOT the station in service.
#
# BOUNDARIES above mark instants where data stops being comparable ACROSS them; the
# data on both sides is still real. This is the other thing: spans during which the
# recorder was deliberately measuring something that is not the ground, so the samples
# must be EXCLUDED from statistics rather than merely flagged.
#
# The floor test is the case that forced this. With the geophone replaced by a short,
# the trace is flat by construction, and anything that averages it reads a spectacularly
# quiet night: the activity heat map paints an empty band (its own docstring warns this
# "WILL be misread as the neighbourhood going quiet"), and the detector's median
# pre-event noise -- the denominator of every SNR -- is deflated for events either side.
#
# `end=None` means STILL OPEN. That is the safe default while a box is in the run, but
# an open mask silently swallows everything after it, so `stale_masks()` exists to
# complain. Close it the same day the hardware comes out.
#
# (start_iso_utc, end_iso_utc or None, description)
MASKED = [
    ("2026-09-24T05:55", "2026-09-25T06:00",
     "shorting box in place of the geophone -- instrument noise floor test. Box in "
     "2026-09-23 22:54 PDT, geophone back 2026-09-25T05:21:34Z (22:21:34 PDT, 78 mV peak); the mask "
     "runs to 06:00Z to cover the ~35 min settling after handling. 23 h of shorted "
     "record: see analysis/floor_verdict.py (gate 4.72 dB, AMBIGUOUS) and "
     "analysis/floor_diurnal.py (HVAC lines ABSENT with no sensor; 1.05 Hz PRESENT)."),
]

_STALE_H = 36


def _mask_bounds(m):
    return _t(m[0]), (_t(m[1]) if m[1] else None)


def is_masked(t):
    """True if `t` falls inside a masked span. Accepts ISO strings or datetimes."""
    tt = _t(t)
    for m in MASKED:
        a, b = _mask_bounds(m)
        if tt >= a and (b is None or tt < b):
            return True
    return False


def stale_masks(now=None):
    """Open masks older than 36 h -- almost certainly someone forgot to close one."""
    now = _t(now) if now else datetime.now(timezone.utc)
    out = []
    for m in MASKED:
        a, b = _mask_bounds(m)
        if b is None and (now - a).total_seconds() > _STALE_H * 3600:
            out.append(m)
    return out


# (iso_utc, approx?, affects, description)
BOUNDARIES = [
    ("2026-07-23T00:00", True, {"noise"},
     "galvanic Ethernet isolator installed; lowered the noise floor"),
    ("2026-07-24T02:15", True, {"amplitude", "noise"},
     "demo jumpers removed from AD0/AD1 -- STATUS declares a new epoch"),
    ("2026-07-25T23:45", False, {"amplitude", "noise", "timing"},
     "60 -> 100 sps; files not mergeable with the older archive"),
    ("2026-07-31T20:40", False, {"noise"},
     "geophone off the plastic tile, onto the garage floor (coupling test)"),
    ("2026-07-31T23:41", False, {"amplitude", "noise"},
     "STATION FAULT begins -- stray shield strand; data to 08-03 is suspect"),
    ("2026-08-03T00:00", True, {"amplitude", "noise"},
     "fault fixed; V1 electronics floor measured on this configuration"),
    ("2026-08-07T00:00", True, {"amplitude", "noise"},
     "front end REBUILT (interface board rewired, XLR in the chain)"),
    ("2026-08-08T00:00", True, {"noise"},
     "printed geophone case in service (3-point contact replaces flat/cup)"),
    ("2026-08-12T00:51", False, {"noise"},
     "Pi enclosure closed; 5 V via GPIO from the Mean Well; Ethernet not Wi-Fi"),
    ("2026-08-12T15:24", False, {"noise"},
     "moved to the current garage-floor position"),
    ("2026-08-12T16:55", False, {"glitch"},
     "despiker v3 (local scale, centred window)"),
    ("2026-08-14T03:40", False, {"detection"},
     "STA/LTA band-limited to 1-15 Hz + hf_lf classifier; event RATE drops ~80-95%, "
     "so event counts are NOT comparable across this line (amplitudes unaffected)"),
    ("2026-08-25T19:46", False, {"timing", "glitch"},
     "C reader (station/adsreader) owns the ADS1256: DRDY as a kernel interrupt with "
     "hardware timestamps, lost conversions counted+filled, blocks contiguous. Before "
     "this line every 10 s block is stretched 0.2% with an 18 ms gap after it (a "
     "0.1 Hz comb on sub-Hz spectra); amplitudes unaffected"),
    # SEED identity only -- no hardware, siting or acquisition change. The band code was
    # the actual bug: FDSN sets it by sample rate, E is 80-249 sps and S is 10-79, so SHZ
    # stopped being correct at the 2026-07-25 move to 100 sps and nobody noticed until the
    # ISC registration (which says EHZ) was compared with the code. Network XX -> SS is
    # the FDSN single-station code, which needs no assignment. Day-files before this
    # instant are XX.OAKMT.00.SHZ and after it SS.OAKM1.00.EHZ; readers match on the DAY,
    # not the SEED id. Waveforms are unaffected -- do NOT treat this as an amplitude,
    # noise or timing boundary.
    ("2026-08-30T15:37", False, {"identity"},
     "XX.OAKMT.00.SHZ -> SS.OAKM1.00.EHZ (FDSN single-station code; band code E is "
     "correct at 100 sps). Metadata only; waveforms unchanged"),
    # The station's absolute time reference changed. Before: systemd-timesyncd against
    # the Debian pool, which had stretched to a 34-minute poll -- so between updates the
    # Pi ran free on an uncorrected crystal, and it measured +3.0 ms against GPS truth.
    # After: chrony against pi3chrono.local, a GPS/PPS-disciplined stratum-1 on the same
    # wired LAN, polling every 16-64 s. chrony SLEWED (offset 3 ms, far under makestep's
    # 1 s), so there is no discontinuity in the sample grid -- the recorder logged
    # dropped 0 / glitches 0 / resyncs 0 across the switch. RATE is unaffected; this
    # improves the accuracy of absolute timestamps, it does not change the waveforms.
    ("2026-08-30T16:20", False, {"timing"},
     "station time reference: pool NTP (timesyncd, 34 min poll, +3.0 ms vs GPS) -> "
     "chrony against the LAN GPS-PPS stratum-1. Absolute timing improves; amplitudes "
     "and sample rate unaffected"),
    ("2026-09-25T05:21", False, {"lines"},
     "geophone unplugged for the 23 h shorted floor test and re-seated. The BROADBAND "
     "floor is unchanged -- 1-15 Hz robust RMS 0.88 -> 0.84 uV, every band ratio "
     "0.93-1.12 against both 2026-09-23 and 2026-09-22 -- so this is NOT an amplitude "
     "boundary. But a strong narrow line MOVED: 16.617 / 16.617 / 16.633 Hz on jdays "
     "264/265/266, then 16.717 Hz on 268, with its harmonic 33.23 -> 33.40 and "
     "comparable strength (prominence ~87-146x, 0.22-0.29 uV). A 0.55 % shift in a "
     "resonance across a re-seating is what identifies that line as MECHANICAL -- an "
     "electrical line would not care that the sensor was lifted. Narrow-line structure "
     "is therefore not comparable across this instant; band powers are."),
    # The GPS clock host went off the LAN. Its root filesystem had lost directory blocks
    # for /usr, /var/lib and part of /etc around 2026-11-23 08:13Z (the last hourly
    # fake-hwclock save is 08:17Z); daemons already in memory kept serving until ~20:30Z
    # on 11-26, and the boot-time fsck then filed the OS into lost+found. Start is approx:
    # inferred from the station's chrony LastRx, not logged (the host's journal is
    # volatile). Through the gap the station ran on pool NTP at stratum 3, +/- ~17 ms,
    # a few ms off -- slewed, not stepped. Same shape as the 08-30 row: absolute
    # timestamps only, rate and amplitudes untouched.
    ("2026-11-26T20:30", True, {"timing"},
     "station time reference: LAN GPS-PPS stratum-1 lost (clock host's filesystem "
     "failed) -> pool NTP fallback, stratum 3, +/- ~17 ms. Absolute timing degraded; "
     "amplitudes and sample rate unaffected"),
    ("2026-11-30T02:44", False, {"timing"},
     "station time reference restored: pool NTP -> the rebuilt GPS-PPS stratum-1 "
     "(fresh OS, now at a reserved 192.168.4.51), selected 02:44:50Z at +24 us, "
     "+/- 2.9 ms. Absolute timing back to the 08-30 baseline"),
]


def _t(x):
    if isinstance(x, str):
        x = datetime.fromisoformat(x.replace("Z", "+00:00"))
    if x.tzinfo is None:
        x = x.replace(tzinfo=timezone.utc)
    return x


def crossed(t0, t1, aspect=None):
    """Boundaries strictly between t0 and t1 that invalidate `aspect` (all if None)."""
    a, b = sorted((_t(t0), _t(t1)))
    out = []
    for iso, approx, affects, desc in BOUNDARIES:
        when = _t(iso)
        if a < when < b and (aspect is None or aspect in affects):
            out.append((iso, approx, sorted(affects), desc))
    return out


def warn_if_crossed(t0, t1, aspect, label=""):
    """Print a warning and return True if the interval straddles a boundary."""
    hits = crossed(t0, t1, aspect)
    if not hits:
        return False
    print(f"  ⚠️ {label or 'comparison'} straddles {len(hits)} {aspect} boundary/ies:")
    for iso, approx, affects, desc in hits:
        print(f"     {iso}{' (approx)' if approx else ''}  {desc}")
    return True


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:
        for iso, approx, affects, desc in crossed(sys.argv[1], sys.argv[2],
                                                  sys.argv[3] if len(sys.argv) > 3 else None):
            print(f"{iso}{' (approx)' if approx else ''}  {','.join(affects):<28} {desc}")
    else:
        print(f"{'when (UTC)':<18} {'affects':<30} what changed")
        for iso, approx, affects, desc in BOUNDARIES:
            print(f"{iso}{'~' if approx else ' '} {','.join(sorted(affects)):<30} {desc}")
