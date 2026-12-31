# MQ6Design1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generate a placement-only, single-sided KiCad carrier PCB (about
67 × 70 mm) holding an ESP32 DevKit 30-pin, an MQ-6 breakout module, a
10k/10k divider and a 5 V input header. All KiCad files come from Python.
A to-scale block diagram is shown before the board is generated.

**Architecture:** Copy `../VL53L0XDesign4/` into `MQ6Design1/`. It already
has `HAND_WIRES`, `esp_pin_y()`, rotation-aware labels and the
wire-crossing check, and its ESP32 footprint is generic in
`ESP_PINS_PER_ROW`. Then swap in Design3's 30-pin pinout, add the MQ-6 module
and axial-resistor footprints, and rewrite the netlist, schematic sheet and
block diagram for this board.

**Tech Stack:** Python 3 stdlib only; `make`; KiCad 10 `kicad-cli` for
ERC/DRC/plots; `qlmanage`/`sips` for JPEGs.

**Spec:** `MQ6Design1/docs/DESIGN.md` (approved; the builder's calls for
resistor and J1 placement and GPIO33 are recorded there).

## Global Constraints

- Not a git repository: no commit steps.
- Stdlib-only Python.
- Every dimension lives in `tools/params.py`.
- Generated files are never hand-edited.
- `PLACEMENT_ONLY = True`: no tracks, zones or wire links. Copper on B.Cu only.
- Footprint/symbol library name stays `PowerPack`; lib_id `PowerPack:<name>`.
- ESP32: 30-pin DOIT V1 pinout. **Left row fixed** (faces M1). **Right row
  dual-position**, 22.86 / 25.40 mm.
- Nets: `+5V`, `GND`, `MQ_AO`, `MQ_ADC`. M1 DO is unconnected. No U1 pad
  may be on `MQ_AO`.
- Divider: R1 = R2 = 10 kΩ, AO → R1 → midpoint → R2 → GND, midpoint →
  U1 pin 7 (D33, GPIO33).
- Hand-wires: none cross, and none passes within `P.CLEARANCE` (0.30 mm)
  of a pad other than its own two ends.
- Firmware note on silk and docs: `analogReadMilliVolts(33) * 2`.

## Review Focus

- **The module's pin order differs** (for example, printed AO DO GND VCC).
  Changing `MQ_PINS` must re-derive the M1 netmap and `HAND_WIRES` by pin
  name. `make block` then either passes or fails loudly on a crossing; it
  never mis-nets silently. Tested in Task 4.
- **The module is bigger than the estimate** (for example, Joy-it's
  41 × 25 mm). Editing `MQ_BODY_W` / `MQ_BODY_L` must move M1, the
  resistors, U1 and the board width through derived placements. `make check`
  must then pass or name the collision. Tested in Task 4.
- **5 V reaching the ESP32.** A wire or netmap that puts U1 on `MQ_AO` must
  fail generation. Asserted in `check_hand_wires()` (Task 3).
- **A net left unwired.** Every net's pads must be joined by
  `HAND_WIRES`, except pads joined on the module (U1 14 ↔ 29). Union-find
  in Task 3 has a negative test.
- **Silkscreen collisions.** The checkers can't see them. Inspect
  `kicad-layout.jpg` in Task 5.

---

### Task 1: Scaffold and parameters

**Files:**
- Create `MQ6Design1/` from Design4: `tools/*.py`, `Makefile`,
  `fp-lib-table`, `sym-lib-table`, `.gitignore`, and
  `VL53L0XDesign4.kicad_pro` → `MQ6Design1.kicad_pro`. Replace
  `VL53L0XDesign4` → `MQ6Design1` in all of them.
- Modify `tools/params.py`.

**Interfaces — Produces (params.py):**
- `BOARD_W = 67.0`, `BOARD_H = 70.0`, `ROW_Y = 33.0`, `esp_pin_y(pin)`.
  `esp_pin_y` stays generic in `ESP_PINS_PER_ROW`.
- ESP32, from Design3: `ESP_PINS_PER_ROW = 15`, `ESP_BODY_W = 28.3`,
  `ESP_BODY_L = 51.5`, and DOIT `ESP_LEFT` / `ESP_RIGHT`.
