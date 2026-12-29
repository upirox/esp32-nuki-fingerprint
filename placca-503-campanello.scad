// ============================================================
//  Custom plate for an Italian 503 wall box (3-module flush box)
//  1.3" SPI OLED display (Adafruit 938) | R503 fingerprint reader |
//  AM312 PIR | doorbell push button | buzzer
//  Layout seen from the street: display and reader on the top row (reader
//  on the right), push button under the reader, PIR and buzzer at the
//  bottom, tamper lever microswitch in the bottom-left corner of the box.
//  Tamper: lever microswitch pressed by the box wall
//  Perimeter seal: 2 mm rubber cord (nitrile or closed-cell silicone
//  foam) pressed into a groove on the back (seal = "cord"), or a TPU
//  gasket printed separately or as multi-material (seal = "tpu").
//
//  CORD: cut it as long as the groove, starting on one side of the drain
//  gap at the bottom and ending on the other. Push it into the groove
//  without pulling (if you stretch it, it shrinks back later) and seal
//  both ends with a drop of cyanoacrylate. It protrudes ~0.5 mm and gets
//  squeezed when the screws are tightened.
//
//  It screws straight onto the 503 box (83.5 mm screw spacing) instead
//  of the standard frame + cover plate.
//  All dimensions are in mm and can be changed below.
//  Before printing the final version, print a low-density test and
//  check the holes against the real parts.
// ============================================================

use <oxid_logo.scad>

/* [Part to export] */
// "plate":     the plate alone, front face on the bed: the STL to print
// "screw_cap": one cap for the 503 screws (print 2)
// "gasket":    TPU gasket (only with seal = "tpu")
// "rj45_tray": old RJ45 tray (only with use_rj45)
// "oled_test": the part of the plate around the display, to try the real module first
// "all":       assembled preview (switch, cord and caps drawn in place: do NOT export)
part = "all";

/* [Plate] */
plate_w      = 120;   // width
plate_h      = 85;    // height (covers the unplastered edge around the box)
plate_t      = 3.5;   // thickness (the R503 nut clamps up to ~10 mm)
corner_r     = 5;     // corner radius
edge_chamfer = 0.8;   // front edge chamfer

/* [OXID icon, engraved on the front, bottom-right] */
pl_logo       = true;
pl_logo_size  = 16;    // width (mm); simplified chip (no pins): strokes >= 0.65 mm
pl_logo_x     = 45;    // centre, seen from the street
pl_logo_y     = -31;
pl_logo_depth = 0.6;   // engraving depth (fill with paint, or leave it plain)

/* [503 box screws] */
screw_pitch  = 83.5;  // standard 503 screw spacing
screw_d      = 3.6;   // through hole
// screw_caps = false: black M3.5 x 20 countersunk, ISO 14581 T15
// (STM41 3.5x20 B: head 6.94-7.30 mm, 0.65 mm cylindrical rim, then 90°)
screw_head_d = 7.3;   // head Ø (max)
screw_head_c = 0.65;  // cylindrical rim on top of the cone
screw_head_cl= 0.3;   // diametral clearance: head ~0.15 mm below the face
// Hidden screws: each head sits in a counterbore closed by a flush printed
// cap (part = "screw_cap", print 2, same colour as the plate, front face on
// the bed). A 5 x 1 mm magnet glued in the cap holds it on the steel screw
// head (stainless screws are not magnetic: use a dot of neutral silicone).
// Remove it with a pin or a small suction cup. A boss on the back (it fits in
// the 2.5 mm recess of the box rim) keeps enough plastic under the head.
screw_caps   = false; // false: flush countersunk screws (see above)
cb_d         = 7.6;   // counterbore (cheese / pan head up to 7 mm)
head_h       = 2.2;   // screw head height (MEASURE IT)
cap_t        = 1.6;   // cap thickness (flush with the plate face)
cap_clear    = 0.1;   // per side: tight press fit, the magnet does the rest
cap_mag_d    = 5;     // magnet in the cap (0 = none)
cap_mag_h    = 1;
screw_boss_d = 11;    // boss on the back around the screw hole
screw_boss_h = 2.3;   // < box_recess (2.5): it never touches the box rim

