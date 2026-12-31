# MQ6Box1: 3D-printed kitchen LPG detector box (MQ-6, 30-pin ESP32, 18650 shield)

A box that hangs upright, low on the kitchen wall, with the gas sensor's wire
mesh poking out of the bottom wall. LPG is heavier than air, so it collects
near the floor. The box is `VL53L0XBox1`'s box, with an MQ-6 gas module in place
of the VL53L0X. It holds:

- **18650 Battery Shield V3**, in the left column, screwed to 4 posts.
  - A phone charger stays plugged into its micro-USB, through a hole near the
    top of the left wall. The cell keeps the detector running for about
    7 hours in a power cut.
  - Its ON/OFF lever sticks out of a slot lower down the same wall.
  - Its USB-A output points down.
- **30-pin ESP32 devkit (DOIT V1)**, at the top right. It lies pins-up, and its
  antenna sticks 4.3 mm out of the top wall.
- **MQ-6 gas sensor module**, at the bottom right, with the sensor pointing
  down. Its mesh cap pokes 3 mm out of a slot in the bottom wall, so the room's
  air reaches it directly. A tongue on the lid closes the slot in front of the
  cap.

Six slots in the top wall let the heater's warm air rise out.

One short USB-A to micro-USB cable inside the box powers the ESP32 from the
shield. The MQ-6 heater takes its 5 V from the shield's output pads.

![Front, lid off](docs/preview-front.png)

**Colours in the previews:**
- blue: the 18650 shield;
- green: the ESP32;
- dark grey: the MQ-6, with its sensor below the board and out through the
  bottom wall, and its pins and jumper plugs rising at the right end;
- gold: the USB plugs;
- light blue: the vents' air path.

The previews draw the sensor's room, not the sensor: it pokes out 5 mm there,
as far as a sensor seated 2 mm proud of its board would.

`docs/preview-exploded.png` shows the lid, modules and base pulled apart.
`docs/preview-below.png` shows the bottom wall from below, lid on: the mesh
pokes out of its slot, and the lid's tongue closes the slot in front of it.

![The bottom wall, lid on](docs/preview-below.png)

> **A hobby detector, not a certified LPG alarm.** Don't rely on it alone. If
> you smell gas, act on that.

> **Not sealed, on purpose.** The sensor needs the room's air. Don't seal the
> box, and above all don't use silicone sealant or glue on it or near it:
> silicone vapour ruins the sensor (MQ-6 datasheet).

> **The mesh runs warm.** The sensor heats itself, so the mesh under the box is
> warm to the touch. That is normal.

## Files

| File | What it is |
|---|---|
| `box.scad` | The design. Every dimension is a named constant at the top. Values marked `MEASURE` are datasheet or typical figures. |
| `stl/base.stl` | The base: back plate, walls, posts, ESP32 rails, MQ-6 ledges, sensor slot, vents, wall-mounting tabs. |
| `stl/lid.stl` | The lid, already flipped onto its outside face for printing. Its two tongues close the antenna slot and the sensor slot. |
| `stl/fitcheck.stl` | Test print: the left, top and bottom walls laid flat, 1.2 mm thick, with their holes. |
| `docs/preview-*.png` | The three preview images. |
| `docs/DESIGN.md` | The approved design, including what came from the MQ-6 datasheet. |
| `docs/PLAN.md` | The build plan and its record. |
| `tools/check_stl.py` | Independent STL checker (Python stdlib, shares no code with `box.scad`). |
| `tools/test_check_stl.py` | Its unit tests. |

## Commands

```sh
make            # stl/base.stl + stl/lid.stl, then make check
make check      # STL checks + clash test (see below)
make test       # unit tests for tools/check_stl.py
make preview    # docs/preview-front.png, -below.png, -exploded.png
make fitcheck   # stl/fitcheck.stl
make clean      # remove build/ (logs and clash renders) and the STLs
```

**Installing OpenSCAD.** Run `brew install --cask openscad@snapshot`. Homebrew
has disabled the stable cask. The Makefile looks for OpenSCAD on `PATH`, then
in `/Applications/OpenSCAD.app`; override it with `OPENSCAD=/path/to/openscad`.

**Rendering one part by hand:** `openscad -D 'PART="base"' -o base.stl box.scad`.
`PART` is one of:
- printed parts: `base`, `lid` (in place), `lid_print` (flipped);
- views: `assembly`, `exploded`, `below`;
- test print: `fitcheck`;
- clash renders: `clash`, `clash_ghosts`, `clash_lid`.

### What `make check` proves

