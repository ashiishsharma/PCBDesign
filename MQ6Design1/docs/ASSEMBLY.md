# MQ6Design1 — assembly and adjustment

A **placement-only** carrier PCB, 67 × 70 mm. It gives two off-the-shelf
modules and a two-resistor divider a hole pattern, an outline and a
silkscreen label each. It carries **no interconnect**: no tracks, no pour, no
wire links. The board says where the parts go; you join them with wire.

| Ref | Part | Role |
|-----|------|------|
| U1 | ESP32 DevKit, 30-pin (DOIT ESP32 DevKit V1 pinout) | controller, socketed on 2 × 1×15 female headers |
| M1 | MQ-6 gas sensor module, 4-pin (VCC GND DO AO) | LPG/butane sensor, socketed on a 1×4 female header |
| R1, R2 | 10 kΩ ¼ W axial, mounted flat, 0.4″ (10.16 mm) lead spacing | divider: halves AO before it reaches the ESP32 |
| J1 | 1×2 male header | optional external 5 V in, to U1's VIN; also the +5V/GND junction for M1 |
| MH1–4 | M2.5 holes | one per corner |

The only copper is the pads themselves, on **B.Cu**, so every joint can be
reached from the back with the parts seated on the front. Pads keep their net
names, so KiCad shows the intended connections as an unrouted ratsnest, and
`MQ6Design1.kicad_sch` is the electrical reference. Nothing on the board
joins one pad to another.

## The layout: long side to long side

![block diagram](block-diagram.jpg)

Both modules keep their **long axis vertical**:

- **U1 (ESP32)** at rotation 0, centred at (46.5, 33): antenna at the top,
  micro-USB toward the bottom edge. The module's USB end is 11.25 mm inside
  the board edge, and the module rides about 1 cm up on its sockets, so a
  plug clears the board.
- **M1 (MQ-6 module)** at rotation 0, on the left board edge: sensor can at
  the top, its 4-pin header along the bottom end, VCC on the left. The
  module's own mounting holes are not used.
- **R1 and R2** lie flat, side by side, in the gap between the two modules,
  beside M1's header. Their long axis is vertical, like the modules'. M1's
  body and U1's body are **7.35 mm apart** (6.85 mm between courtyards).
- **J1** sits turned 90° directly below M1's header, its two pins level with
  U1's GND (pin 14) and VIN (pin 15).

### How the wires run without crossing

U1's left row, top to bottom, is `EN VP VN D34 D35 D32 D33 D25 D26 D27 D14
D12 D13 GND VIN`. The divider's midpoint (the top pads of R1 and R2) is level
with D33, and J1's pins are level with GND and VIN:

```
                                 R1  R2          U1 left row
                                 o───o ────────▶ D33 (7)    midpoint = AO/2
                                 │   │
                                 │   │
  M1 header  VCC GND DO AO       │   │
              │   │      ╰──────▶o   o ────────▶ GND (14)   R2 to ground
              │   ╰──▶ J1 GND ─────────────────▶ GND (14)
              ╰──────▶ J1 +5V ─────────────────▶ VIN (15)
```

The 5 V side of the divider (AO to R1's bottom pad) stays short and on the
module's side of the gap. Only the halved midpoint wire reaches U1. `make
block` fails if any two straight hand-wires cross or one passes within
0.30 mm of a pad other than its own ends. The tightest spot is M1's VCC wire
passing J1's GND pad, 0.77 mm away.

GPIO33 is ADC1 channel 5. ADC1 keeps working with Wi-Fi on (ADC2 does not).
GPIO33 is not a strapping pin (0, 2, 5, 12, 15), UART0 (1, 3), a flash pin
(6–11) or input-only (34–39).

## Net list: what you wire, by hand

Each row is a length of wire, soldered on the back. The numbers match
`wiring-back.jpg` (below).

| # | Net | Wire |
|---|-----|------|
| 1 | `+5V` | M1.1 (VCC) → J1.1 (square, `+5V`) |
| 2 | `GND` | M1.2 (GND) → J1.2 (`GND`) |
| 3 | `+5V` | J1.1 → U1.15 (VIN) |
| 4 | `GND` | J1.2 → U1.14 (left GND) |
| 5 | `MQ_AO` | M1.4 (AO) → R1.1 (R1's bottom pad, square) |
| 6 | `MQ_ADC` | R1.2 (R1's top pad) → R2.1 (R2's top pad, square) |
| 7 | `MQ_ADC` | R2.1 → U1.7 (D33) |
| 8 | `GND` | R2.2 (R2's bottom pad) → U1.14 (left GND) |

Wires 1–4 are needed **even if you power from USB**: they are how M1 gets
5 V and ground. J1 is just the junction they meet at; fitting the header
itself is optional.

M1.3 (DO) is left unconnected. The module's own DO LED still lights at the
threshold set by its potentiometer.

U1.29 is a second GND pin (right row). It is netted on the board, but no
wire goes to it.

Use insulated wire. Wire 1 passes 0.77 mm from J1's GND pad; 30 AWG
wire-wrap wire is fine.

## Wiring from the back

![the wires seen from the back](wiring-back.jpg)

You solder every wire on the back, where the board is **mirrored** and has
no silkscreen. M1's header is on the right, and U1's fixed row is the column
of 15 nearest to it. Count down that column from its square pad (U1.1, EN,
at the antenna end): D33 is the 7th hole, GND the 14th and VIN the 15th, the
last. The square pads also mark M1.1 (VCC), J1.1 (+5V), R1.1 (AO side) and
R2.1 (midpoint).

`make block` redraws this view (`tools/render_back.py`) from `HAND_WIRES`,
so it always matches the wire table. Print it and keep it beside you while
wiring. A straight line shows which two pads to join, not the path the wire
must take.

## The divider

The MQ-6 heater needs 5 V, so the module runs at 5 V, and its AO output can
swing up to 5 V. The ESP32's GPIOs are rated to 3.3 V, and its ADC is
accurate to about 2.5 V. R1 and R2 halve AO:

```
  M1 AO (0–5 V) ── R1 10k ──┬── GPIO33 (0–2.5 V)
                            │
                          R2 10k
                            │
                           GND
