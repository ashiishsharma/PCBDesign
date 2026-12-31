#!/usr/bin/env python3
"""
Emit VL53L0XDesign3.kicad_pcb.

With P.PLACEMENT_ONLY set (the default) this emits placements only: parts,
holes, outline and silkscreen, no copper interconnect. Pads keep their net
names so KiCad shows the intended connections as a ratsnest, but no track or
pour is generated. Clear the flag to place the parts and then maze-route the
single copper layer, reporting anything that could not be closed.

Run tools/gen_footprints.py first (or just run this; it does not depend on
the .kicad_mod files - footprint geometry is embedded in the board).
"""

import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import params as P            # noqa: E402
import parts                  # noqa: E402
from fplib import n, q, rotate  # noqa: E402
from router import Router     # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "VL53L0XDesign3.kicad_pcb")

# ---------------------------------------------------------------------------
# Placement and connectivity
#
# ESP32 pad numbers: 1-15 are the left row top to bottom, 16-30 the right row
# top to bottom. See ESP_LEFT / ESP_RIGHT in params.py for the functions.
#
# The sensor pins are matched to U1's right row in the SAME top-to-bottom
# order, so the six hand-wires run side by side across the gap and never
# cross:
#
#   U2 (rot 90, top to bottom)   XSHUT  GPIO1    SDA   SCL   GND  VIN
#   U1 right row                 D23    D22      D21   D19   GND  3V3
#                                (16)   (17)     (20)  (21)  (29) (30)
#
# I2C therefore runs on SDA = GPIO21, SCL = GPIO19: Wire.begin(21, 19). None
# of these are strapping pins (0, 2, 5, 12, 15) or UART0 (1, 3).
#
# J1 feeds an external 5 V into VIN (left pin 15) next to the left-row GND
# (pin 14). The devkit's own GNDs are joined on the module.
# ---------------------------------------------------------------------------
COMPONENTS = [
    ("U1", "ESP32_DevKit30_DualRow", "ESP32-DevKit-30", P.POS_U1,
     {"14": "GND",
      "15": "+5V",         # VIN
      "16": "XSHUT",       # D23
      "17": "TOF_INT",     # D22
      "20": "SDA",         # D21
      "21": "SCL",         # D19
      "29": "GND",
      "30": "+3V3"}),      # 3V3 -> VL53L0X VIN

    # Pad numbers follow VL_PINS: VIN GND SCL SDA GPIO1 XSHUT.
    ("U2", "Module_VL53L0X_GY", "VL53L0X", P.POS_U2,
     {"1": "+3V3", "2": "GND", "3": "SCL", "4": "SDA",
      "5": "TOF_INT", "6": "XSHUT"}),

    ("J1", "PinHeader_1x02_P2.54mm", "5V IN", P.POS_J1,
     {"1": "+5V", "2": "GND"}),
]

TITLE = ("VL53L0XDesign3 - PLACEMENT ONLY, no interconnect"
         if P.PLACEMENT_ONLY else
         "VL53L0XDesign3 - SINGLE-SIDED, copper on B.Cu")

# Free silkscreen is the strip above the modules and the strip below J1. The
# corners hold the mounting holes, so every note is centred and kept under
# ~40 mm wide.
SILK_NOTES = [
    (P.BOARD_W / 2, 2.2, 0.9, TITLE),
    (P.BOARD_W / 2, P.BOARD_H - 2.7, 0.75,
     "I2C  SDA=D21  SCL=D19  INT=D22  XSHUT=D23   Wire.begin(21, 19)"),
    (P.BOARD_W / 2, P.BOARD_H - 1.1, 0.75,
     "J1 = 5V in to VIN.  Do not power from J1 and USB at once"),
]


def build():
    fps = {name: fn() for name, fn in parts.ALL.items()}
    placed = []
    for ref, key, value, pos, netmap in COMPONENTS:
        placed.append((ref, fps[key], value, pos, netmap))
    # Wire links only exist to close a net the single copper layer could not.
    # Placement-only has no nets to close, so it has no links.
    links = [] if P.PLACEMENT_ONLY else P.WIRE_LINKS
    for i, (x, y, span, rot) in enumerate(links):
        fp = parts.wire_link(span)
        fps[fp.name] = fp
        placed.append((f"JW{i + 1}", fp, "LINK", (x, y, rot),
                       {"1": None, "2": None}))
    # Real footprints, not bare pads, so they carry a courtyard and the
    # checkers can see them collide with a part.
    for i, (x, y) in enumerate(P.MOUNT_HOLES):
        placed.append((f"MH{i + 1}", fps["MountingHole"], "M2.5",
                       (x, y, 0), {}))
    return placed


