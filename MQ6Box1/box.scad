// MQ6Box1 - 3D-printed wall box for a kitchen LPG leak detector: an MQ-6
// gas sensor module, a 30-pin ESP32 devkit and an 18650 Battery Shield V3,
// hung upright low on the kitchen wall with the sensor's mesh cap poking
// out of the bottom wall.  LPG is heavier than air.  VL53L0XBox1's box,
// with the MQ-6 in place of its VL53L0X; see docs/DESIGN.md.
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
                    // | clash_slide
WITH = "";          // with PART="clash": the body to intersect with the print
MQ_GHOST = "fit";   // the MQ-6 ghost's board: fit | back | front (see MQG_W)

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
// The 5 V outputs are bare pads (both datasheets): three 5V/GND pairs along
// the edge facing the ESP32, at about 1/4, 1/2 and 3/4 of its length.  The
// MQ-6's two power wires are soldered to the pair nearest the USB-A end.
M_PAD_U      = M_L / 4;     // MEASURE that pair's centre, along u
M_PAD_V      = M_W - 1.5;   // MEASURE ... and in from the edge
M_PAD_WIRE_H = 8.0;         // the soldered wires rise this far, then bend over

// ---------------------------------------------- ESP32 30-pin devkit (E) ----
// Module-local axes:  a across the board (centred);  b along it from the
// USB end (0) to the antenna end;  c up from the component side of the PCB,
// toward the lid.  The board lies pins-up, so its components face the back.
// Body size from VL53L0XDesign3/tools/params.py.
E_L      = 51.5;
E_W      = 28.3;
E_PCB_T  = 1.6;
E_ROW    = 22.86;           // MEASURE row spacing: 0.9" (most DOIT boards)
E_PIN1   = 7.97;            // MEASURE antenna end -> first pin centre
                            // (rows centred: (51.5 - 14 * 2.54) / 2)
E_BACK   = 4.0;             // MEASURE tallest part on the component side
E_PARTS_W = 24.9;           // those parts (and the pin solder joints) lie
                            // within this width; the rails sit outside it
WROOM    = [18.0, 25.5, 3.1];   // ESP32 module: width, length, height
WROOM_INSET = 0.0;          // MEASURE antenna end of the module to board end
E_MICRO  = [8.0, 5.5, 3.0]; // micro-USB receptacle: width, depth, height
E_MICRO_OVER = 0.5;         // MEASURE how far it sticks out past the USB end
HDR_T    = 2.5;             // header plastic
DUPONT_L = 14.0;            // Dupont housing on a pin
WIRE_BEND = 5.0;            // room for the wire to bend over

// ------------------------------------------- MQ-6 gas sensor module (Q) ----
// Module-local axes:  p along the board (centred), + toward the header end;
// q across it (centred), + toward the lid;  h up from the board's sensor-side
// face.  It lies sensor-down, and the sensor's mesh cap pokes out of the
// bottom wall.  Sources: the seller's listing (32 mm long, 5 V); the MQ-6
// datasheet's drawing of the mesh-cap package; MQ6Design1/tools/params.py
// (32 x 22 board, sensor 2 mm off centre away from the header, header row
// 14 mm from the centre).
MQ_L      = 32.0;           // seller
MQ_W      = 22.0;           // MEASURE sellers give 20-22
MQ_W_MIN  = 20.0;           // the holder also takes a board this narrow; it
                            // floats front to back (MQ_FLOAT_B, MQ_FLOAT_F)
MQ_PCB_T  = 1.6;            // MEASURE
// The sensor: a bakelite base, then the mesh cap.  The drawing dimensions
// only the 23 +- 0.3 overall height, pins included; the heights are scaled
// from it.  The 16.8 +- 0.5 comes from the lower drawing (the metal-can
// package) and matches the cap; its 16.5 height does not apply.
MQ_BASE_D = 20.0;           // datasheet drawing
MQ_BASE_H = 5.3;            // MEASURE scaled from the drawing
MQ_CAP_D  = 17.3;           // the cap at its widest: 16.8 + 0.5
MQ_CAP_H  = 9.9;            // MEASURE scaled from the drawing
MQ_SEAT   = 2.0;            // the base may sit up to this far proud of the board
MQ_PEEK   = 3.0;            // the mesh's tip past the bottom wall's outside
                            // face, sensor flush (MQ_SEAT more if it isn't)