```

```cpp
int ao_mV = analogReadMilliVolts(33) * 2;   // AO voltage in mV
```

Use 1 % resistors if you want the × 2 to be exact; 5 % parts are fine for
a threshold alarm. Leave the ADC at the Arduino-ESP32 default attenuation,
which reads up to about 3.1 V.

The divider puts 20 kΩ across AO, in parallel with the module's own load
resistor. On most of these modules that resistor is small (often 1 kΩ,
marked `102`), so readings drop by a few per cent.

**The ESP32 cannot see clean air.** Its ADC reads 0 below about 0.15 V at
the pin, which is about 0.3 V at AO. With a 1 kΩ load resistor, the MQ-6's
AO sits at a few tens of millivolts in clean air. At 1000 ppm LPG it reaches
only about 0.1–0.45 V, so GPIO33 sees 0.05–0.23 V, near that floor. Expect:

- `0` in clean air and at low concentrations. That is the ADC, not a fault.
- readings that climb from the floor as gas builds up.

So don't calibrate against clean air. After the burn-in and warm-up, set the
alarm threshold against a known exposure. For example, release a short puff
of butane from an unlit lighter a few centimetres from the can, and note
the reading. Check your module first: measure AO to GND with a meter in
clean air. A module with a larger load resistor (some use 4.7–20 kΩ or a
trimmer) gives a proportionally larger AO, and the floor matters less.

## Power

Two ways in, **one at a time**:

- **micro-USB** on the devkit. M1 then runs from the devkit's VIN pin
  through wires 1–4. On most 30-pin devkits VIN is USB 5 V behind a diode,
  about 4.7 V. Measure VIN to GND once: the heater is specified at
  5.0 ± 0.1 V, so a supply a few tenths low shifts the sensitivity slightly.
  If it reads 0 V, your devkit does not feed VIN from USB: use J1.
- **J1**: an external regulated 5 V into the devkit's VIN pin. Pin 1 (square
  pad, `+5V` on the silkscreen) is positive. Use a supply rated for at least
  500 mA: the heater draws about 150 mA, and the ESP32 up to about 250 mA
  with Wi-Fi on.

Do not feed J1 while USB is plugged in unless you have confirmed your devkit
has a diode between USB 5 V and its VIN pin. Without one, the two supplies
fight. The silkscreen says so too.

The MQ-6 heater dissipates about 0.75 W and its can gets warm to the touch.
That is normal.

## Burn-in and warm-up

The MQ-6 needs a **24 h burn-in** with the heater on before its first real
reading; until then the output drifts. After that, allow a few minutes'
warm-up at every power-on before trusting a reading.

## The ESP32's dual-position right row

30-pin devkits come at 0.9″ (22.86 mm) and 1.0″ (25.40 mm) between rows,
and listings rarely say which. The **left** row (facing M1) is fixed. The
**right** row has a hole at both spacings, 2.54 mm apart, marked `0.9"` at
the top and `1.0"` at the bottom. Fit the right 1×15 socket in the column
that matches your board. No wire goes to the right row.

The silk outline is drawn at the 1.0″ envelope, so neither column's pads sit
on it. The 0.9″ body outline is on F.Fab.

## Supporting M1

