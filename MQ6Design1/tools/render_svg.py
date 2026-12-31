#!/usr/bin/env python3
"""
Render MQ6Design1.kicad_pcb to board.svg so the layout can be eyeballed
without KiCad. Bottom-layer copper is drawn as seen from the top (i.e. as
X-ray), which is how you want to look at a single-sided board while checking
that parts and traces line up.

Usage: python3 tools/render_svg.py [out.svg]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import params as P                       # noqa: E402
from check_board import load, parse, find, first, num, rot_pt  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PCB = os.path.join(ROOT, "MQ6Design1.kicad_pcb")
SCALE = 6
PAD_M = 14

NET_COLOR = {
    "GND": "#4a5568", "+5V": "#dd6b20",
    "MQ_AO": "#d53f8c",       # module output, up to 5 V
    "MQ_ADC": "#3182ce",      # divider midpoint, AO / 2, to GPIO33
}


def _text_style(node):
    """(absolute angle, justify) of an fp_text / gr_text node.

    fplib writes a footprint text's angle already including the footprint
    rotation, which is how KiCad reads it, so the angle here is absolute.
    """
    at = first(node, "at")
    angle = num(at[3]) if len(at) > 3 else 0.0
    just = first(first(node, "effects"), "justify")
    return angle, (just[1] if just else None)


def silk_geometry(path):
    """Footprint silkscreen lines and texts, transformed to board space."""
    root = parse(open(path).read())
    lines, texts = [], []
    for fp in find(root, "footprint"):
        at = first(fp, "at")
        cx, cy = num(at[1]), num(at[2])
        rot = num(at[3]) if len(at) > 3 else 0.0
        for ln in find(fp, "fp_line"):
            layer = first(ln, "layer")[1]
            if layer != "F.SilkS":
                continue
            s, e = first(ln, "start"), first(ln, "end")
            ax, ay = rot_pt(num(s[1]), num(s[2]), rot)
            bx, by = rot_pt(num(e[1]), num(e[2]), rot)
            lines.append((cx + ax, cy + ay, cx + bx, cy + by))
        for t in find(fp, "fp_text"):
            if first(t, "layer")[1] != "F.SilkS":
                continue
            tat = first(t, "at")
            tx, ty = rot_pt(num(tat[1]), num(tat[2]), rot)
            size = num(first(first(first(t, "effects"), "font"), "size")[1])
            texts.append((cx + tx, cy + ty, size, t[2]) + _text_style(t))
    for t in find(root, "gr_text"):
        tat = first(t, "at")
        size = num(first(first(first(t, "effects"), "font"), "size")[1])
        texts.append((num(tat[1]), num(tat[2]), size, t[1])
                     + _text_style(t))
    return lines, texts


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT,
                                                             "board.svg")
    pads, tracks, courtyards, _edges, _z, _v, _r = load(PCB)
    silk, texts = silk_geometry(PCB)

    # Square canvas: `make jpeg` rasterises with Quick Look, which renders an
    # SVG at the requested width and crops it square, cutting the bottom off
    # a portrait board. Centre the board on a square instead.
    W = H = max(P.BOARD_W, P.BOARD_H) * SCALE + 2 * PAD_M
    OX = (W - P.BOARD_W * SCALE) / 2
    OY = (H - P.BOARD_H * SCALE) / 2

    def X(v):
        return v * SCALE + OX

    def Y(v):
        return v * SCALE + OY

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" '
         f'height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">',
         f'<rect width="{W:.0f}" height="{H:.0f}" fill="#fbfbf7"/>',
         f'<rect x="{OX:.1f}" y="{OY:.1f}" width="{P.BOARD_W * SCALE:.1f}" '
         f'height="{P.BOARD_H * SCALE:.1f}" fill="#f2efe4" '
         f'stroke="#1a202c" stroke-width="2"/>']

    for ref, c in sorted(courtyards.items()):
        s.append(f'<rect x="{X(c[0]):.1f}" y="{Y(c[1]):.1f}" '
                 f'width="{(c[2] - c[0]) * SCALE:.1f}" '
                 f'height="{(c[3] - c[1]) * SCALE:.1f}" fill="#ffffff" '
                 f'fill-opacity="0.55" stroke="#b7791f" '
                 f'stroke-dasharray="4 3" stroke-width="1"/>')

    for x0, y0, x1, y1 in silk:
        s.append(f'<line x1="{X(x0):.1f}" y1="{Y(y0):.1f}" '
                 f'x2="{X(x1):.1f}" y2="{Y(y1):.1f}" stroke="#8a8578" '
                 f'stroke-width="1"/>')

    for t in tracks:
        col = NET_COLOR.get(t["net"], "#c53030")
        s.append(f'<line x1="{X(t["a"][0]):.1f}" y1="{Y(t["a"][1]):.1f}" '
                 f'x2="{X(t["b"][0]):.1f}" y2="{Y(t["b"][1]):.1f}" '
                 f'stroke="{col}" stroke-width="{t["w"] * SCALE:.1f}" '
                 f'stroke-linecap="round" stroke-opacity="0.85"/>')

    for p in pads:
        col = NET_COLOR.get(p.net, "#2d3748" if p.net else "#a0aec0")
        if p.circle:
            s.append(f'<circle cx="{X(p.x):.1f}" cy="{Y(p.y):.1f}" '
                     f'r="{p.w / 2 * SCALE:.1f}" fill="{col}"/>')
        else:
            s.append(f'<rect x="{X(p.x - p.w / 2):.1f}" '
                     f'y="{Y(p.y - p.h / 2):.1f}" '
                     f'width="{p.w * SCALE:.1f}" height="{p.h * SCALE:.1f}" '
                     f'rx="{min(p.w, p.h) / 3 * SCALE:.1f}" fill="{col}"/>')

    anchors = {"left": "start", "right": "end"}
    for x, y, size, text, angle, just in texts:
        fs = max(size * SCALE * 0.9, 5.0)
        esc = (text.replace("&", "&amp;").replace("<", "&lt;")
               .replace(">", "&gt;"))
        # KiCad angles are CCW on screen; SVG rotate() is CW.
        rot = (f' transform="rotate({-angle:g} {X(x):.1f} {Y(y):.1f})"'
               if angle % 360 else "")
        s.append(f'<text x="{X(x):.1f}" y="{Y(y) + fs * 0.35:.1f}" '
                 f'font-family="Menlo,monospace" font-size="{fs:.1f}" '
                 f'fill="#3f3a2f" text-anchor="{anchors.get(just, "middle")}"'
                 f'{rot}>{esc}</text>')

    s.append("</svg>")
    with open(out, "w") as fh:
        fh.write("\n".join(s))
    print(f"wrote {os.path.relpath(out)}  ({P.BOARD_W} x {P.BOARD_H} mm)")


if __name__ == "__main__":
    main()
