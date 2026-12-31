# VL53L0XBox1: 3D-printed box for the VL53L0X, a 30-pin ESP32 and an 18650 shield

A box that hangs upright on the inside wall of a water tank, with the sensor
looking down at the water. It holds:

- **18650 Battery Shield V3**, in the left column, screwed to 4 posts.
  - Its micro-USB charging input is reachable through a hole in the left wall,
    near the top.
  - Its ON/OFF lever sticks out of a slot lower down the same wall.
  - Its USB-A output points down.
- **30-pin ESP32 devkit (DOIT V1)**, at the top right. It lies pins-up, and its
  antenna sticks 4.3 mm out of the top wall.
- **VL53L0X breakout**, on the floor at the bottom right. It looks down through
  a window in the bottom wall.

One short USB-A to micro-USB cable inside the box powers the ESP32 from the
shield. Six Dupont jumpers connect the sensor.

![Front, lid off](docs/preview-front.png)

**Colours in the previews:**
- blue: the 18650 shield;
- green: the ESP32;
- purple: the VL53L0X;
- gold: the USB plugs;
- red: the sensor's view.

`docs/preview-exploded.png` shows the lid, modules and base pulled apart.
`docs/preview-below.png` shows the bottom wall: only the sensor window goes
through it.

> **Not waterproof yet.** The box has no lid gasket. The charger hole, switch
> slot, antenna slot and sensor window are all open. Keep it above the water
> line and out of splashes until a sealed version is designed.

## Files

| File | What it is |
|---|---|
| `box.scad` | The design. Every dimension is a named constant at the top. Values marked `MEASURE` are datasheet or typical figures. |
| `stl/base.stl` | The base: back plate, walls, posts, rails and wall-mounting tabs. |
| `stl/lid.stl` | The lid, already flipped onto its outside face for printing. |
| `stl/fitcheck.stl` | Test print: the left, top and bottom walls laid flat, 1.2 mm thick, with their holes. |
| `docs/preview-*.png` | The three preview images. |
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

**Rendering one part by hand:**

```sh
openscad -D 'PART="base"' -o base.stl box.scad
```

`PART` is one of:

- printed parts: `base`, `lid` (in place), `lid_print` (flipped);
- views: `assembly`, `exploded`, `below`;
- test print: `fitcheck`;
- clash renders: `clash`, `clash_ghosts`, `clash_lid`.

### What `make check` proves

1. **Both STLs are sound.** Each is closed: every edge is shared by exactly two
   triangles, in opposite directions. Neither has degenerate triangles, and each
   one's bounding box equals the size `box.scad` echoes for it.
2. **Nothing printed touches a module, plug or the sensor's view.**
   - `box.scad` models each module as a solid "ghost":
     - the shield, with its battery, USB-A, charger socket, switch body and the
       lever's full travel;
     - the ESP32, with its module, the parts on its back, its USB socket, and the
       header pins plus Dupont housings;
     - the VL53L0X, with its chip, parts and header.
   - It also models the three USB plug overmoulds and the sensor's 25° field of
     view, plus a 5° margin.
   - The check shrinks each ghost by 0.05 mm, intersects it with the base and
     lid, and requires the result to be empty.
3. **No two ghosts overlap, and the lid's tongue and ribs clear the base.**

Each check was seen to fail when the design was broken on purpose (lid too tight,
window too small, modules overlapping, a post too fat, too little room for the
plug, and so on).

## Before you print the base: the fit-check

`make fitcheck` writes `stl/fitcheck.stl`: three 1.2 mm plates, each one a wall
seen from outside the box.

- **LEFT** has the charger hole and the ON/OFF slot.
- **TOP** has the T-shaped antenna slot.
- **BOTTOM** has the sensor window.

Each plate has one edge that is the outside of the **back plate**, the side
against the tank wall. With the label upright:
- on **TOP** and **BOTTOM**, it is the bottom edge, under the label;
- on **LEFT**, it is the long left edge. The box's top is at the top of the
  plate, and the plate's bottom edge is just where it was cut off.

Hold each module against its plate:

