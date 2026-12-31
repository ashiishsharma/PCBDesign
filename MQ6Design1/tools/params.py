"""
Every provisional dimension on this board lives here.

Neither module has a published dimensional drawing that this design could
rely on, 30-pin ESP32 devkits ship in two row spacings, and MQ-6 breakout
modules differ between sellers, so the numbers below are measured-or-
estimated, not authoritative. When the 1:1 paper fit-check (see
docs/ASSEMBLY.md) disagrees with reality, change the constant here and
re-run `make`. Nothing else in the project hard-codes a dimension.

Coordinate system: KiCad millimetres, origin at the board's top-left
corner, +x right, +y DOWN.
"""

# --------------------------------------------------------------------------
# Board
# --------------------------------------------------------------------------
BOARD_W = 67.0
BOARD_H = 70.0
EDGE_CLEARANCE = 0.5          # min copper-to-Edge.Cuts

# Single-sided: copper lives on B.Cu only. See MQ6Design1.kicad_dru.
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
W_POWER = 1.00                # +5V: MQ-6 heater (~150 mA) plus the devkit
W_GND = 0.80
CLEARANCE = 0.30

NET_WIDTH = {
    "GND": W_GND,
    "+5V": W_POWER,
    "MQ_AO": W_SIGNAL,         # module AO, 0-5 V
    "MQ_ADC": W_SIGNAL,        # divider midpoint, AO / 2, to GPIO33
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
# Clones reorder pins now and then: every name is on the silkscreen, so
# compare before applying power.
#
# ROW_SPACING_A / _B: 30-pin devkits are mostly 0.9" but 1.0" boards exist,
# and a product listing rarely says which. The LEFT row is fixed - it faces
# the MQ-6 module and carries every wire. The RIGHT row gets a hole at BOTH
# spacings; nothing is wired to it. 25.4 - 22.86 = 2.54 exactly, one 0.1"
# step, so the alternates never collide.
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

# The divider midpoint goes to left pin 7, D33 = GPIO33: ADC1 channel 5, so
# it reads with Wi-Fi on, and not a strapping pin. It sits level with the
# divider's top end, so that wire runs almost straight.
ADC_PIN = 7

# --------------------------------------------------------------------------
# 2. MQ-6 gas sensor breakout module (4-pin, VCC GND DO AO)
#
# Common no-brand modules are about 32 x 22 mm with the sensor can in the
# middle and a 4-pin header on one short end, pins pointing straight down.
# Sellers differ (Joy-it's is 41 x 25 mm): verify with the fit-check.
#
# MQ_PINS: header order left to right with the header at the bottom, seen
# from the top. If yours differs, change this list: the M1 netmap and
# HAND_WIRES in gen_board.py look pins up by name, and `make block` fails
# if the new wires would cross.
#
# MQ_PIN_ROW_Y: header row offset from the body centre, + toward the header
# end. MQ_CAN_Y: sensor can centre, same convention.
# --------------------------------------------------------------------------
MQ_BODY_W = 22.0
MQ_BODY_L = 32.0
MQ_PINS = ["VCC", "GND", "DO", "AO"]
MQ_PIN_ROW_Y = 14.0
MQ_CAN_D = 20.0
MQ_CAN_Y = -2.0

# --------------------------------------------------------------------------
# 3. Divider resistors: 1/4 W axial, 0.4" (10.16 mm) lead spacing
#
# R1 = R2 = 10k: AO -> R1 -> midpoint -> R2 -> GND, midpoint -> GPIO33. The
# ESP32 sees AO / 2, at most 2.5 V with the module at 5 V.
# --------------------------------------------------------------------------
R_PITCH = 10.16
R_PAD_D = 1.60
R_DRILL = 0.80
R_BODY_L = 6.3
R_BODY_D = 2.5
R_SPACING = 3.2               # R1 to R2, centre to centre
R_VALUE = "10k"

# --------------------------------------------------------------------------
# Mechanical
# --------------------------------------------------------------------------
MOUNT_DRILL = 2.70            # M2.5

# --------------------------------------------------------------------------
# Placement: (centre_x, centre_y, rotation_degrees)
#
# M1 (MQ-6 module) on the left board edge, U1 (ESP32) on the right, LONG
# SIDE TO LONG SIDE, both long axes vertical. Every wire lands on U1's left
# row; positions are derived from it so that:
#
#   J1 (5 V in, rotation 90) sits directly below M1's header, its pins level
#     with U1's GND (pin 14) and VIN (pin 15): two straight wires across.
#     M1's VCC and GND wire down to J1, so J1 is the junction for both.
#   M1's header row sits above J1, clear of its courtyard.
#   R1 and R2 lie flat, running vertically, in the gap between M1 and U1,
#     their lower ends 2 mm above M1's header row. R1 (rotation 90) has
#     pad 1 (AO) at the bottom; R2 (rotation 270) has pad 1 (midpoint) at
#     the top. The top ends are almost level with D33, so the midpoint wire
#     runs straight.
#
# U1: rotation 0 - antenna at the top, micro-USB toward the bottom edge.
# --------------------------------------------------------------------------
ROW_Y = 33.0
COURTYARD_MARGIN = 0.25         # parts.py draws every courtyard this far out
GAP_R_U1 = 0.4                  # R2's courtyard to U1's


def esp_pin_y(pin):
    """Board y of U1 pin `pin` (1-15 left row, 16-30 right row)."""
    i = (pin - 1) % ESP_PINS_PER_ROW
    return (ROW_Y + ESP_PIN_Y_OFFSET
            + (i - (ESP_PINS_PER_ROW - 1) / 2.0) * PITCH)


def mq_pin_x(name):
    """M1 header pin x, relative to M1's centre."""
    return (MQ_PINS.index(name) - (len(MQ_PINS) - 1) / 2.0) * PITCH


_M1_X = COURTYARD_MARGIN + 2.75 + MQ_BODY_W / 2            # 14.0
_J1_Y = (esp_pin_y(14) + esp_pin_y(15)) / 2
POS_J1 = (_M1_X + mq_pin_x("DO"), _J1_Y, 90)
POS_M1 = (_M1_X,
          _J1_Y - (PITCH + COURTYARD_MARGIN) - 0.5
          - (MQ_BODY_L / 2 + COURTYARD_MARGIN), 0)
_HEADER_Y = POS_M1[1] + MQ_PIN_ROW_Y
_R_HALF = R_BODY_D / 2 + COURTYARD_MARGIN                  # courtyard half-width
_R_Y = _HEADER_Y - 2.0 - R_PITCH / 2
POS_R1 = (_M1_X + MQ_BODY_W / 2 + COURTYARD_MARGIN + 0.25 + _R_HALF, _R_Y, 90)
POS_R2 = (POS_R1[0] + R_SPACING, _R_Y, 270)
POS_U1 = (POS_R2[0] + _R_HALF + GAP_R_U1
          + ESP_BODY_W / 2 + COURTYARD_MARGIN, ROW_Y, 0)

# One in each corner. The strips above and below the modules are free.
MOUNT_HOLES = [(4.0, 3.5), (BOARD_W - 4.0, 3.5),
               (4.0, BOARD_H - 3.5), (BOARD_W - 4.0, BOARD_H - 3.5)]

# --------------------------------------------------------------------------
# Routing tables - unused while PLACEMENT_ONLY is True.
# --------------------------------------------------------------------------
WIRE_LINKS = []
ROUTE_ORDER = ["MQ_AO", "MQ_ADC", "GND", "+5V"]
THIN_TAPS = {}
