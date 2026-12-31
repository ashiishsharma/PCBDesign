#!/usr/bin/env python3
"""Tests for check_stl.py.  Run: python3 tools/test_check_stl.py

Each test writes a tiny STL into a temporary directory and runs the checker
on it, the same way the Makefile does.
"""
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_stl.py")

# A 10 x 20 x 30 cube, 12 triangles, every one wound counter-clockwise seen
# from outside (right-hand rule gives an outward normal).
V = [(0, 0, 0), (10, 0, 0), (10, 20, 0), (0, 20, 0),
     (0, 0, 30), (10, 0, 30), (10, 20, 30), (0, 20, 30)]
CUBE = [
    (0, 2, 1), (0, 3, 2),      # bottom, z = 0, normal -z
    (4, 5, 6), (4, 6, 7),      # top, z = 30, normal +z
    (0, 1, 5), (0, 5, 4),      # front, y = 0, normal -y
    (3, 7, 6), (3, 6, 2),      # back, y = 20, normal +y
    (0, 4, 7), (0, 7, 3),      # left, x = 0, normal -x
    (1, 2, 6), (1, 6, 5),      # right, x = 10, normal +x
]


def ascii_stl(tris):
    out = ["solid t"]
    for a, b, c in tris:
        out.append(" facet normal 0 0 0\n  outer loop")
        for i in (a, b, c):
            out.append("   vertex %g %g %g" % V[i])
        out.append("  endloop\n endfacet")
    out.append("endsolid t")
    return "\n".join(out) + "\n"


def binary_stl(tris):
    data = b"\0" * 80 + struct.pack("<I", len(tris))
    for a, b, c in tris:
        data += struct.pack("<3f", 0, 0, 0)
        for i in (a, b, c):
            data += struct.pack("<3f", *V[i])
        data += b"\0\0"
    return data


class CheckStl(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        path = os.path.join(self.tmp.name, name)
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(path, mode) as f:
            f.write(content)
        return path

    def run_checker(self, *args):
        return subprocess.run([sys.executable, CHECKER, *args],
                              capture_output=True, text=True)

    def test_closed_ascii_cube_passes(self):
        r = self.run_checker(self.write("c.stl", ascii_stl(CUBE)))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)
        self.assertIn("12 triangles", r.stdout)

    def test_closed_binary_cube_passes(self):
        r = self.run_checker(self.write("c.stl", binary_stl(CUBE)))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_triangle_fails_as_open(self):
        r = self.run_checker(self.write("c.stl", ascii_stl(CUBE[:-1])))
        self.assertEqual(r.returncode, 1)
        self.assertIn("open edge", r.stdout)

    def test_flipped_triangle_fails(self):
        a, b, c = CUBE[0]
        tris = [(a, c, b)] + CUBE[1:]
        r = self.run_checker(self.write("c.stl", ascii_stl(tris)))
        self.assertEqual(r.returncode, 1)
        self.assertIn("winding", r.stdout)

    def test_degenerate_triangle_fails(self):
        r = self.run_checker(self.write("c.stl", ascii_stl(CUBE + [(0, 0, 1)])))
        self.assertEqual(r.returncode, 1)
        self.assertIn("degenerate", r.stdout)

    def test_empty_file_fails(self):
        r = self.run_checker(self.write("c.stl", "solid t\nendsolid t\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("no triangles", r.stdout)

    def test_size_matches(self):
        r = self.run_checker(self.write("c.stl", ascii_stl(CUBE)),
                             "--size", "10", "20", "30")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_size_mismatch_fails(self):
        r = self.run_checker(self.write("c.stl", ascii_stl(CUBE)),
                             "--size", "10", "20", "31")
        self.assertEqual(r.returncode, 1)
        self.assertIn("size", r.stdout)

    # --expect-empty STL LOG: the clash render.  OpenSCAD writes no file and
    # exits 1 with this message when an intersection is empty.
    EMPTY_MSG = "ERROR: Current top level object is empty.\n"

    def test_expect_empty_passes_on_empty_render(self):
        log = self.write("clash.log", self.EMPTY_MSG)
        stl = os.path.join(self.tmp.name, "clash.stl")    # never written
        r = self.run_checker("--expect-empty", stl, log)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_expect_empty_fails_when_geometry_exists(self):
        log = self.write("clash.log", "")
        stl = self.write("clash.stl", ascii_stl(CUBE))
        r = self.run_checker("--expect-empty", stl, log)
        self.assertEqual(r.returncode, 1)
        self.assertIn("clash", r.stdout)
        self.assertIn("10.00 x 20.00 x 30.00", r.stdout)

    def test_expect_empty_fails_on_other_openscad_error(self):
        # A syntax error also leaves no file: that must not pass as "empty".
        log = self.write("clash.log", "ERROR: Parser error in file box.scad\n")
        stl = os.path.join(self.tmp.name, "clash.stl")
        r = self.run_checker("--expect-empty", stl, log)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Parser error", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=1)
