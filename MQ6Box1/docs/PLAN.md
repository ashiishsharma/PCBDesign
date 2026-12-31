# MQ6Box1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (inline, as with Box1 and Box2) to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `MQ6Box1/` builds a watertight, clash-free base and lid. They are
Box1's, with an MQ-6 gas module, can down, above a grille in the bottom wall,
in place of the VL53L0X.

**Architecture:** One `box.scad`, copied from Box1 and edited. Ghost bodies
model every module, plug and air path. `make check` intersects each ghost with
the printed parts and requires the result to be empty. The independent stdlib
checker `tools/check_stl.py` validates the meshes.

**Tech Stack:** OpenSCAD snapshot (Manifold), GNU make, Python 3 stdlib.

**Spec:** `MQ6Box1/docs/DESIGN.md` (approved 2026-12-31)

## Global Constraints

- **No git.** The repo is not a git repository: no commits, no worktree. The
  record is this plan's checkboxes, its Record section, and `make check`
  output.
- **Self-contained.** `MQ6Box1/` shares no files with the other projects.
  Nothing outside `MQ6Box1/` changes until Task 4, and then only the root
  `CLAUDE.md`.
- **Single source.** Every dimension is a named constant in `box.scad`.
  Estimates are marked `MEASURE`.
- **`BODIES` match.** `box.scad` and the Makefile list the same body names.
- **Variable order.** OpenSCAD evaluates top-level assignments in order. A
  variable used before its assignment is `undef`, with only a warning.
- **Hold at the checkpoint.** After Task 3, stop for the user's photos or
  measurements before Task 4.

## Review Focus

1. **The header's solder joints under the board.** The joints at the header
   end stick out on the sensor side. A ledge under that end must stay clear
   of them. They are in the `mq6` ghost, and a mutation test (an unsplit
   ledge) proves the check catches it.
2. **A grille that isn't really open.** The `airway` body includes the slot
   volumes through the bottom and top walls. Without the cuts, its clash
   fails; a mutation test proves it.
3. **The module's left end beside the USB-A plug.** The holder at x ≈ 28–32
   must clear the `plug_usba` ghost (x ≤ 23.3). The `plug_usba` clash covers
   it.
4. **Lid ribs at the header end.** The rib in front of the board must clear
   the header and its Dupont column. The `mq6` clash includes the lid.
5. **Fit-check labels over the new slots.** Box1's TOP label sits where the
   vents go. Check the fitcheck render.

---

### Task 1: Baseline copy

**Files:**
- Create: `MQ6Box1/{box.scad,Makefile,tools/check_stl.py,tools/test_check_stl.py}`, copied from Box1. Its Makefile already has the `clean` fix.

