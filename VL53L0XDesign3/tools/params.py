"""
Every provisional dimension on this board lives here.

Neither module has a published dimensional drawing that this design could
rely on, and 30-pin ESP32 devkits ship in two row spacings, so the numbers
below are measured-or-estimated, not authoritative. When the 1:1 paper
fit-check (see docs/ASSEMBLY.md) disagrees with reality, change the constant
here and re-run `make`. Nothing else in the project hard-codes a dimension.

Coordinate system: KiCad millimetres, origin at the board's top-left
corner, +x right, +y DOWN.
"""

# --------------------------------------------------------------------------
# Board
# --------------------------------------------------------------------------
BOARD_W = 56.0
BOARD_H = 70.0
EDGE_CLEARANCE = 0.5          # min copper-to-Edge.Cuts

# Single-sided: copper lives on B.Cu only. See VL53L0XDesign3.kicad_dru.
COPPER_LAYER = "B.Cu"

# --------------------------------------------------------------------------
# Placement-only mode
#
# The deliverable is a placement drawing: footprints, holes, outline and
# silkscreen, with no interconnect. No track segments and no GND pour are
# emitted. Pads keep their net names, so KiCad still shows the intended
# connections as an unrouted ratsnest and the schematic stays the reference
# for hand-wiring.
#
# Everything under "Track widths" and the routing tables at the bottom are
# unused while this is True. They are kept because gen_board.py takes the
# net index order from ROUTE_ORDER, and so that routed mode can be tried.
# --------------------------------------------------------------------------
PLACEMENT_ONLY = True

# --------------------------------------------------------------------------
# Track widths / clearance
# --------------------------------------------------------------------------
W_SIGNAL = 0.35
W_3V3 = 0.35                  # VL53L0X draws ~20 mA
W_POWER = 1.00                # +5V from J1 into the devkit's VIN
W_GND = 0.80
CLEARANCE = 0.30

NET_WIDTH = {
    "GND": W_GND,
    "+5V": W_POWER,
    "+3V3": W_3V3,
    "SDA": W_SIGNAL,
    "SCL": W_SIGNAL,
    "TOF_INT": W_SIGNAL,
    "XSHUT": W_SIGNAL,
}

# --------------------------------------------------------------------------
# Header pads
#
# 1.5 mm pad on a 2.54 mm pitch leaves a 1.04 mm gap between neighbours.
# --------------------------------------------------------------------------
HDR_PAD_D = 1.50
HDR_DRILL = 1.00
PITCH = 2.54

# --------------------------------------------------------------------------
# 1. ESP32 DevKit, 30-pin (DOIT ESP32 DevKit V1 pinout)
#
# Pin names are as printed on the DOIT board, top to bottom with the antenna
# at the top and the micro-USB at the bottom, seen from the component side.
# Clones reorder pins less often than the 38-pin boards do, but it happens:
# every name is on the silkscreen, so compare before applying power.
#
# ROW_SPACING_A / _B: 30-pin devkits are mostly 0.9" but 1.0" boards exist,
# and a product listing rarely says which. The RIGHT row is fixed - it faces
# the sensor, so the six sensor wires always land on one known column. The
# LEFT row gets a hole at BOTH spacings. 25.4 - 22.86 = 2.54 exactly, one
# 0.1" step, so the alternates never collide.
#
# ESP_PIN_Y_OFFSET: where the header rows sit along the body, measured from
# the body centre, + toward the USB end. Assumed centred.
# --------------------------------------------------------------------------
ESP_PINS_PER_ROW = 15
ESP_ROW_SPACING_A = 22.86     # 0.9" - DOIT DevKit V1 and most clones
ESP_ROW_SPACING_B = 25.40     # 1.0"
ESP_BODY_W = 28.3
ESP_BODY_L = 51.5
ESP_PIN_Y_OFFSET = 0.0

ESP_LEFT = [
    "EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27",
    "D14", "D12", "D13", "GND", "VIN",
]
ESP_RIGHT = [
    "D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2",
    "D4", "D2", "D15", "GND", "3V3",
]

# --------------------------------------------------------------------------
# 2. VL53L0X (GY-VL53L0XV2 breakout)
#
# Header order as printed on the module: VIN GND SCL SDA GPIO1 XSHUT. Verify
# against yours before power-up - clones reorder it. If yours differs, change
# VL_PINS and then the U1/U2 netmaps in gen_board.py so the wires still run
# in the same top-to-bottom order on both modules.
# --------------------------------------------------------------------------
VL_BODY_L = 25.0
VL_BODY_W = 13.0
VL_PINS = ["VIN", "GND", "SCL", "SDA", "GPIO1", "XSHUT"]
VL_PIN_ROW_Y = -4.5           # header offset from body centre

# --------------------------------------------------------------------------
# Mechanical
# --------------------------------------------------------------------------
MOUNT_DRILL = 2.70            # M2.5

# --------------------------------------------------------------------------
# Placement: (centre_x, centre_y, rotation_degrees)
#
# The two modules sit side by side, LONG SIDE TO LONG SIDE: both long axes
# run vertically and both centres are on y = ROW_Y.
#
#   U1 ESP32: rotation 0 - antenna at the top, micro-USB toward the bottom
#     edge. Its RIGHT header row (D23 ... GND, 3V3) faces U2.
#   U2 VL53L0X: rotation 90 - header column on its LEFT, facing U1, with
#     XSHUT at the top and VIN at the bottom. That is the same top-to-bottom
#     order as the ESP32 pins it wires to (D23, D22, D21, D19, GND, 3V3), so
#     the six wires run side by side and never cross.
#
# GAP_U1_U2 is the clear space between the two courtyards. 5 mm is enough to
# get a soldering iron and six wires in.
# --------------------------------------------------------------------------
ROW_Y = 33.0
GAP_U1_U2 = 5.0
COURTYARD_MARGIN = 0.25         # parts.py draws every courtyard this far out

POS_U1 = (20.0, ROW_Y, 0)       # ESP32 30-pin, USB toward the bottom edge
# U2's x follows from the gap: U1's right courtyard edge + gap + half of U2's
# courtyard (U2 is turned 90, so its 13 mm width runs along x). 46.15 mm.
POS_U2 = (POS_U1[0] + ESP_BODY_W / 2 + COURTYARD_MARGIN + GAP_U1_U2
          + VL_BODY_W / 2 + COURTYARD_MARGIN, ROW_Y, 90)
POS_J1 = (10.5, 63.5, 0)        # external 5 V in, below U1's VIN/GND corner

# One in each corner. The strips above and below the modules are free.
MOUNT_HOLES = [(4.0, 3.5), (52.0, 3.5), (4.0, 66.5), (52.0, 66.5)]

# --------------------------------------------------------------------------
# Routing tables - unused while PLACEMENT_ONLY is True.
# --------------------------------------------------------------------------
WIRE_LINKS = []
ROUTE_ORDER = ["+3V3", "XSHUT", "TOF_INT", "SDA", "SCL", "GND", "+5V"]
THIN_TAPS = {}