MQ_CAN_P  = -2.0;           // MEASURE sensor centre, along p
MQ_PINS   = 4;              // VCC GND DO AO, in a row across q
MQ_PIN_P  = 14.0;           // MEASURE header row, along p
MQ_JOINT_H = 1.5;           // MEASURE header solder joints below the board
MQ_PARTS_P = [-13.0, 11.5]; // MEASURE comparator, trimmer, LEDs: along p ...
MQ_PARTS_H = 5.0;           // ... and how tall, on the component side

// The sensor's slot in the bottom wall: round at the back, open toward the
// lid like the antenna slot, so the board slides in from the front with the
// cap in the slot.  A lid tongue closes the front, its end curved round the
// cap.  The tongue starts MQ_TONGUE_Z in front of the slot's centre, where
// the tips either side of the curve are 1.2 mm wide.
MQ_HOLE_D   = MQ_CAP_D + 2 * CLR;
MQ_TONGUE_Z = 5.0;
// Air path: vents in the top wall over the shield column let the heater's
// warm air out.  They run front to back (z), so they print without overhangs.
SLOT_W     = 1.6;           // no finger gets in
SLOT_PITCH = 3.2;
VENT_N     = 6;
VENT_L     = 18.0;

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
// The antenna end passes through the top wall.  The first header pin stays
// inside the box with its Dupont housing, so the header plastic butts on the
// wall from inside and the antenna sticks out E_PIN1 - 1.27 - WALL.
E_OUT = E_PIN1 - 1.27 - WALL;
E_Y0  = IH + WALL + E_OUT - E_L;        // USB end of the ESP32 PCB
MQ_X  = IW - CLR - MQ_L / 2;            // MQ-6 board centre: header end at
                                        // the right wall
MQ_Y  = MQ_BASE_H + MQ_CAP_H - WALL - MQ_PEEK;  // underside of the MQ-6
                                        // board: the mesh pokes MQ_PEEK out
MQ_Z  = ID / 2;
MQ_HOLE_X = MQ_X + MQ_CAN_P;            // the sensor's centre line
assert(MQ_PEEK > 0, "MQ_PEEK: the mesh must reach past the bottom wall");
// A board narrower than MQ_W floats between the back stops and the lid
// ribs, so its sensor can sit up to MQ_FLOAT_B behind MQ_Z or MQ_FLOAT_F in
// front of it.
MQ_FLOAT_B = (MQ_W - MQ_W_MIN) / 2;
MQ_FLOAT_F = (MQ_W - MQ_W_MIN) / 2 + LID_GAP;
// The MQ-6 ghost's board.  "fit" is MQ_W wide and centred: the previews
// show it.  "back" and "front" are MQ_W_MIN wide, against the back stops or
// against the lid ribs.  make check renders all three.  Box geometry uses
// MQ_W and the floats; only the ghost uses MQG_W and MQG_Q.
assert(MQ_GHOST == "fit" || MQ_GHOST == "back" || MQ_GHOST == "front",
       str("MQ_GHOST: ", MQ_GHOST));
MQG_W = MQ_GHOST == "fit" ? MQ_W : MQ_W_MIN;
MQG_Q = MQ_GHOST == "back" ? -MQ_FLOAT_B : MQ_GHOST == "front" ? MQ_FLOAT_F : 0;
VENT_X   = M_X0 + M_W / 2;              // over the shield column

// ---------------------------------------------------------------- helpers --
// Axis-aligned box from its min corner p and size s, grown by g on each side.
module gbox(p, s, g = 0) translate(p - [g, g, g]) cube(s + [2 * g, 2 * g, 2 * g]);

// Boxes in each module's own axes.
module mbox(u, v, w, du, dv, dw, g = 0)
    gbox([M_X0 + v, M_Y0 + u, M_Z + w], [dv, du, dw], g);
module ebox(a, b, c, da, db, dc, g = 0)
    gbox([EX + a, E_Y0 + b, E_Z + c], [da, db, dc], g);
module qbox(p, q, h, dp, dq, dh, g = 0)
    gbox([MQ_X + p, MQ_Y + h, MQ_Z + q], [dp, dh, dq], g);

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
    mbox(M_PAD_U - 2.54, M_PAD_V - 1.27, M_PCB_T,                     // 5 V pad
         5.08, 2.54, M_PAD_WIRE_H, g);                                // wires
}

