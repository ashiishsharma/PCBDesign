#!/usr/bin/env python3
"""
Draw docs/block-diagram.svg: the arrangement of the board, for sign-off
before the PCB is finalised.

Two panels:
  1. Functional - power and signal blocks, one line per hand-wire, in the
     same top-to-bottom order as on the board.
  2. Arrangement - top view, to scale. Module outlines and pads come from
     the real footprints (parts.py) at the real placements (gen_board.py),
     so this drawing cannot disagree with the board it describes. Dashed
     lines are the hand-wires, taken from gen_board.HAND_WIRES.

Drawing the wires also checks them: the script exits non-zero if two
straight hand-wires cross, or if one passes closer than P.CLEARANCE to a pad
other than its own two.

Usage: python3 tools/render_block.py [--square] [out.svg]

--square writes the same drawing letterboxed onto a square viewport. That is
only for `make block`: Quick Look rasterises an SVG by filling a square and
cropping, so a landscape drawing loses its right-hand side. The Makefile
crops the letterbox back off with sips.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import params as P                              # noqa: E402
from fplib import Line, rotate                  # noqa: E402
from gen_board import (COMPONENTS, HAND_WIRES, build,  # noqa: E402
                        pad_positions)
from render_svg import NET_COLOR                # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "docs", "block-diagram.svg")

CANVAS_W, CANVAS_H = 1500, 960
FONT = "Helvetica, Arial, sans-serif"
MONO = "Menlo, monospace"
INK, MUTED, BOARD = "#1f2933", "#6b7280", "#f2efe4"

# Arrangement panel: board origin and scale (px per mm)
OX, OY, S = 840.0, 175.0, 10.0


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, t, size=14, anchor="start", color=INK, weight="normal",
         family=FONT, rotate_deg=0):
    tr = f' transform="rotate({rotate_deg} {x:.1f} {y:.1f})"' \
        if rotate_deg else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}"{tr}>{esc(t)}</text>')


def line(x0, y0, x1, y1, color=INK, width=1.5, dash=None, start=None,
         end=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    ms = f' marker-start="url(#{start})"' if start else ""
    me = f' marker-end="url(#{end})"' if end else ""
    return (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{color}" stroke-width="{width}"{d}{ms}{me}/>')


def box(x, y, w, h, fill="#ffffff", stroke=INK, width=1.5, rx=6):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}"/>')


def markers():
    out = ["<defs>"]
    colors = dict(NET_COLOR, ink=INK)
    for name, col in colors.items():
        mid = "m-" + name.replace("+", "p")
        out.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" '
                   f'refY="5" markerWidth="7" markerHeight="7" '
                   f'orient="auto-start-reverse">'
                   f'<path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
    out.append("</defs>")
    return out


def mk(name):
    return "m-" + name.replace("+", "p")


# ---------------------------------------------------------------------------
# Panel 1 - functional
# ---------------------------------------------------------------------------
# Which way each sensor net's signal flows: "in" = U1 drives it into U2,
# "out" = U2 drives it into U1, "both", or "" for ground.
FLOW = {"+3V3": "in", "GND": "", "SCL": "in", "SDA": "both",
        "TOF_INT": "out", "XSHUT": "in"}

NETS = {ref: netmap for ref, _k, _v, _p, netmap in COMPONENTS}
U1_NAMES = {str(i + 1): nm for i, nm in enumerate(P.ESP_LEFT + P.ESP_RIGHT)}


def u1_label(pad):
    return f"{U1_NAMES[pad]} ({pad})"


def gpio(net):
    """The ESP32 GPIO number wired to `net`, from U1's netmap."""
    for pad, nn in NETS["U1"].items():
        if nn == net and U1_NAMES[pad].startswith("IO"):
            return int(U1_NAMES[pad][2:])
    raise KeyError(net)


