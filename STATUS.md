# STATUS — Seismo

_Last updated: 2026-11-20 (UTC)_

**How to read this file:** the *Current system* section is the resume point; below it the
recent entries run newest-first; then the reference sections that are still true; then an
index into [`STATUS-ARCHIVE.md`](STATUS-ARCHIVE.md), where everything before 2026-08-20
lives verbatim. `BACKLOG.md` holds deferred work; `CLAUDE.md` maps the hosts and code.

## 🧭 CURRENT SYSTEM (as of 2026-09-04)

**Station.** LGT-4.5 vertical geophone in a printed case on the garage slab (Oakmont;
92 m from and 13 m above Route 12), Waveshare ADS1256 at PGA 64, Raspberry Pi 2B
(`seismo.local`, Ethernet via a Wi-Fi bridge). Since 2026-08-25 the ADC is owned by
`station/adsreader` (C: spidev + GPIO uAPI, DRDY as a kernel interrupt with hardware
timestamps); `recorder.py` writes 100 sps miniSEED day-files on an exact sample grid
(one sample tossed every ~2 min for the crystal's +85 ppm; timing ±7.5 ms), despikes,
runs the inline STA/LTA, streams records by UDP to pi5. Lost conversions: 3 in 1.8 M,
all counted. Noise floor 1–15 Hz ~0.8 µV RMS on a quiet night, ~3.5 µV afternoon.

**Calibration.** Reads ~3.2× quieter than the 28.8 V/(m/s) nameplate (five anchors vs
USGS NP.1835 1.6 km away, median 3.26×, fixed-path scatter ~1.4×). Vp 5.19 km/s
measured. **95 catalog-confirmed events, validated range 226.5 km** (the M3.3 near South
Lake Tahoe, 2026-10-02, snr 19.6, sustained 5.3 s, Pn and S on the iasp91 clock — it
displaced the M3.36 Brentwood at 98.2 km on 2026-10-28, after blocking its own publish
for three weeks; see the 10-28 entry);
biggest earthquake M4.2 Cloverdale (07-29); **biggest signal the M3.3 under
Larkfield-Wikiup at 13.3 km (09-03), 6,843 µV in 1–15 Hz, felt in the house**
(USGS revised it from M3.54/12.4 km/7.4 km on 09-04; the closest M2.5+ by 3×, though
four smaller catches are nearer); **furthest recorded the M4.4 184 km W of Ferndale at
402 km (08-31)**, then the M4.8 off Petrolia at 319 km (08-29) — both deliberately **not
fitted**, enforced by `EXCLUDE_FROM_FIT` rather than left to a filter a magnitude
revision can flip. Closest:
the M1.8 at 2.8 km (08-29). Felt reports: Middletown M2.6 (09-02) and Larkfield-Wikiup,
both DYFI MMI II; the Tahoe M3.3 was felt at Tahoe (543 reports, CDI 3.9), not here. Detection map:
`dashboard/catches/detection-range-map.png`, with its headline numbers in the `.json`
beside it so the prose cannot drift from the image.

**Instrument response is PROVISIONAL and is the project's biggest open number.**
`station/SS.OAKM1.xml` uses f0 = 4.5 Hz and zeta = 0.6, both guesses; only the 9.0 V/(m/s)
sensitivity is measured. Every magnitude rests on them. The inline calibration injector
(`doc/BOM-calibrator.md`, `calibrator/`, `analysis/calfinder.py`) exists to replace them.

**Spectral lines, all identified but one:** 41.0/40.6/37.65 Hz + 19.3 Hz + 20.0 Hz are the
heat-pump AC (weather-driven duty cycle, minute-tick edges); 40.0 Hz is the 60 Hz mains
alias; a ~0.1 µV tick on the 10 s block cadence combs every sub-Hz spectrum (divide by
the time-median PSD). **1.05 Hz is the one unexplained line.** The ocean microseism is
~100× below this element's floor — not reachable.

**Data plane (pi5, LAN only).** `udp_collector` owns the archive; `detector` re-runs
STA/LTA over it, dedupes (±3 s), scores every trigger with ratio ≥ 10 using the
gradient-boosting **trigger classifier** (`p_quake`; trained on the Mac from the
station's own catalog — at the deployed p ≥ 0.7, **42 % precision / 91 % recall** on the
displayed range against the `hf_lf` rule's 2.6 %, i.e. 48 flags instead of 465 for the
same events; re-measured 2026-09-04 on 22 positives, and *lower* than the 75 %/86 % this
line used to quote because that was p ≥ 0.5 on 14 positives back in August — early
numbers on a handful of positives, promoted to the summary without their caveat) and
**pushes to ntfy at p ≥ 0.7** (one per 5 min); `seismo_server`
serves `/v1/*`. pi5 auto-pulls `main` every 2 min. Retrain: `harvest_events.py` →
`trigger_dataset.py` → `augment.py` → `trigger_train.py --aug` → push.

**Dashboards.** LAN copy `http://seismo.pi5.mcguinness.ai` (Live, Detections with
p(quake), History, Activity day×hour + weekly, Spectrum, Environment, Catches, Learn,
About). **Public copy https://seismo.mcguinness.ai** on apps02 — same image, fed
outbound-only from pi5 (files every minute, live ring every 3 s), no Detections page,
**nothing at the house reachable from the internet** (the Cloudflare Tunnel is gone).
Every dynamic image reload is double-buffered (the Safari half-drawn-drum fix).

**Pending / on order.** **Calibration injector parts (DigiKey, ~2026-09-09; USBasp
programmer 09-03)** — the box that replaces the guessed f0/zeta. **EVAL-ADXL355Z (Mouser, ordered 09-03)** — the strong-motion
channel on an ESP32, location code 10; plan in BACKLOG. Geophones for the
ESP32/ADS1220 field rig (`doc/field-seismograph.md`: hammer refraction on the lot and the
street). (**No longer pending: the ISC International Registry entry for OAKM1 landed
2026-09-24.** A dedicated FDSN network code is a separate thing, comes from FDSN not the
ISC, and is not being pursued — see Open threads 7.)
Weekly-view weighted median (BACKLOG, ~November).

## Open threads

1. **Calibration injector — parts are IN HAND (09-21); the schematic, the build doc and
   the box are done.** `doc/calibrator-build.md` is what you solder from:
   `doc/calibrator.svg` (schemdraw, generated), board layout, build order, flashing,
   bring-up. The box is `parts/calibrator_case.py` + `calibrator_lid.py`, with panel
   elevations in `parts/calibrator_case.png`. **Remaining: solder it, flash it, print
   the box, acceptance-test, then the firmware's 48 h soak.** Two things to settle at
   the bench — confirm the panel button's thread (12 mm assumed) before printing, and
   the button paths (short = restart soak, long = fire) are still the only untested
   logic. Everything on the software side is built and tested: `calfinder.py` (0 false positives over
   749 h), the firmware (compiles clean, 330 B), and `ringdown.py` (band bias fixed,
   `z_max` added). The burst timing is now measured rather than assumed — see the bench
   mule below. Remaining: build the board, `make flash`, acceptance test, then a
   firmware-enforced 48 h soak before the first burst. **f0 and zeta are still guesses
   until it runs**, and every magnitude rests on them.
   **Next session:** the button paths (short = restart soak, long = fire) are the only
   untested logic. Wire a real button to D12/GND on the mule and run
   `make mule-flash MULE_SOAK_H=1 && make mule-watch`. Use the real button, not a
   jumper: the point is whether `held_long()`'s fixed 30 ms debounce survives a tactile
   switch's contact chatter, and a wire bounces differently from a button.
2. ⚠️ **The −0.066 zeta residual at zeta 0.85 on real noise** that widening the fit band
   does not touch. If the element is that heavily damped, average hard and caveat the
   number. The injector settles it empirically.
3. Field rig firmware: log triggered windows to flash, tap-the-piezo milestone.
4. Retrain the classifier when the confirmed count grows; CNN at ~100 positives.
   Augmentation is in the retrain path now (`augment.py` → `trigger_train.py --aug`).
5. `seismo_dashboard.py` is 1,028+ lines — split the image/live-data routes out.
5b. `analysis/specgram.py` crops every standard spectrogram at `FMAX_HZ = 25.0`, with a
   docstring still citing "the 30 Hz Nyquist at 60 sps" — stale since the 100 sps
   cutover. It hides half our real bandwidth, which on 09-03 turned out to be hiding
   signal. `audible.py` works around it by overriding the module global; the fix is to
   raise it and re-render, but that changes every existing figure, so it wants a
   deliberate pass rather than a drive-by.
6. The 1.05 Hz line. **No longer purely cosmetic (2026-10-09):** it sits in the middle of
   the band where teleseismic P arrives, and at ~680x the local spectral median it IS
   the floor there. Unnotched, 1-2 Hz showed the Panama P as nothing (1.09x). Notching it
   is a workaround, and killing it at source would buy back that band.
7. ~~Network code cutover when ISC answers.~~ **CLOSED 2026-09-24**: the ISC answered by
   registering OAKM1 in the International Registry, which is what FDSN conditions use of
   the generic `SS` code on. There is no cutover to do — `SS.OAKM1.00.EHZ` is the settled
   identity, and no `SEISMO_NETWORK` change, pi5 config change or epochs row is needed.
   A *dedicated* network code comes from FDSN, not the ISC, and is only wanted if thread 8
   ever succeeds.
8. Serve `fdsnws-station` / `fdsnws-dataselect` (BACKLOG); then ask NCEDC. Do the
   ring-down first — the entry ticket to any archive is metadata you can defend.

9. **Teleseismic P threshold.** Bracketed at M6.6–7.7 for ~48° (2026-10-09). Run
   `analysis/teleseism_p.py` over the M6.5+ catalogue at 30–90° since 2026-07-20 to
   narrow it. Each new big quake is also the out-of-sample test of the notched band,
   which was chosen on the Panama M7.7.
   **2026-11-30:** M7.4 Aleutians at 43° seen at 3.49× -- passed the out-of-sample test --
   and M6.8 Chiapas at 33.6° (145 km deep) at 1.89×, the smallest yet.
10. **Low-frequency shelf preamp (`preamp/README.md`) -- designed 2026-11-30; Digi-Key parts ordered 2026-11-30, due ~2026-12-07.**
   OPA2388 half-in-amp, ×20 below 0.88 Hz → ×1 above ~18 Hz, USB 5 V via an LDO, inline
   XLR box beside the calibrator. **Before soldering: DMM across the unplugged geophone
   cable's pins 2–3 must read ~0 mV** (the DC-coupled design assumes the 2.9 mV offset is
   ADC input current in the coil). **Do not install before 2026-12-07** (pre-registered
   band). Change the calibrator's Rinj to 499 k when building it. Resistors Ro (220 Ω)
   and FB1 (10 Ω, replacing the obsolete through-hole ferrite beads), the electrolytics,
   XLRs and USB feedthrough come from the drawer.
---

# Recent entries (newest first)

## 🎚️ A PREAMP, SIZED AGAINST THE NEIGHBOURS' GROUND (2026-11-30)

**Below ~1.5 Hz the station records its own electronics, and the ground is about 10×
quieter than that.** The shorted night and the geophone night read the same there
(median 94 vs 104 nV/√Hz at 0.6–0.95 Hz), so subtracting them cannot see the ground.
Three Raspberry Shakes within ~10 km on the same night, each run through its own
response and back through `SS.OAKM1.xml`, put the P-band ground at **31–48 nV RMS
against our 413–416** for the two quiet houses (R6F04, R0121), and 3× below us for the
noisy one (R5E7C). The conversion rests on our guessed 1 Hz response, so it was checked
on a ruler the stations share: the Aleutians P came out at **3,063 nm/s here, 2,438 at
R6F04 and 1,647 at R0121**. That puts our response within 1.3–1.9× at 1 Hz, nowhere
near the factor of 10 the gap would need.

My answer last session, that an LNA would buy ~1.4–1.7×, was wrong. It assumed
"attached minus shorted" measured the ground below 1.5 Hz, and the two are equal
there.

**The design** (`preamp/README.md`, `preamp/preamp_design.py`,
`preamp/preamp_schematic.py`):

- **Circuit:** the front half of an in-amp on an OPA2388 (SOIC-8, 7 nV/√Hz, zero
  drift, rail-to-rail on 3.3 V), with Rg 4.02 k and Rf 38.3 k ∥ Cf 4.7 µF film.
- **Gain:** ×20.05 at DC, a pole at 0.88 Hz, a zero at 17.7 Hz.
- **Prediction:** the P-band floor comes down **9×**, or 2.5× if our garage is as
  noisy as R5E7C's house. The surface band comes down 18×, and 3–15 Hz is unchanged.
- **Headroom, simulated:** all 91 day-files run through the shelf. The Larkfield M3.3
  goes from 8.7 % of full scale to 28 %. Day 268 04:07Z reads 109 % at ×30, but it was
  recorded with the shorting box in, so it came from inside the ADC chain and is
  excluded.
- **DC-coupled, because the +2.9 mV offset appears only with the 375 Ω coil attached.**
  The shorting box reads 0.19 mV. That points to the unbuffered ADC's input current
  (4.7–8 kΩ effective at PGA 64), which a preamp would remove. A DMM on the unplugged
  cable checks it before anything is soldered.
- **The calibrator interacts:** its 3.77 mV hold step × 20 would be 97 % of full scale,
  so Rinj goes 249 k → 499 k when it is built.
- **None of the six zero-drift duals comes in DIP**, so this is the project's first
  SMD part.

**Next:** the DMM check; order the parts; bench-test it on the shorting box, first on
battery, then on USB power; install after 2026-12-07.

## 🌏 SECOND TELESEISM: THE M7.4 ALEUTIANS P WAVE, AT 4,814 km (2026-11-30)

M7.4, 295 km ESE of Attu Station (Rat Islands), 2026-11-30 03:07:41 UTC, 51.769N
177.149E, 10 km deep. **4,814 km, 43.3°.** P picked at **03:15:42.7Z**. Recorded, 46 min
after the rebuilt clock host came back -- so the pick is on GPS time.

![Aleutians P](reports/teleseism-2026-11-30-m7.4.png)

- **3.49×** in the notched band (0.5–1.6 Hz, 0.98–1.10 notched), P+25…85, against the
  pre-event median. Panama was 1.98×.
- **Null:** first run on a partial day-file gave n = 71, max 1.14. **Re-run on the day
  to 14:44Z: n = 377, p99 1.13, one outlier at 2.03 -- which is the P wave of the M6.8
  Chiapas (below), not noise.** With both events' hours (and the Aleutian M5.4+
  aftershocks' P) excluded, max 1.14.
- **Reference:** envelope correlation **r = 0.84** with BK.HOPS.
- **What it is evidence for:** the first **out-of-sample** test of the notched band,
  which was chosen on Panama, and the first from a new azimuth (NW vs SE). It passed.
  Still not the farthest -- Panama at 5,409 km is.
- Surface waves: not seen, as expected (f² roll-off).

**The Raspberry Shakes did better, and why** (`analysis/teleseism_neighbours.py`, new).
Same statistic, same notched band, on every AM-network Shake within 0.6° that had data
(14 of 19; RASPISHAKE FDSN): **3.20–15.82×, median 7.52; ours 3.49 is second from the
bottom** (only R4BF9, 45 km, lower). HOPS 9.39×. Every Shake also recorded the surface
waves (0.03–0.1 Hz, loudest 60 s: 71–1,080×; HOPS 11,065×); ours 1.78, i.e. our own
background. The published Shake EHZ response has poles at 0.16 Hz and 2×0.48 Hz -- an
electronically extended 4.5 Hz geophone -- so it keeps ~81% of its plateau at 1 Hz
against our ~5% (f² below 4.5 Hz). That is the response half of the story; **how much of
the 2× gap is response vs each site's background, and our notch removing part of the
band, is NOT separated.** Shakes are named by code only in the public write-up.

