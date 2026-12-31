// VL53L0XBox2 - 3D-printed wall box for a VL53L0X, a 38-pin ESP32 devkit
// with an external-antenna module (ESP32-WROOM-32UE) and an 18650 Battery
// Shield V3, hung upright inside a water tank with the sensor looking down at
// the water.  An SMA-female-to-IPEX pigtail takes the antenna out through the
// top wall; the antenna screws onto the SMA jack outside.  Derived from
// VL53L0XBox1; docs/DESIGN.md says what changed.
//
// This file is the single source of truth: every dimension is a named
// constant below.  Values marked MEASURE are datasheet or typical figures;
// check them against your own modules (README.md lists how) before the
// final print.
//
// Frame - the box as mounted, seen from the front with the lid off:
//   x to the right, y up, z out of the tank wall toward the lid.
//   Origin = the inside corner where the left wall, the bottom wall and the
//   back plate meet, so the interior is [0,IW] x [0,IH] x [0,ID].
// The base is exported in this frame, which puts its back plate on the
// print bed.  The lid is flipped onto its outside face for printing.
//
// Render one part:   openscad -D 'PART="base"' -o base.stl box.scad
// Make targets do this for every part; see the Makefile.

PART = "assembly";  // base | lid | lid_print | assembly | exploded | below
                    // | fitcheck | clash | clash_ghosts | clash_lid
WITH = "";          // with PART="clash": the body to intersect with the print

$fn = 40;

// ---------------------------------------------------------------- box ----
WALL  = 2.4;    // side walls: 6 perimeters of a 0.4 mm nozzle
BACK  = 2.4;    // back plate
LID_T = 2.4;    // lid plate
EPS   = 0.05;   // in the clash test every module shrinks by this much, so
                // parts that are meant to touch (a board on its rail) pass
CLR   = 0.3;    // gap round a board edge in a slot or channel
LID_GAP = 0.15; // lid features stop this short of what they hold

// ---------------------------------------- 18650 Battery Shield V3 (M) ----
// Module-local axes:  u along the board from the USB-A end (0) to the far
// end;  v across it from the switch/charger edge (0) to the 5V-pin edge;
// w up from the underside of the PCB.  Sources: TZT and AZ-Delivery
// datasheets (PCB 99.0 x 29.5, 105 x 30 x 20 overall) and your notes.
M_L      = 99.0;            // PCB length
M_W      = 29.5;            // PCB width
M_PCB_T  = 1.6;             // MEASURE
M_ABOVE  = 19.5;            // MEASURE PCB top to the top of the fitted cell
M_HOLD_U = [9.0, 97.0];     // MEASURE holder + cell, along u
M_HOLD_V = [3.0, 26.5];     // MEASURE holder + cell, across v
M_BELOW  = 3.0;             // MEASURE tallest part under the board
M_BELOW_U = [6.0, 86.0];    // ... and where those parts are, along u
USBA_OVER = 6.0;            // USB-A sticks out past the PCB end (105 - 99)
USBA_BODY = 14.0;           // receptacle length, mouth to back
USBA_W   = 14.5;            // receptacle width
USBA_H   = 7.0;             // receptacle height above the PCB
USBA_V   = M_W / 2;         // MEASURE receptacle centre, across v
MICRO_END = 5.0;            // you: charger socket 5 mm from the board end
                            // (taken as end -> near side of the socket)
MICRO_W  = 7.5;             // micro-USB receptacle width, along u
MICRO_H  = 2.8;             // ... height below the PCB
MICRO_D  = 5.5;             // ... depth in from the edge
MICRO_OVER = 0.0;           // MEASURE how far it sticks out past the edge
MICRO_U  = M_L - MICRO_END - MICRO_W;   // near side of the socket, along u
SW_U     = 12.0;            // MEASURE switch body centre from the USB-A end
SW_BODY  = [8.5, 4.0, 3.5]; // switch body: along u, across v, height
SW_LEVER_W   = 1.5;         // lever width along u
SW_TRAVEL    = 1.5;         // lever travel each way from centre
SW_LEVER_OUT = 1.5;         // MEASURE how far the lever sticks out past the edge
SW_LEVER_W0  = 0.8;         // lever height range above the PCB top
SW_LEVER_W1  = 2.8;
M_HOLE_INSET = 2.75;        // MEASURE mounting-hole centres from both edges
M_POST_D     = 4.5;         // printed post under each hole
M_POST_PILOT = 2.1;         // pilot for an M2.5 self-tapping screw
M_POST_H     = 6.0;         // PCB underside above the back plate: lets the
                            // charger plug, centred below the board, clear it