- MQ-6 module:
  - `MQ_BODY_W = 22.0`, `MQ_BODY_L = 32.0`
  - `MQ_PINS = ["VCC", "GND", "DO", "AO"]`
  - `MQ_PIN_ROW_Y = 14.0` (local; +y toward the header end)
  - `MQ_CAN_D = 20.0`, `MQ_CAN_Y = -2.0`
- Resistors: `R_PITCH = 10.16`, `R_PAD_D = 1.6`, `R_DRILL = 0.8`,
  `R_BODY_L = 6.3`, `R_BODY_D = 2.5`, `R_SPACING = 3.2`, `R_VALUE = "10k"`.
- `ADC_PIN = 7` (D33).
- Placements, derived in this order:
  - `POS_J1 = (x of M1's DO pad, mean(esp_pin_y(14), esp_pin_y(15)), 90)`.
  - `POS_M1`: x = 14.0. y = J1 y − (PITCH + 0.25) − 0.5 − (MQ_BODY_L/2 + 0.25).
    Rotation 0.
  - `POS_R1 = (M1 courtyard right + 0.25 + R half-courtyard, header_y − 2 − R_PITCH/2, 90)`.
  - `POS_R2 = (R1 x + R_SPACING, same y, 270)`.
  - `POS_U1 = (R2 x + R half-courtyard + 0.4 + U1 left courtyard, ROW_Y, 0)`.
  - `MOUNT_HOLES = [(4, 3.5), (W-4, 3.5), (4, 66.5), (W-4, 66.5)]`.
- `NET_WIDTH = {"GND": 0.8, "+5V": 1.0, "MQ_AO": 0.35, "MQ_ADC": 0.35}`.
- `ROUTE_ORDER = ["MQ_AO", "MQ_ADC", "GND", "+5V"]`.

- [ ] **Step 1:** Copy and rename as listed. `grep -r VL53L0XDesign4 MQ6Design1` → no output.
- [ ] **Step 2:** Rewrite `params.py` with the values above. Remove the `VL_*`
  constants, and update the header comments for this board.
- [ ] **Step 3:** Verify the numbers:
  `python3 -c "import params as P; print(P.POS_U1, P.POS_M1, P.POS_J1, P.POS_R1, P.POS_R2)"`
  from `tools/`. Expected ≈ `(46.5, 33.0, 0) (14.0, 29.97, 0) (15.27, 49.51, 90) (27.0, 36.89, 90) (30.2, 36.89, 270)`.

### Task 2: Footprints

**Files:** Modify `tools/parts.py`, `tools/gen_board.py` (only the
`COMPONENTS` footprint keys, so the import works).

**Interfaces — Produces:**
- **`esp32_devkit30()`:** Design4's `esp32_devkit38()` renamed; the body is
  unchanged.
  - Footprint `ESP32_DevKit30_DualRow`; pads 1–15 left, 16–30 right (dual).
- **`mq6_module()`:** footprint `MQ6_Module`.
  - 4 header pads at x = (i − 1.5)·PITCH, y = `MQ_PIN_ROW_Y`; pad 1 square;
    numbers follow `MQ_PINS`.
  - Silk body rect `MQ_BODY_W × MQ_BODY_L`.
  - Sensor can: a 36-segment silk polygon of diameter `MQ_CAN_D` at
    (0, `MQ_CAN_Y`), drawn with `Line`s so every renderer shows it.
  - "MQ-6" text inside the can.
  - Pin-name labels 1.6 mm above each pad, angle cancelling `POS_M1[2]`.
  - Courtyard; `ref_offset = (0, -(MQ_BODY_L/2 + 1.5))`.
- **`resistor_axial()`:** footprint `R_Axial_P10.16mm`.
  - Pads at x = ±`R_PITCH/2`; pad 1 square; `R_PAD_D` / `R_DRILL`.
  - Silk body rect `R_BODY_L × R_BODY_D` with lead lines.
  - `R_VALUE` text in the body.
  - Courtyard ±(R_PITCH/2 + R_PAD_D/2) × ±R_BODY_D/2.
  - `ref_offset = (-7.6, 0)`: the reference lands below R1 (rot 90) and
    above R2 (rot 270), more than 4 mm apart.
- **`header_1x02()`:** as in Design4, but `ref_offset = (-4.6, 0)`, so at
  rotation 90 the reference prints *below* J1, clear of M1.
