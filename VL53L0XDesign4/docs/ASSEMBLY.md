# VL53L0XDesign4 — assembly and adjustment

A **placement-only** carrier PCB, 56 × 72 mm. It gives two off-the-shelf
modules a hole pattern, an outline and a silkscreen label each, side by side
on their long sides. It carries **no interconnect**: no tracks, no pour, no
wire links. The board says where the parts go; you join them with wire.

| Ref | Part | Role |
|-----|------|------|
| U1 | ESP32 DevKit, 38-pin (Espressif DevKitC V4 pinout) | controller, socketed on 2 × 1×19 female headers |
| U2 | GY-VL53L0XV2 | time-of-flight ranger, socketed |
| J1 | 1×2 header | optional external 5 V in, to U1's 5V pin |
| MH1–4 | M2.5 holes | one per corner |

The only copper is the pads themselves, on **B.Cu**, so every joint can be
reached from the back with a header seated on the front. Pads keep their net
names, so KiCad shows the intended connections as an unrouted ratsnest, and
`VL53L0XDesign4.kicad_sch` is the electrical reference. Nothing on the board
joins one pad to another.

## The layout: long side to long side

![block diagram](block-diagram.jpg)

Both modules keep their **long axis vertical**:

- **U1 (ESP32)** at rotation 0, centred at (36, 35): antenna at the top,
  micro-USB toward the bottom edge. The module's USB end is 9.5 mm inside the
  board edge, and the module rides about 8.5 mm up on its sockets, so a plug
  clears the board.
- **U2 (VL53L0X)** at rotation 270, left of U1: its 6-pin header column is on
  the side facing U1, with VIN at the top and XSHUT at the bottom. U2 sits on
  the left board edge. A straight header points the lens up; a right-angle
  header aims it off the left edge. The footprint is the same either way.
- The bodies are **5.5 mm apart** (5.0 mm between courtyards,
  `GAP_U1_U2`). That is room for an iron and six wires, not a finger.
- **J1** sits below U2, turned 90°, 26 mm left of the micro-USB's centre line.

### How the wires run without crossing

U1's left row, top to bottom, is `3V3 EN VP VN IO34 IO35 IO32 IO33 IO25 IO26
IO27 IO14 IO12 GND IO13 SD2 SD3 CMD 5V`. U2 is placed 2.5 pitches above U1's
centre line, which puts its lower four pins level with IO32–IO26:

```
  U2 header           U1
  VIN    ─────╮       3V3  (1)   ← VIN climbs to pin 1
              ╰─────▶ ...
  GND    ───────────────────────▶ GND (20), right row: under U1,
                                  between the unused pins 4 and 5
  SCL    ───────────  IO32 (7)
  SDA    ───────────  IO33 (8)
  GPIO1  ───────────  IO25 (9)
  XSHUT  ───────────  IO26 (10)

  J1 GND ──────────▶  GND  (14)
  J1 +5V ───────────  5V   (19)