1. **Both STLs are sound.** Each is closed, with no degenerate triangles, and
   its bounding box equals the size `box.scad` echoes for it.
2. **Nothing printed touches a module, a plug or the air path.** Each is
   modelled as a solid "ghost":
   - the shield, with its battery, USB-A, charger socket, switch and lever
     travel, and the two wires soldered to its 5 V pads;
   - the ESP32, with its module, the parts on its back, its USB socket, and the
     header pins plus Dupont housings;
   - the MQ-6:
     - its board;
     - the sensor below it: its base, anywhere from flush on the board to
       2 mm proud of it, then its mesh cap, out through the bottom wall. So
       the check fails if the slot is missing or too small, if the lid's
       tongue reaches the cap, or if the sensor's base would rest on the floor;
     - the parts above the board;
     - the header's solder joints below the board;
     - the header with its Dupont housings above it;
   - the three USB plug overmoulds;
   - the **air path**: every vent slot through the top wall. So the check fails
     if a vent is missing or blocked.

   The check shrinks each ghost by 0.05 mm, intersects it with the base and
   lid, and requires the result to be empty.
3. **No two ghosts overlap, and the lid's tongues, ribs and finger clear the
   base.**
4. **The MQ-6 slides in.** Its whole ghost, jumpers on, swept out through the
   front, clears the base. A check of the final position alone would miss a
   ledge that blocks the way in.
5. **A narrower board fits.** The holder takes boards 20–22 mm wide. A 20 mm
   board floats front to back, so checks 2 and 3 run again for the MQ-6 with
   a 20 mm board against the back stops and against the lid ribs.

Each check was seen to fail when the design was broken on purpose:
- Box1's (lid too tight, modules overlapping, too little room for a plug, and
  so on);
- no sensor slot, or one narrower than the cap;
- the lid's tongue without its curve round the cap;
- the mesh set 6 mm out, which puts the sensor's base on the floor;
- no vents;
- the ledge at the pin end reaching under the header's solder joints;
- a ledge in front of the joints, which blocks the slide in;
- the slot's round end, or the tongue's curve, not moved for a 20 mm board;
- the lid's finger reaching 0.2 mm into the board, or starting 2 mm too far
  back;
- MQ-6 ledges 0.5 mm too tall;
- the lip 0.5 mm too low.

`MQ_PEEK` at 0 or less stops the render: the mesh must poke out.

## Before you print the base

### 1. Bench test: does the shield run the load while charging?

The detector runs from the shield with a charger always plugged in. Not every
shield keeps its outputs on while it charges. If yours can't, you need a
different power module, and the box changes. So test before printing.

1. Wire everything up on the bench as in Wiring below, cell fitted.
2. Plug in the charger and switch on. The ESP32 and the MQ-6 heater must run.
3. Unplug the charger and plug it back in. The ESP32 must stay up both times.
4. Leave it plugged in for a few hours, then measure the cell. Its voltage
   must not have fallen.

The AZ-Delivery datasheet gives a 500 mA charge current. The detector takes
about 430 mA from the cell (about 160 mA for the heater plus about 100 mA for
the ESP32 with Wi-Fi, at 5 V, through the boost converter). So on that board
the cell charges slowly and stays topped up while the charger is in.

### 2. The fit-check print

`make fitcheck` writes `stl/fitcheck.stl`: three 1.2 mm plates, each one a wall
seen from outside the box.

- **LEFT** has the charger hole and the ON/OFF slot.
- **TOP** has the T-shaped antenna slot and the six vent slots.
- **BOTTOM** has the sensor slot, open at the edge that meets the lid.

Each plate has one edge that is the outside of the **back plate**, the side
against the kitchen wall. With the label upright:
- on **TOP** and **BOTTOM**, it is the bottom edge, under the label;
- on **LEFT**, it is the long left edge. The box's top is at the top of the
  plate.

Hold each module against its plate:

- **Shield:** switch edge on the LEFT plate, board face 8.4 mm in from the
  back-plate edge (2.4 mm back plate plus the 6 mm posts). The micro-USB socket
  must line up with the charger hole near the top, and the lever with the slot
  near the bottom.
- **ESP32:** pins facing away from the back-plate edge. The board edges rest on
  the wide part of the TOP slot, and the metal module drops into the narrow part.
- **MQ-6:** sensor toward the BOTTOM plate, header end toward the plate's
  right edge, with the board's right end 2.7 mm in from that edge (the 2.4 mm
  wall plus a 0.3 mm gap). The board's middle is 17.4 mm from the back-plate
  edge. The mesh cap must sit in the slot without touching its sides. The
  slot's round end is centred 1 mm nearer the back-plate edge than the board's
  middle, so that a narrower board can sit further back.

