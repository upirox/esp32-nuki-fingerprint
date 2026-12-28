// ============================================================
//  Indoor enclosure for the CUSTOM CARRIER PCB (pcb/kicad, 92 x 106 mm)
//  Derived from scatola-esp32-interna.scad (DevKit + terminal board build):
//  same outer size, same cable opening in the right wall, same battery bay
//  and door, same LED window, same logo, same lid magnets.
//  What changes:
//    - one board on 4 standoffs instead of ESP32 board + PSU board + PowerBoost
//      cradle + divider board; the PowerBoost is stacked on the carrier (J8);
//    - the board sits against the LEFT wall: the USB-C (J3) faces a hole in
//      that wall, so the ESP32 can be reprogrammed without opening the box;
//    - the 230 V zone of the board (bottom right: J1, fuses, varistor, AC side
//      of the IRM-10-5) gets a bay: a wall that rises from the floor THROUGH
//      the milled slot of the board, walls off the board, and a screwed cover
//      above the components ("lid230");
//    - status LEDs (4 PowerBoost LEDs + the green "ESP powered" LED, D2) brought to
//      a single row on the lid with PMMA optical fibre, meaning engraved under each.
//  The mains cable enters from the right wall straight into the 230 V bay
//  (lower part of the side opening), the plate cables enter above the rib and
//  reach J11/J5/J10/J4 on the right edge of the board.
//
//  Board orientation = enclosure seen from the front, lid removed: the KiCad
//  drawing as it is (top left corner of the board = pcb_x0, pcb_y0 here).
//
//  PARTS (set "part" and export one STL for each):
//    "base", "lid", "lightbox", "door", "lid230", "diffuser",
//    "logo_dark", "logo_accent", "labels", "all" (assembled preview, lid lifted)
//
//  Fixing: lid and battery door on 12 hidden 8 x 2 mm magnets; 230 V cover
//  with 2 x M3 x 6 into heat-set inserts; carrier board with 4 x M3 x 6
//  (nylon screws are fine: the bottom-right one is inside the 230 V bay,
//  more than 10 mm from the 230 V pads).
//  Material: PETG or ASA (NOT PLA: there is a 230 V power supply inside).
//
//  LAYOUT (vertical, outer 144.8 x 257.2 mm as the DevKit enclosure):
//    top      LED status strip (12 LEDs) inside a light box, as before
//    middle   carrier board against the left wall; right of it ~46 mm for the
//             plate cables, the mains cable and the indoor buzzer (lid)
//    lower    230 V bay over the bottom right corner of the board
//    bottom   battery bay with its own door, as before (wires through the slot
//             in the dividing wall, straight up to J2 on the bottom edge)
// ============================================================

use <../oxid_logo.scad>

/* [Part to export] */
part = "all";            // "base", "lid", "lightbox", "door", "lid230", "diffuser", "logo_dark", "logo_accent", "labels", "all"

/* [Logo on the lid: OXID wordmark, two colours] */
// "engrave": recessed wordmark, paint it: O, I, D navy, X + chip + dot blue
// "inlay":   same recess plus two extra STLs ("logo_dark", "logo_accent") that fill
//            it exactly, for a multi-material printer (AMS / MMU): load lid + both
//            logo parts as ONE multi-part object, keep their positions, assign colours
//            Light lid (white / light grey): logo_dark navy #0F1E3D, logo_accent blue #1F8BF5.
//            BLACK lid: logo_dark WHITE (or light grey), logo_accent blue (a light,
//            bright blue reads better on black). The part names stay the same.
// "none":    plain lid
logo_mode  = "inlay";
logo_size  = 45;     // wordmark width (mm), height = 0.294 x width.
                     // Below 70 mm the chip is drawn without pins (too thin to print)
logo_x     = 38;     // wordmark centre on the lid, seen from the room: bottom right
logo_y     = -77;    // ~10 mm from the bottom edge, clear of the magnet pockets
logo_depth = 0.8;    // engraving depth (lid is lid_t thick)

/* [Enclosure] */
in_w     = 140;   // inner width (outer = +4.8 mm: max 150)
in_h     = 184;   // inner height of the main part (LED strip, board, 230 V bay)
wall     = 2.4;   // wall thickness
floor_t  = 3;     // back thickness
lid_t    = 3.5;   // lid thickness. 2.5 mm of black PLA let the LED strip and
                  // the ESP32 LED show through: 3.5 mm, and print the lid and
                  // the door with 100% infill (no infill pattern in the light)
corner_r = 4;     // outer corner radius
fit      = 0.3;   // clearance between lid and walls

/* [Lid and door fixing] */
// "magnets": no screws on the front. Neodymium discs glued into pockets in the
//   columns and in the lid / door (closed 0.5 mm skin on the front: invisible).
//   Mind the polarity: stack the magnets in pairs, mark the touching faces,
//   glue one of each pair in the column and the other in the lid (cyanoacrylate
//   or epoxy). To open: remove the door with a fingernail in the notch at the
//   bottom edge, then lift the lid from the notch in the dividing wall.
// "screws": countersunk M3 screws into heat-set inserts (visible on the front)
// The 230 V cover inside always stays screwed.
lid_fix  = "magnets";
mag_d    = 8;     // magnet diameter (8 x 2 mm N52 discs, 12 needed)
mag_h    = 2;     // magnet thickness (lid_t - 0.5 at most: 1.5 mm skin in front)
mag_clr  = 0.2;   // pocket clearance on the diameter
notch_w  = 16;    // fingernail notches (door bottom edge, dividing wall)

/* [Lid screws: brass M3 heat-set inserts (lid_fix = "screws")] */
use_inserts  = true;  // false = self-tapping screws straight into the plastic
insert_d     = 4.0;   // hole for the insert (short M3, 5.7 mm type: 4.0 | check
                      // your insert's datasheet, usually 4.0-4.2)
insert_l     = 6;     // hole depth = insert length + ~0.5
boss_d       = 9;     // thicker column: at least 2.5 mm of plastic around the insert
boss_pilot_d = 2.6;   // pilot hole for M3 self-tapping screws (if use_inserts = false)
psu_post_d   = 8;     // posts of the 230 V cover (same inserts)
lid_screw_d  = 3.4;
lid_head_d   = 6.5;   // countersink for the screw head
lid_head_h   = 1.8;