// ------------------------- ESP32 38-pin devkit, ESP32-WROOM-32UE (E) ----
// Module-local axes:  a across the board (centred), as x;  b along it from
// the USB end (0) to the module end;  c up from the component side of the
// PCB, toward the lid.  The board lies pins-up, so its components - and the
// module's IPEX socket - face the back plate.
// Body size from VL53L0XDesign4/tools/params.py; module from Espressif's
// ESP32-WROOM-32E/32UE datasheet v2.1, figures 11 and 12.  Your photos: an
// ESP32_DEVKitc_V4 clone with an "ESP-32U" module (the WROOM-32U footprint)
// at the top end, the IPEX socket where the datasheet has it, a micro-USB
// socket between the EN and BOOT buttons, header plastic on the side away
// from the parts, and rows that look 1.0" apart.  With the pin pitch as the
// scale they also show a shorter board than Design4's 55 mm: the 19-pin
// header (48.26 mm of plastic) nearly spans it, so it is about 49-51 mm.
// The box is built for 51 and also takes a board down to E_L_MIN.  The
// other sizes are still assumed.
E_L      = 51.0;            // MEASURE board length the box is built for
E_W      = 28.0;            // MEASURE
E_PCB_T  = 1.6;
E_PINS   = 19;              // per row
E_ROW    = 25.4;            // MEASURE row spacing: 1.0" (Espressif DevKitC)
                            // or 0.9" (22.86) on some clones
E_PIN1   = 2.0;             // MEASURE module end -> first pin centre (photos:
                            // the board ends just past the header plastic)
E_BACK   = 4.0;             // MEASURE tallest part on the component side
E_PARTS_W = E_ROW + 2.0;    // those parts and the pin solder joints lie
                            // within this width
WROOM    = [18.0, 19.2, 3.2];   // WROOM-32U/32UE: width, length, height
WROOM_PCB = 0.8;            // the module's own PCB; the can is the rest
WROOM_INSET = 0.0;          // MEASURE module's pin-free end to the board end
CAN_NOTCH = [6.1, 5.05];    // can-free corner round the IPEX socket: across
                            // from the module's side edge, along from its end
UFL_IN   = [3.27, 3.07];    // IPEX socket centre from that side edge and end
UFL_PLUG_D = 3.6;           // mated U.FL plug head (U.FL / MHF I, 1st gen)
UFL_PLUG_H = 2.5;           // ... mated height above the module PCB
E_MICRO  = [9.0, 7.5, 3.2]; // MEASURE USB receptacle - micro-USB on yours;
                            // this envelope also fits Type-C: width, depth,
                            // height.  The EN and BOOT buttons beside it are
                            // in the parts ghost.
E_MICRO_OVER = 0.5;         // MEASURE how far it sticks out past the USB end
E_USB_LEGS = [3.9, [1.4, 5.5]]; // photo 7: the USB socket's four shell legs come
                            // through to the pin side - across (+-), along
E_USB_LEG  = [2.2, 2.6, 1.5];   // MEASURE ... each solder joint: across,
                            // along, how far it stands proud
HDR_T    = 2.5;             // header plastic
DUPONT_L = 14.0;            // Dupont housing on a pin
WIRE_BEND = 5.0;            // room for the wire to bend over

// ----------------------------- SMA female jack to IPEX pigtail, 10 cm (S) ----
// Panel-mount jack through the top wall, nut outside, antenna screwed on.
// The listing gives only the length.  Your photos: a bulkhead jack with a
// hex nut and lock washer, a heat-shrink sleeve behind it, a 1st-gen U.FL
// plug; sizes are a common 1/4"-36 bulkhead's.
SMA_THREAD = 6.35;          // MEASURE thread diameter (1/4")
SMA_HOLE   = 6.6;           // hole in the top wall
SMA_FLAT   = 0;             // MEASURE across the thread's flat, 0 = no flat
SMA_IN_D   = 9.5;           // MEASURE inner body (hex, crimp) across corners
SMA_IN_L   = 12.0;          // MEASURE ... and how far it reaches into the box
SMA_SLEEVE = [3.5, 13.0];   // MEASURE heat-shrink sleeve behind the body (the
                            // photos): diameter, length - stiff, so straight
CABLE_BEND = 6.0;           // below the sleeve: room for the cable to turn back
                            // behind the board's end, to the IPEX socket
SMA_THREAD_OUT = 7.0;       // thread left outside the wall
SMA_NUT_ROOM = [16.0, 4.0]; // nut + washer + a spanner: diameter, height
ANT_D      = 11.0;          // antenna base diameter
ANT_L      = 50.0;          // how much of the antenna the check covers

// ------------------------------------------- VL53L0X (GY-VL53L0XV2) (V) ----
// Module-local axes:  p along the board (centred);  q across it (centred),
// + toward the lid;  h up from the underside of the PCB.  It lies sensor-down.
VL_L     = 25.0;            // from VL53L0XDesign3/tools/params.py
VL_W     = 13.0;
VL_PCB_T = 1.2;             // MEASURE
VL_PINS  = 6;               // VIN GND SCL SDA GPIO1 XSHUT
VL_PIN_Q = 4.5;             // pin row offset from the centre, toward the lid
VL_CHIP  = [0.0, -1.5];     // MEASURE sensor chip centre (p, q)
VL_CHIP_SZ = [4.4, 2.4];    // VL53L0X package, 4.4 x 2.4 x 1.0
VL_CHIP_H  = 1.0;
VL_PARTS_L = 21.0;          // MEASURE other sensor-side parts lie within this
VL_PARTS_H = 1.2;           // ... and are no taller than this
VL_RAIL_W  = 1.5;           // rails under the board's two short ends
CONE_HALF  = 17.5;          // sensor field of view 25 deg, + 5 deg margin
CONE_LEN   = 60;

