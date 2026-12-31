"""
Every provisional dimension on this board lives here.

Neither module has a published dimensional drawing that this design could
rely on, and 38-pin ESP32 devkits ship in two row spacings, so the numbers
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
BOARD_H = 72.0
EDGE_CLEARANCE = 0.5          # min copper-to-Edge.Cuts

# Single-sided: copper lives on B.Cu only. See VL53L0XDesign4.kicad_dru.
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
W_POWER = 1.00                # +5V from J1 into the devkit's 5V pin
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
# 1. ESP32 DevKit, 38-pin (Espressif ESP32-DevKitC V4 pinout)
#
# Pin names are as printed on DevKitC-style boards, top to bottom with the
# antenna at the top and the micro-USB at the bottom, seen from the component
# side. 38-pin clones (NodeMCU-32S and others) reorder pins more often than
# the 30-pin boards do: every name is on the silkscreen, so compare before
# applying power.
#
# ROW_SPACING_A / _B: 38-pin devkits come at 0.9" and at 1.0", and a product
# listing rarely says which. The LEFT row is fixed - it faces the sensor, so
# the sensor wires always land on one known column. The RIGHT row gets a hole
# at BOTH spacings; only GND wires land on it. 25.4 - 22.86 = 2.54 exactly,
# one 0.1" step, so the alternates never collide.
#
# ESP_PIN_Y_OFFSET: where the header rows sit along the body, measured from
# the body centre, + toward the USB end. Assumed centred.
# --------------------------------------------------------------------------
ESP_PINS_PER_ROW = 19
ESP_ROW_SPACING_A = 22.86     # 0.9"
ESP_ROW_SPACING_B = 25.40     # 1.0" - Espressif's own DevKitC
ESP_BODY_W = 28.0
ESP_BODY_L = 55.0
ESP_PIN_Y_OFFSET = 0.0

ESP_LEFT = [
    "3V3", "EN", "VP", "VN", "IO34", "IO35", "IO32", "IO33", "IO25", "IO26",
    "IO27", "IO14", "IO12", "GND", "IO13", "SD2", "SD3", "CMD", "5V",
]
ESP_RIGHT = [
    "GND", "IO23", "IO22", "TX0", "RX0", "IO21", "GND", "IO19", "IO18", "IO5",
    "IO17", "IO16", "IO4", "IO0", "IO2", "IO15", "SD1", "SD0", "CLK",
]


# --------------------------------------------------------------------------
# 2. VL53L0X (GY-VL53L0XV2 breakout)
#
# Header order as printed on the module: VIN GND SCL SDA GPIO1 XSHUT. Verify
# against yours before power-up - clones reorder it. If yours differs, change
# VL_PINS and then the U1/U2 netmaps and HAND_WIRES in gen_board.py;
# render_block.py fails if the new wires cross.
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
# run vertically.
#
#   U1 ESP32: rotation 0 - antenna at the top, micro-USB toward the bottom
#     edge. Its LEFT header row (3V3 ... 5V) faces U2.
#   U2 VL53L0X: rotation 270 - header column on its RIGHT, facing U1, with
#     VIN at the top and XSHUT at the bottom. U2 sits 2.5 pitches above
#     ROW_Y, which puts its SCL, SDA, GPIO1 and XSHUT pins level with U1's
#     IO32, IO33, IO25 and IO26 (left pins 7-10): four straight wires.
#     VIN runs up to 3V3 (pin 1); GND runs under U1, between the unused left
#     pins 4 and 5, to the right row's GND (pin 20). No wire crosses another.
#   J1: rotation 90, below U2. Pin 1 (+5V) is level with U1's 5V (pin 19),
#     pin 2 (GND) wires up to U1's left GND (pin 14).
#
# GAP_U1_U2 is the clear space between the two courtyards. 5 mm is enough to
# get a soldering iron and six wires in.
# --------------------------------------------------------------------------
ROW_Y = 35.0
GAP_U1_U2 = 5.0
COURTYARD_MARGIN = 0.25         # parts.py draws every courtyard this far out


def esp_pin_y(pin):
    """Board y of U1 pin `pin` (1-19 left row, 20-38 right row)."""
    i = (pin - 1) % ESP_PINS_PER_ROW
    return (ROW_Y + ESP_PIN_Y_OFFSET
            + (i - (ESP_PINS_PER_ROW - 1) / 2.0) * PITCH)


POS_U1 = (36.0, ROW_Y, 0)       # ESP32 38-pin, USB toward the bottom edge
# U2's x follows from the gap: U1's left courtyard edge - gap - half of U2's
# courtyard (U2 is turned 270, so its 13 mm width runs along x). 10.0 mm.
# Its y puts pin 6 (XSHUT, +2.5 pitches along the header) level with IO26.
POS_U2 = (POS_U1[0] - ESP_BODY_W / 2 - COURTYARD_MARGIN - GAP_U1_U2
          - VL_BODY_W / 2 - COURTYARD_MARGIN,
          esp_pin_y(10) - 2.5 * PITCH, 270)
# External 5 V in, below U2: pin 1 level with U1's 5V (pin 19).
POS_J1 = (POS_U2[0], esp_pin_y(19) - PITCH / 2, 90)

# One in each corner. The strips above and below the modules are free.
MOUNT_HOLES = [(4.0, 3.5), (52.0, 3.5), (4.0, 68.5), (52.0, 68.5)]

# --------------------------------------------------------------------------
# Routing tables - unused while PLACEMENT_ONLY is True.
# --------------------------------------------------------------------------
WIRE_LINKS = []
ROUTE_ORDER = ["+3V3", "XSHUT", "TOF_INT", "SDA", "SCL", "GND", "+5V"]
THIN_TAPS = {}