def functional():
    s = [text(30, 125, "1   Functional", 18, weight="bold")]
    vx0, vx1, vy0, vy1 = 40, 210, 175, 495          # U2
    ux0, ux1, uy0, uy1 = 480, 740, 175, 685         # U1
    s.append(box(vx0, vy0, vx1 - vx0, vy1 - vy0, "#f3eefa"))
    s.append(box(ux0, uy0, ux1 - ux0, uy1 - uy0, "#eef2f7"))
    s.append(text(vx0 + 14, vy0 + 30, "U2", 18, weight="bold"))
    s.append(text(vx0 + 14, vy0 + 52, "VL53L0XV2", 15))
    s.append(text(vx0 + 14, vy0 + 72, "ToF sensor, I2C", 13, color=MUTED))
    s.append(text(ux1 - 14, uy0 + 30, "U1", 18, "end", weight="bold"))
    s.append(text(ux1 - 14, uy0 + 52, "ESP32 DevKitC, 38-pin", 15, "end"))
    s.append(text(ux1 - 14, uy0 + 72, "DevKitC V4 pinout", 13, "end",
                  color=MUTED))
    s.append(text(ux1 - 14, uy1 - 16, "onboard LDO makes 3V3", 13, "end",
                  color=MUTED))

    def wire(x0, x1, y, net, upad, flow):
        col = NET_COLOR[net]
        st = mk(net) if flow in ("in", "both") else None
        en = mk(net) if flow in ("out", "both") else None
        s.append(line(x0, y, ux0, y, col, 2.5, start=st, end=en))
        far = int(upad) > P.ESP_PINS_PER_ROW
        s.append(text((x0 + ux0) / 2, y - 7,
                      net + ("  (to U1's far row)" if far else ""), 12,
                      "middle", col, "bold"))
        s.append(text(ux0 + 10, y + 5, u1_label(upad), 14, family=MONO))

    # Sensor wires, in the sensor's top-to-bottom order on the board.
    vl = {str(i + 1): nm for i, nm in enumerate(P.VL_PINS)}
    rows = sorted((int(a[1]), a[1], b[1]) for a, b in HAND_WIRES
                  if a[0] == "U2")
    for y, (_k, vpad, upad) in zip(range(270, 9999, 40), rows):
        net = NETS["U2"][vpad]
        s.append(text(vx1 - 10, y + 5, vl[vpad], 14, "end", family=MONO))
        wire(vx1, ux0, y, net, upad, FLOW[net])

    # Power in. J1's pins, top to bottom on the board: GND, then +5V.
    s.append(box(vx0, 525, vx1 - vx0, 60, "#fff7ed"))
    s.append(text(vx0 + 14, 550, "J1  ext 5 V in", 14, weight="bold"))
    s.append(text(vx0 + 14, 570, "2-pin header", 12, color=MUTED))
    j1 = sorted(((b[1], a[1]) for a, b in HAND_WIRES if a[0] == "J1"),
                key=lambda t: int(t[0]))
    for y, (upad, jpad) in zip((543, 567), j1):
        net = NETS["J1"][jpad]
        wire(vx1, ux0, y, net, upad, "out" if net == "+5V" else "")
    s.append(box(vx0, 605, vx1 - vx0, 60, "#fff7ed"))
    s.append(text(vx0 + 14, 630, "micro-USB", 14, weight="bold"))
    s.append(text(vx0 + 14, 650, "on the devkit", 12, color=MUTED))
    s.append(line(vx1, 635, ux0, 635, NET_COLOR["+5V"], 2.5,
                  end=mk("+5V")))
    s.append(text((vx1 + ux0) / 2, 628, "5 V", 12, "middle",
                  NET_COLOR["+5V"], "bold"))
    s.append(text(ux0 + 10, 640, "USB", 14, family=MONO))
    s.append(text((vx0 + vx1) / 2, 685, "never J1 and USB together", 12,
                  "middle", "#b91c1c"))

    notes = [
        "Placement-only PCB: no copper joins the parts. The dashed lines on",
        "the right are wires you solder on the back.",
        "U2 faces U1's left row. SCL, SDA, INT and XSHUT run straight",
        "across; VIN climbs to 3V3; GND runs under U1 to the right row.",
        f"Firmware:  Wire.begin({gpio('SDA')}, {gpio('SCL')});   "
        f"INT = IO{gpio('TOF_INT')},   XSHUT = IO{gpio('XSHUT')}",
        "ESP32 right row has holes at 0.9\" and 1.0\" spacing; the left",
        "row, which faces the sensor, is fixed.",
        "Module outlines are estimates: do the 1:1 fit-check print before",
        "ordering (make fitcheck.pdf).",
    ]
    y = 725
    bullet_starts = {0, 2, 4, 5, 7}
    for i, t in enumerate(notes):
        if i in bullet_starts:
            if i:
                y += 8
            s.append(text(40, y, "\u2022", 15))
        s.append(text(58, y, t, 14,
                      family=MONO if t.startswith("Firmware") else FONT))
        y += 21
    return s


