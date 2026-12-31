#!/usr/bin/env python3
"""
Cross-check VL53L0XDesign4.kicad_sch against VL53L0XDesign4.kicad_pcb.

Both files come out of the same netmap table, so in principle they agree --
this verifies that the two emitters actually wrote what they were told, which
is the failure mode a shared source table does not protect against.

It resolves the schematic the way KiCad does: for each global label, find the
wire stub touching it, then the symbol pin at the wire's other end.

Usage: python3 tools/check_sch.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from check_board import parse, find, first, num, load  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EPS = 1e-6


def sch_netlist(path):
    root = parse(open(path).read())

    lib_pins = {}
    for lib in find(root, "lib_symbols"):
        for sym in find(lib, "symbol"):
            pins = []
            for sub in find(sym, "symbol"):
                for pn in find(sub, "pin"):
                    at = first(pn, "at")
                    pins.append((first(pn, "number")[1],
                                 num(at[1]), num(at[2])))
            # In a schematic's lib_symbols the parent is keyed by full
            # lib_id ("PowerPack:R"); in a .kicad_sym it is the bare name.
            if pins:
                lib_pins[sym[1].split(":")[-1]] = pins

    pin_at = {}          # (x, y) -> (ref, pad)
    for sym in find(root, "symbol"):
        lib_id = first(sym, "lib_id")
        if not lib_id:
            continue
        at = first(sym, "at")
        sx, sy = num(at[1]), num(at[2])
        rot = num(at[3]) if len(at) > 3 else 0.0
        if rot % 360:
            raise SystemExit(f"check_sch: symbol at {sx},{sy} is rotated; "
                             "this checker assumes rotation 0")
        ref = None
        for prop in find(sym, "property"):
            if prop[1] == "Reference":
                ref = prop[2]
        key = lib_id[1].split(":")[-1]
        for padnum, px, py in lib_pins.get(key, []):
            # symbol space is y-up, the sheet is y-down
            pin_at[(round(sx + px, 4), round(sy - py, 4))] = (ref, padnum)

    wires = []
    for w in find(root, "wire"):
        pts = find(first(w, "pts"), "xy")
        wires.append(((round(num(pts[0][1]), 4), round(num(pts[0][2]), 4)),
                      (round(num(pts[1][1]), 4), round(num(pts[1][2]), 4))))

    nets = {}
    orphan_labels = []
    for lab in find(root, "global_label"):
        name = lab[1]
        at = first(lab, "at")
        lp = (round(num(at[1]), 4), round(num(at[2]), 4))
        hit = None
        for a, b in wires:
            other = b if a == lp else a if b == lp else None
            if other is not None and other in pin_at:
                hit = pin_at[other]
                break
        if hit is None:
            orphan_labels.append((name, lp))
        else:
            nets.setdefault(hit, set()).add(name)
    return nets, orphan_labels


def main():
    sch = os.path.join(ROOT, "VL53L0XDesign4.kicad_sch")
    pcb = os.path.join(ROOT, "VL53L0XDesign4.kicad_pcb")
    nets, orphans = sch_netlist(sch)

    fails = []
    for name, at in orphans:
        fails.append(f"global label {name!r} at {at} reaches no pin")
    for key, names in sorted(nets.items()):
        if len(names) > 1:
            fails.append(f"{key[0]}.{key[1]} has {len(names)} labels: "
                         f"{sorted(names)}")

    sch_map = {k: next(iter(v)) for k, v in nets.items() if len(v) == 1}

    pads, _t, _c, _e, _z, _v, _r = load(pcb)
    pcb_map = {}
    for p in pads:
        if p.net:
            pcb_map[(p.ref, p.number)] = p.net

    for key in sorted(set(sch_map) | set(pcb_map)):
        s, b = sch_map.get(key), pcb_map.get(key)
        if s != b:
            fails.append(f"{key[0]}.{key[1]}: schematic={s!r} pcb={b!r}")

    print(f"schematic: {len(sch_map)} connected pins; "
          f"pcb: {len(pcb_map)} netted pads")
    if fails:
        print(f"\n{len(fails)} problem(s):")
        for f in fails:
            print(f"  FAIL {f}")
        return 1
    print("OK: schematic and PCB netlists are identical")
    return 0


if __name__ == "__main__":
    sys.exit(main())