If something is off, measure it (see below), change the constant in `box.scad`
and run `make`.

## Print settings

| | |
|---|---|
| Material | **PETG.** The sensor's heater warms the box, and PLA softens at about 60 °C. |
| Layer height | 0.2 mm |
| Perimeters | 6, so the 2.4 mm walls print solid and the screws bite |
| Infill | 20 % |
| Supports | None |
| Orientation | As exported: the base sits on its back plate, the lid on its outside face |
| Bed | The base is 81 × 175 mm, so you need at least 180 mm one way |

**Why no supports are needed:**
- The holes through the walls are short bridges, 1.6–12 mm. The vent slots
  run front to back, so each is a 1.6 mm bridge.
- The sensor slot is open toward the lid, like the antenna slot, so nothing
  overhangs. A closed hole that size would sag across its top.
- The MQ-6 ledges, lip and back stops stand straight up from the back plate.
- The lid's tongues, ribs and finger stand straight up from its plate.
- The base's lid-screw ears have 45° chamfers underneath.

## What to buy

| Qty | Part | For |
|---|---|---|
| 1 | MQ-6 gas sensor module, 4 pins (VCC GND DO AO) | The sensor. This design assumes robu.in's module (see Measurements). |
| 2 | 10 kΩ resistors, ¼ W | The divider that halves the sensor's 0–5 V output for the ESP32 |
| | Heat-shrink tubing, 2–3 mm | Covering the resistors and their joints |
| 6 | Female–female Dupont jumpers, 20 cm | Two cut in half for the pad wires; the rest for the divider harness |
| 1 | USB-A to micro-USB cable, about 20 cm, **straight** plugs | Shield → ESP32. Plug bodies no bigger than 16 × 8.5 × 28 mm (USB-A) and 11 × 7.5 × 25 mm (micro). |
| 1 | Phone charger, 5 V, 1 A or more, with a micro-USB cable that reaches a socket | Into the shield's charging input, left in |
| 4 | M3 × 10 screws | Lid → base. They cut their own thread in 2.6 mm pilot holes. |
| 4 | M2.5 × 6 self-tapping screws | Shield → its posts (2.1 mm pilots) |
| 2 | 4 mm screws, plus wall plugs | Base → kitchen wall, through the top and bottom tabs |
| 1 | 18650 cell, 2600–3000 mAh | The shield |

## Measurements used

These are the `MEASURE` values. You chose to keep them, not measure your
modules. They come from:
- robu.in's listing, which gives the module's 32 mm length;
- the MQ-6 datasheet, for the sensor's size;
- MQ6Design1's assumptions, for the rest of the module;
- the shield's two datasheets;
- typical boards.

The ★ rows set the holes and slots in the walls, which the fit-check tests.

