#!/usr/bin/env python3
"""Low-frequency shelf preamp -- schematic, drawn with schemdraw.

Source of the image embedded in preamp/README.md. Render with:
    direnv exec . python preamp/preamp_schematic.py            # -> preamp/schematic.svg
    direnv exec . python preamp/preamp_schematic.py --png      # -> preamp/schematic.png (bench copy)

Same conventions as doc/calibrator_schematic.py: real symbols, net labels that tie
by name (3V3, VCM, GND) instead of routing every wire across the sheet, junctions
DOTTED, and two lines crossing without a dot are NOT connected.

THE ONE THING THIS DRAWING IS FOR: the gain lives in Rf || Cf. At DC each Cf is open
and the stage gains 1 + 2*Rf/Rg = 20; above ~18 Hz each Cf shorts its Rf and the
stage is a pair of unity followers. Common-mode signal puts no current through Rg,
so it passes at exactly x1 whatever the parts tolerances are -- which is why
nothing here needs to be matched for CMRR, only (loosely) for gain.

OPA2388 pins from TI SBOS777 (Pin Functions, OPA2388): 1 OUT A, 2 -IN A, 3 +IN A,
4 V-, 5 +IN B, 6 -IN B, 7 OUT B, 8 V+. Checked 2026-11-30.
"""
import argparse

import schemdraw
import schemdraw.elements as elm

ap = argparse.ArgumentParser(description="Draw preamp/schematic.svg (or .png)")
ap.add_argument("--png", action="store_true", help="write preamp/schematic.png instead")
args = ap.parse_args()
if not args.png:
    schemdraw.use("svg")
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "schematic.png" if args.png else "schematic.svg")

Y_SH, Y_P, Y_N = 15.5, 11.0, 0.0       # shield, IN+, IN- rails
X_J1, X_J2 = 0.0, 31.0
GREY = "#666"


def vcm(d, at, up=True):
    d += elm.Line().at(at).to((at[0], at[1] + (0.4 if up else -0.4)))
    d += elm.Label().at((at[0], at[1] + (0.75 if up else -0.75))).label("VCM", fontsize=9)