- **`ALL`:** `MountingHole`, `ESP32_DevKit30_DualRow`, `MQ6_Module`,
  `R_Axial_P10.16mm`, `PinHeader_1x02_P2.54mm`, `WireLink_10mm`.
- Remove `vl53l0x()` and `esp32_devkit38()`.

- [ ] **Step 1:** Implement the footprints above.
- [ ] **Step 2:** `python3 tools/gen_footprints.py` writes exactly 6
  `.kicad_mod` files, including `MQ6_Module` and `R_Axial_P10.16mm`.

### Task 3: Netlist and hand-wire validation

**Files:** Modify `tools/gen_board.py` and `tools/render_svg.py`
(`NET_COLOR` gains `MQ_AO` and `MQ_ADC`; the VL53L0X nets are dropped).

**Interfaces:**
- Consumes the Task 1 params and the Task 2 footprints.
- Produces:
  - `COMPONENTS` with U1, M1, R1, R2, J1:
    - U1 `{"7": "MQ_ADC", "14": "GND", "15": "+5V", "29": "GND"}`.
    - M1: `{pad(n): net}` built from `MQ_PINS` by name:
      `VCC → +5V`, `GND → GND`, `AO → MQ_AO`. DO has no net.
    - R1 `{"1": "MQ_AO", "2": "MQ_ADC"}`; R2 `{"1": "MQ_ADC", "2": "GND"}`.
    - J1 `{"1": "+5V", "2": "GND"}`.
  - `HAND_WIRES` (M1 pads looked up by pin name), 8 wires:
    - M1.VCC → J1.1 and M1.GND → J1.2
    - J1.1 → U1.15 and J1.2 → U1.14
    - M1.AO → R1.1
    - R1.2 → R2.1, then R2.1 → U1.7
    - R2.2 → U1.14
  - `JOINED_ON_MODULE = [("U1", "14"), ("U1", "29")]`.
  - `check_hand_wires()`:
    - each wire joins two pads of one net;
    - union-find over `(ref, pad)` per net, with `JOINED_ON_MODULE` pre-merged:
      every netted pad is reached;
    - no U1 pad is on `MQ_AO`.

    Each failure raises `AssertionError` naming the net or wire.
  - `TITLE = "MQ6Design1 - PLACEMENT ONLY, no interconnect"`.
  - `SILK_NOTES`:
    - `"MQ-6 AO/2 -> GPIO33   analogReadMilliVolts(33) * 2"`
    - `"J1 = 5V in to VIN.  Do not power from J1 and USB at once"`

- [ ] **Step 1: Negative tests first.**
  - Write `scratchpad/mq6/neg.py`. It imports `gen_board`, mutates a copy
    of `HAND_WIRES`, and expects `AssertionError` in three cases:
    - drop `R2.2 → U1.14` → "GND" unconnected;
    - add `(("M1", "4"), ("U1", "7"))` → net mismatch;
    - put U1 pad 4 on `MQ_AO` → the 5 V guard.
  - Run it: it fails, because `check_hand_wires` is still the Design4
    version.
- [ ] **Step 2:** Implement the above.
- [ ] **Step 3:** Run `neg.py`: all three raise. Then `python3 tools/gen_board.py` →
  `9 footprints, 59 pads`, and `python3 tools/check_board.py` → `OK`,
  `59 pads, 0 segments, 9 courtyards`.

### Task 4: Block diagram, then CHECKPOINT

**Files:** Modify `tools/render_block.py`.

**Interfaces:**
- Consumes `COMPONENTS`, `HAND_WIRES` and the params.
- `hand_wire_segments` / `check_hand_wires` (the geometric check) are kept
  from Design4.

- [ ] **Step 1: Functional panel.** It shows:
  - an M1 box with VCC, GND, DO ("not connected") and AO;
  - a divider block "R1 10k / R2 10k, AO ÷ 2";
  - a U1 box with VIN (15), GND (14) and D33 (7);
  - J1 and micro-USB feeding VIN;
  - the notes, including the firmware line built from `ADC_PIN`, and the
    24 h burn-in.