// ---------------------------------------------------------------- plugs ----
MICRO_PLUG = [11.0, 7.5];   // micro-USB plug overmould: width, thickness
MICRO_PLUG_L = 25;
USBA_PLUG  = [16.0, 8.5];   // USB-A plug overmould
USBA_PLUG_L = 28;
USB_A_PLUG_ROOM = 40;       // receptacle mouth -> bottom wall: the plug plus
                            // the bend of its cable.  ~15 with a right-angle
                            // USB-A plug.
PLUG_GAP   = 0.8;           // overmould face to receptacle face, plugged in
ESP_PLUG_L = 20;

// ---------------------------------------------------- derived placement ----
M_X0  = 0.5;                            // switch edge of the module PCB
M_Y0  = USBA_OVER + USB_A_PLUG_ROOM;    // USB-A end of the module PCB
M_Z   = M_POST_H;                       // underside of the module PCB
E_GAP = 3.0;                            // module 5V edge to ESP32 edge
EX    = M_X0 + M_W + E_GAP + E_W / 2;   // ESP32 centre line
E_Z   = 6.0;                            // ESP32 component side; its USB plug,
                                        // centred below the board, clears the
                                        // back plate
IW    = EX + E_W / 2 + 1.0;
IH    = M_Y0 + M_L + 1.0;
ID    = 30.0;                           // back plate to lid: the Dupont
                                        // housings and their wires, the cell
// The ESP32 sits wholly inside, module end up.  Above it: the corner stops,
// then the SMA jack's stiff part (body and sleeve) hanging from the top
// wall, with room below it for the cable to turn back behind the board's
// end; the spare cable loops in the same room.
E_STOP_L   = 3.0;                       // end stops, along b, CLR past each end
E_TOP_ROOM = SMA_IN_L + SMA_SLEEVE[1] + CABLE_BEND + E_STOP_L + CLR;
                                        // board's module end -> top wall
E_Y0  = IH - E_TOP_ROOM - E_L;          // USB end of the ESP32 PCB
E_ROOM_B = E_L + CLR + E_STOP_L;        // the pigtail's room starts here, along b
// The board's length is an estimate, so the box must also take a shorter
// one, resting on either end stop.  E_GHOST picks the board the ESP32 ghost
// (and the U.FL plug and USB plug, which go with it) stands for; make check
// runs the ESP32 renders with each:
//   "fit"        E_L long, between the stops - the previews show this one;
//   "long"       E_L + 2 CLR, the longest that fits, touching both stops;
//   "short_low"  E_L_MIN, on the bottom stop - where it hangs;
//   "short_high" E_L_MIN, on the top stop - a USB plug pushed it up.
E_L_MIN  = 48.5;                        // shortest board the box holds
E_GHOST  = "fit";
EG_L = E_GHOST == "fit" ? E_L : E_GHOST == "long" ? E_L + 2 * CLR : E_L_MIN;
EG_B = E_GHOST == "fit" ? 0 : E_GHOST == "short_high" ? E_L + CLR - E_L_MIN : -CLR;
assert(E_GHOST == "fit" || E_GHOST == "long" || E_GHOST == "short_low"
       || E_GHOST == "short_high", str("unknown E_GHOST: ", E_GHOST));
// IPEX socket: seen from the front the board is flipped, so the socket - on
// the right of the datasheet's top view - is left of the centre line.
UFL_A = -(WROOM[0] / 2 - UFL_IN[0]);
UFL_B = EG_B + EG_L - WROOM_INSET - UFL_IN[1];   // on the ghost board
SMA_X = EX + UFL_A;                     // the jack sits right above it
SMA_Z = ID / 2;
VX    = IW - 0.2 - VL_L / 2;            // VL53L0X centre: against the right wall
VZ    = 9.0;
VL_Y  = VL_PARTS_H + 0.3;               // underside of the VL53L0X PCB

// ---------------------------------------------------------------- helpers --
// Axis-aligned box from its min corner p and size s, grown by g on each side.
module gbox(p, s, g = 0) translate(p - [g, g, g]) cube(s + [2 * g, 2 * g, 2 * g]);

// Boxes in each module's own axes.
module mbox(u, v, w, du, dv, dw, g = 0)
    gbox([M_X0 + v, M_Y0 + u, M_Z + w], [dv, du, dw], g);
module ebox(a, b, c, da, db, dc, g = 0)
    gbox([EX + a, E_Y0 + b, E_Z + c], [da, db, dc], g);
module vbox(p, q, h, dp, dq, dh, g = 0)
    gbox([VX + p, VL_Y + h, VZ + q], [dp, dh, dq], g);

// ------------------------------------------------------- module ghosts ----
module module_ghost(g = 0) {
    mbox(0, 0, 0, M_L, M_W, M_PCB_T, g);                              // PCB
    mbox(M_HOLD_U[0], M_HOLD_V[0], M_PCB_T,                           // cell
         M_HOLD_U[1] - M_HOLD_U[0], M_HOLD_V[1] - M_HOLD_V[0], M_ABOVE, g);
    mbox(M_BELOW_U[0], 0, -M_BELOW,                                   // parts
         M_BELOW_U[1] - M_BELOW_U[0], M_W, M_BELOW, g);               // below
    mbox(-USBA_OVER, USBA_V - USBA_W / 2, M_PCB_T,                    // USB-A
         USBA_BODY, USBA_W, USBA_H, g);
    mbox(MICRO_U, -MICRO_OVER, -MICRO_H,                              // charger
         MICRO_W, MICRO_D + MICRO_OVER, MICRO_H, g);
    mbox(SW_U - SW_BODY[0] / 2, 0, M_PCB_T,                           // switch
         SW_BODY[0], SW_BODY[1], SW_BODY[2], g);
    mbox(SW_U - SW_LEVER_W / 2 - SW_TRAVEL, -SW_LEVER_OUT,            // lever,
         M_PCB_T + SW_LEVER_W0, SW_LEVER_W + 2 * SW_TRAVEL,           // over
         SW_LEVER_OUT, SW_LEVER_W1 - SW_LEVER_W0, g);                 // travel
}

