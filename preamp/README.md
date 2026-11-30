# BOM — low-frequency shelf preamp

A small printed box in the XLR run beside the Pi. It amplifies the geophone **×20
below 1 Hz, falling to ×1 above ~18 Hz**, ahead of the ADS1256. The idea is the same
as a Raspberry Shake's low-frequency boost, built for this station's measured noise.

    geophone ──long cable── [ CALIBRATOR ] ──short── [ PREAMP ] ──short── Pi case

**Status (2026-11-30): designed, not built.** The numbers come from
`preamp_design.py`. The schematic comes from `preamp_schematic.py`
(`schematic.svg`, with `schematic.png` as the bench copy). **Do not install it before
2026-12-07.** The pre-registered detection-band decision (`harvest_events.py`) is judged
on events up to then, and the preamp changes amplitudes. Build it and bench-test it
now; install it after that date.

## Why: below 2 Hz the station hears its own electronics, not the ground

![Left: the preamp's gain, flat at 20 below about 0.5 Hz, falling through 13 at 1 Hz and 4 at 4.5 Hz to 1 by about 20 Hz. Right: noise at the geophone terminals. The shorted-input floor (the ADC chain) and the in-service floor lie on top of each other below 1 Hz. The ground noise estimated from the nearest Raspberry Shake runs about 10 times lower, near 30 nV/√Hz around 1 Hz. The electronics floor with the preamp falls below that ground line from about 0.3 Hz up to 20 Hz.](design.png)

Two measurements, put side by side:

- **The shorted night (2026-09-24) and the geophone night before it read the same
  below ~1 Hz.** Median noise density, nV/√Hz at the terminals, 23:00–06:00 PDT:

  | band (Hz) | 0.03–0.1 | 0.1–0.3 | 0.3–0.6 | 0.6–0.95 | 1.15–1.6 | 1.6–3 | 3–6 | 8–15 |
  |---|---|---|---|---|---|---|---|---|
  | shorted (ADC chain) | 733 | 292 | 127 | 94 | 73 | 73 | 62 | 55 |
  | geophone attached | 634 | 235 | 150 | 104 | 94 | 98 | 109 | 260 |

  The two rows are the same within night-to-night scatter up to ~1.5 Hz. So
  "attached minus shorted" cannot tell us how loud the ground is there. It only says
  the ground is somewhere below the electronics.

- **The neighbours say how far below.** Three Raspberry Shakes within ~10 km, on the
  same night, were each converted to ground velocity through their own published
  response, then back to volts at *our* terminals through `station/SS.OAKM1.xml`. In
  the P band (0.5–1.6 Hz, 1 Hz line notched), the two quiet houses (R6F04, R0121) put the
  ground at **31–48 nV RMS, against our 413–416**. That is about 10× below us, both at
  night and in the half-hour before the Aleutians P. The third house (R5E7C) is
  culturally noisy and puts it 3× below at night and level in the evening.

That conversion leans on our 1 Hz response, and our f0 and ζ are still guesses. So it
was checked against a ruler both stations share, the Aleutians P wave itself.
Converted to ground velocity, its amplitude came out **3,063 nm/s RMS here, 2,438 at
R6F04 and 1,647 at R0121**. Our response is therefore within ~1.3–1.9× at 1 Hz. It is
not wrong by the factor of 10 the gap would need for it to be an artifact.

**What it is worth**, from `preamp_design.py` with the parts below. These are
input-referred noise figures, nV RMS:

| band | today | with the preamp | floor lower by |
|---|---|---|---|
| 0.03–0.1 Hz (surface waves) | 552 | 30 | **18×** |
| 0.5–1.6 Hz, notched (teleseismic P) | 401 | 44 | **9×** (10× vs R0121; 2.5× vs the noisy house) |
| 3–7 Hz | 498 | 463 | 1.07× |
| 8–15 Hz | 836 | 814 | 1.03× |

Above ~3 Hz the ground already dominates, so nothing changes there, and the local
earthquake mission is untouched. Below 2 Hz the floor should drop close to the ground.

**The boundary of that claim.** It assumes our ground at 1 Hz resembles a quiet
Santa Rosa house's ground 4–10 km away. If our garage is as noisy as R5E7C's house,
the P-band gain is 2.5×, not 9×. A Shake's own electronics also put a floor under
its ground estimate, so the true ground could be lower still, but that cannot make
the preamp worth *less*. In the surface-wave band even the preamp's electronics stay
above the ground: 18× lower is a real improvement, and still not enough to say surface
waves will appear. The next big teleseism decides both.

**What it does not touch:** the 3–7 Hz detection band (1.07×), and therefore the
pre-registered band question. That one stays a question about the ground and the
filter, not about this box.

## The design, decision by decision

### A shelf, not flat gain

Flat ×20 would spend headroom at the frequencies where the ground already beats the
electronics: 8–15 Hz, where local earthquakes live. The shelf puts the gain where the
electronics dominate. The ADC's floor rises toward low frequency as roughly 1/f, and
the shelf's gain rises as 1/f to match, flattening at ×20 below ~0.9 Hz.

**Headroom, measured.** Every local day-file (91 of them, 2026-08-30 → 11-30) was run
through the shelf's digital twin. The biggest signal we have, the felt Larkfield M3.3
at 13 km (09-03), reads **8.7 % of full scale bare and 28 % through the preamp**. That
leaves 3.5× of margin over the strongest shaking recorded here. A median day peaks at
about 1 %. This simulation over-states the low end: it amplifies the ADC's own
low-frequency noise, which the real preamp would not do. The shorted days are
excluded for exactly that reason. Day 268 04:07Z, recorded with the shorting box in,
reaches 109 % at ×30 in the sim, and that signal was made inside the ADC chain.

| G at DC | pole | P-band gain | Larkfield | calibrator step* |
|---|---|---|---|---|
| 10 | 2 Hz | 6.9× | 36 % | 48 % |
| 15 | 1 Hz | 8.3× | 24 % | 72 % |
| **20** | **0.88 Hz** | **9.1×** | **28 %** | **97 % → 48 % with Rinj 499 k** |
| 30 | 1 Hz | 10.4× | 47 % | 145 % |

\*The injector holds 10 µA through the 375 Ω coil for 500 ms. That is a 3.77 mV
step, and a DC-coupled stage gains it by G at DC. See [Knock-on](#knock-on-effects).

×20 at 0.88 Hz is where the P-band gain flattens out. Going to ×30 buys 15 % more and
costs 1.7× the headroom.

### DC-coupled, because the 2.9 mV offset is ours

With the geophone attached, the ADC reads **+313–321 k counts (2.9 mV) of DC**. With
the shorting box it reads **+20 k (0.19 mV)**. The shorting box is a dead short, and
the geophone is 375 Ω. The ADS1256 with its buffer off draws a switched-capacitor
input current: its effective input impedance at PGA 64 is 4.7–8 kΩ, per SBAS288's own
two tables, which disagree. That current, flowing through the coil, makes a DC drop
in proportion to the source resistance. Behind a preamp the ADC draws its current
from the op-amp outputs, and the coil sees picoamps (the OPA2388's input bias is
±30 pA typ, which is 11 nV across the coil). So the offset should disappear, and the
headroom sim assumes it does.

**Check this before soldering anything; it takes two minutes.** Unplug the geophone
cable from the Pi and put a DMM (mV range) across XLR pins 2–3 at the Pi end of the
cable. A geophone has no DC source, so expect **~0.0 mV**. If it reads ~2.9 mV,
something in the sensor chain makes real DC (galvanic, leakage). In that case ×20
would put it at 74 % of full scale, and the stage needs input coupling capacitors
instead. That would be 2× 10 µF film with 1 MΩ to VCM, a corner at 0.016 Hz, and a
noise penalty below 0.3 Hz that `preamp_design.py` does not yet model.

DC coupling also keeps out the coupling-capacitor noise. Bias-resistor Johnson noise
and op-amp current noise both flow into the capacitor's reactance, which is 16 kΩ at
1 Hz for 10 µF, and that matters at exactly the frequencies this box is for.

### The topology: half an instrumentation amplifier

Each half is a non-inverting stage, with one Rg spanning the two inverting inputs and
Rf ∥ Cf in each feedback leg:

    G(s) = 1 + 2·Zf/Rg,   Zf = Rf / (1 + s·Rf·Cf)
         = 20.05 at DC, a pole at 1/(2π·Rf·Cf) = 0.88 Hz, a zero at 17.7 Hz, → 1

**A common-mode signal puts no current through Rg, so it passes at exactly ×1
whatever the parts are.** The two halves need no matching for CMRR. A mismatch only
makes the two halves' gains differ slightly, and the differential gain is their
average. That is why 1 % resistors and 10 % film capacitors are fine, and the 0.1 %
parts proposed earlier are not needed. The calibrator measures the actual curve
anyway. The output stays differential and goes into AIN0/AIN1 exactly as the coil
does today, so nothing on the Pi side changes.

### Op-amp: OPA2388

The first requirement is **zero drift**: no 1/f noise, which in an ordinary low-noise
amplifier sets in exactly where this box is meant to help. The rest are a dual in a
package that can be hand-soldered, rail-to-rail on 3.3 V, and few nV/√Hz. Specs from
the datasheets, checked 2026-11-30:

| part | en | in | supply | rail-to-rail in | packages | verdict |
|---|---|---|---|---|---|---|
| **OPA2388** | 7.0 nV/√Hz | 0.1 pA/√Hz | 2.5–5.5 V | yes (zero crossover) | **SOIC-8**, VSSOP | **chosen** |
| ADA4528-2 | 5.9 | 0.5 | 2.2–5.5 V | yes | MSOP-8 / LFCSP only | 0.65 mm pitch; 16 % less noise, not worth the soldering |
| ADA4522-2, OPA2182, OPA2189 | 5.2–5.8 | 0.2–0.8 | ≥ 4.5 V | no | SOIC-8 | will not run from 3.3 V |
| MCP6V27 / MCP6V67 | 50 / 26 | — | ≤ 5.5 V | yes | SOIC / MSOP | 4–7× noisier |

**None of these comes in DIP**, so this is the project's first SMD part. A SOIC-8 has
1.27 mm pitch and solders easily by hand onto a SOIC-to-DIP adapter.

**Noise, input-referred:** two op-amps in quadrature give 9.9 nV/√Hz. Rg (4.02 kΩ)
adds 8.2, which makes **13.0 nV/√Hz** at 1 Hz. The ground near 1 Hz is ~27–33 nV/√Hz
by the Shakes. Rg = 2 kΩ would give 11.4 nV/√Hz, but it doubles Cf to ~10 µF, so
4.02 kΩ is the better trade.

### Cf: film, never ceramic

X7R/X5R ceramics are piezoelectric, which would put a microphone inside a
seismometer's gain network. Electrolytics leak and have dielectric absorption, and
both act at low frequency. Use polyester (PET) or polypropylene film. A 4.7 µF / 63 V PET
part on 5 mm pitch is a 7.2 × 11 × 18 mm box (WIMA MKS2). PET's ~0.5 % dielectric absorption causes a small,
slow memory effect in the shelf region. The calibrator would see it, and polypropylene
removes it at about twice the size.

### Output: 249 Ω and a charge reservoir

The ADS1256's sampler pulls charge spikes at 1.92 MHz. Cd (10 nF C0G across the pair,
right at J2) supplies them. Ro1/Ro2 (249 Ω) isolate the op-amps from that
capacitance. When the outputs swing in opposite phase, each op-amp sees about 21 nF.
The OPA2388 datasheet gives no isolation-resistor guidance; its overshoot figure stops
at 1 nF with no resistor. So 249 Ω is chosen by reasoning, not by TI: it is about 2.5×
the op-amp's ~100 Ω open-loop output impedance. **Bring-up step 1 includes a
square-wave step test for ringing.** The resistors also limit the current into the ADC's input clamps if an output
ever drives past AVDD. The differential corner is 32 kHz. That leaves the band alone
and removes the chopper's 200 kHz ripple before the sampler sees it. The same
reasoning is in `rev2-frontend.md`'s anti-alias note.

### Input: RFI filter and bias

The coil floats, so Rb1/Rb2 (100 kΩ to VCM) give it a DC operating point. Their noise
is shunted by the 375 Ω coil, which leaves 0.15 nV. Rin (100 Ω each, 1.8 nV together)
with Cin (10 nF) and Ccm (1 nF ×2) form an 80 kHz RFI filter on the 10 m cable. **The
coil's damping changes a little:** today the ADC's 4.7–8 kΩ input loads it, and behind
the preamp it sees ~200 kΩ. That gives +5–7 % sensitivity and slightly less electrical
damping. The calibrator measures it.

### Power: the Pi's USB 5 V, through an LDO

- **Why not a battery:** the OPA2388 draws 3.8 mA typ for both halves. 3×AA would last
  about 4 weeks, and 3×D about 5 months, so a battery means maintenance.
- **Why not the Pi's 5 V directly:** that rail has history. In the Wi-Fi episode,
  transmit current conducted on 5 V corrupted reads.
- **What makes it safe here:** the LDO's PSRR is only 44 dB at 100 Hz, and its own
  noise is 3 µV/√Hz. Behind it, the op-amp's PSRR (±0.1 µV/V typ) turns that into
  0.3 pV/√Hz input-referred, which is negligible.
- **Why 3.3 V:** the box's rail then matches the ADC's 3.3 V AVDD. VCM = rail/2 =
  1.65 V, the outputs cannot swing past AVDD, and they sit at the ADC's own mid-point.
- **Running on batteries:** the MCP1700 drops out at ~0.18 V, so a 3×AA pack can feed
  the same input. Do the first bench test that way, then move to USB as the one
  changed variable, and confirm the floor does not move.

### The shield: carried through, touched by nothing

Pin 1 runs J1 → J2 and connects to nothing in the box, the same rule as the injector.
The shield stays grounded only at the Pi. The box's ground arrives with the USB lead,
which is the Pi's ground and therefore AGND.

## Schematic

![Schematic of the preamp. Top: XLR J1 pins 2 and 3 enter through 100-ohm resistors, with 100 k bias resistors to VCM, a 10 nF capacitor across the pair and 1 nF to ground on each line, into the non-inverting inputs of op-amps U1A and U1B. Each op-amp has 38.3 k in parallel with 4.7 µF from its output to its inverting input, and a single 4.02 k resistor Rg joins the two inverting inputs. The outputs go through 249-ohm resistors to XLR J2 pins 2 and 3, with 10 nF across the pair and 1 nF to ground on each. Pin 1, the shield, runs straight from J1 to J2. Bottom: USB 5 V through a ferrite bead into an MCP1700 3.3 V regulator, a 10 k / 10 k divider with 10 µF making VCM at 1.65 V, and 100 nF plus 10 µF decoupling at U1's supply pins 8 and 4.](schematic.svg)

### Net table (the authority; buzz it out row by row)

| Net | Pins |
|---|---|
| **IN+** | J1.2 · Rin1.1 |
| **P** | Rin1.2 · Rb1.1 · Cin.1 · Ccm1.1 · U1.3 (+IN A) |
| **IN−** | J1.3 · Rin2.1 |
| **N** | Rin2.2 · Rb2.1 · Cin.2 · Ccm2.1 · U1.5 (+IN B) |
| **A** | U1.2 (−IN A) · Rf1.1 · Cf1.1 · Rg.1 |
| **B** | U1.6 (−IN B) · Rf2.1 · Cf2.1 · Rg.2 |
| **OA** | U1.1 (OUT A) · Rf1.2 · Cf1.2 · Ro1.1 |
| **OB** | U1.7 (OUT B) · Rf2.2 · Cf2.2 · Ro2.1 |
| **OUT+** | Ro1.2 · Cd.1 · Co1.1 · J2.2 |
| **OUT−** | Ro2.2 · Cd.2 · Co2.1 · J2.3 |
| **SHIELD** | J1.1 · J2.1 (nothing else) |
| **5V** | J3 VBUS · FB1.1 |
| **5VF** | FB1.2 · C1.1 · U2 VIN |
| **3V3** | U2 VOUT · C2.1 · R1.1 · U1.8 (V+) · C4.1 · C5.1 |
| **VCM** | R1.2 · R2.1 · C3.1 · Rb1.2 · Rb2.2 |
| **GND** | J3 GND · C1.2 · U2 GND · C2.2 · R2.2 · C3.2 · U1.4 (V−) · C4.2 · C5.2 · Ccm1.2 · Ccm2.2 · Co1.2 · Co2.2 |

## Parts

Prices are rough, so check them at order time. Through-hole except U1.

| Qty | Ref | Part | Notes |
|---|---|---|---|
| 1 | U1 | **TI OPA2388IDR** (SOIC-8) | ~$3.93. Buy 2, since SOIC-8 is the one thing here you might cook |
| 1 | — | SOIC-8 → DIP-8 adapter board | Any 1.27 mm-pitch breakout. Plus an 8-pin DIP socket on the perfboard, so U1 is swappable |
| 1 | U2 | **Microchip MCP1700-3302E/TO** (TO-92) | 3.3 V LDO, 2.3–6.0 V in, 1.6 µA Iq. Dropout is a few mV at our 4 mA (from the datasheet graph). **Pinout 1 = GND, 2 = VIN, 3 = VOUT, viewed from the flat marked face, leads down.** VIN is the middle pin, unlike a 78xx |
| 2 | Rf1, Rf2 | 38.3 kΩ, 1 % metal film, ¼ W | |
| 1 | Rg | 4.02 kΩ, 1 % metal film | Sets the DC gain with Rf: 1 + 2·38.3/4.02 = 20.05 |
| 2 | Cf1, Cf2 | **WIMA MKS2C044701O00JSSD**, 4.7 µF 63 V ±5 % PET, 5 mm pitch | Alternatives: KEMET R60DI447040L0K (±10 %, 15 mm pitch) or R60DN44705030J (±5 %, long lead time), WIMA MKS4C044704D00JSSD. Never ceramic |
| 2 | Rin1, Rin2 | 100 Ω, 1 % metal film | |
| 2 | Rb1, Rb2 | 100 kΩ, 1 % metal film | |
| 2 | Ro1, Ro2 | 249 Ω, 1 % metal film | |
| 2 | Cin, Cd | **KEMET C315C103J1G5TA**, 10 nF 100 V C0G, 2.54 mm | C0G is not piezoelectric; X7R is |
| 4 | Ccm1, Ccm2, Co1, Co2 | **KEMET C315C102J1G5TA**, 1 nF 100 V C0G, 2.54 mm | |
| 2 | R1, R2 | 10 kΩ, 1 % | VCM divider |
| 1 | C3 | 10 µF, electrolytic is fine | VCM filter. Common-mode only, so dielectric quality does not matter here |
| 1 | C4 | 100 nF ceramic (X7R OK) | U1 supply bypass. The supply pin is not the signal path; PSRR handles the rest |
| 1 | C1 | 10 µF electrolytic, ≥ 10 V | LDO input; with the 10 Ω FB1 it forms the supply low-pass. ≥ 1 µF is all the LDO needs |
| 1 | C2 | 1 µF X7R ceramic (KEMET C330C105K5R5TA) | LDO output. **Must be ceramic:** the datasheet requires ≥ 1 µF, ESR 0–2 Ω, and a small electrolytic can exceed that and let the LDO oscillate |
| 1 | C5 | 10 µF ceramic or electrolytic | Bulk bypass at U1 |
| 1 | FB1 | **10 Ω resistor** (or a through-hole ferrite bead, ~600 Ω @ 100 MHz) | With a 10 µF electrolytic for C1 this is a 1.6 kHz RC low-pass ahead of the LDO; drops 40 mV at 4 mA. Through-hole axial beads have mostly gone obsolete at Digi-Key (Murata BL01RN1A1D2B, Fair-Rite 2943666671 both gone, 2026-11) |
| 1 | J1 | Neutrik **NC3FD-L-B** — female chassis | Calibrator side. Standard D-series cutout (`parts/xlr_coupon.py`) |
| 1 | J2 | Neutrik **NC3MD-L-B** — male chassis | Pi side |
| 1 | J3 | USB-A panel feedthrough (D-series) | Already test-fitted in the XLR coupon on 2026-09-09. A short A–A lead runs to a Pi USB port |
| 1 | — | XLR mic cable, 0.5 m, female→male | Preamp to Pi |
| 1 | — | 3×AA holder with leads | Bench power only, into the same 5 V input |
| — | — | Perfboard, M3 hardware, printed box | Box: a third D-cutout beside the calibrator's two-connector layout |

Roughly **$35–45** all in, most of it connectors.

## Knock-on effects

- **Calibrator: Rinj 249 kΩ → 499 kΩ.** The calibrator is not built yet, so this is a
  free change. Its 3.77 mV hold step becomes 1.89 mV, which through ×20 is 48 % of
  full scale instead of 97 %. The 4.5 Hz ring-down halves at the coil, but the preamp
  gains it ×4 there, so it reaches the ADC twice as large as the original design. The
  injector stays upstream of the preamp. That means it calibrates **the whole chain,
  including the shelf**, which is better than calibrating the geophone alone.
- **`analysis/epochs.py`:** an amplitude BOUNDARY row the day it goes in.
- **`station/SS.OAKM1.xml`:** a new stage. Pole at −2π·0.884 rad/s, zero at
  −2π·17.73 rad/s, normalised to ×20.05 at DC, plus the ~6 % loading change. The
  calibrator's first runs check it.
- **The detector and classifier:** both work in counts. Through the shelf, ground
  noise at 1–3 Hz arrives 6–13× bigger, which shifts `hf_lf` and every amplitude
  feature. **Plan:** keep the raw counts in the archive, and have the detector apply
  the exact inverse filter on read, (s + wp)/(s + wz). That filter is stable because
  both roots are in the left half-plane. It restores today's spectral shape at the
  new, lower floor, so thresholds and the trained model carry over unchanged. This
  is software for pi5, written when the box is installed, not before.
- **The 1 Hz line.** The shorted day put it in the cable, board or ADC. If it is in
  the board or the ADC, the preamp divides it by 13 against the signal, and the
  0.98–1.10 Hz notch may become unnecessary. If it is picked up on the long cable,
  the preamp gains it like everything else. The before/after test settles which.

## Bring-up, one variable at a time

0. **DMM on the unplugged geophone cable** (above). Read ~0 mV before building
   DC-coupled.
1. **Bench, battery, shorted input.** First a 10 mV square wave into J1 on a scope at
   J2: no ringing on the edges, or raise Ro1/Ro2. Shorting box → preamp → Pi. Expect the
   input-referred floor near **13 nV/√Hz, flat, with no 1/f rise**, against today's
   94 at 0.6–0.95 Hz. Also expect the ~0.19 mV ADC offset to stay put, since it is
   after the gain, not ×20.
2. **Same, on USB power.** The floor must not move. If it does, the 5 V rail is
   back in the story.
3. **Geophone back on, after the 35 min settle.** Compare against
   `design.png`: the blue line, plus whatever the ground really is. The
   DC reading should show ~0 offset, not 2.9 mV × 20.
4. **The next M6.5+ teleseism.** Run `teleseism_p.py` and `teleseism_neighbours.py`
   again. Where we land in the Shake ranking is the before/after comparison.

## Not covered yet

- The input-capacitor variant, needed only if step 0 fails, is not in
  `preamp_design.py`.
- The anti-alias low-pass that `rev2-frontend.md` wants (a 4-pole filter at 30–45 Hz)
  is a separate decision. It could live in this box later as a second stage.
- The printed box (`parts/`) is not modelled. It will be the calibrator case's layout
  with a third D-cutout.
