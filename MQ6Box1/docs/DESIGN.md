# MQ6Box1: design

Draft, 2026-12-31. Not yet approved.

## Intent

A 3D-printed box for a **kitchen LPG leak detector**. It holds:
- an **MQ-6 gas sensor module**;
- the **30-pin DOIT ESP32**;
- the **18650 Battery Shield V3**.

It is VL53L0XBox1's box with the MQ-6 in place of the VL53L0X. It reuses Box1's
layout, tooling and checks. The ESP32 reads the gas level and reports over
Wi-Fi; the firmware is not part of this project.

**Goals:**
- The sensor meets the room's air low down, where LPG collects. LPG is
  heavier than air.
- It keeps running for some hours through a power cut. The 18650 cell is a
  backup; a phone charger stays plugged in. The user's router is on a UPS,
  so Wi-Fi alerts still go out during a cut.
- Same verification as Box1:
  - watertight STLs of the expected size;
  - an empty clash render for every body;
  - no two bodies overlapping;
  - the lid clearing the base;
  - a short fit-check print before the base.

**Non-goals:**
- A buzzer, a light or a display. Alerts come over Wi-Fi, which stays up in a
  power cut (the router is on a UPS).
- Firmware.
- The MQ6Design1 carrier PCB. The user chose loose modules (option B below).
- Sealing against water. The sensor faces down, which keeps splashes off.

**Anti-goals:**
- A box that keeps gas away from the sensor.
- Printed plastic touching the sensor's hot can.
- A sensor holder that only fits one exact module size. Sellers' sizes differ,
  and the user's module size is not measured.
- Any claim that this replaces a certified LPG alarm.

## Sources