def pad_positions(placed):
    """[(ref, pad, abs_x, abs_y, net_name)] for every pad on the board."""
    out = []
    for ref, fp, _value, pos, netmap in placed:
        cx, cy, rot = pos
        for pd in fp.pads:
            dx, dy = rotate(pd.at[0], pd.at[1], rot)
            out.append((ref, pd, cx + dx, cy + dy, netmap.get(pd.number)))
    return out


def route_all(placed, pads):
    rt = Router(P.BOARD_W, P.BOARD_H, pitch=0.25,
                edge_clearance=P.EDGE_CLEARANCE)

    for ref, pd, x, y, net in pads:
        w, h = pd.size
        if pd.shape == "circle" and abs(w - h) < 1e-9:
            rt.add_pad(x, y, w / 2.0, net, P.CLEARANCE)
        else:
            # oval and rect pads, plus the footprint's rotation
            rot = dict((r, p[2]) for r, _f, _v, p, _m in placed)[ref]
            if rot % 180:
                w, h = h, w
            rt.add_rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2,
                        net, P.CLEARANCE)

    by_net = {}
    for ref, pd, x, y, net in pads:
        if net:
            by_net.setdefault(net, []).append(((ref, pd.number), (x, y)))

    tracks, failures = [], []

    def lay(net, width, pts, seed):
        hw = width / 2.0
        polys, unrouted, cells = rt.route(net, hw, pts, seed)
        for poly in polys:
            for i in range(len(poly) - 1):
                (x0, y0), (x1, y1) = poly[i], poly[i + 1]
                if (x0, y0) == (x1, y1):
                    continue
                tracks.append((net, width, x0, y0, x1, y1))
                rt.add_track(x0, y0, x1, y1, hw, net, P.CLEARANCE)
        corners = sum(max(0, len(p) - 2) for p in polys)
        return polys, unrouted, cells, corners

    for net in P.ROUTE_ORDER:
        entries = by_net.get(net)
        if not entries:
            continue
        main = [xy for key, xy in entries if key not in P.THIN_TAPS]
        taps = [(key, xy) for key, xy in entries if key in P.THIN_TAPS]

        polys, unrouted, cells, corners = lay(net, P.NET_WIDTH[net], main,
                                              None)
        # Second pass: microamp branches get a thin trace so they can slip
        # between header pads where the full-width net cannot.
        for key, xy in taps:
            w = P.THIN_TAPS[key]
            p2, u2, cells, c2 = lay(net, w, [xy], cells)
            polys += p2
            unrouted += u2
            corners += c2

        print(f"  {net:<12} {len(entries):>2} pads  {len(polys):>2} branches "
              f" {corners:>3} corners  {len(unrouted)} unrouted")
        for x, y in unrouted:
            failures.append((net, x, y))
    return tracks, failures


# ---------------------------------------------------------------------------
# File emission
# ---------------------------------------------------------------------------
LAYERS = """  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1")
    (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )"""


def uid(i):
    return f"{i:08x}-0000-4000-8000-000000000000"


