# VL53L0XDesign3 — ordering the PCB

How to order this board from an online PCB maker. The 30-pin ESP32 and the
VL53L0XV2 sit side by side; the board is single-sided and has no tracks.

## Before you order

- [ ] **Paper fit-check done.** Print `fitcheck.pdf` at 100 %. Check that the
      outline measures 56 × 70 mm, and lay your real ESP32 and sensor on it.
      The ESP32 outline (28.3 × 51.5 mm) is an estimate. See `docs/ASSEMBLY.md`.
- [ ] **Gerbers are current.** If you changed anything in `tools/` since the
      zip was made, rebuild it (see the end of this file).
- [ ] **Pin names match your devkit.** Compare the silkscreen labels in
      `kicad-layout.jpg` with your board. Clones sometimes reorder pins.

## What to upload

Upload one file: **`gerbers/VL53L0XDesign3-gerbers.zip`**. It holds:

| File | Layer |
|---|---|
| `VL53L0XDesign3-B_Cu.gbl` | bottom copper (the pads) |
| `VL53L0XDesign3-B_Mask.gbs` | bottom solder mask |
| `VL53L0XDesign3-F_Silkscreen.gto` | top silkscreen (outlines, pin names, notes) |
| `VL53L0XDesign3-Edge_Cuts.gm1` | board outline |
| `VL53L0XDesign3.drl` | drill file: plated and non-plated holes in one file |

**Do not upload:**
- `gerbers/VL53L0XDesign3-job.gbrjob`: it reports 2 layers, because the
  project keeps an empty top copper layer, and could make the order form
  choose 2 layers. It is left out of the zip on purpose.
- KiCad files (`.kicad_pcb`, `.kicad_sch`, `.kicad_pro`, `lib/`): design
  source, not fabrication data.
- `fitcheck.pdf`, `board.*`, `kicad-layout.*`, `*.rpt`: for your own
  checking.
- A parts list or placement file: only needed for an assembly service. You
  fit the sockets and wires yourself.

## Order form settings

| Setting | Value |
|---|---|
| Layers | **1** (single-sided) |
| Dimensions | **56 × 70 mm** (usually read from the outline) |
| Quantity | the fab's minimum (typically 5) |
| Material | FR-4 |
| Thickness | 1.6 mm |
| Copper weight | 1 oz |
| Surface finish | HASL (lead-free if you prefer) |
| Solder mask colour | any; green is usually cheapest and fastest |
| Silkscreen colour | white (or whatever contrasts with the mask) |
| Minimum hole size | 1.0 mm (header holes); mounting holes 2.7 mm |
| Minimum track / spacing | not applicable: no tracks; pad-to-pad clearance ≥ 0.3 mm |
| Vias | none |
| Castellated holes, edge plating, impedance control | no |
| Assembly service | no |

Some makers print their own order number on the silkscreen. If the form
lets you choose where, or opt out, put it in the empty area below U2 (the
sensor) or leave it off.

## Order remarks: paste this

> Single-sided board. Copper and solder mask on the BOTTOM (GBL / GBS);
> silkscreen on the TOP (GTO). Components mount on the top side and are
> soldered on the bottom. Please do not mirror any layer. Header holes are
> 1.0 mm; the four 2.7 mm corner holes are non-plated mounting holes.

## Check the maker's preview before paying

- **Copper and mask are on the bottom.** On the top there is only
  silkscreen.
- **The top silkscreen reads normally**, not mirrored:
  "VL53L0XDesign3 - PLACEMENT ONLY, no interconnect" along the top edge, and
  "Wire.begin(21, 19)" along the bottom.
- **The outline is 56 × 70 mm**, with a mounting hole in each corner.
- **Hole counts:** 53 holes of 1.0 mm and 4 holes of 2.7 mm.
  - On the ESP32: 30 holes in the left row (two columns, for 0.9" and 1.0"
    devkits); 15 in the right row.
  - 6 holes for the sensor and 2 for J1.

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
| 1 | 1×6 female header, 2.54 mm, straight (lens up) or right-angle (lens off the right edge) | sensor socket (U2) |
| 1 | 1×2 male header, 2.54 mm | J1, external 5 V in (optional) |
| 4 | M2.5 screws + standoffs | mounting holes |
| — | 30 AWG insulated wire (wire-wrap) | the 8 hand-wires on the back |

The ESP32 DevKit (30-pin, DOIT V1 pinout) and the GY-VL53L0XV2 breakout are
the modules themselves. Fit the left-row ESP32 socket in the column that
matches your devkit: 0.9" or 1.0".

## Rebuilding the zip after a change

From this folder:

```sh
make                # regenerate the board and run the checks
make gerbers        # re-plot the gerbers and drill file
cd gerbers && rm -f VL53L0XDesign3-gerbers.zip && \
  zip VL53L0XDesign3-gerbers.zip VL53L0XDesign3-B_Cu.gbl \
    VL53L0XDesign3-B_Mask.gbs VL53L0XDesign3-F_Silkscreen.gto \
    VL53L0XDesign3-Edge_Cuts.gm1 VL53L0XDesign3.drl
```

The zip does not update itself. An old zip uploaded after a change is the
board before the change.
