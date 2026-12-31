"""
The footprints this board needs, built from tools/params.py.

Nets are NOT set here - the library is net-agnostic. gen_board.py supplies a
per-reference {pad_number: net_name} map when it embeds these into the PCB.
"""

import math

import params as P
from fplib import Footprint, Pad, Line, Text, rect

CRT = "F.CrtYd"


def _courtyard(fp, hw, hh, margin=P.COURTYARD_MARGIN):
    fp.add(*rect(-hw - margin, -hh - margin, hw + margin, hh + margin,
                 CRT, 0.05))


def _hole(num, x, y, square=False):
    return Pad(num, (x, y), "rect" if square else "circle",
               (P.HDR_PAD_D, P.HDR_PAD_D), P.HDR_DRILL)


# ---------------------------------------------------------------------------
# 1. ESP32 DevKit, 30 pins, dual-position RIGHT row
#
# Pads 1-15 are the left row top to bottom, 16-30 the right row top to
# bottom, antenna at the top and USB at the bottom.
#
# The LEFT row is the fixed one because it faces the MQ-6 module and carries
# every wire. The right row has a hole at both spacings; populate the column
# that matches your devkit.
# ---------------------------------------------------------------------------
def esp32_devkit30():
    hw, hl = P.ESP_BODY_W / 2.0, P.ESP_BODY_L / 2.0
    fp = Footprint(
        "ESP32_DevKit30_DualRow",
        "30-pin ESP32 DevKit (DOIT V1 pinout) socket. Left row fixed; "
        "right row has a hole at both 22.86 mm (0.9\") and 25.40 mm (1.0\") "
        "spacing so either variant fits. Populate one right column and leave "
        "the other empty.",
        "ESP32 devkit 30pin DOIT socket dual-position",
        ref_offset=(0, -(hl + 1.85)))

    m = P.COURTYARD_MARGIN
    xl = -P.ESP_ROW_SPACING_A / 2.0                 # -11.43, fixed
    xr_a = xl + P.ESP_ROW_SPACING_A                 # +11.43, 0.9"
    xr_b = xl + P.ESP_ROW_SPACING_B                 # +13.97, 1.0"
    y0 = P.ESP_PIN_Y_OFFSET - (P.ESP_PINS_PER_ROW - 1) * P.PITCH / 2.0

    for i, name in enumerate(P.ESP_LEFT):
        y = y0 + i * P.PITCH
        fp.add(_hole(str(i + 1), xl, y, square=(i == 0)))
        # Inboard, under the module: outboard they would sit on the
        # divider resistors in the gap.
        fp.add(Text(name, (xl + 1.6, y), "F.SilkS", 0.65, 0.1, "left"))

    for i, name in enumerate(P.ESP_RIGHT):
        y = y0 + i * P.PITCH
        num = str(P.ESP_PINS_PER_ROW + 1 + i)
        # Same pad number twice => same pin. With no copper on the board the
        # two columns are not joined: wire to the one you populated.
        fp.add(_hole(num, xr_a, y))
        fp.add(_hole(num, xr_b, y))
        fp.add(Text(name, (xr_a - 1.6, y), "F.SilkS", 0.65, 0.1, "right"))

    # A 1.0" board is wider on the right, by the 2.54 mm the row moved. The
    # silk outline is that envelope: drawn at the 0.9" body's edge it would
    # run straight through the 1.0" column's pads. The 0.9" body is on F.Fab.
    x_env = xr_b + (hw - xr_a)
    fp.add(*rect(-hw, -hl, x_env, hl))
    fp.add(*rect(-hw, -hl, hw, hl, "F.Fab", 0.1))
    fp.add(Line((-hw, hl - 6), (x_env, hl - 6)))         # USB end marker
    fp.add(Text("USB", (0, hl - 3), "F.SilkS", 1.2, 0.2))
    fp.add(Text("antenna", (0, -hl + 3), "F.SilkS", 1.0, 0.15))
    fp.add(Text("0.9\"", (xr_a, -hl - 1.6), "F.SilkS", 0.7, 0.12))
    fp.add(Text("1.0\"", (xr_b, hl + 1.6), "F.SilkS", 0.7, 0.12))
    fp.add(*rect(-hw - m, -hl - m, x_env + m, hl + m, CRT, 0.05))
    return fp