def emit(placed, tracks):
    nets = {"": 0}
    for name in P.ROUTE_ORDER:
        nets[name] = len(nets)

    L = ['(kicad_pcb (version 20221018) (generator "powerpack_gen")',
         "  (general (thickness 1.6))",
         '  (paper "A4")',
         LAYERS,
         "  (setup (pad_to_mask_clearance 0))"]
    for name, idx in sorted(nets.items(), key=lambda kv: kv[1]):
        L.append(f"  (net {idx} {q(name)})")

    seq = iter(range(1, 100000))
    for ref, fp, value, pos, netmap in placed:
        L.append(fp.to_board(ref, value, pos, nets, netmap, uid(next(seq))))

    # Board outline
    corners = [(0, 0), (P.BOARD_W, 0), (P.BOARD_W, P.BOARD_H),
               (0, P.BOARD_H), (0, 0)]
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[i + 1]
        L.append(f"  (gr_line (start {n(x0)} {n(y0)}) (end {n(x1)} {n(y1)}) "
                 f'(stroke (width 0.1) (type solid)) (layer "Edge.Cuts") '
                 f"(tstamp {uid(next(seq))}))")

    for x, y, size, text in SILK_NOTES:
        L.append(f"  (gr_text {q(text)} (at {n(x)} {n(y)}) "
                 f'(layer "F.SilkS") (tstamp {uid(next(seq))}) '
                 f"(effects (font (size {n(size)} {n(size)}) "
                 f"(thickness {n(size * 0.16)}))))")

    for net, width, x0, y0, x1, y1 in tracks:
        L.append(f"  (segment (start {n(x0)} {n(y0)}) (end {n(x1)} {n(y1)}) "
                 f"(width {n(width)}) (layer {q(P.COPPER_LAYER)}) "
                 f"(net {nets[net]}) (tstamp {uid(next(seq))}))")

    # GND pour. Connectivity is guaranteed by the routed GND tree above; the
    # pour is there to cut etching time and tighten return paths. It is copper
    # joining pads, so placement-only leaves it out along with the tracks.
    if not P.PLACEMENT_ONLY:
        m = 1.0
        pts = " ".join(f"(xy {n(x)} {n(y)})" for x, y in
                       [(m, m), (P.BOARD_W - m, m),
                        (P.BOARD_W - m, P.BOARD_H - m), (m, P.BOARD_H - m)])
        L.append(f'  (zone (net {nets["GND"]}) (net_name "GND") '
                 f'(layer {q(P.COPPER_LAYER)}) (tstamp {uid(next(seq))}) '
                 f"(hatch edge 0.5)\n"
                 f"    (connect_pads (clearance {n(P.CLEARANCE)}))\n"
                 f"    (min_thickness 0.25) (filled_areas_thickness no)\n"
                 f"    (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.6))\n"
                 f"    (polygon (pts {pts}))\n"
                 f"  )")

    L.append(")")
    return "\n".join(L) + "\n"


def alternative_orders():
    """
    Fallbacks if the configured ROUTE_ORDER stops working after a dimension
    change. Only used when PLACEMENT_ONLY is False.
    """
    sig = ["XSHUT", "TOF_INT", "SDA", "SCL"]
    return [
        ["+3V3"] + sig + ["GND", "+5V"],
        sig + ["+3V3", "GND", "+5V"],
        ["GND", "+3V3"] + sig + ["+5V"],
        ["+5V", "GND", "+3V3"] + sig,
    ]


def main():
    placed = build()
    pads = pad_positions(placed)

    if P.PLACEMENT_ONLY:
        with open(OUT, "w") as fh:
            fh.write(emit(placed, []))
        print(f"wrote {os.path.relpath(OUT)}")
        print(f"  {len(placed)} footprints, {len(pads)} pads")
        print("  placement only - no tracks, no pour, no wire links")
        print("  pads keep their net names; KiCad shows them as a ratsnest")
        return 0

    tracks, failures = route_all(placed, pads)

    if failures:
        print(f"\nconfigured ROUTE_ORDER left {len(failures)} open; "
              f"searching alternatives...")
        configured = P.ROUTE_ORDER
        best = (tracks, failures, configured)
        for order in alternative_orders():
            if order == configured:
                continue
            P.ROUTE_ORDER = order
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                t, f = route_all(placed, pads)
            if len(f) < len(best[1]):
                best = (t, f, order)
            if not f:
                break
        tracks, failures, order = best
        P.ROUTE_ORDER = configured
        if not failures:
            print(f"  found one - set ROUTE_ORDER in params.py to:\n"
                  f"  {order}")

    with open(OUT, "w") as fh:
        fh.write(emit(placed, tracks))

    print(f"wrote {os.path.relpath(OUT)}")
    print(f"  {len(placed)} footprints, {len(tracks)} track segments")
    if failures:
        print(f"\n  {len(failures)} connection(s) the router could not close "
              f"on one layer:")
        for net, x, y in failures:
            print(f"    {net:<12} unreachable pad at ({x:.2f}, {y:.2f})")
        print("  Add a wire link to WIRE_LINKS in params.py near that point, "
              "or move a part.")
        return 1
    print("  all nets routed on a single layer, no wire links needed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