with schemdraw.Drawing(file=OUT, show=False) as d:
    d.config(unit=2.0, fontsize=11)

    # ---- connectors, and the shield carried straight through ---------------
    d += elm.Line().at((X_J1, Y_SH)).to((X_J2, Y_SH))
    for x in (X_J1, X_J2):
        for y in (Y_SH, Y_P, Y_N):
            d += elm.Dot(open=True).at((x, y))
    d += elm.Label().at((X_J1 + 2.2, Y_SH + 0.35)).label(
        "1  shield -- carried through, touched by nothing", fontsize=9)
    d += elm.Label().at((X_J1 + 0.2, Y_SH + 1.3)).label(
        "J1  NC3FD-L-B\nfemale, geophone side", fontsize=9, halign="left")
    d += elm.Label().at((X_J2 - 0.2, Y_SH + 1.3)).label(
        "J2  NC3MD-L-B\nmale, Pi side", fontsize=9, halign="right")
    d += elm.Label().at((X_J1 - 0.3, Y_P)).label("2", fontsize=9, halign="right")
    d += elm.Label().at((X_J1 - 0.3, Y_N)).label("3", fontsize=9, halign="right")
    d += elm.Label().at((X_J2 + 0.3, Y_P)).label("2  OUT+", fontsize=9, halign="left")
    d += elm.Label().at((X_J2 + 0.3, Y_N)).label("3  OUT-", fontsize=9, halign="left")

    # ---- input: RFI filter and bias ------------------------------------------
    d += elm.Line().at((X_J1, Y_P)).to((1.0, Y_P))
    d += elm.Resistor().at((1.0, Y_P)).to((3.5, Y_P)).label("Rin1\n100", fontsize=9)
    d += elm.Line().at((X_J1, Y_N)).to((1.0, Y_N))
    d += elm.Resistor().at((1.0, Y_N)).to((3.5, Y_N)).label("Rin2\n100", fontsize=9, loc="bottom")
    d += elm.Line().at((3.5, Y_P)).to((11.0, Y_P))
    d += elm.Line().at((3.5, Y_N)).to((11.0, Y_N))

    d += elm.Dot().at((4.5, Y_P))
    d += elm.Resistor().at((4.5, Y_P)).to((4.5, Y_P + 2.4)).label("Rb1 100k", fontsize=9, loc="bottom")
    vcm(d, (4.5, Y_P + 2.4))
    d += elm.Dot().at((4.5, Y_N))
    d += elm.Resistor().at((4.5, Y_N)).to((4.5, Y_N - 2.4)).label("Rb2 100k", fontsize=9)
    vcm(d, (4.5, Y_N - 2.4), up=False)

    d += elm.Dot().at((6.5, Y_P))
    d += elm.Dot().at((6.5, Y_N))
    d += elm.Capacitor().at((6.5, Y_P)).to((6.5, Y_N)).label("Cin\n10n C0G", fontsize=9)
    for y, lbl in ((Y_P, "Ccm1"), (Y_N, "Ccm2")):
        d += elm.Dot().at((8.5, y))
        d += elm.Capacitor().at((8.5, y)).to((8.5, y - 2.0)).label(
            f"{lbl}\n1n C0G", fontsize=9, loc="bottom")
        d += elm.Ground().at((8.5, y - 2.0))

    # ---- the two gain halves -------------------------------------------------
    ua = elm.Opamp(leads=True).theta(0).flip().anchor("in2").at((11.0, Y_P)).label("U1A", loc="center", fontsize=9)
    d += ua
    ub = elm.Opamp(leads=True).theta(0).anchor("in2").at((11.0, Y_N)).label("U1B", loc="center", fontsize=9)
    d += ub
    d += elm.Label().at((ua.in2.x + 0.5, ua.in2.y + 0.45)).label("3", fontsize=8, color=GREY)
    d += elm.Label().at((ua.in1.x + 0.5, ua.in1.y - 0.45)).label("2", fontsize=8, color=GREY)
    d += elm.Label().at((ua.out.x - 0.3, ua.out.y + 0.45)).label("1", fontsize=8, color=GREY)
    d += elm.Label().at((ub.in2.x + 0.5, ub.in2.y - 0.45)).label("5", fontsize=8, color=GREY)
    d += elm.Label().at((ub.in1.x + 0.5, ub.in1.y + 0.45)).label("6", fontsize=8, color=GREY)
    d += elm.Label().at((ub.out.x - 0.3, ub.out.y - 0.45)).label("7", fontsize=8, color=GREY)

    ax = ua.in1.x - 0.6
    ox = ua.out.x + 0.8
    ya = ua.in1.y - 1.0            # node A row: Rf1
    yca = ya - 1.6                 # Cf1 row
    yb = ub.in1.y + 1.0            # node B row: Rf2
    ycb = yb + 1.6                 # Cf2 row

    for (inv, out, y_r, y_c, n) in ((ua.in1, ua.out, ya, yca, "1"),
                                    (ub.in1, ub.out, yb, ycb, "2")):
        d += elm.Line().at(inv).to((ax, inv.y))
        d += elm.Line().at((ax, inv.y)).to((ax, y_r))
        d += elm.Dot().at((ax, y_r))
        d += elm.Resistor().at((ax, y_r)).to((ox, y_r)).label(f"Rf{n} 38.3k", fontsize=9)
        d += elm.Line().at(out).to((ox, out.y))
        d += elm.Dot().at((ox, out.y))
        d += elm.Line().at((ox, out.y)).to((ox, y_c))
        d += elm.Dot().at((ox, y_r))
        d += elm.Line().at((ax, y_r)).to((ax - 0.0, y_r))
        d += elm.Line().at((ax + 0.9, y_r)).to((ax + 0.9, y_c))
        d += elm.Dot().at((ax + 0.9, y_r))
        d += elm.Capacitor().at((ax + 0.9, y_c)).to((ox, y_c)).label(
            f"Cf{n} 4.7u film", fontsize=9, loc="bottom" if n == "1" else "top")

    d += elm.Resistor().at((ax, ya)).to((ax, yb)).label("Rg\n4.02k", fontsize=9, loc="bottom")

    # ---- outputs: isolation R and the ADC's charge reservoir ----------------
    xr = ox + 0.6
    for out, y, n in ((ua.out, Y_P, "1"), (ub.out, Y_N, "2")):
        d += elm.Line().at((ox, out.y)).to((xr, out.y))
        d += elm.Line().at((xr, out.y)).to((xr, y))
        d += elm.Resistor().at((xr, y)).to((xr + 2.6, y)).label(
            f"Ro{n}\n249", fontsize=9, loc="top" if n == "1" else "bottom")
        d += elm.Line().at((xr + 2.6, y)).to((X_J2, y))
    xc = xr + 3.6
    d += elm.Dot().at((xc, Y_P))
    d += elm.Dot().at((xc, Y_N))
    d += elm.Capacitor().at((xc, Y_P)).to((xc, Y_N)).label("Cd\n10n C0G", fontsize=9)
    xg = xc + 2.0
    d += elm.Dot().at((xg, Y_P))
    d += elm.Capacitor().at((xg, Y_P)).to((xg, Y_P - 2.0)).label("Co1\n1n C0G", fontsize=9)
    d += elm.Ground().at((xg, Y_P - 2.0))
    d += elm.Dot().at((xg, Y_N))
    d += elm.Capacitor().at((xg, Y_N)).to((xg, Y_N - 2.0)).label("Co2\n1n C0G", fontsize=9)
    d += elm.Ground().at((xg, Y_N - 2.0))

    # ---- power: USB 5 V -> LDO -> 3V3, VCM, U1 supply pins ------------------
    yp = -7.0
    d += elm.Dot(open=True).at((0.0, yp))
    d += elm.Label().at((0.0, yp + 1.3)).label("J3  USB 5 V from the Pi", fontsize=9, halign="left")
    d += elm.Line().at((0.0, yp)).to((1.0, yp))
    d += elm.Inductor2(loops=2).at((1.0, yp)).to((3.4, yp)).label("FB1", fontsize=9)
    d += elm.Line().at((3.4, yp)).to((5.0, yp))
    d += elm.Dot().at((4.3, yp))
    d += elm.Capacitor().at((4.3, yp)).to((4.3, yp - 2.0)).label("C1\n1u", fontsize=9, loc="bottom")
    d += elm.Ground().at((4.3, yp - 2.0))
    u2 = elm.Ic(pins=[elm.IcPin(name="VIN", pin="2", side="left"),
                      elm.IcPin(name="VOUT", pin="3", side="right"),
                      elm.IcPin(name="GND", pin="1", side="bottom")],
                w=3.0, h=1.8, leadlen=0.6).at((5.6, yp - 0.9)).theta(0)
    d += u2
    d += elm.Label().at((7.1, yp + 2.0)).label("U2  MCP1700-3302E/TO", fontsize=9)
    d += elm.Line().at((5.0, yp)).to(u2.VIN)
    d += elm.Ground().at(u2.GND)
    d += elm.Line().at(u2.VOUT).to((12.0, u2.VOUT.y))
    d += elm.Dot().at((10.4, u2.VOUT.y))
    d += elm.Capacitor().at((10.4, u2.VOUT.y)).to((10.4, u2.VOUT.y - 2.0)).label("C2\n1u", fontsize=9, loc="bottom")
    d += elm.Ground().at((10.4, u2.VOUT.y - 2.0))
    d += elm.Label().at((12.6, u2.VOUT.y)).label("3V3", fontsize=10, halign="left")

    xv = 16.0
    d += elm.Label().at((xv, yp + 0.6)).label("3V3", fontsize=9)
    d += elm.Resistor().at((xv, yp + 0.2)).to((xv, yp - 2.2)).label("R1 10k", fontsize=9, loc="bottom")
    d += elm.Dot().at((xv, yp - 2.2))
    d += elm.Resistor().at((xv, yp - 2.2)).to((xv, yp - 4.6)).label("R2 10k", fontsize=9, loc="bottom")
    d += elm.Ground().at((xv, yp - 4.6))
    d += elm.Line().at((xv, yp - 2.2)).to((xv + 2.2, yp - 2.2))
    d += elm.Dot().at((xv + 1.2, yp - 2.2))
    d += elm.Capacitor().at((xv + 1.2, yp - 2.2)).to((xv + 1.2, yp - 4.2)).label("C3\n10u", fontsize=9, loc="bottom")
    d += elm.Ground().at((xv + 1.2, yp - 4.2))
    d += elm.Label().at((xv + 2.5, yp - 2.2)).label("VCM  1.65 V", fontsize=9, halign="left")

    xs = 25.0
    d += elm.Label().at((xs, yp + 0.6)).label("3V3", fontsize=9)
    d += elm.Line().at((xs, yp + 0.2)).to((xs, yp - 0.6))
    d += elm.Dot().at((xs, yp - 0.6))
    d += elm.Label().at((xs + 0.3, yp - 0.6)).label("U1 pin 8  V+", fontsize=9, halign="left")
    d += elm.Capacitor().at((xs - 1.2, yp - 0.6)).to((xs - 1.2, yp - 2.8)).label("C4\n100n", fontsize=9)
    d += elm.Line().at((xs - 1.2, yp - 0.6)).to((xs, yp - 0.6))
    d += elm.Line().at((xs, yp - 0.6)).to((xs + 0.0, yp - 0.6))
    d += elm.Capacitor().at((xs - 2.6, yp - 0.6)).to((xs - 2.6, yp - 2.8)).label("C5\n10u", fontsize=9)
    d += elm.Line().at((xs - 2.6, yp - 0.6)).to((xs - 1.2, yp - 0.6))
    d += elm.Line().at((xs - 2.6, yp - 2.8)).to((xs, yp - 2.8))
    d += elm.Dot().at((xs, yp - 2.8))
    d += elm.Label().at((xs + 0.3, yp - 2.8)).label("U1 pin 4  V-", fontsize=9, halign="left")
    d += elm.Ground().at((xs, yp - 2.8))

    d += elm.Label().at((X_J1, -14.2)).label(
        "Gain IN -> OUT:  x20.1 at DC  ·  pole 0.88 Hz  ·  zero 17.7 Hz  ·  x1 above.   "
        "Junctions dotted; lines crossing without a dot do not connect.",
        fontsize=9, halign="left", color=GREY)
