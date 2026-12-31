"""
Minimal KiCad S-expression writer plus a footprint model.

Small on purpose: it emits only the node types this board needs. The same
Footprint objects are written out as standalone .kicad_mod files by
gen_footprints.py and embedded into the .kicad_pcb by gen_board.py, so the
library and the board can never drift apart.
"""

import math

KICAD_VERSION = 20221018      # read by KiCad 7, 8 and 9
GENERATOR = "powerpack_gen"


def q(s):
    """Quote a string for a KiCad S-expression."""
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def n(v):
    """Format a number the way KiCad does: no trailing zeros, no exponent."""
    if isinstance(v, int):
        return str(v)
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def rotate(px, py, deg):
    """
    KiCad's footprint transform. A footprint rotated by +90 turns
    counter-clockwise on screen, and screen-y points down, so a pad at local
    (1, 0) lands at (cx, cy - 1).
    """
    if deg % 360 == 0:
        return px, py
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return px * c + py * s, -px * s + py * c


class Pad:
    def __init__(self, number, at, shape="circle", size=None, drill=None,
                 pad_type="thru_hole", layers=None, net=None, label=None):
        self.number = number
        self.at = at                    # local (x, y)
        self.shape = shape              # circle | rect | oval
        self.size = size or (1.5, 1.5)
        self.drill = drill              # float, or (w, h) for a slot
        self.pad_type = pad_type        # thru_hole | np_thru_hole
        self.layers = layers or ["*.Cu", "*.Mask"]
        self.net = net                  # net NAME; resolved to an index later
        self.label = label              # silkscreen text, informational only

    def sexpr(self, indent, rot=0, net_index=None, net_name=None):
        p = " " * indent
        if isinstance(self.drill, tuple):
            drill = f"(drill oval {n(self.drill[0])} {n(self.drill[1])})"
        elif self.drill is not None:
            drill = f"(drill {n(self.drill)})"
        else:
            drill = ""
        at = f"(at {n(self.at[0])} {n(self.at[1])}"
        at += f" {n(rot)})" if rot % 360 else ")"
        layers = "(layers " + " ".join(q(l) for l in self.layers) + ")"
        net = ""
        if net_index is not None and net_name:
            net = f" (net {net_index} {q(net_name)})"
        return (f"{p}(pad {q(self.number)} {self.pad_type} {self.shape} {at} "
                f"(size {n(self.size[0])} {n(self.size[1])}) {drill} "
                f"{layers}{net})")


class Line:
    def __init__(self, start, end, layer="F.SilkS", width=0.15):
        self.start, self.end, self.layer, self.width = start, end, layer, width

    def sexpr(self, indent):
        p = " " * indent
        return (f"{p}(fp_line (start {n(self.start[0])} {n(self.start[1])}) "
                f"(end {n(self.end[0])} {n(self.end[1])}) "
                f"(stroke (width {n(self.width)}) (type solid)) "
                f"(layer {q(self.layer)}))")


class Text:
    def __init__(self, text, at, layer="F.SilkS", size=0.7, thickness=0.12,
                 justify=None, kind="user"):
        self.text, self.at, self.layer = text, at, layer
        self.size, self.thickness, self.justify, self.kind = (
            size, thickness, justify, kind)

    def sexpr(self, indent, rot=0):
        """
        `rot` is the footprint's rotation. KiCad rotates a footprint text's
        POSITION by it but takes the angle as written, so the angle has to
        carry the rotation too or the text stays horizontal while everything
        around it turns. That is what put M1's three body texts on top of each
        other, and one of them off the board edge, when M1 went to 90 degrees.
        Both are CCW-positive on screen, so the angles simply add.
        """
        p = " " * indent
        just = f" (justify {self.justify})" if self.justify else ""
        angle = (self.at[2] if len(self.at) > 2 else 0) + rot
        return (f"{p}(fp_text {self.kind} {q(self.text)} "
                f"(at {n(self.at[0])} {n(self.at[1])} {n(angle)}) "
                f"(layer {q(self.layer)}) (effects (font "
                f"(size {n(self.size)} {n(self.size)}) "
                f"(thickness {n(self.thickness)})){just}))")