/* [1.3" OLED display, 7-pin SPI module (35.5 x 33.6 board)] */
// Figures from the module drawing (supplier), all measured from the TOP-LEFT
// corner of the board seen from the front (header on top, notch at the bottom).
// From the back of the plate: a pocket for the board, then a deeper pocket for
// the whole glass (display and the strip below it), then the skin with the
// window on the viewing area. The BOARD rests on the floor of its pocket; the
// glass floats in its own pocket with clearance all round and a gap in front,
// so nothing presses on it (a glass resting on the skin broke). The soldered
// header pins stick out in front of the board: they get their own pocket. Four
// pegs from the floor of the board pocket go through the board holes.
// Print part = "oled_test" before the whole plate.
oled_x       = -17.3; // board centre, seen from the street (left of the reader)
oled_pcb_w   = 35.5;  // board
oled_pcb_h   = 33.6;
oled_pcb_t   = 1.6;   // board thickness (MEASURE)
oled_clr     = 0.55;  // clearance per side in the board pocket
oled_skin    = 0.8;   // skin in front of the glass (4 layers of 0.2): with 0.4 the pegs
                      // showed through as bumps on the face. Not 0: rain and dust
oled_glass_x = 0.5;   // glass: left edge from the board's left edge
oled_glass_top = 6.1; //        top edge from the board's top edge
oled_glass_w = 34.5;
oled_glass_h = 23;
oled_glass_t = 1.5;   // glass + adhesive tape in front of the board (MEASURE)
oled_glass_clr = 0.3; // clearance per side around the glass
oled_glass_gap = 0.2; // gap between the glass and the skin (the glass never touches it)
oled_va_top  = 7.2;   // viewing area (black): top edge from the board's top edge (6.1 + 1.1)
oled_va_w    = 31.42; //  centred across the board
oled_va_h    = 16.7;
oled_win_m   = 0.3;   // window = viewing area + this much per side
oled_hole_x  = 2.5;   // hole centres: left column from the left edge, spacing 30.5
oled_hole_dx = 30.5;
oled_hole_top = 3.0;  //  top row from the top edge; bottom row 28.6 lower (2.0 from the bottom)
oled_hole_dy = 28.6;
oled_pin_d   = 2.8;   // pegs for the 3.1 mm holes (secure with heat or glue)
oled_pin_h   = 2.5;   // peg length beyond the board
oled_hdr_x   = 10.13; // header: first pin from the left edge, 7 pins at 2.54
oled_hdr_n   = 7;
oled_hdr_top = 1.5;   //  pin row from the top edge
oled_hdr_d   = 2.2;   // pocket for the soldered pin ends, from the floor of the board pocket
                      //  (at most down to 0.4 mm from the face) (MEASURE the pin ends)
oled_notch_x = 10.7;  // notch in the bottom edge (flex stiffener of the glass): from the
oled_notch_w = 14;    //  left edge, width; it gets the glass depth, down to the glass
// The viewing area is 1.25 mm above the board centre: the board goes that much lower,
// so the window centre is on the same row as the reader.
oled_y       = 13 - (oled_pcb_h/2 - (oled_va_top + oled_va_h/2));   // board centre

/* [R503 reader (M25 thread, 28 mm flange)] */
r503_x       = 21;    // top row, right of the display; its nut (~32 mm) stays
r503_y       = 13;    //  4 mm from the right 503 screw boss
r503_hole_d  = 25.6;  // M25 thread clearance

/* [AM312 PIR (~10 mm lens, 12 mm wide)] */
pir_x        = -2;   // bottom row, under the display, between buzzer and push button
pir_y        = -17.5; // same horizontal axis as the push button and the buzzer
pir_hole_d   = 10.8;  // the 10.5 mm lens cylinder goes in from the front (10.3 too tight once printed)
pir_chamfer  = 0.5;   // 45° lead-in on the front face: removes the elephant foot of the
                      // first layers (front face is on the bed); hidden by the dome
pir_boss_h   = 3;     // centring ring behind the plate
pir_boss_w   = 1.6;

/* [Vandal-proof doorbell button (22 head, 19 hole, 14 thread, 27 depth)] */
btn_x        = 21;   // under the reader (same x); nut (~24 mm) 2.5 mm from the reader nut
btn_y        = -17.5; // same axis as the PIR and the buzzer
btn_hole_d   = 19.3;  // 19 mm mounting hole + clearance

/* [Buzzer (32.5 x 13 module, hidden behind the plate)] */
buzz_x        = -20;   // centre of the buzzer cylinder: bottom row, left of the PIR, right of
buzz_y        = -17.5; //  the tamper microswitch fin; same axis as PIR and button. Point the module PCB UP or RIGHT
                       //  (left is the microswitch, deeper in the box)
