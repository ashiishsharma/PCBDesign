#!/usr/bin/env python3
"""
Draw docs/block-diagram.svg: the arrangement of the board, for sign-off
before the PCB is finalised.

Two panels:
  1. Functional - power and signal blocks, one line per net, pins in the
     same top-to-bottom order as on the board.
  2. Arrangement - top view, to scale. Module outlines and pads come from
     the real footprints (parts.py) at the real placements (gen_board.py),
     so this drawing cannot disagree with the board it describes. Dashed
     lines are the hand-wires.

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
from gen_board import build, pad_positions      # noqa: E402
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
# (net, U1 pin label, U2 pin label, wire label, arrow: ">" U1->U2,
#  "<" U2->U1, "<>" both, "" none). Top-to-bottom order is the board order.
SIGNALS = [
    ("XSHUT", "D23", "XSHUT", "XSHUT", ">"),
    ("TOF_INT", "D22", "GPIO1", "INT", "<"),
    ("SDA", "D21", "SDA", "SDA", "<>"),
    ("SCL", "D19", "SCL", "SCL", ">"),
    ("GND", "GND", "GND", "GND", ""),
    ("+3V3", "3V3", "VIN", "+3V3", ">"),
]


def functional():
    s = [text(30, 125, "1   Functional", 18, weight="bold")]
    ux0, ux1, uy0, uy1 = 270, 490, 175, 655
    vx0, vx1, vy0, vy1 = 610, 770, 175, 580
    s.append(box(ux0, uy0, ux1 - ux0, uy1 - uy0, "#eef2f7"))
    s.append(box(vx0, vy0, vx1 - vx0, vy1 - vy0, "#f3eefa"))
    s.append(text(ux0 + 14, uy0 + 30, "U1", 18, weight="bold"))
    s.append(text(ux0 + 14, uy0 + 52, "ESP32 DevKit, 30-pin", 15))
    s.append(text(ux0 + 14, uy0 + 72, "DOIT V1 pinout", 13, color=MUTED))
    s.append(text(ux0 + 14, uy1 - 16, "onboard LDO makes 3V3", 13,
                  color=MUTED))
    s.append(text(vx1 - 12, vy0 + 30, "U2", 18, "end", weight="bold"))
    s.append(text(vx1 - 12, vy0 + 52, "VL53L0XV2", 15, "end"))
    s.append(text(vx1 - 12, vy0 + 72, "ToF sensor, I2C", 13, "end",
                  color=MUTED))

    ys = [290, 335, 380, 425, 490, 535]
    for y, (net, upin, vpin, label, arrow) in zip(ys, SIGNALS):
        col = NET_COLOR[net]
        s.append(text(ux1 - 10, y + 5, upin, 14, "end", family=MONO))
        s.append(text(vx0 + 10, y + 5, vpin, 14, family=MONO))
        st = mk(net) if "<" in arrow else None
        en = mk(net) if ">" in arrow else None
        s.append(line(ux1, y, vx0, y, col, 2.5, start=st, end=en))
        s.append(text((ux1 + vx0) / 2, y - 7, label, 12, "middle", col,
                      "bold"))

    # Power in
    for y, title, sub, pin, lab in (
            (485, "J1  ext 5 V in", "2-pin header", "VIN", "+5V, GND"),
            (605, "micro-USB", "on the devkit", "USB", "5 V")):
        s.append(box(30, y - 30, 150, 60, "#fff7ed"))
        s.append(text(105, y - 6, title, 14, "middle", weight="bold"))
        s.append(text(105, y + 14, sub, 12, "middle", color=MUTED))
        s.append(line(180, y, ux0, y, NET_COLOR["+5V"], 2.5, end=mk("+5V")))
        s.append(text((180 + ux0) / 2, y - 7, lab, 12, "middle",
                      NET_COLOR["+5V"], "bold"))
        s.append(text(ux0 + 10, y + 5, pin, 14, family=MONO))
    s.append(text(105, 535, "never J1 and USB together", 12, "middle",
                  "#b91c1c"))

    notes = [
        "Placement-only PCB: no copper joins the parts. The dashed lines on",
        "the right are wires you solder on the back.",
        "Pins are matched top to bottom on both modules, so the six sensor",
        "wires run side by side and never cross.",
        "Firmware:  Wire.begin(21, 19);   INT = GPIO22,   XSHUT = GPIO23",
        "ESP32 left row has holes at 0.9\" and 1.0\" spacing; the right row,",
        "which faces the sensor, is fixed.",
        "Module outlines are estimates: do the 1:1 fit-check print before",
        "ordering (make fitcheck.pdf).",
    ]
    y = 720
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
            s.append(box(X(x0), Y(y0), (x1 - x0) * S, (y1 - y0) * S,
                         fills[ref], INK, 1.5, 2))
        for g in fp.graphics:
            if isinstance(g, Line) and g.layer == "F.SilkS":
                ax, ay = rotate(g.start[0], g.start[1], rot)
                bx, by = rotate(g.end[0], g.end[1], rot)
                s.append(line(X(cx + ax), Y(cy + ay), X(cx + bx),
                              Y(cy + by), INK, 1.2))

    # Hand-wires: every U2 and J1 pad to the nearest U1 pad on its net.
    u1 = [(x, y, net) for ref, _pd, x, y, net in pads if ref == "U1" and net]
    for ref, pd, x, y, net in pads:
        if ref not in ("U2", "J1") or not net:
            continue
        tx, ty, _ = min((c for c in u1 if c[2] == net),
                        key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
        s.append(line(X(x), Y(y), X(tx), Y(ty), NET_COLOR[net], 3.0,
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

    # Pin names for the netted pins, inboard of each module.
    names = {"U1": {str(P.ESP_PINS_PER_ROW + 1 + i): nm
                    for i, nm in enumerate(P.ESP_RIGHT)},
             "U2": {str(i + 1): nm for i, nm in enumerate(P.VL_PINS)}}
    names["U1"].update({str(i + 1): nm for i, nm in enumerate(P.ESP_LEFT)})
    seen = set()
    for ref, pd, x, y, net in pads:
        if ref not in names or not net or (ref, pd.number) in seen:
            continue
        seen.add((ref, pd.number))
        nm = names[ref][pd.number]
        if ref == "U2":
            s.append(text(X(x) + 13, Y(y) + 4, nm, 11, family=MONO))
        elif int(pd.number) > P.ESP_PINS_PER_ROW:
            s.append(text(X(x) - 13, Y(y) + 4, nm, 11, "end", family=MONO))
        else:
            s.append(text(X(x) + 13, Y(y) + 4, nm, 11, family=MONO))

    # Module captions and long-axis arrows
    u1x, u1y, _ = P.POS_U1
    u2x, u2y, _ = P.POS_U2
    hl1, hl2 = P.ESP_BODY_L / 2, P.VL_BODY_L / 2
    s.append(text(X(u1x), Y(u1y - hl1 + 5), "U1  ESP32 DevKit 30-pin", 15,
                  "middle", weight="bold"))
    s.append(text(X(u1x), Y(u1y - hl1 + 7.2),
                  f"{P.ESP_BODY_W:g} x {P.ESP_BODY_L:g} mm (est.)", 12,
                  "middle", MUTED))
    s.append(text(X(u1x), Y(u1y + hl1 - 2.5), "micro-USB  \u2193  bottom edge",
                  12, "middle", MUTED))
    ax = u1x + 1.5
    s.append(line(X(ax), Y(u1y - 12), X(ax), Y(u1y + 12), MUTED, 1.5,
                  start=mk("ink"), end=mk("ink")))
    s.append(text(X(ax) + 14, Y(u1y), "long axis", 12, "middle", MUTED,
                  rotate_deg=90))

    s.append(text(X(u2x), Y(u2y - hl2 - 3.0), "U2  VL53L0XV2", 15,
                  "middle", weight="bold"))
    s.append(text(X(u2x), Y(u2y - hl2 - 1.0),
                  f"{P.VL_BODY_L:g} x {P.VL_BODY_W:g} mm (est.)", 12,
                  "middle", MUTED))
    ax = u2x + 3.5
    s.append(line(X(ax), Y(u2y - 9), X(ax), Y(u2y + 9), MUTED, 1.5,
                  start=mk("ink"), end=mk("ink")))
    s.append(text(X(ax) + 14, Y(u2y), "long axis", 12, "middle", MUTED,
                  rotate_deg=90))

    # The gap between the two long sides, below the wires.
    gx0 = u1x + P.ESP_BODY_W / 2
    gx1 = u2x - P.VL_BODY_W / 2
    gy = u2y + hl2 + 4.0
    # Label beside the arrow, not centred on it: the gap is narrower than
    # its own label.
    s.append(line(X(gx0), Y(gy), X(gx1), Y(gy), MUTED, 1.2, start=mk("ink"),
                  end=mk("ink")))
    s.append(text(X(gx1) + 8, Y(gy) + 4, f"{gx1 - gx0:.1f} mm gap", 13,
                  color=MUTED))
    s.append(line(X(gx1), Y(u2y + hl2), X(gx1), Y(gy + 1), MUTED, 0.8,
                  dash="3 3"))

    jx, jy, _ = P.POS_J1
    s.append(text(X(jx + 4.5), Y(jy) + 5, "J1  +5V / GND in", 12,
                  weight="bold"))
    s.append(text(X(P.BOARD_W / 2), Y(P.BOARD_H) + 26,
                  "dashed = hand-wire on the back   \u00b7   "
                  "U1 left row: holes at 0.9\" and 1.0\"", 12, "middle",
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
    s.append(text(30, 50, "VL53L0XDesign3: block diagram", 26,
                  weight="bold"))
    s.append(text(30, 80, "ESP32 DevKit 30-pin and VL53L0XV2, side by side "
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