- **The user's module:**
  [robu.in, "MQ-6 Liquefied Petroleum Gas Sensor module"](https://robu.in/product/mq-6-liquefied-petroleum-gas-sensor-liquefied-isobutane-propane-gas-module/).
  - The page refuses automated reads. Search results quote its spec table:
    length 32 mm, 5 V supply, 200–10000 ppm. No width, height or holes.
  - Other sellers list the same module type at 32 × 20–22 × 21–22 mm.
- **The sensor element:** the user's `mq6Spec.pdf` (MQ-6 datasheet).
  - The mesh-cap package on these modules (page 1's upper drawing; page 2,
    Fig. 3) is dimensioned only as 23 ± 0.3 mm overall, pins included, and
    20 mm across its base.
    - Scaled from the drawing: the base is about 5.3 mm tall, the mesh cap
      about 9.9 mm, the pins about 7.8 mm.
    - The cap is 16.8 ± 0.5 mm across at its widest. That figure is from the
      lower drawing, and it matches the upper one.
    - The lower drawing's 16.5 mm height is a different package, a metal can.
      It was used for the first version.
  - Heater: 5.0 V ± 0.2 V, 31 Ω ± 3 Ω (about 160 mA), at most 900 mW.
  - Detects 300–10000 ppm of isobutane, butane, propane and LPG.
  - Preheat: over 48 hours.
  - Avoid: silicone vapour, corrosive gas, water splashes, condensation,
    lasting high concentrations, and vibration.
- **Box1:** `VL53L0XBox1/` (layout, shield, ESP32, tooling, checks).
- **MQ6Design1:**
  - module assumptions: 32 × 22 mm, 20 mm can 2 mm off centre away from the
    header, 4-pin header at one short end, order VCC GND DO AO;
  - the 10k/10k divider;
  - the ADC pin, D33.

## Approaches

**What goes in the box** (the user chose):

| Approach | Trade-off | Outcome |
|---|---|---|
| A. The MQ6Design1 carrier board plus the shield | Wiring done on the board; box about 110 × 115 mm; the PCB must be made first. | Not chosen |
| **B. Loose modules, as in Box1** | Box stays Box1's size; no PCB order; the divider resistors go inline in the wiring. | **Chosen by the user** |

**Where the sensor faces** (my call):

| Option | Trade-off | Outcome |
|---|---|---|
| **Can down, at the bottom wall** | Gas pooling low reaches it first. Splashes, grease and dust fall away from it. Same place as Box1's sensor window. | **Chosen.** At first it sat above a grille; after the checkpoint the user asked for the mesh to poke out (see the end). |
| Can toward the room, behind a grille in the lid | The sensor faces the room but takes splashes and grease. The lid would carry the opening. | Rejected |

**How it is built** (my call): copy Box1's tooling into a new self-contained
folder, `MQ6Box1/`, as VL53L0XBox2 was made. The repo's projects share no
files. Writing it from scratch would throw away Box1's verified geometry.

## Carried over from Box1, unchanged

- **Frame:** x right, y up, z out of the wall toward the lid. The origin is the
  inner corner.
- **Constants:** `MEASURE` marks estimates.
- **`PART` / `WITH` render switches.**
- **18650 Battery Shield V3:**
  - in the left column, on 4 posts;
  - charger hole and ON/OFF slot in the left wall;
  - 40 mm of room for the USB-A plug.
- **30-pin DOIT ESP32:**
  - at the top right, lying pins-up;
  - its antenna sticks out of the top wall through a slot, which the lid's
    tongue closes.
  - It is powered by the USB-A → micro-USB cable from the shield.
- **Box shell:**
  - interior about 62 × 146 × 30 mm;
  - the lid ears and M3 screws;
  - the two wall tabs over the shield column.
- **Tools:**
  - `tools/check_stl.py` and its 11 tests;
  - the Makefile targets: `all`, `check`, `test`, `preview`, `fitcheck` and
    `clean`. `clean` removes the STLs too, with Box2's fix.
- **Print:** PETG, as Box1 recommends. That matters more here, because the
  sensor heats the inside of the box.

## What changes

### The MQ-6 module (replaces the VL53L0X)

**Assumed module (`MEASURE`):**
- PCB 32 × 22 × 1.6 mm. The 32 is the seller's figure; the 22 is
  MQ6Design1's.
- The sensor can is 20 mm across at its base, on one side of the board,
  about 2 mm off centre away from the header.
- The sensor is the datasheet's mesh-cap package: a Ø20 base about 5.3 mm
  tall, then a mesh cap at most Ø17.3 and about 9.9 mm tall. The heights
  are scaled from the drawing, whose only dimension is the 23 ± 0.3 overall.
  It may sit up to 2 mm proud of the board. (This was first taken as
  16.5 mm tall. That figure, like the Ø16.8, belongs to the datasheet's
  metal-can package.)
- On the other side:
  - the comparator, trimmer, LEDs and resistors, about 5 mm tall at most;
  - a straight 4-pin header at one short end, pins pointing away from the
    sensor.
- The header's solder joints stand proud on the sensor side.
- The module's own mounting holes are not used.

**Placement:**
- It lies flat at the bottom right, where the VL53L0X was:
  - the sensor can points down;
  - the 32 mm length runs across the box (x);
  - the 22 mm width runs front to back (z), centred in the depth.
- The 32 mm is a little wider than the ESP32 column, so the module reaches
  about 3 mm toward the shield column. That spot is below the shield and
  right of the USB-A plug.
- The header end is at the right, away from the shield's bottom corner. Its
  pins point up, and the Dupont housings stand on them.

**Holder:**
- Ledges from the floor under the board's two short ends. They:
  - hold the board so the mesh pokes `MQ_PEEK` out of the bottom wall;
  - keep the sensor's base off the floor, even 2 mm proud;
  - stay clear of the header's solder joints, both in place and while the
    board slides in. At the header end the ledge is only behind the joints,
    and a finger on the lid takes the board's front corner.
- The board slides in from the front, as Box1's VL53L0X does:
  - a stop at the back;
  - a lip over the end away from the header;
  - nothing over the header end;
  - a lid rib in front, so it can't slide out.
- A board 20–22 mm wide fits. A narrower board floats front to back, and the
  sensor slot allows for that.
- Nothing printed touches the sensor.

### Air path (replaces the sensor window)

- **Sensor slot:** the mesh pokes out of the bottom wall (see the end).
- **Vents:** slots 1.6 mm wide high up, in the top wall over the shield
  column, so warm air from the heater rises out. They run front to back, so
  they print without overhangs.
- **New body `airway`:** the vent slots through the top wall. Nothing printed
  may enter it. It replaces Box1's sensor view cone. (Before the change it
  also held a grille under the can and the air gap above it.)

### Power and wiring

- **MQ-6 power:** from the shield's 5 V output pads (my call).
  - The datasheet's 5.0 V ± 0.2 V heater rules out the ESP32's VIN pin, which
    is about 4.5–4.7 V behind its diode.
  - Both shield datasheets (AZ-Delivery V3, TZT) show the 5 V outputs as
    **bare pads**: three 5V/GND pairs along the edge facing the ESP32, at
    about ¼, ½ and ¾ of its length. Two wires are soldered straight onto the
    pair nearest the USB-A end, the one closest to the module, rising toward
    the lid. Their other ends are female Duponts onto the module's VCC and
    GND pins.
  - The pad positions are `MEASURE`. A short stub for the soldered wires joins
    the shield's ghost.
  - Both datasheets say the ON/OFF switch controls only the USB output. So
    the switch turns off the ESP32, but the heater stays on. The README says
    so: to turn everything off, unplug the charger and take out the cell. A
    leak detector is meant to stay on, so the switch is only for maintenance.
- **Divider:** two 10k resistors soldered inline and covered in heat-shrink:
  - AO → R1 → junction;
  - junction → D33 (DOIT left-row pin 7);
  - junction → R2 → GND (left-row pin 14).
- The board lies pins-up, so that row is on the box's right, near the module.
- DO is not used. The module's own LED still shows its threshold.
- **Firmware:** `analogReadMilliVolts(33) * 2` is AO's voltage, as in
  MQ6Design1.