buzz_d        = 12;    // buzzer cylinder diameter
buzz_h        = 9.5;   // cylinder height above the PCB
buzz_ring_h   = 6;     // height of the retaining ring
buzz_ring_w   = 1.2;
buzz_lift     = 8;     // the buzzer sits on a tube this much further from the plate,
                       // so its PCB (bent pins underneath) clears the parts around it
buzz_ledge    = 1.5;   // ledge the buzzer rests on (the tube is a sound channel)
buzz_pcb_dir  = 1;     // (only for the optional post) the module can be turned freely:
                       // point its PCB DOWN, beside the display, away from the OLED wires
buzz_hole_off = 9.5;   // distance of the module's M3 hole from the buzzer centre
buzz_use_post = false; // the post would land on the OLED board: the module
                       // is held by the ring + a drop of hot glue
buzz_post_d   = 6;     // post for the module screw
buzz_screw_d  = 2.5;   // hole for an M3 self-tapping screw (or 2.9 mm)
sound_hole_d  = 1.4;   // small sound holes
sound_holes   = true;  // false = solid plate (much quieter sound)

/* [Reed tamper switch (14 x 3.2 mm body, 14 mm leads)] */
use_reed      = false; // removed: the lever microswitch alone does the tamper
// The reed sits in a cradle on the back, parallel to the bottom edge of
// the box. The magnet (6 x 2 mm) is glued to the inside wall of the box,
// facing ONE END of the reed body.
reed_x        = -38;   // centre of the reed body (bottom-left, close to the box bottom wall, ~4 mm from the side wall)
reed_y        = -26;   // closer to the box edge = stronger magnet effect
reed_len      = 14.4;  // 14 mm body + clearance
reed_w        = 3.5;   // 3.2 mm body + clearance
reed_wall     = 1.2;   // cradle wall thickness
reed_wall_h   = 3.4;   // wall height (the reed fits completely inside)

/* [503 box (BTicino-type datasheet) and how it sits in the wall] */
box_in_w     = 98.2;  // inner opening
box_in_h     = 62;
box_recess   = 2.5;   // box rim behind the wall surface (measured 2-3 mm)
box_depth    = 55;    // from the wall surface to the bottom of the box

/* [Lever microswitch tamper (standard 28 x 16 x 10, C/NO/NC)] */
// The switch sits inside the box, against a fin printed on the back of the
// plate, with its lever facing a side inner wall of the box. When the plate
// is screwed on, the lever slides along the box rim and stays pressed by the
// inner wall (ms_side): plate removed = lever released = alarm. Cut the lever to ms_lever_over mm beyond the body and bend it so
// that its tip stands ~4 mm off the body: test with a multimeter that it
// clicks when pressed flat against a wall ms_wall_gap mm from the body.
use_ms        = true;
ms_side       = -1;     // 1 = right inner wall, -1 = left (bottom-left corner)
ms_L          = 28;     // body length (along the depth of the box)
ms_H          = 16;     // body height: lever side faces the box wall
ms_T          = 10;     // body thickness (screws go through it)
ms_y          = -24;    // centre of the body thickness: bottom-left corner of the box. Body from
                        //  -29 to -19 (2 mm off the bottom wall), well below the box screw
                        //  column; the fin is above the body, so its screw heads face up
ms_wall_gap   = 4.5;    // lever face of the body to the box inner wall (1.5 was too tight: bend
                        //  the lever out so its tip still presses on the wall)
ms_lever_over = 10;     // lever length beyond the front end of the body (cut it)
ms_hole_d     = 3.1;    // body holes
// Holes in OPPOSITE CORNERS (measured: 3 mm from the short and the long side,
// 22 mm apart along the body; 3 + 22 + 3 = 28 mm body):
// [u, v] = u from the body end on the lever-tip side (towards the plate),
//          v from the lever face of the body (towards the box wall).
// One hole near the lever tip and far from the lever face, the other at the
// terminal end, next to the lever face.
ms_holes      = [[3, 13], [25, 3]];
ms_fin_t      = 3;      // fin the switch is screwed to (M3 self-tapping, or M2.5 + nut)
ms_pilot_d    = 2.6;

