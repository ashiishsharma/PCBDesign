# VL53L0XBox2: Box1 with an external-antenna ESP32 and an SMA jack

A box that hangs upright on the inside wall of a water tank, with the sensor
looking down at the water. It is `VL53L0XBox1` with a different ESP32 and an
external antenna: Wi-Fi from inside the tank is likely to be weak, so the
antenna goes on the outside of the box.

**What it holds:**
- **18650 Battery Shield V3**, in the left column, screwed to 4 posts. As in
  Box1:
  - its micro-USB charging input is reachable through a hole near the top of
    the left wall;
  - its ON/OFF lever sticks out of a slot lower down the same wall;
  - its USB-A output points down.
- **38-pin ESP32 DevKitC V4 board with an "ESP-32U" module** (external-antenna
  type), at the top right. It sits fully inside the box, pins facing the lid,
  with its module end and IPEX socket at the top.
- **SMA-female-to-IPEX pigtail (10 cm).**
  - Its SMA jack bolts through the top wall, right above the IPEX socket.
  - The antenna screws onto the jack outside the box, pointing up.
- **VL53L0X breakout**, on the floor at the bottom right. It looks down through
  a window in the bottom wall.

**Connections:**
- One short USB-A to micro-USB cable inside the box powers the ESP32 from the
  shield.
- Six Dupont jumpers connect the sensor.

![Front, lid off](docs/preview-front.png)

**Colours in the previews:**
- blue: the shield;
- green: the ESP32;
- purple: the VL53L0X;
- gold: the USB plugs;
- orange: the pigtail, jack, nut and antenna;
- see-through orange: the room kept free for the jack and the spare cable;
- red: the sensor's view.

`docs/preview-exploded.png` shows the lid, modules and base pulled apart.
`docs/preview-below.png` shows the bottom wall: only the sensor window goes
through it.

> **Not waterproof yet.** The box has no lid gasket. The charger hole, the
> switch slot and the sensor window are open. The SMA jack's nut and washer
> close the antenna hole only partly. Keep the box above the water line and out
> of splashes until a sealed version is designed.

## Files

| File | What it is |
|---|---|
| `box.scad` | The design. Every dimension is a named constant at the top. Values marked `MEASURE` are datasheet or typical figures. |
| `stl/base.stl` | The base: back plate, walls, posts, ESP32 pads and corner blocks, wall-mounting tabs. |
| `stl/lid.stl` | The lid, already flipped onto its outside face for printing. |
| `stl/fitcheck.stl` | Test print: the left, top and bottom walls laid flat, 1.2 mm thick, with their holes. |
| `docs/preview-*.png` | The three preview images. |
| `docs/DESIGN.md` | The approved design: what changed from Box1 and why, and the photo findings. |
| `docs/PLAN.md` | The implementation plan. |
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

### What `make check` proves

1. **Both STLs are sound.** Each is closed, with no degenerate triangles, and
   its bounding box equals the size `box.scad` echoes for it.
2. **Nothing printed touches a module, plug, the pigtail or the sensor's view.**
   Each is modelled as a solid "ghost":
   - the shield;
   - the ESP32, with its module, the parts on its back (including the EN and
     BOOT buttons), the USB socket and its shell legs' solder joints on the
     pin side, and the header pins plus Dupont housings;
   - the VL53L0X;
   - the three USB plugs;
   - the sensor's view cone;
   - the **pigtail**:
     - the IPEX plug on the module;
     - the cable's path past the board's end;
     - the jack body and its heat-shrink sleeve;
     - the room for the spare cable;
     - outside the wall: the thread, the nut with room for a spanner, and the
       antenna's base.

   The check shrinks each ghost by 0.05 mm, intersects it with the base and
   lid, and requires the result to be empty.
3. **No two ghosts overlap, and the lid's ribs clear the base.**
4. **The ESP32 fits whatever its real length.** Its length is an estimate
   (see Measurements), so the renders for the ESP32, the pigtail and the ESP32's
   USB plug, and the ghost overlaps, run three more times:
   - with the longest board that fits (51.6 mm), touching both end stops;
   - with a 48.5 mm board hanging on the bottom stop;
   - with a 48.5 mm board pushed up against the top stop, as plugging in the
     USB cable can do.

That makes 22 renders, all of which must be empty.

Each check was seen to fail when the design was broken on purpose:
- an SMA hole smaller than the thread;
- a support pad 0.5 mm too tall;
- corner guides that squeeze the board;
- an end stop in the cable's path;
- too little room above the board;
- the jack's sleeve hanging onto a lid rib;
- end stops with no gap past the board's ends;
- a lid rib on the USB socket's leg joints;
- a shield-can pad long enough to meet the IPEX plug of a short board;
- a USB pad or lid rib low enough to meet the USB plug of a board pushed up;
- the pigtail's room overlapping the top end stops.

## Before you print the base: the fit-check

`make fitcheck` writes `stl/fitcheck.stl`: three 1.2 mm plates, each one a wall
seen from outside the box.