- **Shield:** switch edge on the LEFT plate, board face 8.4 mm in from the
  back-plate edge (2.4 mm back plate plus the 6 mm posts). The micro-USB socket
  must line up with the charger hole near the top, and the lever with the slot
  near the bottom.
- **ESP32:** pins facing away from the back-plate edge. The board edges rest on
  the wide part of the TOP slot, and the metal module drops into the narrow part.
- **VL53L0X:** its sensor chip must sit inside the BOTTOM window.

If something is off, measure it (see below), change the constant in `box.scad`
and run `make`.

## Print settings

| | |
|---|---|
| Material | PETG, which copes with the tank's damp better than PLA. PLA works for a dry trial. |
| Layer height | 0.2 mm |
| Perimeters | 6, so the 2.4 mm walls print solid and the screws bite |
| Infill | 20 % |
| Supports | None |
| Orientation | As exported: the base sits on its back plate, the lid on its outside face |
| Bed | The base is 81 × 175 mm, so you need at least 180 mm one way |

**Why no supports are needed:**
- The holes through the walls are short bridges: 6.5–12 mm.
- The base's lid-screw ears have 45° chamfers underneath.
- The antenna slot is open toward the lid.

## What to buy

| Qty | Part | For |
|---|---|---|
| 4 | M3 × 10 screws | Lid → base. They cut their own thread in 2.6 mm pilot holes. |
| 4 | M2.5 × 6 self-tapping screws | Shield → its posts (2.1 mm pilots) |
| 2 | 4 mm screws, stainless, plus wall plugs if needed | Base → tank wall, through the top and bottom tabs |
| 1 | USB-A to micro-USB cable, about 20 cm, **straight** plugs | Shield → ESP32. 15 cm is too short. 25 cm fits with a loop in the empty space below the ESP32. Plug bodies no bigger than 16 × 8.5 × 28 mm (USB-A) and 11 × 7.5 × 25 mm (micro). |
| 6 | Female–female Dupont jumpers, 20 cm | ESP32 → VL53L0X |
| 1 | 18650 cell | The shield |

A right-angle USB-A plug would make the box about 25 mm shorter: lower
`USB_A_PLUG_ROOM` and `USBA_PLUG_L` in `box.scad`.

## Measurements used

These are the `MEASURE` values. They come from the shield's datasheets and
typical boards, not from your modules. The fit-check print tests the ★ rows,
which set the holes in the walls.

