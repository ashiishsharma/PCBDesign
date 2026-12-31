# VL53L0XBox2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (inline, as with Box1) to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `VL53L0XBox2/` builds a watertight, clash-free base and lid. They are
Box1's with a 38-pin ESP32-WROOM-32UE board, and an SMA-to-IPEX pigtail through
the top wall.

**Architecture:** One `box.scad`, copied from Box1 and edited. Ghost bodies
model every module, plug and the pigtail. `make check` intersects each ghost
with the printed parts and requires the result to be empty. The independent
stdlib checker `tools/check_stl.py` validates the meshes.

**Tech Stack:** OpenSCAD snapshot 2026.12.29 (Manifold), GNU make, Python 3
stdlib.

**Spec:** `VL53L0XBox2/docs/DESIGN.md`

## Global Constraints

- **No git.** The repo is not a git repository: no commits, no worktree. The
  progress record is this plan's checkboxes, plus `make check` output.
- **Self-contained.** `VL53L0XBox2/` shares no files with `VL53L0XBox1/`, and
  no file outside `VL53L0XBox2/` changes until Task 4. In Task 4 only the root
  `CLAUDE.md` changes.
- **Single source.** Every dimension is a named constant in `box.scad`.
  Estimates are marked `MEASURE`.
- **Hold at the checkpoint.** After Task 3, stop for the user's approval and
  measurements before Task 4.

## Review Focus

1. **The U.FL plug inside the module ghost.** If the module is modelled as a
   full 18 × 19.2 × 3.2 box, the plug overlaps it and `clash_ghosts` fails.
   The can must leave the notch.
2. **A top corner block in the pigtail's path.** The block on the IPEX side
   must stay clear of the cable run (a ≈ −5.73 ± 2).
3. **The SMA hole is a cut, not a clearance.** If the hole is smaller than the
   thread, the `pigtail` clash must fail. A mutation test proves this.
4. **Pads that are too tall.** A pad above the can or USB face must fail the
   `esp32` clash. A mutation test proves this.
5. **The antenna and nut outside the box.** They must clear the top tab and the
   lid ears. The outside part of the `pigtail` ghost covers this.

---

### Task 1: Baseline copy

**Files:** `VL53L0XBox2/{box.scad,Makefile,tools/*}`, already copied from Box1.

- [x] Run `make test` and `make check` on the unchanged copy.
  Expected: 11/11 tests; every check `OK`, the same as Box1.
- [x] Retitle the header comment of `box.scad` to VL53L0XBox2.

### Task 2: New ghosts first (RED)

**Interfaces:**
- **Produces:**
  - `esp32_ghost(g)` for the 38-pin WROOM-32UE board;
  - `pigtail(g)`;
  - `BODIES` gains `"pigtail"`, in `box.scad` and the Makefile;
  - placement constants `E_TOP_ROOM`, `SMA_X`, `SMA_Z`, `UFL_A`, `UFL_B`.

- [x] **ESP32 constants:**
  - `E_L` = 55, `E_W` = 28, `E_ROW` = 25.4, `E_PIN1` = (55 − 18·2.54)/2;
  - `WROOM` = [18, 19.2, 3.2], with the can notch 6.1 × 5.05 and the U.FL at
    3.27 / 3.07;
  - `E_Y0` = `IH` − `E_TOP_ROOM` − `E_L`.
- [x] **ESP32 ghost:**
  - PCB;
  - module PCB plus the can (with the notch);
  - the back-parts ghost, split around the USB socket;
  - the USB socket;
  - 19-pin header plus Dupont columns.
- [x] **Pigtail ghost:**
  - mated U.FL plug;
  - cable run;
  - loop room above the board;
  - SMA inner body;
  - outside thread, nut room and antenna base.