**A third teleseism, same day: M6.8 Chiapas, Mexico** (13:36:01.7Z, 145 km deep,
**3,739 km / 33.6°**, P 13:42:28Z). **1.89×** in the notched band; clean null (both
events' hours out) n = 303, max 1.14; envelope r = 0.69 with HOPS. Found because it was
the outlier in the Aleutians null. Smallest teleseism yet: the Panama M6.6 at 48.6° was
missed, this deeper, closer M6.8 was not. `teleseism_p.py` has no way to exclude a
second event from its null, so its default figure for this one (reports/…-m6.8.png,
not committed) shows the Aleutians coda in the histogram -- add an `--exclude` before
publishing that plot.

**Public write-up:** `readme/news.md`, rendered at **/news** ("Latest news", new nav item
under Now) by docpage.py, the first entry being this quake for a general reader: P waves,
ray path (P bottoms at ~1,040 km), t\* attenuation (why only 0.5–2 Hz arrives), the
geophone's f² roll-off and the 1 Hz notch, HOPS, the Shakes, the Mexico postscript.
Figures live in dashboard/catches/. docpage now leaves site-rooted links (`/range`) alone;
it used to send them to GitHub.

**The ~1 Hz line moved, and the notch still covers it.** Measured per day over 93
day-files (20-min zero-padded FFT, peak in 0.95–1.12 Hz): 1.038 Hz in late August,
peaking ~1.052 on 09-10/11, down to **1.002–1.011 Hz in late November**. It tracks season,
which points at an RC oscillator rather than a crystal beat, and it is **not mains-locked**:
tonight the 40 Hz alias put the grid at 59.98–60.02 Hz while the line held at 1.011–1.012.
Candidate: the sprinkler timer on the same circuit, if RC-timed -- the test is unplugging
it for 30 min (its "off" switch proves nothing). The notch (0.98–1.10) has ~20 mHz of
margin at the bottom now; if the line keeps falling through winter it will walk out.

## ⏱️ THE CLOCK HOST LOST ITS FILESYSTEM; REBUILT (2026-11-29)

`pi3chrono` dropped off the LAN around **2026-11-26 ~20:30Z** (approx -- from the
station's chrony LastRx; the host's journal is volatile). The station fell back to pool
NTP, stratum 3 at ±~17 ms, slewing, so the archive has no step. Epoch rows cover both
edges.

**What happened, as far as the card shows.** Its ext4 lost the directory blocks for
`/usr`, `/var/lib` and about 20 entries of `/etc` around **11-23 08:13Z**. The hourly
fake-hwclock save stops at 08:17Z because `/usr/sbin` was gone. chronyd and gpsd were
already in memory and kept serving NTP for another 3½ days. The reboot ran fsck
(`fsck.repair=yes`), which reattached the orphans into `lost+found` -- 85k files, all
"clean" -- and the system it left can't start dbus (no `/etc/group`), so NetworkManager
never brings up eth0. **Diagnosis traps, both of which I walked into:** `debugfs` showing
`/usr` empty reads as "something ran `rm -rf`" until you notice fsck still counts 98,867
inodes in use; and "writes stopped on Nov 23" reads as "the card went read-only" until
you see what was writing.

**Not established: why the blocks went.** The card read back every byte without an
error, so a card fault is a candidate, not a finding. Nothing names the cause --
undervoltage, a bad card, or a kernel bug are all open -- and the only logs were in RAM.

**Rebuild.** Fresh Raspberry Pi OS Lite 64-bit (now Debian 13 trixie) on a PNY 32 GB
card. The Samsung one is 1 GB larger, so the clone had to be shrunk to fit. The
GPS-specific config was recovered from the old image: the boot overlays from the intact
FAT partition, and the chrony snippets out of `lost+found` (refclock SHM NMEA noselect
+ PPS `lock NMEA` prefer; `allow 192.168.4.0/22`). gpsd `-n -s 115200` on
`/dev/ttyAMA0 /dev/pps0`; journald volatile; Wi-Fi off. Locked to PPS at stratum 1,
149 ns. DHCP-reserved at **192.168.4.51**. The station re-resolved `pi3chrono.local`
(`chronyc refresh`) and selected it at **02:44:50Z**, +24 µs.

**Nothing told anyone it was down** -- the station fell back to pool NTP as designed,
which made no noise. `pi5/clock_watch.py` (timer, every 5 min) now asks the host
directly by name for stratum 1 / refid PPS, and pushes to ntfy after 3 bad checks
running (~15 min) and again on recovery.

**Open:**
- `clock_watch` would NOT have caught the 11-23 phase: a dead disk under a still-running
  chronyd serves correct time. That needs a heartbeat from the host itself (a timer
  there that writes, syncs, reads back, and reports), checked from pi5.
- pi5 itself is on systemd-timesyncd against the Debian pool and was **+41 ms** off the
  GPS clock tonight. Not used for timestamps as far as I know (the archive carries the
  station's), but worth pointing at pi3chrono.
- The station's chrony resolves the name **once at startup**. A host that moves can
  only be picked up with `chronyc refresh`; the reservation makes that rare, not
  impossible.
- The host still writes to its card. Read-only root (raspi-config overlay) would make
  this kind of failure structurally unlikely, at the cost of making changes awkward.
- Old-card images in `/Volumes/DataT2/` (`pi3chrono-2026-11-29.img`, `-31G.img`) and
  `/Volumes/DataT2/Projects/pi3chrono-salvage/` can go once the new host has run a week.

## 📏 M5.0 PINNACLES AT 240 km, AND THE WINDOW THAT BLAMED FS7 (2026-11-20)

**The catch.** M5.0 10 km NW of Pinnacles, 2026-11-20 06:49:16 UTC, 240 km. pi5
triggered live at 06:49:52 (P predicted +36.4 s), STA/LTA 136.9, 44.5 µV,
**p_quake 0.998**, ntfy alert sent. `eventcheck` 2–5 Hz: 47× noise p99, 0/633 null
windows (p = 0.002). Beyond the 226.5 km validated range; should extend it at the next
reharvest.

**Against FS7 (NP.1835), peak / median pre-event RMS, P..S window:** 1–2 Hz FS7 187 vs
us 137; **2–5 Hz us 144 vs FS7 84**; 5–15 Hz FS7 18 vs us 9 (our 5–15 Hz floor is 2×
theirs: 0.18 vs 0.096 µm/s); 1–15 Hz FS7 147 vs us 40. True peak ground velocity (FS7)
35 µm/s, mostly 1–2 Hz, ≈ 3×10⁻⁵ g, ~30× below felt.

**`refstation.py` window fixed.** It used a fixed +14..+60 s box, so at 240 km it caught P
and missed S (+64 s). It now uses P − 2 .. S + 22 s (iasp91, the harvest box), with the
epicentre from `--lat/--lon` or a USGS lookup; `--fixed-window` reproduces the old one.
It also now parses arguments (`--help` crashed). Pinnacles: 3.89× RMS (old box 3.66×).
**The M2.0 Glen Ellen "nonsense 0.88×" was the window, not the reference floor**: at 10 km
S arrives at +3.4 s, so the old box was all coda. In its own window FS7 reads 2.45 µm/s and
the ratio is **2.97×**. Five anchors: median **3.21×** (was 3.26×), spread **2.86–4.46×**
(was 0.88–4.49), mean 3.53×. `PROVISIONAL_FACTOR` stays 3.20. `refstation_compare.py`
already used the event's own box and needed no change.

## 📝 EVERY RECORD-HOLDER HAS A WRITE-UP (2026-10-28, same day)

**Charles: "Why not write them all up?"** Three stellar cards were showing "not been
written up yet". Now none are. All three rendered from the day-files with
`quake_share.py` + `catch_audio.py`; numbers from `confirmed.json`, pi5 `events.log`
and the USGS event pages.

- **M4.4 off Ferndale, 2026-08-31 (443 km, furthest recorded).** Written with its caveats
  in the card: snr 2.9 (kept in by hand, not in fit), on the clock twice (Pn +62 vs
  +61.0, Sn burst +110–115 vs +109), 11.4 s sustain, but **ambiguous by the current
  eventcheck null (30/589, p = 0.05)**, 20× below textbook, detector silent. "If one
  event on this page is wrong, it is this one." Plus the relocation story.
- **M2.6 under Santa Rosa, 2026-09-16 01:40 (11.3 km, closest at M2.5+).** `nc75436337`,
  10.2 km deep, 4.6 km across; 557 µV in 1–15 Hz (1,923 unfiltered), snr 161, p = 0.965
  pushed; **felt by 171 (CDI 2.7 → MMI III)**, added to `FELT`. The geometric twin of the
  08-29 M1.8, with the same early P (+1.5 s vs 2.2 predicted) — second deep ray that
  says the 5.19 km/s was fitted on shallow paths. NP.1835 ratio 0.87× (ref_ok).
- **M1.1 near Kenwood, 2026-10-11 (7.2 km, closest of all).** `nc75447796`, 1.7 km deep;
  91 µV unfiltered / 32 µV in band, snr 23, +0.32 dex (2× above textbook, shallow and
  close); P at +1.4 s exactly as predicted. **Triggered (ratio 363) but p = 0.637, below
  the 0.7 push bar — no notification.** A real event scored a coin-flip; kept in the
  card as a miss to remember at the next retrain (open thread 4).

**Stale superlatives retired** in six older cards (San Leandro "still the furthest in the
calibrated range", Petrolia "the furthest catch", Alameda "furthest still inside",
M1.8 "the closest catch", M1.4 "the closest of all", Larkfield "closest sizeable") — each
now says *at the time* and links to what beat it. `stellar()` computes the titles, but
the prose underneath was hand-written and three of these had been wrong for weeks.

⚠️ `dashboard/catches.py` is now **1,221 lines**, past the 1,000-line mark: the `CATCHES`
prose list is most of it. The obvious split is `catches_text.py` (the dicts) from
`catches.py` (the logic). Not done today; flagged.

## 🏜️ GERLACH, AND THE SLOT THAT CLAIMED 354 km (2026-10-28, same day)

**Charles: "So why don't we write up the M3.8 20 km WSW of Gerlach, Nevada?"** The
Catches page's "furthest in the fit" card was showing it, unwritten, at 354 km — while
the map said 226.5. Three things came out of looking.

**1. It is a real catch, Petrolia-class.** `nn00924508`, 2026-09-16 07:17:25.9Z, Mw 3.79,
7 km, 354 km NE across the Sierra and into the Basin and Range. Harvest (1–15 Hz): peak
2.6 µV, snr **3.6**, sustain 5.0 s, residual −0.92 dex. `eventcheck` in 2–5 Hz: energy on
at +50 s against iasp91 Pn +50.1, peak +59, **5.3× for 6.6 s, 0/609 noise windows reach
it, p = 0.002**, a small rise near S (+89). Same band dilution that hid Ferndale: ten
hertz of empty band averaged in. Written up (`2026-09-16-m3.8-gerlach.png`, clip), with
the honest note that it complicates the Tahoe card's "the Sierra transmits": same range,
128 km further, 8× below textbook. Also the swarm context — a dozen Gerlach events
09-14..10-13 including an M3.3 on 09-14 (snr 0.94) that was NOT seen, so the threshold at
350 km sits between M3.3 and M3.8.

**2. The slot bug.** `stellar()`'s "furthest in the fit" took the furthest event with
`in_fit`, which only means "not in `EXCLUDE_FROM_FIT`", i.e. the snr ≥ 3 confirmed bar.
The map's reach uses snr ≥ 5 (the 2026-09-08 rule). Fixed: the slot now requires snr ≥ 5,
so it agrees with the dashed circle (Tahoe). Gerlach stays in the table and in the
calibration average, where one weak member is harmless.

**3. Ferndale had silently left the record.** The USGS relocated the 2026-08-31 M4.4:
origin 08:36:48 → **08:36:43.9**, 402 → **443 km**. `EXCLUDE_FROM_FIT` keyed on the old
origin string, and `catches_data.py` admits excluded rows by that key, so the relocated
row (snr 2.9, below the confirmed bar both before and after) simply vanished from
`confirmed.json`, and "furthest recorded" passed to Gerlach with no one deciding it. The
new key is added alongside the old. The arrival still fits after relocation: the +55.8
to +57.8 s onset measured against the old origin is +60 to +62 s against the new one,
with Pn predicted at +61.0. **But the current `eventcheck` null (900 s noise, 600 s
after) calls it AMBIGUOUS at both locations: 4.2× for 7.2 s in 2–5 Hz, 30/589 windows
reach it, p = 0.053.** The 09-06 entry's "LIKELY DETECTED at 2–5 Hz" was under the
earlier null settings. Ferndale keeps its place as "furthest recorded" on the strength
of the arrival time and the sustain, as before, and this caveat now sits beside it here.
It still has no write-up on the page.

## 🔇 THE ALERT THAT NEVER ARRIVED: CATCHES FROZEN FOR FIVE WEEKS (2026-10-28)

**Charles: "It seems like the Catches never updates on its own. Should it?"** It should,
and it had not since 2026-09-20. The weekly re-harvest (`analysis/reharvest.py`, launchd,
Sundays 09:15) ran on 10-11, 10-18 and 10-25 and refused to publish every time: the
**M3.3 near South Lake Tahoe of 2026-10-02** (`nc75442791`, reviewed Mw 3.27, 10.9 km,
226.5 km hypocentral) moves the validated range **98.2 → 226.5 km, 2.31×**, and the
reach gate allows 1.5×. The gate worked exactly as written. The alert did not:
`"reharvest BLOCKED — needs a look"` has an em-dash, urllib encodes HTTP headers as
latin-1, the `UnicodeEncodeError` was caught by the "a failed notification must never
fail the run" guard and logged as `ntfy failed (ignored)`. Three runs, three silent
refusals, and the log sat in `~/Library/Logs/seismo-reharvest.log` where nobody reads.
(Two earlier runs, 09-27 and 10-04, refused on a dirty working tree — same silent path.)

**The event is real, and it is the best far catch in the record.** Rendered from the
day-file (`dashboard/catches/2026-10-02-m3.3-south-lake-tahoe.png`, −10..100 s so the S
is in frame): impulsive onset at +34 s against iasp91 Pn at +34.2; peak 32 µV at +35.1 s;
the envelope rises again at +64 s against Sn 60.4 / Sg 63.9. The pi5 detector triggered at
10:00:45 UTC, the second Pn was due, and the classifier scored it **p = 0.999**. Harvest
row: snr 19.6 (median-window rule), sustained 5.3 s, `lo_hi` 9.4, `far_implausible` 0,
**residual −0.079 dex** — it arrived at textbook amplitude, where Petrolia (319 km) read
−1.12 and Ferndale (402 km) −1.43. So unlike those two it is **in the fit**, and the
dashed circle on the map is now drawn from it. Path is the plausible reason, not a
measured one: Tahoe is ENE across the Sacramento Valley and the Sierra batholith (high Q);
Petrolia and Ferndale came through the Coast Ranges and the triple junction. Two events
are not a study; it is the first hint that reach here depends on direction.

**What changed (`79118b8`, data in `9bd4b59`):**
- `ntfy()`: a non-ASCII title is RFC 2047 encoded (`=?utf-8?q?...?=`, which ntfy reads)
  instead of raising.
- `check_gates()`: a reach **increase** is admitted when the row that sets it is
  *unmistakable* — snr ≥ 10, sustain ≥ 3 s, `far_implausible` clear. Both bars are well
  clear of every false far-field candidate on record (Toms Place spike 1.35 s; Nevada
  M3.4 snr 3.5). Decreases and marginal increases are refused as before.
  `detection_map.calibrate()` returns `reach_row` so the gate can look at the event.
- Catches: Tahoe written up and featured; marked felt (at Tahoe). Clip rendered.
- Then `reharvest.py --days 30` run by hand: **58 → 95 confirmed, reach 98.2 → 226.5 km,
  deficit −0.218 → −0.189 dex**, published, pi5 autodeployed, apps02 deployed, and the
  "published" ntfy went out (no `ntfy failed` in the run log).

**Lesson, for the next silent failure.** "Best effort, never fail the run" is the right
policy for a notification and the wrong policy for the *only* signal a human gets. A
blocked publish that cannot alert should have a second channel — at minimum the gate's
refusal should leave a marker the dashboard can show (BACKLOG). The Catches page now
also carries the story on the Tahoe card, because the gate blocking a genuine catch for
three weeks is a better lesson than the catch itself.

## 🌎 FIRST TELESEISM: THE M7.7 PANAMA P WAVE, AT 5,409 km (2026-10-09)

M7.7, 12 km WSW of Pitaloza Arriba, Panama, 17:56:06 UTC, 12.6 km deep. **5,409 km,
48.6°.** iasp91 P at 18:04:49.5Z. **We recorded the P wave**, and nothing else from it.

![Panama P](reports/teleseism-2026-10-09-m7.7.png)

`analysis/teleseism_p.py` (new). Every number is a ratio to the station's own
pre-event level (median of 30 s windows, P−600…P−30), so no calibration is involved:

| band, Hz | ours P0–30 | **ours P+25…85** | ours surface | HOPS P+25…85 | HOPS surface |
|---|---|---|---|---|---|
| 0.05–0.1 | 1.13 | 1.00 | 0.95 | 269 | **323** |
| 0.5–1.0 | 1.24 | 1.68 | 1.01 | 10.5 | 1.09 |
| 1.0–2.0 | 0.99 | **1.09** | 1.00 | 12.3 | 0.98 |
| 1.15–2.0 | 1.53 | **2.33** | 1.02 | 10.9 | 1.10 |
| 2.0–5.0 | 1.04 | 1.14 | 1.11 | 3.0 | 1.30 |
| **0.5–1.6, 0.98–1.10 notched** | 1.37 | **1.98** | 1.01 | 10.6 | 1.10 |

- **Null:** the same P+25…85 statistic every 2 min across the day-file, ±1 h excluded:
  **n = 639, p99 1.10, max 1.14. None reach 1.98.**
- **Reference:** BK.HOPS (broadband, 60 km N) rises in the same 10 s bin. The 10 s
  envelopes over P−60…P+300 correlate at **r = 0.74**. Both stay up for ~150 s through
  PcP and PP, then decay together. So it is not a truck past the garage.
- **Surface waves: nothing**, exactly as the 08-13 entry argued. HOPS has them at 323×
  in 0.05–0.1 Hz; we read 0.95×. The f² roll-off is real and absolute.

**What the 1.04 Hz line was hiding.** The first look at 0.5–1 Hz gave 1.68×, and 1–2 Hz
gave nothing. The 0.5–1 Hz pre-event trace is nearly a sinusoid: our 1.04 Hz electronics
line, ~680× the 0.4–1.5 Hz spectral median, is the noise floor in any band that contains
it. Exclude it (1.15–2 Hz) and the same P reads 2.33×. Notch it out of 0.5–1.6 Hz and it
reads 1.98× against a tighter null. That moves the line from cosmetic to costly (open
thread 6).

**What this overturns.** STATUS-ARCHIVE 2026-08-13 said "TELESEISMS ARE STRUCTURALLY
IMPOSSIBLE HERE" and "more than ~1,000 km away we will not see it, however large". That
was measured on one M5.5 at 4,438 km. Its physics was right for surface waves. The error
was "however large", which generalised one event's size into a property of the band. That
heading is now struck through and amended in place, original text kept. This is
`CLAUDE.md`'s *failure is never proof of impossibility*, with the counter-example
arriving 8 weeks later.

**The boundary of this claim:**
- **n = 1.** The 0.5–1.6 Hz band and the 0.98–1.10 Hz notch were chosen AFTER looking at
  this event. The plain 0.5–1 Hz first look (1.68×, also past every null window) is the
  number that was not tuned. The next teleseism tests the band; it was not used to pick it.
- Daytime, 11:05 PDT, a weekday. A quiet night would have a lower floor.
- One azimuth (SE, through the Cocos plate). **Magnitude threshold bracketed at
  M6.6–7.7** for ~48°. The M6.6 aftershock (20:25:39 UTC, 14 km W of Río Grande, 5,345 km)
  was **not seen**: 0.98× in the same notched band and window, with the same pre-event
  floor (20.3 vs 20.0 counts) and 441 of 655 null windows ≥. HOPS had it at 3.65×, against
  10.6× for the M7.7. Scaling our M7.7 signal by that ratio (in quadrature) predicts
  ~1.15×, which is just above our p99 of 1.11, so the miss says the threshold is near or
  above M6.6, not far below it.
- Not varied: window lengths (10 s envelope, 60 s test window), null stride, filter order.

**Next:** run `teleseism_p.py` over every M6.5+ at 30–90° since 2026-07-20 to find the
magnitude threshold. That needs only the day-files from pi5 and the USGS catalogue.

## ⚡ A POWER CUT, AND THE ARCHIVE THAT DIDN'T COME BACK WITH IT (2026-10-03)

~50 min outage this morning; every host rebooted at ~06:36 PDT. The station recovered on
its own (chrony stepped the fakehwclock time +4744 s two seconds into the recorder's
start; `resyncs 1`, clean since). **pi5 did not**: the cut tore the tail of today's
archive day-file -- four zero-filled records -- and `udp_collector._load_seen` raised on
them inside `_handle_record`, so every live record from 06:37 to 09:48 PDT was counted
`bad` and dropped while re-reading 24 MB per record (3 h 11 min CPU in 3 h 36 min). The
log showed only a climbing counter.

- Trimmed the four records by hand (backup `~/SS.OAKM1.00.EHZ.D.2026.276.mseed.pre-truncate-bak`
  on pi5), restarted; then fixed in code (7cecfe5): record-by-record load, trim an
  unreadable tail, skip+report mid-file, log the first instance of each ingest error,
  `rsync --partial` on backfill.
- **Archive gap 13:13:47Z -> 16:48:05Z is still open.** The data is on the station's own
  day-file; backfill can't fetch it because the station link came back sick (ping from
  pi5 avg 1.5 s, max 4.8 s; 3 ms to pi3chrono) -- the Ethernet bridge's Wi-Fi hop, not the
  Pi, which is idle. Power-cycle/re-seat the bridge; the hourly backfill then fills it.
- Unchecked: whether the station day-file holds a few records stamped with the pre-step
  clock (~12:17Z). The recorder's resync suggests not.
- `dokku-redeploy` failed for 4 apps at boot; the seismo dashboards are up, others not checked.

## 🏷️ MAGTAG: A HELICORDER YOU CAN CARRY (2026-09-25)

Adafruit MagTag (296×128, 4-grey e-ink, 4 buttons) as a portable display. The device is
dumb: `magtag/code.py` fetches a finished BMP from `/magtag/heli.bmp` on the public
dashboard (any Wi-Fi works; there is no path into the LAN), blits it and refreshes every
5 min or on a button press. All layout is in `dashboard/magtag.py`: the same 15-min
envelopes the big drum uses, re-binned into six 1-hour rows of 2 px columns (~26 s
each), ~3 mm bold text -- the first cut (twelve rows, 9 px text) was sized for the pixel
grid, not the 67 mm panel, and was unreadable on the device. Local time, local >15 Hz activity in light grey, USGS carets in dark grey.

- **The scale is keyed to the RE-BINNED columns, not the interval `env`.** A 13 s column
  extreme runs several times the median excursion, so the big drum's scaling filled every
  daytime row solid. `SEISMO_MAGTAG_ENV_FRAC` (0.12) is the knob.
- **It passes the only test that mattered:** the 2026-09-03 M3.5 renders as an
  unmissable bar in the 10:00 row (`reports/magtag-heli-m35.png`, 3× preview).
- Render 0.2 s, cached on the newest envelope file. **Running on the hardware 2026-09-25**
  (CircuitPython 10.3.1; the drive is relabelled `MAGTAG`; the old CP 7.3.2 app is
  backed up in `~/Backups/magtag-circuitpy-2026-09-25`).
- **Flashing trap:** this 2020 board shipped with a TinyUF2 that crawls at 4 KB/s on
  this Mac and never finishes a UF2 copy. The fix was esptool over the ROM
  bootloader (Boot0 + Reset): CP's combined `.bin` at 0x0, then **TinyUF2 0.35.0's
  `tinyuf2.bin` at 0x2d0000**. The old TinyUF2's header leaves max-chip-rev at 0, which
  the new IDF second-stage bootloader refuses, so the board hangs with no USB at all.
  After that, UF2 copies work (the macOS `fcopyfile` I/O error at the end is the
  board rebooting, harmless).
- **All four pages live (2026-09-26)**, `dashboard/magtag_pages.py`, one route
  `/magtag/{page}.bmp`: **A** helicorder; **B** stats (live/age, 1–15 Hz noise vs a
  0.8 µV quiet night, last trigger + p_quake, newest USGS quake worth seeing); **C**
  weather (Open-Meteo, no key, US units by request; garage barometer as STATION
  pressure, ~0.5 inHg under a weather report, with a 24 h trace); **D** last quake
  (newest confirmed catch at SNR >= 5, or a 24 h USGS strong/likely), 2 minutes of
  envelope around P with local >15 Hz activity greyed and kept OUT of the scale -- the
  first render of today's M2.3 near Orinda let a garage burst 55 s later set the scale
  at twice the quake. Repeat-press of the current page's button = white light, 10 s.
- **Found on the way:** `/env-data` had been returning `{}` on BOTH dashboards since the
  CLUE node grew burst columns (db2caad) -- `_env_now()` wanted exactly 8 fields.
  Fixed to >= 8.
- **Battery (estimated, not measured):** the always-on firmware is <1 day on 420 mAh;
  deep sleep (250 µA measured by Adafruit) + ~0.2 mAh a wake gives ~6 d at 5 min,
  ~2 wk at 15 min. The MagTag is back in production (2025 Edition, SSD1680, CP 10+).
- **Deep sleep built 2026-09-27**, 5 min refresh: timer wake = refresh + sleep (~4 s
  fetch over HTTPS); button wake = act, stay up 10 s, sleep. A failed fetch leaves the
  panel alone (sleep blanks the in-memory bitmap) and flashes red on a press.
  Battery life still an ESTIMATE -- on USB, CircuitPython only pretends to sleep.
- **Timer wake is a glance then the weather (2026-11-18):** helicorder, deep sleep
  `SEISMO_FLIP_S` (30 s), weather, then the full `SEISMO_REFRESH_S`; the step rides in
  `sleep_memory[1]`, a button press abandons it. Verified on the device over serial.
- **Times on the panel are absolute** ("as of 13:21", "at 10:41"): Charles called
  "Live, 7 s behind" false advertising on a display that holds a render 5 min.

## 🧒 STATION #2 DECIDED: A CLONE, BURNED IN AT HOME (2026-09-25)

**Charles is building a second station for the grandkids in Portola Valley, hand-off end of
October to Thanksgiving.** Plan in [`doc/station2.md`](doc/station2.md). The decision was
option 1 of four: **build the clone and run it at Oakmont first**, not deploy straight to a
house nobody can visit.

**The real argument is not the hand-off.** Two stations **122.6 km apart turn a range-finder
into a locator** — today every catch is a radius from S−P with direction taken on the
catalogue's word, and two radii intersect. Their site is **3.7 km off the San Andreas trace**,
with Hayward at 41.8 km and Calaveras at 76.6 km between the two stations, so most regional
events would land inside both ranges at once.

**Their fault will be nearly silent, and that is the lesson.** The Peninsula segment ruptured
in 1906 and has been close to aseismic since; the station will be fed by Hayward and Calaveras
at 42&ndash;77 km instead. The noisy fault is the far one and the quiet one is under the house.

**A clone, deliberately, not the better design.** `amateur-network-brief.md` has a nicer
station (RP2040, fibre, battery, no radio). It is not what goes to a site we cannot reach: the
dominant risk is a small failure with nobody on hand and a two-hour drive, so the hardware
should be the stack whose every failure mode has already happened in our own garage. Identical
also keeps the site comparison clean — any Oakmont-vs-Portola difference is the ground, not
the gear.

**The home phase has three jobs, and two only exist there.** Prove the two-station data plane
and second identity (the dashboard renders ONE identity from env today — that is the largest
software item); **measure instrument-to-instrument scatter, which settles this morning's 3.2×
question** (two identical instruments on one slab: both low ⇒ not that unit, it is the site or
the response model; they differ ⇒ unit variation after all — a discriminator we do not have
today and get free); and burn the hardware in.

⚠️ A co-located twin validates plumbing and instruments, **not geometry** — no baseline, so
locating cannot be tested until it moves.

**Long poles, both cheap to start:** the **ISC station code** (OAKM1's took 2026-09-02 →
09-24, with a chased follow-up and a change of officer — send it in October) and the
**calibration injector**, which should work before this leaves the garage, because a station
nobody can visit is the worst possible place for a guessed f0 and zeta.

**Charles has two spare 4.5 Hz geophones** (2026-09-25), so the sensor is in hand and nothing
waits on a boat. They are almost certainly the field rig's pair — spending one here downgrades
MASW, which needs more than one. Cheap to reverse, but it should be a decision.

## 📌 THE RE-SEATING MOVED A LINE, AND THAT NAMES IT (2026-09-25)

**The handling did not move the floor.** Quiet window 07:00&ndash;12:00 UTC, geophone back
since 2026-09-25T05:21:34Z: 1&ndash;15 Hz robust RMS **0.88 &rarr; 0.84 µV**, band ratios
0.98 / 0.98 / 0.98 / 0.96 / 1.12 against jday 266, and 0.97 / 0.93 / 0.94 / 0.89 / 1.05
against jday 265. So **no amplitude boundary** — the instrument reads the same after being
unplugged for 23 h and set back down.

**But a strong narrow line moved, and stayed moved:**

| night | state | peak | prominence | line amplitude |
|---|---|---|---|---|
| 264 | geophone, before | 16.617 Hz | 131× | 0.279 µV |
| 265 | geophone, before | 16.617 Hz | 146× | 0.292 µV |
| 266 | geophone, before | 16.633 Hz | 87× | 0.235 µV |
| **268** | **after the swap** | **16.717 Hz** | 111× | 0.215 µV |

Three nights parked at 16.617&ndash;16.633, then **+0.09 Hz (+0.55 %)**, with the harmonic
going 33.23 &rarr; 33.40 and the strength comparable. It did not appear or vanish; it
shifted.

**That identifies it as mechanical**, which is new: 16.6 Hz was not in the line catalogue
at all. An electrical line does not care that the sensor was lifted off the slab and put
back; a resonance involving the geophone and its coupling shifts exactly like this when
the seating stiffness changes a fraction of a percent. `analysis/epochs.py` gets a
BOUNDARY tagged **`noise` only, not `amplitude`** — narrow-line structure is not comparable
across the re-seating, band powers are.

**Caveat, stated because it is one night.** Three before, one after. A 0.55 % shift could
also be a machine somewhere running at a slightly different speed. The claim is cheap to
check: if 16.717 Hz holds over the coming nights it is the mount; if it wanders back it was
never ours. Re-run `analysis/night_compare.py 266 <jday>`.

## 🔇 THE SHORTED DAY, COMPLETE: THREE ANSWERS AND A SHARPER QUESTION (2026-09-25)

**The shorting box ran 23 h**, 2026-09-23 22:54 PDT to 2026-09-24 22:21:34 PDT (the swap
transient is unmistakable — 78 mV against a 1.2 µV floor). `analysis/epochs.py` MASKED is
closed to 06:00Z, covering the ~35 min settling; the site notice is down.

**1. The pre-registered gate: 4.72 dB — AMBIGUOUS.** Condition 2 of the `harvest_events.py`
band rule is not satisfied, and per `floor_verdict.py`'s own instruction no verdict changes
and no sub-band gets hunted for a better-looking number. 32 % of quiet-night 1–15 Hz power
is the instrument (0.499 µV shorted against 0.881 µV live).

**2. The 1.05 Hz line is electronics, beyond argument** — 184–399× prominence in every hour
of a day with no sensor in the circuit.

**3. The heat-pump lines arrive through the GEOPHONE — measured, not inferred.** This is the
one that nearly went wrong twice. The obvious test with the sensor gone is "do the
41/40.6/37.65/19.3/20 Hz lines survive?", and `floor_diurnal.py` first printed **"ABSENT →
vibration path"** over a span running 22:55–06:55 PDT, when the compressor had never
switched on. Charles killed it in under a minute. The second attempt gated on an env-node
temperature threshold and passed five hours whose *reference* prominence was 1.3–5.1× — the
same error, better dressed. Three witnesses were measured and all three rejected: the env
accelerometer spans **1.03×** across a whole day (it cannot feel the compressor); absolute
`temp_C` is dominated by BMP280 self-heat so no threshold transfers between days; the
within-day delta overlaps (+2.67…+4.25 °C when on, +3.46 °C reached when off).

The resolution was Charles's, and it was that the data already existed: *"The compressor ran
plenty of times today. If it spikes noise, you should be able to see it."* The box had been
in for 23 h across a **31.9 °C** afternoon while a forced-compressor protocol was being
designed to trigger something that had already happened repeatedly. Result: **the prominence
never exceeds 1.5× in ANY of the 23 hours**, against 292× / 180× / 69× / 60× / 19× on the
geophone-attached reference day — **line power down 32.3 dB**. `floor_diurnal.py` now has a
whole-span verdict path, which outranks a declared window because it asks "is there *any*
hour?" rather than "did it show in the twenty minutes we watched?".

**And the sharper question.** The instrument's own floor swings **3.71 dB at 8–15 Hz** over
the day with nothing plugged in. Thermal is excluded by magnitude — Johnson noise goes as
√T, so a 20 °C garage swing buys 0.29 dB and 3.71 dB would need **404 °C** at the front end.
The heat pump is now excluded by measurement. Whatever moves it is unidentified.

**New and unexplained:** **1–3 Hz runs backwards from every other band** — highest in the
morning (0.517 µV at 08:55 PDT), lowest mid-afternoon (0.378 at 15:55), anti-correlated with
temperature where 3–8, 15–30 and 30–45 all correlate. Two mechanisms, not one.

**Still owed:** an `epochs.py` BOUNDARY row for the handling, *only if* the settled live
floor differs from before the box went in — that comparison needs a quiet night with the
geophone back, so it is tomorrow's, not tonight's.

## 🌡️ THE SHORTED FLOOR HAS A DAILY CYCLE, AND THE OBVIOUS TEST HAD NO WITNESS (2026-09-24)

**The shorting box stays on for a full 24 h**, to 2026-09-24 22:55 PDT (05:55 UTC on the
25th), instead of coming off this morning. `analysis/epochs.py` MASKED stays open until
then; the notice stays up; Friday's 0.6 ft short-cable measurement is unaffected.

**Why extend: the instrument's own floor moves with the time of day.** Same shorted
configuration, `analysis/floor_diurnal.py --hours 8.5`, hour by hour: the swing is 0.65 dB
at 1–3 Hz, 0.82 at 3–8, **2.88 at 8–15, 3.41 at 15–30, 2.08 at 30–45**. Quietest at 09Z,
loudest at 13Z. There is no sensor in the circuit, so this is the electronics plus the
installed cable and nothing else.

**It is not temperature, by three orders of magnitude.** Johnson noise goes as √T in
kelvin, so a 20 °C garage swing buys 0.29 dB. Reaching the observed 3.41 dB thermally
needs 632 K = 359 °C at the front end. Whatever moves the floor between 02Z and 07Z local
is coupling, not thermal physics — a second line of evidence pointing where the
unexplained ~128 nV/√Hz in 3–7 Hz already pointed.

**And then the interesting failure.** With the geophone gone, the free test is whether the
heat-pump lines (41/40.6/37.65/19.3/20 Hz) survive — present means electrical coupling,
absent means they arrive through the sensor and `CLAUDE.md`'s attribution stands. The
script printed **"ABSENT → vibration path"** and Charles killed it in under a minute: the
span was 22:55–06:55 PDT, the coolest hours of the day, and **the compressor never ran.**
Absence while the source is off is not absence.

The second attempt gated the verdict on an env-node temperature threshold fitted to a
reference day — and passed five hours whose *reference* prominence was 1.3–5.1×, i.e.
hours the AC did not run either. The same error in better clothes.

**Three witnesses measured, all three rejected:**

| witness | measured | verdict |
|---|---|---|
| env node `az_rms_ms2` | 0.02020–0.02080 m/s² over all of 09-23 — **1.03×** range; corr with the lines +0.11 | the Clue's IMU cannot feel the compressor |
| `temp_C`, absolute | BMP280 is dominated by board self-heat (`env_node/clue/code.py`: deltas only) | a threshold does not transfer between days |
| `temp_C`, within-day delta | AC-**on** hours +2.67…+4.25 °C above the daily min; AC-**off** hours reached **+3.46** | distributions overlap; cannot resolve the duty cycle |

**So there is no passive witness once the sensor is out**, because the only reliable
indicator the compressor was running *was* the lines. The test has to be controlled:
`floor_diurnal.py --on HH:MM-HH:MM` takes operator-declared UTC windows in which the
thermostat was deliberately driven, and without one the script now prints **UNTESTED**
rather than a verdict. The weaker fallback matches clock hours against a geophone-attached
reference day (jday 266 ran the AC at 03Z, 04Z, 21Z, 22Z, 23Z — 292×, 180×, 19×, 60×,
69×) and labels itself contingent.

The 24 h span covers all five of those reference hours, which is the second reason to
leave the box on.

**Also settled, and it cuts the safe way:** prominence is a ratio against the local
background, and the shorted background is ~5× below the live one, so an unchanged line
reads *higher* when shorted. `floor_diurnal.py` therefore reports absolute peak
(µV)²/Hz beside the ratio. The same artifact explains the 40.0 Hz mains alias looking
weaker on the 09-23 afternoon (3.7×) than overnight (39.7×): the background rose, the
line did not.

## 🔌 THE FLOOR TEST GETS A BOX, AND THE BOX IS ALSO A CABLE TESTER (2026-09-22)

The shorted-input floor test is next, ahead of soldering the injector, for a reason that
is condition 2 of the pre-registered band rule (`harvest_events.py:97`) — the only thing
on the list with a deadline — and it costs a night that was not being used otherwise.

**⚠️ CORRECTION, same day.** This entry first argued the test was urgent because it was
"a one-way door": once the injector is inline, electronics-and-cable-without-injector
supposedly stops existing. **That is wrong, and Charles caught it.** The injector is an
inline box with an XLR at each end; unplug it and the long cable's male end goes straight
into the Pi's chassis female — a configuration this same session had already worked out as
the quarterly ladder's optional fifth state. The state is reproducible any night. What
cannot be reproduced is measuring it *in September*, which is true of every measurement
and is exactly what a quarterly series is for. The urgency was invented; the real reasons
are duller and sufficient.

**Charles's call: a printed box, not the BACKLOG's $5 bare plug**, so the installed cable
is inside the measurement. Correct, and it is the *more* correct instrument for the gate:
the gate asks whether the sub-corner band is quiet or deaf, which is a question about the
**operating** floor, and the operating floor includes 10 m of cable. `parts/shorting_box.py`
— five-sided shell, open bottom, one `NC3MD-L-B` with pins 2–3 bridged, pin 1 unconnected.

Three things fell out of it, none of them choices:

- **The gender is forced.** The mic cable is female→male and the sensor case carries a
  chassis male, so whatever replaces the geophone is male too. Nearly got this backwards.
- **The connector is at 32 mm above the slab, matched to `geophone_case.py`'s
  `floor_th + 24`.** A dangling plug re-routes the last stretch of cable, and cable pickup
  is the thing being measured. Matching removes that variable for the cost of some plastic.
- **The plain indoor `NC3MD-L-B`, not the sensor case's IP65 `NC3MDX-TOP`** — so it is the
  standard D-series cutout `xlr_coupon.py` already validated. No new coupon, no DXF.

**It is also a cable tester**, which is Charles's point and the reason to build it
properly: any female→male cable plugs into it at one end and the Pi at the other, so the
archive becomes the instrument and cables can be compared by swapping them. It is
additionally the fixture that turns injector bring-up stage 1 into a **paired**
differential — same box, same electronics, one variable — rather than a cross-day
comparison of live noise floors against weather.

**Keep the bare plug too.** Box = electronics + cable, and answers the gate. Plug at the Pi
= electronics alone, and attributes any excess to the cable. Complementary, not redundant.

**The hollowing extrude shipped without `Mode.SUBTRACT` and the part came out solid** —
144 cm³ of PLA in a 150 cm³ bounding box. Caught by probing the exported mesh rather than
by looking at it, which is the second time that check has earned its place. Now 36.9 cm³,
watertight, every bore confirmed open by point containment, engraving cut and the roof
intact beneath it.

## 🔌 THE INJECTOR HAS A SCHEMATIC, AND THE DATASHEETS MOVED TWO NUMBERS (2026-09-21)

Parts are in hand, so the order was schematic first, box second — the box's interior
comes out of the finished board anyway.

**`doc/calibrator.svg`**, generated by `doc/calibrator_schematic.py` the same way
`rev2-frontend.svg` is, so it cannot drift from its description. The drawing's one job
is the dashed red isolation barrier: control left, coil right, and the only things
crossing are the two PhotoMOS, with 5 kV and no galvanic path. **`doc/calibrator-build.md`**
carries it, plus board layout, solder order with a check at every step, flashing, and
bring-up.

**Both pinouts were read off the datasheets rather than recalled**, because this is a
drawing somebody solders from. Worth it: the LM4040's TO-92 drawing in SNOS633K is a
**bottom** view, which is exactly how that part gets fitted backwards.

**Two corrections came out of doing the arithmetic:**

- **R1/R2 are 180 Ω, not the BOM's 330 Ω.** ATtiny85 `V_OH` is 2.5 V min at −5 mA and
  V_CC = 3 V (Table 21-1), and the AQY212EH is only *guaranteed* to turn on up to 3.0 mA
  of LED current. At 330 Ω on an aged 2.7 V cell that is 2.6 mA — under the bar. The
  failure mode is a box that quietly stops calibrating as its cell ages, which is the one
  failure a calibration monitor must not have. At 180 Ω it is 4.8 mA at end of life, and
  it costs ~6 mAh/year against a budget the watchdog dominates (sleep is **10 µA max** per
  datasheet, not the 5 µA assumed, so ~4 years typical rather than ~5).
- **The 22 µF does not hold the rail through a pulse.** 500 ms at 6.5 mA is 3.3 mC; the
  cap holds 66 µC, 50× short. The *cell* supplies the burst through its own ESR, so cell
  A's life is set by ESR rather than capacity — worst case being the shunted burst, where
  both LEDs are lit at once. Practical upshot for the acceptance test: **if bursts go
  flaky, suspect the cell before the firmware.**

**Two open questions closed, with numbers rather than opinions.** "Injector mid-cable vs.
shunt at the board end" was never a conflict — `rev2-frontend.md:233` gives cable
resistance as its reason, and 0.5–1 m is a fraction of an ohm against 375, under 0.3 % of
ζ. And the 249 kΩ + LM4040 path that sits across the coil permanently costs 0.15 % of
signal and contributes 0.1 nV/√Hz. **But it is open at the holder with cell B out**, so
it is stage 2 of bring-up that tests it, not stage 1 as the BOM claimed — a narrowing of
that claim, not a change to the procedure.

**The box: 138 × 78 × 45 mm, and not one of those is a preference.** 45 tall because a
D-series flange needs a 38 mm pad and a pad needs a wall to sit on; 138 long because two
XLRs facing each other eat 2 × 32 mm before the board gets any interior; 78 wide because
the 1/4" jack and the button intrude ~20 mm, which is why the board is offset to −Y —
which in turn leaves the −Y wall free for the cell holders. Tray plus flat lid, so every
cutout is in the tray and the piece you reprint is never the one you already got right.
The XLR cutout is `xlr_coupon.py`'s validated geometry reused, not re-derived.

**Verified by probing the exported mesh, not by trusting the volume:** watertight,
90.6 cm³, and every bore confirmed open by point containment. A watertight solid of the
right volume can still have a blind hole.

**Not validated, and flagged in red on the drawing:** the 1/4" jack bore (10.0, derived
from the 3/8"-32 nominal) and the button bore (12.0, assumed). Both are drillable in 3 mm
of PLA behind a ~14 mm flange — but **confirm the button's actual thread before printing**,
because a 16 mm button is a reprint rather than a drill.

## 📏 THE MAP SAID 58, THE PAGE SAID 38 (2026-09-21)

The 09-20 re-harvest (`924ef40`) committed the regenerated
`detection-range-map.png` — 58 confirmed, validated to 98 km — but left
`detection-range-map.json` uncommitted in the working tree. The **/range** page reads its
headline numbers from that JSON at runtime (`dashboard/catches.py:350`), so the deployed
caption said **"38 of them, out to 88.6 km" directly beneath an image whose own legend
said 58 confirmed, validated to 98 km.** That is precisely the
drift the JSON-beside-the-PNG arrangement exists to prevent, and the arrangement only
works if the two files ship in the same commit. (Note for the next reader: the "38
confirmed catches" on **/catches** is a different and correct number — `len(EVENTS)`, the
hand-written catch cards, not the harvest's confirmed count.) Nothing enforces the
same-commit rule today.

**⚠️ CORRECTION, 2026-09-22: that parenthesis was wrong, and it hid a second instance of
the same bug.** `EVENTS` is not hand-written — it is `confirmed.json["events"]`, generated
by `analysis/catches_data.py`. That file had not been rebuilt since **2026-09-07**, so the
published "Every confirmed event" table carried 38 rows and a summary of 36 / 88.6 km,
missing two weeks of events **including the M3.36 Brentwood that now sets the validated
range**. Regenerated: 58 / 98.2 km, 60 rows.

**One root cause for both.** `reharvest.py`'s publish step ran `detection_map.py` and then
`git add`ed the CSV and the **png only** — not the JSON `detection_map.py` writes beside
it, and it never ran `catches_data.py` at all. So the weekly job regenerated an artifact
it did not commit, and left another it never touched. Fixed: the publish step now rebuilds
`confirmed.json` and adds `MAP_JSON` and `CONF_JSON`. **An artifact a script regenerates
but does not commit is worse than one it never touches** — the first looks maintained.

Re-ran `detection_map.py` to verify before publishing: 58 confirmed, reach 98.2 km, site
deficit −0.218 dex — reproduces the committed image exactly.

**The new furthest validated event is the M3.36 9 km SW of Brentwood (2026-09-12) at
98.2 km, snr 12.2** — a comfortable detection, not a marginal one, which is a change from
the 88.6 km M2.29 Alameda it displaces. Headline numbers corrected in STATUS.md and
CLAUDE.md, both of which still said 38 / 88.6.

Station health at the time of writing: mirror age 0.7 s, clock error 0.55 ms, 0 UDP drops
of 1.908 M sent, 146 filled gaps. Nothing wrong with the instrument; this was a publishing
bug.

**Still the #1 open item, untouched since 09-04: the calibration injector.** Parts were
due ~09-09. `calibrator/` has not changed in 17 days, and f0/zeta remain guesses under
every magnitude this station publishes.

## 🔩 THE ADXL355 MOUNT, FOUR COUPONS DEEP; AND THE BSL LIST SAID YES (2026-09-11)

**Priorities from here, Charles's own ordering:** (1) the **calibration injector**,
(2) the **replacement for the CLUE's sensors**. Everything else below is context for when
those are done.

**The strong-motion mount is solved and validated.** `parts/adxl_coupon.py` + a U-shaped
retainer, printed four times. The EVAL-ADXL355-PMDZ has **no mounting holes** (the two
gold pads at diagonal corners are filled vias and photograph exactly like M2 holes), so it
is located by a pocket and held by a retainer bearing on 1.5 mm of bare rim. What each
print taught:

- **rev 1 bound on the corners.** A 0.4 mm nozzle cannot cut a sharp inside corner, so a
  square pocket has ~0.2 mm radiused corners a sharp-cornered PCB cannot enter. Fixed with
  corner reliefs, *not* by loosening the sides — the sides are what buy azimuth
  repeatability across reassembly.
- **rev 2: the back is not flat.** Twelve header pins are soldered from behind and stand
  ~1 mm proud. A trough for them missed the back row.
- **rev 3: stopped guessing where the solder is.** Inverted the floor — DEFINE the bearing
  surface (a 2 mm U-rim on the three non-header edges) and drop everything else away. That
  design stops caring where the obstructions are.
- **rev 4: the pad under the chip fouled joints too.** Deleted, after checking the number:
  20 mm of FR4 bridging its own 16 mm resonates ~800x above the band, so it was never
  load-bearing. "Support the sensor directly" is a sound instinct that does not bind at
  this size.

The right-angle header turned out lucky: the board lies flat, so **Z is vertical = HNZ**.
Fasteners are **3x M1.7 x 5** — chosen from what is in the drawer, after I specified an
M2.5 that does not exist here. The screw offset is now derived from the pocket, because
rev 1's hand-picked offsets put all three pilots 0.875 mm from a wall they had a 1.05 mm
radius to breach.

**The CAD went metric.** `#6` -> `M3` across `dimensions.py` and five parts; it was the last
imperial thing in the repo. Every bore gets smaller and every boss gains meat, so nothing
weakens. ⚠️ The geophone case **on the slab** was built with #6 and keeps them; the model
did not, and that disagreement is flagged in three places.

**Scope decision: the ADXL355 node should absorb the env job.** The CLUE is doing four
jobs and the accelerometer only beats it at one — but that one is **tilt**, and the gain
is not the 4x noise, it is the *mount*: BACKLOG already notes the CLUE "reports the tilt of
a PCB lying in the garage, not of the floor the geophone sits on." Done properly this
retires the CLUE **and** the Pi 4 — the garage goes from five devices to three, which is
why it counts as consolidation rather than sensor hoarding. Run both in parallel first:
loose-PCB tilt against slab-coupled tilt is a one-shot comparison. **BME280 must be 3.3 V**
(a 5 V breakout's LDO dumps its drop millimetres from the temperature sensor — the exact
bias we are escaping).

**⚠️ A doubt filed against the leading suspect for the sub-Hz undulation.** The band is
0.02–0.12 Hz — **periods of 8 to 50 seconds**. Slab and soil have time constants of hours
to weeks, so "thermal settling" cannot be acting as a direct drift. If thermal is the
cause the path must be **creep**: strain accumulating and releasing as discrete
micro-slips. That changes the measurement — the correlate becomes the slab's **dT/dt**,
not its temperature — and it rules out burying a probe deep enough to filter the diurnal
swing out. Reasoning from the band, not a measurement; recorded in BACKLOG beside the env
node.

**BSL seminar list: in, and the reply came from Weiqiang Zhu** — the author of PhaseNet
and QuakeFlow, 2025 SSA Richter Early Career Award. Details and the follow-up rule live in
`Seismo-private` (names stay out of this repo). Homework done there too
(`doc/ml-picking-brief.md`): PhaseNet is 2018 and Zhu is two generations past it; the
publishable genre is **domain transfer onto instruments the models were not trained for**
(PickBlue for OBS, borehole microseismicity, volcano-tectonic). A correction I owed:
**RSDB already exists** — 333k waveforms from 2,400+ Raspberry Shake stations — but its
arrival times were *produced by PhaseNet*, so it cannot measure whether PhaseNet is right
on that hardware, and it is **M ≥ 3.5 only**, above nearly our whole catch list. The gap
that survives is narrow and real: small local events below a 4.5 Hz element's corner.
Zhong et al. 2024 (GRL) supplies the direction — picker performance degrades as frequency
content falls — which makes it a hypothesis rather than a fishing trip.

**Long-period sensors: analysed, deferred, arithmetic saved.** See the 2026-09-11 addendum
under the Lehman item in `BACKLOG.md` — why 1 Hz cannot fit in a can, the folded pendulum
and force feedback as the modern answers, why the 18 ft entryway pendulum would measure
the house, and the number that decides it all: **an imperceptible 10 cm/s draught exceeds
the microseism.**


## 🔍 THE PANEL GLITCH: SIX CAUSES ELIMINATED, ONE LIVE LEAD (2026-09-09)

The 5" display now runs a three-page instrument (trace / weather / info) off `/v1/live`
with networking on its own core. An intermittent artefact — stripe noise in the top ~100
rows, in episodes lasting minutes — is **not solved**, but the investigation is in good
shape and `toy_seismo/README.md` has the detail.

**Eliminated by measurement, not argument:** drawing load (glitching observed at
`colq 191`, *below* target, `paint dropped 0`); desync-and-restart (0 late frames in 3600,
frame timing exact); raw bandwidth (throttling reads 10× changed nothing); memory
fragmentation (it *recovers*, and memory does not spontaneously defragment — Charles;
`largest_free_block` also stayed constant); the spectrum page (removed entirely, no
change); buffer placement (identical in PSRAM or SRAM); and **direct DMA** (`BOUNCE_LINES
0` → tearing and horizontal jumping; the bus cannot feed a 16 MHz RGB panel directly while
the CPU works — bounce buffers are load-bearing).

**Live hypothesis:** flash-execution contention. The bounce-refill ISR, the WiFi driver
and lwIP all execute from flash — **none** of `LCD_RGB_ISR_IRAM_SAFE`, `ESP_WIFI_IRAM_OPT`,
`ESP_WIFI_RX_IRAM_OPT` or `LWIP_IRAM_OPTIMIZATION` is set in the Arduino libs — through a
**16 KB** instruction cache (the S3 supports 32). First hard supporting evidence: a
**9.6 s fetch** against a 200 ms steady state. The only remaining lever is an ESP-IDF build
from source; the plan to fund it by freeing bounce-buffer SRAM is dead, because direct DMA
does not work.

**Hard constraints learned:** bounce depth and the network task **compete for the same
internal SRAM** — at 48 lines `xTaskCreatePinnedToCore` failed and the board ran with *no
networking*, looking flawless because nothing contended. Bounce size **must divide 480
exactly** (50 boot-loops the board). Working set: 30 lines, 12 KB net task stack, ~50 KB
free internal heap.

⚠️ **Any clean observation must be checked against whether fetches were actually
happening.** An idle radio is always clean.

**Instrument notes:** opening the serial port resets the board and destroys the state being
measured — use `toy_seismo/tools/monitor.py` **once** as a long-lived logger and read the
file. Tapping the title bar logs a point observation with RSSI, fetch timings and queue
depth.

**RESOLVED IN PRACTICE (2026-09-09).** The 30-line configuration has now run clean twice,
across two different builds, under continuous load:

| run | duration | fetches | failures | late frames | boots |
|---|---|---|---|---|---|
| 1 | 93 min | 1,954 | 0 | 0 | 1 |
| 2 | 167 min | 3,499 | 0 | **0 of 199,197** | 1 |

That is a replication, not a repeat of one observation, and it is far past the "one glitch
per ten minutes is acceptable" tolerance. The working set — **do not change one piece
believing the others carry it**, since which are load-bearing was never isolated:
`BOUNCE_LINES 30`, PCLK 16 MHz with `VSYNC_FRONT_PORCH 484` (20 fps), all drawing through
the paint queue drained in vertical blanking, networking on core 0 with reads throttled to
1 KB/8 ms, history ingest capped at one screenful, and the playout servo capped at 1.5×.

The underlying cause was never proven — the flash-contention hypothesis still has no
direct confirmation, and its one apparent supporting datum (a periodic 9.6 s fetch) turned
out to be a bug in our own read loop. What is established is the elimination list and a
configuration that works.

**Earlier state at hand-off:** ~20 min clean under load (381 fetches, 0 failures).

**PUT ASIDE 2026-09-09.** The ADXL355 is *not* going on this board — it is a station
upgrade (three strong-motion channels on the slab, its own ESP32-S3, UDP to pi5), so the
display has no sensor to read and no further experiment pending. It is left working, on
the configuration above, with `toy_seismo/` complete and pushed.

Candidate next uses, in no order: the **gift-batch prototype** once the GY-LSM6DS3 lands
(late September) — the shell, paint queue and log-scale trace all transfer, only the
sensor layer changes; a **wall display** for the station off `/v1/live`, which is what it
already is; or Charles's **macro pad**, for which 800×480 of touchscreen that never has to
stream is an ideal fit.

⚠️ Before writing sensor code for it, fix the units at the `feed(t, value)` seam — the
trace currently hard-codes **µV**, a geophone-through-ADC unit meaningless for any
accelerometer. A sensor descriptor (scale, units, noise floor, derived colour-band
thresholds) makes the second sensor a table entry rather than a fork. Three UI changes are committed
but **not flashed** (help text, Uptime H:MM:SS, Info icon docked next to `?`) so as not to
reset the clean run. **The part in hand is the EVAL-ADXL355-PMDZ**, not the -Z that `BACKLOG.md` records as
ordered — and `doc/toy-seismometer.md`'s warning against the -PMDZ ("which is a Pmod
plug") is *backwards* for this board: its 12-pin Pmod Type 2A header maps straight onto
the five free GPIOs with no soldering. Pinout: 1 /CS, 2 MOSI, 3 MISO, 4 SCLK, 5 GND,
6 VDD(3V3), 7 INT1, 8 NC, 9 INT2, 10 DRDY, 11 GND, 12 VDD. Wiring: MOSI 11, SCK 12,
MISO 13, CS 17, DRDY 18. ⚠️ **Correction:** the ADXL355 is a STATION upgrade, not the display's sensor — three
strong-motion channels (`SS.OAKM1.10.HNZ/HNN/HNE`) on the slab, read by their own ESP32-S3
and streamed by UDP to pi5, per `BACKLOG.md`. An earlier revision of this entry said a
local sensor would remove the radio traffic the display fault depends on; that was a
misreading. **The display board stays a network client and the traffic does not go away**,
so the 93-minute clean run has to stand on its own — which it does.

## 🎛️ THE PANEL GREW A UI, AND THE DISPLAY RULES BECAME A LIBRARY (2026-09-08, late)

The 5" panel now runs a four-page instrument off `/v1/live`: helicorder, spectrum,
information, weather, with an icon rail, per-page help behind a "?", and working touch.
`toy_seismo/README.md` carries the detail; the parts worth remembering:

**It is a prototype for the standalone IMU instrument**, not a pi5 accessory. The pi5
feed is scaffolding, `feed(t, value)` is the seam, and `ui_shell.*` deliberately knows
nothing about seismometers. The one thing not yet source-agnostic is units — the trace
hard-codes µV.

**Three honesty decisions, all Charles's calls, all improvements:**
- The trace is **log and FIXED**, not auto-scaled. Auto-scaling fills the panel whatever
  is happening, so a truck and a felt earthquake look identical. ~39 px/decade of µV with
  a labelled y-axis; 0.8 µV floor to the 6843 µV M3.3.
- **Amplitude colour bands** — green < 10 µV through red > 300 — so a glance reads
  quiet/hmm/uh-oh. A sixth band splitting green at 3 µV was removed: it made quiet columns
  dark at the base and bright at the tip and implied a distinction that does not exist.
  *Colour should mark a change of meaning, not of magnitude within the same meaning.*
- The **spectrum axis is log in frequency** with Hz labels. Linear gave the 1–15 Hz
  detection band a third of the width and spent the rest on house noise.

**Smooth scrolling is a playout buffer**, not a faster drain — real-time rate with a
servo-held cushion, and the resulting ~10 s latency shown on screen rather than hidden.

**Two bugs only a photograph could find**, both invisible to serial: LVGL's printf has no
float support (every displayed number was wrong while the logs were right), and
`lv_obj_invalidate_area()` takes absolute, not canvas-local, coordinates — the spectrum
never repainted at all while the trace at y=52 partially overlapped and *looked* fine with
a stale bottom quarter.

**Open:** the thin holes in the trace remain unexplained. Two proposed mechanisms were
killed by measurement (`paint_dropped()` is 0; no gap-fill warnings), so the current guess
— genuine near-zero bins at a zero crossing — is a guess, not a finding. A slight scroll
stutter also remains.

## 🖼️ THE PANEL PORTED TO IDF 5, AND DRAWING BECAME A QUEUE (2026-09-08, late)

The 5" ESP32-8048S050C now runs a **live helicorder off `/v1/live`**, with a live 0-50 Hz
spectrum, the three newest detections, a UTC clock and peak-since-boot. Getting there
needed a platform port and an architecture change, and produced numbers worth keeping.

**The IDF 4.4 build could not be saved.** It degraded as panels were added and ended in a
*dead scanout*: firmware still fetching and advancing its cursor in the logs while the
panel showed a stale frame. IDF 4.4 has no recovery API. Ported to Arduino 3.3.11 /
IDF 5.5.5 (pioarduino) driving `esp_lcd` directly — **no LovyanGFX needed**, ~150 lines of
display init, application untouched. Both envs coexist; `display_backend.h` picks one.

**Four things had to be true together**, none sufficient alone: bounce buffers at **30**
lines (Espressif's suggested 10 left stripe noise in the top ~100 rows); the 20 fps timing
**kept** (bounce buffers are not a licence to return to 39 fps); paced drawing retained;
and the periodic `esp_lcd_rgb_panel_restart()` **removed** — restarting DMA disrupts a
frame, so calling it on a timer injects a glitch by design.

**Then Charles named the right architecture** and it replaced all the ad-hoc pacing: a
**write-at-will paint queue**. Application code enqueues primitives and never blocks; a
drainer executes them inside the vertical blanking interval — where the RGB peripheral
fetches nothing and the bus is entirely free — up to a per-frame pixel budget. Overflow
lands next frame. No drawing site knows anything about bandwidth any more, which is what
kept breaking: every new panel re-broke the display because the constraint was spread
across every call site instead of owned in one place.

**Measured on the board, panel running:** PSRAM read 25.3 / write 35.5 MB/s, SRAM read
47.8, SRAM→PSRAM 28.6 MB/s, scanout 15.4 MB/s continuous at 20 fps (29.9 at 39 fps).
**The SoC is under-provisioned for this panel** — at native refresh the scanout alone
takes 75% of a ~40 MB/s bus. But the binding constraint is *latency*: the panel needs a
line every ~104 µs while a full framebuffer write is 27 ms, ~250× too long. That is why
pacing fixed what reducing could not. And **PSRAM is 7 MB and irrelevant while internal
SRAM is ~86 KB and decides everything** — a leftover 48 KB benchmark array in `.bss` was
enough to stop WiFi associating, silently, with no allocation error anywhere.

**Two bugs only a photograph could find.** LVGL's bundled printf has **no float support**,
so `%.1f` emitted a literal `f` and shifted every later argument: every number on the
display was wrong while the serial logs were perfectly correct. And
`lv_obj_invalidate_area()` takes **absolute** screen coordinates, not canvas-local ones —
the spectrum at y=284 never repainted at all (blank panel, pixels computed correctly),
while the trace at y=52 partially overlapped and *looked* fine with a stale bottom
quarter. The partial failure hid the total one.

## 🖥️ THE 5" TOUCHSCREEN IS RUNNING, AND THE GLITCH WAS MOSTLY MINE (2026-09-08)

A **Sunton/DIYmalls ESP32-8048S050C-I** arrived — 5.0" 800×480 IPS, GT911 capacitive
touch, ESP32-S3-N16R8. `toy_seismo/` builds and flashes for it. First target is a **wall
display for the live station** off `/v1/live` and `/v1/events`, which needs no GPIO and so
is not blocked by the pin budget.

**The pin budget, since it governs both seismometer variants.** The RGB565 parallel panel
eats 21 GPIOs; what survives on headers is **11, 12, 13, 17, 18**. Enough for an ADS1220
(MOSI/SCK/MISO/CS/DRDY) with the microSD still on its own CS at GPIO10. Two corrections
to earlier notes: **GPIO18 is free** — the board definition lists it as the GT911
interrupt but that line is *not connected* without bridging **R17**, so the definition
names a pin, not a wiring; and **GPIO33/34 are not free**, they belong to the octal PSRAM.

**Four toolchain traps, all now pinned in `toy_seismo/platformio.ini` with the reasons.**
`~/.zshrc` exports `CPLUS_INCLUDE_PATH`, which GCC applies to *every* target, so the
xtensa cross-compiler ate macOS libc++ headers (`scripts/clean_host_env.py` strips it —
this breaks any C++ cross-build on the Mac, not just this one). pioarduino installs under
the *same platform name* as the registry package, so a bare `platform = espressif32`
silently resolves to whichever is installed. The registry's `esp32_smartdisplay` "3.0.0"
is a bad publish that disagrees with its own board definitions; 2.1.1 is vendored instead.
LVGL must be exactly 9.2.2.

**The display "lost sync" — the image shifted and stayed shifted.** That is Espressif's
documented RGB failure: DMA arrives late, the peripheral emits filler, and the scan
address desyncs permanently. **The cause was a bug in my own test code**, not the
hardware: drawing via `lv_canvas_finish_layer()` invalidates the *whole* canvas whatever
changed — 448 KB PSRAM→PSRAM every frame, against a scanout already reading ~30 MB/s.
Direct RGB565 writes plus a one-column invalidate:

| | before | after |
|---|---|---|
| `lv_timer_handler` | 74,528 µs | ~500 µs |
| loop rate | 11 fps | 177 fps |

**135×, and I nearly wrote the opposite into the repo.** The pessimistic draft said RGB
panels tear on this stack and need an IDF 5.x migration — a false structural claim that
would have outlived the session and sent the next reader down a platform port they do not
need. It was a 448 KB invalidate.

**The residual took a second, non-obvious fix, and the display is now stable.** Throttling
the drawing rate did nothing — the residual survived at ~4000× slower than the test — which
was the clue that it was never about how much *we* drew, but about what the *panel* drew.
The RGB peripheral fetches framebuffer bytes only during active pixels, never during
blanking, so the continuous PSRAM read rate is set by the **frame rate** while the panel's
lock is set by the **pixel clock**. Those are separable. Lengthening the vertical front
porch (8 → 484) drops 39 fps to 20 and scanout from **29.9 to 15.4 MB/s**, at an unchanged
16 MHz PCLK with the panel still locked. One flag.

⚠️ Do *not* reach 20 Hz by lowering PCLK — 8.2 MHz made the panel free-run and cycle
colour; the ST7262 has a minimum pixel clock ~10–14 MHz. Espressif's docs say "reduce the
pixel clock"; on this panel the right move is to reduce the frame *rate* and leave the
clock alone.

**I had declared this structural before finding it.** The first version of this entry said
IDF 4.4's mitigations were exhausted and that removing the glitching required an IDF 5.x
port and a new graphics layer. That was wrong, and it was committed before Charles said
"try harder to fix the glitching". Two false structural claims in one evening, both of the
same shape: treating *"everything I thought of"* as *"everything there is"* — which is
precisely what the "Failure is never proof of impossibility" section of `CLAUDE.md` exists
to catch. Kept here rather than quietly corrected.

**Cost noted:** the factory demo was erased and the backup failed four times (every baud,
two USB positions) with a few bytes short per 4 KB block. Reads corrupt over this CH340;
writes verify clean. So we cannot diff our glitching against the vendor's firmware.

## 📡 THE FURTHEST CATCH SAT 1.5 km OUTSIDE THE NET (event 2026-08-31, found 09-06)

**The finding.** The M4.4 184 km W of Ferndale, 2026-08-31 08:36:48Z, **402.1 km NW — the
furthest thing this station has recorded**, beating Petrolia's 319 km with a magnitude
0.4 units smaller. Pn onset lands at **+55.8 to +57.8 s against an iasp91 prediction of
+56.0 s** at low detection thresholds. (Swept across 12 noise-window/percentile choices
the estimate spans +55.8 to +63.3 s: the p99.9 thresholds do not cross until the Lg at
~62 s. A first pass quoted "+56.2 s, a 0.2 s residual" from one configuration — that was
cherry-picked precision and the honest figure is ±2 s.) The envelope holds above p99 from
continuously to ~+132 s, restructuring at ~+100 s where S arrives, and peaks at
**+109.7 s at 4.29×** the floor — 3.66 km/s apparent, i.e. Sg/Lg. Sustain 11.0 s, longer
than any fitted catch (those run 3.4–7.9 s). Origin was 01:36 PDT, cultural noise at its
overnight minimum. Figures: `analysis/2026-08-31-ferndale-m4.4.png` and
`…-spectrogram.png`.

**Why nothing found it.** Two independent reasons, both fixed-parameter blindness rather
than anything about the event. First, `reharvest.py` searched a **400 km** radius and the
event is at 402.1 — it was never in `event_harvest.csv` at all, and had it been appended
by hand the weekly run would have deleted it again. Radius is now 450, with the rule
written down: *the search radius must always exceed the furthest catch.* Second, the
harvest scores every event in a fixed **1–15 Hz** band; at this distance the 5–15 Hz half
is pure noise and dilutes it to **snr 2.04**, below the 3.0 the calibration set wants.
`eventcheck.py` has the identical defect — it reports NOT DETECTED at its default 2–15 Hz
and LIKELY DETECTED at 2–5 Hz on the same waveform.

**Did the low frequencies survive 402 km?** Partly, and the limit is the sensor rather
than the path. Time-median-normalised spectrogram, peak vs the pre-event p99 in the same
band: 2–5 Hz **59.5× vs 7.2×**, 1–2 Hz **23.2× vs 2.1×**, 0.5–1 Hz **4.4× vs 2.3×**,
0.2–0.5 Hz **3.0× vs 3.1× — nothing**. So there is signal down to about 0.5 Hz and none
below it. But a 4.5 Hz geophone rolls off as f² below corner: ~20× down at 1 Hz, ~81× at
0.5 Hz. Over 402 km the earth attenuates the highs and preserves the lows, so the ground
almost certainly delivered more energy at 1 Hz than at 4 Hz and the instrument discarded
most of it. **The band that looks best in that table is the band the geophone is good at,
not the band the earthquake delivered.** Recovering the rest means deconvolving the
response — which is exactly the thing `f0` and `zeta` control and exactly the thing still
guessed. First event where the missing calibration has cost data rather than precision.

**The honest counterweight.** The automatic detector does not see this in its own band,
and its residual is **−1.43 dex** — 27× below textbook, worse than Petrolia's −1.12. The
identification rests on arrival time, sustain and the spectrogram, not on amplitude —
the same epistemology as Petrolia, which is why it joins it in `EXCLUDE_FROM_FIT` rather
than the calibration set. A single far-field point would reshape every ring on the map.

**What was done.** Radius 400 → 450 in `reharvest.py`; origin added to `EXCLUDE_FROM_FIT`
with the reasoning inline; the harvested row appended to `event_harvest.csv`;
`catches_data.py` re-run, so it appears on the catches page flagged *not in fit*
(38 rows now). The fit itself is untouched — still 36 confirmed, 88.6 km. (That pair was
already stale in this file as 35 / 88.8; corrected above.)

**The obvious follow-up, run the same day: are there other far catches hidden by the same
fixed band? No — zero.** `r_lo` (the harvest's 1–5 Hz ratio) is already computed for every
row, so this needed no new data. Over the 496 far rows (>150 km) the far-field null is
r_lo p99 = 2.11; at that threshold plus sustain ≥ 2 and lo_hi ≥ 1 exactly **one** row
changes verdict, and it is an **M0.7 at 253 km reading +3.07 dex — 1,170× LOUDER than
predicted**, i.e. a cultural transient that happened to fall in the arrival box. Worse,
**Ferndale itself (r_lo 2.08) falls below that threshold**: the re-score does not recover
the event that motivated it. Dropping to p97 to catch it admits 10 candidates; testing
all 10 against their predicted Pn (2–5 Hz, 2 s RMS envelope) kills 8 outright (|Δt|
21–45 s), and the ninth — an M2.1 at 394 km — matches to +7.0 s but reads +1.27 dex,
which for an M2.1 at 394 km is impossible and is consistent with the ~8 % chance a random
transient lands within ±8 s of a prediction inside a 200 s search window. **Net: no
hidden far catches.** (A first pass concluded from this that "the band was never the
binding constraint." That was wrong, and the next section is why: `r_lo` is a *window
mean* over the whole arrival box, which is not the statistic that found Ferndale.)

**But the sweep handed over a free discriminator.** All 8 noise candidates read
**resid > +1.1**; both genuine far catches read negative (Ferndale −1.43, Petrolia −1.12).
A real far-field detection must read *quieter* than textbook — the geophone's rolloff
guarantees it — so anything at range reading louder than predicted is by construction not
the earthquake. That single rule kills 8 of 10 with no waveform access at all. Their
sustain is the same tell: 17–25 s against 3.4–7.9 s for every real catch, because long
sustain at distance is background, not an arrival. Worth encoding in
`harvest_events.py` as a far-field sanity gate.

**THE DETECTION BAND IS WRONG EVERYWHERE, NOT JUST AT RANGE — AND BY 4.6×.** Scored with
the right statistic (peak of a 2 s RMS envelope over the arrival box, vs the pre-event
p99) across the 38 confirmed events with a local day-file, against a 300-window empirical
null drawn from the same archive and scored identically:

| band | null p99 | median event SNR | discrimination |
|---|---|---|---|
| 2–15 Hz *(current)* | 5.12 | 2.1 | **0.41×** |
| 1–15 Hz | 5.07 | 2.1 | 0.41× |
| **2–5 Hz** | **3.41** | **6.5** | **1.90×** |
| 1–5 Hz | 3.36 | 5.5 | 1.64× |
| 1–8 Hz | 4.42 | 5.5 | 1.25× |

**In the current band the median confirmed catch scores below the null's 99th
percentile** — the detector's own statistic cannot separate the typical catch from an
empty window. 5–15 Hz carries almost no earthquake and a lot of cultural noise, so
dropping it *lowers the false-positive ceiling* (5.12 → 3.41) at the same time as it
raises the signal; the gain is real on both ends and is not an artifact of a quieter
floor. 2–5 Hz wins outright on 18 of 38 events (1–8 Hz on 12, 1–5 on 4, the current band
on one) and has the best median at every distance. Independent confirmation from
`eventcheck.py`'s own same-shape null, which already corrects for band noise: Ferndale
scores 13/75 (p = 0.18) at 2–15 Hz and 0/75 (p = 0.013) at 2–5 Hz.

**Changed so far:** `eventcheck.py`'s default band, 2–15 → 2–5, with the table inline.
That tool self-calibrates its null, so the change is self-contained.

**How much of this is overfitting?** Asked and measured, because five bands were chosen
on the same 38 events they were then reported on. Split-half over 400 draws — band picked
on one half, scored on the other, null also split — puts the selection optimism at
**3.4 pp mean, 10.5 pp p90**, against a 42 pp effect. It survives **dropping Ferndale**
(the event that motivated the hypothesis): 62.2 %. It survives **dropping every far
event**: 61.1 % near-field-only. So the effect is not selection noise and not a far-field
artifact. **But the band EDGES are overfit** — split-half picks 2–5 only 51 % of the time,
and 3–6 / 1.5–4 / 1–5 all sit inside the optimism gap. The honest claim is *"something
narrow in ~1.5–6 Hz"*; 2–5 is a representative of that region, not a fitted optimum.

**And the whole winning region lies below the 4.5 Hz corner** — which reframes it. The
win is very likely **noise rejection, not signal capture**: the floor falls 4.77 → 0.55 µV
because the geophone's f² rolloff suppresses the cultural noise that owns 5–15 Hz. We are
not finding more earthquake, we are hearing less traffic. Below corner the response varies
6.25× across the band and its shape is set by `f0` and `zeta`, so this band is right for
**detection** and wrong for **amplitude**. `resid_log10` feeds the site deficit, the corner
penalty and the validated range; re-banding *those* would put the calibration at the mercy
of the response we have not measured. **The shorted-input floor test is what separates a
genuinely quiet band from an instrument that is simply deaf there** — and the calibrator's
1/4" jack and plug-in shunt modules exist precisely to make it runnable without a
soldering iron (`doc/BOM-calibrator.md`, satisfying `rev2-frontend.md`'s design-for-test
rule). That test now settles a detection question as well as a front-end one.

**Step taken instead of a re-band: instrument the harvest, act on nothing.**
`harvest_events.py` now emits `pre_det` / `peak_det` / `snr_det` / `sustain_det_s` in
`DET_BAND` (2–5 Hz) plus a `far_implausible` flag, alongside the existing 1–15 Hz numbers.
**No verdict changes**; `seen` and `likely` are untouched. Verified gate-safe: `diff_rows`
compares only mag/dist/depth/seen and `check_gates` only row counts, `n_conf`, reach and
deficit, so new columns are invisible to the weekly run. On Ferndale the new columns read
**snr_det 5.31 against snr 2.04** — the detection band clears the `seen` threshold of 5.0
that the current band misses by 2.5×; `sustain_det_s` 6.38 sits inside the 3.4–7.9 s range
of real catches where `sustain_s` read 10.97. Revisit the re-band when there are months of
these rather than one afternoon's 38 events, **and** after the floor test.

**AND THEN THE BAND ARGUMENT WAS THE WRONG ARGUMENT.** Charles, looking at the
time-median-normalised spectrogram above: *"visually, it's stunningly obvious."* It is —
and that normalisation is a detector, not a plotting choice. Per-frequency-bin division by
a running order statistic is **OS-CFAR** in radar/sonar and **spectral whitening** in
ambient-noise seismology: the frequency-domain cousin of STA/LTA. Scored on the same 38
events and a 300-window null, same 1 % FPR:

| detector | detection @ 1 % FPR |
|---|---|
| current pipeline, 1–15 Hz single-band | 18.4 % |
| **CFAR, 1–15 Hz — *band-matched, no band choice at all*** | **34.2 %** |
| best single-band peak-envelope, 2–5 Hz | 60.5 % |
| CFAR, 2–5 Hz | 71.1 % |
| **CFAR, 1–8 Hz** | **73.7 %** |
| CFAR, 0.5–20 Hz | 34.2 % |

**The band-matched row is the one that matters: normalisation alone, band held fixed at
our own 1–15 Hz, nearly doubles the detector** — and that comparison involves no band
selection, so none of the overfitting caveats touch it. Integrating too wide hurts
(0.5–20 Hz collapses to 34 %), so there is a genuine optimum rather than "more frequency
is better."

**Why it beats everything above on principle, not just on score:** the instrument response
is a fixed multiplier per frequency and constant in time, so dividing each bin by its own
time-median **divides the response out exactly. `f0` and `zeta` cancel.** It also deletes
every persistent line for free — HVAC at 19.3/20/37.65/40.6/41 Hz, the 1.05 Hz
instrumental line, the 0.1 Hz recorder comb are all in the median. So it is immune to the
below-corner objection that makes the 2–5 Hz result only provisional, needs no notch
filters, and needs no calibration we do not have.

**Caveats, honestly:** four spans tried on the same 38 events, so 73.7 % carries the usual
~3–10 pp selection optimism (34.2 % does not); the null used a fixed 79 s arrival box
while most event boxes are shorter, which makes these rates *conservative* but is still
sloppy; and no split-half yet. A live version needs a **trailing** median with a gap so an
event cannot set its own reference, and bins are correlated so any p-value needs the
empirical null, not a chi-square.

**This reorders the plan.** CFAR is a better next step than promoting `snr_det`, because it
is response-agnostic and cannot be wrong for the reason the band result might be. It does
*not* retire the shorted-input floor test — that still answers whether the front end
deserves an LNA — it just stops that test from blocking the detection work.

**Still untested, and cheap:** whether either statistic surfaces *near-field* catches
currently scoring below threshold. The far-field re-score found nothing but used the wrong
statistic. Given the median known catch sits under the null p99 in the band we detect in,
it very plausibly does.

**Still open.** `FAR_CONFIRMED` in `detection_map.py` is
still a singleton dict drawing only Petrolia; the map's far marker is no longer the
furthest catch.

## 🧮 THE NOISE FIX LANDED, AND THE RANGE RULE CHANGED WITH IT (2026-09-08)

**Published.** `snr` now divides by the MEDIAN of 75 s noise windows tiled across
o−300…o−15 instead of one window at o−90…o−15, and the validated range now requires the
`seen` bar (snr ≥ 5) rather than `conf`'s snr ≥ 3. **38 confirmed, reach 88.6 km**, site
deficit unchanged at −0.240 dex.

**Three things I got wrong on the way, all caught by measurement or by the gates:**

1. **The audit only looked at losses.** It re-decided events already marked `seen=1`, so
   it saw the 9 that drop and missed the symmetric half entirely: the median also
   **rescues** events whose single window happened to catch a transient. 29 flips from
   the estimator alone, **+20 gained / −9 lost**. An M3.05 at 46.7 km goes snr 0.19 →
   14.23 because its lone noise window read 179.94 µV against a median of 2.45 — we were
   missing a real catch because of one loud minute. At the other tail an M1.05 at 220 km
   with snr **110** collapses to 1.31: its "noise" window read 0.04 µV, a flat segment,
   so that catch was pure artifact.
2. **My A/B used the wrong radius.** `harvest_events.py --radius` defaults to 300 km but
   `reharvest.py` publishes at 450, so my clean comparison never saw the event that
   mattered and I wrongly reported the change as safe.
3. **`conf` is not `seen`.** The audit governed `seen`; the published range comes from
   `detection_map`'s looser snr ≥ 3. So the audit never touched the number that moved.

**The event that forced the range rule.** With the new estimator an **M3.4 at 324 km in
Nevada** became the furthest confirmed detection — snr 3.54, sustain 3.74, walking
straight through the sustain guard added after the Toms Place incident did the same thing
at 348 km. Checked directly with the fixed `eventcheck`: **ratio 0.90×, sustain 0.0 s,
464 of 615 noise windows beat it, p = 0.755.** The arrival window is *quieter* than
typical background. It is not there.

**Why reach specifically gets a stricter bar.** It is a MAXIMUM, not an average — every
other published number survives one bad member, while reach is *defined by* its most
marginal one. And beyond 200 km the catalogue holds **584 events and we flag 11** (1.9 %)
against a measured false-positive rate of 0.6–1 % (~6 expected), so roughly half of the
far flags are coincidences. Taking the maximum over a set that is ~50 % false all but
guarantees publishing a false one. Far detections are real — the **M4.8 Petrolia at
319 km** is verified by arrival time — but "furthest" selects the least reliable member
of the least reliable set, and the old rule could not tell them apart.

**Published by hand, not by `reharvest.py`.** Every gate passes except `seen_flip_frac`
(25 flips against 55 rows, limit 15 %), and that gate is doing its job: it exists to catch
pipeline faults in an *unattended weekly* run, and a deliberate estimator change
legitimately flips many. Widening it to admit this would be exactly the move the
pre-registered rule forbids. Next week's automatic run compares against this new baseline
and the flip count returns to normal.

**Still not applied: the 3–7 Hz detection band.** Reserved until 2026-12-07 by the
pre-registered rule in `harvest_events.py`, judged only on events after 2026-09-07, and
gated on the shorted-input floor test — the winning band sits below the 4.5 Hz corner, so
it may be noise rejection rather than signal capture.

## 🎚️ THE DETECTION BAND IS WRONG, AND IT IS WORTH 2× (2026-09-08)

**Headline: moving the detection band from 1–15 Hz to 3–7 Hz roughly doubles detections
at the same measured false-positive rate.** Chance-corrected, 45 real detections against
20, i.e. **2.21×**, and 3–7 Hz achieves it at a *lower* FPR than the incumbent (0.62 % vs
0.70 %). Held out on two time splits, the band is picked on the earlier half and still
wins on the later half: 26 detections at 0.50 % FPR against the incumbent's 20 at 0.96 %,
and on the tighter split 16 against 8 at an identical 0.52 %.

**The idea I started with was wrong.** The plan was a *distance-dependent* band — narrow
and low at 250 km, wide and high at 10 km, because attenuation is frequency-dependent.
Measured (`analysis/band_scan.py`), that trend does not exist in our data: best-band
centre is 4.6 Hz under 50 km, 4.6 Hz at 50–150 km, and 9.2 Hz beyond 150 km, while the
**noise control** — the identical argmax statistic computed on pure noise windows — sits
at 6.3 Hz, in the middle of all three. The apparent trend is the argmax bias, not
physics. What actually helps is much duller: **one fixed, narrower band for everything.**

**Two traps on the way, both of which would have produced a fake result:**

- **Selection circularity.** Choosing which events "count" by their best-of-10-bands SNR
  made 3–7 Hz look 1.51× better than the incumbent, and flipping the selector to the
  incumbent band alone changed the answer. Selection must not depend on the quantity
  under test. `band_scan.py --select` keeps both so the size of that effect is visible.
- **Comparing SNR between bands at all.** A narrower band raises the signal's SNR *and*
  the noise distribution's tail. Every band is now thresholded at a percentile of its
  **own** null, so the comparison happens at a matched, measured false-positive rate —
  and counts are corrected for chance, because at 0.6 % FPR about 14 of 2,230 catalogue
  events pass with nothing there.

Sustain (≥ 2 s) is required throughout, per the ruler audit earlier today. `2.0–5.0 Hz`
is statistically tied with `3.0–7.0`, so the exact edges do not matter much; what matters
is that **1–15 Hz is the worst of the four bands tested, everywhere on the curve.**

Machinery: `band_scan.py` (where the signal is), `band_detect.py` (sweeps all 2,230
catalogue events × 11 bands + 4 null draws each → `analysis/data/band_scan.csv`),
`band_verdict.py` (matched-FPR scoring, held-out splits, the curve). Figures:
`reports/band-vs-distance.png`, `reports/band-verdict.png`.

**NOT deployed.** `server/detector.py` and `harvest_events.py` still run 1–15 Hz. Changing
the detection band changes the catch count, the classifier's training set and every
published number, so it is a decision, not a bug fix. The evidence says take it.

## 📏 FIXING THE RULER: THE VERDICT MACHINERY AUDITED (2026-09-08)

Prompted by a non-detection. The M3.7 Hydesville (2026-09-07, 252 km) was not recorded,
but `eventcheck.py` called it "AMBIGUOUS, p = 0.011" in **four different bands** —
identical p in every band, which was the tell. Chasing it found **three** defects, and
it is worth separating them because only one produced the wrong verdict:

1. **The null only looked back 300 s.** The genuinely loud stretches that afternoon were
   five to ten minutes back. Measured: at 300 s the null gives p = 0.002; at 900 s the
   same data gives **p = 0.131**. The old default was sampling one lull, not the
   neighbourhood. *(This cuts against an older comment in the file that treated a
   longer window as instability — right observation, wrong conclusion: the cure for a
   statistic that moves when you look longer is to look longer still.)*
2. **The null never looked forward.** Now brackets the event, starting a coda-length
   after S so it cannot compare the earthquake against its own coda.
3. **`weak` was an `OR`** — a p-value with *zero* seconds of sustained envelope was
   enough to print AMBIGUOUS. **This is the one that produced the wrong verdict.** It is
   now an AND requiring ≥ 1 s, matching what `harvest_events.py` has always demanded.

**Then the audit, `analysis/catch_audit.py`.** The harvest does NOT use eventcheck's
null — it uses `seen = snr ≥ 5 AND sustain ≥ 2 s`, and that AND is exactly what protects
it: a quiet lull inflates a ratio but cannot manufacture two seconds of wavetrain. But
`snr` still divides by a single 75 s pre-origin window, so the exposure was real and
unmeasured. Re-decided every catch against the **median of windows tiled across
o−300…o−15** — coda-safe by construction, unlike a bracketing estimate, which can catch
the event's own coda and drop a real event for being too energetic.

- **Self-check first:** reproducing the harvest's own number with the harvest's own
  window gives a median error of **0.3 %**; one event of 55 differs by >15 % and is
  excluded as not auditable. Without this the audit would be measuring my
  reimplementation rather than the noise level.
- **46 of 54 survive.** Under the stricter bracketing estimate, 42 — the gap is largely
  coda self-contamination, which is why the median-pre-origin number is the one quoted.
- **Of the 36 published confirmed catches, 2 drop:** the M2.83 at 87.9 km (San Leandro,
  snr 5.09 → 2.28; its pre-origin window read 3.29 µV against a median of 7.35) and the
  M1.53 at 15.6 km (Larkfield, 6.49 → 4.53).
- **The validated reach does not move.** It is set by the M2.29 Alameda at 88.6 km, which
  survives comfortably at 5.16. Confirmed count would go **36 → 34**.

**The audit is measured but NOT applied.** Changing the headline catch count is a
decision, not a side effect of a bug fix; `harvest_events.py` still uses the single
pre-origin window. What is fixed is `eventcheck.py`, the diagnostic tool, where the
wrong verdict actually appeared.

**The general lesson, worth more than the two events.** A p-value from a max-statistic
can be extreme while the effect is trivial: Hydesville's arrival box genuinely *was* the
largest same-shape window within ±11 minutes, at a ratio of 1.4× with zero sustain. Rank
is not effect size. The guard that worked was never the p-value — it was insisting on a
physical property of an earthquake, that it lasts.

## 🌡️ THE WEATHER STATION CAUGHT THE EARTHQUAKE (2026-09-05)

**The finding.** The environmental node — the CLUE weather board on the garage floor,
1 sps, there to chase the sub-Hz undulation — recorded the M3.3 under Larkfield-Wikiup.
Five consecutive large changes on `ay`, alternating sign and decaying, starting +3.7 s
after origin (+3.3 s after our P pick), peaking at **0.069 m/s² at +5.9 s**. Alternating
sign at 1 sps is what 3–10 Hz ground motion looks like when it aliases. It is a
horizontal axis, and S at 13 km is horizontal-dominant.

**How much to believe it.** It is the largest `ay` excursion of the entire 43-day
archive outside the five days somebody was handling the rig (those run 0.128–15.5 m/s²
in minutes-long bursts); every one of the 37 undisturbed days caps at 0.040–0.062.
Landing inside the S window by chance is ~1.4×10⁻⁴. Pressure saw nothing at all — 1.75σ,
beaten by 81 % of that day's own 30 s windows.

**And the honest counterweight:** across the 54 catalogue events the geophone saw, 2
exceeded the null's p95. That is exactly the 5 % chance gives you. This is not a
detector with a population-level effect; it is one event clearing a threshold that sits
somewhere between M2.6 at 36 km (0.030, indistinguishable from an ordinary daily
maximum) and M3.3 at 13 km. n = 1.

**What was done about it.** Each 1 s tick now *bursts* the sensors — ~250 accelerometer
reads, ~12 barometer reads — and reports mean + per-axis RMS + peak, plus the pressure
scatter. Six new columns; the host logger accepts both schemas. That converts an
accident into an envelope detector: the amplitude estimate's noise falls as √N instead
of one sample having to land on the shaking.

**The node is still ~1000× less sensitive than the geophone** — LSM6DS33 per-sample noise
measured at 0.0070 m/s² on `ay`, within 10 % of its datasheet 90 µg/√Hz, so there is
nothing to tune away, against ~8×10⁻⁶ m/s² equivalent for the geophone. It detects what
you can feel. The **ADXL355 node is the real accelerometer**; this is a weather station
that got lucky once, now arranged to be lucky more often.

**Barometer:** ×16 oversampling, free-running, ~12 reads averaged per tick, on-chip IIR
deliberately **off** (coefficient 16 puts a 0.08 Hz corner inside the 0.02–0.12 Hz band
the node exists to measure). Logged pressure had been quantised at exactly 1 Pa by the
format string against a ~2.3 Pa/√Hz sensor floor. Per-read scatter now measures
1.2–1.6 Pa → ~0.35 Pa on the mean. **Predicted** ~4.7× improvement in the 0.02–0.12 Hz
band (0.943 Pa → ~0.20 Pa); **not yet confirmed** — needs a day of new data. If it
doesn't drop that far, the remainder is real atmosphere, which is the better outcome.

**Three bugs the first flash surfaced, each invisible to reading and obvious in the data.**
Kept in `env_node/README.md` in full:

1. Five BMP280 settings in one `try`; the fourth constant name didn't exist, so the chip
   stayed in FORCED mode where every read blocks ~40 ms. Half the tick gone, `n_acc` ~40
   instead of ~250, intervals wandering to 1.43 s. A partial config that looks like a
   working one is worse than a loud failure.
2. **float32 catastrophic cancellation.** Σp² on raw pressure is ~10⁶ and the variance
   lives in the seventh digit, so the board reported 0.5 hPa of scatter on a signal
   moving 0.002 hPa, quantised to the float32 ulp. Accumulators now run on deviations.
3. **`time.monotonic()` had run out of resolution** — 0.25 s ulp at 40 days uptime — so
   the self-correcting sleep paced off a dead clock: mean interval 1.040 s, **3,334
   samples lost per day (3.9 %)**, host dt 0.46–1.53 s. Every environmental series before
   2026-09-05 carries that jitter. Now `monotonic_ns` on an absolute schedule,
   1.000–1.004 s.

**A negative result worth keeping.** Raising the accelerometer ODR so every read is a
fresh sample — the obvious move — is wrong. Noise density is flat, so σ grows as √ODR
while usable samples are capped by the read loop. Swept live, 91 ticks each, on `ay`:
52 Hz → 53k relative detectability, **104 Hz → 70k**, 208 Hz → 46k, 416 Hz → 25k. 52 Hz
wins on `az` and ties on `ax`, so the axes disagree at the 1.3× level; 104 Hz breaks the
tie by keeping the 35–50 Hz energy `audible.py` found in this same M3.3 out of the alias.
**Net: the ODR is unchanged at the driver's own default** — it is simply no longer an
accident. Measured on this chip, this loop, this siting, over these five rates; that says
nothing about what a differently-built node could do.

## 🧠 THE RETRAIN, AND TWO NETWORKS MEASURED AGAINST IT (2026-09-04)

**Retrained on current data at last.** The dataset stopped at 08-30 and the live model
had never seen the M2.6 Middletown or the M3.3 Larkfield. Rebuilt through 09-04:
**36,259 rows, 64 quake, 34 distinct events** (was 28,204 / 58 / 30), 924 augmented
positives, and the deployable model now scores **PR-AUC 0.899 / ROC 0.999** on the
displayed slice with **recall 1.00** at p ≥ 0.7 (precision 0.43, down from 0.61 — more
false pushes for complete recall; `SEISMO_ALERT_P=0.8` gives 0.48 if they annoy).

**The held-out set finally has something in it** — 4,337 triggers after 2026-08-31, 4 of
them quake — and the first genuinely out-of-sample number this project has produced:
**PR-AUC 0.646, caught 4/4 at p ≥ 0.7 with 17 false positives over five days.** Four
quakes is a smoke test, not a performance figure, but it passes.

**Three bugs in code that had never run.** `--aug` crashed before saving (a mask/weight
length mismatch) — so *every* deployed model to date was trained without augmentation,
and the crash was the only thing preventing a silently worse one. The holdout branch
crashed the first time it held anything out (`rule`/`has` not trimmed with `X`/`y`). And
the holdout was **reserved but never scored**, which until today was just deleting data.

**Two networks, measured on the same rows, folds and grouping** (`trigger_nn.py`,
`trigger_cnn.py`, `spec_dataset.py`, `cnn_learning_curve.py`):

| model | PR-AUC | train | note |
|---|---|---|---|
| trees, 17 features | **0.899** | — | the incumbent |
| MLP `[18,64,1]` | **0.914** | 0.867 | competitive; one hidden layer |
| MLP `[18,50,30,10,1]` | 0.645 | 0.923 | memorises; seed sd **0.184** |
| CNN on spectrograms | 0.392 | 0.778 | memorises |

- **Depth, not size, breaks the MLP.** `[18,64,1]` has *more* parameters than
  `[18,32,16,1]` and generalises where that one memorises. One hidden layer works at
  every width; two or more collapse.
- **A single seed proves nothing.** Seed 0 of the deep net scored 0.9036 and "beat the
  trees"; seeds 1 and 2 scored 0.54 and 0.49.
- **The CNN is data-limited, and that is measured rather than assumed.**
  `cnn_learning_curve.py` trains on a growing fraction of the *events*: 7 → 0.171,
  14 → 0.191, 20 → 0.326, 27 → **0.413**, slope **+0.0124 per event and still climbing**.
  Naive extrapolation to 0.899 wants ~66 events; curves bend, so read it as a floor. It
  lands near the "~100 positives" threshold this file has carried on instinct.
- **Two CNN bugs preceded the result, and both looked like "the idea fails".** At 0.3%
  positives with batch 256, half the batches held no earthquake at all — balanced
  batching took the *training* score 0.06 → 0.76. And global average pooling averaged
  away the **frequency** axis one layer before the decision; keeping six bands cost 80
  parameters and returned 27% with a 3× smaller seed spread.

**Epistemics, now a rule in CLAUDE.md** (Charles): *failure is never proof of
impossibility*. Three times today a thing looked impossible and was somebody's bug. A
negative result is evidence about the attempt — name the configuration, list what was
not varied, and write "does not work **here, yet, like this**".

## 🌈 CODA ATTENUATION AS A FEATURE: MEASURED, NOT ESTABLISHED (2026-09-04)

Charles, from watching spectrograms: real earthquakes start broad and narrow toward low
frequency — the higher the band, the faster it attenuates. Do we have a feature for it?
**No.** Every spectral feature is a single Welch PSD over the whole window, so the
spectrum is collapsed before the model sees it; the time-domain features come from a
1–15 Hz envelope only, one band, so they cannot compare decay *across* frequency.

**The window is the first finding and it is the structural one.** `trigger_features.py`
uses PRE=5, POST=25. On the spectrogram that prompted this, the arrival is at ~2 s and
the narrowing is still visibly running at 42 s. **More than a third of the evidence is
outside the window the classifier is handed**, so no feature computed on it could encode
this however cleverly written.

`analysis/coda_probe.py` measures candidates on the 9,140 labelled rows (33 quake);
`analysis/coda_ab.py` does the correlation matrix and the A/B against the existing 17.

- **Best candidate `drop_diff_hi_lo_db`: ROC-AUC 0.871**, computable on 100 % of rows,
  no thresholds. Better than any single feature we already have.
- **They are NOT redundant.** Largest Spearman anywhere is `drop_hi_db`↔`kurtosis` +0.50.
  The prediction that `decay_lo` would re-describe `dur3_s` was wrong: **rho 0.17**.
- **And it cannot be shown to help.** Nine candidates: mean per-fold delta **+0.016**,
  positive in 2/5 folds. Pre-specified best two: **+0.042**, 3/5. Both flip sign. Pooled
  PR-AUC rises 0.4548 → 0.5354, which looks convincing and is not — pooling hides that
  two folds improved and two got worse by as much. **Underpowered, not disproved:** with
  33 positives across five folds one Geysers sequence moves PR-AUC by 0.25 and we are
  chasing 0.04. Revisit at ~100 positives; the measurement is built and waiting.
- **The sign is backwards from the physics**, and that is the finding to carry forward.
  Cultural triggers show the high band falling 11.7 dB further than the low; earthquakes
  show −2.0 dB. Very likely **saturation**, not propagation: the measure bottoms out once
  a band hits its own noise floor, and a truck's high band starts far above the HF floor
  while its low band barely clears the LF background. It reads "which band had more
  headroom to lose" — close to "how bass-heavy", not coda Q. Fix before claiming Q.

Two methodological bugs found, both of which would have produced confident nonsense:
the first verdict rule compared a **paired** delta against the **between-fold** spread
(far too conservative — both models see identical folds, so shared difficulty cancels),
and the guard-based features encoded *"passed the author's arbitrary thresholds"* rather
than a physical quantity, which is why the threshold-free `drop_*_db` set exists.

Kept in the repo on the `template_match.py` precedent: the measurement is the result.

## 🔊 THE M3.5 WAS *HEARD*, AND IT IS IN THE ARCHIVE (2026-09-04)

Kathy heard the Larkfield-Wikiup M3.3 as a **sound**, and a local Facebook group reported
the same. Audible earthquakes are real: above ~20 Hz ground motion couples into air
directly, and close shallow events are the ones that still have energy up there on
arrival. This one was 13.3 km away and 8.8 km deep (revised 09-04 from 12.4 / 7.4).

**It is in our data.** RMS before vs during, µV:

| band | quiet | event | ratio |
|---|---|---|---|
| 1–15 Hz | 2.7 | 1193 | 441× |
| 15–25 Hz | 1.5 | 267 | 180× |
| 25–35 Hz | 0.83 | 35.7 | 43× |
| 35–50 Hz | 1.1 | 17.5 | **16×** |

Still 16× above the floor hard against Nyquist. In the spectrogram it is a bright stripe
at the P arrival spanning all 50 Hz, gone in seconds — a bang, not a rumble.

**The ceiling hiding it was ours, not Nyquist.** `specgram.py` crops at 25 Hz (thread 5b).

**And the archive under-reports that band by up to 5.5×.** The ADS1256 runs at DRATE =
100 sps, so its sinc⁵ decimation filter is already rolling off inside the band of
interest: −6.6 dB at 30 Hz, −12.1 at 40, −19.6 at 50. `analysis/audible.py`'s
`undo_sinc5()` divides it back out. That is only honest because nothing else shapes
20–50 Hz here: the analogue RC is deliberately at ~1.7–8 kHz (`doc/rev2-frontend.md`) and
a 4.5 Hz geophone is flat in velocity above f0. Corrected, 35–50 Hz goes 17 → 96 µV. It
buys **no SNR** — signal and noise get identical gain — only amplitude.

**The correction checks itself, which was not designed in.** Above the corner frequency a
Brune source predicts velocity falling as f⁻¹. Uncorrected, ours falls as f⁻² from 5 to
45 Hz; corrected, f⁻¹. Undoing the sinc⁵ lands it on the textbook slope with nothing
tuned to make it.

**Published:** a "Hear the real thing" block on the Larkfield catch, live on both
dashboards. Every other clip on the site is pitch-shifted because 1–10 Hz is below
hearing; this one plays at **1:1**. The caveat sits *above* the player — it is 20–50 Hz,
and laptop and phone speakers roll off near 150 Hz and will play nothing at all.

**Curiosity logged:** a second faint full-band stripe ~16 s after origin, too early and
too broadband for coda. Possibly an immediate aftershock; not chased.

## 🐘 AN ELEGOO UNO AS THE INJECTOR'S BENCH MULE (2026-09-04)

The ATtiny85 has no serial port and no spare pin, so the burst timing and the button
state machine have never been observable on the thing that ships. An Uno R3 turned up,
and an ATmega328P is close enough that `calibrator.c` runs on it **unmodified** —
`calibrator/hal.h` supplies the four registers and three pins that differ, `bench.c` adds
a microsecond edge log and a UART. A mule running its own `burst()` would prove nothing.

Verified rather than asserted: **the ATtiny85 hex is byte-identical** to the pre-change
build, and `calfinder.py selftest` still agrees with the protocol constants.

    burst: 3 pulses logged, want 3
      PASS  width = 500.200 ms (want 500)
      PASS  spacing = 2000.788 ms (want 2000)

The +200 µs / +788 µs is `delay_ms_n()`'s loop overhead. Only the schedule constants are
overridable (`TICKS_PER_HOUR=1` → an "hour" is 8 s, so 48 h of soak takes 6.4 min); the
protocol constants are not, because `calfinder.py` reads them from that file.

Three bugs found by building it, all mine, all documented where they bit:

- **make cannot see a `-D` flag change**, so `make mule-flash MULE_SOAK_H=1` flashed a
  stale hex and I spent twenty minutes watching a board obey an instruction from six
  minutes earlier. The flags are a stamped file dependency now.
- **`bench_note()` drains and CLEARS TXC0**, so the drain inside sleep-entry waited
  forever for a completion already consumed. Hung the board solid.
- **Sleeping put 14 junk bytes per nap on the wire.** Parking PD1 as a driven output
  *before* releasing TXEN0 got it to 3; a throwaway `\r` on **each** side of the nap got
  it to 0. A frame sent only *after* the wake makes it worse — that frame is the one that
  gets eaten.

## 📄 THE CLASSIFIER, EXPLAINED (2026-09-04)

`readme/classifier.md` — the long version at undergraduate level: what STA/LTA is and why
it fires mostly at cars, how gradient-boosted trees work (residual = y − p, bagging vs
boosting, why small steps), why they suit 30 positive examples, why accuracy is useless at
a 0.21 % base rate, PR-AUC vs ROC-AUC on our own numbers (0.882 vs 0.999 on the same
rows), and **which earthquakes it misses** — nearly all far and weak, including an M3.2 at
43 km that scored 0.04.

**It also caught documentation drift.** The summary line in *Current system* claimed
75 % / 86 %; that was **p ≥ 0.5 on 14 positives, measured 2026-08-26**, promoted into the
summary without the "treat these as about right, not decimals" caveat that sat two lines
below it in the original entry. Re-measured today on 22 positives at the **deployed**
p ≥ 0.7: **42 % / 91 %**. Lower, and trustworthy for the first time. `architecture.md`
also now documents both AIs — the classifier, and that this was built with Claude Code.

## 🏠 THE ONE WE FELT: M3.5 UNDER LARKFIELD-WIKIUP, 12 KM (2026-09-03)

> ⚠️ **REVISED 2026-09-04.** USGS moved it: **M3.54 → 3.34, 12.4 → 13.3 km, depth
> 7.4 → 8.8 km**. This entry is left as written, because it records what was known on the
> day; every *live* surface (the Catches page, `audible.py`, Current system above) now
> carries the revised numbers. Note that this entry's "the hypocentre did not move" was
> true of the same-day review and is no longer true of the catalogue.

17:33:27 UTC, 38.498°N 122.718°W, depth 7.4 km, on the Rodgers Creek fault this station
was sited to watch. Charles felt it in the house before any instrument said so. The
detector fired at 17:33:29 with p(quake) 0.998 (hf_lf 0.32 against 1.2–5.5 for the fourteen
cultural triggers around it); the harvest puts the 1–15 Hz peak at **6,843 µV, five times
the M4.2 Cloverdale's 1,406**, with the ADC still 7× from clipping. P broke out at +2.2 s
against a predicted +2.4. Against NP.1835 the RMS ratio is 1.31×, peak 1.82×, envelopes
coincident through the whole coda; 1835's own noise floor (1.7 µm/s) is visible before the
P wave where ours (0.3) is not.

The catch pipeline ran by hand the same hour: harvest row appended, `catch_picks` (P at
+2.56, the onset of the largest swing), `render_catches`, `refstation_compare`,
`catches_data`, `catch_sparklines`, `catch_audio`, `detection_map` (35 confirmed, range
unchanged). Two things changed on the way. `refstation_compare` now draws **each panel's
own predicted P and S**: 1835 is 1.3 km further from this epicentre than we are, so its
arrivals are 0.25 s later, and drawing our marks on its trace was wrong (Charles caught
it). And the Catches page folds each featured catch to three lines with a disclosure for
the trace, sound and story — seven full cards in a row scrolled forever.

USGS reviewed the solution the same afternoon and the hypocentre did not move; the
weekly `reharvest` will still redo the row, but nothing here changes. The "felt" slot on Catches now takes the strongest felt event rather than
assuming there is only one.

**Does 1835 hear P late?** On this event its onset lagged ours by 0.60 s where geometry
allows 0.25, and the obvious story was the alluvium under it. `analysis/refstation_delay.py`
asked every confirmed event the same question (catch_picks' causal AIC picker on both
stations, geometry from the catalogue epicentre): **19 usable events, median excess
+0.03 s, MAD 0.20** — no station delay. The far events (Geysers, 40+ km, where geometry
is insensitive to epicentre error) sit at −0.03 median; the near ones scatter ±0.3 s,
which is what a 1–2 km error in an automatic epicentre does to a 12 km path. The
reviewed solution then landed WITHOUT moving, so the location story died too, and
`analysis/network_residuals.py` (every NCEDC station within 40 km, same picker) settled
it: 42 picks, 1835 at +0.08 s in the middle of the near-field crowd, **OAKM1 at −0.20 s,
the early one**. Across five catches we are ~0.1 s early relative to the network median
on the near events and on the median for the far ones — a near-surface effect (slab at
the foot of the hills vs the plain's sediment) and a sharper onset for the AIC picker,
not a clock: a clock offset would be the same at every distance, and chrony on the
station reads −67 µs against the GPS host with a ±3.6 ms bound. No hardware test wanted. `doc/refstation-delay.png`. Aside from the same run:
our own first breaks come in ~1 s AFTER the harvest's straight-line prediction at
40+ km (median +1.07 s over all 19), which is the Vp 5.19 line lacking its +0.30 s
intercept plus the AIC pick landing on the first strong swing rather than the emergent
break — worth a look before anyone quotes those residuals.

Charles replied to the NSMP thread today, briefly and with no open items: the M3.5 as a
same-day example, the setup in a paragraph, and the link to `readme/reproducing.md`. Next
contact after the injector has a result.

Also today: the helicorder lost its ±3-row clip and gained an asinh knee at one row, so
the M3.5 draws four rows tall with its shape instead of a bar off the page; the standard
spectrogram gained headroom (−25..+25 dB on the lower 70 % of the colormap, +25..+70 on
the rest) after the M3.5 rendered as a yellow block for ten seconds; every catch image
re-rendered. And the readmes now mention the stratum-1 clock (Charles).

## 🔓 THE REPO IS PUBLIC (2026-09-02)

github.com/cmcguinness/Seismo went public tonight so the 1835 comparison is reproducible
by the people it was sent to. History was rewritten first: the outreach plan, the 1835
site notes and the visitor analytics moved to a private sibling repo (`Seismo-private`),
and contact names came out of every file and message. `README.md` is the front door,
`LICENSE` is MIT. From here on, STATUS entries and commit messages are public writing.

## 👀 WHO IS VISITING: A DAILY DIGEST, NOT A LOG DUMP (2026-09-02)

**The NSMP data-centre manager replied the same afternoon**, warmly, offering to check
1835's metadata and pointing at the ANSS site-characteristics compilation (Schleicher et
al. 2021, sciencebase 6183f02cd34ec04fc9bf7f8f): 1835 has no measured Vs30, only proxies
(290-540 m/s, class C/D). `analysis/refstation_spectra.py` then showed the 1835/OAKM1
ratio is flat over 5-15 Hz (slope -0.06), so the 1.2x is our sensitivity, not the site:
`doc/refstation-spectra.png`. Next contact after the calibration injector has a result.

Now that the NP.1835 email is out, Charles wanted to know who reads the public dashboard.
Two obstacles first: the site is proxied through Cloudflare, so the nginx log on apps02
held Cloudflare's edge addresses, not visitors'; and the live view's 3 s poll was most of
the log. Fixed the first with `/home/dokku/seismo/nginx.conf.d/realip.conf` (Cloudflare's
published ranges + `real_ip_header CF-Connecting-IP`); real addresses from 18:52 UTC.

**The visitor digest** (code in the private sibling repo `Seismo-private`; cron: ingest
hourly, digest + report 14:00 UTC, DB-IP refresh monthly) tails the log into **Postgres** (Dokku
service `seismo-visitors`, like every other database on apps02; the host cron job reaches
it by container address, DSN in `/etc/seismo/visitors-db.dsn`), resolves each address
once (DB-IP lite city + ASN via python3-maxminddb), and classifies every (day, address):
**reader** = fetched a page AND rendered something (asset, /live-data poll, or own-site
referrer), or 20+ polls; **crawler** = never sent a browser-looking User-Agent that day;
**scanner** = the rest. Digest to the **`seismo-visitors`** ntfy topic: readers,
pageviews, scanners, crawlers, top pages, referrers, **US states** and countries,
networks (hosting hidden), and a higher-priority line when a visitor comes from a
research or agency network. Our own report at **https://seismo.mcguinness.ai/visitors/**
(basic auth, `access_log off`):
readers/scanners per day (30 d), a continent > country > state > city
tree of readers, pages, referrers, networks, what the scanners probed for. Lines before
the real-IP fix (18:53:30 UTC) are never ingested: Cloudflare's edges geolocate to San
Jose and would look like Bay Area readers.

Started with GoAccess and replaced it the same evening: everything actually wanted
(readers vs scanners, states, excluding pre-fix lines, history past the 7-day log
rotation) meant parsing the log ourselves anyway, and its panel stops at country.

Two things learned on the way: apps02 had never had ntfy credentials (the dashboard's
own dc_watch push there could not have worked), so pi5's `/etc/seismo/ntfy.env` was
copied over and the `seismo` ntfy user granted write-only on the new topic; and
**ntfy.mcguinness.ai is now behind Cloudflare** despite the reference doc, whose WAF
answers Python-urllib's User-Agent with `403 error code: 1010`. Any named agent passes.

Caveats: the organisation is only as good as the ASN database (a phone reads as a
carrier); federal traffic often exits a shared DOI block; 2026-09-01 and earlier show
Cloudflare as the network. Refresh the databases monthly (cron does, 3rd of the month).

## 🪞 THE CATCHES PAGE NOW SHOWS THE REFERENCE STATION, AND THE TABLE IS DATA (2026-09-02)

Prompted by the outreach plan (kept in the private sibling repo): the first move toward NCEDC is
an email to the USGS strong-motion group about NP.1835, and the thing to link is a page
that shows our record beside theirs. So the Catches page was restructured.

**`analysis/refstation_compare.py`** puts NP.1835 (response removed to velocity) and
OAKM1 (counts × the provisional 9.0 V/(m/s)) on the same axes in 5–15 Hz, over the
harvest's own P/S window, with the envelopes overlaid on a log panel. Nine featured
catches got figures (`dashboard/catches/ref-*.png`, ~60 KB each after pngquant); every
confirmed 100 sps event got a ratio (`refstation.json`). **The envelopes coincide** —
Middletown, the Santa Rosa M1.8, San Leandro, and even Petrolia at 319 km, where both
instruments show the same Pn and Sn bursts. Residual ratio over the 26 events the
reference sees clearly: **median 1.21×**, so the 3.2× correction is right to within the
site scatter (a few events sit at 2–3×, always the same way: 1835 louder). Two honesty
flags travel with each ratio: the reference at its own floor (RMS ≥ 2.5× or peak ≥ 6×
its pre-event level, absolute floor from `refstation.py`), and the amplitude epoch
(events before the 2026-08-07 rebuild are shown with † and never averaged).

**`analysis/catches_data.py`** writes `dashboard/catches/confirmed.json` from the same
`detection_map.calibrate()` filter the map uses, joined with the ratios. `catches.py`
reads it for a **summary table of all 35 events** (34 in the fit + Petrolia, flagged),
a **uniform stat strip** on each featured catch (magnitude, distance, depth, envelope
peak, envelope SNR, predicted P, sustain, low/high band, vs NP.1835), and a
**reference-station section** with the method and the headline residual. The prose
write-ups stay as commentary. Nothing numeric on the page is hand-typed any more.

Dropped on purpose: the harvest's `triggered` column. It is computed against whichever
copy of the events log was on the Mac at harvest time (the pi5 copy ends 08-30), and it
said "no" for Middletown, which alerted. Not a page-worthy number until the harvest
reads the canonical log.

Refresh after a new catch: `refstation_compare.py <origin> --harvest`, then
`catches_data.py`, then `pngquant --force --skip-if-larger --quality 70-90 --ext .png`
on the new figure. St. Helena (07-25, 60 sps) has a write-up but no row or figure.

## 🎯 THE CATCHES PASS: MEASURED P PICKS, ONE FRAME, AND A VELOCITY RESULT (2026-09-02)

Started as a cosmetic ask — make the playback waveform line up with the trace image
above it — and turned into the most useful measurement of the day.

**Why it could not be done cheaply.** The catch images were made ad hoc over weeks at
different widths (1400 and 1150 px) with different windows. A detector run over the old
set returned **four outright failures and three impossible answers** (the t=0 line placed
*after* the P line). Reverse-engineering geometry from pixels is not a foundation.

**So the renderer now emits it.** `quake_share.py` writes a `.geom.json` beside every PNG
(axes box + plotted window), and the axes literals are named rather than repeated.

**The picks are MEASURED.** `quake_share` is explicit that `--p` must be an onset picked
off the trace, never predicted from catalogue distance. `analysis/catch_picks.py` picks
all nine, `catch_picks.json` records them; taup supplies only a **search window** — where
to look, never the answer — and the residual is reported so the difference stays visible:
**median +1.24 s, spread 0.66 s**. Residuals near zero everywhere would have meant the
picker was echoing the prediction.

**Three wrong pickers first**, each caught by the one independently recorded number, the
+9.06 s the page already carries for Cloverdale:

- ✗ envelope walk-back on a **zero-phase** filter → 6.81 s. `sosfiltfilt` smears a loud
  transient *backwards* and the walk-back follows the precursor. (Same acausal trap
  `calfinder.py` hit from the other direction the same day.) Causal filter now.
- ✗ AIC alone → 5.51 s: the coarse trigger fired on cultural spikes at 4.2× and 4.8× the
  median floor, on a night whose noise p99 was already 3.75× median.
- ✗ "loudest in ±15 s" → four picks 5–9 s late by finding **S**, which at 88 km is 12 s
  behind P and far louder. ±4 s excludes S; taup is good to ~1–2 s locally.

**⭐ THE RESULT.** Over the 8 local events (<100 km) the measured picks show iasp91
running **systematically early**:

| model | median error | mean \|error\| |
|---|---|---|
| iasp91 (global) | **+0.94 s** | 1.02 s |
| station's own 5.19 km/s | **−0.14 s** | 0.62 s |

Petrolia at 319 km reverses it exactly as it should — taup −0.63 s, local model
−16.61 s, because the local model has no Pn. Nine independent picks now support keeping
**both** models and the crossover between them, which is what `eventcheck.py` does.

**The frame.** Every image spans `[pick−10, pick+40]`, anchored on its own measured P
rather than on origin — no origin-relative window frames both Santa Rosa (P at +2.2 s)
and Petrolia (+45.2 s). 50 s, inside the audio player's 60 s cap, so image and clip share
one window. All nine sidecars now report identical axes and identical 50.0 s spans.
Result: the playhead sits **0 px** off the figure's plot box on both edges.

⚠️ Images and clips are served with long cache headers (correct — they are static) but
they must AGREE: a cached clip beside a freshly rendered image is a misaligned playhead,
the exact bug being fixed. Both URLs now carry an mtime+size version tag.

## 🔊 SONIFICATION, REFINED BY EAR (2026-09-02, later)

Four rounds of Charles listening and correcting, each one a real defect:

- **12 → 13 bands.** 13 tones is 12 intervals, so across exactly 2 octaves each step is
  exactly 2 semitones: the compressed mode now lands on a **true whole-tone scale**,
  A2 B2 C♯3 D♯3 F3 G3 A3 B3 C♯4 D♯4 F4 G4 A4, every interval 200.00 cents. It falls out
  of the existing power law for free. At 12 the steps were 2.18 semitones and the chord
  sat permanently a few cents sour. (Worth knowing: the whole-tone scale *cannot* exist
  in just intonation — six major whole tones overshoot the octave, six minor ones fall
  short. It closes only under equal temperament.)
- **440 → 220 Hz centre**, because earthquakes are rumbly. Not compensated for the ear's
  reduced low-frequency sensitivity: a per-band loudness trim would misstate relative
  ground amplitude, which is the one thing this rendering is faithful about.
- **The playhead led the sound by ~0.5 s.** 175 ms of that was mine before the audio
  device was involved — the envelope follower's 120 ms τ plus 50 ms of gain smoothing —
  and `outputLatency` reports 0 until the context is running, so it is read every tick.
- **✗ Subwoofer mode was raising the pitch.** ×64 was chosen because six octaves was
  *tidy*, which is a property of the transform, not the result. The two mappings cross at
  3.03 Hz and nearly all our energy is above that, so ×64 put the Middletown clip's
  median energy at **333 Hz against compressed mode's 256** — with nothing below 64 Hz at
  all, so a subwoofer had nothing to reproduce. Now ×16: median at 83 Hz, bottom bands at
  16–30 Hz, which genuinely needs the sub.

## 🔊 SONIFICATION: /listen, AND A PLAY BUTTON ON EVERY CATCH (2026-09-02)

Charles's idea, and every parameter came from a constraint he set rather than a default
I picked. Live on both dashboards.

**`/listen`** — the ground, live. Twelve band-passes across 1–15 Hz run on the 100 sps
samples in JavaScript; each band's envelope drives one oscillator's gain. The ground
never enters the audio graph as audio, only moves gains, which is why a 100 sps source
and a 48 kHz context never have to meet. No server work: it runs on what `/live-data`
already serves.

**`/catches`** — nine of the ten featured events carry a play button, the same engine fed
a pre-rendered clip. Still 1:1 real time. A waveform strip is drawn from the clip's own
samples with a copper playhead and a P marker; drawing it in the browser rather than
overlaying the PNG means it cannot drift, and sidesteps the fact that the image and the
clip cover different windows. St Helena gets no button: it predates the owned archive.

**The mapping, and why it is a compression:**

- 1–15 Hz is **3.91 octaves**, one to three octaves *below* hearing. Not a filtering
  job — a transposition job.
- **A carrier cannot work.** Beating against 440 Hz shifts ADDITIVELY: 440 + [1,15] spans
  **0.045 octaves**, one note with a waver, at any carrier.
- Two tunings, switchable live and persisted: **Compressed** (110–440 Hz, 3.91 octaves
  squeezed into 2, plays on anything) and **Subwoofer** (×64, exactly six octaves up,
  64–960 Hz, *no compression at all*). Switching retunes only the oscillators, not the
  filter bank, so it works mid-playback and is an honest A/B — which makes the page's own
  caveat audible instead of something to take on trust.

**Four bugs worth remembering, three of them mine by construction:**

- ✗ **Dockerfile COPY is an explicit list.** `listen.py` was not on it, so the image built
  green, the container died on `import listen`, dokku kept the old one serving, and the
  only symptom was a 404. Nothing in the deploy output points at a missing COPY.
- ✗ **I invented CSS tokens.** `var(--accent-strong)` and `var(--bg)` do not exist here
  (`--copper` / `--ground` do). An undefined custom property resolves to *nothing* rather
  than erroring, so the playhead was invisible and both buttons unstyled — and this
  repeats a bug this project already fixed once. Every `var(--x)` is now checked against
  the defined properties.
- ✗ **The clip window was found by energy**, on the reasoning that an earthquake is the
  loudest thing near its origin. It is not: Geysers M3.2 came back with its "arrival" at
  +125.7 s and M2.8 at +188.3 s, both having found a louder truck. Anchored to the
  harvest's `tp_s` now.
- ✗ **The live button went disabled for the whole session**, so a 60 s listen could not be
  stopped. It toggles to "■ Stop", and `stop()` can now interrupt the buffering wait too.

⚠️ The page states plainly what it cannot hear: the ocean microseism at 0.07–0.15 Hz is
below the bottom of the displayed range *and* ~100× under this element's floor. An earlier
draft claimed we hear "the slow swell of distant surf"; Charles caught it.

## 🎚️ THE ZETA BIAS WAS THE FIT BAND; AND THE FIRMWARE COMPILES (2026-09-02)

Two findings from testing the injector's software path before the hardware lands, both
of which would otherwise have surfaced with a soldering iron in hand.

**`ringdown.py` could not represent zeta above 0.8 at all.** A damped oscillator rings at
w_d = w_0*sqrt(1 - zeta^2), so the fit's lower frequency bound of `0.6 * f_expect` was
*exactly* a ceiling of zeta = sqrt(1-0.36) = 0.80. Written as a bare `0.6` it did not look
like a limit on the quantity being measured. zeta 0.85 failed 11-12 times out of 12 at
**every** signal level including SNR 200 — more signal cannot rescue an excluded answer.
That matters because zeta is the unknown the injector exists to measure and the 0.6 in
`SS.OAKM1.xml` is a vendor guess. Now a `z_max` parameter, defaulting to 0.8 so tap
behaviour is unchanged (the bound earns its keep on taps, where a hard knock rings the
case); an injector drives the coil electrically and excites no case mode, so that path
can open the window safely.

**Then a systematic bias, and it was not noise.** A sweep showed zeta reading low, growing
with damping, and NOT improving with SNR. One experiment settled it: run the estimator on
a **noiseless** synthetic and the bias is still there, -0.002 at zeta 0.2 growing to
-0.159 at 0.9. That is also how two characterisations at different SNRs could disagree
about its *sign* — they were both looking at a noise-independent effect through noise.

The mechanism is in the fitted w_d, systematically high at large zeta (2.48 Hz against a
true 1.96 at zeta 0.90); since zeta = alpha/hypot(alpha, w_d), over-reading w_d under-reads
zeta. A heavily damped ring-down is **short and therefore broadband** — nearly a single
pulse, content from near-DC to tens of Hz — and band-passing to 0.2-20 Hz truncates both
tails, leaving something that looks more oscillatory and less decayed than the truth.

| zeta | 0.2–20 Hz (noiseless) | 0.01–49 Hz | real noise @SNR 50, 0.2–20 | real noise, 0.05–45 |
|---|---|---|---|---|
| 0.30 | −0.006 | −0.001 | −0.006 ±0.01 | **+0.001 ±0.01** |
| 0.60 | −0.047 | −0.005 | −0.046 ±0.04 | **−0.005 ±0.07** |
| 0.85 | −0.131 | −0.008 | −0.066 ±0.13 | −0.066 ±0.10 |
| 0.90 | −0.159 | −0.009 | | |

Default band is now **0.05–45 Hz**. It trades a little scatter for most of the bias, which
is right *for this instrument specifically*: **bias does not average away and scatter
does**, and the injector fires 12 releases a day forever. A week is ~84 releases, so 0.10
of scatter becomes ~0.01 of standard error while a 0.046 bias would have stayed 0.046
however long we waited. ⚠️ Still open: the −0.066 residual at zeta 0.85 on real noise that
widening does not touch. And do **not** narrow the band back to reject drift — de-trending
the short fit window is the right tool and does not distort the transient's spectrum.

**The firmware compiles.** `brew trust osx-cross/avr` cleared the way; avr-gcc 9.5.0 and
avrdude 8.2 are installed. First build failed for real: `held_long()` called `delay_ms_n()`
defined below it, so C took the implicit declaration then rejected the static definition.
Clean afterwards: **330 bytes of flash, 1 byte BSS** — 4 % of the ATtiny85. Added
`_Static_assert`s for what a compiler can check, one of which is a genuinely silent
failure: `burst()` computes `SPACING_MS - PULSE_MS` in `uint16_t`, so swapping those
constants wraps to ~65 s between pulses and the only symptom is calfinder quietly finding
nothing, months later. Verified the assertion fires by actually breaking it.

## 🎣 M2.6 MIDDLETOWN — 34th CATCH, FIRST FROM THE COLLAYOMI ZONE (2026-09-02)

03:49:01 UTC, 35.4 km due north, depth 4.2 km, **felt (DYFI MMI II)**. Peak 73 µV in
1–15 Hz, SNR ~46×, detector ratio 116, `p_quake` **0.999**, alert pushed at p=1.00.
Independently confirmed by eventcheck's empirical null at **p=0.008** — zero of 119
equivalent noise windows come close.

**Not The Geysers**, which is worth stating because 849 of the ~990 catalogued events we
see between 30 and 50 km are Geysers/Cobb induced seismicity in a narrow 335–350° band.
This arrived at bearing **1.3°**, 15.6 km ESE of the field, in the Collayomi fault zone —
tectonic, not steam-field — and it is the first one we have caught from there. Four
earlier Middletown events (M0.46–1.52) all went past unrecorded.

**The local velocity model beat the global one.** P broke out at **+7.07 s**. The station's
own 5.19 km/s relation predicted +7.18 (0.11 s off); iasp91 said +6.10, a full second
early. At local distances the crust here is genuinely slower than the world average.

**The far-field exclusion is now enforced in code.** The re-harvest gate blocked its own
publish: USGS revised Petrolia 4.84 → 4.74, its residual shifted, and it *qualified* as
confirmed — which would have moved the published validated range 88.8 → 318.6 km. The
exclusion described in STATUS as "deliberate" was never actually enforced; it held only
because a filter happened to reject it, and a routine magnitude revision undid that.
`EXCLUDE_FROM_FIT` now keys on origin time, the one field a revision cannot move. Petrolia
is still *drawn* via `FAR_CONFIRMED`, just not fitted. With that in place the gate passed:
**33 → 34 confirmed, reach unchanged at 88.8 km**.

Also: `detection_map.py` writes `detection-range-map.json` beside the PNG, and `catches.py`
reads it. That count went stale twice in one day — the prose said 32 while the map's own
legend said 33, then 33 after the harvest moved to 34. Anything derived from the
calibration is now read from it.

## 🔎 eventcheck COULD NOT SAY NO (2026-09-01/02)

Asked "did we see this?" about an M2.3 at 166 km — 1.9× beyond our reach — `eventcheck.py`
answered **LIKELY DETECTED, ratio 4.16**. It is not there: at the true arrivals the
envelope reads 0.99 µV (P) and 0.63 µV (S) against a 3.13 µV background, sustain 0.0 s.

Three faults, compounding:

- **It compared unequal windows.** Noise was peak-to-peak over 18 s, signal peak-to-peak
  over 44 s, and **peak-to-peak grows with window length** — so the ratio sat above 1
  whether or not an earthquake happened. On that event the noise window's own pp (21.0 µV)
  equalled the signal window's (20.5).
- **Constant-velocity travel times**, which have no Pn, so past ~150 km they run late —
  +4.8 s on P — sliding the box off the arrivals onto the coda.
- **No sustain guard**, the one that saved the Toms Place null test.

Then a second pass, because a fixed threshold could not survive daytime background: for
the M2.1 near Ukiah the 2–6 Hz p99 was 0.78 µV over a 170 s noise window and 2.70 µV over
270 s, purely because one burst fell outside the shorter one — and a "2.9× detection"
evaporated when the window grew. It now judges **non-parametrically**: slide the exact
two-box signal mask back through the pre-event noise and count how often background alone
matches it. Controls at both extremes: M1.8 at 2.8 km p=0.008, M4.8 Petrolia p=0.012,
M2.3 Challenge p=0.147, M1.78 Toms Place p=0.383, M2.1 Ukiah p=0.527.

**And the same class of bug existed in a third place.** The travel-time audit found
`trigger_dataset.py` — the *labeller* — still on `origin + dist_km/5.19 + 0.30`. No labels
change today (max error 2.38 s over the confirmed set against a 43 s window), but it is
latent: the error grows to 16 s at Petrolia's 318 km, and the day a far event becomes
confirmed that shift moves the window off the arrival entirely. It reads `tp_s` from the
harvest now. One travel-time authority remains.

## 🧪 NOISE AUGMENTATION: +0.09 TO +0.14 PR-AUC ON REAL ROWS (2026-09-01)

Positives are the bottleneck -- 33 events at ~5/week, set by seismicity inside 89 km.
Template matching was meant to add real ones and does not work here (its own entry
below). So: bury the events we have in real archive noise and manufacture the weak,
barely-triggering positives the catalogue supplies only a handful of.

`analysis/augment.py` -> 792 rows from 58 real ones. Measured on REAL rows only:

| | baseline | +aug |
|---|---|---|
| overall PR-AUC | 0.337 | **0.480** |
| displayed slice (ratio>=20) | 0.760 | **0.882** |
| deployable, ratio>=10 | 0.694 | **0.784** |
| deployable, ratio>=20 | 0.868 | **0.895** |

⚠️ With 33 independent events these intervals are wide. The gain is consistent across
all four slices, which helps, but this multiplies SAMPLE COUNT, not INFORMATION --
there are still 33 earthquakes in there, and it will not improve generalisation to
genuinely new sources.

**What had to be right, including two things that were not at first:**

- **Real noise, not synthetic.** From our own archive, across the day so the diurnal
  range is represented, and >=180 s from any catalogue event so an augmentation cannot
  quietly contain a second earthquake. Gaussian noise is the wrong distribution: this
  background is cultural, impulsive and non-stationary, and separating quakes from
  white noise is not the problem we have.

- **peak_ratio is transformed analytically, not re-measured.** ✗ *First attempt:*
  re-run `server/stalta.py` over the augmented window. It does not reproduce the
  detector and structurally cannot -- on pi5 the STA/LTA runs CONTINUOUSLY, so its 30 s
  LTA carries hours of history. Cold-started on a 150 s lead it reported peak_ratio 5.2
  where the log says 61.2, and 2149 where the log says 8535. Worse, many real positives
  sit barely over the threshold -- one is **4.07 against trig=4.0** -- so a slightly
  different LTA means they do not re-trigger at all, and **60% of events were lost**.
  ✓ *The physics gives it directly:* the CF is energy, so R = 1 + A²/σ², and adding
  independent noise at α times background gives **R' = 1 + (R−1)/(1+α²)**. Exact,
  monotone, starts from the real logged R, needs no detector state. 0/792 rows disagree.

- **Missingness is carried through.** ✗ `hf_lf` is absent from 25 of the 58 real
  positive rows (older `events.log` schema). Filling it in for augmented rows only
  would have made them identifiable -- and since every augmented row is a positive, the
  model could have used that as the label. Now 46% missing in aug against 43% real.

- **Rows below the trigger are dropped** -- 54% of attempts, rising with α
  (288/252/138/90/24 kept). The classifier only ever scores things that triggered.

- **Groups are inherited.** Augmented rows carry their source event's `origin`, which
  is what `trigger_train.py` groups positives on, so every derivative lands in the same
  CV fold. They are also removed from every test fold and from the holdout: a PR-AUC
  counting synthetic positives would be scoring the augmentation, not the classifier.

Sanity check worth keeping: aggregate `snr_env` RISES with α, which looks wrong until
you see it is survivorship -- at high α only loud events still clear the trigger. Per
source row it falls monotonically in 22/23 cases.

## 🧬 TEMPLATE MATCHING: BUILT, MEASURED, DOES NOT WORK HERE (2026-09-01)

Recommended as the best route to more positives, on the published 5–10× catalogue yield.
On our data it returns nothing, and the reason is physical rather than tuning, so the
negative is written into the module rather than left to be rediscovered.

The machinery is right: each template recovers its own source event at cc 0.97–1.00 over a
full day of archive. But every *other* catalogue event that day — including forty Geysers
events in the same field as 21 of the templates — sits at cc 0.20–0.33, exactly where
noise sits. Pairwise over all 33 templates: **max off-diagonal 0.390, median 0.180, zero
pairs above 0.4**. The most similar pairs are geographically unrelated (Kenwood with
Hidden Valley Lake), so even those are coincidence.

Template matching needs **repeating events** — the same patch of fault — not events from
the same region. Similarity survives co-location to about a quarter wavelength; at 43 km
our dominant frequency after attenuation is ~3–8 Hz, so the wavelength is 0.6–1.7 km and
the requirement is **150–400 m**. A geothermal field is seismicity spread through a volume
kilometres across. Two events both labelled "6 km NW of The Geysers" are routinely many
wavelengths apart — including the two M3.2s 109 seconds apart on 2026-08-12, which do not
correlate with each other either. The published yields come from aftershock sequences and
creeping-fault repeaters, where multiplets genuinely exist.

Kept, because it is exactly right for the case it was built for: an aftershock sequence on
a fault beneath us would produce real multiplets. A `similarity` subcommand now tests the
premise in seconds and gates any scan — if no two templates correlate, no unknown event
will correlate with one either, and a scan can only return noise dressed as detections.
Re-run it as the catalogue grows; the day a pair clears ~0.6, scanning is worth it.

## 🔧 CALIBRATION INJECTOR: BOM, BURST FINDER, FIRMWARE (2026-08-31)

**Why.** Everything downstream — the StationXML below, every magnitude, the whole
sensitivity claim — rests on f0 and zeta, and we do not know either. The plan is an
inline box between the Pi and the geophone that closes a PhotoMOS into the coil
**four times a day, forever**, so the archive accumulates transients whose *input is
known*. `ringdown.py` fits f0 and zeta from the release. Nothing has to be touched, so
nothing has to re-settle (the ~35 min settling tax after handling the rig).

**`doc/BOM-calibrator.md`** — all through-hole, D-series Neutrik in/out, `ATTINY85-20PU`
in a socket, `AQY212EH` PhotoMOS, LM4040 2.5 V reference, three CR2032s (one for the
micro, two in series for the injection leg). Notes worth keeping: the LED goes on
**MISO not MOSI** (MISO is driven by the ATtiny, so the load sits on a driver we
specify; on MOSI it hangs off the programmer's output, and USBasp clones vary); the
**factory fuses are already correct** (1 MHz via CKDIV8, BOD off, RSTDISBL clear), so
the right move is to read them and change nothing; and the CKDIV8/slow-SCK trap that
makes a healthy chip look dead (`-B 8`).

**`analysis/calfinder.py`** — finds the bursts again in the archive. It has to do two
jobs at once: **mask** them, or ~1500 spurious triggers a year walk into the classifier's
training set against ~33 real positives; and **feed** them to `ringdown.py`, since they
are the only signal in the archive whose input we know.

Detection is on **repeatability, not shape** — the three units of a burst are
near-identical waveforms — because f0 and zeta are precisely the unknowns, so no
template can be known in advance. Isolation ("exactly three, then silence") rejects
periodic machinery.

**The self-test was necessary and not sufficient.** It caught four defects that were
mine by construction: alignment grid-searched at 50 ms (81° of phase at 4.5 Hz);
masking the isolation test so chance noise correlation read as a fourth repeat;
unit 1 being both template and member, so it self-projected to 1.0 — a bias that
rejected bursts *for being well correlated*; and a 0.1 s envelope burying a well-damped
element's 20 ms spike below the trigger. But the two that mattered only appeared when
**real archive data** went through it:

  - **Narrowband oscillation.** 9 "bursts" in 5.6 h with no injector attached. A
    sustained wavetrain is self-similar at every lag near a multiple of its period, so
    searching ~40 lags for the best correlation always finds one. Every decoy I had
    written was impulsive; the whole class was untested. Fixed by using what we *design*
    rather than asking correlation to work harder: a unit is two steps `PULSE_S` apart
    and then **silence**, where oscillation fills the unit.
  - **A fading periodic source.** One survivor in 749 h, at `rho_out` 0.85 — its
    neighbour correlated at 0.85 — which slipped through only because the AND with
    amplitude let a source that was *running down* pass. Isolation is now two-tier.

**Measured false-positive rate: zero over 749 h of real archive.** Re-run that scan
whenever the gates are touched; that is now in the module docstring.

**A hardware requirement fell out of it.** The detection floor depends on damping
(SNR ≥ 14 at zeta 0.3, ≥ 40 at zeta 0.85) — and damping is the unknown, so the injector
must be sized for the worst case: `SNR_SPEC = 50`, now in the BOM beside the 249 kΩ. If
bursts come out weak the answer is a smaller resistor, **never** a lower `RHO_MIN`:
that threshold is the entire decoy rejection.

**`calibrator/calibrator.c` + `Makefile`** — fires the pattern after a firmware-enforced
`SOAK_H = 48` of silence, so the archive holds two clean diurnal cycles of "off" before
the first burst rather than that depending on remembering not to install it yet.
Timekeeping is deliberately bad (watchdog RC, drifts with temperature): the burst is
identified by shape, `calfinder` *measures* the spacing, and the drift usefully walks the
bursts through the diurnal cycle. **The firmware and `calfinder.py` are two halves of one
protocol and nothing at runtime would notice them drifting apart** — the bursts would
just stop being found, silently, months later — so the self-test parses `calibrator.c`
and fails on a mismatch.

⚠️ **Not yet compiled** — avr-gcc is not installed on the Mac (`brew tap osx-cross/avr &&
brew install avr-gcc`, then `cd calibrator && make`). Nothing else blocks on it.

## 📐 INSTRUMENT RESPONSE: THE DATA CANNOT GIVE IT, SO A DECLARED GUESS (2026-08-30)

Tried to fit the response from data — spectral ratio against USGS NP.1835, 1.6 km away
(`analysis/response_fit.py`). **It cannot be done with what we have, and the script
documents its own negative result** rather than being deleted: residual 0.298 (2×
scatter), f0 indistinguishable anywhere in 2.5–4.5 Hz, per-anchor zeta 0.39–0.70,
sensitivity spread 4.4×. Five anchors over a fixed path is not enough to separate
instrument from site.

So `analysis/make_stationxml.py` writes `station/SS.OAKM1.xml` from an **explicitly
declared guess** — f0 4.5 Hz, zeta 0.6, 9.0 V/(m/s) — as two stages (PolesZeros M/S→V,
Coefficients V→COUNTS). Two zeros at the origin and a conjugate pole pair, standard
moving-coil. It is honest about being provisional, and it is what the injector above
exists to replace.

Also fixed here: `COUNTS_PER_VOLT` was **2× wrong** — the ADS1256's full-scale range is
±2·VREF/PGA, not ±VREF/PGA.

## ⏱️ GPS CLOCK HOST IN SERVICE; THE STATION IS OFF POOL NTP (2026-08-30 16:20 UTC)

`pi3chrono` moved to its final position: antenna sited, **Ethernet only** (Wi-Fi radio
disabled — `nmcli radio wifi off` plus autoconnect off, so a clock server has one path and
one address). Serving the LAN via `allow 192.168.4.0/22`.

| | before | after |
|---|---|---|
| **station** (`seismo.local`) offset vs GPS | **+3.0 ms** | **746 ns** |
| clock host vs GPS | — | 50 ns, skew 0.022 ppm |

The station moved from `systemd-timesyncd` against the Debian pool — which had stretched
to a **34-minute poll**, leaving the Pi running free on an uncorrected crystal between
updates — to chrony against `pi3chrono.local` by name (mDNS; it is a DHCP lease), `prefer`,
`minpoll 4 maxpoll 6`. Pool entries stay as a fallback so the station degrades to stratum 2+
rather than to nothing if the clock host dies. **chrony slewed, it did not step** (3 ms is
far under `makestep`'s 1 s), and the recorder logged **dropped 0 / glitches 0 / resyncs 0**
across the switch. Epoch row added: `timing`, absolute timestamps only — rate and
amplitudes unaffected.

**But the station's accuracy is now limited by its network path, not by the clock.** Its
root delay to the clock host is **7.0 ms** and ping confirms it: RTT avg 7.2 ms, min 5.4,
max 9.9, mdev 1.6. That is not wired Ethernet — the station's `eth0` feeds the *wireless
bridge* installed on 2026-07-20 to keep a Wi-Fi radio away from the ADC
([[wifi-tx-corrupts-acquisition]]), so the path traverses Wi-Fi whatever the interface is
called. chrony's own error bound on the station is **±3.5 ms**, not the sub-µs the host
achieves.

So the earlier prediction of "tens of µs at the station over Ethernet" was wrong: that
would need real copper to the garage. What was actually bought is a much better-controlled
*offset* (3.0 ms → sub-µs at any instant) and a 16–64 s poll instead of 34 minutes, with an
uncertainty floor of a few ms set by the bridge. At 100 sps one sample is 10 ms, so ±3 ms
is under half a sample and this is comfortably good enough — it is simply not the
microsecond regime.

Also serving the Mac (`/etc/ntp.conf` -> `server pi3chrono.local`; sntp reports
+3.8 ms ± 4.6 ms over Wi-Fi). `chronyc clients` shows both.

## 🪪 SEED IDENTITY CUTOVER: XX.OAKMT.00.SHZ -> SS.OAKM1.00.EHZ (2026-08-30 15:39 UTC)

Decoupled from the ISC wait, which was never a blocker. the ISC Data Collection Officer answered on
2026-08-05 that the ISC is happy to use FDSN-coded stations and there was no reason not to
have both; Charles replied the same day; the IR confirmation has not come in 25 days. But
**`SS` needs no assignment** — it is the FDSN code any single-station operator may use.

**⚠️ CORRECTED 2026-09-23.** This entry went on to say "nothing here ever depended on them.
The IR entry is a directory record, not a permission." **That is wrong.** FDSN's own
reserved-codes documentation says of SS: *"This code may be used by any institution running
a Single Station, the station should be registered with the International Registry of
Seismograph Stations. Care must be taken to ensure that the station code is not the same as
another station using the SS network code."* So IR registration is the **condition** on
using SS, not an optional directory listing — it is what stops two operators both calling a
station OAKM1. No assignment is needed; a registration is.

**The band code was a real bug, not a rename.** FDSN sets it by sample rate: **E is
80–249 sps, S is 10–79**. `SHZ` was correct at 57/60 sps and stopped being correct at the
2026-07-25 move to 100 sps, so every file since carried a band code contradicting its own
sample rate. Charles had `EHZ` right on the ISC form; only the code was wrong, and it took
comparing the two to notice.

**Two hardcodes that would have broken silently:**

- `seismo_dashboard.py` built `SID` as `f"{NETWORK}.{STATION}.00.SHZ"` and the rail printed
  a literal `00.SHZ` — both would have kept saying SHZ while the data said EHZ.
- `reharvest.py` synced day-files by the literal `XX.OAKMT.00.SHZ.D.{day}.mseed` and
  `trigger_dataset.py` read them the same way, so the weekly job would have quietly stopped
  pulling new files and harvested a frozen archive **with no error**. Both now match on the
  **day**, not the SEED id.

**The archive keeps both identities on purpose.** Pre-cutover files stay `XX.OAKMT.00.SHZ`
because that is what was written; `epochs.py` carries an **`identity`** boundary — not
amplitude/noise/timing, since waveforms are byte-identical across the line. Do not let a
future comparison treat this as a data discontinuity. `udp_collector` names files from the
**record header**, so it followed the station on its own and the archive was never at risk.
Day 242 holds two part-files, one per identity; `load_archive` prefers the larger, so that
one day is partial in the harvest. Accepted rather than merged.

**Verified end to end:** station logs `recording SS.OAKM1.00.EHZ`; the collector filed
`SS.OAKM1.00.EHZ.D.2026.242.mseed` within a minute; the detector restarted on `d041663`
and is emitting scored events; `/v1/live` serves; both dashboards render `OAKM1` / `00.EHZ`.

**apps02 carried an undocumented override.** The public dashboard kept saying `OAKMT`
after everything else had switched, because its dokku app had explicit
`SEISMO_NETWORK=XX` / `SEISMO_STATION=OAKMT` config set at some point and never written
down — so the code defaults never applied there. `SEISMO_CHANNEL` was *not* set, which is
why the same page rendered `00.EHZ` beside `OAKMT` and gave the game away. Now set
explicitly on apps02 (`dokku config:set seismo SEISMO_NETWORK=SS SEISMO_STATION=OAKM1
SEISMO_CHANNEL=EHZ SEISMO_LOCATION=00`). **`deploy.sh public` does not touch dokku config**,
so any future identity change has to set it there by hand as well; pi5's dokku app has no
identity config at all and takes the code defaults.

**Still outstanding:** the ISC IR confirmation. Nothing depends on it — we are already
publishing under the identity Charles told the ISC we would use. *(Arrived 2026-09-24;
see the entry at the top of this file. The "nothing depends on it" was itself wrong —
FDSN conditions use of `SS` on exactly this registration.)*

## 🏷️ LABEL GUARD + A FROZEN HOLDOUT (2026-08-30, later)

Two things, both cheap now and expensive later.

**The `sustain >= 2.0` guard now applies to the LABEL.** It was added to
`detection_map.calibrate()` and to the harvest's `seen` this morning but never to
`trigger_dataset.py`, which is where it matters most — that is the training label. One
positive dropped, exactly the right one: the **Toms Place M3.4 at 348 km**, whose 8.8×
spike lasts 1.35 s where every genuine catch holds 3.4–7.9 s. Two trigger rows.

Removing a single mislabelled positive out of 33 measurably improved the model:

| | before | after |
|---|---|---|
| PR-AUC, ratio ≥ 10 | 0.637 | **0.694** |
| PR-AUC, ratio ≥ 20 | 0.769 | **0.868** |
| Toms Place spike | 0.894 | **0.005** |
| confirmed positives below the 0.7 alert threshold | 0/33 | **0/33** |

The four local events all went *up* (M1.8 0.998, M1.4 0.951, M1.5 0.987, M2.1 0.998). So
the label was doing real damage, and this is a better before/after than the morning's
retrain because only the label set changed — same features, same data, same
hyperparameters.

**A held-out set is now frozen: `HOLDOUT_AFTER = "2026-08-31"` in `trigger_train.py`.**
Everything after that date is reserved — never fitted, only scored. It excludes nothing
today, which is the point: it costs nothing to start and cannot be arranged retroactively.
Every model so far has seen every row in the archive, so no evaluation to date is
out-of-sample in the strict sense — the grouped CV is honest about leakage between folds
but not about how many times these rows have informed a choice of feature, threshold or
filter. **Move the date forward only by deliberately promoting the holdout into training
and choosing a new one; never to make a number look better.**

This is the first concrete step toward the rigorous train/test set. Still open for that:
positives are defined by a filter rather than by recorded provenance, and the ~28,000
negatives certainly contain real earthquakes below catalogue completeness (the harvest's
own `smallest SEEN` is M0.2) — irreducible label noise on the majority class without a
second station, and a ceiling on measured precision that is not the model's fault.

## 🧠 CLASSIFIER RETRAINED — the very-local blind spot is closed (2026-08-30)

Four confirmed local events in 48 hours exposed it, and the depth double-count in
`trigger_dataset.py` (fixed in `bdf7137`) explained it: counting depth twice does most
damage where depth is a large fraction of the distance, so the close events — the only
counter-examples that could teach the model that a nearby quake is broadband — were
labelled at the wrong time and effectively poisoned.

**⚠️ CORRECTED 2026-08-30 — the mechanism below was wrong.** The original claim here was
that the model had learned *"far away means earthquake"*. Tested properly against all 33
positives it does not hold: Spearman rho(p_quake, distance) is **+0.147 (p = 0.42)** for
the old model and **+0.144 (p = 0.43)** for the new one — no distance relationship in
either. The old model's five sub-threshold positives had a **median distance of 38 km**,
mid-range, not local. What actually separated them was that they were **weak, spiky and
short**: median snr_env 6.3 against 13.3 for all positives, kurtosis 8.1 against 3.7,
duration 10.8 s against 15.2 s, peak_ratio 23 against 33. That is an ordinary small-sample
failure — 19 positives left too few examples near the decision boundary — not a spatial
confound. The two-event comparison below is real but was generalised from n=2 and should
not be repeated as a finding.

**What prompted the retrain.** The M2.1 at The Geysers (43 km) and the M1.5 at Larkfield
(16 km) are near-identical triggers — STA/LTA 77 vs 82, peak 19.9 vs 21.7 µV — and the old
model scored them **0.994 vs 0.181**. That contrast is genuine; the explanation offered for
it was not.

**Retrain:** refreshed `events.pi5.log` from pi5, rebuilt the features on the corrected
labels, and refit. Positives **31 → 58** in the dataset, **19 → 33** in the deployable
`peak_ratio >= 10` slice. Also stamped the `trained` date instead of the hardcoded
`"2026-08-26"` literal — that string is what the detector prints at startup, so a stale
one makes a fresh model look like the old one in the log.

| event | dist | OLD p | NEW p |
|---|---|---|---|
| M1.8 Santa Rosa | 9.9 km | 0.988 | **0.996** |
| M1.4 aftershock | 9.0 km | **0.130** | **0.937** |
| M1.5 Larkfield | 15.7 km | **0.181** | **0.986** |
| M2.1 Geysers | 43.2 km | 0.994 | **0.991** |

Both events it got badly wrong now clear the 0.7 alert threshold, and the distant one did
not regress. The M1.8 was never scored at all in production (the window race, fixed in
`a12fe36`).

**A metric got worse and the model got better — read the numbers carefully.** PR-AUC on
the `ratio >= 20` slice fell **0.91 → 0.769**. That is not a regression: the old figure was
measured on a training set whose hard local positives were mislabelled or absent. Adding
genuinely difficult true positives lowers a measured PR-AUC while making the classifier
correct on exactly the cases that matter. The event-level table above is the real test,
and it is unambiguous. Do not "restore" the old number by dropping local events.

**FIXED, same day — see the entry below.** ~~A mislabelled positive is in the training set.~~ `trigger_dataset.py`'s positive filter
is `snr >= 3 and -1.2 < resid < 0.4 and lo_hi >= 1` — it never got the `sustain >= 2.0`
guard that was added to `detection_map.calibrate()` and to the harvest's `seen`. So the
Toms Place M3.4 at 348 km, which waveform inspection showed to be a **1.35 s cultural
spike**, is labelled `1` and the retrained model duly scores it **0.894** (the old model
said 0.003, which was arguably correct). The guard belongs in all three places. Not fixed
yet — it means another retrain, and that wants deciding rather than doing reflexively.

**Two further data-quality items noted, not fixed:**

- The M2.1 Geysers carries `label=0` in the feature set — it is a confirmed catalogue
  event, but it postdates the last harvest run, so it is training as a *negative*. The
  model scores it 0.991 anyway, so it is not fooled, but with 33 positives a mislabelled
  one is not free. The weekly re-harvest will absorb it.
- A 2026-08-12T06:15:46 trigger with **peak 110,187 µV** (110 mV) and `ratio 1.4 M` sits in
  the training data as cultural. That is a front-end artifact, not ground motion.
  `EXCLUDE` in `trigger_train.py` only covers the 07-31 → 08-03 fault window; this one is
  outside it and should be cut too.

## 🔁 WEEKLY RE-HARVEST, AUTO-PUBLISHING BEHIND GATES (2026-08-29)

Charles: "we need a workflow system that re-harvests events a week or so after the
event." Right instinct — USGS publishes small events as `automatic` within minutes and a
human reviews them days later, and everything here is computed from those parameters.
The M2.3 near Graton (2026-08-30, `nst 5`, `gap 217°`, depth pinned at −0.71 km) is the
case in point.

**`analysis/reharvest.py`**, weekly under launchd
(`ai.mcguinness.seismo-reharvest.plist`, Sundays 09:15; launchd runs a missed calendar
job on the next wake, so a sleeping Mac delays rather than skips).

**It runs on the Mac, not pi5**, though pi5 has obspy/numpy/sklearn and the archive
locally. Publishing needs GitHub write access and root on apps02; pi5 has neither by
deliberate design (`git push --dry-run` from `~/seismo-src` fails — read-only deploy key,
and its apps02 key is rsync-restricted). That posture is worth more than the convenience.

**Auto-publish, per Charles's explicit choice**, so the judgement a human would apply
lives in gates instead. Nothing publishes if, versus what is committed: rows fall >10%,
confirmed events fall >25% or double, the validated range moves more than 1.5×, the site
deficit moves >0.15 dex, or >15% of `seen` rows flip. On a block it keeps the candidate
at `analysis/reharvest-rejected.csv` and sends a high-priority ntfy instead.

**The gate is tested against the case that motivated it.** Injecting the 2026-08-29 Toms
Place spike (the 1.35 s cultural bang at 348 km) into a candidate CSV drives reach
88.8 → 348.2 km, and the gate blocks with *"validated range moved 88.8 -> 348.2 km
(3.92x)"*. That near-miss was caught by eye; now it is caught by code.

**First dry run found real churn in 30 days:** 8+ events revised (one depth 2.4 → 6.0 km,
several magnitudes), 5 events added late, and one **withdrawn** from the catalogue
entirely (M0.77 near Cobb, 2026-08-19). Calibration held at 32 confirmed / 88.8 km /
−0.244 dex, so it would have published.

Sends ntfy on publish, on a gate block, and on failure; silent when nothing moved.
`--dry-run` does everything except commit/push/deploy. Takes ~4 min.

**Two bugs the first *scheduled* run exposed** — both invisible to a hand-run:

- **launchd hands an agent a minimal PATH** (`/usr/bin:/bin:/usr/sbin:/sbin`), and both
  `direnv` and `git` are under `/opt/homebrew/bin` on this Mac. Every git operation would
  have failed and the job would have alerted instead of publishing, every Sunday, forever.
  The plist now sets PATH explicitly, and the script preflights `direnv`/`git`/`scp`
  before spending four minutes harvesting.
- **ntfy.mcguinness.ai is behind Cloudflare**, whose browser-integrity check 403s the
  literal User-Agent `Python-urllib/x.y` with `error code: 1010`. `curl` and
  `python-requests` pass; `urllib` does not. So the notifications — the entire point of a
  job that runs unattended — were silently failing. Fixed by sending a real User-Agent.
  **`server/detector.py` is unaffected**: it uses `requests`, which Cloudflare allows, so
  the earthquake alerts have been getting through all along (including Petrolia's).

The dirty-tree guard also fired correctly on that run, refusing to publish over
uncommitted edits.

**Not covered:** it does not retrain the classifier. `trigger_dataset.py`'s
double-counted depth means the deployed model was trained on mislabelled windows, and
that retrain wants a human looking at the result — see the entry below.

## 📐 STATION ELEVATION IN hypo_km, AND A DOUBLE-COUNTED DEPTH (2026-08-29)

The GPS box gave us a measured station elevation, and it exposed that every hypocentral
distance in the project put the station at sea level. Catalogue depths are referenced to
**mean sea level**, so a station 119 m *above* it is that much further from the
hypocentre — the two add, they do not cancel. `hypot(horizontal, depth)` was short by the
station height on every event.

`STA_ELEV_M = 119.0` (GPS MSL at the house, 2026-08-29, eph 4.6 m; the geophone is in the
garage a few metres off, and 5 m of error moves a 10 km hypocentral distance by 0.05 %)
now enters the vertical leg in all five places that computed one:

| file | was |
|---|---|
| `analysis/harvest_events.py` | `hypo_km()` — the harvest, and therefore the map |
| `dashboard/usgs_events.py` | `hypo_km()` — the live predicted-arrival markers on the drum |
| `analysis/quake_share.py` | the catch images' distance/S-expected line |
| `analysis/eventcheck.py` | the manual event checker |
| `analysis/trigger_dataset.py` | see below |

**Effect is real but small, and confined to close events**, which is where the vertical
leg is a meaningful fraction of the total: the 2026-08-29 M1.8 goes 9.79 → 9.91 km
(~23 ms of P travel time), St Helena 19.9 → 20.0 km. Petrolia at 318.6 km, San Leandro at
88.0 and Cloverdale at 45.8 are unmoved to the printed precision. Harvest `seen` stays 48
with **zero flips**; the map still reads 32 confirmed, site deficit −0.244 dex, furthest
88.7 → 88.8 km. Nothing published changes except the M1.8's "9.8 km" becoming 9.9.

**The bug it turned up.** `trigger_dataset.py` computed
`hypo = hypot(dist_km, depth_km)` — but `dist_km` out of the harvest is **already
hypocentral**, so depth was counted twice. For the M1.8 that turned 9.79 km into
13.57 km and put its predicted P arrival **0.73 s late**, mislabelling the window the
classifier trained on. Worst for deep, close events; negligible for distant shallow ones,
which is why it survived. Now just `hypo = float(r["dist_km"])`.

That matters more than the elevation fix: it is the labelling path for the trigger
classifier's training set. **The current model was trained through this bug** — it should
be retrained before the next confirmed-count milestone, and the very-local blind spot
seen on the M1.8's aftershock (p = 0.13) is exactly the regime the double-count distorted
most.

## 🕐 HARVEST: REAL TRAVEL TIMES, AND A NULL TEST THAT NEARLY DIED (2026-08-29)

`harvest_events.py` cut its measurement window at `dist / 5.19 km/s`. That velocity was
fitted to 18–90 km paths through shallow crust; past ~150 km the first arrival is **Pn**
refracted along the Moho at ~8 km/s. At 318 km the old estimate put P at **+61 s** when
iasp91 puts it at **+45.7 s** — the window opened 15 s *after* the wave arrived. `ts` was
computed and never used, so once S−P grew past the fixed 32 s box the S/Lg peak fell out
of the window entirely.

- `arrivals_s()` now returns (P, S) from **iasp91 via obspy.taup**, cached, falling back
  to the straight-line VP/VS below 15 km where taup has no useful ray and the constant
  velocity is right anyway. Both are written out as `tp_s` / `ts_s`.
- The signal is measured in **two tight boxes** — `[tP−2, tP+12]` and `[tS−4, tS+22]` —
  not one box spanning both. They merge into one box locally. Exposure stays ~40 s at
  every distance, so the false-positive rate does not grow with range.

**Why two boxes and not one long one.** One spanning box was tried first, and `seen` rose
65 → 88. That looked like a win and was not: at 348 km the box is 70 s long, and one
unrelated cultural spike inside it carries the peak. It promoted the **Toms Place M3.4 —
the only far-field NON-detection we own, the red X on the map** — to a 348 km detection,
which would have quadrupled the published validated range off a door slam. Waveform check
(`+100.9 s`, **8.8× the floor**, 6.8 s of a 71 s window above 3×, no onset at the
predicted P, nothing sustained at S): cultural.

**`sustain_s`, and the sharpest discriminator in the harvest.** Peak SNR is carried by a
single sample, so `seen` now also requires the 1 s envelope to hold above **half its peak
for ≥ 2.0 s** (`--sustain-seen`). Measured:

| event | dist | sustain |
|---|---|---|
| Toms Place M3.4 (cultural spike) | 348 km | **1.35 s** |
| Santa Rosa M1.8 | 9.8 km | 3.41 s |
| Petrolia M4.8 | 319 km | 4.82 s |
| St Helena M2.5 | 20 km | 4.90 s |
| San Leandro M3.8 | 88 km | 7.08 s |
| Cloverdale M4.2 | 46 km | 7.94 s |

Clean separation, and it is now also a guard on `calibrate()`'s confirmed set in
`detection_map.py` — that filter never used `seen`, so the guard had to be added in both
places or the map would have taken the spike anyway.

**Net effect on the published numbers: none.** Still **32 confirmed events, furthest
88.7 km**, site deficit −0.244 dex, rings within 1 km of the previous run. `seen` across
the harvest went 65 → 48 as the far-field spike detections dropped out; `triggered` 433 →
445 as correctly-placed boxes caught real triggers the old window missed. Petrolia is
untouched (peak 19.2 µV, resid −1.216, still excluded from the fit, still drawn).

**Noted, not changed:** `REF_PEAK_UV = 126.0` is the anchor for every residual, but the
current pipeline measures that same M2.5 St Helena at **47.8 µV** — the constant predates
the 1 s-smoothed-envelope definition. The rings are unaffected (an anchor offset cancels
between `predict_uv` and the fitted `resid_med`), but it does mean part of the advertised
"1.8× quieter than textbook" is measurement definition rather than site. Re-anchoring
would move every residual on the page and wants doing deliberately.

## 🌊 M4.8 OFF PETROLIA AT 319 km — RECORDED, AND THE MAP REBUILT (2026-08-29)

USGS **M4.8, 85 km W of Petrolia, 2026-08-29 02:41:11.61 UTC, 40.450/-125.272, 10 km** —
**318.6 km NW**, offshore of the Mendocino triple junction. Recorded, alerted, and now on
the Catches page. This is **3.6× the previous furthest catch** (88.7 km, San Leandro).

**Identified by the clock, not by amplitude.** iasp91 puts Pn at 02:41:56.7 and the
detector triggered at **02:41:57.0**; Sn at 02:42:32.1 and the envelope peaked at
**02:42:31.7**. Two independent arrivals inside half a second each, and a USGS catalogue
query returns **exactly one** event within 700 km in a nine-minute window. Peak 52 µV,
SNR ~27, energy above 2× the floor from +45 s to +356 s. `hf_lf` **0.40** (and 0.25 on
the follow-on) against 1.2–3.3 for every other trigger that evening; all the energy sits
below ~7 Hz, hugging the geophone's own 4.5 Hz corner. **It alerted**: p_quake 0.991,
ntfy push 91 s after P; the follow-on at 0.838 was correctly eaten by the 5-minute
hold-off. The alerting path works — the M1.8's silence really was the window race.

**Why it was never in the harvest:** `harvest_events.py` defaults to `--radius 300` and
this is at 318.6 km. Re-harvested at **`--radius 400`**, 2026-07-19 → 08-30, with the
current `events.log` pulled from pi5 (the local copy was from 07-27): **1883 windows**,
up from 1316.

**Recalibrated:** `detection_map.py` now reads **32 confirmed events** (was 28),
furthest **88.7 km**, site deficit −0.244 dex (1.8× quieter than textbook), corner
penalty 0.313 dex/M above M3, floor 3.0× noise.

**Petrolia is drawn on the map but NOT fitted**, as a green diamond beside the red X of
the Toms Place null. `calibrate()` rejects residuals below −1.2 dex as probable
mis-associations and this one reads **−1.216** — 16× below textbook, because at 319 km
what survives is low-frequency Lg, the band a 4.5 Hz geophone is built to reject.
Admitting it would also make it the n=1 anchor for the corner penalty in place of the
M4.2, reshaping every ring from one far-field point. The model already predicts it
anyway: M4.8 median reach 559 km, so 319 km is comfortably inside.

**A bug the regeneration exposed.** The map's null-test verdict was a *hardcoded
sentence* — "sits OUTSIDE even the best case" — never checked against the numbers. Under
the new calibration the M3.4's best case is 444 km and the event is at 348 km, i.e.
*inside* it, so the map had gone false on the public page. `null_verdict()` now computes
the wording from where the event actually lands: outside best case / between median and
best / inside median, each with the right conclusion. The honest reading today is that
the miss says the best-case ring is an upper bound, not that the model called it.

**Also corrected:** the M1.8 entry claimed the nearest previous catalogued event was
8.5 km. The harvest's `dist_km` is **hypocentral**, so that was not comparable to the
M1.8's 2.8 km epicentral. By epicentral distance the nearest before that night was
8.4 km (M1.31, Kenwood). And the M1.8 had an aftershock the station also caught — M1.38
at 04:13:48 UTC, same spot, predicted P 04:13:49.7 vs trigger 04:13:50.0, peak
43.6 µV — which the classifier scored only **0.13**. A very local quake is broadband and
impulsive, which is what cultural noise looks like; with 19 training positives that are
mostly further out, close events are the model's blind spot. Worth more positives.

## 🚨 M1.8 AT 2.8 km — RECORDED PERFECTLY, ALERT LOST TO A RACE (2026-08-29)

USGS **M1.8, 7 km ESE of Santa Rosa, 2026-08-29 00:42:16 UTC, 38.429/-122.633, 9.4 km
deep** — 2.75 km epicentral, **9.79 km hypocentral**, the closest event the station has
recorded (previous nearest catch: 2 km... check before claiming a record on Catches).

**The record is the best yet.** Trigger 00:42:18, dur 13.16 s, **STA/LTA 585**, peak
**196.7 µV** — both the maximum across the last 3000 triggers (~2 days); next-biggest
ratio in that window is 106. At the measured Vp 5.19 km/s, P is predicted at
**00:42:17.89**; first energy above 4x the pre-event noise arrives at **00:42:18.14**,
0.25 s late. Predicted S-P 1.38 s; envelope peaks 00:42:20.67, 2.5 s after onset.
1-15 Hz peak 106 µV over a 2.10 µV floor (SNR ~50). Energy concentrated 3-6 Hz
(**4550x** above background there, vs 91x at 15-25 Hz and 17x above 25 Hz), dominant
5.9 Hz, hf_lf 0.70. Textbook local quake shape.

**And it did not push.** The event went out with **no `p_quake`**, so no ntfy alert —
Charles heard about it from USGS. Re-scored offline against the same model, window and
feature code: **p_quake 0.988**, comfortably over the 0.7 alert threshold. The classifier
was never the problem; it never ran.

**Root cause (fixed).** `detector.realtime()` released a trigger as soon as
`now >= t_start + POST + 2` (PRE 5 s, POST 25 s, poll 60 s), but the archive arrives from
the station in ~10 s blocks with a few seconds of lag. This one was polled at 00:42:50
needing data through 00:42:43 that had not landed; `_window()` fell under its 95%
completeness bar, returned `None`, and the `w is not None` guard skipped scoring
**silently** — no log line, so nothing ever said why. Timing luck, not size:
**77 of 1120 triggers with ratio >= 10 (7%)** had been dropped this way, and the same
burst re-detected a poll later *does* get scored (07:10:19 unscored / 07:10:24 scored).

- hold raised to `POST + SCORE_HOLD_S` (`SEISMO_SCORE_HOLD_S`, default **15 s**), past
  the block cadence plus lag; alert latency goes from ~27 s to ~40 s after onset, which
  is nothing against the 60 s poll
- the incomplete-window skip now **logs** (`score skipped <start>: window incomplete`).
  An unscored trigger cannot raise an alert, so the reason has to be in the journal.

**On the Catches page** (2026-08-29): `catches/2026-08-29-m1.8-santa-rosa.png`, rendered
with `quake_share.py --usgs-near --spectrogram --expect-s`. It sorts to the top (CATCHES
self-sorts newest-first by filename). Its entry also required a qualifier in the page
INTRO: the page tells readers a quake "starts at low frequency and stays there", and at
2.8 km that is simply not true — there is no path to strip the highs, and the spectrogram
runs to ~24 Hz at onset. The rule is about distance, not about earthquakes.

**Still open:** `detection-range-map.png` and its caption still say "28 confirmed events".
This is the 29th. Refreshing it means re-running `harvest_events.py` then
`detection_map.py`; the text and the image have to move together.

## ♿ CONTRAST GATED AGAINST WCAG + THE DRUM'S FIRST PAINT (2026-08-28)

Charles: dark-mode prose was washed out. Measured from his screenshot: `#7e8c93` on
`#111419` = **5.4:1** — passes AA, fails AAA, and the text in question was four
paragraphs of drum instructions marked up as a *caption* (`text-muted small`).

Rather than nudge a hex, the palette is now **gated**: `dashboard/contrast_check.py`
parses the token blocks straight out of `seismo_dashboard.py` (no second copy to drift)
and asserts a ratio for every pair that actually meets on screen, in both themes:

| target | applies to |
|---|---|
| **7:1** (AAA) | anything paragraph-length — body, captions, rail labels |
| **4.5:1** (AA) | links, axis numbers, badge fills, button labels |
| **3:1** (1.4.11) | the live trace, canvas axes, the status lamp |

Run it before changing a colour. It exits non-zero on any failure.

Eight pairs failed on the first run; all fixed by moving tokens, not by relaxing targets:
`--ink-dim` → `#414a50` / `#9aa7ae` (was 5.2 / 5.3, now 7.9 / 7.5), light `--copper` →
`#8a4f1c`, light `--copper-lit` → `#6d3c12` (hover must get *darker* on a light ground —
it was getting lighter), `--plot-axis` → 3:1 in both themes (it was 1.6, i.e. invisible).
A live DOM audit over the rendered pages then caught what tokens can't: Bootstrap's
`.text-success` / `.text-danger` in the Seismology 101 tables are ~4:1 on both grounds —
below even AA — and its `.text-bg-danger` badge is 4.0:1. Both replaced with `--yes` /
`--no` / `.badge-hot` from the gated palette. The rendered pages now show **zero**
failures at the AAA threshold in dark and one link at 5.7:1 in light (links are held to
the AA 4.5 target, deliberately).

**The half-painted drum, actually fixed.** `BFCACHE_JS` has always swapped in a fully
decoded image on refresh and on bfcache restore, but the *first* load was a plain
`<img src>` — and PNGs decode top-down, so a transfer cut off by a container swap or a
dropped packet left the first rows drawn and blank paper below until the 60 s timer came
round. The drum and the History drum now ship as `data-src` with no `src`, so the same
atomic double-buffered swap protects the first paint; a truncated transfer takes the
error path and retries after 3 s instead of painting half a record. While unloaded the
element holds 16:9 of empty space rather than plate-white, so it reads as *not here yet*
rather than as a drum with no data on it.

## 🎨 DASHBOARD REDESIGN — the rack panel (2026-08-27)

The dashboard read as stock Bootstrap because it *was* stock Bootstrap: one accent hex
over the defaults. A first pass swapped tokens and typefaces and still looked templated —
the card grid and the navbar are what date it, not the palette. So the structure went too.

**The page is now an instrument front panel, not a document site.**

- **A fixed left rail replaces the navbar.** It carries the station identity (OAKMT set
  in Barlow Semi Condensed) and, on *every* page, live vitals: a status lamp, seconds
  behind, the 1–15 Hz rms reading, a 30 s sparkline, sps / gain / pp. The station does not
  stop while you read the glossary, and now the site does not pretend it does. Nav is
  grouped by how far back you are looking — Now / Recent / The record / The instrument /
  Background — which is the only thing that really separates these pages.
- **No cards.** `_card()` still exists (every page is built from it) but emits a section:
  a hairline, a copper tick, a title. Panels are separated by space and rules, not boxes.
- **The Live page opens with the instrument.** No title block: an oversized reading, then
  the trace edge to edge with no frame. The rail drops its own copy of that number there.
- **Palette: copper on blue-slate** — the coil and the rock — in both themes, with the
  light/dark toggle (OS-following until clicked) kept in the rail.
- **Type:** Barlow (drawn from Californian public signage, for a Californian fault
  station), Newsreader for the long prose at a 66 ch measure, DM Mono with tabular
  figures for every number.
- **Both canvases are now DPR-aware** — they were drawn at CSS pixels, so every live
  trace was soft on a retina screen. Also: CSS `text-transform:uppercase` turns the micro
  sign into a capital Mu, so "pp µV" was rendering as "PP MV" in the rail. Labels that
  contain units are no longer transformed.

**Known gap, unchanged:** the server-rendered PNGs (drum, spectrum, activity) are
matplotlib on white and cannot follow a client-side toggle, so in dark mode they print on
a paper plate and the frame carries the theme. Threading a `theme=` param through
`render.py` / `heli_render.py` / `activity.py` (and the `heli_service` pre-render cache)
is the real fix; deferred.

`dashboard/seismo_dashboard.py` is now ~1500 lines — past the 1000-line mark, worth
splitting the page handlers from the chrome before it grows again.

## 🧠 TRIGGER CLASSIFIER, STAGE 1 — trained on the Mac, not yet on pi5 (2026-08-26 19:00 UTC)

After Yeck et al. 2020 (doi:10.1785/0220200178 — NEIC keeps STA/LTA and bolts small
classifiers onto its PICKS; the win was 25 % fewer false associations, not more
detections). Same shape as this station's STA/LTA → `hf_lf` rule, so: learn to believe
triggers less, from the station's own catalog.

- `analysis/trigger_dataset.py`: every pi5-detector trigger since 07-25 as a feature row
  (window −5…+25 s, 1–45 Hz: band-energy fractions, hf/lf, centroid, dominant Hz,
  envelope rise/decay/duration, kurtosis + the detector's own fields). Label 1 if within
  [−3, +40] s of a CONFIRMED catalog arrival (detection_map criteria), ambiguous
  (±180 s of any `seen` event) dropped. **20,947 rows: 31 quake, 20,916 cultural.**
- `analysis/trigger_train.py`: HistGradientBoosting, class-weighted, **grouped CV**
  (positives by catalog event, negatives by day). Amplitude-absolute features excluded
  (they straddle the 08-07 rebuild); the **07-31→08-03 fault window excluded** — its 180 s
  millivolt triggers were the model's favourite "quakes" until they were.
- **On everything: hopeless** (PR-AUC 0.06) — 20k near-threshold blips with M1.3–1.8
  Geysers events hiding in them. **On the displayed range it works:**

| slice | rule `hf_lf<1.4` | model (grouped CV, out-of-fold) |
|---|---|---|
| ratio ≥ 20 (2,795 trig, 14 quake) | precision **2.4 %**, recall 100 % (7 TP / 283 FP) | PR-AUC 0.84; p≥0.5 → **75 % / 86 %**; p≥0.7 → 85 % / 79 % |
| ratio ≥ 10 (6,976 trig, 19 quake) | — | PR-AUC 0.65; p≥0.5 → 50 % / 68 % |

  Top features (**re-measured 2026-09-04**: `frac_1_3` +0.569, `frac_3_8` +0.366, then
  **`dur3_s` +0.223 and `rise_s` +0.110** — the duration/rise pair overtook kurtosis by 5×
  as the catalogue grew; kurtosis is now +0.040). As of 2026-08-26 it read:
  1–3 Hz and 3–8 Hz energy fractions (the same physics as `hf_lf`, in
  two bands), then kurtosis and 8–15 Hz. **`analysis/models/trigger_gbm.joblib`** (133 KB;
  trained on ratio ≥ 10, scores nothing below it). 14–19 positives: treat the numbers
  as "about right", not as decimals. Stage 3 (CNN) waits for ~100 positives.
- By-product worth a look: the highest-p "cultural" triggers are quiet-night bursts at
  04–07 UTC (08-13 11:43/13:04/13:23/14:24, 08-19 09:23, 08-23 08:04) with hf_lf 0.5–0.7
  — possibly sub-catalog Geysers events, i.e. mislabelled negatives.

**Stage 2 — DEPLOYED 2026-08-26 18:58 UTC** (2bf614c). `server/trigger_features.py` is
the single definition of the feature vector (training imports it; parity-checked).
`server/detector.py` holds a new trigger until its +25 s window exists, scores it
(ratio ≥ 10 only), writes `p_quake` into events.log; the Detections page (LAN copy —
the public one has no detections page) shows it as a badge beside `character`. The
`hf_lf` rule stays. scikit-learn + joblib installed in pi5's collector venv; `deploy.sh
services` ships the model with the collector files — **training stays on the Mac**.
First scored trigger: 18:59:24 UTC, ratio 11.4, hf_lf 1.03 (the rule says seismic),
**p_quake 0.001**. That is the whole point.

⚠️ **Found while checking the page:** the dashboard was reading the STATION's trigger
log (`seismo-rsync.service` still copies `seismo.local:seismo/events.log` into
`seismo-data/`), not the pi5 detector's — two parallel STA/LTA logs, same thresholds,
only one scored. Fixed as host state on pi5, no code: `dokku storage:mount seismo
/home/charles/seismo-archive:/archive`, `SEISMO_EVENTS=/archive/events.log`
(the `seismo-server` API already used that log); `seismo-public-sync.sh` now ships the
archive log as the public `events.log`. The pi5 detector's log is the canonical
detections list everywhere now, as rev2 intended. The station's own log still feeds
its health/QC and stays in `seismo-data/events.log`.

**Alert (2026-08-26 19:43 UTC, 5d01664):** the detector pushes to ntfy (`seismo-alerts`,
same server/token as dc_watch, from `/etc/seismo/ntfy.env` root:charles 640 via
`EnvironmentFile` in the unit) when **p_quake ≥ 0.7** — title "Probable earthquake
p=…", body with time/ratio/peak, click-through to the History drum for that hour;
**at most one push per 5 min** so an aftershock cluster is one notification.
`detector.py --test-alert` sends a TEST push (sent once at 19:43 UTC). Near-duplicate
triggers (same burst re-detected across polls, start shifted 1–2 s; 6,995 pairs in the
log) are now deduped by ±3 s proximity in the detector and collapsed on the page.

Retrain when: the harvest CSV is refreshed with new confirmed events
(`harvest_events.py` → `trigger_dataset.py` → `trigger_train.py` → `deploy.sh services`).

## 🖥️ DASHBOARD, DAY TWO (2026-08-26 14:00–17:30 UTC)

All on both copies (`./deploy.sh public` + `./deploy.sh dashboard`), all pushed.

- **The torn drum, third time, correctly diagnosed at last** (68923c7). Charles hit it on
  a fresh load — in **Safari**, not Chrome. Server side was clean (nginx byte counts
  match every render, no restarts, Cloudflare delivers whole files), so the transfer
  is being cut between Cloudflare and the browser, and Safari paints a PNG
  progressively as bytes arrive. Fix: **every dynamic image reload is double-buffered**
  — fetch into an off-screen `Image`, swap the visible one only on `load`, keep the old
  one on error. Applies to the 60 s drum timer, the 30 min spectrum timer, the bfcache
  restore, tab-visible, and image-error paths (`BFCACHE_JS`, `window.seismoReload`).
  A bad transfer now costs staleness, never a broken picture. The two earlier fixes
  (render lock ece96b8, bfcache reload 9596650) were real but were not this.
- **About page is copy-aware** (31bfd54): `{serves}` placeholder — public copy says the
  Pi 5 pushes the charts, outbound only, to a cloud host; LAN copy says it serves the
  page. Also mentions the C reader.
- **"What does a real earthquake look like?"** (13160b5 → 42a6f5a). Charles's screenshot
  of the 2026-07-29 drum (`doc/drum-2026-07-29-cloverdale-m4.2-full.png`; web crop
  `dashboard/catches/drum-2026-07-29-cloverdale-m4.2.png`, 61 KB) sits under every drum
  (Live, History) inside a `<details>` whose summary is now a **full-width button:
  "Click here to see what a REAL earthquake looks like on this drum"**, and expanded in
  the Learn helicorder walkthrough. Shown at **50 % width, centred, captioned "a saved
  image … not live"** so nobody mistakes it for the live drum. Text: three rows each way
  (the clip is deliberate), ~80 s taper, felt in Santa Rosa as a jolt; the 03:45 blip is
  the M2.2 aftershock — what a felt-by-nobody quake looks like.
- **Weekly activity view unlocked** at 15:30 UTC (14.0 days since the 08-12 move).
  Monday-first is Python's ISO `weekday()`, kept on purpose: Saturday night bleeds into
  Sunday and the two should be adjacent rows. Exponentially-weighted median for this
  view is on the BACKLOG (797bf4f), revisit ~November.
- **Distance to Route 12: 92 m across open ground, and 13 m below the garage** (421 ft vs
  377 ft, ~8° slope) — from Charles's map. Fixes the traffic-envelope arithmetic (~4 s
  per pass), makes the open strip the hammer-refraction line, and frames the site as
  hillside flank vs valley fill for the site-response question. In memory.
- **Deploy note:** the pi5 `./deploy.sh dashboard` grep for "Application deployed"
  sometimes reports 0 while the deploy succeeded (its output differs); check
  `DEPLOYED_SHA` / `dokku apps:report` rather than trusting the count.

## 🖥️ DASHBOARD EVENING — catches, public trims, a render race (2026-08-26 03:30–06:30 UTC)

All on both copies (`./deploy.sh dashboard` + `./deploy.sh public`), all pushed.

- **Catches page** (`/catches`, commit 24d8429 → 2e81646): newest first. Seven confirmed
  events with quake_share images + spectrograms + facts, the refreshed detection map on
  top (28 confirmed events, validated to 89 km — see the entry below). The Wyoming
  non-detection was added and then dropped (08cbb5f): the map already carries the far
  edge. Content in `dashboard/catches.py`, images in `dashboard/catches/`.
- **Public copy has no Detections page** (2eb89f5): nav link gone, `/detections` 404s,
  the About paragraph loses its link. It is a raw trigger log, mostly cultural. pi5
  keeps it. The switch is `_PUBLIC_COPY` (= `SEISMO_HELI_BUILD=0`), same flag as the
  footer.
- **Seismology 101 → "Keep learning"** (2656db3, 35cdbf8, a610d64): three USGS pages on
  the Rodgers Creek fault first (traced through Santa Rosa 2016; the new lidar map;
  the Hayward–Rodgers Creek connection), then eight general explainers (USGS science
  of earthquakes, magnitude vs intensity, IRIS animations, Berkeley Seismo Lab, the
  Hayward fact sheet, USGS latest-quakes map, Putting Down Roots, ShakeAlert). All
  `target=_blank`. usgs.gov 403s curl but serves browsers — verify those with a
  browser-style fetch, not curl. Wikipedia's Rodgers Creek page just redirects to
  Hayward; Press Democrat / SF Chronicle explainers are paywalled — both skipped.
- **Thunder sentence** (fe08d12): the S–P and thunder gaps are now stated the same way
  round (5 s/mile vs 0.2 s/mile; a second of gap ≈ 7 km at this station's Vp/Vs).

### 🐛 A half-drawn helicorder — actually a HALF-DOWNLOADED one (9596650, 454662d)

Second occurrence the next morning made the real cause obvious: the image is cut
mid-row with the header intact — a PNG that stopped decoding partway. Navigating away
cancels the in-flight image download; "back" restores the page from the browser's
bfcache with the half-decoded bitmap still in the `<img>`; the drum's 60 s refresh
timer would eventually replace it. Fix: `BFCACHE_JS` in `_shell` re-requests the
dynamic renders (helicorder, history, spectrum, activity — never the static catch
images) on `pageshow` with `persisted`, on a tab becoming visible, and 2 s after an
image error. The render lock below was a real bug too, just not this one.

### 🐛 (and) two matplotlib renders at once (ece96b8)

Charles hit a drum with rows 04:30–06:00 blank under a "data to 06:06" header; refresh
fixed it. Not Cloudflare (`/helicorder.png` is `no-store`; "back" shows the browser's
bfcache copy of the page as first loaded). The drum is drawn by heli_service's
background thread while `/history.png`, `/spectrum.png`, `/activity.png` draw in request
threads, all via `plt.figure()` — pyplot's figure registry is not thread-safe, and
heli_service's lock guarded only the cache. Fix: `heli_render.MPL_LOCK` around every
render in the process (helicorder, history, spectrum, activity — the latter two via
thread-safe wrapper functions so an exception can never strand the lock), and the
figures moved to `Figure` + `FigureCanvasAgg` (no pyplot state; the obspy dayplot keeps
pyplot under the lock). Verified locally: six concurrent drum renders, byte-identical.

### 🔧 Public `/spectrum.png` was 503 since launch (4e727eb)

It Welches the miniSEED, which the public copy does not have. pi5's minute sync now
curls its own `/spectrum.png` (30-min server cache, O(1)) into `seismo-data/spectrum.png`
and ships it; the public route serves that file when `_PUBLIC_COPY`. All four rendered
images now 200 on both hosts.

### ⚠️ Deploy gotchas learned tonight
- `deploy.sh`'s rsync has no `--delete` (on purpose), so a static file removed from git
  lingers in the hosts' build contexts — delete it there by hand.
- Dokku skips `git:from-image` when the image TAG is unchanged, even if the image was
  rebuilt: a same-SHA redeploy is a no-op. Retag (`seismo-dash:<sha>-r2`) to force it.
- Cloudflare caches static PNGs for the `max-age` (1 day); a removed image keeps
  answering at the edge until it expires or is purged.

## 🎣 CATCHES PAGE + DETECTION MAP REFRESHED (2026-08-26 04:10 UTC)

Charles: a page highlighting the interesting earthquakes we've caught, with the
detection map. **/catches** on both copies. Content module `dashboard/catches.py`
(content.py style), static images in `dashboard/catches/` (quake_share.py renders,
shrunk to ~150 KB each with Pillow), two thin routes in the app.

Seven catches: M4.2 Cloverdale (07-29), M3.8 San Leandro (08-13, 88 km — USGS revised
it down from the M4.1 first reported; the page says so), M2.5 St Helena (07-25, the
first), M3.2 / M2.8 / M2.5 / M2.4 Geysers, plus the Wyoming M3.3 non-detection as the
other edge. Each: image with spectrogram, catalog line, three or four facts.

**The map was stale.** `detection_map.py` calibrates from `event_harvest.csv`, which
stopped on 07-30 (7 confirmed events, validated to 46 km). Re-harvested 07-25 → 08-26
against the local day-files (1,316 catalog events; the 08-02→06 fault gap is simply
absent): **28 confirmed events, validated range 89 km** (the San Leandro), site deficit
−0.24 dex (1.8×), corner penalty still the n=1 M4.2 number. `reports/detection-range-map.png`
and the page copy are the new render. Re-run both whenever the harvest is refreshed.

⚠️ `seismo_dashboard.py` is at **1,028 lines** — over the 1,000 guideline. The next
page should come with a split (routes for images/live-data into their own module is
the natural cut). Charles's call when.

## 🌐 PUBLIC DASHBOARD LIVE: https://seismo.apps02.mcguinness.ai (2026-08-26 02:20 UTC)

Charles: make the data more useful without hacking exposure. Principle: **the house
only pushes outward**; nothing on the internet can open a connection to the LAN.

- **Same image, second host.** `./deploy.sh public` rsyncs `dashboard/` + `epochs.py` to
  `root@apps02`, builds `seismo-dash:<sha>` there (apps02 is aarch64 like pi5), and
  `dokku git:from-image seismo`. Dokku app `seismo`, storage
  `/var/lib/dokku/data/storage/seismo:/data`, ports 80/443 → 5000, Let's Encrypt (a
  public host, so ACME works). Config: `SEISMO_HELI_BUILD=0`, no ntfy vars (dc_watch
  logs only — no duplicate alarms).
- **`SEISMO_HELI_BUILD=0`** (`heli_service.py`): the public copy does not own a miniSEED
  mirror and must only render what pi5 banked; render freshness keys off the envelope
  files' mtimes instead of the archive's.
- **Feed from pi5, two cadences.** `~/seismo-public-sync.sh` (cron, every minute,
  flock): `heli/ env/ events.log health.json dc_watch.json signatures.json` (272 MB once,
  KBs after). `seismo-public-live.service`: the 30 s live ring every 3 s over one
  persistent SSH master (~4 KB/s). Both through `~/.ssh/seismo_sync_ed25519`.
- **The key can only rsync.** On apps02 the user `seismo-sync`'s `authorized_keys` entry
  is `command="/usr/bin/rrsync /var/lib/dokku/data/storage/seismo",restrict` — it can
  write files into that directory and do nothing else; pi5 never accepts connections.
- **Verified in Chrome:** Live (2.6 s behind), History drum, Detections, Activity,
  Spectrum, Environment, Learn, About all render over HTTPS.

The activity heatmap is **traffic, not the household**: sharp weekday 06–07 onset,
loudest cells at the 16–18 commute, Saturday quiet until 09–10, Sunday quiet until 11
then loud all afternoon (wine-country return traffic on 12). Safe to publish.

⚠️ The pi5 dashboard is untouched; apps02 is a second consumer of the same files.
`./deploy.sh dashboard` and `./deploy.sh public` are separate steps — deploy both.

### 🔒 seismo.mcguinness.ai → apps02; the Cloudflare Tunnel into pi5 is gone (2026-08-26 03:21 UTC)

`seismo.mcguinness.ai` used to be a Cloudflare Tunnel (`cloudflared` on pi5, ingress →
pi5's nginx :80) — a standing path from the internet into the LAN. Charles re-pointed
the Cloudflare record to `CNAME apps02.mcguinness.ai` (proxied); apps02's cert now
carries both names; then on pi5 `cloudflared.service` was disabled and tunnel
`460bf18f…` deleted. **Nothing at home is reachable from the internet any more.** The
LAN copy stays at http://seismo.pi5.mcguinness.ai; the public one at
https://seismo.mcguinness.ai (and seismo.apps02.mcguinness.ai).

## ✅ C READER LIVE: the ADS1256 is owned by `station/adsreader` (2026-08-25 19:46 UTC)

Charles: "Let's build the C reader." ~1 hour, as he said it would be.

**What it is.** `station/adsreader/adsreader.c` (~300 lines, libc + kernel headers only)
owns the chip end to end — SDATAC/RESET, chip-ID check, WREG (buffer off, AIN0−AIN1,
PGA, DRATE), SELFCAL, SYNC/WAKEUP, RDATAC — over `/dev/spidev0.0` (`SPI_NO_CS`; the
Waveshare CS is GPIO22, driven by hand and held low for the session) and
`/dev/gpiochip0`. **DRDY is a kernel interrupt** (GPIO uAPI v2 edge events with
`EVENT_CLOCK_REALTIME` timestamps and a per-line seqno), not a sampled level. The loop
is poll → read 3 bytes → write a 16-byte record `{ts_ns, sample, lost, flags}` to
stdout. It takes SCHED_FIFO 50 + `mlockall` when the unit grants them (`LimitRTPRIO`,
`LimitMEMLOCK`). `station/creader.py` spawns it, grows the pipe to 1 MB (~17 min of
buffer), and presents `RdatacReader`'s interface. `recorder.py` with
`SEISMO_READER=c`: lost conversions are **filled** (held value, `filled` counter,
`qc.log` "filled") instead of cutting the block; block start = kernel timestamp of
its first emitted sample (a timestamp queue rides alongside the despiker's lookahead);
`ClockAnchor` idle. The pigpio path is untouched (`SEISMO_READER=pigpio`).

**Standalone (recorder stopped, 62 s):** 6,171 samples, **1 lost — counted**, 0 flagged,
100.009 sps from the timestamps. The passive pigpio monitor running alongside reported
2 misses in the same minute: the sampler drops edges the kernel does not.

**Integrated, first 10 min:** `rate_est 100.0087` (the crystal), lag 0.4–0.9 ms,
**0 dropped, 0 filled, 0 glitches** — the old path logged 5 drops and 29 glitches in the
three minutes before the restart. Day-file after the cutover: **one contiguous 600 s
trace, zero gaps** (before: 185 traces in 30 min, 18.3 ms median gap). Raw DC identical
(323.9k counts). Noise: event-robust 1–15 Hz RMS 3.51 → 3.40 µV, band ratios 0.9–1.2 in
a busy afternoon; the quiet-night comparison is below — **floor unchanged**. pi5 collector still
receiving (archive mtime live). Epoch row added (`timing`, `glitch`).

⚠️ Nothing else may open the ADC while the service runs — `adc_diag.py`, `capture_raw.py`
etc. must `systemctl stop seismo-recorder` first (that was already true, but pigpiod
running no longer means the chip is free). Acceptance test for any future change:
`/tmp/drdy_meas.py`-style passive DRDY intervals → the 20 ms bin must read 0 and
agree with `lost`.

### 🌙 Quiet-night comparison: floor unchanged, one instrumental line halved (2026-08-26 12:10 UTC)

`analysis/night_compare.py 237 238` — 07:00–12:00 UTC (00:00–05:00 PDT), last pigpio
night vs first C-reader night. Yardstick from two ordinary pigpio nights (236 vs 237):
bands 0.88–1.01, robust RMS 0.89 → 0.78 µV, a ~23 Hz line wandering ×2.8.

| band | before | after | ratio |
|---|---|---|---|
| 1–3 Hz | 0.604 | 0.604 µV | 1.00 |
| 3–8 | 0.438 | 0.440 | 1.00 |
| 8–15 | 0.535 | 0.579 | 1.08 |
| 15–30 | 0.512 | 0.498 | 0.97 |
| 30–45 | 0.729 | 0.473 | **0.65** |

Robust 1–15 Hz RMS 0.78 → 0.85 µV (×1.09; night-to-night scatter is ×0.88–1.14).
**The quake band is untouched.** The 1.05 Hz intrinsic line is identical (2.83 µV/√Hz
both nights). What changed is above 30 Hz — and this turned out to be the HOUSE, not the station
(see the next entry): the **41.3 Hz line lost half its amplitude** (0.87 → 0.38 µV/√Hz, power ×0.19) and the **40.0 Hz line (the 60 Hz mains
alias) doubled** (0.32 → 0.61) — net 30–45 Hz down 35 %. A weak 19.3 Hz feature (×1.6
over floor, 0.19 µV/√Hz) is within the nightly-wander class. So the pigpio loop's
timing was a contributor to the 41 Hz line; the mains alias is now sharper because
the sample grid is exact. Neither matters below 30 Hz.

**⚠️ The sub-Hz comb did NOT go away — the fragment-gap explanation was wrong.** With
zero gaps in the archive, jday 238 still shows lines at 0.1 / 0.2 / 0.4 Hz (×7 / ×71 /
×14 over neighbours at 0.0033 Hz resolution), same as 237. Folding the quiet night on
the UTC 10 s grid shows a real periodic signal, **~0.1 µV peak-to-peak**, locked to the
block cadence on both nights — a tick from the recorder's 10 s block work (SD flush,
health.json, UDP burst) coupling into the front end at the 0.05 µV level. It only
looks large because the sub-Hz per-bin floor is tiny. Irrelevant to anything in band
(0.1 µV vs a 0.8 µV floor), and the rule for sub-Hz work is unchanged: divide out the
time-median PSD (`microseism_relative.py`). The 18 ms gaps were real and are gone;
they were not the comb's cause. Corrected in memory as well.

### 🏠 The 41 Hz "instrumental" line is the heat-pump AC compressor (2026-08-26 14:40 UTC)

Charles asked about a noise burst 08:31–09:18 UTC with edges on minute boundaries.
Pure tones at **41.0 / 40.6 / 37.65 Hz and 19.3 Hz**, nothing below 15 Hz, plateaus that
change at minute+~8 s (08:31:08 on, 09:07:12 step, 09:18:10 off, 09:22:58 on). The same
hour on ten nights shows 10–30 min runs with 10–15 min gaps every night; tracking the
41 Hz line-to-neighbour power ratio per minute over a full day: **on ~65 % of all
minutes, every hour, 100 % at 21–22 PDT**. A compressor on a hot August day. Charles: gas
water heater, **heat-pump AC** — outdoor unit on the ground by the garage, ground-coupled
into the slab. The minute-aligned edges are the thermostat's 1-min evaluation tick.

Consequences: the 41 Hz line is not hardware and never was; its "halving" in the
night comparison above was a cooler night; the 19.3 Hz feature is the same machine.
The 20 Hz line is HVAC too: Charles asked if it was 60/3. Not an alias — a 120 Hz
fold would sit at 100 − 2·f₄₀ and track the mains drift; measured hour by hour it does
not (r = +0.2). Per minute it is on 19 % of the day, almost only while the compressor
runs (P = 0.26 vs 0.04) and only 17–20 PDT, at 19.95–20.05 Hz: an evening high
fan/blower stage at ~1,200 rpm. **No unexplained lines remain except 1.05 Hz.** Any future 30–45 Hz
comparison must be done with the AC state known (the 41 Hz ratio is the state).

### 🕰️ Then the grid: toss one reading every ~123 s (2026-08-25 20:52 UTC)

Charles: "At some point we have to toss a reading, no?" Yes — and the first C-reader
version did not. Each block was timed from its own first sample: correct per record,
but any reader that stitches records into one trace assumes exactly 100 sps, and the
crystal runs 81 ppm fast. Measured on the day-file: **−280 ms after 61 min, −6.6 s/day**
of timing walk in a stitched trace.

Now `recorder.py` keeps ONE continuous grid at exactly 100 sps from the first emitted
sample. Every sample takes the next slot; when the chip's true time runs more than
¾ period ahead of its slot the sample is **tossed** (`tossed` counter, `qc.log`
"tossed"); more than ¾ period behind, one held sample is **padded**. A >1 s step
(NTP) re-anchors and counts a `resync`. Records abut exactly, a stitched day-long
trace keeps true time, and the timing error is bounded at ±7.5 ms forever. Charles's
arithmetic: 81 ppm × 100 sps = one surplus sample per 12,300 → every **123 s**; measured
122.6 s (the first one comes at half that, since the grid starts at zero offset).

⚠️ First cut used ½ period and oscillated: a correction moves the offset by a whole
period, so from −5.0 it landed at +5.01 and a few µs of jitter produced
toss/pad/toss inside one block. ¾ period lands at ±2.5 ms with 5 ms of margin.

`rate_est` in health.json is now the CRYSTAL rate (conversions per NTP-second, tossed
ones included), i.e. the thing the grid corrects — 100.0075–100.0087 so far, wandering
with temperature. `clock_err_ms` is the grid offset at the block boundary (±5 ms).

**Time reference.** The Pi runs systemd-timesyncd against `2.debian.pool.ntp.org`
(stratum 2, offset +6.5 ms, jitter 4.9 ms, Pi crystal correction +3.4 ppm). Absolute
time is therefore good to ~5–10 ms — half a sample — and the RATE against it is good to
well under 1 ppm on 10-min averages, which is what the 100.008 figure is measured
against. GPS-PPS (µs) or chrony (~1 ms) would be upgrades; neither changes anything at
100 sps.

## 🔍 RECORDER: the 18 ms block gap is 0.2 % of samples lost SILENTLY (2026-08-25)

Follow-up to the sub-Hz comb. Health counters (86,993 blocks since restart):
`rate_est 99.8173`, `glitches 170,280` (~2 per block, not "once per 100 s"),
`dropped 28,770`, `stalls 10,885`, `resyncs 1`, `clock_err_ms 0.00` on every log line.

**Passive DRDY measurement** (second pigpio client, falling-edge ticks, 60 s, recorder
untouched): **5,988 edges/60 s**; 5,975 intervals in a 9.994–10.001 ms core with mean
**9.99911 ms = 100.009 sps** (~90 ppm fast — the same crystal error the 60 sps epoch
measured), and **12 intervals of exactly 20.000 ms**. Nothing in between.

So: the ADS1256 converts at 100.009 sps. About **0.2 % of conversions produce no DRDY
edge that pigpio sees** — when the read is late, the chip's unread-data DRDY pulse
before the next update is sub-µs, under pigpio's 5 µs sampling — and the reader's
edge counter therefore cannot count them as `dropped`. The sample is simply gone.
`ClockAnchor` measured samples-per-wall-second honestly and got 99.82, so **block
start times are right** (P arrivals still land on prediction) but each 1000-sample
block is declared at 100 sps over 9.99 s when it really spans 10.018 s: an 18 ms
stretch inside every block, then an 18 ms gap, hence the comb.

Two compounding bugs in the discipline:
- `err = 0.0 if glitch_in_block else anchor.update(...)` — with ~2 zero-frames per
  block the update is skipped essentially always. `rate_est` is frozen at whatever it
  last saw; the "clock err 0.00" in the log is the skip, not a measurement.
- Missed conversions are invisible to `dropped`, so the "honest gap" path never fires
  for them.

**Fix (not done — Charles's call):** `_on_edge` already receives pigpio's `tick`; derive
the count from the tick delta (`round(Δtick / 10 000 µs) − 1`) instead of the edge
counter, so every lost conversion is known. Then, rather than cutting the block (would
fragment to ~5 s), **insert one interpolated sample per lost conversion** and count it
in a `filled` QC counter — a 1-in-500 interpolated point is a far smaller lie than a
0.2 % time-stretch plus a comb. With the index honest, `rate_est` converges to
100.009, blocks become contiguous, and the comb disappears. Also stop skipping
`anchor.update()` on glitch blocks — the 10 ms `outlier` guard already handles stalls.
Root cause underneath all of it is that the per-sample Python loop (pigpio socket
round-trips + despiker + STA/LTA + UDP) is marginal at 100 sps on a Pi 2B.

## 🌊 BODEGA BUOY vs SUB-Hz CHANNEL: the ocean is ~100x below our floor (2026-08-25)

Charles: correlate the sub-Hz channel with NDBC 46013 (Bodega Bay, ~35 km W). The
secondary microseism sits at TWICE the swell frequency with amplitude ~Hs², so the
buoy's WVHT/DPD predict where and how loud it should be. Three passes, 14 days
(08-12 → 08-25), 1,304 fifteen-minute intervals, buoy Hs 0.9–2.2 m, DPD 4–18 s:

1. **Band RMS** (`analysis/buoy_join.py`, on `subhz_reduce.py`'s CSV): the 0.12–0.5 Hz
   band lives in a **0.557–0.608 µV slot (p5–p95, ±5 %)** for the whole fortnight,
   through three swell peaks. Spearman vs Hs +0.11, vs APD +0.20, lag scan flat from
   −6 h to +12 h — a confound's signature (pressure scores the same), not a signal.
2. **Spectrogram** (`analysis/microseism_specgram.py`): dominated by a **comb of fixed
   lines at 0.05, 0.1, 0.2, 0.25, 0.5, 1.0 Hz …** bright enough to hide anything. See
   the trap below.
3. **Relative spectrogram** (`analysis/microseism_relative.py`, each interval ÷ the
   night-median PSD, which removes the comb exactly): white noise below 0.5 Hz. Ridge
   tracker vs 2/DPD rho +0.03; excess at the buoy-predicted frequency vs Hs² rho −0.01.

**Null, and it is the expected null.** HOPS records the summer 0.1–0.3 Hz microseism
at ~0.34 µm/s (table above). Our 0.58 µV floor at 0.2 Hz, through the element's f²
roll-off below 4.5 Hz ((0.2/4.5)² × 9 V/(m/s) = 0.018 V/(m/s)), is **~33 µm/s
equivalent — two orders of magnitude short.** A winter storm reaches maybe 5–10 µm/s;
still 3–7× under. The microseism is not reachable with this element in any season; it
needs a broadband or a low-corner sensor, not a better floor.

Plots (gitignored): `analysis/buoy_microseism.png`, `microseism_specgram.png`,
`microseism_relative.png`. Buoy file cached at `analysis/data/ndbc_46013.txt`
(realtime2 feed = last 45 days only; the NDBC historical archive has the rest).

### ⚠️ TRAP: the archive's 10 s fragments put a comb on every sub-Hz spectrum

A day-file is **~9,760 traces of 9.99 s with a 28 ms gap between each** (2.8 samples
at 100 sps; p5–p95 20–38 ms). `merge(fill_value="interpolate")` turns that into a
periodic 10.02 s structure → spectral lines at 0.0998 Hz and every harmonic (plus 0.05
Hz), 2–3 dex above the floor. Any sub-Hz PSD, ridge finder or band RMS that does not
divide out or notch the comb is measuring the recorder, not the ground. Divide by the
time-median PSD (as `microseism_relative.py` does) or restrict bands to fall between
lines. Separately: 28 ms lost per 10 s block is a 0.28 % timing slip that the recorder
is resolving by re-anchoring — worth a look at whether the block length or the
nominal 100 sps is the thing that is wrong.

## 📏 M2.4 GEYSERS 2026-08-25 00:22 UTC — fifth calibration anchor, 4.49× (2026-08-25)

Detected cleanly (`eventcheck.py` ratio 4.6, P onset on the predicted +9.0 s — a sixth
confirmation of `onset = dist/5.19 + 0.30`). Plot: `analysis/2026-08-24-geysers-m2.4.png`.

Against NP.1835 in 5–15 Hz: reference RMS 1.02 µm/s, OAKMT 0.23 → **4.49× (peak 4.39×)**.
Same 45 km path as the M2.8 (3.26×) and M3.2 (3.15×) Geysers anchors, so this is the
first fixed-path repeat — and it moved by 1.4×. That is the "~2× site scatter" caveat
made concrete, not an epoch shift: the San Leandro doublet (08-13T16:07, post-move)
gave 2.99×, so the 08-12 move does not split the anchors before/after.

Five anchors, one epoch: **median 3.26×, implied 8.82 V/(m/s)**. `PROVISIONAL_FACTOR`
stays 3.20 — the change is inside the noise. Added to `refstation.py` `ANCHORS`.

⚠️ `--all`'s MEAN (3.25×) still includes the rejected 0.88× Glen Ellen row; the median
is the number to quote.


---

# Reference (still true)

## Board jumper cheat-sheet (this board shipped with jumpers OFF)

- **Left yellow block** = the **AD input sensor-interface pinheader** (item 3 in the Waveshare manual: `VCC AGND AD7…AD0 D0–D3 P22–P25`), NOT jumpers and NOT SPI routing. It carries the SAME nets as the screw terminals. **Zero shunts fitted is correct** — it's a header for plugging in Waveshare sensor modules. (An earlier note here wrongly called it "SPI/GPIO routing, fully jumpered".)
- **Reference is an on-board `LM285-2.5`**, not the VREF jumper. The jumper only selects the LM285's bias source, so **v_ref = 2.5 V in every jumper position** — the hardcoded `2.5` in `recorder.py` / `live_server.py` / `render.py` is valid regardless of VCC/VREF selector position.
- **Waveshare's documented default is VCC→5V and VREF→5V** (manual §2.1). That makes our 5V failures a real fault on this board's 5V path, not a misconfiguration: it hard-locked the Pi once, and on 2026-07-23 (VCC→5V, all demo shunts removed) it produced a DC offset of −32% of full scale and ~1500× the normal RMS. Reverted to VCC→3V3.
- **`JMP_AGND`** (AINCOM ↔ AGND): jumpered — required for single-ended reads.
- **Right block top:** VCC selector (`5V/VCC/3V3`) = analog AVDD; VREF selector (`5V/VREF/3V3`). **Both on 3V3** (works). ADS1256 wants AVDD=5 V for best noise floor, but jumpering "to 5 V" **hard-locked the Pi even on a 2.5 A supply** → almost certainly a 3-pin cap shorting 5 V↔3V3. Revisit carefully, Pi OFF, pins verified.
- **Right block bottom:** the demo-sensor block (pot `ADJ`, photoresistor `LDR`). **It IS jumpered** (verified on the board 2026-07-23 — an earlier note here wrongly said "not jumpered"). Observed: the top four shunts sit **vertically** (`VCC→3V3`, `VREF→3V3`, `DAC1→LEDB`, `DAC0→LEDA`); the bottom two sit **horizontally** (`AD1—AD0`, `LDR—ADJ`). We use the **screw terminals** (`AD7…AD0 AGND VCC GND DAC1 DAC0`) for signal.
  - The above is **observed fact, verified visually on the board by Charles** (2026-07-23). Treat it as ground truth; do not re-derive it from the silkscreen legend or from photos.
  - Open question (does **not** cast doubt on the observation): the silkscreen legend would read `AD1—AD0` as bridging the differential pair, yet the front end demonstrably works (235 µV taps, real ground motion recorded). So the header's physical pin-to-net mapping is not what the printed legend implies. Resolve by buzzing out nets with a meter when convenient — it is a mapping question, not a fault.
  - Light sensitivity was tested and is **negative**: lights on vs off gave RMS 1.59 µV in both cases with near-identical spectra (`analysis/lights.png`), so the LDR is not coupling into the signal.


## Decisions & deferred

- **Accelerometer: not for v1.** The geophone is the sensitive weak-motion sensor; a MEMS accel is strong-motion class and adds nothing to detection sensitivity. If ever added (horizontal components / big-local-quake capture), use the **ADXL355** (~25 µg/√Hz, 20-bit — what OpenEEW / the Raspberry Shake strong-motion units use), **not** the ADXL345 (~300 µg/√Hz, consumer-grade, useless here). 6 free ADS1256 channels available. Add-on, not a gap.
- **Ferrules, not tinned ends, in screw terminals** — see the cable note above.
- **5 V AVDD jumper deferred** — currently on 3V3 (works); see jumper cheat-sheet for the lock-up caution before revisiting.
- **miniSEED via `simplemseed`, NOT ObsPy, on the Pi.** ObsPy (scipy + matplotlib) OOM-wedged the 1 GB Pi 2B for an hour during install and is overkill for an acquisition daemon. `simplemseed` is pure-Python (numpy-only), installs in seconds, stays lean. ObsPy-based analysis (helicorder, response) belongs on the Mac, reading the Pi's files. If ObsPy is ever needed on the Pi, add a swapfile first (`CONF_SWAPSIZE=2048`) or it OOMs.
- **miniSEED specifics (v1):** int32 uncompressed (STEIM2 later), 512-byte records chunked at 100 samples, integer sample rate declared via explicit `sampRateFactor`/`sampRateMult` (simplemseed's auto rate-calc is broken). Rate is measured at startup (~56–57 sps, SYNC-limited) and each block is wall-clock anchored → accurate absolute time, ≤3 ms/block cosmetic overlap. Exact 60.000 sps would need ADS1256 RDATAC mode — deferred.
- **Passwordless SSH** from the Mac to `seismo.local` is set up (Claude can drive the Pi directly).


---

# Archive index — older entries, verbatim in `STATUS-ARCHIVE.md`

Newest first. Each is a section header there; the dates are in the headers.

- [📅 ACTIVITY HEATMAP: day x hour, and it is a portrait of PEOPLE (2026-08-15, LIVE)](STATUS-ARCHIVE.md#activity-heatmap-day-x-hour-and-it-is-a-portrait-of-people-2026-08-15-live)
- [🎣 A FADED SECTION IS NOT A BLIND SECTION — measured (2026-08-14)](STATUS-ARCHIVE.md#a-faded-section-is-not-a-blind-section-measured-2026-08-14)
- [🔧 DESPIKER: the bracket tolerance was stricter than the outlier bar (2026-08-14, LIVE)](STATUS-ARCHIVE.md#despiker-the-bracket-tolerance-was-stricter-than-the-outlier-bar-2026-08-14-live)
- [✅ DETECTOR FIXED: band-limited trigger + `hf_lf` classifier (2026-08-14, LIVE)](STATUS-ARCHIVE.md#detector-fixed-band-limited-trigger-hf_lf-classifier-2026-08-14-live)
- [🗑️ LABELLED GROUND TRUTH: the trash-can run, 2026-08-13 20:16–20:19 PDT](STATUS-ARCHIVE.md#labelled-ground-truth-the-trash-can-run-2026-08-13-20162019-pdt)
- [⛔ ~~TELESEISMS ARE STRUCTURALLY IMPOSSIBLE HERE~~ — true for surface waves, WRONG for P (written 2026-08-13, overturned 2026-10-09)](STATUS-ARCHIVE.md#teleseisms-are-structurally-impossible-here-true-for-surface-waves-wrong-for-p-written-2026-08-13-overturned-2026-10-09)
- [✅ PROVISIONAL CALIBRATION ADOPTED: 3.2x low, ~9 V/(m/s) (2026-08-13)](STATUS-ARCHIVE.md#provisional-calibration-adopted-32x-low-9-vms-2026-08-13)
- [🧭 EPOCH TABLE — `analysis/epochs.py` (2026-08-13)](STATUS-ARCHIVE.md#epoch-table-analysisepochspy-2026-08-13)
- [🎯 ABSOLUTE CALIBRATION MEASURED — ~3.6x low, against a station 1.64 km away (2026-08-13)](STATUS-ARCHIVE.md#absolute-calibration-measured-36x-low-against-a-station-164-km-away-2026-08-13)
- [📐 SAMPLING BIAS: the amplitude model is an ALONG-STRIKE model (2026-08-13)](STATUS-ARCHIVE.md#sampling-bias-the-amplitude-model-is-an-along-strike-model-2026-08-13)
- [🌟 M4.1 SAN LEANDRO — biggest signal yet, and it validates the amplitude model (2026-08-13)](STATUS-ARCHIVE.md#m41-san-leandro-biggest-signal-yet-and-it-validates-the-amplitude-model-2026-08-13)
- [🏆 INSTRUMENT-LIMITED FROM 1 TO 28 Hz — and the 20 Hz line is NOT the floor (2026-08-13)](STATUS-ARCHIVE.md#instrument-limited-from-1-to-28-hz-and-the-20-hz-line-is-not-the-floor-2026-08-13)
- [🎯 ARRIVAL PREDICTION: one real bug, and the velocity model is fine (2026-08-12)](STATUS-ARCHIVE.md#arrival-prediction-one-real-bug-and-the-velocity-model-is-fine-2026-08-12)
- [📏 AMPLITUDE MODEL: exclude the pre-epoch event (2026-08-12)](STATUS-ARCHIVE.md#amplitude-model-exclude-the-pre-epoch-event-2026-08-12)
- [✅ DESPIKER v3 — local noise scale, CENTRED window (2026-08-12)](STATUS-ARCHIVE.md#despiker-v3-local-noise-scale-centred-window-2026-08-12)
- [🚫 LAWN EQUIPMENT IS INVISIBLE TO THE STATION — no signature added (2026-08-12)](STATUS-ARCHIVE.md#lawn-equipment-is-invisible-to-the-station-no-signature-added-2026-08-12)
- [🔧 DESPIKER now judges against a rolling MEDIAN (2026-08-12)](STATUS-ARCHIVE.md#despiker-now-judges-against-a-rolling-median-2026-08-12)
- [🖥️ DASHBOARD "gaps" were masked samples, not missing data (2026-08-12)](STATUS-ARCHIVE.md#dashboard-gaps-were-masked-samples-not-missing-data-2026-08-12)
- [🏠 GARAGE INSTALL — the ~20 Hz mount resonance is 4.4x DOWN (2026-08-12)](STATUS-ARCHIVE.md#garage-install-the-20-hz-mount-resonance-is-44x-down-2026-08-12)
- [🔧 ZERO-FRAME FILL FIXED — it was manufacturing unrejectable width-2 spikes (2026-08-12)](STATUS-ARCHIVE.md#zero-frame-fill-fixed-it-was-manufacturing-unrejectable-width-2-spikes-2026-08-12)
- [⛔ SCHED_FIFO does NOT reduce the glitch rate — tested and refuted (2026-08-12)](STATUS-ARCHIVE.md#sched_fifo-does-not-reduce-the-glitch-rate-tested-and-refuted-2026-08-12)
- [🏆 BEST NOISE FLOOR YET — and 1–5 Hz is now at the ELECTRONICS limit (2026-08-12)](STATUS-ARCHIVE.md#best-noise-floor-yet-and-15-hz-is-now-at-the-electronics-limit-2026-08-12)
- [✅ ENCLOSURE CLOSED + 5 V VIA GPIO — the power path is proven (2026-08-12)](STATUS-ARCHIVE.md#enclosure-closed-5-v-via-gpio-the-power-path-is-proven-2026-08-12)
- [✅ ROOT CAUSE: the glitch/stall rate is the 60→100 sps SWITCH, not any hardware (2026-08-12)](STATUS-ARCHIVE.md#root-cause-the-glitchstall-rate-is-the-60100-sps-switch-not-any-hardware-2026-08-12)
- [🔧 DESPIKER threshold 200,000 → 50,000 counts (2026-08-12)](STATUS-ARCHIVE.md#despiker-threshold-200000-50000-counts-2026-08-12)
- [🌟 M2.8 THE GEYSERS DETECTED — and the catalog doublet resolved (2026-08-11)](STATUS-ARCHIVE.md#m28-the-geysers-detected-and-the-catalog-doublet-resolved-2026-08-11)
- [📐 CALIBRATION: split the problem before spending events on it (2026-08-12)](STATUS-ARCHIVE.md#calibration-split-the-problem-before-spending-events-on-it-2026-08-12)
- [✅ REBUILT FRONT END CHECKS OUT ON THE BENCH (2026-08-07)](STATUS-ARCHIVE.md#rebuilt-front-end-checks-out-on-the-bench-2026-08-07)
- [✅ FAULT FIXED 2026-08-03 — it was a STRAY SHIELD STRAND, not a bias resistor](STATUS-ARCHIVE.md#fault-fixed-2026-08-03-it-was-a-stray-shield-strand-not-a-bias-resistor)
- [✅ V1 ELECTRONICS NOISE FLOOR MEASURED (2026-08-03) — and it bounds rev-2](STATUS-ARCHIVE.md#v1-electronics-noise-floor-measured-2026-08-03-and-it-bounds-rev-2)
- [🛑 SHUNT DAMPING — CLOSED, no resistor, not deferred (2026-08-10)](STATUS-ARCHIVE.md#shunt-damping-closed-no-resistor-not-deferred-2026-08-10)
- [⛔ FIRST Pi BASE PRINT WAS SCRAP — and why (2026-08-09)](STATUS-ARCHIVE.md#first-pi-base-print-was-scrap-and-why-2026-08-09)
- [✅ GEOPHONE CASE COMPLETE — printed and assembled (2026-08-08)](STATUS-ARCHIVE.md#geophone-case-complete-printed-and-assembled-2026-08-08)
- [🧰 Pi + front-end CASE — modelled, coupon validated (2026-08-08)](STATUS-ARCHIVE.md#pi-front-end-case-modelled-coupon-validated-2026-08-08)
- [📦 Pi + front-end ENCLOSURE — decisions and parts ordered (2026-08-04)](STATUS-ARCHIVE.md#pi-front-end-enclosure-decisions-and-parts-ordered-2026-08-04)
- [🛰️ FDSN network identity: `SS` is available WITHOUT asking (2026-08-03)](STATUS-ARCHIVE.md#fdsn-network-identity-ss-is-available-without-asking-2026-08-03)
- [🔴 (HISTORICAL — RESOLVED, see above) STATION FAULTED 2026-07-31 16:41 PDT](STATUS-ARCHIVE.md#historical-resolved-see-above-station-faulted-2026-07-31-1641-pdt)
- [✅ COUPLING TEST DONE (2026-07-31 13:40 PDT) — tile→slab changed nothing measurable](STATUS-ARCHIVE.md#coupling-test-done-2026-07-31-1340-pdt-tileslab-changed-nothing-measurable)
- [🌟 M4.2 CLOVERDALE — biggest event yet, plus 4 more the same day (2026-07-29)](STATUS-ARCHIVE.md#m42-cloverdale-biggest-event-yet-plus-4-more-the-same-day-2026-07-29)
- [🚗 Traffic direction — a road patch gives the symmetry-breaker (2026-07-27)](STATUS-ARCHIVE.md#traffic-direction-a-road-patch-gives-the-symmetry-breaker-2026-07-27)
- [🎯 FOUR confirmed earthquakes — and a detector that finds them (2026-07-27)](STATUS-ARCHIVE.md#four-confirmed-earthquakes-and-a-detector-that-finds-them-2026-07-27)
- [🎉 SECOND CONFIRMED EARTHQUAKE — M2.5, The Geysers (2026-07-27)](STATUS-ARCHIVE.md#second-confirmed-earthquake-m25-the-geysers-2026-07-27)
- [🎉 FIRST CONFIRMED EARTHQUAKE — M2.5, 3 km E of St. Helena (2026-07-25)](STATUS-ARCHIVE.md#first-confirmed-earthquake-m25-3-km-e-of-st-helena-2026-07-25)
- [✅ Environmental node LIVE in the garage (2026-07-25)](STATUS-ARCHIVE.md#environmental-node-live-in-the-garage-2026-07-25)
- [✅ 24 h UDP loss probe COMPLETE — sets rev-2 redundancy at N=2 (2026-07-25)](STATUS-ARCHIVE.md#24-h-udp-loss-probe-complete-sets-rev-2-redundancy-at-n2-2026-07-25)
- [📏 Instrument characterization from the M2.5 (2026-07-25)](STATUS-ARCHIVE.md#instrument-characterization-from-the-m25-2026-07-25)
- [✅ SWITCHED TO 100 sps — new epoch (2026-07-25)](STATUS-ARCHIVE.md#switched-to-100-sps-new-epoch-2026-07-25)
- [✅ UDP streaming — Phase-1 step 1 LIVE (2026-07-26)](STATUS-ARCHIVE.md#udp-streaming-phase-1-step-1-live-2026-07-26)
- [🌙 Overnight soak (started 2026-07-26 ~03:30 UTC)](STATUS-ARCHIVE.md#overnight-soak-started-2026-07-26-0330-utc)
- [✅ Galvanic Ethernet isolator INSTALLED and it LOWERED the noise floor (2026-07-23)](STATUS-ARCHIVE.md#galvanic-ethernet-isolator-installed-and-it-lowered-the-noise-floor-2026-07-23)
- [⚠️ NEW EPOCH 2026-07-24 ~02:15 UTC — demo jumpers removed from AD0/AD1](STATUS-ARCHIVE.md#new-epoch-2026-07-24-0215-utc-demo-jumpers-removed-from-ad0ad1)
- [🐛 SOLVED 2026-07-24 — the "faux detection" population was a `peak_uv` bug](STATUS-ARCHIVE.md#solved-2026-07-24-the-faux-detection-population-was-a-peak_uv-bug)
- [🚗 Site ambient is TRAFFIC-limited, not electronics-limited (2026-07-24)](STATUS-ARCHIVE.md#site-ambient-is-traffic-limited-not-electronics-limited-2026-07-24)
- [🚗 Traffic training pipeline started (2026-07-24)](STATUS-ARCHIVE.md#traffic-training-pipeline-started-2026-07-24)
- [Plan (agreed 2026-07-23)](STATUS-ARCHIVE.md#plan-agreed-2026-07-23)
- [Where we are](STATUS-ARCHIVE.md#where-we-are)
- [Milestone map (bring-up order — specification.md §6)](STATUS-ARCHIVE.md#milestone-map-bring-up-order-specificationmd-6)
- [Hardware as-built](STATUS-ARCHIVE.md#hardware-as-built)
- [Software as-built (on the Pi, `~/seismo`)](STATUS-ARCHIVE.md#software-as-built-on-the-pi-seismo)
- [Analog front-end (AS-BUILT + validated 2026-07-19)](STATUS-ARCHIVE.md#analog-front-end-as-built-validated-2026-07-19)
- [Enclosure](STATUS-ARCHIVE.md#enclosure)