```

On the 38-pin module 3V3 is only at left pin 1, and no row has a GND next to
it, so the sensor's GND cannot sit beside its VIN on the ESP32 side. Its wire
goes to the right row's top GND (pin 20) instead. U1's three GND pins are
joined on the devkit, and pin 20 is the one a straight wire reaches without
crossing another wire or passing over a pad. `make block` checks this: it
fails if any two straight hand-wires cross or one passes within 0.30 mm of a
pad other than its own. The tightest spot is that GND wire passing pin 4's
joint, 0.37 mm away.

None of IO32, IO33, IO25 and IO26 is a strapping pin (0, 2, 5, 12, 15),
UART0 (1, 3), a flash pin (6–11) or input-only (34–39).

## Net list: what you wire, by hand

Each row is a length of wire, soldered on the back.

| Net | Connections |
|-----|-------------|
| `+3V3` | U1.1 (3V3) → U2.1 (VIN) |
| `GND` | U1.20 (right row, top GND) → U2.2 (GND), under U1 between U1.4 and U1.5 |
| `SCL` | U1.7 (IO32) → U2.3 (SCL) |
| `SDA` | U1.8 (IO33) → U2.4 (SDA) |
| `TOF_INT` | U1.9 (IO25) → U2.5 (GPIO1) |
| `XSHUT` | U1.10 (IO26) → U2.6 (XSHUT) |
| `+5V` | J1.1 (square, `+5V`) → U1.19 (5V), *only if you use J1* |
| `GND` | J1.2 (`GND`) → U1.14 (left GND), *only if you use J1* |

Use insulated wire for the sensor's GND. The pin 4 and pin 5 joints are 1 mm
apart, and 30 AWG wire-wrap wire fits between them. Those two pins (VN, IO34)
are unused, so an insulated wire may also simply lie across them. The wire
runs on the back of the carrier, not between the carrier and the module.

U1.26 is a third GND pin. It is netted on the board, but no wire goes to it.

## Firmware

```cpp
Wire.begin(33, 32);        // SDA = IO33, SCL = IO32
// interrupt on IO25 (sensor GPIO1), XSHUT on IO26
```

Drive XSHUT high to run the sensor. Pull it low to hold the sensor in reset,
which is also how you would give a second VL53L0X a new address.

## Power

Two ways in, **one at a time**:

- **micro-USB** on the devkit. Nothing to wire.
- **J1**: an external regulated 5 V into the devkit's 5V pin. Pin 1 (square
  pad, `+5V` on the silkscreen) is positive.

Do not feed J1 while USB is plugged in unless you have confirmed your devkit
has a diode between USB 5 V and its 5V pin. Without one, the two supplies
fight. The silkscreen says so too. The devkit's own LDO makes 3V3, and the
VL53L0X runs from that, drawing about 20 mA.

## The ESP32's dual-position right row

38-pin devkits come at 0.9″ (22.86 mm) and 1.0″ (25.40 mm) between rows,
and listings rarely say which. The **left** row (facing the sensor) is
fixed. The **right** row has a hole at both spacings, 2.54 mm apart, marked
`0.9"` at the top and `1.0"` at the bottom. Fit the right 1×19 socket in the
column that matches your board. With no copper on the board the two columns
are not joined, so wire the sensor's GND to pin 20 **in the column you
populated**. The right row carries only that one wire.

The silk outline is drawn at the 1.0″ envelope, so neither column's pads sit
on it. The 0.9″ body outline is on F.Fab.

## Before you order: the 1:1 paper fit-check

**Neither envelope comes from a datasheet.** The ESP32's 28.0 × 55.0 mm is
an estimate for DevKitC-sized boards, and where the headers sit along it is
assumed centred. The VL53L0X breakout varies between clones. Do this first:

```sh
make fitcheck.pdf        # needs KiCad
```

The page is A4 landscape, black and white, with the board centred. Print at
exactly 100 % (no "fit to page"). Then **measure the printed board outline
with a ruler: it must be 56 × 72 mm**, or your printer scaled it and nothing
else on the page can be trusted. Lay the real parts on it and check every
hole and outline. Holes print at their real drill size: 1.0 mm for headers,
2.7 mm for M2.5 screws. Fix any mismatch by changing one constant in
`tools/params.py` and re-running `make`:

| What is wrong | Constant to change |
|---|---|
| ESP32 body size | `ESP_BODY_W`, `ESP_BODY_L` |
| ESP32 headers not centred along the body | `ESP_PIN_Y_OFFSET` (+ toward USB) |
| Neither right column fits | `ESP_ROW_SPACING_A` / `_B` |
| ESP32 pin names differ | `ESP_LEFT`, `ESP_RIGHT`, then the U1 netmap and `HAND_WIRES` in `gen_board.py` |
| VL53L0X breakout is a different size | `VL_BODY_L`, `VL_BODY_W`, `VL_PIN_ROW_Y` |
| VL53L0X pin order differs | `VL_PINS`, then the U1/U2 netmaps and `HAND_WIRES` in `gen_board.py` |
| Want more room between the modules | `GAP_U1_U2` (U2 moves left; widen `BOARD_W` and shift `POS_U1` to match) |
| Parts collide / board too small | `BOARD_W`, `BOARD_H`, `ROW_Y`, `POS_U1`, `MOUNT_HOLES` |

`POS_U2` and `POS_J1` are computed from U1's pin positions, so they follow
`ROW_Y` and `POS_U1`. After a pin-map change, `make block` fails if the new
wires would cross.

`make check` catches the result of a bad edit. It flags courtyard overlaps,
pads inside another part's courtyard, anything outside the outline, and
designators printed on top of each other. It does not model silkscreen text,
so after any placement change also run `make jpeg` and look at
`kicad-layout.jpg`. `make block` redraws the block diagram from the same
numbers.

## Build and verify

```sh
make              # rules, footprints, board, schematic; check; render board.svg
make check        # the validators only, no KiCad needed
make block        # docs/block-diagram.svg + .jpg, plus the hand-wire check
make kicad-check  # KiCad's own ERC + DRC
make jpeg         # board.jpg + kicad-layout.jpg
```

**Verification status as saved:**

| Check | Result |
|---|---|
| `tools/check_board.py` | pass — 69 pads, 0 segments, 7 courtyards |
| `tools/check_sch.py` | pass — 17 pins, netlists identical |
| `tools/render_block.py` wire check | pass — 8 hand-wires, none crossing; closest pass 0.37 mm |
| `kicad-cli sch erc --severity-error` (KiCad 10.0.9) | **0 violations** |
| `kicad-cli pcb drc --severity-error` (KiCad 10.0.9) | **0 violations**, 12 unconnected items |
| `kicad-cli pcb drc --severity-all` | 50 warnings, all `text_height`; see below |
| `make jpeg` silkscreen inspection | done: no collisions, all text inside the outline |
| `make gerbers` | B.Cu, B.Mask, F.SilkS, Edge.Cuts + drill: 65 plated 1.00 mm holes, 4 non-plated 2.70 mm; outline 56 × 72 mm |
| `make fitcheck.pdf` | A4 landscape, black and white, board centred at 1:1 (measured 56.09 × 72.14 mm line-to-line at 300 dpi, within 2 pixels) |
| 1:1 paper fit-check against real parts | **not done — your job, see above** |

**The 50 `text_height` warnings are the small silkscreen text.** Pin labels
are 0.6–0.65 mm, the J1/row markers 0.7 mm and the notes 0.75 mm, all under
the board's 0.8 mm minimum. They are warnings, so `--severity-error` hides
them. There are no silk overlap, silk-over-pad or silk-past-edge warnings.
Many fabs ask for about 1 mm text with a 0.15 mm stroke, so expect the
smallest labels to print soft. Check your fab's minimum before ordering.

The 12 unconnected items DRC reports are the ratsnest, not a defect.
KiCad counts each net's pads minus one: `GND` has 7 pads (U1.14, both
holes of U1.20 and of U1.26, U2.2, J1.2), giving 6. The six two-pad nets
give 1 each. If the number differs, something moved.

## Fabrication

Order as **1-layer** (single-sided). `make gerbers` plots `B.Cu`, `B.Mask`,
`F.SilkS` and `Edge.Cuts`, plus one drill file holding 65 plated 1.00 mm
holes (U1 57, U2 6, J1 2) and 4 non-plated 2.70 mm holes. The gerber job file
reports 2 copper layers, because the project keeps F.Cu empty rather than
using KiCad's 1-layer mode. Tell the fab it is 1-layer; only `B.Cu` has
copper. At 56 × 72 mm the board sits well inside the 100 × 100 mm cheap
tier. With no tracks, you can also make it by hand-drilling a blank, with no
etching.

| Rule | Value |
|---|---|
| Header pad / drill | 1.50 / 1.00 mm |
| Mounting hole | 2.70 mm, M2.5 |
| Clearance | 0.30 mm |
| Copper to edge | 0.50 mm |

`VL53L0XDesign4.kicad_dru` is generated by `tools/gen_dru.py`, so do not
hand-edit it. It rejects F.Cu tracks/zones and vias as errors.

## Assembly order

1. Fit J1 if you will use an external supply.
2. Fit the 1×19 sockets for U1. **Use the right column that matches your
   devkit.** Check the silkscreen pin names against your board first. The
   labels sit under the module and disappear once it is seated.
3. Fit U2's socket: straight for the lens up, right-angle to aim it off
   the left edge.
4. **Wire it up**, on the back, one net at a time from the table above.
   Tick each off: nothing on the board shows which are left, and DRC cannot
   catch one you forgot. Buzz continuity on each net.
5. Seat the modules and power from USB **or** J1, not both.

## Known characteristics

- **Pin orders are assumptions.** U1 follows the Espressif ESP32-DevKitC V4
  38-pin order; U2 follows `VIN GND SCL SDA GPIO1 XSHUT`. Clones reorder
  both. Every pin name is on the silkscreen, so check before power-up.
- **Silkscreen pin labels are inboard**, under each module, so they are
  readable before the module is seated and hidden after.
- **U2 is clear of the ESP32's antenna.** U2's top edge (y = 16.15) is
  8.65 mm below the top of U1 (y = 7.5), beside the header area rather than
  the antenna at the top of the module. The highest wire ends are U1 pins 1
  and 20, the top header pins. Nothing sits over the antenna.
- **The ESP32 floats about 8.5 mm up on its sockets.** Nothing is placed
  under it on this board; the one wire that crosses its footprint runs on
  the back of the carrier.