- **Charging:** a 5 V, 1 A or larger phone charger stays plugged into the
  shield's micro-USB through the left wall.
  - **A bench test before printing:** the shield must keep its outputs on
    while charging. If it can't, a different power module is needed and the
    box changes.
    - Run the ESP32 and the MQ-6 from the shield with the charger in.
    - Unplug and replug the charger; the ESP32 must stay up.
    - After a few hours plugged in, the cell's voltage must not have fallen.
  - The AZ-Delivery datasheet gives a 500 mA charge current. The load takes
    about 430 mA from the cell, so on that board the cell charges slowly, and
    stays topped up while plugged in.
- **Backup time:** about 7 hours on one 2600–3000 mAh cell. The load is about
  160 mA for the heater plus about 100 mA for the ESP32 with Wi-Fi.

### Bodies and checks

- `BODIES` in `box.scad` and the Makefile:
  - `module` (now with the wires soldered to its 5V/GND pads);
  - `esp32`;
  - `mq6`: the board, the can, the parts on the other side, the header's
    solder joints, and the header with Dupont housings and wire bend;
  - `plug_charger`, `plug_usba`, `plug_esp`;
  - `airway`.
- The clash renders, the pairwise ghost check and the lid check work as in
  Box1.
- **Fit-check plates:**
  - LEFT: the charger hole and switch slot;
  - TOP: the antenna slot and the vents;
  - BOTTOM: the sensor slot.

### README additions

- **Where to mount it:**
  - about 15–30 cm above the floor;
  - near the cylinder or stove, but not over the burner;
  - away from the sink, the kettle's steam and fresh silicone sealant (the
    datasheet).
- **First run:** leave it powered for 48 hours before trusting the readings.
  After that, allow a few minutes of warm-up at each power-on.
- It also responds to alcohol and some cooking fumes (datasheet Fig. 1), so
  a threshold set in clean air may need tuning.
- It is a hobby detector, not a certified LPG alarm.

## Left to the builder

- Exact sizes and positions of the ledges, lip, back stop, lid rib, sensor
  slot, its lid tongue and the vents, as long as:
  - every clash render is empty;
  - the anti-goals hold.
- Whether the box grows slightly to fit the module, if the 32 mm length
  needs it.
- The assumed position of the shield's 5V/GND pads.
- Preview camera settings and fit-check labels.

## Checkpoint

After the clash checks pass:
- show the previews;
- list the module and shield values still assumed:
  - board size;
  - sensor height above the board;
  - header side and how far its solder joints stand out;
  - tallest part on the component side;
  - where the shield's 5V/GND pads are.

Ask for photos of both sides of the module, as for Box2. Fold in the user's
answers, then write the README and update the root `CLAUDE.md`.

## Change after the checkpoint (2026-12-31)

The user kept the assumed values, then asked: "the MQ6 sensors wire mesh
should peek out from the wall edge".

**What changed:**
- **Slot:** the 7-slot grille is gone. A slot Ø17.9 (the cap's Ø17.3 plus
  `CLR` each side) goes through the bottom wall under the sensor.
  - It is round at the back and open toward the lid, like Box1's antenna
    slot, so the board still slides in from the front with the cap riding in
    the slot.
  - A tongue on the lid closes the slot's front. Its end is curved round the
    cap, so the opening is round.
- **Peek:** the ledges hold the board so the mesh's tip sits `MQ_PEEK` = 3 mm
  past the wall's outside face, with the sensor flush on its board. A sensor
  seated 2 mm proud pokes out 5 mm. Its base still clears the floor by
  2.5 mm.
- **`mq6` ghost:** the sensor as its base, anywhere from flush to 2 mm
  proud, then its cap through the wall.
- **`airway`:** now only the vents.

**My calls** (rulings in PLAN.md's Record):
- **The bottom wall:** the sensor already faced it, and LPG pools low.
- **3 mm:** "peek" reads as a little. Most of the cap stays inside, away
  from knocks. It is one constant.
- **The slot open toward the lid, not a closed round hole:** it keeps the
  front-loading assembly, and a closed Ø18 hole would overhang across its
  top when printed.

**Final review fixes** (the reviewer's findings, after re-grading):
- **The MQ-6 could not slide in.**
  - The cause: on the way in, the header's solder joints ran into the front
    half of the split ledge. The checks tested only the final position.
  - The fix: the front half is gone, and a finger on the lid takes the
    board's front corner. `make check` now sweeps the whole module out
    through the front and checks the sweep against the base.
- **A 20 mm board would touch the slot.**
  - The cause: such a board floats up to 1.0 mm back and 1.15 mm forward,
    and the slot cleared the cap by only 0.3 mm.
  - The fix: the slot's round end moved 1.0 mm back and the tongue's curve
    1.15 mm forward. `make check` also renders the module with a 20 mm board
    against the back stops and against the lid ribs.