/* [Carrier PCB (pcb/kicad/nuki_carrier.kicad_pcb)] */
pcb_w       = 92;
pcb_h       = 106;
pcb_t       = 1.6;
pcb_x0      = -68.5;   // left edge of the board: 1.5 mm from the left wall (USB-C side)
pcb_y0      = 51.5;    // top edge: puts J1 (230 V) level with the mains opening
// board coordinates (KiCad, mm from the top left corner, y down) -> enclosure
function bp(p) = [pcb_x0 + p[0], pcb_y0 - p[1]];
pcb_holes   = [[3.5, 3.5], [88.5, 3.5], [3.5, 85], [88.5, 102.5]];   // H1..H4, M3
standoff_h  = 3;       // board above the floor: room for the leads (cut them to 2 mm)
standoff_d  = 7;
standoff_pilot = 2.5;  // M3 self-tapping (or M3 machine screw cutting its thread)
// USB-C (J3, GCT USB4105) on the left edge: hole in the left wall
usb_at      = [3.1, 49];   // board position of J3
usb_z       = 1.65;        // receptacle centre above the board top
usb_hole_w  = 13.5;        // along the wall: room for the plug overmold
usb_hole_h  = 7.5;         // height
usb_hole_r  = 2.5;         // corner radius
// The receptacle mouth is 1 mm inside the wall: the plug overmold must enter
// the hole by ~3 mm. Slim plugs (overmold up to 12.5 x 6.5 mm) fit.

/* [Indoor buzzer (32.5 x 13 module, fixed to the lid)] */
buzz_x        = 36;   // on the lid, over the battery divider board
buzz_y        = 22;
buzz_d        = 12;
buzz_ring_h   = 6;
buzz_ring_w   = 1.2;
sound_hole_d  = 1.6;

/* [LED status strip (WS2812B 144 LEDs/m, 12 mm wide PCB)] */
led_n      = 12;
led_pitch  = 1000/144; // 144 LEDs/m = 6.94 mm (8 LEDs/80 mm strip: 10) | length = led_n x led_pitch
strip_w    = 12.6;   // strip width (12 mm PCB) + clearance
strip_y    = 80;     // strip position (centre, at the top)
led_gap    = 12;     // LED to diffuser distance: >= 1.5 x led_pitch for an even bar
win_h      = 6;      // height of the light window
diff_type  = "plug"; // "plug": printed plug flush with the lid face (white PETG)
                     // "pmma": opal acrylic bar inside the light box, against the lid
                     // "printed": printed diffuser in a pocket in the lid
plug_clear = 0.15;   // plug: gap per side in the window (tight: 0.1, loose: 0.2)
plug_skin  = 0.8;    // plug: front skin = the diffuser (0.6 brighter, 1.0 more even)
plug_wall  = 0.8;    // plug: side walls (hollow behind the skin)
plug_flange= 2;      // plug: flange around the window, inside the light box
plug_flange_t = 1.2; // plug: flange thickness (glued to the inside of the lid)
diff_t     = 2;      // diffuser thickness: 2 mm opal PMMA (printed: 1.6)
diff_margin= 2;      // diffuser ledge around the window
use_lightbox = true; // walls around the strip, hanging from the lid
// Light box walls as a SEPARATE part (part = "lightbox"), for a multi-material
// print: lid in a dark colour, light box in WHITE (white walls reflect the
// light and the 12 LEDs merge into one even bar; black walls would absorb
// it). Load lid + lightbox (+ logo parts) as ONE object with several parts.
// false: the walls are part of the lid, same colour.
lightbox_part = true;
box_wall   = 1.2;    // light box wall thickness
box_clear  = 0.5;    // gap between the light box walls and the rib
box_wire_w = 7;      // notches at the ends of the light box for the strip wires
box_wire_h = 3.5;

/* [Cable opening (right wall, flush with the back), split by the 230 V bay rib] */
// Same position as the DevKit enclosure: the trunking from the wall box doesn't move.
use_side_open = true;
sig_open_w   = 12;    // signal part, above the rib (along the wall)
mains_open_w = 10;    // 230 V part, below the rib (cable up to ~8.5 mm)
side_open_h  = 11;    // height from the wall surface
// Signal part open up to the rim: the two ethernet cables, already fitted
// with their JST connectors, are laid in from the front with the lid off
// (no connector has to pass through a hole). A tongue under the lid closes
// the slot down to the cables and holds them (add a strip of foam rubber
// under it for a softer clamp).
sig_slot_top  = true;
cable_pass_h  = 6;    // room left under the tongue: two slim patch cables (~4 mm) side by side
tongue_clear  = 0.3;  // tongue clearance in the slot, each side
// total = sig_open_w + psu_wall + mains_open_w = 24 mm: a 25 x 10 trunking
// with a divider, or two small ones side by side

/* [Backup battery: 3 x 18650 pack in parallel (MEASURE IT)] */
pack_l     = 68;    // long side of the pack (cell length + wrap)
pack_w     = 58;    // short side (3 cells side by side)
pack_horizontal = true; // long side horizontal, in the battery bay
pack_t     = 19.5;  // thickness
pack_wall_h= 8;     // cradle height (a velcro strap holds the rest)
strap_w    = 16;    // strap width (velcro strap or two cable ties)
strap_gap  = 3;     // the strap goes UNDER two small bridges next to the cradle,
strap_bar  = 2.4;   //   inside the bay: nothing passes behind the enclosure, the
                    //   back stays flat against the wall

/* [Battery bay (bottom) and its door] */
div_t      = 3;     // wall between the main part and the battery bay (lid and
                    // door both rest on it)
bay_margin = 1.5;   // room above and below the cradle
bat_slot_x = -58;   // slot in the dividing wall for the battery wires (left
                    // corridor, between the lid column and the 230 V bay)
bat_slot_w = 4;     // 2 wires to J2 (JST VH on the board's bottom edge, just above):
                    // lay them in the slot from the top, nothing to thread
door_ribs  = true;  // ribs on the inside of the door, 1 mm above the pack:
                    // it can't come out of the cradle even if the strap loosens
door_icon  = true;  // battery symbol engraved on the door


/* [PowerBoost 1000C, stacked on the carrier (J8 + 2 x M2.5)] */
// Mount it on 2 x M2.5 x 11 mm female-female nylon standoffs screwed from UNDER the
// carrier, the PowerBoost simply resting on them (held by the header): no screw head,
// nut or stud above its holes: the DONE fibre guide passes 0.6 mm from them.
pb_corner   = [39, 73];  // board position of the PowerBoost origin (micro-USB end, pad row)
pb_lift     = 11;        // PowerBoost bottom above the carrier top: 8.5 mm female header
                         // + 2.5 mm plastic of the male header soldered under it
