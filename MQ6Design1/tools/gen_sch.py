#!/usr/bin/env python3
"""
Emit lib/PowerPack.kicad_sym and MQ6Design1.kicad_sch.

The schematic is built from the SAME netmaps gen_board.py uses, so the
schematic and the PCB cannot drift apart. Connections are drawn as a labelled
stub on every pin rather than as routed wires: for a board that is mostly
module-to-module wiring, that reads better and is exactly as rigorous.

All pins are `passive`, which keeps ERC quiet about power inputs that have no
regulator symbol driving them - the devkit's own LDO makes 3V3, and +5V comes
from USB or J1.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import params as P              # noqa: E402
from fplib import n, q          # noqa: E402
from gen_board import COMPONENTS  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SHEET_UUID = "00000000-0000-4000-8000-0000000000ff"
GRID = 2.54

# symbol name -> (footprint, [(pad_number, pin_name, side)]), side: L or R
SYMBOLS = {}


def build_symbols():
    esp = []
    for i, name in enumerate(P.ESP_LEFT):
        esp.append((str(i + 1), name, "L"))
    for i, name in enumerate(P.ESP_RIGHT):
        esp.append((str(P.ESP_PINS_PER_ROW + 1 + i), name, "R"))
    SYMBOLS["ESP32_DevKit30"] = ("PowerPack:ESP32_DevKit30_DualRow", esp)

    SYMBOLS["MQ6_Module"] = ("PowerPack:MQ6_Module",
                             [(str(i + 1), nm, "L")
                              for i, nm in enumerate(P.MQ_PINS)])
    SYMBOLS["R"] = ("PowerPack:R_Axial_P10.16mm",
                    [("1", "~", "L"), ("2", "~", "R")])
    SYMBOLS["Conn_1x02"] = ("PowerPack:PinHeader_1x02_P2.54mm",
                            [("1", "+5V", "L"), ("2", "GND", "L")])


def pin_coords(pins):
    """Symbol-local pin positions. Symbol space is y-UP."""
    left = [p for p in pins if p[2] == "L"]
    right = [p for p in pins if p[2] == "R"]
    rows = max(len(left), len(right))
    half_h = max(rows * GRID / 2.0, 2 * GRID)
    half_w = 6 * GRID if len(pins) > 8 else 4 * GRID
    out = {}
    for side, lst in (("L", left), ("R", right)):
        top = (len(lst) - 1) * GRID / 2.0
        for i, (num, name, _s) in enumerate(lst):
            y = top - i * GRID
            x = -half_w - 2 * GRID if side == "L" else half_w + 2 * GRID
            out[num] = (x, y, side, name)
    return out, half_w, half_h


def symbol_def(name, indent, lib_prefix=""):
    """
    `lib_prefix` is set only for a schematic's lib_symbols block, where the
    parent symbol is keyed by its full lib_id ("PowerPack:R") while the unit
    sub-symbols keep the bare name ("R_0_1"). Omitting it makes KiCad fail to
    resolve the symbol, which silently drops every pin and dangles every
    label. A standalone .kicad_sym uses the bare name for the parent too.
    """
    fp, pins = SYMBOLS[name]
    coords, hw, hh = pin_coords(pins)
    p = " " * indent
    L = [f"{p}(symbol {q(lib_prefix + name)} (in_bom yes) (on_board yes)",
         f'{p}  (property "Reference" "U" (at 0 {n(hh + 2.54)} 0) '
         f"(effects (font (size 1.27 1.27))))",
         f'{p}  (property "Value" {q(name)} (at 0 {n(-hh - 2.54)} 0) '
         f"(effects (font (size 1.27 1.27))))",
         f'{p}  (property "Footprint" {q(fp)} (at 0 0 0) '
         f"(effects (font (size 1.27 1.27)) hide))",
         f'{p}  (property "Datasheet" "" (at 0 0 0) '
         f"(effects (font (size 1.27 1.27)) hide))",
         f"{p}  (symbol {q(name + '_0_1')}",
         f"{p}    (rectangle (start {n(-hw)} {n(hh)}) (end {n(hw)} {n(-hh)}) "
         f"(stroke (width 0.254) (type default)) (fill (type background)))",
         f"{p}  )",
         f"{p}  (symbol {q(name + '_1_1')}"]
    for num, _nm, _s in pins:
        x, y, side, nm = coords[num]
        angle = 0 if side == "L" else 180
        L.append(f"{p}    (pin passive line (at {n(x)} {n(y)} {angle}) "
                 f"(length {n(2 * GRID)})")
        L.append(f"{p}      (name {q(nm)} (effects (font (size 1.27 1.27))))")
        L.append(f"{p}      (number {q(num)} "
                 f"(effects (font (size 1.27 1.27))))")
        L.append(f"{p}    )")
    L += [f"{p}  )", f"{p})"]
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Sheet placement: (reference, symbol, sheet x, sheet y)
# ---------------------------------------------------------------------------
SHEET = {
    "U1": ("ESP32_DevKit30", 140.0, 140.0),
    "M1": ("MQ6_Module", 280.0, 110.0),
    "R1": ("R", 280.0, 150.0),
    "R2": ("R", 280.0, 175.0),
    "J1": ("Conn_1x02", 280.0, 205.0),
}

VALUES = {ref: value for ref, _k, value, _p, _m in COMPONENTS}
NETMAPS = {ref: netmap for ref, _k, _v, _p, netmap in COMPONENTS}


def uid(i):
    return f"{i:08x}-0000-4000-9000-000000000000"


def sheet_body(seq):
    L = []
    for ref, (symname, sx, sy) in sorted(SHEET.items()):
        fp, pins = SYMBOLS[symname]
        coords, hw, hh = pin_coords(pins)
        netmap = NETMAPS[ref]
        L.append(f"  (symbol (lib_id {q('PowerPack:' + symname)}) "
                 f"(at {n(sx)} {n(sy)} 0) (unit 1)")
        L.append(f"    (in_bom yes) (on_board yes) (dnp no)")
        L.append(f"    (uuid {q(uid(next(seq)))})")
        L.append(f'    (property "Reference" {q(ref)} '
                 f"(at {n(sx)} {n(sy - hh - 2.54)} 0) "
                 f"(effects (font (size 1.27 1.27))))")
        L.append(f'    (property "Value" {q(VALUES[ref])} '
                 f"(at {n(sx)} {n(sy + hh + 2.54)} 0) "
                 f"(effects (font (size 1.27 1.27))))")
        L.append(f'    (property "Footprint" {q(fp)} (at {n(sx)} {n(sy)} 0) '
                 f"(effects (font (size 1.27 1.27)) hide))")
        for num, _nm, _s in pins:
            L.append(f"    (pin {q(num)} (uuid {q(uid(next(seq)))}))")
        L.append(f"    (instances (project \"MQ6Design1\" "
                 f"(path \"/{SHEET_UUID}\" "
                 f"(reference {q(ref)}) (unit 1))))")
        L.append("  )")

        # stub + label on every connected pin
        for num, _nm, _s in pins:
            net = netmap.get(num)
            px, py, side, _ = coords[num]
            if not net:
                # Unused devkit GPIOs are deliberately unconnected: the
                # socket just leaves them free for hand-wiring. Say so
                # explicitly or ERC reports all 28 of them.
                L.append(f"  (no_connect (at {n(sx + px)} {n(sy - py)}) "
                         f"(uuid {q(uid(next(seq)))}))")
                continue
            # symbol space is y-up; the sheet is y-down
            ax, ay = sx + px, sy - py
            bx = ax - 2 * GRID if side == "L" else ax + 2 * GRID
            L.append(f"  (wire (pts (xy {n(ax)} {n(ay)}) "
                     f"(xy {n(bx)} {n(ay)})) "
                     f"(stroke (width 0) (type default)) "
                     f"(uuid {q(uid(next(seq)))}))")
            angle, just = (180, "right") if side == "L" else (0, "left")
            L.append(f"  (global_label {q(net)} (shape bidirectional) "
                     f"(at {n(bx)} {n(ay)} {angle}) (fields_autoplaced)")
            L.append(f"    (effects (font (size 1.27 1.27)) "
                     f"(justify {just}))")
            L.append(f"    (uuid {q(uid(next(seq)))})")
            L.append("  )")
    return L


NOTES = [
    (20.0, 20.0, 2.0,
     "MQ6Design1 - ESP32 DevKit 30-pin + MQ-6 gas sensor module carrier"),
    (20.0, 26.0, 1.4,
     "PLACEMENT-ONLY board: no copper joins the parts. Every net below is a "
     "wire you solder on the back (B.Cu side)."),
    (20.0, 32.0, 1.4,
     "Power: USB on the devkit, or an external 5 V on J1 into VIN. Not both "
     "at once. The MQ-6 heater takes 5 V, about 150 mA."),
    (20.0, 38.0, 1.4,
     "MQ-6 AO (0-5 V) -> R1/R2 10k divider -> GPIO33 (D33, ADC1). "
     "Firmware: analogReadMilliVolts(33) * 2. DO is not used."),
    (20.0, 44.0, 1.4,
     f"PCB: M1 beside U1's left row; no two hand-wires cross. "
     f"{P.BOARD_W:g} x {P.BOARD_H:g} mm."),
]


def main():
    build_symbols()
    seq = iter(range(1, 1000000))

    lib = ['(kicad_symbol_lib (version 20211014) (generator powerpack_gen)']
    for name in sorted(SYMBOLS):
        lib.append(symbol_def(name, 2))
    lib.append(")")
    lib_path = os.path.join(ROOT, "lib", "PowerPack.kicad_sym")
    with open(lib_path, "w") as fh:
        fh.write("\n".join(lib) + "\n")

    sch = ["(kicad_sch (version 20230121) (generator powerpack_gen)",
           f"  (uuid {q(SHEET_UUID)})",
           '  (paper "A3")',
           "  (lib_symbols"]
    for name in sorted(SYMBOLS):
        sch.append(symbol_def(name, 4, lib_prefix="PowerPack:"))
    sch.append("  )")
    for x, y, size, text in NOTES:
        sch.append(f"  (text {q(text)} (at {n(x)} {n(y)} 0) "
                   f"(effects (font (size {n(size)} {n(size)})) "
                   f"(justify left bottom)) (uuid {q(uid(next(seq)))}))")
    sch += sheet_body(seq)
    sch.append(f'  (sheet_instances (path "/" (page "1")))')
    sch.append(")")
    sch_path = os.path.join(ROOT, "MQ6Design1.kicad_sch")
    with open(sch_path, "w") as fh:
        fh.write("\n".join(sch) + "\n")

    print(f"wrote {os.path.relpath(lib_path)} ({len(SYMBOLS)} symbols)")
    print(f"wrote {os.path.relpath(sch_path)} ({len(SHEET)} instances)")


if __name__ == "__main__":
    main()