/* [RJ45 breakout pair (33 x 48 board, two jacks), on a tray behind the display] */
// The two breakouts (still joined, 33 x 48) lie on a tray screwed to two posts
// of the plate, ~30 mm behind it: everything on the plate (reader, display,
// button) is shallower. The jacks face RIGHT (towards the push button side,
// as seen from the street) and the plugs come from the conduit in the
// bottom-right corner. Wires from the plate parts reach the screw terminals
// on the left end. The tray is a separate part (part = "rj45_tray"),
// printed flat, held by 2 M3 self-tapping screws; the boards by 2 cable ties.
// Checked on the real boards: jack on one short end, lever terminals at the
// other end (wires enter from the end opposite the jack).
use_rj45      = false;  // OLD: replaced by JST pigtails (see below and the README)
rj_len        = 33;     // board length, jack end to terminal end (along x)
rj_w          = 48;     // the two boards side by side (along y)
rj_jack_x     = 0;      // x of the jack end of the boards (seen from the street)
rj_jack_h     = 14;     // jack height above the board (preview only, MEASURE)
rj_floor_z    = 30;     // tray underside, mm behind the plate's back
rj_floor_t    = 2.5;
rj_rail       = 3;      // side rails that keep the boards in place
rj_post_d     = 8;
rj_post_y     = 21;     // posts at (rj_jack_x - 1, +/- rj_post_y)

/* [Wiring: JST pigtails and cable-tie bridges on the back] */
// The two ethernet cables are soldered to JST pigtails (J1-J4); the mating
// pigtails go to the parts on the plate. Two bridges on the back, where the
// RJ45 posts used to be, take a cable tie each: tie the cables / connector
// bundle there, so a pull on the cables never reaches the solder joints or
// the parts. [x, y, a] seen from the street; a = 0: the tie runs left-right
// around the bridge, a = 90: up-down. Keep them clear of the R503 nut
// (~34 mm) and of the display board: the tie needs ~4 mm on both exit sides.
plate_ties = [[-32, -11, 0],    // left, under the display, above the microswitch fin
              [40, -22, 90]];   // bottom-right, near the conduit, clear of the button nut

/* [Seal] */
seal             = "cord";   // "cord" (rubber cord in the groove), "tpu" or "none"

/* [Rubber cord] */
cord_d           = 2;        // cord diameter
groove_w         = 2.0;      // groove width: = diameter, the cord stays in place
                             // (2.1 if it is hard to push in; closed-cell silicone foam: groove_depth 1.1)
groove_depth     = 1.45;     // depth: protrudes ~0.55 mm, ~27% squeeze
groove_inset     = 3;        // distance from the plate edge to the groove
                             // (for a 3 mm cord: groove_w 3, depth 2.2, plate_t 4)

/* [TPU gasket (only if seal = "tpu")] */
gasket_inset     = 2.5;      // distance from the plate edge
gasket_w         = 3;        // bead width
gasket_h         = 1.6;      // height (squeezed to ~1 mm when the screws are tight)
gasket_groove    = 0.6;      // depth of the seat in the plate
gasket_drain     = 6;        // gap at the bottom to let condensation out (0 = closed)

$fn = 96;

// ------------------------------------------------------------

module rounded_rect(w, h, r, t) {
    linear_extrude(t)
        offset(r) square([w - 2*r, h - 2*r], center = true);
}

module plate_body() {
    // body with a chamfer on the front edge (front face = z 0)
    hull() {
        translate([0, 0, edge_chamfer])
            rounded_rect(plate_w, plate_h, corner_r, plate_t - edge_chamfer);
        rounded_rect(plate_w - 2*edge_chamfer, plate_h - 2*edge_chamfer,
                     corner_r - edge_chamfer, plate_t);
    }
}

module screw_hole() {
    if (screw_caps) {
        translate([0, 0, -0.01]) cylinder(d = screw_d, h = plate_t + screw_boss_h + 0.02);
        // counterbore: cap on top of the screw head
        translate([0, 0, -0.01]) cylinder(d = cb_d, h = cap_t + head_h + 0.01);
    } else {
        translate([0, 0, -0.01]) cylinder(d = screw_d, h = plate_t + screw_boss_h + 0.02);
        // counterbore for the cylindrical rim, then the 90° countersink
        cs_d = screw_head_d + screw_head_cl;
        translate([0, 0, -0.01]) cylinder(d = cs_d, h = screw_head_c + 0.02);
        translate([0, 0, screw_head_c])
            cylinder(d1 = cs_d, d2 = screw_d, h = (cs_d - screw_d)/2 + 0.01);
    }
}
module screw_bosses() {
    for (sx = [-1, 1]) translate([sx*screw_pitch/2, 0, plate_t - 0.01])
        cylinder(d = screw_boss_d, h = screw_boss_h + 0.01);
}
// cap, front face on the bed (z = 0)
module screw_cap() {
    difference() {
        cylinder(d = cb_d - 2*cap_clear, h = cap_t);
        // small chamfer on the front edge: the joint becomes a fine line
        translate([0, 0, -0.01]) difference() {
            cylinder(d = cb_d, h = 0.31);
            cylinder(d1 = cb_d - 2*cap_clear - 0.6, d2 = cb_d - 2*cap_clear, h = 0.31);
        }
        if (cap_mag_d > 0) translate([0, 0, cap_t - cap_mag_h])
            cylinder(d = cap_mag_d + 0.2, h = cap_mag_h + 0.01);
    }
}
if (screw_caps) echo(str("SCREWS: ", plate_t + screw_boss_h - cap_t - head_h,
         " mm of plastic under the heads; caps: part = screw_cap (print 2)"));
