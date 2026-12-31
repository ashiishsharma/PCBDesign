# VL53L0XDesign4

A **placement-only** single-sided carrier PCB, **56 × 72 mm**, for two
off-the-shelf modules placed **side by side, long side to long side**:

```
  U2 VL53L0XV2   |5.5 mm|   U1 ESP32 DevKitC 38-pin
  (long axis vertical,      (long axis vertical,
   header facing U1)         micro-USB to bottom edge)
```

The board carries no copper between the parts. You join them with wires on
the back, and `docs/ASSEMBLY.md` lists each wire. An external 5 V can come in
on **J1** (to the devkit's 5V pin) instead of the devkit's micro-USB.

See `docs/block-diagram.jpg` for the arrangement and the connections. That
diagram was approved before the board files were generated.

This is the 38-pin sibling of `../VL53L0XDesign3` (30-pin), built from a copy
of its tooling. Self-contained: its own `tools/`, `lib/`, `Makefile`,
`docs/`. Nothing reads from outside this directory.

## Ordering the PCB

Upload `gerbers/VL53L0XDesign4-gerbers.zip`. `ORDERING.md` has the order-form
settings, the order remarks to paste, what to check in the maker's
preview, the parts to buy, and how to rebuild the zip after a change.

## Build

```sh
make              # rules, footprints, board, schematic; check; render board.svg
make check        # the project's own validators, no KiCad needed
make block        # docs/block-diagram.svg + .jpg (no KiCad needed)
make kicad-check  # KiCad's own ERC + DRC
make jpeg         # board.jpg (net-coloured) + kicad-layout.jpg (KiCad's plot)
make fitcheck.pdf # 1:1 paper fit-check
make gerbers      # single-sided fab output + drill
```

Every dimension and placement lives in `tools/params.py`; the hand-wires are
listed in `HAND_WIRES` in `tools/gen_board.py`. The KiCad targets find
`kicad-cli` on `PATH`, in `/Applications/KiCad/KiCad.app` (a normal
`brew install --cask kicad`), or on the mounted Homebrew disk image.

## Firmware pin map

| Sensor | ESP32 |
|---|---|
| SDA | IO33 |
| SCL | IO32 |
| GPIO1 (interrupt) | IO25 |
| XSHUT | IO26 |

```cpp
Wire.begin(33, 32);   // SDA = IO33, SCL = IO32
```

These four sit next to each other on the ESP32's left row, level with the
sensor's SCL, SDA, GPIO1 and XSHUT pins, so those wires run straight across.
None of them is a strapping pin, a flash pin, UART0 or input-only.

## State as saved

| Check | Result |
|---|---|
| `tools/check_board.py` | pass — 69 pads, 0 segments, 7 courtyards |
| `tools/check_sch.py` | pass — 17 pins, netlists identical |
| `tools/render_block.py` wire check | pass — 8 hand-wires, none crossing; closest pass 0.37 mm (sensor GND wire by U1 pin 4) |
| `kicad-cli sch erc --severity-error` (KiCad 10.0.9) | **0 violations** |
| `kicad-cli pcb drc --severity-error` (KiCad 10.0.9) | **0 violations**, 12 unconnected — the intended ratsnest |
| `kicad-cli pcb drc --severity-all` | 50 warnings, all `text_height` (silk text 0.6–0.75 mm under the 0.8 mm board minimum); no silk overlap, silk-over-pad or silk-past-edge |
| `make jpeg` → `kicad-layout.jpg` | inspected: no silkscreen collisions, all text inside the outline |
| `make gerbers` | B.Cu, B.Mask, F.SilkS, Edge.Cuts + drill: 65 plated 1.00 mm holes, 4 non-plated 2.70 mm; outline 56 × 72 mm |
| `make fitcheck.pdf` | A4 landscape, black and white, board centred at 1:1 (measured 56.09 × 72.14 mm line-to-line at 300 dpi, within 2 pixels) |
| 1:1 paper fit-check against real parts | **not done — see `docs/ASSEMBLY.md`** |

## Design notes

How this differs from Design3, and why:

- **The sensor faces the ESP32's LEFT row.** On the 38-pin module 3V3 is only
  at left pin 1, and no row has a GND next to 3V3, so Design3's trick of
  matching all six sensor pins to one run of the facing row is not possible.
  Instead four signal wires run straight, VIN climbs to pin 1, and the
  sensor's GND runs under U1 to the right row's GND (pin 20), passing between
  the unused left pins 4 and 5.
- **The dual-position row is the RIGHT row**, away from the sensor. The left
  row is fixed, so the sensor wires always land on one known column. Both
  rows' labels are inboard; the silk outline is the 1.0" envelope.
- **`HAND_WIRES` in `gen_board.py` lists every wire.** `gen_board.py` asserts
  each joins two pads of one net and that every U2/J1 pin has one.
  `render_block.py` draws exactly that list and exits non-zero if two
  straight wires cross or one passes closer than 0.30 mm to another pad.
  Design3's "nearest pad on the net" rule would have sent the sensor's GND to
  left pin 14, across the four signal wires.
- **U2's and J1's silk labels follow their rotation** (`POS_U2[2]`,
  `POS_J1[2]`) so they read horizontally on the board.
- **`params.esp_pin_y(pin)`** gives a U1 pin's board y. `POS_U2` and `POS_J1`
  are derived from it, so moving `ROW_Y` keeps the straight wires straight.

## Library naming

The footprint and symbol libraries are called `PowerPack`
(`lib/PowerPack.pretty`, `lib/PowerPack.kicad_sym`). The name is inherited
from an earlier project in this repo. The board and schematic refer to parts
as `PowerPack:<name>`, so renaming the library means changing `fplib.py`,
`gen_sch.py`, `gen_footprints.py`, `check_sch.py` (a comment), both lib
tables and the pinned-library list in `VL53L0XDesign4.kicad_pro` together.
