# VL53L0XDesign3 — assembly and adjustment

A **placement-only** carrier PCB, 56 × 70 mm. It gives two off-the-shelf
modules a hole pattern, an outline and a silkscreen label each, side by side
on their long sides. It carries **no interconnect**: no tracks, no pour, no
wire links. The board says where the parts go; you join them with wire.

| Ref | Part | Role |
|-----|------|------|
| U1 | ESP32 DevKit, 30-pin (DOIT V1 pinout) | controller, socketed on 2 × 1×15 female headers |
| U2 | GY-VL53L0XV2 | time-of-flight ranger, socketed |
| J1 | 1×2 header | optional external 5 V in, to U1's VIN |
| MH1–4 | M2.5 holes | one per corner |

The only copper is the pads themselves, on **B.Cu**, so every joint can be
reached from the back with a header seated on the front. Pads keep their net
names, so KiCad shows the intended connections as an unrouted ratsnest, and
`VL53L0XDesign3.kicad_sch` is the electrical reference. Nothing on the board
joins one pad to another.

## The layout: long side to long side

![block diagram](block-diagram.jpg)

Both modules keep their **long axis vertical**, centres on `ROW_Y = 33`:

- **U1 (ESP32)** at rotation 0: antenna at the top, micro-USB toward the
  bottom edge. The module's USB end is 11.25 mm inside the board edge, and
  the module rides about 8.5 mm up on its sockets, so a plug clears the board.
- **U2 (VL53L0X)** at rotation 90: its 6-pin header column is on the side
  facing U1, with XSHUT at the top and VIN at the bottom. U2 sits on the
  right board edge. A straight header points the lens up; a right-angle
  header aims it off the right edge. The footprint is the same either way.
- The bodies are **5.5 mm apart** (5.0 mm between courtyards,
  `GAP_U1_U2`). That is room for an iron and six wires, not a finger.
- **J1** sits at the bottom left, below U1's VIN/GND corner. Its centre is
  9.5 mm left of the micro-USB's centre line. A slim plug clears it; check
  a bulky one.

### Why the wires never cross

U1's right row, top to bottom, is `D23 D22 TX0 RX0 D21 D19 … GND 3V3`. Turned
to 90°, U2's header reads `XSHUT GPIO1 SDA SCL GND VIN` top to bottom. Map
them in order and every wire goes to the pin level with its neighbours:

```
  U1 right row        U2 header
  D23  (16) ───────── XSHUT
  D22  (17) ───────── GPIO1
  D21  (20) ───────── SDA
  D19  (21) ───────── SCL
  GND  (29) ───────── GND
  3V3  (30) ───────── VIN
```

That is why SCL is on GPIO19 rather than the Arduino default GPIO22. Keeping
SDA=21/SCL=22 would need SCL above SDA on U1 but below it on U2, so two
wires would cross. None of the chosen pins are strapping pins (0, 2, 5, 12,
15) or UART0 (1, 3).

## Net list: what you wire, by hand

Each row is a length of wire, soldered on the back.

| Net | Connections |
|-----|-------------|
| `+3V3` | U1.30 (3V3) → U2.1 (VIN) |
| `GND` | U1.29 (right GND) → U2.2 (GND) |
| `SCL` | U1.21 (D19) → U2.3 (SCL) |
| `SDA` | U1.20 (D21) → U2.4 (SDA) |
| `TOF_INT` | U1.17 (D22) → U2.5 (GPIO1) |
| `XSHUT` | U1.16 (D23) → U2.6 (XSHUT) |
| `+5V` | J1.1 (square, `+5V`) → U1.15 (VIN), *only if you use J1* |
| `GND` | J1.2 (`GND`) → U1.14 (left GND), *only if you use J1* |

U1's two GND pins are joined on the devkit itself, so the sensor's GND and
J1's GND can go to whichever is closer, as listed.

## Firmware

```cpp
Wire.begin(21, 19);        // SDA = GPIO21, SCL = GPIO19
// interrupt on GPIO22 (sensor GPIO1), XSHUT on GPIO23
```

Drive XSHUT high to run the sensor. Pull it low to hold the sensor in reset,
which is also how you would give a second VL53L0X a new address.

## Power

Two ways in, **one at a time**:

- **micro-USB** on the devkit. Nothing to wire.
- **J1**: an external regulated 5 V into VIN. Pin 1 (square pad, `+5V` on the
  silkscreen) is positive.

Do not feed J1 while USB is plugged in unless you have confirmed your devkit
has a diode between USB 5 V and VIN. Without one, the two supplies fight. The
silkscreen says so too. The devkit's own LDO makes 3V3, and the VL53L0X runs
from that, drawing about 20 mA.

## The ESP32's dual-position left row

30-pin devkits are mostly 0.9″ (22.86 mm) between rows, but 1.0″ (25.40 mm)
boards exist and listings rarely say which. The **right** row (facing the
sensor) is fixed. The **left** row has a hole at both spacings, 2.54 mm apart,
marked `0.9"` at the top and `1.0"` at the bottom. Fit the left 1×15 socket
in the column that matches your board. With no copper on the board the two
columns are not joined, so wire J1 to the VIN/GND of the column you populated.

The silk outline is drawn at the 1.0″ envelope, so neither column's pads sit
on it. The 0.9″ body outline is on F.Fab.

## Before you order: the 1:1 paper fit-check

**Neither envelope comes from a datasheet.** The ESP32's 28.3 × 51.5 mm is
a commonly quoted DOIT V1 size, and where the header sits along it is
assumed centred. The VL53L0X breakout varies between clones. Do this first:

```sh
make fitcheck.pdf        # needs KiCad
```