else echo(str("SCREWS: countersunk, ", plate_t + screw_boss_h - screw_head_c
                                   - (screw_head_d + screw_head_cl - screw_d)/2,
         " mm of plastic under the heads; plastic at the screw ", plate_t + screw_boss_h, " mm"));

// board corners and its features, in plate coordinates (y up)
oled_l = oled_x - oled_pcb_w/2;          // left edge
oled_t = oled_y + oled_pcb_h/2;          // top edge
oled_floor = oled_skin + oled_glass_gap + oled_glass_t;   // floor of the board pocket
oled_pocket = plate_t - oled_floor;                       // board pocket depth from the back

module oled_window() {
    // board pocket, from the back down to the floor the board rests on
    translate([oled_l - oled_clr, oled_t - oled_pcb_h - oled_clr, oled_floor])
        cube([oled_pcb_w + 2*oled_clr, oled_pcb_h + 2*oled_clr, oled_pocket + 0.01]);
    // pocket for the whole glass, down to the skin
    translate([oled_l + oled_glass_x - oled_glass_clr,
               oled_t - oled_glass_top - oled_glass_h - oled_glass_clr, oled_skin])
        cube([oled_glass_w + 2*oled_glass_clr, oled_glass_h + 2*oled_glass_clr,
              oled_floor - oled_skin + 0.02]);
    // the flex stiffener in the bottom notch, same depth as the glass
    translate([oled_l + oled_notch_x - 0.5, oled_t - oled_pcb_h - oled_clr, oled_skin])
        cube([oled_notch_w + 1, oled_pcb_h - oled_glass_top - oled_glass_h + oled_clr + 0.5,
              oled_floor - oled_skin + 0.02]);
    // the soldered pin ends of the header
    hdr_z = max(oled_floor - oled_hdr_d, 0.4);
    translate([oled_l + oled_hdr_x - 1.6, oled_t - oled_hdr_top - 1.6, hdr_z])
        cube([(oled_hdr_n - 1)*2.54 + 3.2, 3.2, oled_floor - hdr_z + 0.02]);
    // window on the viewing area, through the skin, 45° bevel towards the face
    translate([oled_x, oled_t - oled_va_top - oled_va_h/2, -0.01])
    hull() {
        w = oled_va_w + 2*oled_win_m;
        h = oled_va_h + 2*oled_win_m;
        linear_extrude(0.01)
            offset(1) square([w + 2*oled_skin, h + 2*oled_skin] - [2, 2], center = true);
        translate([0, 0, oled_skin + 0.01])
            linear_extrude(0.02)
                offset(0.5) square([w, h] - [1, 1], center = true);
    }
}

module oled_mounts() {
    // pegs from the floor of the board pocket through the board holes
    for (cx = [0, 1], cy = [0, 1])
        translate([oled_l + oled_hole_x + cx*oled_hole_dx,
                   oled_t - oled_hole_top - cy*oled_hole_dy, oled_floor - 0.01])
            cylinder(d = oled_pin_d, h = oled_pcb_t + oled_pin_h + 0.01, $fn = 20);
}

