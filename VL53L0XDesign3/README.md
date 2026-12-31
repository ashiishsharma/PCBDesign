# VL53L0XDesign3

A **placement-only** single-sided carrier PCB, **56 × 70 mm**, for two
off-the-shelf modules placed **side by side, long side to long side**:

```
  U1 ESP32 DevKit 30-pin   |5.5 mm|   U2 VL53L0XV2
  (long axis vertical,              (long axis vertical,
   micro-USB to bottom edge)         header facing U1)
```

The board carries no copper between the parts. You join them with wires on the back,
and `docs/ASSEMBLY.md` lists each wire. An external 5 V can come in on **J1**
(VIN/GND) instead of the devkit's micro-USB.

See `docs/block-diagram.jpg` for the arrangement and the connections. That
diagram was approved before the board files were generated.

Self-contained: its own `tools/`, `lib/`, `Makefile`, `docs/`. Nothing reads
from outside this directory.

## Ordering the PCB

Upload `gerbers/VL53L0XDesign3-gerbers.zip`. `ORDERING.md` has the order-form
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

Every dimension and placement lives in `tools/params.py`. The KiCad targets
find `kicad-cli` on `PATH`, in `/Applications/KiCad/KiCad.app` (a normal
`brew install --cask kicad`), or on the mounted Homebrew disk image.

## Firmware pin map

| Sensor | ESP32 |
|---|---|
| SDA | GPIO21 |
| SCL | GPIO19 |
| GPIO1 (interrupt) | GPIO22 |
| XSHUT | GPIO23 |

```cpp
Wire.begin(21, 19);   // SDA = GPIO21, SCL = GPIO19
```

The pins were picked so the sensor's header order matches the ESP32's right row
from top to bottom, so the six wires run side by side and never cross. SDA keeps its default
pin, and SCL moves from GPIO22 to GPIO19.

## State as saved

| Check | Result |
|---|---|
| `tools/check_board.py` | pass — 57 pads, 0 segments, 7 courtyards |
| `tools/check_sch.py` | pass — 16 pins, netlists identical |
| `kicad-cli sch erc --severity-error` (KiCad 10.0.9) | **0 violations** |
| `kicad-cli pcb drc --severity-error` (KiCad 10.0.9) | **0 violations**, 11 unconnected — the intended ratsnest |
| `kicad-cli pcb drc --severity-all` | 42 warnings, all `text_height` (silk text 0.6–0.75 mm under the 0.8 mm board minimum); no silk overlap, silk-over-pad or silk-past-edge |
| `make jpeg` → `kicad-layout.jpg` | inspected: no silkscreen collisions, all text inside the outline |
| `make gerbers` | B.Cu, B.Mask, F.SilkS, Edge.Cuts + drill: 53 plated 1.00 mm holes, 4 non-plated 2.70 mm; outline 56 × 70 mm |
| `make fitcheck.pdf` | A4 landscape, black and white, board centred at 1:1 (measured 56.05 × 70.10 mm at 300 dpi) |
| 1:1 paper fit-check against real parts | **not done — see `docs/ASSEMBLY.md`** |

## Design notes

The tooling came from an earlier board in this repo, PowerPack-ToF: an
ESP32 38-pin, a T856-C power module and a VL53L0X. That project has since
been removed. These choices were made for this layout:

- **The dual-position row is the ESP32's LEFT row.** The right row faces the
  sensor, so it is fixed and the sensor wires always land on one column.
- **Both rows' pin labels are inboard**, under the module. Outboard, the right
  labels would sit in the U1–U2 gap on top of the sensor's labels. The silk
  outline is the 1.0" envelope, so it does not run through the alternate
  column's pads, as an outline at the 0.9" body edge would.
- **`fplib.Footprint` has a `ref_layer` option.** Mounting-hole designators go
  on F.Fab, because in the corners they would print off the board edge.
- **`make fitcheck.pdf` plots black and white, centred on the page.** KiCad's
  defaults would plot at the sheet corner, where a printer clips the outline
  and the top holes, and in colour, where the silkscreen carrying the module
  outlines comes out pale yellow. See the comment on the target in the
  `Makefile`.
- **`render_svg.py` honours text justification and angle, and draws on a
  square canvas** so Quick Look does not crop a portrait board.

## Library naming

The footprint and symbol libraries are called `PowerPack`
(`lib/PowerPack.pretty`, `lib/PowerPack.kicad_sym`). The name is inherited
from PowerPack-ToF. The board and schematic refer to parts as
`PowerPack:<name>`, so renaming the library means changing `fplib.py`,
`gen_sch.py`, `gen_footprints.py`, `check_sch.py` (a comment), both lib
tables and the pinned-library list in `VL53L0XDesign3.kicad_pro` together.