// Pins 1..15 run from the antenna end; header, Dupont housings and wire bend
// stack up from the pin side.
E_HDR_B0 = E_L - E_PIN1 - 14 * 2.54 - 1.27;
module esp32_ghost(g = 0) {
    ebox(-E_W / 2, 0, 0, E_W, E_L, E_PCB_T, g);                       // PCB
    ebox(-WROOM[0] / 2, E_L - WROOM_INSET - WROOM[1], -WROOM[2],      // module
         WROOM[0], WROOM[1], WROOM[2], g);
    ebox(-E_PARTS_W / 2, 0, -E_BACK,                                  // parts
         E_PARTS_W, E_L - WROOM_INSET - WROOM[1], E_BACK, g);
    ebox(-E_MICRO[0] / 2, -E_MICRO_OVER, -E_MICRO[2],                 // USB
         E_MICRO[0], E_MICRO[1], E_MICRO[2], g);
    for (s = [-1, 1])
        ebox(s * E_ROW / 2 - 1.27, E_HDR_B0, E_PCB_T,                 // header
             2.54, 15 * 2.54, HDR_T + DUPONT_L + WIRE_BEND, g);       // + Dupont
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
          E_Y0 - E_MICRO_OVER - PLUG_GAP - ESP_PLUG_L,
          E_Z - E_MICRO[2] / 2 - MICRO_PLUG[1] / 2],
         [MICRO_PLUG[0], ESP_PLUG_L, MICRO_PLUG[1]], g);

// The MQ-6: the board; the sensor below it, its base anywhere from flush
// on the board to MQ_SEAT proud, then its mesh cap through the bottom wall;
// the parts above the board; the header's solder joints below the board
// and the header with its Dupont housings and wire bend above it.
module mq6_ghost(g = 0) translate([0, 0, MQG_Q]) {
    qbox(-MQ_L / 2, -MQG_W / 2, 0, MQ_L, MQG_W, MQ_PCB_T, g);         // PCB
    translate([MQ_HOLE_X, MQ_Y + g, MQ_Z]) rotate([90, 0, 0]) {       // sensor,
        cylinder(d = MQ_BASE_D + 2 * g, h = MQ_SEAT + MQ_BASE_H + 2 * g);   // down
        cylinder(d = MQ_CAP_D + 2 * g,
                 h = MQ_SEAT + MQ_BASE_H + MQ_CAP_H + 2 * g);
    }
    qbox(MQ_PARTS_P[0], -MQG_W / 2, MQ_PCB_T,                         // parts
         MQ_PARTS_P[1] - MQ_PARTS_P[0], MQG_W, MQ_PARTS_H, g);
    qbox(MQ_PIN_P - 1.27, -MQ_PINS * 2.54 / 2, -MQ_JOINT_H,           // joints
         2.54, MQ_PINS * 2.54, MQ_JOINT_H, g);
    qbox(MQ_PIN_P - 1.27, -MQ_PINS * 2.54 / 2, MQ_PCB_T,              // header
         2.54, MQ_PINS * 2.54, HDR_T + DUPONT_L + WIRE_BEND, g);      // + Dupont
}

// The MQ-6 slid out toward the lid in 2 mm steps: the path it takes going
// in, with its jumpers on.  Each part of the ghost is longer than a step in
// z, so the steps join up.
module mq6_slide(g = 0) for (dz = [0 : 2 : ID]) translate([0, 0, dz]) mq6_ghost(g);

// Slots: n of them SLOT_W wide, SLOT_PITCH apart in x and centred on cx,
// len long in z and centred on cz, from y0 to y1.  The airway and the wall
// cuts use the same rectangles.
module slots(n, cx, cz, len, y0, y1, g = 0)
    for (k = [0 : n - 1])
        gbox([cx + (k - (n - 1) / 2) * SLOT_PITCH - SLOT_W / 2, y0, cz - len / 2],
             [SLOT_W, y1 - y0, len], g);
module vents(y0, y1, g = 0)  slots(VENT_N, VENT_X, ID / 2, VENT_L, y0, y1, g);

// A cylinder of diameter d on the sensor's centre line, from y0 to y1.
module mq_round(d, y0, y1)
    translate([MQ_HOLE_X, y1, MQ_Z]) rotate([90, 0, 0]) cylinder(d = d, h = y1 - y0);

// The air path, which nothing printed may enter: the vent slots through the
// top wall, which let the heater's warm air out.  The mesh meets the room's
// air outside the box.
module airway(g = 0) vents(IH, IH + WALL, g);