// PowerBoost coordinates (Adafruit, y up, from the micro-USB / pad-row corner) -> enclosure
function pbp(p) = bp([pb_corner[0] + p[0], pb_corner[1] - p[1]]);

/* [Status LEDs on the lid: PMMA optical fibre (PowerBoost LEDs + ESP "powered" LED)] */
// End-glow PMMA fibre (light only at the tip) from each LED to a hole in a single
// row on the lid, with the meaning engraved under each hole. The row starts in line
// with the left end of the light window (the slot of the LED strip).
//   LED end: a guide tube hangs from the lid down to the LED; its top part is open
//   on the side facing the row (slot): lay the fibre in, push its end down to the LED.
//   On its way the fibre is pressed into a notch of a comb under the lid, then goes
//   up through its guide boss and hole; cut it flush and sand the tip matt (400-600).
// Keep the bends gentle (see the fibre's minimum bend radius). Fibre lengths: see the
// FIBRES line in the console (with 20 mm extra to trim).
use_lightpipes = true;
fiber_d     = 1.5;    // fibre diameter: SET IT to the fibre you bought (1, 1.5, 2 mm...)
fiber_hole  = fiber_d + 0.3;   // hole in the lid (snug; ream it if too tight)
fiber_bore  = fiber_d + 0.6;   // bore of the guides
lp_wall     = 1;      // guide wall
lp_led_gap  = 0.5;    // fibre end to LED top
slot_h      = 9;      // open side of the LED guides, from the lid down
// PowerBoost LEDs (Adafruit Eagle file, Rev B): [x, y, name, stop higher by]
// (LOW sits next to the 6 mm tall JST battery socket: its guide stops above it)
pb_leds = [[5.429, 20.861, "LOW", 6], [6.223, 1.143, "DONE", 0], [9.779, 1.143, "CHRG", 0], [33.723, 1.556, "PWR", 0]];
// green "ESP powered" LED on the carrier (D2, Kingbright KA-3528, 1.9 mm tall)
d2_at       = [41.667, 76.3];   // board position (KiCad), carrier v0.7
d2_h        = 1.9;
// row on the lid, left to right: [LED, engraved label]
// LED: "D2" (ESP powered), or a pb_leds name (PWR = PowerBoost 5 V out on,
// CHRG = charging, DONE = charged, LOW = battery low)
led_row     = [["D2", "ESP"], ["PWR", "5V"], ["CHRG", "CARICA"], ["DONE", "PIENA"], ["LOW", "BASSA"]];
row_pitch   = 16;               // room for 3.5 mm labels (CARICA is ~15 mm wide)
row_y       = strip_y - 16;     // below the light window
row_x0      = -(led_n * led_pitch - 4) / 2;   // left end of the light window (win_w = strip length - 4)
// Labels in colour, like the logo: "inlay" = recess in the lid + one more STL
// ("labels") that fills it exactly; load it with the lid and the two logo parts as
// ONE multi-part object and give it its own filament (white or light grey on a dark
// lid, navy or black on a light one). "engrave" = recess only, "none" = no labels.
labels_mode = "inlay";
// For sharp colours (logo and labels), in the slicer:
//   - layer height 0.2 mm, first layer 0.2 mm too: the 0.8 mm inlays are exactly
//     4 layers, so every colour change falls on a layer boundary;
//   - elephant foot compensation 0 for this object: it shrinks the first layer
//     outlines and opens gaps between the inlays and the lid;
//   - Arachne walls, line width 0.4 mm (0.35 for the inlay parts if the slicer
//     allows per-part widths): thin strokes get a real line instead of nothing;
//   - smooth plate (glossy front) or textured plate (matt front), clean and level.
label_size  = 3.5;              // cap height ~2.5 mm: bold strokes ~0.55 mm, more than
                                // one 0.4 mm line (2.8 was at the limit of the nozzle)
label_dy    = 5.2;              // label centre below the hole
label_depth = logo_depth;       // same layers as the logo: 4 x 0.2 mm
label_font  = "Liberation Sans:style=Bold";
boss_h      = 8;                // guide under each lid hole
comb_y      = 50;               // comb under the lid holding the fibres on their way
comb_h      = 3;


/* [230 V bay (bottom right corner of the board)] */
// The board's milled slot (KiCad Edge.Cuts, x 51..90, y 74.8..76.8) separates the
// 230 V block from the plate connectors: a 1.4 mm wall rises from the floor
// through it. Off the board, the bay is closed by the outer right wall (mains
// opening), the rib between the two openings, a short wall at the board edge,
// a bottom wall and a left wall below the board. Over the board, its left side
// is the IRM-10-5 itself (a closed, potted module). The cover sits above all the
// 230 V parts, just above the IRM-10-5 (21.5 mm).
slot_b      = [51, 74.8, 90, 76.8];   // board coordinates of the slot
slot_wall_t = 1.4;     // in a 2 mm slot: 0.3 mm each side
slot_wall_x1= 17;      // the wall stops here (enclosure x): the wall screw hole at [22,-22]
psu_comp_h  = 21.5;    // tallest part in the bay (IRM-10-5)
psu_wall    = 2;
psu_lid_t   = 2;
hv_x0       = -19;     // left limit of the bay (below the board: left wall)
hv_y0       = -63;     // bottom wall
hv_edge_x   = 27;      // short wall right of the board edge (board ends at 23.5; the head of the
                       // wall screw at [22,-22] reaches x 26.25)
psu_posts   = [[64, -57.5], [-14, -59]];   // cover screws (heat-set inserts), off the board

/* [Antenna (top wall)] */
ant_x    = -52;    // top wall, left: close to the ESP32 module (13 cm pigtail)
ant_d    = 6.6;    // panel-mount SMA / RP-SMA connector

/* [Wall mounting (holes in the back)] */
// Same holes as the DevKit enclosure (the wall plugs stay). [22,-22] and [-27,23]
// are under the carrier: screw the enclosure to the wall BEFORE fitting the board.
// The last two are in the battery bay (between the cradle and the door columns)
wall_holes   = [[-58,70],[58,74],[22,-22],[-27,23],[-50,-122],[50,-122]];


/* [Wire management] */
// Small bridges on the floor (never under the board: they are 3.8 mm tall):
// push a cable tie under the bar. [x, y, rotation]: 0 = wires running
// left-right, 90 = wires running up-down.
tie_points = [[44, -14, 90], [44, 6, 90], [44, 26, 90],   // plate cables, right of the board
              [-58, -70, 90]];                             // battery wires, under the board
wall_screw_d = 4.5;
wall_head_d  = 8.5;

