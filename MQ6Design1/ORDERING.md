# MQ6Design1 — ordering the PCB

How to order this board from an online PCB maker. The 30-pin ESP32 and the
MQ-6 gas module sit side by side, with a two-resistor divider between them;
the board is single-sided and has no tracks.

## Before you order

- [ ] **Paper fit-check done.** Print `fitcheck.pdf` at 100 %. Check that the
      outline measures 67 × 70 mm, and lay your real ESP32 and MQ-6 module on
      it. The MQ-6 module outline (32 × 22 mm, header at one short end) and
      the ESP32 outline (28.3 × 51.5 mm) are estimates. See
      `docs/ASSEMBLY.md`.
- [ ] **Gerbers are current.** If you changed anything in `tools/` since the
      zip was made, rebuild it (see the end of this file).
- [ ] **Pin names match your parts.** Compare the silkscreen labels in
      `kicad-layout.jpg` with your ESP32 and MQ-6 module. Clones reorder
      pins; some MQ-6 modules run `AO DO GND VCC` instead of
      `VCC GND DO AO`. The zip as shipped is for `VCC GND DO AO`. For a
      reversed module, regenerate first (J1 moves): see
      `docs/ASSEMBLY.md`.

## What to upload

Upload one file: **`gerbers/MQ6Design1-gerbers.zip`**. It holds:

| File | Layer |
|---|---|
| `MQ6Design1-B_Cu.gbl` | bottom copper (the pads) |
| `MQ6Design1-B_Mask.gbs` | bottom solder mask |
| `MQ6Design1-F_Silkscreen.gto` | top silkscreen (outlines, pin names, notes) |
| `MQ6Design1-Edge_Cuts.gm1` | board outline |
| `MQ6Design1.drl` | drill file: plated and non-plated holes in one file |

**Do not upload:**
- `gerbers/MQ6Design1-job.gbrjob`: it reports 2 layers, because the project
  keeps an empty top copper layer, and could make the order form choose 2
  layers. It is left out of the zip on purpose.
- KiCad files (`.kicad_pcb`, `.kicad_sch`, `.kicad_pro`, `lib/`): design
  source, not fabrication data.
- `fitcheck.pdf`, `board.*`, `kicad-layout.*`, `*.rpt`: for your own
  checking.
- A parts list or placement file: only needed for an assembly service. You
  fit the sockets, resistors and wires yourself.

## Order form settings

| Setting | Value |
|---|---|
| Layers | **1** (single-sided) |
| Dimensions | **67 × 70 mm** (usually read from the outline) |
| Quantity | the fab's minimum (typically 5) |
| Material | FR-4 |
| Thickness | 1.6 mm |
| Copper weight | 1 oz |
| Surface finish | HASL (lead-free if you prefer) |
| Solder mask colour | any; green is usually cheapest and fastest |
| Silkscreen colour | white (or whatever contrasts with the mask) |
| Minimum hole size | 0.8 mm (resistor holes); header holes 1.0 mm; mounting holes 2.7 mm |
| Minimum track / spacing | not applicable: no tracks; pad-to-pad clearance ≥ 0.3 mm |
| Vias | none |
| Castellated holes, edge plating, impedance control | no |
| Assembly service | no |

Some makers print their own order number on the silkscreen. If the form
lets you choose where, or opt out, put it in the empty strip below J1 or
leave it off.

## Order remarks: paste this

> Single-sided board. Copper and solder mask on the BOTTOM (GBL / GBS);
> silkscreen on the TOP (GTO). Components mount on the top side and are
> soldered on the bottom. Please do not mirror any layer. Header holes are
> 1.0 mm and resistor holes 0.8 mm; the four 2.7 mm corner holes are
> non-plated mounting holes.

## Check the maker's preview before paying

- **Copper and mask are on the bottom.** On the top there is only
  silkscreen.
- **The top silkscreen reads normally**, not mirrored:
  "MQ6Design1 - PLACEMENT ONLY, no interconnect" along the top edge, and
  "J1 = 5V in to VIN.  Do not power from J1 and USB at once" along the
  bottom.
- **The outline is 67 × 70 mm**, with a mounting hole in each corner.
- **Hole counts:** 51 holes of 1.0 mm, 4 holes of 0.8 mm and 4 holes of
  2.7 mm.
  - On the ESP32: 15 holes in the left row; 30 in the right row (two
    columns, for 0.9" and 1.0" devkits).
  - 4 holes for the MQ-6 module's header and 2 for J1.
  - The four 0.8 mm holes are R1 and R2, in the gap between the modules.

## What to expect

- **The holes will probably not be plated.** That is normal for a 1-layer
  board and fine here: every joint is soldered on the bottom pads.
- **The small silkscreen text may print soft or be dropped.** The pin labels
  are 0.6–0.65 mm tall with a 0.1 mm stroke and the notes 0.75 mm, below
  the roughly 1 mm / 0.15 mm many makers ask for. The board works without
  them. If you want them crisp, ask for the text sizes to be raised before
  ordering.
- **Nothing is connected on the board.** It has no tracks. Every connection
  is a wire you solder on the back, listed in `docs/ASSEMBLY.md`.

## Parts to buy for assembly

| Qty | Part | For |
|---|---|---|
| 2 | 1×15 female header, 2.54 mm pitch | ESP32 sockets (U1) |
| 1 | 1×4 female header, 2.54 mm pitch | MQ-6 module socket (M1) |
| 2 | 10 kΩ ¼ W axial resistor (1 % if you want the × 2 exact) | the AO divider (R1, R2) |
| 1 | 1×2 male header, 2.54 mm | J1, external 5 V in (optional) |
| 4 | M2.5 screws + standoffs | mounting holes |
| 1 | nylon standoff or foam pad, cut to height | spacer under the MQ-6 module's far end |
| — | 30 AWG insulated wire (wire-wrap) | the 8 hand-wires on the back |

The ESP32 DevKit (30-pin) and the MQ-6 module are the modules themselves.
Fit the right-row ESP32 socket in the column that matches your devkit: 0.9"
or 1.0". If you power from J1, use a regulated 5 V supply rated for at least
500 mA.

## Rebuilding the zip after a change

From this folder:

```sh
make                # regenerate the board and run the checks
make block          # redraw the diagrams and check the hand-wires
make gerbers        # re-plot the gerbers and drill file
cd gerbers && rm -f MQ6Design1-gerbers.zip && \
  zip MQ6Design1-gerbers.zip MQ6Design1-B_Cu.gbl \
    MQ6Design1-B_Mask.gbs MQ6Design1-F_Silkscreen.gto \
    MQ6Design1-Edge_Cuts.gm1 MQ6Design1.drl
```

The zip does not update itself. An old zip uploaded after a change is the
board before the change. `make` does not run the hand-wire check; `make
block` does, and it prints each crossing or pad pass it finds.
