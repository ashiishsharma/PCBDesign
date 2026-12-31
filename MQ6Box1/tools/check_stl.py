#!/usr/bin/env python3
"""Independent checks on an exported STL.  Stdlib only; shares no code with
box.scad, so a mistake in the generator cannot hide itself here.

    check_stl.py PART.stl [--size X Y Z] [--tol T]
        The mesh must be printable: at least one triangle, no degenerate
        triangles, and closed -- every edge shared by exactly two triangles
        that run it in opposite directions (consistent outward winding).
        With --size, the bounding box must match X x Y x Z within T mm.

    check_stl.py --expect-empty CLASH.stl CLASH.log
        The clash render (printed parts intersected with the modules, plugs
        and sensor cone) must be empty.  OpenSCAD writes no file for an empty
        result and says so in its log; any other error is a failure, so a
        typo in box.scad cannot pass as "no clash".

Exit status 0 = OK, 1 = failed.
"""
import argparse
import os
import struct
import sys

EMPTY_MSG = "Current top level object is empty"


def read_stl(path):
    """Return a list of triangles, each a tuple of three (x, y, z) tuples."""
    with open(path, "rb") as f:
        data = f.read()
    # Binary STL: 80-byte header, uint32 count, 50 bytes per triangle.  Some
    # exporters start the binary header with "solid" too, so an ASCII file
    # is one that also has the "facet" keyword near the start.
    if len(data) >= 84:
        (n,) = struct.unpack_from("<I", data, 80)
        looks_ascii = data.lstrip().startswith(b"solid") and \
            b"facet" in data[:300]
        if len(data) == 84 + 50 * n and not looks_ascii:
            tris = []
            for i in range(n):
                vals = struct.unpack_from("<12f", data, 84 + 50 * i)
                tris.append((tuple(vals[3:6]), tuple(vals[6:9]),
                             tuple(vals[9:12])))
            return tris
    tris, loop = [], []
    for line in data.decode("ascii", "replace").splitlines():
        words = line.split()
        if words and words[0] == "vertex":
            loop.append(tuple(float(w) for w in words[1:4]))
            if len(loop) == 3:
                tris.append(tuple(loop))
                loop = []
    return tris


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def bbox(tris):
    pts = [p for t in tris for p in t]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return lo, hi


def check_mesh(tris):
    """Return a list of problem strings; empty means the mesh is closed."""
    problems = []
    if not tris:
        return ["no triangles"]

    degenerate = 0
    for a, b, c in tris:
        n = cross(sub(b, a), sub(c, a))
        if a == b or b == c or a == c or \
                (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** 0.5 < 1e-9:
            degenerate += 1
    if degenerate:
        problems.append("%d degenerate triangle(s)" % degenerate)

    # Count directed edges.  A closed, consistently wound mesh uses each
    # directed edge once and its reverse once.
    directed = {}
    for a, b, c in tris:
        for e in ((a, b), (b, c), (c, a)):
            directed[e] = directed.get(e, 0) + 1
    open_edges = winding = 0
    seen = set()
    for (p, q), n in directed.items():
        key = (p, q) if p < q else (q, p)
        if key in seen:
            continue
        seen.add(key)
        fwd, rev = directed.get((p, q), 0), directed.get((q, p), 0)
        if fwd + rev == 1:
            open_edges += 1
        elif fwd != rev:
            winding += 1
    if open_edges:
        problems.append("%d open edge(s) - the mesh is not closed" % open_edges)
    if winding:
        problems.append("%d edge(s) with inconsistent winding" % winding)
    return problems


def volume(tris):
    v = 0.0
    for a, b, c in tris:
        n = cross(b, c)
        v += a[0] * n[0] + a[1] * n[1] + a[2] * n[2]
    return v / 6.0


def fmt_size(lo, hi):
    return "%.2f x %.2f x %.2f" % tuple(hi[i] - lo[i] for i in range(3))


def expect_empty(stl, log):
    name = os.path.basename(stl)
    text = open(log).read() if os.path.exists(log) else ""
    if os.path.exists(stl):
        tris = read_stl(stl)
        if tris:
            lo, hi = bbox(tris)
            print("FAIL %s: clash - %s mm of overlap, x %.2f..%.2f, "
                  "y %.2f..%.2f, z %.2f..%.2f"
                  % (name, fmt_size(lo, hi), lo[0], hi[0], lo[1], hi[1],
                     lo[2], hi[2]))
            return 1
    if EMPTY_MSG in text:
        print("OK %s: no clash" % name)
        return 0
    errors = [l for l in text.splitlines() if "ERROR" in l] or \
        ["no STL and no 'empty' message in %s" % log]
    print("FAIL %s: %s" % (name, "; ".join(errors)))
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl")
    ap.add_argument("log", nargs="?")
    ap.add_argument("--expect-empty", action="store_true")
    ap.add_argument("--size", nargs=3, type=float)
    ap.add_argument("--tol", type=float, default=0.01)
    args = ap.parse_args()

    if args.expect_empty:
        return expect_empty(args.stl, args.log or "")

    name = os.path.basename(args.stl)
    tris = read_stl(args.stl)
    problems = check_mesh(tris)
    if tris:
        lo, hi = bbox(tris)
        if args.size:
            got = [hi[i] - lo[i] for i in range(3)]
            if any(abs(got[i] - args.size[i]) > args.tol for i in range(3)):
                problems.append("size %s, expected %.2f x %.2f x %.2f"
                                % (fmt_size(lo, hi), *args.size))
        if not problems and volume(tris) <= 0:
            problems.append("negative volume - the mesh is inside out")
    if problems:
        print("FAIL %s: %s" % (name, "; ".join(problems)))
        return 1
    print("OK %s: %d triangles, %s mm, %.1f cm3"
          % (name, len(tris), fmt_size(lo, hi), volume(tris) / 1000))
    return 0


if __name__ == "__main__":
    sys.exit(main())