| Part | Constant | Value | What it is |
|---|---|---|---|
| ★ Shield | `MICRO_END` | 5.0 | Board end to the **near side** of the micro-USB socket. The socket centre is 8.75 mm in. |
| ★ Shield | `MICRO_H` | 2.8 | How far the micro-USB hangs below the board |
| ★ Shield | `SW_U` | 12.0 | ON/OFF switch centre, from the USB-A end of the board |
| ★ Shield | `SW_LEVER_OUT` | 1.5 | How far the lever sticks out past the board edge |
| Shield | `M_HOLE_INSET` | 2.75 | Mounting-hole centres, in from both edges |
| Shield | `M_ABOVE` | 19.5 | Board top to the top of the fitted cell |
| Shield | `M_BELOW` | 3.0 | Tallest part on the underside |
| Shield | `M_PCB_T` | 1.6 | Board thickness |
| ★ ESP32 | `E_PIN1` | 7.97 | Antenna end of the board to the first pin's centre |
| ESP32 | `E_ROW` | 22.86 | Pin-row spacing (0.9") |
| ESP32 | `E_BACK` | 4.0 | Tallest part on the back of the board |
| ESP32 | `WROOM_INSET` | 0.0 | Metal module's antenna end to the board end |
| ★ VL53L0X | `VL_CHIP` | [0, −1.5] | Sensor chip centre: centred lengthwise, 1.5 mm off centre away from the pins |
| VL53L0X | `VL_PCB_T` | 1.2 | Board thickness |

Change a value, run `make`, and `make check` tells you if anything now collides.

## Assembly

1. **Sensor header.** Solder the VL53L0X header on the side **opposite** the
   sensor chip, if it isn't already.
2. **Wall mount.** Screw the base to the tank wall through its two tabs (top and
   bottom), with the sensor window at the bottom. The tabs are outside the box
   walls, so you can do this before or after fitting the modules.
3. **Shield** (battery out).
   - Set it on its four posts, battery side toward you and USB-A pointing down,
     about 1.5 mm right of its final place.
   - Slide it left until the ON/OFF lever goes into its slot in the left wall.
     The lever sticks out past the board edge, so it can't drop straight in.
   - Screw it down with 4 × M2.5 × 6.
   - Check that the micro-USB socket faces the hole near the top of the left wall.
4. **USB cable.** Plug the cable's USB-A end into the shield, pointing down.
5. **VL53L0X.**
   - Push the six jumpers onto its header.
   - Slide it into the two channels on the floor from the front, sensor chip
     down over the window and header toward you.
6. **ESP32.**
   - Plug the cable's micro-USB end into it.
   - Lower it into the top-right corner, pins toward you and the metal module
     toward the tank wall. The antenna goes through the top-wall slot. The board
     rests on two rails under its long edges, and its USB end sits on two
     stops, one each side of the plug.
   - Push the jumpers onto its pins (below).
7. **Cell.** Fit the 18650 cell. Switch on with the lever on the left wall.
8. **Lid.**
   - The tongue on the lid goes into the top-wall slot above the ESP32. It holds
     the board in, and the header stops against it.
   - The lid's ribs hold the ESP32's USB end and the VL53L0X in place.
   - Fit 4 × M3 × 10 screws.

## Wiring

This is the same pin map as `VL53L0XDesign3`. Seen from the front, the
ESP32's **left** pin row, from the antenna end down, reads
`D23 D22 TX0 RX0 D21 D19 D18 D5 TX2 RX2 D4 D2 D15 GND 3V3`.

| ESP32 | VL53L0X |
|---|---|
| 3V3 (bottom of the left row) | VIN |
| GND (next to 3V3) | GND |
| D19 | SCL |
| D21 | SDA |
| D22 | GPIO1 |
| D23 | XSHUT |

```cpp
Wire.begin(21, 19);        // SDA = GPIO21, SCL = GPIO19
// interrupt on GPIO22 (sensor GPIO1), XSHUT on GPIO23
```

Drive XSHUT high to run the sensor.

**Power:** the ESP32 runs from the shield's 5 V USB-A output through the cable,
and the sensor runs from the ESP32's 3V3. The ON/OFF lever switches the shield's
USB output, so it switches the whole box.

**Deep sleep.** The TZT datasheet says its 2- and 4-cell versions turn the 5 V
output off after about 10 s when less than 30 mA is drawn. An ESP32 in deep
sleep draws far less than that. If your board has a NORMAL/HOLD switch, set it
to HOLD. If it doesn't, test before relying on deep sleep: sleep for a minute,
and check that the ESP32 wakes.

## Editing the design

**Coordinates.** They are relative to the box as mounted, seen from the front
with the lid off:
- x points right, y up, and z out of the tank wall toward the lid;
- the origin is the inside corner of the left wall, bottom wall and back plate.

**Adding a body.** Each module and plug is a ghost in `box.scad`, listed in
`BODIES`. Add a new one there **and** in the Makefile's `BODIES`, or the clash
test won't check it.

**Placement.** Positions derive from the module sizes (`M_Y0`, `EX`, `E_Y0`,
`VX` and so on), so changing a measurement moves everything that depends on it.

## Sources

- TZT "18650 Battery Charge Shield Board" datasheet:
  <https://www.rcscomponents.kiev.ua/datasheets/E04-1xx.pdf>
- AZ-Delivery "Battery Expansion Shield 18650 V3" datasheet:
  <https://ormix.lv/files/item_uploads/3dbb78e4807cf4a81f3845bb6ac10955.pdf>
- ESP32 and VL53L0X board outlines and the pin map: `VL53L0XDesign3/tools/params.py`
  and `VL53L0XDesign3/docs/ASSEMBLY.md`