# ---------------------------------------------------------------------------
# 2. MQ-6 gas sensor breakout module
#
# The 4-pin header is a row along local x on the +y (header) end, pin 1
# first in MQ_PINS order. The sensor can is drawn as a 36-segment polygon of
# Lines rather than a circle primitive, so every renderer (the board, the
# block diagram, the net-coloured SVG) shows it without special cases.
# ---------------------------------------------------------------------------
def mq6_module():
    hw, hl = P.MQ_BODY_W / 2.0, P.MQ_BODY_L / 2.0
    fp = Footprint(
        "MQ6_Module",
        "MQ-6 LPG/butane gas sensor breakout module, 4-pin 2.54 mm header "
        "(" + " ".join(P.MQ_PINS) + ") at one short end. Body and can "
        "outline are estimates; see the fit-check.",
        "MQ-6 MQ6 gas sensor module LPG butane",
        ref_offset=(0, -(hl + 1.5)))

    angle = (-P.POS_M1[2]) % 360          # labels read board-horizontal
    for i, name in enumerate(P.MQ_PINS):
        x = P.mq_pin_x(name)
        fp.add(_hole(str(i + 1), x, P.MQ_PIN_ROW_Y, square=(i == 0)))
        fp.add(Text(name, (x, P.MQ_PIN_ROW_Y - 1.6, angle), "F.SilkS",
                    0.6, 0.1))

    fp.add(*rect(-hw, -hl, hw, hl))
    r, n_seg = P.MQ_CAN_D / 2.0, 36
    pts = [(r * math.cos(2 * math.pi * k / n_seg),
            P.MQ_CAN_Y + r * math.sin(2 * math.pi * k / n_seg))
           for k in range(n_seg)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        fp.add(Line(a, b))
    fp.add(Text("MQ-6", (0, P.MQ_CAN_Y, angle), "F.SilkS", 1.2, 0.2))
    _courtyard(fp, hw, hl)
    return fp


# ---------------------------------------------------------------------------
# 3. Axial resistor, 0.4" (10.16 mm) lead spacing
#
# Pads along local x, pad 1 at -x. The reference sits past pad 1's end, so a
# part turned 90 prints it below and one turned 270 above: R1 and R2 stand
# side by side at those two rotations and their references stay apart.
# ---------------------------------------------------------------------------
def resistor_axial():
    h, L, D = P.R_PITCH / 2.0, P.R_BODY_L, P.R_BODY_D
    fp = Footprint(
        "R_Axial_P10.16mm",
        "1/4 W axial resistor, 10.16 mm (0.4\") lead spacing.",
        "resistor axial THT 0.4in",
        ref_offset=(-(h + 2.5), 0))
    for i, x in enumerate((-h, h)):
        fp.add(Pad(str(i + 1), (x, 0), "rect" if i == 0 else "circle",
                   (P.R_PAD_D, P.R_PAD_D), P.R_DRILL))
    fp.add(*rect(-L / 2, -D / 2, L / 2, D / 2))
    lead = h - P.R_PAD_D / 2 - 0.3        # stop short of the pads
    fp.add(Line((-lead, 0), (-L / 2, 0)))
    fp.add(Line((L / 2, 0), (lead, 0)))
    fp.add(Text(P.R_VALUE, (0, 0), "F.SilkS", 0.7, 0.12))
    _courtyard(fp, h + P.R_PAD_D / 2, D / 2)
    return fp


# ---------------------------------------------------------------------------
# 4. 2-pin 2.54 mm header: external 5 V input
# ---------------------------------------------------------------------------
def header_1x02(labels=("+5V", "GND")):
    fp = Footprint("PinHeader_1x02_P2.54mm",
                   "2-pin 2.54 mm header, external 5 V in. Pin 1 (square) "
                   "is +5V.",
                   "connector header 1x02 power input",
                   # Along the header, past pin 1: at 90 degrees, below
                   # it. Above it is M1's header.
                   ref_offset=(-4.6, 0))
    rot = P.POS_J1[2]
    angle = (-rot) % 360                  # labels read board-horizontal
    # Upright, the labels sit centred below each pad. Turned 90/270 they run
    # across the header's width instead, so they start just past the outline
    # and are justified away from it.
    side, just = ((1.9, "left" if rot == 90 else "right")
                  if rot in (90, 270) else (2.4, None))
    for i in range(2):
        x = (i - 0.5) * P.PITCH
        fp.add(_hole(str(i + 1), x, 0, square=(i == 0)))
        fp.add(Text(labels[i], (x, side, angle), "F.SilkS", 0.7, 0.12, just))
    fp.add(*rect(-2.54, -1.27, 2.54, 1.27))
    _courtyard(fp, 2.54, 1.27)
    return fp


# ---------------------------------------------------------------------------
# 5. Wire-link pad pair (only used if routed mode needs one) and a hole
# ---------------------------------------------------------------------------
def wire_link(span):
    """Two pads bridged by a hand-fitted wire. Traces pass underneath."""
    fp = Footprint(f"WireLink_{span:g}mm",
                   f"Wire link, {span:g} mm span. Fit a bare or sleeved wire; "
                   "another net passes beneath it on the copper layer.",
                   "jumper wire link single-sided", ref_offset=(0, -3.0))
    for i in range(2):
        x = (i - 0.5) * span
        fp.add(Pad(str(i + 1), (x, 0), "rect" if i == 0 else "circle",
                   (1.8, 1.8), 1.0))
    fp.add(Line((-span / 2, -1.6), (span / 2, -1.6)))
    fp.add(Line((-span / 2, 1.6), (span / 2, 1.6)))
    fp.add(Text("WIRE LINK", (0, 3.0), "F.SilkS", 0.8, 0.14))
    _courtyard(fp, span / 2 + 1, 1.6)
    return fp


def mounting_hole():
    fp = Footprint("MountingHole",
                   f"M2.5 mounting hole, {P.MOUNT_DRILL:g} mm, non-plated",
                   "mounting hole M2.5 NPTH", ref_offset=(0, -3.4),
                   ref_layer="F.Fab")
    fp.add(Pad("", (0, 0), "circle", (P.MOUNT_DRILL, P.MOUNT_DRILL),
               P.MOUNT_DRILL, pad_type="np_thru_hole",
               layers=["F&B.Cu", "*.Mask"]))
    _courtyard(fp, P.MOUNT_DRILL / 2, P.MOUNT_DRILL / 2)
    return fp


ALL = {
    "MountingHole": mounting_hole,
    "ESP32_DevKit30_DualRow": esp32_devkit30,
    "MQ6_Module": mq6_module,
    "R_Axial_P10.16mm": resistor_axial,
    "PinHeader_1x02_P2.54mm": header_1x02,
    "WireLink_10mm": lambda: wire_link(10.0),
}