- [x] Copy the files. Run `make test` and `make check`.
  Expected: 11/11; `base.stl` 81.10 × 174.80 × 32.40 mm, 2622 triangles;
  `lid.stl` 796 triangles; 9 renders, all `no clash` (Box1's state).
- [x] Retitle the header comment of `box.scad` to MQ6Box1: a kitchen LPG
  detector, hung low on the wall, with the sensor looking down.
- [x] Move `CLR` and `LID_GAP` up to the box constants, beside `EPS`. The MQ-6
  placement uses them. Run `make check`. Expected: unchanged.

### Task 2: New ghosts first (RED)

**Interfaces:**
- **Produces:**
  - `mq6_ghost(g)`, in module-local axes through `qbox(p, q, h, dp, dq, dh, g)`:
    - p runs along the board, centred, with + toward the header end (+x);
    - q runs across it, centred, with + toward the lid (+z);
    - h runs up from the board's sensor-side face (+y).
  - `airway(g)`.
  - The shield's pad-wire stub, inside `module_ghost(g)`.
  - `BODIES` = `module esp32 mq6 plug_charger plug_usba plug_esp airway`, in
    `box.scad` and the Makefile.
  - Placement constants `MQ_X`, `MQ_Y`, `MQ_Z`.

- [x] **MQ-6 constants** (`MEASURE` unless from the datasheet):
  - `MQ_L` = 32, `MQ_W` = 22, `MQ_PCB_T` = 1.6;
  - `MQ_CAN_D` = 20 (datasheet base), `MQ_CAN_H` = 18.5 (datasheet 16.5,
    plus 2 in case it isn't seated flush), `MQ_CAN_P` = −2.0;
  - `MQ_PINS` = 4, `MQ_PIN_P` = 14.0 (MQ6Design1's 14 mm from centre),
    `MQ_JOINT_H` = 1.5;
  - `MQ_PARTS_P` = [−13, 11.5], `MQ_PARTS_H` = 5.0: the component-side parts,
    clear of the far-end lip and of the header;
  - `AIR_GAP` = 3.0.
- [x] **Placement:**
  - `MQ_X = IW − CLR − MQ_L / 2`, so the header end is at the right wall;
  - `MQ_Y = AIR_GAP + MQ_CAN_H`, the underside of the board;
  - `MQ_Z = ID / 2`.
- [x] **`mq6_ghost`:**
  - the PCB;
  - the can (a cylinder Ø `MQ_CAN_D`, `MQ_CAN_H` below the board, at
    p = `MQ_CAN_P`);
  - the component-side parts;
  - the header's solder joints below the board (4 × 2.54 by 2.54, centred on
    q, at p = `MQ_PIN_P`);
  - the header plus Dupont housings plus wire bend above the board
    (`HDR_T + DUPONT_L + WIRE_BEND`).
- [x] **`airway`:**
  - the space under the can, Ø `MQ_CAN_D`, from y = 0 up to the can's face;
  - the grille slots through the bottom wall;
  - the vent slots through the top wall.

  Slot constants: `SLOT_W` = 1.6 (at most 2 mm, so no finger fits),
  `SLOT_PITCH` = 3.2. The grille is 7 slots, 20 long in z, centred under the
  can. The vents are 6 slots, 18 long in z, centred over the shield column.
- [x] **Pad-wire stub** in `module_ghost`: `M_PAD_U` = `M_L` / 4 and `M_PAD_V`
  = `M_W` − 1.5 (`MEASURE`). It is 2.54 × 5.08 in footprint and 8 mm above the
  board.
- [x] **Remove `vl53_ghost` and `sensor_cone` from the bodies.** Keep the `VL_*`
  constants and Box1's VL53L0X printed parts for now.
- [x] **Run `make check`.** Expected FAIL:
  - `clash-airway`, because the walls are solid where the slots go;
  - `clash-mq6`, because Box1's VL53L0X channels sit inside the can.

### Task 3: Printed parts (GREEN), fit-check, previews

**Interfaces:**
- **Consumes:** the Task 2 ghosts and placement.
- **Produces:**
  - `mq_holder()`, in `base()`;
  - the grille and vent cuts in `wall_cuts()`;
  - the MQ-6 ribs in `lid()`.

- [x] **Remove** `vl_channels()`, the sensor window, the VL53L0X lid ribs, the
  `VL_*`, `WIN`, `VL_LIP_T` and `VL_SIDE_T` constants, and the `below` view's
  VL53L0X.
- [x] **`mq_holder()`:**
  - Ledges from the floor to `MQ_Y`, under p ∈ [−16, −14] and p ∈ [14, 16].
    The header-end ledge is split around the joints (|q| ≥ 6.5) and joins the
    right wall.
  - A back stop from z = 0 to the board's back edge.
  - A lip over the far end, `CLR` above the board, 1 mm thick.
  - Nothing over the header end.
- [x] **`wall_cuts()`:** the grille and vent slots, the same rectangles as the
  `airway` slots.
- [x] **`lid()`:** two ribs in front of the board's ends, over the ledges,
  stopping `LID_GAP` short of the board's front edge.
- [x] **Run `make check`.** Expected: 9 renders (7 bodies, ghosts, lid), all
  `no clash`; both STLs `OK` at the echoed size; no warnings in the logs.
- [x] **Mutation tests.** Each is expected to FAIL, and is then reverted:
  - no grille cut → `airway`;
  - no vent cut → `airway`;
  - an unsplit header-end ledge → `mq6`;
  - ledges 0.5 mm taller → `mq6`;
  - lip 0.5 mm lower → `mq6`.
- [x] **`make fitcheck`.** BOTTOM shows the grille; TOP shows the antenna slot
  and the vents. Move the TOP label off the vents, and look at a render.
- [x] **`make preview`.** Look at the front, below and exploded images. The
  `below` view shows the grille and the can above it.
- [x] **CHECKPOINT.** Show the previews and the remaining assumptions (the
  design's list), ask for module photos, and STOP.

### Task 3b: The mesh peeks out of the bottom wall (the user's change)

The user, after the checkpoint: "the MQ6 sensors wire mesh should peek out
from the wall edge". See DESIGN.md, "Change after the checkpoint".

- [x] **RED.** Model the sensor as the datasheet's mesh-cap package:
  - a base Ø `MQ_BASE_D` = 20, `MQ_BASE_H` = 5.3 tall;
  - a cap Ø `MQ_CAP_D` = 17.3 (16.8 + 0.5), `MQ_CAP_H` = 9.9 tall.
  - The envelope runs from the board's underside to the tip of a sensor
    seated `MQ_SEAT` = 2 proud.
  - Set `MQ_Y = MQ_BASE_H + MQ_CAP_H - WALL - MQ_PEEK`, with `MQ_PEEK` = 3.
  - `airway` keeps only the vents.

  Run `make check`. Expected: `clash-mq6` FAIL (the cap runs through the
  grille's bars). Every other render `no clash`.
- [x] **GREEN.**
  - Replace the grille with a slot Ø `MQ_HOLE_D` (= `MQ_CAP_D` + 2 `CLR`).
    It is round at the back and open toward the lid, like Box1's antenna
    slot, so the board still slides in from the front. Nothing overhangs
    when printed.
  - A lid tongue closes the slot's front. Its end is curved round the cap.

  Run `make`. Expected: all renders `no clash`, no warnings.
- [x] **Mutations**, each expected to FAIL in `mq6` unless stated:
  - no slot;
  - slot narrower than the cap;
  - a tongue with no curve;
  - `MQ_PEEK` = 6, which puts the base into the floor;
  - `MQ_SPLIT` = 0;
  - no vents → `airway`.
- [x] `make fitcheck` and `make preview`. BOTTOM shows the slot. The `below`
  view shows the lid on, with the mesh poking out.

### Task 4: After the checkpoint

- [x] Apply the photos or measurements. Run `make clean`, `make`,
  `make fitcheck`, `make test` and `make preview`. Everything must be `OK`.
- [x] Write `MQ6Box1/README.md`, modelled on Box1's. It adds:
  - where to mount it;
  - the 48 h first run and the warm-up;
  - the bench power test before printing;
  - that the switch cuts only the ESP32;
  - the wiring, with the soldered pad wires and the inline divider
    (D33, GND pin 14), and `analogReadMilliVolts(33) * 2`;
  - PETG, and no silicone near the sensor;
  - that this is not a certified alarm.
- [x] Update the root `CLAUDE.md`:
  - six projects;
  - an MQ6Box1 section with its expected clean state;
  - the shared-tooling rule covering three boxes.
- [x] Final review by a fresh reviewer. Fix Critical and Important findings
  RED → GREEN, and record the rulings and deferred minors below.

## Record

**Pre-flight:** Task 3 consumes what Task 2 produces (`mq6`/`airway` ghosts,
`MQ_X`/`MQ_Y`/`MQ_Z`); no conflicts. No git, so this section is the ledger.

- **Task 1:** complete. 11/11 tests; 9/9 renders `no clash`; base 81.10 ×
  174.80 × 32.40 mm, 2622 triangles; lid 796 (Box1's state). Unchanged after
  the retitle and moving `CLR`/`LID_GAP` up; no warnings.
- **Task 2:** complete (RED as expected). `clash-mq6` FAIL: Box1's VL53L0X
  channel inside the can (x 35.4–38.6, y 3.05–4.0). `clash-airway` FAIL: solid
  walls at the grille and vents. Other renders `no clash`; no warnings.
- **Task 3:** complete (GREEN). 9/9 renders `no clash`; base 81.10 × 174.80 ×
  32.40 mm, 2864 triangles, 59.9 cm³; lid 81.10 × 150.80 × 24.65 mm, 796
  triangles; fit-check 105.50 × 108.40 × 1.20 mm, 2738 triangles; no warnings.
  The 5 mutations each FAIL in the expected body:
  - no grille → `airway`, x 33.65–54.35 in the bottom wall;
  - no vents → `airway`, in the top wall;
  - unsplit ledge → `mq6`, at the header joints;
  - ledge +0.5 → `mq6`;
  - lip −0.5 → `mq6`.
- **Task 3: Ruling:** the fit-check TOP label stays where Box1 put it. The
  render shows it 1.4 mm below the vent slots' ends, not on them. Cost if
  wrong: a crowded label on the test print, nothing else.
- **Checkpoint shown 2026-12-31;** waiting for module photos or measurements.
- **The user kept the assumed values.** Clean rebuild: all `OK`.
  - base 2864 triangles, lid 796, fit-check 2738;
  - 9/9 `no clash`, 11/11 tests, no warnings.
- **New requirement during Task 4:** "the MQ6 sensors wire mesh should peek
  out from the wall edge". Added Task 3b; README and `CLAUDE.md` wait for it.
- **Task 3b: Ruling:** the mesh pokes out of the **bottom** wall, through a
  slot open toward the lid and closed by a lid tongue.
  - Why: the sensor already faces down, LPG pools low, and it is Box1's
    antenna-slot pattern. The board still slides in from the front, and the
    slot prints without the overhang a closed Ø18 hole would have.
  - Cost if wrong: if the user meant another wall, the sensor moves and the
    holder changes.
- **Task 3b: Ruling:** `MQ_PEEK` = 3 mm with the sensor flush, so 5 mm if it
  sits 2 mm proud.
  - Why: "peek" reads as a little. Most of the cap stays inside, out of the
    way of knocks.
  - Cost if wrong: one constant.
- **Task 3b: finding:** the datasheet's 16.5 mm height and Ø16.8 are the
  metal-can package (lower drawing). The module carries the mesh-cap
  package (upper drawing), dimensioned only 23 ± 0.3 overall. Scaled from
  it: base Ø20 × 5.3, cap ≤ Ø17.3 × 9.9.
- **Task 3b:** complete.
  - **RED:** only `clash-mq6` FAILs, where the cap runs through the grille's
    bars (x 35.40–52.60, y −2.40–0).
  - **GREEN:** 9/9 renders `no clash`, 11/11 tests, no warnings.
    - base 81.10 × 174.80 × 32.40 mm, 2814 triangles, 58.1 cm³;
    - lid 81.10 × 150.80 × 24.65 mm, 872 triangles;
    - fit-check 105.50 × 108.40 × 1.20 mm, 2692 triangles.
  - **Mutations,** each FAILs in the expected body:
    - `mq6`: no slot; slot Ø16.9; tongue with no curve; `MQ_PEEK` = 6 (base
      0.45 mm into the floor); `MQ_SPLIT` = 0; ledge +0.5; lip −0.5;
    - `airway`: no vents.
  - `MQ_PEEK` = 0 stops the render at its assert.
  - The `below` preview is now an angled view with the lid on, showing the
    mesh out of its slot.
- **Task 4:** README and root `CLAUDE.md` written for the design with the mesh
  out. Clean rebuild: all `OK`.
  - base 2814 triangles, lid 872, fit-check 2692;
  - 9/9 `no clash`, 11/11 tests, previews written, no warnings.
- **Final review:** a fresh reviewer (opus).
  - Its build matched the expected state.
  - Focus items 1–5 check out in the final position.
  - The rulings so far (TOP label, bottom wall, 3 mm peek) were judged sound.
- **Final: fixed C1 (Critical): the MQ-6 could not slide in.** The header's
  joints hit the front half of the split ledge on the way in.
  - New check `clash-slide`: the `mq6` ghost swept out through the front in
    2 mm steps, against the base.
  - RED: x 60–61.22, y 8.35–9.75, z 21.5–26. GREEN once the front half was
    removed and a lid finger under the board's front corner was added.
  - The fix also removes the reviewer's M1 (that ledge overhung in print).
- **Final: fixed I1 (Important): a 20 mm board would touch the slot.**
  - New variants `MQ_GHOST` = `back` and `front`: a board `MQ_W_MIN` wide,
    against the back stops or against the lid ribs. `make check` renders
    `mq6` and `ghosts` for each.
  - RED: the cap in the slot's round end (`back`), and in the tongue (`front`).
  - GREEN once the round end moved back `MQ_FLOAT_B` = 1.0 and the tongue's
    curve forward `MQ_FLOAT_F` = 1.15.
- **Final: fixed M4, re-graded Important.** The fit-check's MQ-6 instruction
  named an inner edge the BOTTOM plate doesn't have, and the fit check is the
  step that catches a misplaced slot. `MQ_L` now carries a ★. These are
  README fixes with no test; I checked them against the fit-check render.
- **Suite after the fix pass:**
  - 14/14 renders `no clash`, 11/11 tests, no warnings;
  - base 2798 triangles, lid 884, fit-check 2692.
  - 13/13 mutations FAIL in the expected render: no slot, narrow slot, flat
    tongue, `MQ_PEEK` 6, `MQ_SPLIT` 0, ledge +0.5, lip −0.5, finger up, finger
    back → `mq6`; slot end not moved → `back`; tongue curve not moved →
    `front`; front ledge → `slide`; no vents → `airway`.
- **Final: Ruling:** M2 (the Ø20 base "not dimensioned") needs no change.
  - Why: page 2, Fig. 3 dimensions the base as 20 mm; the reviewer read only
    page 1.
  - Cost if wrong: none to the geometry; `MQ_BASE_D` sets no hole.
- **Final: Ruling:** the shield's switch cutting only USB, and the bare 5 V
  pads, stand.
  - Why: both shield datasheets say so (DESIGN.md, Power), and the README's
    bench test checks it before printing.
  - Cost if wrong: found at the bench test, before any print.
- **Final: Ruling:** the real module's layout stays as assumed.
  - Why: the user kept the assumed values, and the fit-check print tests the
    slot against the real module.
  - Cost if wrong: a reprint of the base.
- **Final: Ruling:** the mesh's taper is moot after I1's fix.
  - Why: the slot clears the full-width cap envelope for every allowed board.
  - Cost if wrong: none.
- **Final: Ruling:** the cell held at 4.2 V in a warm box needs no change.
  - Why: the heater warms the box by a few degrees; the cell ages somewhat
    faster but keeps working.
  - Cost if wrong: less backup time in a power cut after months; repeating
    the README's unplug test shows it.
- **Final: Ruling:** the divider back-feeding about 0.4 mA into GPIO33 while
  the switch has the ESP32 off is harmless.
  - Why: well within an ESP32 pin's injection limit, and only in the
    maintenance state.
  - Cost if wrong: none expected.
- **Final: minor (deferred):** stale wording.
  - DESIGN.md line 3 still says "Draft … Not yet approved".
  - PLAN.md's summary (lines 5–7) still describes the grille.
  - `box.scad` still says "tank wall" (frame comment) and "sensor's view"
    (wall-tab comment).
- **Final: minor (deferred):** the cap is modelled as a Ø17.3 cylinder for its
  whole height. The real gap round the tapered mesh is larger than the
  README's "0.3 mm each side".
- **Final: minor (deferred):** the tongue's tips either side of its curve are
  1.2 × 2.4 mm: they print, but they are fragile.
- **Final: minor (deferred):** the buy list dropped Box1's cable note: 15 cm is
  too short, and 25 cm fits with a loop below the ESP32.