def rect(x0, y0, x1, y1, layer="F.SilkS", width=0.15):
    return [
        Line((x0, y0), (x1, y0), layer, width),
        Line((x1, y0), (x1, y1), layer, width),
        Line((x1, y1), (x0, y1), layer, width),
        Line((x0, y1), (x0, y0), layer, width),
    ]


class Footprint:
    def __init__(self, name, descr="", tags="", ref_offset=(0, -2),
                 ref_layer="F.SilkS"):
        self.name = name
        self.descr = descr
        self.tags = tags
        self.ref_offset = ref_offset
        # F.Fab for parts whose designator is noise on the silkscreen, such
        # as mounting holes, whose corner positions push it off the board.
        self.ref_layer = ref_layer
        self.pads = []
        self.graphics = []

    def add(self, *items):
        for it in items:
            (self.pads if isinstance(it, Pad) else self.graphics).append(it)
        return self

    def pad(self, number):
        """First pad with this number (dual-position pads share a number)."""
        for pd in self.pads:
            if pd.number == number:
                return pd
        raise KeyError(f"{self.name}: no pad {number!r}")

    def pads_named(self, number):
        return [pd for pd in self.pads if pd.number == number]

    def abs_pos(self, pad, placement):
        cx, cy, rot = placement
        dx, dy = rotate(pad.at[0], pad.at[1], rot)
        return (cx + dx, cy + dy)

    # -- emit -------------------------------------------------------------
    def _body(self, indent, rot=0, nets=None, netmap=None):
        out = []
        for pd in self.pads:
            idx = name = None
            if nets is not None and netmap is not None:
                name = netmap.get(pd.number)
                idx = nets[name] if name else None
            out.append(pd.sexpr(indent, rot, idx, name))
        for g in self.graphics:
            out.append(g.sexpr(indent, rot) if isinstance(g, Text)
                       else g.sexpr(indent))
        return out

    def to_kicad_mod(self):
        L = [f"(footprint {q(self.name)} (version {KICAD_VERSION}) "
             f"(generator {q(GENERATOR)})",
             f"  (layer {q('F.Cu')})",
             f"  (descr {q(self.descr)})",
             f"  (tags {q(self.tags)})",
             "  (attr through_hole)",
             Text("REF**", (self.ref_offset[0], self.ref_offset[1]),
                  self.ref_layer, 1.0, 0.15, kind="reference").sexpr(2),
             Text(self.name, (self.ref_offset[0], -self.ref_offset[1]),
                  "F.Fab", 1.0, 0.15, kind="value").sexpr(2)]
        L += self._body(2)
        L.append(")")
        return "\n".join(L) + "\n"

    def to_board(self, ref, value, placement, nets, netmap, uuid_seed):
        cx, cy, rot = placement
        at = f"(at {n(cx)} {n(cy)}" + (f" {n(rot)})" if rot % 360 else ")")
        L = [f"  (footprint {q('PowerPack:' + self.name)} "
             f"(layer {q('F.Cu')}) (tstamp {uuid_seed})",
             f"    {at}",
             f"    (descr {q(self.descr)})",
             f"    (tags {q(self.tags)})",
             "    (attr through_hole)",
             # No explicit angle: sexpr adds `rot`, so reference and value turn
             # with the footprint exactly as its graphics do.
             Text(ref, (self.ref_offset[0], self.ref_offset[1]),
                  self.ref_layer, 1.0, 0.15, kind="reference").sexpr(4, rot),
             Text(value, (self.ref_offset[0], -self.ref_offset[1]),
                  "F.Fab", 1.0, 0.15, kind="value").sexpr(4, rot)]
        L += self._body(4, rot, nets, netmap)
        L.append("  )")
        return "\n".join(L)
