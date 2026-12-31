#!/usr/bin/env python3
"""
docs/wiring-back.svg: the hand-wires as you see them while soldering.

Every wire is soldered on the back of the carrier, where the board is
mirrored (M1 on the right, U1's fixed row nearest it) and carries no
silkscreen. This draws that view, to scale: every pad, the netted ones named,
and each wire in gen_board.HAND_WIRES numbered in list order, the same
numbers as the wire table in docs/ASSEMBLY.md.

It draws whatever HAND_WIRES says. The crossing and pad-clearance check is
render_block.py's job, so this still draws a layout that fails it (a
reversed MQ-6 module, say), which is when a wiring aid is needed most.

The canvas is square, so Quick Look rasterises it without cropping.

    python3 tools/render_back.py [out.svg]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import params as P                              # noqa: E402
from fplib import Line, rotate                  # noqa: E402
from gen_board import HAND_WIRES, build, pad_positions   # noqa: E402
from render_block import (FONT, INK, MONO, MUTED, BOARD, MQ_NAMES,  # noqa: E402
                          NETS, U1_NAMES, box, hand_wire_segments, line,
                          text)
from render_svg import NET_COLOR                # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "docs", "wiring-back.svg")

CANVAS = 1150
OX, OY, S = 50.0, 150.0, 11.0          # board origin on the canvas, px per mm


def X(v):
    return OX + v * S


def Y(v):
    return OY + v * S


def mirror(x):
    """Board x seen from the back."""
    return P.BOARD_W - x


def back_pads():
    """[(ref, pad, x, y, net)] for every pad, as seen from the back."""
    return [(ref, pd, mirror(x), y, net)
            for ref, pd, x, y, net in pad_positions(build())]


def pad_name(ref, number):
    """What the wire table calls a pad: 'U1 D33 (7)', 'M1 AO', 'R2.1'."""
    if ref == "U1":
        return f"U1 {U1_NAMES[number]} ({number})"
    if ref == "M1":
        return f"M1 {MQ_NAMES[number]}"
    if ref == "J1":
        return f"J1 {NETS['J1'][number]}"
    return f"{ref}.{number}"


def outlines(placed):
    """Dashed body outlines, mirrored: the modules are on the other side."""
    s = []
    for ref, fp, _v, (cx, cy, rot), _m in placed:
        if ref.startswith("MH"):
            continue
        for g in fp.graphics:
            if isinstance(g, Line) and g.layer == "F.SilkS":
                ax, ay = rotate(g.start[0], g.start[1], rot)
                bx, by = rotate(g.end[0], g.end[1], rot)
                s.append(line(X(mirror(cx + ax)), Y(cy + ay),
                              X(mirror(cx + bx)), Y(cy + by), "#b8b2a0", 1.0,
                              dash="4 3"))
    return s


def pad_labels(pads):
    """Name the netted pads, on the side their wires don't leave from."""
    s, seen = [], set()
    u1x = mirror(P.POS_U1[0])
    for ref, pd, x, y, net in pads:
        if not net or (ref, pd.number) in seen:
            continue
        seen.add((ref, pd.number))      # dual holes: name the first (0.9")
        if ref == "U1":
            inboard = -1 if x > u1x else 1      # toward U1's centre
            anchor = "end" if inboard < 0 else "start"
            s.append(text(X(x) + inboard * 13, Y(y) + 4, U1_NAMES[pd.number],
                          12, anchor, weight="bold", family=MONO))
            s.append(text(X(x) + inboard * 13, Y(y) + 17, f"U1.{pd.number}",
                          10, anchor, MUTED, family=MONO))
        elif ref == "M1":
            s.append(text(X(x), Y(y) - 13, MQ_NAMES[pd.number], 11, "middle",
                          weight="bold", family=MONO))
        elif ref == "J1":
            # Left of the pad, off its wire to U1: M1's wires arrive from
            # the right. The upper pin's name above its wire, the lower's below.
            upper = y < P.POS_J1[1]
            s.append(text(X(x) - 14, Y(y) + (-6 if upper else 16),
                          NETS["J1"][pd.number], 12, "end", weight="bold",
                          family=MONO))
        else:                                   # R1, R2: above top, below bottom
            top = y < P.POS_R1[1]
            s.append(text(X(x), Y(y) + (-13 if top else 22),
                          f"{ref}.{pd.number}", 10, "middle", family=MONO))
    for ref, pd, x, y, net in pads:             # DO: named, never wired
        if ref == "M1" and not net:
            s.append(text(X(x), Y(y) - 13, MQ_NAMES[pd.number], 11, "middle",
                          MUTED, family=MONO))
    return s