/* [Ventilation] */
vents      = true;
vent_w     = 2;
vent_l     = 14;
// Natural convection (chimney effect, enclosure on the wall): cool air comes in
// through the LOW slots at mid height, warm air leaves through the
// HIGH slots near the top. Slots on the side walls (no dust falling in from above),
// horizontal like louvres. The 230 V bay stays closed.
vent_low_n  = 3;    // inlet slots on each side (y -22, -16, -10: clear of the USB-C hole)
vent_low_y0 = -22;
vent_high_n = 4;    // outlet slots on each side
vent_high_y0= 58;   // first outlet slot (up to ~76)
vent_pitch  = 6;

$fn = 64;


// ------------------------------------------------------------
pack_dx = pack_horizontal ? pack_l : pack_w;   // pack footprint along x / y
pack_dy = pack_horizontal ? pack_w : pack_l;
pcb_top = floor_t + standoff_h + pcb_t;          // top face of the carrier
// inner depth: the 230 V cover above the IRM-10-5, with 1.5 mm left under the lid
in_d  = max(standoff_h + pcb_t + psu_comp_h + 0.5 + psu_lid_t + 1.5, pack_t + 3);
psu_y1 = -in_h/2 + 62;           // rib between the two side openings (as the DevKit enclosure)

// battery bay below the main part: y from bay_y0 to bay_y1
cradle_dy = pack_dy + 2*0.6 + 2*1.6;
div_y1 = -in_h/2;                 // top face of the dividing wall
div_y0 = div_y1 - div_t;
bay_y1 = div_y0;
bay_y0 = bay_y1 - cradle_dy - 2*bay_margin;
bay_yc = (bay_y0 + bay_y1)/2;
seam_y = (div_y0 + div_y1)/2;     // lid / door joint
pack_x = 0;
pack_y = bay_yc;
in_yc  = (in_h/2 + bay_y0)/2;     // centre of the whole inside
in_ht  = in_h/2 - bay_y0;         // whole inner height
out_w = in_w + 2*wall;
out_h = in_ht + 2*wall;
door_boss = [for (sx = [-1,1]) [sx*(in_w/2 - boss_d/2 + 0.5), bay_yc]];
base_h = floor_t + in_d;
strip_len = led_n * led_pitch;
// LED to diffuser = led_gap: with the acrylic bar below the lid the rib is lower
rib_top = base_h - led_gap - 2 - (use_lightbox && diff_type == "pmma" ? diff_t : 0);
box_iw = strip_len + 2*box_clear;          // light box inside
box_ih = strip_w + 2 + 2*box_clear;
diff_pmma_l = box_iw - 0.4;                // acrylic bar: fits inside the light box
diff_pmma_w = box_ih - 0.4;
win_w = strip_len - 4;
// the columns sink 0.5 mm into the walls: if they were merely tangent
// OpenSCAD would report "not a valid 2-manifold"
boss_pos = [for (sx=[-1,1], sy=[-1,1]) [sx*(in_w/2 - boss_d/2 + 0.5), sy*(in_h/2 - boss_d/2 + 0.5)]];
psu_ztop = pcb_top + psu_comp_h + 0.5;   // top of the bay walls = underside of the cover
slot_y   = pcb_y0 - (slot_b[1] + slot_b[3])/2;   // slot centre line (enclosure y)
slot_x0  = pcb_x0 + slot_b[0];
// outline of the 230 V cover (2D, enclosure coordinates)
hv_cover_pts = [[hv_x0, hv_y0], [in_w/2 - 3.5, hv_y0], [in_w/2 - 3.5, psu_y1 - 0.5],
                [hv_edge_x + 1.2, psu_y1 - 0.5], [hv_edge_x + 1.2, slot_y + 0.7], [hv_x0, slot_y + 0.7]];

// hole from the top in a column ending at height "top":
// pocket for a heat-set insert (with a chamfered lead-in) or a pilot hole
module screw_hole_in(p, top) {
    translate([p[0], p[1], 0]) {
        if (use_inserts) {
            translate([0, 0, top - insert_l]) cylinder(d = insert_d, h = insert_l + 0.1);
            translate([0, 0, top - 0.6]) cylinder(d1 = insert_d, d2 = insert_d + 0.8, h = 0.61);
            // below the insert: room for the screw tip and the displaced plastic
            translate([0, 0, top - insert_l - 4]) cylinder(d = 3.2, h = 4.1);
        } else {
            translate([0, 0, floor_t + 2]) cylinder(d = boss_pilot_d, h = top);
        }
    }
}

module rrect(w, h, r, t) {
    linear_extrude(t) offset(r) square([w - 2*r, h - 2*r], center = true);
}


