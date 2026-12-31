#!/usr/bin/env python3
"""
Validate VL53L0XDesign4.kicad_pcb without needing KiCad installed.

This parses the finished file from scratch rather than reusing the
generator's data structures - otherwise it would only be checking that the
generator agrees with itself.

Checks:
  1. the S-expression parses and the parens balance
  2. no tracks or zones on F.Cu, and no vias   (it is a single-sided board)
  3. every net is fully connected by copper
     - under P.PLACEMENT_ONLY this inverts: the board must carry NO copper
       interconnect at all, and open nets are expected rather than a fault
  4. no two different nets come closer than the clearance rule
  5. all copper clears the board outline
  6. every courtyard sits inside the outline, and courtyards do not overlap
  7. no two reference designators print on top of each other

Usage: python3 tools/check_board.py [VL53L0XDesign4.kicad_pcb]
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import params as P  # noqa: E402

TOL = 1e-6

# The ESP32 sits on 8.5 mm sockets, so its courtyard could legitimately cover
# low-profile parts underneath. Nothing sits there on this board.
UNDER_MODULE_OK = set()


# ---------------------------------------------------------------------------
# S-expression parser
# ---------------------------------------------------------------------------
def parse(text):
    i, nlen = 0, len(text)
    stack, cur = [], []
    while i < nlen:
        c = text[i]
        if c == "(":
            stack.append(cur)
            cur = []
            i += 1
        elif c == ")":
            if not stack:
                raise SyntaxError(f"unbalanced ')' at offset {i}")
            parent = stack.pop()
            parent.append(cur)
            cur = parent
            i += 1
        elif c == '"':
            j, buf = i + 1, []
            while j < nlen and text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            cur.append("".join(buf))
            i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < nlen and not text[j].isspace() and text[j] not in '()"':
                j += 1
            cur.append(text[i:j])
            i = j
    if stack:
        raise SyntaxError(f"{len(stack)} unclosed '(' at end of file")
    if len(cur) != 1:
        raise SyntaxError(f"expected one top-level form, got {len(cur)}")
    return cur[0]


def find(node, tag):
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]


def first(node, tag):
    got = find(node, tag)
    return got[0] if got else None


def num(v):
    return float(v)


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------
def rot_pt(px, py, deg):
    if deg % 360 == 0:
        return px, py
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return px * c + py * s, -px * s + py * c


def seg_seg_dist(a, b, c, d):
    """Minimum distance between segments ab and cd."""
    def dot(u, v):
        return u[0] * v[0] + u[1] * v[1]

    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    denom = r[0] * s[1] - r[1] * s[0]
    ac = (c[0] - a[0], c[1] - a[1])
    if abs(denom) > 1e-12:
        t = (ac[0] * s[1] - ac[1] * s[0]) / denom
        u = (ac[0] * r[1] - ac[1] * r[0]) / denom
        if 0 <= t <= 1 and 0 <= u <= 1:
            return 0.0
    return min(seg_pt_dist(a, b, c), seg_pt_dist(a, b, d),
               seg_pt_dist(c, d, a), seg_pt_dist(c, d, b))


def seg_pt_dist(a, b, p):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx == 0 and dy == 0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def seg_box_dist(a, b, box):
    """Distance from segment ab to an axis-aligned box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    edges = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
             ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for p in (a, b):
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            return 0.0
    return min(seg_seg_dist(a, b, e[0], e[1]) for e in edges)


def box_box_dist(p, q):
    dx = max(p[0] - q[2], q[0] - p[2], 0.0)
    dy = max(p[1] - q[3], q[1] - p[3], 0.0)
    return math.hypot(dx, dy)


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
class Pad:
    __slots__ = ("ref", "number", "net", "x", "y", "w", "h", "circle")

    def box(self):
        return (self.x - self.w / 2, self.y - self.h / 2,
                self.x + self.w / 2, self.y + self.h / 2)

    def dist_to_seg(self, a, b):
        if self.circle:
            return seg_pt_dist(a, b, (self.x, self.y)) - self.w / 2
        return seg_box_dist(a, b, self.box())

    def dist_to_pad(self, o):
        if self.circle and o.circle:
            return (math.hypot(self.x - o.x, self.y - o.y)
                    - self.w / 2 - o.w / 2)
        return box_box_dist(self.box(), o.box())