The page is A4 landscape, black and white, with the board centred. Print at
exactly 100 % (no "fit to page"). Then **measure the printed board outline
with a ruler: it must be 56 × 70 mm**, or your printer scaled it and nothing
else on the page can be trusted. Lay the real parts on it and check every
hole and outline. Holes print at their real drill size: 1.0 mm for headers,
2.7 mm for M2.5 screws. Fix any mismatch by changing one constant in
`tools/params.py` and re-running `make`:

| What is wrong | Constant to change |
|---|---|
| ESP32 body size | `ESP_BODY_W`, `ESP_BODY_L` |
| ESP32 headers not centred along the body | `ESP_PIN_Y_OFFSET` (+ toward USB) |
| Neither left column fits | `ESP_ROW_SPACING_A` / `_B` |
| ESP32 pin names differ | `ESP_LEFT`, `ESP_RIGHT` (then re-check the U1 netmap in `gen_board.py`) |
| VL53L0X breakout is a different size | `VL_BODY_L`, `VL_BODY_W`, `VL_PIN_ROW_Y` |
| VL53L0X pin order differs | `VL_PINS`, then the U1/U2 netmaps in `gen_board.py` so the order still matches top to bottom |
| Want more room between the modules | `GAP_U1_U2` (U2 moves; widen `BOARD_W` to match) |
| Parts collide / board too small | `BOARD_W`, `BOARD_H`, `POS_*`, `MOUNT_HOLES` |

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
make block        # docs/block-diagram.svg + .jpg
make kicad-check  # KiCad's own ERC + DRC
make jpeg         # board.jpg + kicad-layout.jpg
```

**Verification status as saved:**

| Check | Result |
|---|---|
| `tools/check_board.py` | pass — 57 pads, 0 segments, 7 courtyards |
| `tools/check_sch.py` | pass — 16 pins, netlists identical |
| `kicad-cli sch erc --severity-error` (KiCad 10.0.9) | **0 violations** |
| `kicad-cli pcb drc --severity-error` (KiCad 10.0.9) | **0 violations**, 11 unconnected items |
| `kicad-cli pcb drc --severity-all` | 42 warnings, all `text_height`; see below |
| `make jpeg` silkscreen inspection | done: no collisions, all text inside the outline |
| `make gerbers` | B.Cu, B.Mask, F.SilkS, Edge.Cuts + drill: 53 plated 1.00 mm holes, 4 non-plated 2.70 mm; outline 56 × 70 mm |
| `make fitcheck.pdf` | A4 landscape, black and white, board centred at 1:1 (measured 56.05 × 70.10 mm at 300 dpi) |
| 1:1 paper fit-check against real parts | **not done — your job, see above** |

**The 42 `text_height` warnings are the small silkscreen text.** Pin labels
are 0.6–0.65 mm, the J1/row markers 0.7 mm and the notes 0.75 mm, all under
the board's 0.8 mm minimum. They are warnings, so `--severity-error` hides
them. There are no silk overlap, silk-over-pad or silk-past-edge warnings.
Many fabs ask for about 1 mm text with
a 0.15 mm stroke, so expect the smallest labels to print soft. Check
your fab's minimum before ordering.

The 11 unconnected items DRC reports are the ratsnest, not a defect.
KiCad counts each net's pads minus one: `GND` has 5 pads, giving 4. `+5V` has
3 (J1.1 plus both VIN columns), giving 2. The five two-pad nets give 1 each.
If the number differs, something moved.

## Fabrication

Order as **1-layer** (single-sided). `make gerbers` plots `B.Cu`, `B.Mask`,
`F.SilkS` and `Edge.Cuts`, plus one drill file holding 53 plated 1.00 mm
holes and 4 non-plated 2.70 mm holes. The gerber job file reports 2 copper
layers, because the project keeps F.Cu empty rather than using KiCad's
1-layer mode. Tell the fab it is 1-layer; only `B.Cu` has copper. At 56 × 70 mm the board sits
well inside the 100 × 100 mm cheap tier. With no tracks, you can also make
it by hand-drilling a blank, with no etching.

| Rule | Value |
|---|---|
| Header pad / drill | 1.50 / 1.00 mm |
| Mounting hole | 2.70 mm, M2.5 |
| Clearance | 0.30 mm |
| Copper to edge | 0.50 mm |

`VL53L0XDesign3.kicad_dru` is generated by `tools/gen_dru.py`, so do not
hand-edit it. It rejects F.Cu tracks/zones and vias as errors.

## Assembly order

1. Fit J1 if you will use an external supply.
2. Fit the 1×15 sockets for U1. **Use the left column that matches your
   devkit.** Check the silkscreen pin names against your board first. The
   labels sit under the module and disappear once it is seated.
3. Fit U2's socket: straight for the lens up, right-angle to aim it off
   the right edge.
4. **Wire it up**, on the back, one net at a time from the table above.
   Tick each off: nothing on the board shows which are left, and DRC cannot
   catch one you forgot. Buzz continuity on each net.
5. Seat the modules and power from USB **or** J1, not both.

## Known characteristics

- **Pin orders are assumptions.** U1 follows the DOIT ESP32 DevKit V1 30-pin
  order; U2 follows `VIN GND SCL SDA GPIO1 XSHUT`. Clones reorder both. Every
  pin name is on the silkscreen, so check before power-up.
- **Silkscreen pin labels are inboard**, under each module, so they are
  readable before the module is seated and hidden after.
- **U2 is clear of the ESP32's antenna.** U2's top edge (y = 20.5) is 13 mm
  below the top of U1 (y = 7.25), beside the header area rather than the
  antenna at the top of the module. Nothing sits over the antenna.
- **The ESP32 floats about 8.5 mm up on its sockets.** Nothing is placed
  under it on this board.
