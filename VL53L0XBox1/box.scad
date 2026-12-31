// VL53L0XBox1 - 3D-printed wall box for a VL53L0X, a 30-pin ESP32 devkit
// and an 18650 Battery Shield V3, hung upright inside a water tank with the
// sensor looking down at the water.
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
// The antenna end passes through the top wall.  The first header pin stays
// inside the box with its Dupont housing, so the header plastic butts on the
// wall from inside and the antenna sticks out E_PIN1 - 1.27 - WALL.
E_OUT = E_PIN1 - 1.27 - WALL;
E_Y0  = IH + WALL + E_OUT - E_L;        // USB end of the ESP32 PCB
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
          E_Y0 - E_MICRO_OVER - PLUG_GAP - ESP_PLUG_L,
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

BODIES = ["module", "esp32", "vl53", "plug_charger", "plug_usba", "plug_esp", "cone"];
module body(name, g = 0) {
    if (name == "module")            module_ghost(g);
    else if (name == "esp32")        esp32_ghost(g);
    else if (name == "vl53")         vl53_ghost(g);
    else if (name == "plug_charger") plug_charger(g);
    else if (name == "plug_usba")    plug_usba(g);
    else if (name == "plug_esp")     plug_esp(g);
    else if (name == "cone")         sensor_cone(g);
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
CLR   = 0.3;                // gap round a board edge in a slot or channel
LID_GAP = 0.15;             // lid features stop this short of what they hold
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
    // antenna slot through the top wall, open toward the lid: the board
    // drops in from the front.  The narrow lower part takes the ESP32
    // module on the board's back; the board's edges rest on the wide part's
    // floor at E_Z.
    gbox([EX - E_W / 2 - CLR, IH - 1, E_Z], [E_W + 2 * CLR, WALL + 2, ID - E_Z + 1]);
    gbox([EX - WROOM[0] / 2 - CLR, IH - 1, E_Z - WROOM[2] - CLR],
         [WROOM[0] + 2 * CLR, WALL + 2, WROOM[2] + CLR + 0.01]);
    // sensor window through the bottom wall, under the chip
    gbox([VX + VL_CHIP[0] - WIN[0] / 2, -WALL - 1, VZ + VL_CHIP[1] - WIN[1] / 2],
         [WIN[0], WALL + 1.01, WIN[1]]);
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

// The lid: a plate with ears, a tongue that closes the antenna slot and
// presses the ESP32 down, a rib on the ESP32's USB end, and two ribs that
// stop the VL53L0X sliding forward.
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
else if (PART == "below") {          // the bottom wall: window and antenna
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