// The ghost board is drawn in its own b, from its USB end, then moved EG_B
// along the slot.  Pins 1..19 run from the module end; header, Dupont
// housings and wire bend stack up from the pin side.
EG_HDR_B0 = EG_L - E_PIN1 - (E_PINS - 1) * 2.54 - 1.27;
EG_HDR_B1 = EG_L - E_PIN1 + 1.27;                // header's module end
EG_MOD_B0 = EG_L - WROOM_INSET - WROOM[1];       // module's pin end
E_MOD_B0  = E_L - WROOM_INSET - WROOM[1];        // ... on a board E_L long
E_USB_B1  = E_MICRO[1] - E_MICRO_OVER;           // USB socket's inner end
module esp32_ghost(g = 0) translate([0, EG_B, 0]) {
    ebox(-E_W / 2, 0, 0, E_W, EG_L, E_PCB_T, g);                      // PCB
    ebox(-WROOM[0] / 2, EG_MOD_B0, -WROOM_PCB,                        // module
         WROOM[0], WROOM[1], WROOM_PCB, g);                           // PCB
    // shield can: the whole module but the IPEX corner, which is on the
    // a < 0 side seen from the front
    ebox(-WROOM[0] / 2, EG_MOD_B0, -WROOM[2],
         WROOM[0], WROOM[1] - CAN_NOTCH[1], WROOM[2], g);
    ebox(-WROOM[0] / 2 + CAN_NOTCH[0], EG_L - WROOM_INSET - CAN_NOTCH[1], -WROOM[2],
         WROOM[0] - CAN_NOTCH[0], CAN_NOTCH[1], WROOM[2], g);
    // parts on the back: full width from the USB socket to the module, only
    // beside the socket at the USB end, and beside the module the pin rows'
    // solder joints
    ebox(-E_PARTS_W / 2, E_USB_B1, -E_BACK, E_PARTS_W, EG_MOD_B0 - E_USB_B1, E_BACK, g);
    for (s = [-1, 1]) {
        ebox(s > 0 ? E_MICRO[0] / 2 + 0.5 : -E_PARTS_W / 2, 0, -E_BACK,
             E_PARTS_W / 2 - E_MICRO[0] / 2 - 0.5, E_USB_B1, E_BACK, g);
        ebox(s > 0 ? WROOM[0] / 2 : -E_PARTS_W / 2, EG_MOD_B0, -E_BACK,
             E_PARTS_W / 2 - WROOM[0] / 2, EG_HDR_B1 - EG_MOD_B0, E_BACK, g);
    }
    ebox(-E_MICRO[0] / 2, -E_MICRO_OVER, -E_MICRO[2],                 // USB
         E_MICRO[0], E_MICRO[1], E_MICRO[2], g);
    for (s = [-1, 1], b = E_USB_LEGS[1])                              // its legs'
        ebox(s * E_USB_LEGS[0] - E_USB_LEG[0] / 2, b - E_USB_LEG[1] / 2, // joints
             E_PCB_T, E_USB_LEG[0], E_USB_LEG[1], E_USB_LEG[2], g);
    for (s = [-1, 1])
        ebox(s * E_ROW / 2 - 1.27, EG_HDR_B0, E_PCB_T,                // header
             2.54, E_PINS * 2.54, HDR_T + DUPONT_L + WIRE_BEND, g);   // + Dupont
}

// The pigtail, split in two so the previews can draw the room see-through:
// - parts: the mated U.FL plug on the module, the cable's run out of the can
//   notch and past the board end, the SMA jack's inner body, and outside the
//   wall its thread, the nut with spanner room and the antenna's base;
// - room: above the board's end stops, the space for the jack's body and a
//   loop of the spare cable, full depth.
// The thread through the wall has the jack's flat, if it has one.
module sma_profile(d, g = 0)
    intersection() {
        circle(d = d + 2 * g);
        if (SMA_FLAT > 0)
            translate([-SMA_FLAT / 2 - g, -d]) square([d + SMA_FLAT, 2 * d]);
    }
module along_y(y0, y1) translate([0, y0, 0]) rotate([-90, 0, 0])   // +z -> +y
    linear_extrude(y1 - y0) children();