M1's header is at one end, so the socket holds only that end. Seat the
module, measure the gap under its far end (the one with the sensor can), and
put a spacer of that height there, so the module doesn't lever the socket.
A nylon standoff glued to the board, or a stack of foam tape, will do. Keep
air around the can: don't glue anything to it.

## Before you order: the 1:1 paper fit-check

**None of the envelopes comes from a datasheet.** The MQ-6 module's
32 × 22 mm, its header position and its can are estimates; the modules
vary between sellers. The ESP32's 28.3 × 51.5 mm is an estimate, the same
one `../VL53L0XDesign3` uses. Do this first:

```sh
make fitcheck.pdf        # needs KiCad
```

The page is A4 landscape, black and white, with the board centred. Print at
exactly 100 % (no "fit to page"). Then **measure the printed board outline
with a ruler: it must be 67 × 70 mm**, or your printer scaled it and nothing
else on the page can be trusted. Lay the real parts on it and check every
hole and outline. Holes print at their real drill size: 1.0 mm for headers,
0.8 mm for the resistors, 2.7 mm for M2.5 screws. Fix any mismatch by
changing one constant in `tools/params.py` and re-running `make`:

| What is wrong | Constant to change |
|---|---|
| MQ-6 module is a different size | `MQ_BODY_W`, `MQ_BODY_L` |
| MQ-6 header further from the module's centre | `MQ_PIN_ROW_Y` |
| MQ-6 can elsewhere or a different size (silk only) | `MQ_CAN_Y`, `MQ_CAN_D` |
| MQ-6 pin order differs | `MQ_PINS` (see below) |
| ESP32 body size | `ESP_BODY_W`, `ESP_BODY_L` |
| ESP32 headers not centred along the body | `ESP_PIN_Y_OFFSET` (+ toward USB) |
| Neither right column fits | `ESP_ROW_SPACING_A` / `_B` |
| ESP32 pin names differ | `ESP_LEFT`, `ESP_RIGHT`; `ADC_PIN`, then the U1 netmap and `HAND_WIRES` in `gen_board.py` |
| Resistors need a different lead spacing | `R_PITCH` |
| Parts collide / board too small | `BOARD_W`, `BOARD_H`, `ROW_Y`, `MOUNT_HOLES` |

`POS_M1`, `POS_J1`, `POS_R1`, `POS_R2` and `POS_U1` are all computed: J1 from
U1's GND and VIN pins, M1 from J1, the resistors from M1's header, and U1
from the resistors. A wider module pushes the resistors and U1 right, so
widen `BOARD_W` to match. A longer module grows upward, toward MH1 and the
title. `make check` fails if it hits either.

**If your module's pins run the other way** (`AO DO GND VCC`), set `MQ_PINS`
to match **before ordering**, and run `make`, `make block` and
`make gerbers`, then rebuild the zip. The board changes:

- The pads take their nets from the names, so the netlist and M1's silk
  labels follow the module.
- J1 moves one pitch (2.54 mm) left, to stay under DO.

`make block` then reports two problems with the straight-line wire check:
- M1's VCC wire crosses J1's GND wire.
- The AO wire's straight line runs over M1's other header pads.

Neither is an electrical fault. Insulated wires may cross on the back. Bend
the AO wire around the header's other joints rather than across them.
`docs/wiring-back.jpg` is still drawn (`render_back.py` draws a layout that
fails the check), so print it and wire from it.