module oled_preview() {
    translate([oled_l, oled_t - oled_pcb_h, oled_floor])
        color("navy", 0.6) cube([oled_pcb_w, oled_pcb_h, oled_pcb_t]);
    translate([oled_l + oled_glass_x, oled_t - oled_glass_top - oled_glass_h, oled_floor - oled_glass_t])
        color("black", 0.8) cube([oled_glass_w, oled_glass_h, oled_glass_t]);
}
echo(str("OLED: board pocket ", oled_pcb_w + 2*oled_clr, " x ", oled_pcb_h + 2*oled_clr, " mm, ",
         oled_pocket, " mm deep; glass pocket ", oled_glass_w + 2*oled_glass_clr, " x ",
         oled_glass_h + 2*oled_glass_clr, " mm; glass ", oled_skin + oled_glass_gap,
         " mm behind the face; board back ", oled_floor + oled_pcb_t - plate_t,
         " mm beyond the back of the plate"));

module pir_boss() {
    translate([pir_x, pir_y, plate_t])
        difference() {
            cylinder(d = 12.4 + 2*pir_boss_w, h = pir_boss_h);
            translate([0, 0, -0.01]) cylinder(d = 12.4, h = pir_boss_h + 0.02);
        }
}

module buzzer_mount() {
    // ring holding the buzzer cylinder, facing the plate
    translate([buzz_x, buzz_y, plate_t - 0.01])
        difference() {
            cylinder(d = buzz_d + 0.3 + 2*buzz_ring_w, h = buzz_lift + buzz_ring_h + 0.01);
            // sound channel from the grille to the buzzer
            translate([0, 0, -0.01]) cylinder(d = buzz_d - 2*buzz_ledge, h = buzz_lift + 0.03);
            // seat of the buzzer, above the ledge
            translate([0, 0, buzz_lift]) cylinder(d = buzz_d + 0.3, h = buzz_ring_h + 0.02);
        }
    // post for the screw: the PCB rests on the buzzer and is fixed here
    if (buzz_use_post)
    translate([buzz_x + buzz_pcb_dir*buzz_hole_off, buzz_y, plate_t])
        difference() {
            cylinder(d = buzz_post_d, h = buzz_lift + buzz_h);
            translate([0, 0, 2]) cylinder(d = buzz_screw_d, h = buzz_lift + buzz_h);
        }
}

module sound_grille() {
    // 7 small honeycomb holes in front of the buzzer
    if (sound_holes)
        for (p = concat([[0, 0]], [for (a = [0:60:300]) [3*cos(a), 3*sin(a)]]))
            translate([buzz_x + p[0], buzz_y + p[1], -0.01])
                cylinder(d = sound_hole_d, h = plate_t + 0.02, $fn = 24);
}

module reed_cradle() {
    // U cradle open at the ends for the leads; close it with hot glue
    translate([reed_x, reed_y, plate_t])
        difference() {
            translate([-(reed_len)/2, -(reed_w/2 + reed_wall), 0])
                cube([reed_len, reed_w + 2*reed_wall, reed_wall_h]);
            translate([-(reed_len)/2 - 0.1, -reed_w/2, -0.01])
                cube([reed_len + 0.2, reed_w, reed_wall_h + 0.02]);
        }
}

// perimeter ring (plan view) w wide at distance inset from the edge,
// with a drain gap at the bottom
module ring_2d(inset, w) {
    ow = plate_w - 2*inset;
    oh = plate_h - 2*inset;
    r  = max(corner_r - inset, 0.5);
    ri = max(r - w, 0.1);
    difference() {
        offset(r) square([ow - 2*r, oh - 2*r], center = true);
        offset(ri) square([ow - 2*w - 2*ri, oh - 2*w - 2*ri], center = true);
        if (gasket_drain > 0)
            translate([-gasket_drain/2, -plate_h/2 - 1]) square([gasket_drain, w + inset + 2]);
    }
}
module gasket_ring_2d() { ring_2d(gasket_inset, gasket_w); }
module groove_ring_2d() { ring_2d(groove_inset, groove_w); }

// cord (preview only): protrudes from the back of the plate
module cord_preview() {
    translate([0, 0, plate_t - groove_depth])
        linear_extrude(cord_d) offset(-(groove_w - cord_d)/2) groove_ring_2d();
}

// the gasket starts at the bottom of its seat and protrudes gasket_h from the back
module gasket() {
    translate([0, 0, plate_t - gasket_groove])
        linear_extrude(gasket_groove + gasket_h) gasket_ring_2d();
}

// lever microswitch: z of the front end of the body (towards the plate) so that
// the cut lever tip reaches the box rim
ms_z0 = plate_t + box_recess + 1 + ms_lever_over;
ms_xf = ms_side*(box_in_w/2 - ms_wall_gap);       // lever face of the body
ms_x0 = ms_side > 0 ? ms_xf - ms_H : ms_xf;        // body x range: ms_x0 .. ms_x0 + ms_H
// screw holes in plate coordinates: [x, z]
ms_hole_pos = [for (h = ms_holes) [ms_xf - ms_side*h[1], ms_z0 + h[0]]];

