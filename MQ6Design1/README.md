# MQ6Design1

A **placement-only** single-sided carrier PCB, **67 × 70 mm**, for two
off-the-shelf modules placed **side by side, long side to long side**:

```
  M1 MQ-6 gas module  |R1 R2|  U1 ESP32 DevKit 30-pin
  (long axis vertical,  10k     (long axis vertical,
   4-pin header at the  10k      micro-USB to bottom edge)
   bottom end)
```

The board carries no copper between the parts. You join them with wires on
the back, and `docs/ASSEMBLY.md` lists each wire. The MQ-6 module's analog
output (AO, 0–5 V) reaches the ESP32 through a 10 kΩ + 10 kΩ divider (R1, R2),
so GPIO33 never sees more than 2.5 V. An external 5 V can come in on **J1**
(to the devkit's VIN pin) instead of the devkit's micro-USB.

See `docs/block-diagram.jpg` for the arrangement and the connections. That
diagram was approved before the board files were generated, and
`docs/DESIGN.md` records the design decisions behind it.

Built from a copy of the VL53L0X projects' tooling (`../VL53L0XDesign3`,
`../VL53L0XDesign4`). Self-contained: its own `tools/`, `lib/`, `Makefile`,
`docs/`. Nothing reads from outside this directory.

## Ordering the PCB

Upload `gerbers/MQ6Design1-gerbers.zip`. `ORDERING.md` has the order-form
settings, the order remarks to paste, what to check in the maker's preview,
the parts to buy, and how to rebuild the zip after a change.

## Build

```sh
make              # rules, footprints, board, schematic; check; render board.svg
make check        # the project's own validators, no KiCad needed
make block        # docs/block-diagram + docs/wiring-back (.svg + .jpg), plus the hand-wire check (no KiCad needed)
make kicad-check  # KiCad's own ERC + DRC
make jpeg         # board.jpg (net-coloured) + kicad-layout.jpg (KiCad's plot)
make fitcheck.pdf # 1:1 paper fit-check
make gerbers      # single-sided fab output + drill
```

Every dimension and placement lives in `tools/params.py`; the hand-wires are
listed in `HAND_WIRES` in `tools/gen_board.py`. The KiCad targets find
`kicad-cli` on `PATH`, in `/Applications/KiCad/KiCad.app` (a normal
`brew install --cask kicad`), or on the mounted Homebrew disk image.

## Firmware

| Signal | ESP32 |
|---|---|
| MQ-6 AO, halved by R1/R2 | GPIO33 (D33, left pin 7), ADC1 channel 5 |
| MQ-6 DO | not connected |

```cpp
// AO reaches GPIO33 through a 10k/10k divider, so double the reading.
int ao_mV = analogReadMilliVolts(33) * 2;
```

GPIO33 is on ADC1, which keeps working with Wi-Fi on (ADC2 does not), and it
is not a strapping pin. Set your alarm threshold in firmware. The MQ-6 needs
a **24 h burn-in** before its first real reading, and a few minutes' warm-up
at every power-on.

Expect `0` in clean air: the ESP32's ADC reads nothing below about 0.15 V,
and a typical module's AO is far lower than 0.3 V until gas is present.
`docs/ASSEMBLY.md` explains, and says how to set the threshold instead.

## State as saved

| Check | Result |
|---|---|
| `tools/check_board.py` | pass — 59 pads, 0 segments, 9 courtyards |
| `tools/check_sch.py` | pass — 13 pins, netlists identical |
| `tools/render_block.py` wire check | pass — 8 hand-wires, none crossing; closest pass 0.77 mm (M1 VCC wire by J1 pad 2) |
| `kicad-cli sch erc --severity-error` (KiCad 10.0.9) | **0 violations** |
| `kicad-cli pcb drc --severity-error` (KiCad 10.0.9) | **0 violations**, 10 unconnected — the intended ratsnest |
| `kicad-cli pcb drc --severity-all` | 42 warnings, all `text_height` (silk text 0.6–0.75 mm under the 0.8 mm board minimum); no silk overlap, silk-over-pad or silk-past-edge |
| `make jpeg` → `kicad-layout.jpg` | inspected: no silkscreen collisions, all text inside the outline |
| `make gerbers` | B.Cu, B.Mask, F.SilkS, Edge.Cuts + drill: 51 plated 1.00 mm holes, 4 plated 0.80 mm (resistors), 4 non-plated 2.70 mm; outline 67 × 70 mm |
| `make fitcheck.pdf` | A4 landscape, black and white, board centred at 1:1 (measured 67.14 × 70.10 mm line-to-line at 300 dpi, within 2 pixels) |
| 1:1 paper fit-check against real parts | **not done — see `docs/ASSEMBLY.md`** |

## Design notes

- **M1 faces the ESP32's LEFT row.** On the 30-pin DOIT board the ADC1 pins
  (VP, VN, D34, D35, D32, D33) are all in the top half of the left row, and
  VIN and GND are at its bottom. The left row is fixed; the **right row is
  dual-position** (holes at 0.9" and 1.0") and carries no wire.
- **J1 is the power junction.** It sits turned 90° directly below M1's
  header, with its pins level with U1's GND (14) and VIN (15). M1's VCC and
  GND wire down to J1, and J1 wires straight across to U1. Straight wires
  from M1's 4-pin header sideways to U1 would pass over the header's own
  neighbouring pins.
- **R1 and R2 lie flat in the 7.35 mm gap** between M1 and U1, beside M1's
  header, running vertically. The 5 V AO wire stays short, and the divider's midpoint sits
  level with GPIO33, so the wire that reaches the ESP32 is the halved one.
- **`gen_board.py` guards the divider.** It refuses any netlist that puts a
  U1 pad on `MQ_AO` (the 5 V side), any hand-wire that joins two nets, and
  any net whose wires leave it in more than one piece.
- **`HAND_WIRES` in `gen_board.py` lists every wire.** `render_block.py`
  draws exactly that list and exits non-zero if two straight wires cross or
  one passes closer than 0.30 mm to another pad.
- **`docs/wiring-back.jpg` is the view you wire from**: the back, mirrored,
  each wire numbered as in `docs/ASSEMBLY.md`. `render_back.py` draws it
  from the same list.
- **`params.esp_pin_y(pin)`** gives a U1 pin's board y. J1, M1 and the
  resistors are placed from it, so moving `ROW_Y` keeps the wires level.

## Library naming

The footprint and symbol libraries are called `PowerPack`
(`lib/PowerPack.pretty`, `lib/PowerPack.kicad_sym`). The name is inherited
from an earlier project in this repo. The board and schematic refer to parts
as `PowerPack:<name>`, so renaming the library means changing `fplib.py`,
`gen_sch.py`, `gen_footprints.py`, `check_sch.py` (a comment), both lib
tables and the pinned-library list in `MQ6Design1.kicad_pro` together.