- **LEFT** has the charger hole and the ON/OFF slot.
- **TOP** has the round SMA hole.
- **BOTTOM** has the sensor window.

Each plate has one edge that is the outside of the **back plate**, the side
against the tank wall. With the label upright:
- on **TOP** and **BOTTOM**, it is the bottom edge, under the label;
- on **LEFT**, it is the long left edge. The box's top is at the top of the
  plate.

Hold each part against its plate:

- **Shield:** switch edge on the LEFT plate, board face 8.4 mm in from the
  back-plate edge. The micro-USB socket must line up with the charger hole near
  the top, and the lever with the slot near the bottom.
- **SMA jack:** its thread must pass through the TOP hole, whose centre is
  17.4 mm from the back-plate edge. If the thread has a flat, tell me its width
  across the flat, or set `SMA_FLAT`. The hole then gets a matching flat, so
  the jack can't turn.
- **VL53L0X:** its sensor chip must sit inside the BOTTOM window.

If something is off, measure it (see below), change the constant in `box.scad`
and run `make`.

## Print settings

| | |
|---|---|
| Material | PETG, which copes with the tank's damp better than PLA. PLA works for a dry trial. |
| Layer height | 0.2 mm |
| Perimeters | 6, so the 2.4 mm walls print solid and the screws and the SMA jack bite |
| Infill | 20 % |
| Supports | None |
| Orientation | As exported: the base sits on its back plate, the lid on its outside face |
| Bed | The base is 81 × 175 mm, so you need at least 180 mm one way |

## What to buy

| Qty | Part | For |
|---|---|---|
| 4 | M3 × 10 screws | Lid → base. They cut their own thread in 2.6 mm pilot holes. |
| 4 | M2.5 × 6 self-tapping screws | Shield → its posts (2.1 mm pilots) |
| 2 | 4 mm screws, stainless, plus wall plugs if needed | Base → tank wall, through the top and bottom tabs |
| 1 | USB-A to micro-USB cable, 15–20 cm, **straight** plugs | Shield → ESP32. Plug bodies no bigger than 16 × 8.5 × 28 mm (USB-A) and 11 × 7.5 × 25 mm (micro). |
| 6 | Female–female Dupont jumpers, 15 cm | ESP32 → VL53L0X |
| 1 | 2.4 GHz Wi-Fi antenna with an **SMA male** plug (centre pin), not RP-SMA | Screws onto the jack. Your jack is SMA female: it has a hole in the centre, so the antenna needs a pin. An RP-SMA antenna fits the thread but makes no contact. |
| 1 | 18650 cell | The shield |

**Antenna gain.** Espressif certified the module with a 2.33 dBi antenna, and
recommends staying at or below that gain. A higher-gain antenna may fall
outside the module's certification.

**If the tank is concrete or metal,** an antenna inside it may still be weak.
An SMA extension cable from the jack to an antenna outside the tank would help.
The box doesn't need to change for that.

## Measurements used

These are the `MEASURE` values. They come from datasheets, Design4's board
dimensions, your photos and typical parts. The ★ rows set the holes in the
walls.

**The ESP32's length is the one worth measuring.** Your photos show a board
shorter than Design4's 55 mm: using the 2.54 mm pin pitch as a scale, the
19-pin header (48.26 mm of plastic) nearly spans it, so it is about 49–51 mm.
The box is built for 51 mm and takes any board from 48.5 to 51.6 mm. A shorter
one rests on the bottom end stop and can slide up to 3 mm; the lid ribs still
hold it. Outside that range, change `E_L` (and `E_L_MIN`) to your board's
length before printing the base.