module microswitch_fin() {
    // fin above the switch (towards the top wall of the box), from the plate up
    fy = ms_y + ms_T/2;
    difference() {
        union() {
            translate([ms_x0, fy, plate_t - 0.5])
                cube([ms_H, ms_fin_t, ms_z0 + ms_L - plate_t + 0.5]);
            // gussets at the base
            for (gx = [ms_x0 + 1.5, ms_x0 + ms_H - 1.5 - 2])
                translate([gx, fy, plate_t - 0.5])
                    rotate([90, 0, 90]) linear_extrude(2)
                        polygon([[0, 0], [-4, 0], [0, 9]]);
        }
        // holes for the switch screws
        for (h = ms_hole_pos)
            translate([h[0], fy - 0.1, h[1]])
                rotate([-90, 0, 0]) cylinder(d = ms_pilot_d, h = ms_fin_t + 0.2, $fn = 24);
    }
}

// preview only: switch body and lever
module microswitch_preview() {
    color("DarkSlateGray") difference() {
        translate([ms_x0, ms_y - ms_T/2, ms_z0]) cube([ms_H, ms_T, ms_L]);
        for (h = ms_hole_pos) translate([h[0], ms_y - ms_T/2 - 0.1, h[1]])
            rotate([-90, 0, 0]) cylinder(d = ms_hole_d, h = ms_T + 0.2, $fn = 24);
    }
    color("Silver")   // lever, pressed against the wall
        hull() {
            translate([ms_xf + ms_side*0.25 - 0.25, ms_y - 2, ms_z0 + ms_L - 3]) cube([0.5, 4, 0.5]);
            translate([ms_xf + ms_side*(ms_wall_gap - 0.55) - 0.25, ms_y - 2, ms_z0 - ms_lever_over]) cube([0.5, 4, 0.5]);
        }
}

// RJ45 tray: posts on the plate, tray printed separately
rj_x0 = rj_jack_x - rj_len;           // terminal end of the boards
rj_posts = [[rj_jack_x - 1, rj_post_y], [rj_jack_x - 1, -rj_post_y]];

// bridge for a cable tie on the back: 5 mm wide, 2.5 mm high tunnel
module plate_tie(x, y, a = 0) {
    translate([x, y, plate_t - 0.1]) rotate([0, 0, a]) {
        for (sy = [-1, 1]) translate([-1.5, sy*3.5 - 0.9, 0]) cube([3, 1.8, 2.5 + 1.6 + 0.1]);
        translate([-1.5, -4.4, 2.5 + 0.1]) cube([3, 8.8, 1.6]);
    }
}

module rj45_posts() {
    for (p = rj_posts) translate([p[0], p[1], plate_t - 0.5])
        difference() {
            cylinder(d = rj_post_d, h = rj_floor_z + 0.5, $fn = 32);
            translate([0, 0, rj_floor_z - 8]) cylinder(d = 2.6, h = 9, $fn = 20);  // M3 self-tapping
        }
}

// tray in its own coordinates, underside at z = 0 (as printed)
module rj45_tray() {
    tw = rj_w + 0.6 + 2*rj_rail;           // overall width (y)
    tl = rj_len + 0.6 + rj_rail;           // overall length (x), open on the jack side
    difference() {
        union() {
            translate([rj_x0 - 0.3 - rj_rail, -tw/2, 0]) cube([tl, tw, rj_floor_t]);
            // low stop at the terminal end (1.5 mm: lower than the board, so it
            // never covers the wire entries of the lever terminals) and rails
            // on the two long sides (height 4)
            translate([rj_x0 - 0.3 - rj_rail, -tw/2, 0]) cube([rj_rail, tw, rj_floor_t + 1.5]);
            for (sy = [-1, 1]) translate([rj_x0 - 0.3 - rj_rail, sy > 0 ? tw/2 - rj_rail : -tw/2, 0])
                cube([tl, rj_rail, rj_floor_t + 4]);
            // stiffening ribs underneath, between the posts
            translate([rj_jack_x - 4, -rj_post_y, -0.01]) cube([3, 2*rj_post_y, rj_floor_t]);
        }
        // screw holes over the posts (countersunk on top)
        for (p = rj_posts) translate([p[0], p[1], -0.1]) {
            cylinder(d = 3.4, h = rj_floor_t + 0.2, $fn = 20);
            translate([0, 0, rj_floor_t - 1.6]) cylinder(d1 = 3.4, d2 = 6.4, h = 1.7, $fn = 24);
        }
        // cable tie slots across the boards
        for (sy = [-1, 1]) translate([rj_x0 + rj_len*0.45 - 2, sy*(rj_w/2 + 0.3 + rj_rail/2) - 0.9, -0.1])
            cube([4, 1.8, rj_floor_t + 4.2]);
    }
}