The board in `gerbers/` is for `VCC GND DO AO`. Don't order it for a
reversed module.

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
make block        # docs/block-diagram + docs/wiring-back (.svg + .jpg), plus the hand-wire check
make kicad-check  # KiCad's own ERC + DRC
make jpeg         # board.jpg + kicad-layout.jpg
```

**Verification status as saved:**

| Check | Result |
|---|---|
| `tools/check_board.py` | pass — 59 pads, 0 segments, 9 courtyards |
| `tools/check_sch.py` | pass — 13 pins, netlists identical |
| `tools/render_block.py` wire check | pass — 8 hand-wires, none crossing; closest pass 0.77 mm |
| `kicad-cli sch erc --severity-error` (KiCad 10.0.9) | **0 violations** |
| `kicad-cli sch erc --severity-all` | 18 warnings, all `endpoint_off_grid`; see below |
| `kicad-cli pcb drc --severity-error` (KiCad 10.0.9) | **0 violations**, 10 unconnected items |
| `kicad-cli pcb drc --severity-all` | 42 warnings, all `text_height`; see below |
| `make jpeg` silkscreen inspection | done: no collisions, all text inside the outline |
| `make gerbers` | B.Cu, B.Mask, F.SilkS, Edge.Cuts + drill: 51 plated 1.00 mm holes, 4 plated 0.80 mm, 4 non-plated 2.70 mm; outline 67 × 70 mm |
| `make fitcheck.pdf` | A4 landscape, black and white, board centred at 1:1 (measured 67.14 × 70.10 mm line-to-line at 300 dpi, within 2 pixels) |
| 1:1 paper fit-check against real parts | **not done — your job, see above** |

**The 42 `text_height` warnings are the small silkscreen text.** Pin labels
are 0.6–0.65 mm, the J1 labels, row markers and resistor values 0.7 mm and
the notes 0.75 mm, all under the board's 0.8 mm minimum. They are warnings,
so `--severity-error` hides them. There are no silk overlap, silk-over-pad
or silk-past-edge warnings. Many fabs ask for about 1 mm text with a 0.15 mm
stroke, so expect the smallest labels to print soft. Check your fab's
minimum before ordering.

**The 18 `endpoint_off_grid` warnings** come from the schematic generator,
which places symbols and label stubs off KiCad's 1.27 mm schematic grid.
The VL53L0X projects show the same warnings (19 and 20). They do not affect
connectivity: `check_sch.py` resolves every pin and ERC finds no errors.

The 10 unconnected items DRC reports are the ratsnest, not a defect.
KiCad counts each net's pads minus one: `GND` has 6 pads (U1.14, both holes
of U1.29, M1.2, R2.2, J1.2), giving 5; `+5V` has 3 (U1.15, M1.1, J1.1),
giving 2; `MQ_ADC` has 3 (U1.7, R1.2, R2.1), giving 2; `MQ_AO` has 2, giving
1. If the number differs, something moved.

## Fabrication

Order as **1-layer** (single-sided). `make gerbers` plots `B.Cu`, `B.Mask`,
`F.SilkS` and `Edge.Cuts`, plus one drill file holding 51 plated 1.00 mm
holes (U1 45, M1 4, J1 2), 4 plated 0.80 mm holes (R1, R2) and 4 non-plated
2.70 mm holes. The gerber job file reports 2 copper layers, because the
project keeps F.Cu empty rather than using KiCad's 1-layer mode. Tell the fab
it is 1-layer; only `B.Cu` has copper. At 67 × 70 mm the board sits well
inside the 100 × 100 mm cheap tier. With no tracks, you can also make it by
hand-drilling a blank, with no etching.

| Rule | Value |
|---|---|
| Header pad / drill | 1.50 / 1.00 mm |
| Resistor pad / drill | 1.60 / 0.80 mm |
| Mounting hole | 2.70 mm, M2.5 |
| Clearance | 0.30 mm |
| Copper to edge | 0.50 mm |

`MQ6Design1.kicad_dru` is generated by `tools/gen_dru.py`, so do not
hand-edit it. It rejects F.Cu tracks/zones and vias as errors.

## Assembly order

1. Fit R1 and R2 flat on the board, leads bent to 10.16 mm (0.4″).
2. Fit J1 if you will use an external supply.
3. Fit the 1×15 sockets for U1. **Use the right column that matches your
   devkit.** Check the silkscreen pin names against your board first. The
   labels sit under the module and disappear once it is seated.
4. Fit M1's 1×4 socket, with the spacer under the module's far end.
5. **Wire it up**, on the back, one wire at a time from the table above.
   Tick each off: nothing on the board shows which are left, and DRC cannot
   catch one you forgot. Buzz continuity on each net. With no module
   seated, M1.4 (AO) to U1.7 must read about 10 kΩ (R1), never a short:
   the only path from AO to the ESP32 is through the divider.
6. Before seating the ESP32, seat M1 and feed 5 V into J1's pads (the
   header, or clip leads if you didn't fit it). Check two things:
   - the supply current is about 150 mA, which is the heater;
   - U1.7's socket contact (D33) reads about half of AO, and **never more
     than 2.5 V**.

   This is the check that protects the ESP32: if U1.7 shows the full AO
   voltage, the divider is miswired. Power off before seating the ESP32.
7. Seat the modules and power from USB **or** J1, not both. Leave it on for
   the 24 h burn-in before trusting any reading.

## Known characteristics

- **Pin orders are assumptions.** U1 follows the DOIT ESP32 DevKit V1 30-pin
  order; M1 follows `VCC GND DO AO`. Clones reorder both. Every pin name is
  on the silkscreen, so check before power-up.
- **Silkscreen pin labels are inboard**, under each module, so they are
  readable before the modules are seated and hidden after.
- **M1 is clear of the ESP32's antenna.** M1 is left of U1 and its top edge
  (y = 13.97) is below the top of U1 (y = 7.25). Nothing sits over the
  antenna.
- **The modules ride about 1 cm up on their sockets.** Nothing is placed
  under either; the wires run on the back of the carrier.
