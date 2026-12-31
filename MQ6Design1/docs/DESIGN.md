# MQ6Design1 — design (approved 2026-12-24)

## Intent

A carrier PCB holding an **ESP32 DevKit 30-pin** and a common **MQ-6 gas
sensor breakout module** (4 pins: VCC, GND, DO, AO) next to each other, so
the ESP32 can read the sensor's gas level. The user asked for the two to be
adjacent, and for a block diagram of the arrangement to be shown and approved
before the PCB is finalised.

## Approaches

| Approach | Trade-off | Outcome |
|---|---|---|
| **A. Placement-only, hand-wired back** | Holes, outline, silkscreen; no copper interconnect. A module size or pin-order surprise costs a rewire, not a new board. More soldering. | **Chosen by the user** |
| B. Routed single-sided copper | Less hand work, better for several boards; a mismatch means a new board, and the router is untested on these layouts. | Not chosen |

How the sensor's analog output reaches the ESP32:

| Option | Trade-off | Outcome |
|---|---|---|
| **Through a 2-resistor divider** (10 kΩ + 10 kΩ) | AO is halved, so the ESP32 never sees more than 2.5 V. Adds two parts. | **Chosen by the user** |
| Direct | Fewest wires, but strong gas can push AO past 3.3 V. | Not chosen |

## Constraints

- The MQ-6 heater needs 5 V (about 150 mA, about 0.75 W), so the module runs
  at 5 V and its AO output can swing up to 5 V.
- The ESP32's GPIOs are rated to 3.3 V. Its ADC is accurate to about 2.5 V.
- Only ADC1 (GPIO32–39) works while Wi-Fi is on. On the DOIT 30-pin board
  those pins are all in the top half of the left row (VP, VN, D34, D35,
  D32, D33). VIN and GND are at the bottom of that row.
- The module's dimensions vary between sellers, and none are published with
  hole positions. They are estimates, verified by the 1:1 fit-check print.

## Design

- **Project:** a new self-contained folder `MQ6Design1/`, built with the same
  stdlib-only generator tooling as the VL53L0X projects.
  - The 30-pin DOIT V1 pinout and footprint come from Design3.
  - `HAND_WIRES`, `esp_pin_y()`, rotation-aware labels and the wire-crossing
    check come from Design4.
- **Board:** single-sided (B.Cu pads only), **placement-only**, about
  67 × 70 mm. The final size comes from `params.py`. A mounting hole sits in
  each corner.
- **U1, the ESP32 30-pin:**
  - Rotation 0, antenna at the top, micro-USB toward the bottom edge.
  - The **left row is fixed**, facing the module. The **right row is
    dual-position**, with holes at 0.9" and 1.0".
  - Pin labels are inboard.
- **M1, the MQ-6 module:**
  - It sits on U1's left, long side to long side, about 5 mm between
    courtyards, on the left board edge for airflow.
  - It plugs into a 1×4 female socket at its bottom end, near U1's VIN/GND.
  - Assumptions: the module is about 32 × 22 mm, its header pins point
    straight down at one short end, and the pin order is VCC GND DO AO.
  - The module's own mounting holes are not used.
  - The silkscreen shows the body outline and the sensor can (about 20 mm
    diameter).
- **R1, R2:** 10 kΩ axial resistors, standing vertically side by side in
  the gap between M1 and U1, beside M1's header *(builder's call; replaces
  "just below the header")*. AO goes through R1 to the midpoint; R2 runs from
  the midpoint to GND.
  - Below the header, the midpoint's wire up to U1 would cross the power
    wires.
  - In the gap, the midpoint's wire runs almost level to GPIO33.
- **J1:** a 2-pin external 5 V input, turned 90°, directly below M1's
  header, with its pins level with U1's GND (14) and VIN (15).
  - M1's VCC and GND are wired down to J1's pins, and J1's pins straight
    across to U1, so J1 is the junction for +5 V and GND.
  - Straight wires from the 4-pin header sideways to U1 would run over the
    header's own neighbouring pins.
- **Nets:**

  | Net | Connections |
  |---|---|
  | `+5V` | J1.1, U1 VIN, M1 VCC |
  | `GND` | J1.2, U1 GND (both), M1 GND, R2 |
  | `MQ_AO` | M1 AO, R1 |
  | `MQ_ADC` | R1, R2, U1 D33 (GPIO33) |

  M1 DO is left unconnected; the module's own LED still shows its threshold.
- **Hand-wires:** 8 wires, listed in `HAND_WIRES`. None cross, and none passes within
  0.30 mm of another pad; `make block` enforces both. The divider sits by
  the module, so the 5 V-max AO wire is short. A scratch check of the
  layout gave 0 crossings, with the closest pass 0.77 mm.
- **ADC pin: GPIO33** (D33, left pin 7), *builder's call; replaces the D34
  default*. It is level with the divider's midpoint. It is ADC1 (channel 5),
  so it works with Wi-Fi on, and it is not a strapping pin.
- **Firmware:** `analogReadMilliVolts(33) * 2` is the AO voltage. The
  threshold is set in firmware. The MQ-6 needs a 24 h first burn-in and a
  few minutes' warm-up at each power-on.
- **Checkpoint:** a to-scale block diagram (`make block`) is shown to the
  user before the board, schematic and libraries are generated.
- **Deliverables after approval:**
  - generated KiCad files; checker, ERC and DRC results; `kicad-layout.jpg`
    inspected;
  - `README.md`, `docs/ASSEMBLY.md`, `ORDERING.md`;
  - gerbers, the gerber zip and `fitcheck.pdf`;
  - the root `CLAUDE.md` updated.

## Non-goals

- No copper traces or ground pour.
- No use of DO.
- No buzzer, display or enclosure.
- No firmware.

## Left to the builder

- Exact coordinates, board size, and label placement, within the layout
  above.
- Which ADC1 pin, as long as it is in ADC1 and the wires stay uncrossed.
  GPIO33 was chosen; see above.