module rj45_preview() {
    translate([0, 0, plate_t + rj_floor_z]) {
        color("Peru") rj45_tray();
        color("DarkGreen") translate([rj_x0, -rj_w/2, rj_floor_t]) cube([rj_len, rj_w, 1.6]);
        for (sy = [-1, 1]) color("Silver")
            translate([rj_jack_x - 16, sy*rj_w/4 - 8, rj_floor_t + 1.6]) cube([16, 16, rj_jack_h]);
    }
}

module plate() {
difference() {
    union() { plate_body(); screw_bosses(); }

    // gasket seat on the back
    if (seal == "tpu")
        translate([0, 0, plate_t - gasket_groove])
            linear_extrude(gasket_groove + 0.01) gasket_ring_2d();
    // groove for the rubber cord
    if (seal == "cord")
        translate([0, 0, plate_t - groove_depth])
            linear_extrude(groove_depth + 0.01) groove_ring_2d();

    sound_grille();

    for (sx = [-1, 1]) translate([sx*screw_pitch/2, 0, 0]) screw_hole();

    oled_window();

    // small logo, engraved on the front face
    if (pl_logo) translate([pl_logo_x, pl_logo_y, -0.01])
        linear_extrude(pl_logo_depth + 0.01) oxid_icon_2d(pl_logo_size, simple = true);

    translate([r503_x, r503_y, -0.01]) cylinder(d = r503_hole_d, h = plate_t + 0.02);
    translate([pir_x,  pir_y,  -0.01]) cylinder(d = pir_hole_d,  h = plate_t + 0.02);
    translate([pir_x,  pir_y,  -0.01])
        cylinder(d1 = pir_hole_d + 2*pir_chamfer + 0.02, d2 = pir_hole_d, h = pir_chamfer + 0.01);
    translate([btn_x,  btn_y,  -0.01]) cylinder(d = btn_hole_d,  h = plate_t + 0.02);
}

oled_mounts();
pir_boss();
buzzer_mount();
if (use_reed) reed_cradle();
if (use_ms) microswitch_fin();
if (use_rj45) rj45_posts();
for (t = plate_ties) plate_tie(t[0], t[1], len(t) > 2 ? t[2] : 0);
}

// All x positions in this file are "seen from the street". The front face is
// at z = 0 and the back towards +z, so the street looks at the plate from -z,
// where +x would appear on the LEFT: mirror everything on x, so that the
// printed plate matches the layout as seen from the street (and the logo
// reads the right way).
mirror([1, 0, 0]) {
if (part == "plate" || part == "all") plate();
if (screw_caps && part == "screw_cap") screw_cap();
if (screw_caps && part == "all") for (sx = [-1, 1])
    color("DimGray") translate([sx*screw_pitch/2, 0, -12]) screw_cap();
if (use_rj45 && part == "rj45_tray") rj45_tray();
if (use_rj45 && part == "all") rj45_preview();
if (seal == "tpu" && (part == "gasket" || part == "all")) color("DimGray") gasket();
if (seal == "cord" && part == "all") color("Black") cord_preview();
if (use_ms && part == "all") microswitch_preview();
if (part == "all") oled_preview();
if (part == "oled_test") intersection() {
    plate();
    translate([oled_l - 3, oled_t - oled_pcb_h - 3, -1])
        cube([oled_pcb_w + 6, oled_pcb_h + 6, 1 + oled_floor + oled_pcb_t + oled_pin_h + 0.05]);
}
}
echo(str("MICROSWITCH: body from ", ms_z0 - plate_t, " to ", ms_z0 + ms_L - plate_t,
         " mm behind the plate, terminals to ", ms_z0 + ms_L + 8 - plate_t,
         " (box depth ", box_depth, "). Lever cut to ", ms_lever_over, " mm beyond the body."));

// The front face is the one on the print bed (z = 0):
// print it like this, no supports. The back faces up.