module pigtail_parts(g = 0) {
    translate([EX + UFL_A, E_Y0 + UFL_B, E_Z - WROOM_PCB - UFL_PLUG_H - g])
        cylinder(d = UFL_PLUG_D + 2 * g, h = UFL_PLUG_H + 2 * g);    // plug
    ebox(UFL_A - UFL_PLUG_D / 2, UFL_B, -WROOM_PCB - UFL_PLUG_H,      // cable
         UFL_PLUG_D, E_ROOM_B - UFL_B, UFL_PLUG_H, g);                // run
    translate([SMA_X, 0, SMA_Z]) {
        along_y(IH - SMA_IN_L - g, IH + g) circle(d = SMA_IN_D + 2 * g);  // body
        along_y(IH - SMA_IN_L - SMA_SLEEVE[1] - g, IH - SMA_IN_L + 0.01)  // sleeve
            circle(d = SMA_SLEEVE[0] + 2 * g);
        along_y(IH - 0.01, IH + WALL + SMA_THREAD_OUT + g)            // thread
            sma_profile(SMA_THREAD, g);
        along_y(IH + WALL - g, IH + WALL + SMA_NUT_ROOM[1] + g)       // nut
            circle(d = SMA_NUT_ROOM[0] + 2 * g);
        along_y(IH + WALL + SMA_NUT_ROOM[1], IH + WALL + ANT_L + g)   // antenna
            circle(d = ANT_D + 2 * g);
    }
}
module pigtail_room(g = 0) {
    y0 = E_Y0 + E_ROOM_B;
    gbox([EX - E_W / 2, y0, 0], [E_W, IH - y0, ID], g);
}
module pigtail(g = 0) { pigtail_parts(g); pigtail_room(g); }

module vl53_ghost(g = 0) {
    vbox(-VL_L / 2, -VL_W / 2, 0, VL_L, VL_W, VL_PCB_T, g);           // PCB
    vbox(VL_CHIP[0] - VL_CHIP_SZ[0] / 2, VL_CHIP[1] - VL_CHIP_SZ[1] / 2,
         -VL_CHIP_H, VL_CHIP_SZ[0], VL_CHIP_SZ[1], VL_CHIP_H, g);     // chip
    vbox(-VL_PARTS_L / 2, -VL_W / 2, -VL_PARTS_H,                     // parts
         VL_PARTS_L, VL_W, VL_PARTS_H, g);
    vbox(-VL_PINS * 2.54 / 2, VL_PIN_Q - 1.27, VL_PCB_T,              // header
         VL_PINS * 2.54, 2.54, HDR_T + DUPONT_L + WIRE_BEND, g);      // + Dupont
}

// Plug overmoulds, each starting PLUG_GAP in front of its receptacle.
CHG_Y = M_Y0 + MICRO_U + MICRO_W / 2;     // charger socket centre
CHG_Z = M_Z - MICRO_H / 2;
module plug_charger(g = 0)
    gbox([M_X0 - MICRO_OVER - PLUG_GAP - MICRO_PLUG_L,
          CHG_Y - MICRO_PLUG[0] / 2, CHG_Z - MICRO_PLUG[1] / 2],
         [MICRO_PLUG_L, MICRO_PLUG[0], MICRO_PLUG[1]], g);

module plug_usba(g = 0)
    gbox([M_X0 + USBA_V - USBA_PLUG[0] / 2,
          M_Y0 - USBA_OVER - USBA_PLUG_L,
          M_Z + M_PCB_T + USBA_H / 2 - USBA_PLUG[1] / 2],
         [USBA_PLUG[0], USBA_PLUG_L, USBA_PLUG[1]], g);

module plug_esp(g = 0)
    gbox([EX - MICRO_PLUG[0] / 2,
          E_Y0 + EG_B - E_MICRO_OVER - PLUG_GAP - ESP_PLUG_L,         // on the ghost
          E_Z - E_MICRO[2] / 2 - MICRO_PLUG[1] / 2],
         [MICRO_PLUG[0], ESP_PLUG_L, MICRO_PLUG[1]], g);

// The sensor's view, widening at CONE_HALF for CONE_LEN.  It starts level
// with the lowest part on the sensor side (the other parts are a little
// taller than the chip), with the chip's footprint.
module sensor_cone(g = 0) {
    cx = VX + VL_CHIP[0];
    cz = VZ + VL_CHIP[1];
    y0 = VL_Y - max(VL_CHIP_H, VL_PARTS_H);
    r  = tan(CONE_HALF) * CONE_LEN;
    hull() {
        translate([cx - VL_CHIP_SZ[0] / 2 - g, y0 - 0.01, cz - VL_CHIP_SZ[1] / 2 - g])
            cube([VL_CHIP_SZ[0] + 2 * g, 0.01, VL_CHIP_SZ[1] + 2 * g]);
        translate([cx - VL_CHIP_SZ[0] / 2 - r - g, y0 - CONE_LEN, cz - VL_CHIP_SZ[1] / 2 - r - g])
            cube([VL_CHIP_SZ[0] + 2 * r + 2 * g, 0.01, VL_CHIP_SZ[1] + 2 * r + 2 * g]);
    }
}

BODIES = ["module", "esp32", "vl53", "plug_charger", "plug_usba", "plug_esp", "cone",
          "pigtail"];
module body(name, g = 0) {
    if (name == "module")            module_ghost(g);
    else if (name == "esp32")        esp32_ghost(g);
    else if (name == "vl53")         vl53_ghost(g);
    else if (name == "plug_charger") plug_charger(g);
    else if (name == "plug_usba")    plug_usba(g);
    else if (name == "plug_esp")     plug_esp(g);
    else if (name == "cone")         sensor_cone(g);
    else if (name == "pigtail")      pigtail(g);
    else assert(false, str("unknown body: ", name));
}