- [ ] **Step 2: Arrangement panel.**
  - Pin labels for M1 (names), U1 netted pins, J1, and resistor value
    captions.
  - Captions:
    - M1: "M1 MQ-6 module" and "22 x 32 mm (est.)";
    - U1: "U1 ESP32 DevKit 30-pin".
  - A gap dimension between the M1 and U1 bodies; the caption line says
    "U1 right row: holes at 0.9" and 1.0"".
- [ ] **Step 3:** Run `make block`. Expected: `8 hand-wires, none crossing; closest
  pass 0.77 mm`, and `docs/block-diagram.jpg` written. View it and fix
  any label collisions.
- [ ] **Step 4: Review-focus tests** in a scratch copy of the project.
  - Reverse `MQ_PINS`: `make block` either passes or exits non-zero with a
    "crosses" or "passes" message. Record which.
  - Set `MQ_BODY_W = 25, MQ_BODY_L = 41` with `BOARD_W` widened to match:
    `make && make check` passes or names a collision.
- [ ] **Step 5: CHECKPOINT.** Show the user `docs/block-diagram.jpg`, plus a
  trial `make` + `make kicad-check` run in the scratchpad. **Stop for
  approval.**

### Task 5: Schematic and full verification (after approval)

**Files:** Modify `tools/gen_sch.py`.

**Interfaces — Produces:**
- Symbols:
  - `ESP32_DevKit30` (`PowerPack:ESP32_DevKit30_DualRow`);
  - `MQ6_Module` (4 pins, named from `MQ_PINS`);
  - `R` (`PowerPack:R_Axial_P10.16mm`, pins 1–2);
  - `Conn_1x02`.
- `SHEET` places U1, M1, R1, R2 and J1 on A3.
- `NOTES`: title, placement-only, power, the ADC/firmware line, and the
  board size.

- [ ] **Step 1:** Implement the above.
- [ ] **Step 2:** Run `make`. Expected:
  - `check_board` OK: 59 pads, 0 segments, 9 courtyards, 4 nets open;
  - `check_sch` OK: **13** connected pins, netlists identical.
- [ ] **Step 3:** Run `make kicad-check`. Expected:
  - ERC: 0 violations;
  - DRC: 0 violations, **10 unconnected** (+5V 2, GND 5, MQ_AO 1, MQ_ADC 2);
  - `drc --severity-all`: only `text_height`.
- [ ] **Step 4:** Run `make jpeg` and view `kicad-layout.jpg`. Expect no silk
  collisions (refs, J1 labels, M1 pin labels, can text). Fix and re-run if
  there are any.

### Task 6: Fabrication outputs and docs

**Files:**
- Create `README.md`, `docs/ASSEMBLY.md`, `ORDERING.md`, the gerber zip and
  `fitcheck.pdf`.
- Modify the `Makefile` fitcheck comment (67 × 70) and the root `CLAUDE.md`.

- [ ] **Step 1: Gerbers.** Run `make gerbers`. Expected drill file:
  - 51 × 1.00 mm plated;
  - 4 × 0.80 mm plated;
  - 4 × 2.70 mm non-plated;
  - outline 67 × 70 mm.

  Then zip the five fab files (no `.gbrjob`) into
  `gerbers/MQ6Design1-gerbers.zip`; `unzip -t` OK.
- [ ] **Step 2: Fit-check print.** Run `make fitcheck.pdf`, rasterise it at
  300 dpi and measure. Expected: centred, outline line-to-line within 2 px
  of 67 × 70.
- [ ] **Step 3: Docs.** Write them modelled on Design4's, with actual results:
  - `README.md`: board summary, build, firmware, state table, design notes.
  - `ASSEMBLY.md`:
    - wire list (8 wires) and divider explanation;
    - power (heater 150 mA) and the 24 h burn-in;
    - dual-position row and fit-check constants (`MQ_*`);
    - verification and assembly order;
    - module support (socket plus a spacer under the far end).
  - `ORDERING.md`:
    - zip, form settings and remarks;
    - preview checks (hole counts above, 67 × 70);
    - parts to buy: 2 × 1×15 female, 1 × 1×4 female, 2 × 10 kΩ ¼ W axial,
      1 × 1×2 male, M2.5 × 4, 30 AWG wire.
- [ ] **Step 4: Root `CLAUDE.md`.** Three projects: add MQ6Design1 to the
  table and the expected-state table.
- [ ] **Step 5:** `make check` in both VL53L0X folders still prints OK, so
  they are untouched.