| Part | Constant | Value | What it is |
|---|---|---|---|
| ★ SMA jack | `SMA_THREAD` | 6.35 | Thread diameter (1/4"), in a 6.6 mm hole |
| ★ SMA jack | `SMA_FLAT` | 0 | Width across a flat on the thread. 0 means no flat, so the hole is round. |
| SMA jack | `SMA_IN_D`, `SMA_IN_L` | 9.5, 12 | Body behind the wall: across the hex, and length |
| SMA jack | `SMA_SLEEVE` | [3.5, 13] | Heat-shrink sleeve behind the body: diameter, length |
| ESP32 | `E_L`, `E_W` | 51, 28 | Board length (from your photos, see above) and width |
| ESP32 | `E_L_MIN` | 48.5 | Shortest board the box holds |
| ESP32 | `E_PIN1` | 2.0 | Module end to the first pin's centre (photos) |
| ESP32 | `E_ROW` | 25.4 | Pin-row spacing (1.0"). Use 22.86 for 0.9". |
| ESP32 | `WROOM_INSET` | 0 | Module's top end to the board's top end |
| ESP32 | `E_BACK` | 4.0 | Tallest part on the module side |
| ESP32 | `E_MICRO` | [9, 7.5, 3.2] | USB socket envelope |
| ESP32 | `E_USB_LEGS`, `E_USB_LEG` | ±3.9 at 1.4 and 5.5; [2.2, 2.6, 1.5] | The USB socket's shell-leg joints on the pin side (photo 7): position, and size with how far they stand proud |
| ★ Shield | `MICRO_END` | 5.0 | Board end to the near side of the micro-USB socket |
| ★ Shield | `MICRO_H` | 2.8 | How far the micro-USB hangs below the board |
| ★ Shield | `SW_U` | 12.0 | ON/OFF switch centre, from the USB-A end |
| ★ Shield | `SW_LEVER_OUT` | 1.5 | How far the lever sticks out past the board edge |
| Shield | `M_HOLE_INSET` | 2.75 | Mounting-hole centres, in from both edges |
| Shield | `M_ABOVE` | 19.5 | Board top to the top of the fitted cell |
| ★ VL53L0X | `VL_CHIP` | [0, −1.5] | Sensor chip centre: centred lengthwise, 1.5 mm off centre away from the pins |
| VL53L0X | `VL_PCB_T` | 1.2 | Board thickness |

The room above the ESP32 (`E_TOP_ROOM`, 34.3 mm) is calculated from the
jack's body and sleeve. If yours are shorter, the ESP32 moves up by itself.

## Assembly

1. **Sensor header.** Solder the VL53L0X header on the side **opposite** the
   sensor chip, if it isn't already.
2. **Wall mount.** Screw the base to the tank wall through its two tabs, with
   the sensor window at the bottom.
3. **Shield** (battery out).
   - Set it on its posts about 1.5 mm right of its final place, then slide it
     left until the ON/OFF lever goes into its slot.
   - Screw it down with 4 × M2.5 × 6.
4. **USB cable.** Plug the cable's USB-A end into the shield, pointing down.
5. **VL53L0X.**
   - Push the six jumpers onto its header.
   - Slide it into the floor channels from the front, sensor chip down over the
     window and header toward you.
6. **SMA jack.**
   - From inside, push its thread up through the hole in the top wall.
   - Fit the lock washer and nut outside and tighten them. Hold the jack's body
     so the cable doesn't twist.
7. **IPEX plug.**
   - Hold the ESP32 with its parts facing you. The IPEX socket is the small
     round one at the module's corner.
   - Press the plug straight down onto it until it clicks, without tilting.
   - U.FL connectors survive only about 30 matings, so fit it once.
8. **ESP32.**
   - Plug the cable's micro-USB end into it.
   - Turn the board over (pins toward you) and lower it into the right column,
     module end up. It rests on two pads, one under the metal module and one
     under the USB socket, and the four corner blocks hold it. If it is
     shorter than 51 mm it sits on the bottom stops with a gap at the top.
   - Lead the pigtail from the socket over the board's top end. Coil the spare
     cable loosely in the space above the board, clear of the board's top edge.
9. **Jumpers.** Push them onto the ESP32's pins (see Wiring).
10. **Cell.** Fit the 18650 cell. Switch on with the lever on the left wall.
11. **Antenna.** Screw it onto the SMA jack outside, finger-tight.
12. **Lid.**
    - Two ribs inside the lid hold the ESP32's ends down, and two hold the
      VL53L0X in.
    - Fit 4 × M3 × 10 screws.

## Wiring

These are `VL53L0XDesign4`'s signal pins (DevKitC V4 pinout, which your
photos match), but GND is on the same row, pin 14, not Design4's pin 20 on the
other row. The board lies pins-up, so the row printed
`3V3 EN VP VN 34 35 32 33 25 26 27 14 12 GND 13 D2 D3 CMD 5V` is on the box's
**right** side, reading from the top (module end) down. All six wires use that
row.

| ESP32 | VL53L0X |
|---|---|
| 3V3 (top of the right row) | VIN |
| GND (between 12 and 13) | GND |
| 32 | SCL |
| 33 | SDA |
| 25 | GPIO1 |
| 26 | XSHUT |

```cpp
Wire.begin(33, 32);        // SDA = IO33, SCL = IO32
// interrupt on IO25 (sensor GPIO1), XSHUT on IO26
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

**Coordinates.** They are as in Box1: x right, y up, z out of the tank wall
toward the lid, with the origin at the inside corner of the left wall, bottom
wall and back plate.

**The IPEX socket's side.** The socket is on the right of the datasheet's top
view. With the board pins-up, it is **left** of the board's centre line seen
from the front (`UFL_A` < 0). The jack sits right above it (`SMA_X`).

**Adding a body.** Each module and plug is a ghost in `box.scad`, listed in
`BODIES`. Add a new one there **and** in the Makefile's `BODIES`.

## Sources

- Espressif, *ESP32-WROOM-32E & ESP32-WROOM-32UE Datasheet* v2.1, figures 11
  and 12 (module and U.FL connector dimensions):
  <https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf>
- Pigtail listing (10 cm cable):
  <https://electronicspices.com/product/wi-fi-antenna-cable-sma-female-jack-to-ipex-rf-female-connector>
- 38-pin board size and pin map: `VL53L0XDesign4/tools/params.py` and
  `VL53L0XDesign4/docs/ASSEMBLY.md`
- Shield, VL53L0X and box details: `VL53L0XBox1/README.md`