| Part | Constant | Value | What it is |
|---|---|---|---|
| ★ MQ-6 | `MQ_L`, `MQ_W` | 32, 22 | Board length (the seller's) and width. The length places the slot. Sellers give widths of 20–22, and the holder takes any of them (`MQ_W_MIN` = 20). |
| ★ MQ-6 | `MQ_CAN_P` | −2.0 | Sensor centre from the board's middle, away from the header |
| ★ MQ-6 | `MQ_CAP_D` | 17.3 | The mesh cap at its widest: the datasheet's 16.8 ± 0.5. The slot is 0.3 mm wider each side, and 2.15 mm longer front to back, for a 20 mm board's float. |
| MQ-6 | `MQ_BASE_D`, `MQ_BASE_H` | 20, 5.3 | The sensor's bakelite base, below the cap |
| MQ-6 | `MQ_CAP_H` | 9.9 | The mesh cap's height. With the base, the sensor stands 15.2 mm off its board. The datasheet dimensions only the 23 mm overall height, pins included; both heights are scaled from its drawing. |
| MQ-6 | `MQ_SEAT` | 2.0 | How far the sensor may sit proud of its board, not flush |
| MQ-6 | `MQ_PEEK` | 3.0 | Not a measurement: how far the mesh pokes out past the bottom wall, sensor flush. Up to `MQ_SEAT` more if it isn't. |
| MQ-6 | `MQ_PIN_P` | 14.0 | Header row from the board's middle (2 mm from the end). Straight pins, on the side away from the sensor. |
| MQ-6 | `MQ_JOINT_H` | 1.5 | How far the header's solder joints stand out on the sensor side |
| MQ-6 | `MQ_PARTS_P`, `MQ_PARTS_H` | [−13, 11.5], 5 | Where the parts on the component side are, and how tall |
| Shield | `M_PAD_U`, `M_PAD_V` | ¼ of the board, 1.5 mm in | The 5V/GND pad pair nearest the USB-A end, on the edge facing the ESP32 |
| ★ Shield | `MICRO_END` | 5.0 | Board end to the near side of the micro-USB socket |
| ★ Shield | `MICRO_H` | 2.8 | How far the micro-USB hangs below the board |
| ★ Shield | `SW_U` | 12.0 | ON/OFF switch centre, from the USB-A end of the board |
| ★ Shield | `SW_LEVER_OUT` | 1.5 | How far the lever sticks out past the board edge |
| Shield | `M_HOLE_INSET` | 2.75 | Mounting-hole centres, in from both edges |
| ★ ESP32 | `E_PIN1` | 7.97 | Antenna end of the board to the first pin's centre |
| ESP32 | `E_ROW` | 22.86 | Pin-row spacing (0.9") |

**If your module's pins are right-angle, or point out of the sensor side,**
the layout must change, not just a value. The plugs would run into the right
wall or the floor. Tell whoever edits the design.

Change a value, run `make`, and `make check` tells you if anything now collides.

## Assembly

1. **Pad wires** (shield out of the box, no cell). Cut two of the Dupont
   jumpers in half. Solder the cut ends of two halves to the shield's 5V and
   GND pads: the pair nearest the USB-A end, on the edge away from the switch.
   Lead them up on the battery side. Mark which is 5 V.
2. **Divider harness.** At the bench, solder:
   - one jumper half's cut end, its female end for the MQ-6's AO pin → R1
     (10 kΩ) → a junction;
   - the junction → a jumper half whose female end goes to the ESP32's D33;
   - the junction → R2 (10 kΩ) → a jumper half whose female end goes to the
     ESP32's GND.

   Cover each joint and resistor with heat-shrink.
3. **Wall mount.** Screw the base to the wall through its two tabs, sensor
   slot at the bottom (see Where to mount it).
4. **Shield.**
   - Set it on its four posts, battery side toward you and USB-A pointing down,
     about 1.5 mm right of its final place.
   - Slide it left until the ON/OFF lever goes into its slot.
   - Screw it down with 4 × M2.5 × 6.
5. **USB cable.** Plug the cable's USB-A end into the shield, pointing down.
6. **MQ-6.**
   - Push the jumpers onto its header: the shield's 5 V wire to VCC, its GND
     wire to GND, and the harness to AO. Leave DO free.
   - Slide it in from the front onto its two ledges, sensor down, with the
     mesh cap in the bottom wall's slot and the header end at the right wall.
     Push it until it stops at the back. Its far end goes under the lip.
   - At the header end the ledge is only at the back, behind the header's
     solder joints; the lid's finger takes the front corner.
7. **ESP32.**
   - Plug the cable's micro-USB end into it.
   - Lower it into the top-right corner, pins toward you and the metal module
     toward the wall. The antenna goes through the top-wall slot.
   - Push the harness's two ends onto its pins (see Wiring).
8. **Cell.** Fit the 18650 cell, plug in the charger, and switch on.
9. **Lid.**
   - One tongue goes into the top-wall slot above the ESP32. The other closes
     the bottom-wall slot in front of the sensor's mesh.
   - The ribs hold the ESP32's USB end, and stop the MQ-6 sliding out. A
     finger on the right-hand rib goes under the MQ-6 board's front corner.
   - Fit 4 × M3 × 10 screws.

**First run.** The datasheet asks for over 48 hours powered before the
readings settle. After that, allow a few minutes' warm-up at each power-on.

## Wiring

The ESP32 lies pins-up, so its "left" row (DOIT V1) is on the box's **right**.
From the antenna end down, it reads
`EN VP VN D34 D35 D32 D33 D25 D26 D27 D14 D12 D13 GND VIN`. D33 is the 7th
pin and GND the 14th.

| From | Through | To |
|---|---|---|
| MQ-6 VCC | wire soldered to the shield's 5V pad | — |
| MQ-6 GND | wire soldered to the shield's GND pad | — |
| MQ-6 AO | R1, 10 kΩ, to the junction | — |
| junction | — | ESP32 D33 (right row, 7th) |
| junction | R2, 10 kΩ | ESP32 GND (right row, 14th) |
| MQ-6 DO | not connected | its own LED still shows the module's threshold |

```cpp
int ao_mv = analogReadMilliVolts(33) * 2;   // the sensor's AO, in millivolts
```

GPIO33 is on ADC1, so it works with Wi-Fi on. The divider keeps it at or below
2.5 V. Set the alarm threshold in firmware, from readings in clean air after
the 48-hour first run. The sensor also responds a little to alcohol and some
cooking fumes (datasheet, Fig. 1), so the threshold may need tuning.

**Power:**
- The MQ-6 heater needs 5.0 V ± 0.2 V and draws about 160 mA. It takes this
  from the shield's 5 V pads, not the ESP32's VIN pin, which is only about
  4.5–4.7 V behind the ESP32's diode.
- The ESP32 runs from the shield's USB-A output through the cable.
- **The ON/OFF lever cuts only the USB output.** It turns off the ESP32, but
  the heater keeps running (both shield datasheets). A leak detector should
  stay on, so the lever is for maintenance. To turn everything off, unplug
  the charger and take out the cell.
- The heater's steady load keeps the shield's low-current cut-off (TZT
  datasheet, under 30 mA) from ever triggering. Deep sleep doesn't help here:
  the sensor needs minutes to warm up.

## Where to mount it

- **Low:** about 15–30 cm above the floor. LPG is heavier than air.
- **Near the gas:** near the cylinder or the stove, but not over the burner.
- **Away from water and steam:** the sink, the kettle and the dish rack.
  Splashes and condensation lower the sensor's sensitivity (datasheet).
- **Away from silicone:** no fresh silicone sealant nearby, and none on the box.
- **Sensor down,** so grease and dust don't settle on the mesh.
- **Out of the way of knocks:** the mesh pokes 3–5 mm out under the box. Keep
  mops, brooms and feet away from it.

## Editing the design

**Coordinates.** They are relative to the box as mounted, seen from the front
with the lid off:
- x points right, y up, and z out of the wall toward the lid;
- the origin is the inside corner of the left wall, bottom wall and back plate.

**Adding a body.** Each module, plug and the air path is a ghost in
`box.scad`, listed in `BODIES`. Add a new one there **and** in the Makefile's
`BODIES`, or the clash test won't check it.

**Placement.** Positions derive from the module sizes (`M_Y0`, `EX`, `E_Y0`,
`MQ_X`, `MQ_Y` and so on), so changing a measurement moves everything that
depends on it. The MQ-6 board sits `CLR` from the right wall. Its height
follows from the sensor's size and `MQ_PEEK`. The slot and the lid's tongue
follow the sensor.

**Board-width variants (`MQ_GHOST`).** The MQ-6 ghost is drawn on a board
`MQG_W` wide, moved `MQG_Q` front to back. `"fit"` (the default, and the
previews) is `MQ_W` wide and centred. `make check` also renders `"back"` and
`"front"`, a board `MQ_W_MIN` wide against the back stops or against the lid
ribs. Box geometry uses `MQ_W`, `MQ_FLOAT_B` and `MQ_FLOAT_F`; only the ghost
uses `MQG_W` and `MQG_Q`. A support placed from a ghost value would move with
the ghost, and its check could never fail.

**Variable order.** OpenSCAD evaluates top-level assignments in order. A
variable used before its assignment is `undef`, with only a warning. That is
why `CLR` and `LID_GAP` are at the top of `box.scad`.

## Sources

- MQ-6 datasheet, "MQ-6 Semiconductor Sensor for LPG" (`mq6Spec.pdf`, from
  you): the sensor's heater, range, preheat and what to avoid.
  - The mesh-cap package's size is scaled from its upper drawing.
  - The cap's Ø16.8 ± 0.5 is from its lower drawing.
- robu.in, [MQ-6 Liquefied Petroleum Gas Sensor module](https://robu.in/product/mq-6-liquefied-petroleum-gas-sensor-liquefied-isobutane-propane-gas-module/):
  32 mm long, 5 V. The page refuses automated reads; these figures come from
  its search-result summary.
- TZT "18650 Battery Charge Shield Board" datasheet:
  <https://www.rcscomponents.kiev.ua/datasheets/E04-1xx.pdf>
- AZ-Delivery "Battery Expansion Shield 18650 V3" datasheet:
  <https://ormix.lv/files/item_uploads/3dbb78e4807cf4a81f3845bb6ac10955.pdf>
- The module's assumed layout, the divider and the ADC pin:
  `MQ6Design1/docs/DESIGN.md` and `MQ6Design1/tools/params.py`.
- The shield, ESP32 and box: `VL53L0XBox1/`.