// ------------------------------------------------------- printed parts ----
// Lid screws: four ears outside the left and right walls, flush with the
// front.  Inside, every corner is taken by a module, so the screws live
// outside.  Each base ear is chamfered at 45 deg underneath so it prints
// without support.
EAR_W  = 7.0;               // out from the wall
EAR_L  = 10.0;              // along the wall
EAR_D  = 8.0;               // deep (z), before the chamfer
EAR_Y  = [10.0, IH - 10.0]; // centres, both walls
EAR_PILOT = 2.6;            // M3 self-tapping, in the base
LID_HOLE  = 3.4;            // M3 clearance, in the lid
// Wall tabs: flat on the tank wall, one above and one below the box, over
// the module column - clear of the antenna and of the sensor's view.
TAB_X = M_X0 + M_W / 2;
TAB_W = 14.0;
TAB_L = 12.0;               // out from the wall
TAB_T = 3.0;
TAB_HOLE = 4.5;             // 4 mm screw
WIN   = [8.0, 6.0];         // sensor window in the bottom wall (x, z)
VL_LIP_T  = 1.0;            // lips over the VL53L0X board's ends
VL_SIDE_T = 1.5;

EAR_X = [-WALL - EAR_W / 2, IW + WALL + EAR_W / 2];   // screw centres
module ears(depth, chamfer) {
    for (s = [0, 1], y = EAR_Y) {
        x0 = s == 0 ? -WALL - EAR_W : IW + WALL;
        xw = s == 0 ? -WALL - 0.01 : IW + WALL;       // the wall face
        hull() {
            gbox([x0, y - EAR_L / 2, ID - depth], [EAR_W, EAR_L, depth]);
            if (chamfer)
                gbox([xw, y - EAR_L / 2, ID - depth - EAR_W], [0.01, EAR_L, depth]);
        }
    }
}
module ear_holes(d, z0, z1) {
    for (x = EAR_X, y = EAR_Y)
        translate([x, y, z0]) cylinder(d = d, h = z1 - z0);
}

module tabs() {
    for (y0 = [IH + WALL - 0.01, -WALL - TAB_L])
        difference() {
            gbox([TAB_X - TAB_W / 2, y0, -BACK], [TAB_W, TAB_L + 0.01, TAB_T]);
            translate([TAB_X, y0 + TAB_L / 2, -BACK - 1])
                cylinder(d = TAB_HOLE, h = TAB_T + 2);
        }
}

// Holes and slots through the walls.
module wall_cuts() {
    // charger socket: room for the plug's overmould, through the left wall
    gbox([-WALL - 1, CHG_Y - MICRO_PLUG[0] / 2 - 0.5, CHG_Z - MICRO_PLUG[1] / 2 - 0.5],
         [WALL + 1.01, MICRO_PLUG[0] + 1, MICRO_PLUG[1] + 1]);
    // ON/OFF lever: its full travel, through the left wall
    gbox([-WALL - 1, M_Y0 + SW_U - SW_LEVER_W / 2 - SW_TRAVEL - 1.0,
          M_Z + M_PCB_T + SW_LEVER_W0 - 0.5],
         [WALL + 1.01, SW_LEVER_W + 2 * SW_TRAVEL + 2.0, SW_LEVER_W1 - SW_LEVER_W0 + 1.0]);
    // SMA jack through the top wall, above the IPEX socket; it keeps the
    // thread's flat, if it has one, so the jack can't turn
    translate([SMA_X, 0, SMA_Z]) along_y(IH - 0.01, IH + WALL + 1)
        sma_profile(SMA_THREAD, (SMA_HOLE - SMA_THREAD) / 2);
    // sensor window through the bottom wall, under the chip
    gbox([VX + VL_CHIP[0] - WIN[0] / 2, -WALL - 1, VZ + VL_CHIP[1] - WIN[1] / 2],
         [WIN[0], WALL + 1.01, WIN[1]]);
}

// Four posts under the module's corner holes, each with a pilot hole.
M_POSTS = [for (u = [M_HOLE_INSET, M_L - M_HOLE_INSET], v = [M_HOLE_INSET, M_W - M_HOLE_INSET])
           [M_X0 + v, M_Y0 + u]];
module posts()       for (p = M_POSTS) translate([p[0], p[1], -0.01]) cylinder(d = M_POST_D, h = M_Z + 0.01);
module post_holes()  for (p = M_POSTS) translate([p[0], p[1], -1.5]) cylinder(d = M_POST_PILOT, h = M_Z + 2);