// ---------------- BASE ----------------
module base() {
    difference() {
        union() {
            difference() {
                translate([0, in_yc, 0]) rrect(out_w, out_h, corner_r, base_h);
                translate([0, in_yc, floor_t])
                    rrect(in_w, in_ht, max(corner_r - wall, 0.5), base_h);
            }
            // wall between the main part and the battery bay (full height)
            translate([-in_w/2 - 0.5, div_y0, 0]) cube([in_w + 1, div_t, base_h]);
            // columns for the door and the lid (magnets)
            for (p = concat(door_boss, boss_pos)) translate([p[0], p[1], 0]) cylinder(d = boss_d, h = base_h);
            // carrier board standoffs
            for (h = pcb_holes) translate([bp(h)[0], bp(h)[1], 0])
                cylinder(d = standoff_d, h = floor_t + standoff_h);
            led_rib();
            hv_bay();
            pack_cradle();
            strap_loops();
            for (t = tie_points) tie_bridge(t[0], t[1], t[2]);
        }
        // magnet pockets in the columns
        if (lid_fix == "magnets") {
            for (p = concat(boss_pos, door_boss)) translate([p[0], p[1], base_h - mag_h - 0.1])
                cylinder(d = mag_d + mag_clr, h = mag_h + 0.2);
            // fingernail notch under the bottom edge of the door (outer wall rim)
            translate([-notch_w/2, bay_y0 - wall - 0.1, base_h - 1.2]) cube([notch_w, wall + 0.2, 1.3]);
            // notch in the dividing wall under the bottom edge of the lid (door removed)
            translate([-notch_w/2, div_y0 - 0.1, base_h - 1.2]) cube([notch_w, div_t/2 + 1.1, 1.3]);
        } else
            for (p = concat(boss_pos, door_boss)) screw_hole_in(p, base_h);
        // slot for the battery wires in the dividing wall (open at the top)
        translate([bat_slot_x - bat_slot_w/2, div_y0 - 0.1, floor_t + 3])
            cube([bat_slot_w, div_t + 0.2, base_h]);
        // standoff pilot holes (1 mm of back left closed)
        for (h = pcb_holes) translate([bp(h)[0], bp(h)[1], 1])
            cylinder(d = standoff_pilot, h = base_h, $fn = 24);
        // side opening, open at the back: signals above the rib, 230 V below
        if (use_side_open) {
            translate([in_w/2 - 1, psu_y1, -0.1])
                cube([wall + 2, sig_open_w, (sig_slot_top ? base_h + 1 : side_open_h) + 0.1]);
            translate([in_w/2 - 1, psu_y1 - psu_wall - mains_open_w, -0.1])
                cube([wall + 2, mains_open_w, side_open_h + 0.1]);
        }
        // USB-C hole in the left wall, in front of J3
        translate([-in_w/2 - wall - 1, bp(usb_at)[1], pcb_top + usb_z])
            rotate([0, 90, 0]) linear_extrude(wall + 2)
                offset(usb_hole_r) square([usb_hole_h - 2*usb_hole_r, usb_hole_w - 2*usb_hole_r], center = true);
        // wall screw holes (countersunk from the inside)
        for (p = wall_holes) translate([p[0], p[1], -0.1]) {
            cylinder(d = wall_screw_d, h = floor_t + 0.2);
            translate([0, 0, floor_t - 2.4 + 0.1])
                cylinder(d1 = wall_screw_d, d2 = wall_head_d, h = 2.4);
            translate([0, 0, floor_t]) cylinder(d = wall_head_d, h = 2);
        }
        // holes of the 230 V cover posts
        for (p = psu_posts) screw_hole_in(p, psu_ztop);
        // antenna (top wall)
        translate([ant_x, in_h/2 - 1, floor_t + in_d/2])
            rotate([-90, 0, 0]) cylinder(d = ant_d, h = wall + 2);
        // vent slots on the left and right walls: low inlets, high outlets
        if (vents) for (sx = [-1,1], y = concat(
                [for (i = [0:vent_low_n-1])  vent_low_y0 + i*vent_pitch],
                [for (i = [0:vent_high_n-1]) vent_high_y0 + i*vent_pitch]))
            translate([sx*(in_w/2 + wall/2), y, floor_t + in_d/2])
                cube([wall + 2, vent_w, vent_l], center = true);
    }
}

// hollow beam carrying the LED strip, facing the lid
module led_rib() {
    top = rib_top;                  // 2 mm below = strip + LED thickness
    w = strip_w + 2;
    translate([0, strip_y, 0])
    difference() {
        translate([-strip_len/2, -w/2, 0]) cube([strip_len, w, top]);
        // hollow inside (less plastic), closed on top where the strip is stuck
        translate([-strip_len/2 + 1.6, -w/2 + 1.6, floor_t]) cube([strip_len - 3.2, w - 3.2, top - floor_t - 1.6]);
    }
    // small rails that keep the strip straight
    // (they sink 0.1 mm into the rib: resting exactly on it left internal faces)
    translate([0, strip_y, top - 0.1])
        for (sy = [-1,1]) translate([-strip_len/2, sy*(strip_w/2 + 0.6) - 0.6, 0])
            cube([strip_len, 1.2, 1.3]);
}

// battery pack cradle in the battery bay (long side horizontal if pack_horizontal).
// Opening for the wires on the left, notches for the strap.
module pack_cradle() {
    c = 0.6; t = 1.6;
    X = pack_dx + 2*c; Y = pack_dy + 2*c;   // cradle inside
    translate([pack_x, pack_y, floor_t])
    difference() {
        translate([-X/2 - t, -Y/2 - t, 0]) cube([X + 2*t, Y + 2*t, pack_wall_h]);
        translate([-X/2, -Y/2, -0.1]) cube([X, Y, pack_wall_h + 0.2]);
        // wire passage on the left side, top end (towards the slot in the wall)
        translate([-X/2 - t - 0.1, Y/2 - 20, 2]) cube([t + 0.2, 16, pack_wall_h]);
        // notches for the velcro strap (left and right sides)
        for (sx = [-1,1]) translate([sx*(X/2 + t/2), 0, pack_wall_h/2 + 0.1])
            cube([t + 0.4, strap_w, pack_wall_h], center = true);
    }
}

// two small bridges next to the cradle: the strap passes under them (left
// bridge -> over the pack -> right bridge). Printed as 18 mm bridges, no supports.
module strap_loops() {
    xo = (pack_dx + 1.2)/2 + 1.6 + 0.8;        // just outside the cradle wall
    L  = strap_w + 2;                          // tunnel width
    for (sx = [-1,1]) translate([pack_x + sx*(xo + 2), pack_y, floor_t - 0.1]) {
        for (sy = [-1,1]) translate([-2, sy*(L/2 + 1) - 1, 0])
            cube([4, 2, strap_gap + strap_bar + 0.1]);
        translate([-2, -L/2 - 2, strap_gap + 0.1]) cube([4, L + 4, strap_bar]);
    }
}

// bridge for a cable tie: 5 mm wide, 2.2 mm high tunnel
module tie_bridge(x, y, rot = 0) {
    translate([x, y, floor_t - 0.1]) rotate(rot) {
        for (sx = [-1, 1]) translate([sx*3.3 - 0.8, -1.5, 0]) cube([1.6, 3, 2.2 + 1.6 + 0.1]);
        translate([-4.1, -1.5, 2.2 + 0.1]) cube([8.2, 3, 1.6]);
    }
}


// 230 V bay: walls up to the underside of the cover, cover posts, cable tie block
module hv_bay() {
    // wall through the milled slot of the board (the board drops over it)
    translate([slot_x0 + 0.6, slot_y - slot_wall_t/2, 0])
        cube([slot_wall_x1 - slot_x0 - 0.6, slot_wall_t, psu_ztop]);
    // rib between the two side openings, from the outer wall to the board edge
    translate([hv_edge_x, psu_y1 - psu_wall, 0]) cube([in_w/2 - hv_edge_x + 0.5, psu_wall, psu_ztop]);
    // short wall right of the board edge, from the rib up to the slot line
    translate([hv_edge_x, psu_y1 - psu_wall, 0]) cube([1.2, slot_y + slot_wall_t/2 - psu_y1 + psu_wall, psu_ztop]);
    // bottom wall (below the board) and left wall below the board
    translate([hv_x0, hv_y0, 0]) cube([in_w/2 - hv_x0 + 0.5, psu_wall, psu_ztop]);
    translate([hv_x0, hv_y0, 0]) cube([psu_wall, pcb_y0 - pcb_h - 0.5 - hv_y0, psu_ztop]);
    // posts for the cover screws
    for (p = psu_posts) translate([p[0], p[1], 0]) cylinder(d = psu_post_d, h = psu_ztop);
    // cable tie block: the tie goes through the tunnel and clamps the 230 V
    // cable (strain relief), just inside the mains opening
    translate([in_w/2 - 18, psu_y1 - psu_wall - mains_open_w - 1, floor_t - 0.5])
    difference() {
        cube([7, mains_open_w + 1 - 0.5, 4]);
        translate([1.25, -0.1, 1.3]) cube([4.5, mains_open_w + 1, 1.8]);
    }
}