def draw_pads(pads):
    s = []
    for ref, pd, x, y, net in pads:
        if ref.startswith("MH"):
            s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" '
                     f'r="{P.MOUNT_DRILL / 2 * S:.1f}" fill="#ffffff" '
                     f'stroke="{INK}" stroke-width="1.5"/>')
            continue
        r = pd.size[0] / 2 * S
        fill = NET_COLOR.get(net, "#ffffff")
        stroke = NET_COLOR.get(net, "#9ca3af")
        if pd.shape == "rect":
            s.append(f'<rect x="{X(x) - r:.1f}" y="{Y(y) - r:.1f}" '
                     f'width="{2 * r:.1f}" height="{2 * r:.1f}" '
                     f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        else:
            s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r:.1f}" '
                     f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        d = min(pd.drill) if isinstance(pd.drill, tuple) else pd.drill
        hole = d / 2 * S if d else 0
        if hole:
            s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" '
                     f'r="{hole:.1f}" fill="{BOARD}"/>')
    return s


TAG_R = 8.5                     # px, radius of a wire's number tag
TAG_STROKE = 2.0


def tag_spots(segs):
    """Each wire's number tag, in px: the wire's midpoint."""
    return [(X((p[0] + q[0]) / 2), Y((p[1] + q[1]) / 2))
            for _a, _b, p, q, _n in segs]


def draw_wires(segs):
    s = []
    for n, (_a, _b, (x0, y0), (x1, y1), net) in enumerate(segs, 1):
        s.append(f'<g id="wire-{n}">')
        s.append(line(X(x0), Y(y0), X(x1), Y(y1), NET_COLOR.get(net, INK),
                      3.0))
        s.append("</g>")
    return s


def draw_tags(segs):
    """Drawn over the pads, so a short wire's tag stays readable."""
    s = []
    for n, ((_a, _b, _p, _q, net), (px, py)) in enumerate(
            zip(segs, tag_spots(segs)), 1):
        s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{TAG_R}" '
                 f'fill="#ffffff" stroke="{NET_COLOR.get(net, INK)}" '
                 f'stroke-width="{TAG_STROKE}"/>')
        s.append(text(px, py + 4.2, str(n), 11, "middle", weight="bold"))
    return s


def legend(segs):
    x, y = X(P.BOARD_W) + 30, OY + 10
    s = [text(x, y, "Wires", 16, weight="bold"),
         text(x, y + 20, "numbers as in docs/ASSEMBLY.md", 11, color=MUTED)]
    y += 50
    for n, (a, b, _p, _q, net) in enumerate(segs, 1):
        s.append(f'<circle cx="{x + 9:.1f}" cy="{y - 4:.1f}" r="9" '
                 f'fill="#ffffff" stroke="{NET_COLOR.get(net, INK)}" '
                 f'stroke-width="2"/>')
        s.append(text(x + 9, y + 0.5, str(n), 12, "middle", weight="bold"))
        s.append(text(x + 26, y - 6, pad_name(*a), 12, family=MONO))
        s.append(text(x + 26, y + 9, "\u2192 " + pad_name(*b), 12,
                      family=MONO))
        s.append(text(x + 26, y + 23, net, 10, color=MUTED, family=MONO))
        y += 56
    return s


def render(wires=None):
    placed = build()
    pads = back_pads()
    segs = hand_wire_segments(pads, wires)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS}" '
         f'height="{CANVAS}" viewBox="0 0 {CANVAS} {CANVAS}">',
         f'<rect width="{CANVAS}" height="{CANVAS}" fill="#fbfbf7"/>',
         text(30, 50, "MQ6Design1: wiring, seen from the BACK", 26,
              weight="bold"),
         text(30, 80, "Mirrored, as you hold it to solder: M1 is on the "
              "right, U1 on the left. No silkscreen on this side.", 15,
              color=MUTED),
         text(30, 102, "Square pad = pin 1. Lines show which pads to join, "
              "not the wire's path. Use insulated wire.", 15, color=MUTED),
         f'<rect x="{X(0):.1f}" y="{Y(0):.1f}" width="{P.BOARD_W * S:.1f}" '
         f'height="{P.BOARD_H * S:.1f}" fill="{BOARD}" stroke="{INK}" '
         f'stroke-width="2.5"/>']
    s += outlines(placed)
    u1x, u1y, _ = P.POS_U1
    hl = P.ESP_BODY_L / 2
    s.append(text(X(mirror(u1x)), Y(u1y - hl + 4), "U1 ESP32 (other side)",
                  13, "middle", MUTED, family=FONT))
    s.append(text(X(mirror(u1x)), Y(u1y - hl + 5.8), "antenna end \u2191",
                  11, "middle", MUTED))
    s.append(text(X(mirror(u1x)), Y(u1y + hl - 2), "USB end \u2193", 11,
                  "middle", MUTED))
    m1x, m1y, _ = P.POS_M1
    s.append(text(X(mirror(m1x)), Y(m1y + P.MQ_CAN_Y), "M1 MQ-6 (other side)",
                  13, "middle", MUTED))
    s += draw_wires(segs)
    s += draw_pads(pads)
    s += draw_tags(segs)
    s += pad_labels(pads)
    s += legend(segs)
    s.append("</svg>")
    return "\n".join(s) + "\n"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as fh:
        fh.write(render())
    print(f"wrote {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