# ---------------------------------------------------------------------------
# Panel 2 - arrangement, to scale
# ---------------------------------------------------------------------------
def X(v):
    return OX + v * S


def Y(v):
    return OY + v * S


def dim_h(x0, x1, y, label, above=True):
    out = [line(X(x0), Y(y), X(x1), Y(y), MUTED, 1.2, start=mk("ink"),
                end=mk("ink"))]
    ty = Y(y) - 7 if above else Y(y) + 17
    out.append(text((X(x0) + X(x1)) / 2, ty, label, 13, "middle", MUTED))
    return out


def dim_v(x, y0, y1, label):
    out = [line(X(x), Y(y0), X(x), Y(y1), MUTED, 1.2, start=mk("ink"),
                end=mk("ink"))]
    cy = (Y(y0) + Y(y1)) / 2
    out.append(text(X(x) + 16, cy, label, 13, "middle", MUTED,
                    rotate_deg=90))
    return out


def _orient(a, b, c):
    v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return (v > 1e-9) - (v < -1e-9)


def _cross(a, b, c, d):
    """True if segments ab and cd properly intersect."""
    return (_orient(a, b, c) * _orient(a, b, d) < 0
            and _orient(c, d, a) * _orient(c, d, b) < 0)


def _dist(p, a, b):
    """Distance from point p to segment ab."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return ((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2) ** .5


def hand_wire_segments(pads):
    """
    [((ref, pad), (ref, pad), (x0, y0), (x1, y1), net)] for HAND_WIRES.
    Where a pad number has two holes (U1's dual-position row), the wire goes
    to the nearer one.
    """
    at = {}
    for ref, pd, x, y, net in pads:
        at.setdefault((ref, pd.number), []).append((x, y, net))
    out = []
    for a, b in HAND_WIRES:
        (ax, ay, net), = at[a]
        bx, by, _ = min(at[b], key=lambda c: (c[0] - ax) ** 2
                        + (c[1] - ay) ** 2)
        out.append((a, b, (ax, ay), (bx, by), net))
    return out


def check_hand_wires(segs, pads):
    """Fail if straight wires cross or run over a pad. Returns the closest
    pass as (clearance_mm, wire, pad)."""
    errors = []
    for i, (a1, b1, p1, q1, _n) in enumerate(segs):
        for a2, b2, p2, q2, _m in segs[i + 1:]:
            if _cross(p1, q1, p2, q2):
                errors.append(f"{a1}-{b1} crosses {a2}-{b2}")
    closest = None
    for a, b, p, q, _n in segs:
        for ref, pd, x, y, _net in pads:
            if (ref, pd.number) in (a, b):
                continue
            gap = _dist((x, y), p, q) - pd.size[0] / 2
            if closest is None or gap < closest[0]:
                closest = (gap, (a, b), (ref, pd.number))
            if gap < P.CLEARANCE:
                errors.append(f"{a}-{b} passes {gap:.2f} mm from "
                              f"{ref} pad {pd.number}")
    if errors:
        sys.exit("render_block: hand-wires fail:\n  " + "\n  ".join(errors))
    return closest


def arrangement():
    placed = build()
    pads = pad_positions(placed)
    s = [text(OX, 125, "2   Arrangement: top view, to scale", 18,
              weight="bold")]

    s.append(f'<rect x="{X(0):.1f}" y="{Y(0):.1f}" '
             f'width="{P.BOARD_W * S:.1f}" height="{P.BOARD_H * S:.1f}" '
             f'fill="{BOARD}" stroke="{INK}" stroke-width="2.5"/>')
    s += dim_h(0, P.BOARD_W, -1.7, f"{P.BOARD_W:g} mm")
    s += dim_v(P.BOARD_W + 2.5, 0, P.BOARD_H, f"{P.BOARD_H:g} mm")

    fills = {"U1": "#eef2f7", "U2": "#f3eefa", "J1": "#fff7ed"}
    bbox = {}
    for ref, fp, _v, pos, _m in placed:
        cx, cy, rot = pos
        # Fill the module body: bounding box of its silk outline.
        pts = []
        for g in fp.graphics:
            if isinstance(g, Line) and g.layer == "F.SilkS":
                for px, py in (g.start, g.end):
                    dx, dy = rotate(px, py, rot)
                    pts.append((cx + dx, cy + dy))
        if pts and ref in fills:
            x0 = min(p[0] for p in pts)
            y0 = min(p[1] for p in pts)
            x1 = max(p[0] for p in pts)
            y1 = max(p[1] for p in pts)
            bbox[ref] = (x0, y0, x1, y1)
            s.append(box(X(x0), Y(y0), (x1 - x0) * S, (y1 - y0) * S,
                         fills[ref], INK, 1.5, 2))
        for g in fp.graphics:
            if isinstance(g, Line) and g.layer == "F.SilkS":
                ax, ay = rotate(g.start[0], g.start[1], rot)
                bx, by = rotate(g.end[0], g.end[1], rot)
                s.append(line(X(cx + ax), Y(cy + ay), X(cx + bx),
                              Y(cy + by), INK, 1.2))

    # Hand-wires, as listed in gen_board.HAND_WIRES.
    segs = hand_wire_segments(pads)
    gap, wire, pad = check_hand_wires(segs, pads)
    print(f"  {len(segs)} hand-wires, none crossing; closest pass "
          f"{gap:.2f} mm ({wire[0][0]}.{wire[0][1]}-{wire[1][0]}."
          f"{wire[1][1]} by {pad[0]} pad {pad[1]})")
    for _a, _b, (x0, y0), (x1, y1), net in segs:
        s.append(line(X(x0), Y(y0), X(x1), Y(y1), NET_COLOR[net], 3.0,
                      dash="7 4"))

    for ref, pd, x, y, net in pads:
        col = NET_COLOR.get(net, "#a0aec0")
        if ref.startswith("MH"):
            s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" '
                     f'r="{P.MOUNT_DRILL / 2 * S:.1f}" fill="#ffffff" '
                     f'stroke="{INK}" stroke-width="1.5"/>')
            continue
        r = pd.size[0] / 2 * S
        if pd.shape == "rect":
            s.append(f'<rect x="{X(x) - r:.1f}" y="{Y(y) - r:.1f}" '
                     f'width="{2 * r:.1f}" height="{2 * r:.1f}" rx="2" '
                     f'fill="{col}"/>')
        else:
            s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r:.1f}" '
                     f'fill="{col}"/>')

    # Pin names for the netted pins, inboard of each module: on the side of
    # the pad away from the gap between U1 and U2. J1's go on its left.
    names = {"U1": U1_NAMES,
             "U2": {str(i + 1): nm for i, nm in enumerate(P.VL_PINS)},
             "J1": {"1": "+5V", "2": "GND"}}
    u1x = P.POS_U1[0]
    seen = set()
    for ref, pd, x, y, net in pads:
        if ref not in names or not net or (ref, pd.number) in seen:
            continue
        seen.add((ref, pd.number))      # dual holes: label the first (0.9")
        nm = names[ref][pd.number]
        # U1's right row: raised a little, so a wire arriving at the pad
        # from below-left passes under the label rather than through it.
        dx, dy = {"U2": (-13, 4), "J1": (-19, 4)}.get(
            ref, (13, 4) if x < u1x else (-13, -1))
        s.append(text(X(x) + dx, Y(y) + dy, nm, 11,
                      "start" if dx > 0 else "end", family=MONO))

    # Module captions and long-axis arrows
    u1x, u1y, _ = P.POS_U1
    u2x, u2y, _ = P.POS_U2
    hl1, hl2 = P.ESP_BODY_L / 2, P.VL_BODY_L / 2
    # Mid-body, in the rows below the sensor wires where no pin is labelled.
    s.append(text(X(u1x), Y(u1y + 4.0), "U1  ESP32 DevKitC 38-pin", 15,
                  "middle", weight="bold"))
    s.append(text(X(u1x), Y(u1y + 6.2),
                  f"{P.ESP_BODY_W:g} x {P.ESP_BODY_L:g} mm (est.)", 12,
                  "middle", MUTED))
    s.append(text(X(u1x), Y(u1y + hl1 - 2.5), "micro-USB  \u2193  bottom edge",
                  12, "middle", MUTED))
    s.append(text(X(u1x), Y(u1y - hl1 + 2.8), "antenna", 12, "middle",
                  MUTED))
    ax = u1x
    s.append(line(X(ax), Y(u1y - 14), X(ax), Y(u1y + 0.5), MUTED, 1.5,
                  start=mk("ink"), end=mk("ink")))
    s.append(text(X(ax) + 14, Y(u1y - 6.75), "long axis", 12, "middle",
                  MUTED, rotate_deg=90))

    s.append(text(X(u2x), Y(u2y - hl2 - 3.0), "U2  VL53L0XV2", 15,
                  "middle", weight="bold"))
    s.append(text(X(u2x), Y(u2y - hl2 - 1.0),
                  f"{P.VL_BODY_L:g} x {P.VL_BODY_W:g} mm (est.)", 12,
                  "middle", MUTED))
    ax = u2x - 3.5                      # the pin labels fill the other side
    s.append(line(X(ax), Y(u2y - 9), X(ax), Y(u2y + 9), MUTED, 1.5,
                  start=mk("ink"), end=mk("ink")))
    s.append(text(X(ax) + 14, Y(u2y), "long axis", 12, "middle", MUTED,
                  rotate_deg=90))

    # The gap between the two long sides, just below U2. The label goes on
    # U2's side of the arrow: the gap is narrower than its own label, and
    # U1's side has the pin labels.
    if bbox["U2"][0] < bbox["U1"][0]:
        gx0, gx1, outer = bbox["U2"][2], bbox["U1"][0], bbox["U2"][2]
    else:
        gx0, gx1, outer = bbox["U1"][2], bbox["U2"][0], bbox["U2"][0]
    gy = bbox["U2"][3] + 4.0
    s.append(line(X(gx0), Y(gy), X(gx1), Y(gy), MUTED, 1.2, start=mk("ink"),
                  end=mk("ink")))
    left = outer == gx0
    s.append(text(X(outer) + (-8 if left else 8), Y(gy) + 4,
                  f"{gx1 - gx0:.1f} mm gap", 13, "end" if left else "start",
                  MUTED))
    s.append(line(X(outer), Y(bbox["U2"][3]), X(outer), Y(gy + 1), MUTED,
                  0.8, dash="3 3"))

    jx0, _jy0, jx1, jy1 = bbox["J1"]
    s.append(text(X((jx0 + jx1) / 2), Y(jy1 + 2.4), "J1  5 V in", 12,
                  "middle", weight="bold"))
    s.append(text(X(P.BOARD_W / 2), Y(P.BOARD_H) + 26,
                  "dashed = hand-wire on the back   \u00b7   "
                  "U1 right row: holes at 0.9\" and 1.0\"", 12, "middle",
                  MUTED))
    return s


def main():
    args = sys.argv[1:]
    square = "--square" in args
    args = [a for a in args if a != "--square"]
    out = args[0] if args else OUT
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    vh = CANVAS_W if square else CANVAS_H
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W}" '
         f'height="{vh}" viewBox="0 0 {CANVAS_W} {CANVAS_H}">',
         f'<rect width="{CANVAS_W}" height="{CANVAS_H}" fill="#fbfbf7"/>']
    s += markers()
    s.append(text(30, 50, "VL53L0XDesign4: block diagram", 26,
                  weight="bold"))
    s.append(text(30, 80, "ESP32 DevKitC 38-pin and VL53L0XV2, side by side "
                  "on their long sides. For approval before the PCB is "
                  "finalised.", 15, color=MUTED))
    s.append(line(800, 110, 800, CANVAS_H - 30, "#d6d3c4", 1))
    s += functional()
    s += arrangement()
    s.append("</svg>")
    with open(out, "w") as fh:
        fh.write("\n".join(s) + "\n")
    print(f"wrote {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