BODIES = ["module", "esp32", "mq6", "plug_charger", "plug_usba", "plug_esp", "airway"];
module body(name, g = 0) {
    if (name == "module")            module_ghost(g);
    else if (name == "esp32")        esp32_ghost(g);
    else if (name == "mq6")          mq6_ghost(g);
    else if (name == "plug_charger") plug_charger(g);
    else if (name == "plug_usba")    plug_usba(g);
    else if (name == "plug_esp")     plug_esp(g);
    else if (name == "airway")       airway(g);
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
MQ_LEDGE  = 2.0;            // MQ-6 holder: ledges under the board's ends
MQ_SIDE_T = 1.5;            // ... the far end's side wall
MQ_LIP_T  = 1.0;            // ... its lip over the board's end
MQ_SPLIT  = 6.5;            // ... header-end ledge ends this far behind the
                            // centre, and the lid's finger starts this far in
                            // front: the joints are within 5.08, + MQ_FLOAT_F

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
    // antenna slot through the top wall, open toward the lid: the board
    // drops in from the front.  The narrow lower part takes the ESP32
    // module on the board's back; the board's edges rest on the wide part's
    // floor at E_Z.
    gbox([EX - E_W / 2 - CLR, IH - 1, E_Z], [E_W + 2 * CLR, WALL + 2, ID - E_Z + 1]);
    gbox([EX - WROOM[0] / 2 - CLR, IH - 1, E_Z - WROOM[2] - CLR],
         [WROOM[0] + 2 * CLR, WALL + 2, WROOM[2] + CLR + 0.01]);
    // the sensor's slot through the bottom wall, open toward the lid; its
    // round end is MQ_FLOAT_B behind MQ_Z, for a narrow board at the back
    translate([0, 0, -MQ_FLOAT_B]) mq_round(MQ_HOLE_D, -WALL - 1, 0.01);
    gbox([MQ_HOLE_X - MQ_HOLE_D / 2, -WALL - 1, MQ_Z - MQ_FLOAT_B],
         [MQ_HOLE_D, WALL + 1.01, ID - MQ_Z + MQ_FLOAT_B + 1]);
    // vents through the top wall, over the shield column
    vents(IH - 0.01, IH + WALL + 1);
}

// Four posts under the module's corner holes, each with a pilot hole.
M_POSTS = [for (u = [M_HOLE_INSET, M_L - M_HOLE_INSET], v = [M_HOLE_INSET, M_W - M_HOLE_INSET])
           [M_X0 + v, M_Y0 + u]];
module posts()       for (p = M_POSTS) translate([p[0], p[1], -0.01]) cylinder(d = M_POST_D, h = M_Z + 0.01);
module post_holes()  for (p = M_POSTS) translate([p[0], p[1], -1.5]) cylinder(d = M_POST_PILOT, h = M_Z + 2);

// ESP32: rails under its two long edges (outside the parts on its back) and
// two stops under its USB end, beside the plug.  The header plastic stops it
// at the top wall; the lid's tongue and rib hold it down.
module esp_supports() {
    for (s = [-1, 1]) {
        ebox(s > 0 ? E_PARTS_W / 2 + CLR : -E_W / 2 + 0.1, 2.0, -E_Z,
             E_W / 2 - 0.1 - E_PARTS_W / 2 - CLR, E_L - E_OUT - WALL - 2.0, E_Z);
        ebox(s > 0 ? 7.0 : -13.0, -3.0, -E_Z, 6.0, 3.0, E_Z + E_PCB_T);
    }
}

// MQ-6: the board slides in from the front onto two ledges, its mesh cap in
// the bottom wall's slot.  The ledges hold it so the mesh pokes MQ_PEEK out,
// and keep the sensor's base off the floor.  At the far end: a ledge under the
// board, a side wall with a lip over the board's end, and a back stop.  At
// the header end the header's solder joints stick out under the board and
// pass over the front of the box as it slides in, so the ledge is only
// behind them, MQ_SPLIT from the centre.  It joins the right wall, which is
// the end stop, and a back stop.  Nothing goes over the header.  Lid ribs in
// front of both ends stop the board sliding out, and a finger on the
// header-end rib takes the board's front corner.
module mq_holder() {
    lip_h  = MQ_PCB_T + CLR;                       // lip underside, above the board
    top    = lip_h + MQ_LIP_T;
    p0     = -MQ_L / 2;                            // far end
    p_side = p0 - 0.2 - MQ_SIDE_T;                 // side wall's outer face
    qbox(p0, -MQ_W / 2, -MQ_Y, MQ_LEDGE, MQ_W, MQ_Y);                       // ledge
    qbox(p_side, -MQ_Z, -MQ_Y, MQ_SIDE_T, MQ_Z + MQ_W / 2, MQ_Y + top);     // side
    qbox(p_side, -MQ_W / 2, lip_h, p0 + MQ_LEDGE - p_side, MQ_W, MQ_LIP_T); // lip
    qbox(p_side, -MQ_Z, -MQ_Y, p0 + MQ_LEDGE - p_side, MQ_Z - MQ_W / 2,     // back
         MQ_Y + top);                                                       // stop
    p1 = MQ_L / 2 - MQ_LEDGE;                      // header end
    pw = IW - MQ_X + 0.01;                         // into the right wall
    qbox(p1, -MQ_W / 2, -MQ_Y, pw - p1, MQ_W / 2 - MQ_SPLIT, MQ_Y);          // ledge
    qbox(p1, -MQ_Z, -MQ_Y, pw - p1, MQ_Z - MQ_W / 2, MQ_Y + top);           // back stop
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
            mq_holder();
        }
        wall_cuts();
        post_holes();
        ear_holes(EAR_PILOT, ID - EAR_D - 2, ID + 1);
    }
}