// ESP32: the pin rows' solder joints reach the board's long edges (1.0" rows
// on a 28 mm board), so nothing goes under the edges.  Instead it rests on
// two pads - under the module's shield can, clear of the IPEX notch, and
// under the USB socket - and four corner blocks hold it: each an end stop
// CLR beyond the board's end and a side guide outside its long edge.  The
// top block on the IPEX side stays clear of the pigtail's run.  Ribs on the
// lid hold it down.  A board shorter than E_L slides between the stops, so
// every support and rib must still fit wherever it rests (E_GHOST):
// - the can pad ends below the IPEX notch of a board on the bottom stop;
// - the USB pad and the USB-end rib start above the USB plug's overmould of
//   a board on the top stop;
// - the ribs press on the shortest board in either place.
GUIDE_T  = 1.5;             // corner blocks: side-guide thickness
STOP_IN  = 7.0;             // end stops start this far from the centre line
STOP_IN_UFL = 9.0;          // ... on the IPEX side at the module end
GUIDE_L  = 6.0;             // side guides, along b
E_SLIDE  = E_L - E_L_MIN + 2 * CLR;     // how far the shortest board slides
E_PLUG_B = E_SLIDE - CLR - E_MICRO_OVER - PLUG_GAP;  // highest the USB plug's
                                        // overmould reaches, along b
CAN_PAD  = [E_MOD_B0 + 1.5,             // from above the module's pin end ...
            E_L_MIN - CLR - WROOM_INSET - CAN_NOTCH[1] - 1.0];  // ... to below
                                        // the notch of the lowest board
USB_PAD  = [E_PLUG_B + 0.5, E_USB_B1 - 1.0];
assert(CAN_PAD[1] - CAN_PAD[0] >= 5 && USB_PAD[1] - USB_PAD[0] >= 3,
       "E_L_MIN leaves too little pad under the ESP32");
module esp_supports() {
    a_out = E_W / 2 + CLR + GUIDE_T;
    ebox(-6.0, CAN_PAD[0], -E_Z, 12.0, CAN_PAD[1] - CAN_PAD[0], E_Z - WROOM[2]);
    ebox(-3.0, USB_PAD[0], -E_Z, 6.0, USB_PAD[1] - USB_PAD[0], E_Z - E_MICRO[2]);
    for (s = [-1, 1], top = [false, true]) {
        a_in = (top && s < 0) ? STOP_IN_UFL : STOP_IN;
        b0   = top ? E_L + CLR : -CLR - E_STOP_L;
        ebox(s > 0 ? a_in : -a_out, b0, -E_Z,                         // end stop
             a_out - a_in, E_STOP_L, E_Z + E_PCB_T);
        ebox(s > 0 ? E_W / 2 + CLR : -a_out, top ? E_L - GUIDE_L : -CLR, -E_Z,
             GUIDE_T, GUIDE_L + CLR, E_Z + E_PCB_T);                  // guide
    }
}

// VL53L0X: a channel at each end of the board - floor rail, side wall, lip
// over the board's end and a stop at the back.  The board slides in from the
// front; ribs on the lid stop it sliding out.
module vl_channels() {
    lip_y = VL_PCB_T + CLR;                        // lip underside, above the PCB
    top   = lip_y + VL_LIP_T;
    for (s = [-1, 1]) {
        p_in  = VL_L / 2 - VL_RAIL_W;               // rail's inner edge
        p_out = VL_L / 2 + 0.2 + VL_SIDE_T;         // side wall's outer face
        pr = function(a, b) s > 0 ? [a, b - a] : [-b, b - a];  // [start, size] mirrored
        // floor rail under the board end
        vbox(pr(p_in, VL_L / 2)[0], -VL_W / 2, -VL_Y, pr(p_in, VL_L / 2)[1], VL_W, VL_Y);
        // side wall and lip
        vbox(pr(VL_L / 2 + 0.2, p_out)[0], -VZ, -VL_Y,
             pr(VL_L / 2 + 0.2, p_out)[1], VZ + VL_W / 2, VL_Y + top);
        vbox(pr(p_in, p_out)[0], -VL_W / 2, lip_y, pr(p_in, p_out)[1], VL_W, VL_LIP_T);
        // back stop, from the back plate to the board's back edge
        vbox(pr(p_in, p_out)[0], -VZ, -VL_Y, pr(p_in, p_out)[1], VZ - VL_W / 2, VL_Y + top);
    }
}

module base() {
    difference() {
        union() {
            difference() {
                union() {
                    gbox([-WALL, -WALL, -BACK], [IW + 2 * WALL, IH + 2 * WALL, BACK + ID]);
                    ears(EAR_D, true);
                    tabs();
                }
                gbox([0, 0, 0], [IW, IH, ID + 1]);              // the inside
            }
            posts();
            esp_supports();
            vl_channels();
        }
        wall_cuts();
        post_holes();
        ear_holes(EAR_PILOT, ID - EAR_D - 2, ID + 1);
    }
}

// The lid: a plate with ears, two ribs that hold the ESP32 down at its USB
// end and its module end, and two ribs that stop the VL53L0X sliding forward.
module lid() {
    z_esp = E_Z + E_PCB_T + LID_GAP;              // just above the ESP32 PCB
    difference() {
        union() {
            gbox([-WALL, -WALL, ID], [IW + 2 * WALL, IH + 2 * WALL, LID_T]);
            for (x0 = [-WALL - EAR_W, IW + WALL - 0.01], y = EAR_Y)
                gbox([x0, y - EAR_L / 2, ID], [EAR_W + 0.01, EAR_L, LID_T]);
        }
        ear_holes(LID_HOLE, ID - 1, ID + LID_T + 1);
    }
    // ribs on the ESP32's two ends, between its pin rows: at the USB end
    // between the socket's legs and above its plug, at the module end on
    // the shortest board even when it hangs on the bottom stop
    ebox(-2.0, E_PLUG_B + 2.0, E_PCB_T + LID_GAP, 4.0, 4.5, ID - z_esp + 0.01);
    ebox(-5.0, E_L_MIN - CLR - 5.5, E_PCB_T + LID_GAP, 10.0, 4.5, ID - z_esp + 0.01);
    // ribs in front of the VL53L0X board's two ends
    for (s = [-1, 1])
        vbox(s > 0 ? VL_L / 2 - VL_RAIL_W : -VL_L / 2, VL_W / 2 + LID_GAP, -VL_Y + 0.3,
             VL_RAIL_W, ID - VZ - VL_W / 2 - LID_GAP + 0.01,
             VL_Y - 0.3 + VL_PCB_T + CLR + VL_LIP_T);
}