// cover of the 230 V bay, in assembled position (z = 0: its underside, on the walls).
// A skirt closes the gap between the end of the slot wall and the short wall at
// the board edge: down to 1 mm above the board, then to the floor off the board.
module psu_lid() {
    sk_t = 1.2;
    sk_y = slot_y + 0.7 - sk_t;
    difference() {
        union() {
            linear_extrude(psu_lid_t) polygon(hv_cover_pts);
            translate([slot_wall_x1, sk_y, -(psu_ztop - pcb_top - 1)])
                cube([pcb_x0 + pcb_w - 0.3 - slot_wall_x1, sk_t, psu_ztop - pcb_top - 1 + 0.1]);
            translate([pcb_x0 + pcb_w + 0.2, sk_y, -(psu_ztop - floor_t - 0.5)])
                cube([hv_edge_x - (pcb_x0 + pcb_w + 0.2) + 0.1, sk_t, psu_ztop - floor_t - 0.5 + 0.1]);
        }
        for (p = psu_posts) translate([p[0], p[1], -0.1]) {
            cylinder(d = 3.4, h = psu_lid_t + 0.2);
            translate([0, 0, psu_lid_t - 1.5 + 0.1]) cylinder(d1 = 3.4, d2 = 6.2, h = 1.5);
        }
        // engraved warning text
        translate([(hv_x0 + in_w/2)/2 - 6, (hv_y0 + slot_y)/2, psu_lid_t - 0.6])
            linear_extrude(1) text("230 V", size = 9, halign = "center", valign = "center");
    }
}
// printed upside down: the visible face on the bed, the skirt pointing up
module psu_lid_print() {
    rotate([180, 0, 0]) translate([0, 0, -psu_lid_t]) psu_lid();
}

// ---------------- LID (in assembled position) ----------------
// outline of the whole enclosure (2D), offset by o (negative = inwards)
module outline2d(o = 0) {
    r = max(corner_r + o, 0.5);
    translate([0, in_yc]) offset(r) square([out_w + 2*o - 2*r, out_h + 2*o - 2*r], center = true);
}
// part of the outline above (top = true) or below the seam
module half2d(top, o = 0, cut = 0) {
    intersection() {
        outline2d(o);
        if (top) translate([-500, seam_y + cut]) square(1000);
        else     translate([-500, seam_y - cut - 1000]) square(1000);
    }
}
// centring lip: U-shaped (open on the dividing wall side), 3 mm deep
module lip(top) {
    o = -wall - fit;
    linear_extrude(3) difference() {
        half2d(top, o, div_t/2 + fit);
        half2d(top, o - 1.6, 0);
        for (p = concat(boss_pos, door_boss)) translate(p) circle(d = boss_d + 1);
        translate([-500, seam_y - (div_t/2 + fit + 1.7)]) square([1000, 2*(div_t/2 + fit + 1.7)]);
    }
}

module lid_assembled() {
    z0 = base_h;    // the lid rests on the rim of the walls
    difference() {
        union() {
            translate([0, 0, z0]) linear_extrude(lid_t) half2d(true, 0, fit/2);
            // centring lip that fits inside the enclosure
            translate([0, 0, z0 - 3]) lip(true);
            // tongue closing the cable slot down to the cables (outer face 0.2 mm
            // inside the wall face, bottom edge chamfered so it slides over the cables)
            if (use_side_open && sig_slot_top)
                translate([in_w/2 - 0.5, psu_y1 + tongue_clear, cable_pass_h])
                hull() {
                    translate([0, 0, 1]) cube([wall + 0.5 - 0.2, sig_open_w - 2*tongue_clear, z0 - cable_pass_h - 1 + 0.1]);
                    translate([0.5, 0.5, 0]) cube([wall - 0.5 - 0.2, sig_open_w - 2*tongue_clear - 1, 1]);
                }
            // light box: white walls around the strip, from the lid down to just
            // above the LED rib. Light bounces inside and leaves only through the
            // diffuser, so the LEDs merge into one even bar. Print the lid in white
            // or line the inside of the box with white paint / aluminium tape.
            if (use_lightbox && !lightbox_part) lightbox();
            // tubes guiding the light pipes
            if (use_lightpipes) lp_tubes();
            // ring that holds the buzzer
            translate([buzz_x, buzz_y, z0 - buzz_ring_h])
            difference() {
                cylinder(d = buzz_d + 0.3 + 2*buzz_ring_w, h = buzz_ring_h);
                translate([0, 0, -0.1]) cylinder(d = buzz_d + 0.3, h = buzz_ring_h + 0.2);
            }
        }
        // lid screws, countersunk on the front
        if (lid_fix == "magnets") for (p = boss_pos) translate([p[0], p[1], z0 - 0.1])
            cylinder(d = mag_d + mag_clr, h = mag_h + 0.1);
        if (lid_fix == "screws") for (p = boss_pos) translate([p[0], p[1], z0 - 0.1]) {
            cylinder(d = lid_screw_d, h = lid_t + 0.2);
            translate([0, 0, lid_t - lid_head_h + 0.1])
                cylinder(d1 = lid_screw_d, d2 = lid_head_d, h = lid_head_h);
        }
        // logo recess on the visible face
        if (logo_mode != "none")
            translate([0, 0, z0 + lid_t - logo_depth]) logo_solid("all", logo_depth + 0.1);
        // fibre holes in the row, through the lid and the bosses, and engraved labels
        if (use_lightpipes) {
            for (r = row_pos) translate([r[0], r[1], base_h - boss_h - 0.1]) {
                cylinder(d = fiber_bore, h = boss_h + 0.1, $fn = 24);
                translate([0, 0, boss_h]) cylinder(d = fiber_hole, h = lid_t + 0.3, $fn = 24);
            }
        }
        if (use_lightpipes && labels_mode != "none")
            translate([0, 0, z0 + lid_t - label_depth]) labels_solid(label_depth + 0.1);
        // light window + diffuser pocket (on the inside)
        translate([0, strip_y, z0 - 0.1])
            linear_extrude(lid_t + 0.2) offset(win_h/2 - 0.01) square([win_w - win_h, 0.02], center = true);
        if (diff_type == "printed") translate([0, strip_y, z0 - 0.1])
            linear_extrude(diff_t + 0.1)
                offset(win_h/2 + diff_margin) square([win_w - win_h, 0.02], center = true);
        // small holes for the buzzer
        for (p = concat([[0,0]], [for (a = [0:60:300]) [3.2*cos(a), 3.2*sin(a)]]))
            translate([buzz_x + p[0], buzz_y + p[1], z0 - 0.1])
                cylinder(d = sound_hole_d, h = lid_t + 0.2, $fn = 24);
    }
}