- [x] **Run `make check` with Box1's printed parts still in place.**
  Expected FAIL, at least `clash-pigtail` (no SMA hole in the top wall) and
  `clash-esp32` (Box1's rails sit under the new board).

### Task 3: Printed parts (GREEN), fit-check, previews

**Interfaces:**
- **Consumes:** the Task 2 ghosts.
- **Produces:**
  - `esp_supports()`: the pads and corner blocks;
  - `wall_cuts()`: adds the SMA hole and drops the T-slot;
  - `lid()`: loses the tongue and gains the module-end rib.

- [x] Remove the T-slot and the tongue. Add the SMA hole (with the optional
  `SMA_FLAT`), the pads, the four corner blocks, and the two ESP32 lid ribs.
- [x] **Run `make check`.** Expected: every body `no clash`, including
  `pigtail`; ghosts and lid `no clash`; both STLs `OK` with the echoed size.
- [x] **Mutation tests**, each expected to FAIL and then be reverted:
  - `SMA_HOLE` = 5 → `pigtail`;
  - pad 0.5 mm too tall → `esp32`;
  - `CLR` = −0.5 → `esp32`;
  - `E_TOP_ROOM` = 8 → `pigtail` or ghosts.
- [x] **`make fitcheck`.** The TOP plate shows the SMA hole. Check the label
  placement in a render.
- [x] **`make preview`.** Look at the front, below and exploded images.
- [x] **CHECKPOINT.** Show the previews and the measurement table, then STOP.

### Task 4: After approval

- [x] Apply the measurements, then run `make`, `make fitcheck`, `make test` and
  `make preview`. Everything must be `OK`.
- [x] Write `VL53L0XBox2/README.md`, modelled on Box1's. It covers the pigtail
  fitting order, the antenna note (≤ 2.33 dBi certified, U.FL mating cycles)
  and the 38-pin wiring.
- [x] Add a Box2 section to the root `CLAUDE.md`, with its expected clean
  state.

## Record

**All tasks done on 2026-12-30.**
- **Task 1:** 11/11 tests; the baseline matched Box1.
- **Task 2:** RED. `clash-pigtail` failed in the top wall, against Box1's
  tongue. `clash-esp32` passed, because Box1's edge rails go to zero width at
  this board's size.
- **Task 3:** GREEN, then 5/5 mutations failed as expected. The
  `E_TOP_ROOM` = 8 mutation is caught by `pigtail`, not by the pairwise ghost
  check.
- **Checkpoint:** the user approved, kept the assumed values, and sent photos.
- **Task 4:** done. See the ruling on `E_TOP_ROOM` below.

**Rulings:**
- **`E_TOP_ROOM` is now derived** (`SMA_IN_L + SMA_SLEEVE[1] + CABLE_BEND +
  E_STOP_L` = 34 mm), instead of the spec's 18 mm.
  - Why: the photos show a stiff heat-shrink sleeve behind the jack. With the
    sleeve modelled and 18 mm of room, `clash-pigtail` failed against the
    module-end lid rib (RED). With the derived room it passes (GREEN).
  - Cost if wrong: the ESP32 sits up to 16 mm lower than it needs to, which is
    harmless. The box size is unchanged, because the shield sets it.
- **`E_MICRO` keeps the envelope that also fits Type-C**, though the photos
  show micro-USB.
  - Why: the user asked to keep the assumed values.
  - Cost if wrong: the USB pad may sit about 0.2 mm short of the real socket.
    The lid rib takes that up.
- **No git.** There are no commits, worktree or ledger scripts. This plan's
  checkboxes and the `make check` output are the record.

**Final review** (fresh reviewer, 7 findings). Fixed in one pass, each RED →
GREEN, then 22/22 renders empty and 11/11 tests:
- **Board length (important).** The photos, with the pin pitch as the scale,
  give 49–51 mm, not 55. Fixed: `E_L` = 51, `E_PIN1` = 2.0 (its own constant),
  `E_L_MIN` = 48.5, and three more ESP32 ghosts in `make check` (`E_GHOST`:
  long, short_low, short_high). RED: `short_low-pigtail` (the IPEX plug on the
  can pad) and `short_high-plug_esp` (the USB plug on the USB pad and rib).
- **End stops had no lengthwise clearance (important).** Fixed: the stops sit
  `CLR` past the board's ends, and `E_TOP_ROOM` includes it. RED: `long-esp32`.
- **The USB-end lid rib sat on the micro-USB shell legs' solder joints
  (important).** Fixed: the joints are in the ghost (photo 7), and the rib is
  4 mm wide, between them. RED: `clash-esp32`.
- **Fixed in passing, because the files were being edited anyway:** the
  wiring is Design4's signal pins with GND on pin 14, not Design4's map
  (README, DESIGN, CLAUDE.md); the Makefile's check comment named the removed
  tongue.
- **Found while verifying:** `make clean` left the STLs, so a following
  `make` skipped them and `check` found no build logs. `clean` now removes
  them, in both boxes (shared tooling). Box1 rebuilt unchanged.
- Mutations, each seen to FAIL: Box2's old can pad, a 10 mm USB-end rib, stops
  at the board's ends, the USB pad or rib at b = 1, the pigtail room without
  `CLR`; a misspelt `E_GHOST` stops the render.

**Rulings:**
- **`E_L` = 51 from the photos**, although the user asked to keep the assumed
  values.
  - Why: the user also asked to fold the photo findings in, and the photos
    contradict 55 mm by 4–6 mm. A 55 mm box would let the board slide that far
    and leave the module-end rib off its end.
  - Cost if wrong: a board over 51.6 mm doesn't fit, and the base needs
    reprinting with the right `E_L`. The README asks for this one measurement.
- **The box takes 48.5–51.6 mm**, instead of a single length.
  - Why: the two photo estimates differ by 2 mm, and the user isn't measuring.
  - Cost if wrong: a 48.5 mm board can slide 3 mm lengthwise. That's harmless
    in a still tank.
- **The ribs' hold is not checked.** A clash render can't show that a rib
  still presses on the board, so the module-end rib's position comes from
  `E_L_MIN` by construction.
  - Cost if wrong: on a board shorter than 48.5 mm, that rib misses the end.
- **The shell legs' joint sizes are estimated** from photo 7
  (2.2 × 2.6 × 1.5 mm, ±3.9 at 1.4 and 5.5).
  - Cost if wrong: if the joints sit within 2 mm of the centre line, the 4 mm
    rib meets them, and the lid won't close fully.

**Deferred minors:**
- `SMA_FLAT` makes a single flat, `SMA_FLAT` / 2 from the centre. Its comment
  says "across the flat", which is ambiguous for a double-D thread. It is 0
  (no flat), so the hole is round today.
- Assembly order: the README bolts the jack (step 6) before clicking on the
  IPEX plug (step 7). The reviewer suggests clicking the plug on at the bench
  first. Both work with a 10 cm cable.