module printed() { base(); lid(); }

// ---------------------------------------------------------------- parts ----
BASE_SIZE = [IW + 2 * WALL + 2 * EAR_W, IH + 2 * WALL + 2 * TAB_L, BACK + ID];
LID_SIZE  = [IW + 2 * WALL + 2 * EAR_W, IH + 2 * WALL,
             ID + LID_T - (E_Z + E_PCB_T + LID_GAP)];

if (PART == "base") { echo("SIZE", BASE_SIZE); base(); }
else if (PART == "lid") lid();
else if (PART == "lid_print") {      // outside face down on the bed
    echo("SIZE", LID_SIZE);
    translate([0, 0, ID + LID_T]) rotate([180, 0, 0]) translate([0, 0, 0]) lid();
}
else if (PART == "clash")
    intersection() { printed(); body(WITH, -EPS); }
else if (PART == "clash_lid")      // lifted EPS: the lid only sits on the walls
    intersection() { base(); translate([0, 0, EPS]) lid(); }
else if (PART == "clash_ghosts")
    for (i = [0 : len(BODIES) - 2], j = [i + 1 : len(BODIES) - 1])
        intersection() { body(BODIES[i], -EPS); body(BODIES[j], -EPS); }
else if (PART == "assembly") {       // lid off, modules in place
    color("gainsboro") base();
    ghosts();
}
else if (PART == "exploded") {
    color("gainsboro") base();
    translate([0, 0, 45]) ghosts();
    color("lightsteelblue", 0.9) translate([0, 0, 95]) lid();
}
else if (PART == "below") {          // the bottom wall and its window
    color("gainsboro") base();
    color("purple")    vl53_ghost();
    color("darkgreen") esp32_ghost();
}
else if (PART == "fitcheck") fitcheck();

module ghosts() {
    color("steelblue")   module_ghost();
    color("darkgreen")   esp32_ghost();
    color("purple")      vl53_ghost();
    color("gold")        { plug_charger(); plug_usba(); plug_esp(); }
    color("red", 0.25)   sensor_cone();
    color("darkorange")  pigtail_parts();
    color("orange", 0.15) pigtail_room();
}

// Fit-check print: the left, top and bottom walls cut through their middle
// and laid flat, FIT_T thick, every hole in place, each seen from outside
// the box (the label reads the right way round).  Each keeps the edge of the
// back plate as its reference (LEFT: the long left edge; TOP, BOTTOM: the
// bottom edge): hold a module against its wall with the board's back face
// BACK + M_POST_H from that edge; the SMA hole's centre is BACK + SMA_Z from
// it.  Only the part of the left wall with holes in it is kept.
FIT_T = 1.2;
FIT_GAP = 6;
FIT_LEFT = [[-BACK, M_Y0 - 6], [ID, IH + WALL]];        // (z, y) window
FIT_TOP  = [[-IW - WALL, -BACK], [WALL, ID]];           // (-x, z) window
FIT_BOT  = [[-WALL, -BACK], [IW + WALL, ID]];           // (x, z) window
function span(w) = w[1] - w[0];
module fitcheck() {
    // left wall, cut at x = -WALL/2; seen from outside: (z, y)
    plate("LEFT", FIT_LEFT, [3, 3])
        translate([0, 0, -WALL / 2]) rotate([0, 90, 0]) base();
    // top wall, cut at y = IH + WALL/2; seen from above: (-x, z)
    translate([span(FIT_LEFT)[0] + FIT_GAP, 0, 0]) plate("TOP", FIT_TOP, [span(FIT_TOP)[0] - 18, 3])
        mirror([1, 0, 0]) translate([0, 0, IH + WALL / 2]) rotate([-90, 0, 0]) base();
    // bottom wall, cut at y = -WALL/2; seen from below: (x, z)
    translate([span(FIT_LEFT)[0] + FIT_GAP, span(FIT_TOP)[1] + FIT_GAP, 0])
        plate("BOTTOM", FIT_BOT, [3, 3])
            translate([0, 0, -WALL / 2]) rotate([-90, 0, 0]) base();
}
// Slice the child at z = 0, keep the window w = [lo, hi], move lo to the
// origin, extrude it and engrave a label at `at`, clear of the holes.
module plate(label, w, at) {
    difference() {
        linear_extrude(FIT_T) translate(-w[0]) intersection() {
            projection(cut = true) children();
            translate(w[0]) square(w[1] - w[0]);
        }
        translate([at[0], at[1], FIT_T - 0.6]) linear_extrude(1) text(label, size = 4);
    }
}