module lightbox(sep = false) {     // sep: separate part, it stops at the lid
    h  = base_h - rib_top - box_clear;                // from the lid down to the rib
    iw = box_iw;                                      // inside: the rib + rails fit in
    ih = box_ih;
    translate([0, strip_y, base_h - h])
    difference() {
        // +0.5 mm into the lid, so the union is a clean solid
        translate([-iw/2 - box_wall, -ih/2 - box_wall, 0]) cube([iw + 2*box_wall, ih + 2*box_wall, h + (sep ? 0 : 0.5)]);
        translate([-iw/2, -ih/2, -0.1]) cube([iw, ih, h + 0.7]);
        // wire notches at both ends (the strip can face either way)
        for (sx = [-1, 1]) translate([sx*(iw/2 + box_wall/2) - box_wall, -box_wire_w/2, -0.1])
            cube([2*box_wall, box_wire_w, box_wire_h + 0.1]);
    }
}

// ---------------- LED LABELS ----------------
module labels_solid(h) {
    for (i = [0:len(led_row)-1])
        translate([row_pos[i][0], row_pos[i][1] - label_dy, 0]) linear_extrude(h)
            text(led_row[i][1], size = label_size, font = label_font, halign = "center", valign = "center");
}
// inlay part, in the same position as the printed lid (visible face on the bed)
module labels_part_print() {
    rotate([180, 0, 0]) translate([0, 0, -(base_h + lid_t)])
        translate([0, 0, base_h + lid_t - label_depth]) labels_solid(label_depth);
}

// ---------------- LOGO (oxid_logo.scad) ----------------
module logo_solid(which, h) {
    translate([logo_x, logo_y, 0]) linear_extrude(h) oxid_wordmark_2d(logo_size, which, simple = logo_size < 70);
}
// inlay parts, in the same position as the printed lid (visible face on the bed)
module logo_part_print(which) {
    rotate([180, 0, 0]) translate([0, 0, -(base_h + lid_t)])
        translate([0, 0, base_h + lid_t - logo_depth]) logo_solid(which, logo_depth);
}


// ---------------- LIGHT PIPES ----------------
lp_pcb_top = pcb_top + pb_lift + 1.6;  // PowerBoost top face
lp_led_top = lp_pcb_top + 0.8;         // + 0805 LED
lp_div_t   = 0.8;                      // divider between DONE and CHRG
lp_bot = lp_led_top + lp_led_gap;      // bottom of the PowerBoost LED guides
lp_pos = [for (l = pb_leds) [pbp(l)[0], pbp(l)[1], l[3]]];
d2_pos = bp(d2_at);
d2_bot = pcb_top + d2_h + lp_led_gap;
// LED end of each fibre: [x, y, bottom of its guide]
function led_end(n) = n == "D2" ? [d2_pos[0], d2_pos[1], d2_bot]
    : let(i = search([n], [for (l = pb_leds) l[2]])[0]) [lp_pos[i][0], lp_pos[i][1], lp_bot + lp_pos[i][2]];
row_pos = [for (i = [0:len(led_row)-1]) [row_x0 + i*row_pitch, row_y]];
// where each fibre crosses the comb (straight line in plan from the LED to its hole)
function comb_x(i) = let(e = led_end(led_row[i][0]), r = row_pos[i])
    e[0] + (comb_y - e[1]) / (r[1] - e[1]) * (r[0] - e[0]);
fiber_len = [for (i = [0:len(led_row)-1]) let(e = led_end(led_row[i][0]), r = row_pos[i])
    round(norm([r[0] - e[0], r[1] - e[1]]) + (base_h - e[2]) + lid_t + 20)];

module lp_tubes() {
    // LED-end guides (DONE and CHRG joined, with a divider between their LEDs)
    for (n = concat(["D2"], [for (l = pb_leds) l[2]])) let(e = led_end(n))
        translate([e[0], e[1], e[2]])
            difference() {
                cylinder(d = fiber_bore + 2*lp_wall, h = base_h - e[2] + 0.5, $fn = 24);
                translate([0, 0, -0.1]) cylinder(d = fiber_bore, h = base_h - e[2] + 1, $fn = 24);
                // open side towards the row, from the lid down (2 mm of ring kept at the bottom)
                translate([-fiber_bore/2, 0, max(2, base_h - e[2] - slot_h)])
                    cube([fiber_bore, fiber_bore + 2*lp_wall, base_h]);
            }
    translate([(lp_pos[1][0] + lp_pos[2][0])/2 - lp_div_t/2, lp_pos[1][1] - (fiber_bore/2 + lp_wall),
               lp_led_top + 0.1])
        cube([lp_div_t, fiber_bore + 2*lp_wall, base_h - lp_led_top + 0.4]);
    // guide bosses under the row holes
    for (r = row_pos) translate([r[0], r[1], base_h - boss_h])
        difference() {
            cylinder(d = fiber_bore + 2*lp_wall, h = boss_h + 0.5, $fn = 24);
            translate([0, 0, -0.1]) cylinder(d = fiber_bore, h = boss_h + 1, $fn = 24);
        }
    // comb: a bar under the lid with one notch per fibre (press the fibre in from below)
    xs = [for (i = [0:len(led_row)-1]) comb_x(i)];
    translate([0, comb_y, base_h - comb_h])
        difference() {
            translate([min(xs) - 4, -1.5, 0]) cube([max(xs) - min(xs) + 8, 3, comb_h + 0.5]);
            for (x = xs) translate([x - fiber_d/2 + 0.05, -2, -0.1]) cube([fiber_d - 0.1, 4, comb_h - 0.6]);
        }
}
echo(str("FIBRES (", fiber_d, " mm, end glow), cut lengths incl. 20 mm extra: ",
         [for (i = [0:len(led_row)-1]) str(led_row[i][1], " ", fiber_len[i], " mm")]));
         " deg (sand its lid end flush with the lid)"));