def load(path):
    with open(path) as fh:
        root = parse(fh.read())
    if root[0] != "kicad_pcb":
        raise SyntaxError("not a kicad_pcb file")

    pads, tracks, courtyards, edges = [], [], {}, []

    refmarks = []
    for fp in find(root, "footprint"):
        at = first(fp, "at")
        cx, cy = num(at[1]), num(at[2])
        rot = num(at[3]) if len(at) > 3 else 0.0
        ref = "?"
        for t in find(fp, "fp_text"):
            if len(t) > 1 and t[1] == "reference":
                ref = t[2]
                if first(t, "layer")[1] == "F.SilkS":
                    tat = first(t, "at")
                    dx, dy = rot_pt(num(tat[1]), num(tat[2]), rot)
                    refmarks.append((ref, cx + dx, cy + dy))
        cbox = None
        for ln in find(fp, "fp_line"):
            if first(ln, "layer")[1] != "F.CrtYd":
                continue
            for tag in ("start", "end"):
                node = first(ln, tag)
                px, py = rot_pt(num(node[1]), num(node[2]), rot)
                x, y = cx + px, cy + py
                cbox = (min(cbox[0], x), min(cbox[1], y),
                        max(cbox[2], x), max(cbox[3], y)) if cbox else \
                    (x, y, x, y)
        if cbox:
            courtyards[ref] = cbox

        for pnode in find(fp, "pad"):
            p = Pad()
            p.ref, p.number = ref, pnode[1]
            p.circle = pnode[3] == "circle"
            pat = first(pnode, "at")
            px, py = rot_pt(num(pat[1]), num(pat[2]), rot)
            p.x, p.y = cx + px, cy + py
            size = first(pnode, "size")
            w, h = num(size[1]), num(size[2])
            if rot % 180:
                w, h = h, w
            p.w, p.h = w, h
            netnode = first(pnode, "net")
            p.net = netnode[2] if netnode else None
            pads.append(p)

    for seg in find(root, "segment"):
        s, e = first(seg, "start"), first(seg, "end")
        tracks.append({
            "a": (num(s[1]), num(s[2])), "b": (num(e[1]), num(e[2])),
            "w": num(first(seg, "width")[1]),
            "layer": first(seg, "layer")[1],
            "net": first(seg, "net")[1],
        })

    for ln in find(root, "gr_line"):
        if first(ln, "layer")[1] == "Edge.Cuts":
            s, e = first(ln, "start"), first(ln, "end")
            edges.append(((num(s[1]), num(s[2])), (num(e[1]), num(e[2]))))

    net_names = {c[1]: c[2] for c in find(root, "net")}
    for t in tracks:
        t["net"] = net_names.get(t["net"], t["net"])

    zones = [first(z, "layer")[1] for z in find(root, "zone")]
    vias = find(root, "via")
    return pads, tracks, courtyards, edges, zones, vias, refmarks


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def check(path):
    fails, warns = [], []
    pads, tracks, courtyards, edges, zones, vias, refmarks = load(path)
    print(f"parsed {os.path.basename(path)}: {len(pads)} pads, "
          f"{len(tracks)} segments, {len(courtyards)} courtyards")

    # 2. single-sided
    for t in tracks:
        if t["layer"] != P.COPPER_LAYER:
            fails.append(f"track on {t['layer']} at {t['a']} "
                         f"- board is single-sided ({P.COPPER_LAYER} only)")
    for z in zones:
        if z != P.COPPER_LAYER:
            fails.append(f"zone on {z} - board is single-sided")
    if vias:
        fails.append(f"{len(vias)} via(s) on a single-sided board")

    # 3. connectivity, or its deliberate absence. A placement-only board is
    # the parts and the holes; the interconnect is somebody else's step, so
    # copper joining pads is the failure here and an open net is not.
    netted = {}
    for p in pads:
        if p.net:
            netted.setdefault(p.net, []).append(p)
    if P.PLACEMENT_ONLY:
        if tracks:
            fails.append(f"{len(tracks)} track segment(s) on a placement-only "
                         f"board (params.PLACEMENT_ONLY is set)")
        if zones:
            fails.append(f"{len(zones)} copper zone(s) on a placement-only "
                         f"board (params.PLACEMENT_ONLY is set)")
        warns.append(f"placement only: {len(netted)} net(s) left open by "
                     f"design, connectivity not checked")
    for net, plist in ([] if P.PLACEMENT_ONLY else sorted(netted.items())):
        segs = [t for t in tracks if t["net"] == net]
        nodes = list(range(len(plist) + len(segs)))
        parent = list(nodes)

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        def union(i, j):
            ri, rj = root(i), root(j)
            if ri != rj:
                parent[ri] = rj

        for si, s in enumerate(segs):
            idx = len(plist) + si
            for pi, p in enumerate(plist):
                if p.dist_to_seg(s["a"], s["b"]) <= s["w"] / 2 + TOL:
                    union(idx, pi)
            for sj in range(si + 1, len(segs)):
                o = segs[sj]
                if seg_seg_dist(s["a"], s["b"], o["a"], o["b"]) \
                        <= (s["w"] + o["w"]) / 2 + TOL:
                    union(idx, len(plist) + sj)
        # dual-position holes share a pad number and are the same physical net
        for i, a in enumerate(plist):
            for j in range(i + 1, len(plist)):
                b = plist[j]
                if a.ref == b.ref and a.number == b.number:
                    if a.dist_to_pad(b) <= TOL:
                        union(i, j)

        groups = {root(i) for i in range(len(plist))}
        if len(groups) > 1:
            stranded = []
            main = max(groups, key=lambda g: sum(
                1 for i in range(len(plist)) if root(i) == g))
            for i, p in enumerate(plist):
                if root(i) != main:
                    stranded.append(f"{p.ref}.{p.number}")
            fails.append(f"net {net}: not fully connected; stranded "
                         f"{', '.join(sorted(set(stranded)))}")

    # 4. clearance
    def same(a, b):
        return a is not None and a == b

    for i, t in enumerate(tracks):
        for j in range(i + 1, len(tracks)):
            o = tracks[j]
            if same(t["net"], o["net"]):
                continue
            d = seg_seg_dist(t["a"], t["b"], o["a"], o["b"]) \
                - (t["w"] + o["w"]) / 2
            if d < P.CLEARANCE - TOL:
                fails.append(f"clearance {d:.3f} mm between nets "
                             f"{t['net']!r} and {o['net']!r} near {t['a']}")
    for t in tracks:
        for p in pads:
            if same(t["net"], p.net):
                continue
            d = p.dist_to_seg(t["a"], t["b"]) - t["w"] / 2
            if d < P.CLEARANCE - TOL:
                fails.append(f"clearance {d:.3f} mm: net {t['net']!r} track "
                             f"vs pad {p.ref}.{p.number} ({p.net!r})")
    for i, a in enumerate(pads):
        for j in range(i + 1, len(pads)):
            b = pads[j]
            if same(a.net, b.net) or (a.ref == b.ref and a.number == b.number):
                continue
            d = a.dist_to_pad(b)
            if d < P.CLEARANCE - TOL:
                fails.append(f"clearance {d:.3f} mm: pad {a.ref}.{a.number} "
                             f"vs {b.ref}.{b.number}")

    # 5. copper inside the outline
    xs = [p for e in edges for p in (e[0][0], e[1][0])]
    ys = [p for e in edges for p in (e[0][1], e[1][1])]
    if not xs:
        fails.append("no Edge.Cuts outline found")
    else:
        bx = (min(xs), min(ys), max(xs), max(ys))
        for t in tracks:
            for pt in (t["a"], t["b"]):
                m = min(pt[0] - bx[0], pt[1] - bx[1],
                        bx[2] - pt[0], bx[3] - pt[1]) - t["w"] / 2
                if m < P.EDGE_CLEARANCE - TOL:
                    fails.append(f"net {t['net']!r} is {m:.3f} mm from the "
                                 f"board edge at {pt}")
        for p in pads:
            m = min(p.x - p.w / 2 - bx[0], p.y - p.h / 2 - bx[1],
                    bx[2] - p.x - p.w / 2, bx[3] - p.y - p.h / 2)
            if m < 0:
                fails.append(f"pad {p.ref}.{p.number} is outside the outline")

        # 6. courtyards
        for ref, c in sorted(courtyards.items()):
            if (c[0] < bx[0] or c[1] < bx[1]
                    or c[2] > bx[2] or c[3] > bx[3]):
                fails.append(f"courtyard of {ref} extends past the outline")
        # A pad sitting inside another part's courtyard means you cannot
        # physically get at it - a screw under a taped-down module, say.
        # Comparing courtyards to each other does not catch this; KiCad's
        # own DRC does, and it found two real ones here.
        for ref, c in sorted(courtyards.items()):
            for p in pads:
                if p.ref == ref:
                    continue
                if box_box_dist(p.box(), c) > 0:
                    continue
                if ((ref, p.ref) in UNDER_MODULE_OK
                        or (p.ref, ref) in UNDER_MODULE_OK):
                    continue
                fails.append(f"pad {p.ref}.{p.number or '(mech)'} is inside "
                             f"the courtyard of {ref}")

        items = sorted(courtyards.items())
        for i, (ra, ca) in enumerate(items):
            for rb, cb in items[i + 1:]:
                if box_box_dist(ca, cb) > 0:
                    continue
                pair = ((ra, rb) if (ra, rb) in UNDER_MODULE_OK
                        else (rb, ra) if (rb, ra) in UNDER_MODULE_OK else None)
                if pair:
                    warns.append(f"{pair[1]} sits under {pair[0]} (raised on "
                                 f"sockets) - keep it below 8.5 mm tall")
                else:
                    fails.append(f"courtyards of {ra} and {rb} overlap")

    # 7. reference designators that print on top of each other.
    #
    # Rotating U1 to 90 degrees for Design 2 swung its reference 30 mm to the
    # left, onto U2's, 0.50 mm away - two designators in the same spot, so
    # neither is readable and you cannot tell which part is which. Nothing else
    # caught it: courtyards do not model text, and KiCad reports silkscreen
    # overlap as a warning, which --severity-error discards. REF_MIN_GAP is not
    # a manufacturing rule, just "far enough apart to read".
    REF_MIN_GAP = 4.0
    for i, (ra, ax, ay) in enumerate(refmarks):
        for rb, bx, by in refmarks[i + 1:]:
            d = math.hypot(ax - bx, ay - by)
            if d < REF_MIN_GAP:
                fails.append(f"reference designators {ra} and {rb} are "
                             f"{d:.2f} mm apart at ({ax:.2f}, {ay:.2f}) - "
                             f"they will print on top of each other")

    return fails, warns


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..",
        "VL53L0XDesign4.kicad_pcb")
    try:
        fails, warns = check(path)
    except SyntaxError as exc:
        print(f"FAIL: {exc}")
        return 1
    for w in warns:
        print(f"  note: {w}")
    if fails:
        print(f"\n{len(fails)} problem(s):")
        for f in fails:
            print(f"  FAIL {f}")
        return 1
    if P.PLACEMENT_ONLY:
        print("\nOK: placement only - no interconnect, clearances met, "
              "every part inside the outline")
    else:
        print("\nOK: single-sided, fully connected, clearances met")
    return 0


if __name__ == "__main__":
    sys.exit(main())