// The lid: a plate with ears, a tongue that closes the antenna slot and
// presses the ESP32 down, a rib on the ESP32's USB end, two ribs that stop
// the MQ-6 sliding forward, a finger under its front corner, and a tongue
// that closes the sensor's slot.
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
    // tongue: fills the antenna slot above the board, inside the wall
    gbox([EX - E_W / 2 - CLR + LID_GAP, IH, z_esp],
         [E_W + 2 * CLR - 2 * LID_GAP, WALL, ID - z_esp + 0.01]);
    // rib on the ESP32's USB end, between its pin rows
    ebox(-5.0, 1.0, E_PCB_T + LID_GAP, 10.0, 4.5, ID - z_esp + 0.01);
    // ribs in front of the MQ-6 board's two ends, over its ledges
    for (p0 = [-MQ_L / 2, MQ_L / 2 - MQ_LEDGE])
        qbox(p0, MQ_W / 2 + LID_GAP, -2.0,
             MQ_LEDGE, ID - MQ_Z - MQ_W / 2 - LID_GAP + 0.01,
             2.0 + MQ_PCB_T + CLR + MQ_LIP_T);
    // tongue: closes the sensor's slot in front of the cap, inside the wall;
    // its curve is MQ_FLOAT_F in front of MQ_Z, for a narrow board at the front
    difference() {
        gbox([MQ_HOLE_X - MQ_HOLE_D / 2 + LID_GAP, -WALL, MQ_Z + MQ_FLOAT_F + MQ_TONGUE_Z],
             [MQ_HOLE_D - 2 * LID_GAP, WALL, ID - MQ_Z - MQ_FLOAT_F - MQ_TONGUE_Z + 0.01]);
        translate([0, 0, MQ_FLOAT_F]) mq_round(MQ_HOLE_D + 2 * LID_GAP, -WALL - 1, 1);
    }
    // finger under the front corner of the board's header end, in front of
    // the header's solder joints: the base has no ledge there, because the
    // joints pass over that spot as the board slides in
    qbox(MQ_L / 2 - MQ_LEDGE, MQ_SPLIT, -2.0,
         MQ_LEDGE, ID - MQ_Z - MQ_SPLIT + 0.01, 2.0 - LID_GAP);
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
else if (PART == "clash_slide")    // the lid goes on after the MQ-6
    intersection() { base(); mq6_slide(-EPS); }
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
else if (PART == "below") {          // lid on: the mesh in its slot
    color("gainsboro") base();
    color("lightsteelblue") lid();
    color("dimgray")   mq6_ghost();
    color("darkgreen") esp32_ghost();
}
else if (PART == "fitcheck") fitcheck();

module ghosts() {
    color("steelblue")   module_ghost();
    color("darkgreen")   esp32_ghost();
    color("dimgray")     mq6_ghost();
    color("gold")        { plug_charger(); plug_usba(); plug_esp(); }
    color("skyblue", 0.4) airway();
}

// Fit-check print: the left, top and bottom walls cut through their middle
// and laid flat, FIT_T thick, every hole in place, each seen from outside
// the box (the label reads the right way round).  Each keeps the edge of the
// back plate as its reference (LEFT: the long left edge; TOP, BOTTOM: the
// bottom edge): hold a module against its wall with the board's back face
// BACK + M_POST_H (or BACK + E_Z) from that edge.  Only the part of the left
// wall with holes in it is kept.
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