// ---------------- BATTERY DOOR (in assembled position) ----------------
module door_assembled() {
    z0 = base_h;
    difference() {
        union() {
            translate([0, 0, z0]) linear_extrude(lid_t) half2d(false, 0, fit/2);
            translate([0, 0, z0 - 3]) lip(false);
            // ribs that keep the pack in its cradle (1 mm above it)
            if (door_ribs) for (sx = [-1, 1])
                translate([pack_x + sx*pack_dx/4 - 0.8, pack_y - pack_dy/2 + 6, floor_t + pack_t + 1])
                    cube([1.6, pack_dy - 12, z0 - floor_t - pack_t - 1 + 0.5]);
        }
        if (lid_fix == "magnets") for (p = door_boss) translate([p[0], p[1], z0 - 0.1])
            cylinder(d = mag_d + mag_clr, h = mag_h + 0.1);
        if (lid_fix == "screws") for (p = door_boss) translate([p[0], p[1], z0 - 0.1]) {
            cylinder(d = lid_screw_d, h = lid_t + 0.2);
            translate([0, 0, lid_t - lid_head_h + 0.1])
                cylinder(d1 = lid_screw_d, d2 = lid_head_d, h = lid_head_h);
        }
        if (door_icon) translate([0, bay_yc, z0 + lid_t - 0.6]) linear_extrude(1) {
            difference() { square([26, 13], center = true); square([22.4, 9.4], center = true); }
            translate([13, 0]) square([3, 5], center = true);
        }
    }
}
module door_print() {
    rotate([180, 0, 0]) translate([0, 0, -(base_h + lid_t)]) door_assembled();
}

// lid rotated for printing: visible face on the bed
module lid_print() {
    rotate([180, 0, 0]) translate([0, 0, -(base_h + lid_t)]) lid_assembled();
}

// ---------------- DIFFUSER ----------------
module win_slot(r) { offset(r) square([win_w - win_h, 0.02], center = true); }
// plug, front face at z = 0 (as printed); in the lid the front is flush with the face
module window_plug() {
    difference() {
        union() {
            linear_extrude(lid_t) win_slot(win_h/2 - plug_clear);
            translate([0, 0, lid_t]) linear_extrude(plug_flange_t) win_slot(win_h/2 + plug_flange);
        }
        // hollow behind the skin: the light only crosses plug_skin of plastic
        translate([0, 0, plug_skin]) linear_extrude(lid_t + plug_flange_t)
            win_slot(win_h/2 - plug_clear - plug_wall);
    }
}
module diffuser() {
    if (diff_type == "plug") window_plug();
    else if (diff_type == "printed")
        linear_extrude(diff_t - 0.15)
            offset(win_h/2 + diff_margin - 0.25) square([win_w - win_h, 0.02], center = true);
    else   // the acrylic bar (preview only)
        translate([-diff_pmma_l/2, -diff_pmma_w/2, 0]) cube([diff_pmma_l, diff_pmma_w, diff_t]);
}

// ------------------------------------------------------------
if (part == "base") base();
if (part == "lid") lid_print();
// light box in the same position as the printed lid (visible face on the bed)
if (part == "lightbox" && use_lightbox && lightbox_part)
    rotate([180, 0, 0]) translate([0, 0, -(base_h + lid_t)]) lightbox(true);
if (part == "diffuser") diffuser();
if (part == "logo_dark" && logo_mode == "inlay") logo_part_print("dark");
if (part == "logo_accent" && logo_mode == "inlay") logo_part_print("accent");
if (part == "labels" && labels_mode == "inlay" && use_lightpipes) labels_part_print();
echo(str("ENCLOSURE: ", out_w, " x ", out_h, " x ", base_h + lid_t,
         " mm; side opening centre ", in_h/2 + wall - psu_y1, " mm below the top edge"));
echo(str("CARRIER: board top ", pcb_top, " mm above the back; USB-C hole centre ", in_h/2 + wall - bp(usb_at)[1],
         " mm below the top edge, ", pcb_top + usb_z, " mm from the back"));
echo(str("DIFFUSER: ", diff_type == "pmma" ? str("opal acrylic bar ", diff_pmma_l, " x ", diff_pmma_w, " x ", diff_t, " mm")
     : diff_type == "plug" ? "printed plug flush with the lid, part = diffuser (white PETG)" : "printed, part = diffuser"));
if (part == "lid230") psu_lid_print();
if (part == "door") door_print();
if (part == "all") {
    base();
    // carrier board (outline, slot cut) and PowerBoost, for the preview
    // 0.05 mm above the standoffs: touching faces would make the preview non-manifold
    color("DarkGreen") translate([0, 0, floor_t + standoff_h + 0.05]) linear_extrude(pcb_t) difference() {
        translate([pcb_x0, pcb_y0 - pcb_h]) square([pcb_w, pcb_h]);
        translate([slot_x0, slot_y - 1]) square([slot_b[2] - slot_b[0], 2]);
    }
    color("Black") translate([pbp([0, 0])[0], pbp([0, 0])[1], pcb_top + pb_lift]) cube([36.07, 22.86, 1.6]);
    color("OrangeRed") translate([0, 0, psu_ztop + 8]) psu_lid();   // in place: z = psu_ztop
    color("SteelBlue", 0.6) translate([0, 0, 25]) lid_assembled();
    if (use_lightbox && lightbox_part) color("White") translate([0, 0, 25]) lightbox(true);
    color("SlateGray", 0.6) translate([0, 0, 25]) door_assembled();
    if (logo_mode != "none") translate([0, 0, 25 + base_h + lid_t - logo_depth]) {
        color("#0F1E3D") logo_solid("dark", logo_depth);
        color("#1F8BF5") logo_solid("accent", logo_depth);
    }
    if (labels_mode != "none" && use_lightpipes)
        color("White") translate([0, 0, 25 + base_h + lid_t - label_depth]) labels_solid(label_depth);
    if (diff_type == "plug")   // in place: front flush with the lid face
        color("White") translate([0, strip_y, 25 + base_h + lid_t]) mirror([0,0,1]) window_plug();
    else
        color("White") translate([0, strip_y, base_h + 25 - 0.05]) mirror([0,0,1]) diffuser();
    // (pmma: the bar lies inside the light box, against the lid)
}
