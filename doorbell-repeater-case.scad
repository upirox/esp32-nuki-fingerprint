// ============================================================
//  Case for the doorbell repeater (doorbell_repeater.yaml)
//  ESP32 WROOM-32 DevKit, 30 pins (DOIT V1 type, ~51.5 x 28.3 mm)
//  + passive buzzer module (12 mm buzzer, M3 hole), USB 5 V power.
//
//  Base: the DevKit lies pins DOWN on two ledges under its short ends
//  (no pins there), the micro-USB faces an opening in the end wall.
//  The wires go onto the pins under the board (Dupont) or are soldered.
//  Lid: the buzzer is pressed into a ring under the lid, behind a grid of
//  sound holes; an M3 self-tapping screw holds the module PCB to a post.
//  A finger under the lid keeps the DevKit down (on the ESP32 module can).
//  The lid is a press fit (inner lip). Two keyholes in the floor for a
//  wall screw, optional.
//
//  MEASURE YOUR BOARD: 30-pin DevKits differ (48-55 mm long). Set esp_l,
//  esp_w, end_free_usb and end_free_ant (free PCB at each end).
//
//  Print: base on its floor, lid outer face down (part = "lid" is already
//  turned over). PETG or PLA, no supports.
//  Coordinates: x along the DevKit (USB at x = 0), y across, z up;
//  origin at the inner floor corner.
// ============================================================

use <oxid_logo.scad>

/* [Part to export] */
part = "all";   // [all, base, lid]

/* [ESP32 DevKit (30 pins)] */
esp_l      = 51;    // PCB length (USB end -> antenna end), measured
esp_w      = 27.5;  // PCB width, measured
pcb_t      = 1.6;
esp_top_h  = 4.5;   // tallest part above the PCB (USB, buttons)
module_h   = 3.2;   // ESP32 module (metal can) height above the PCB
module_x   = 15;    // centre of the metal can, from the antenna end of the PCB
                    // (WROOM-32: ~6.5 mm antenna + half the can; measure it)
// Free PCB under the board at each short end, up to the black plastic
// strip of the pin headers (the ledges go there). Boards are often
// asymmetric: measure both ends.
end_free_usb = 7.5;   // USB end
end_free_ant = 4.5;   // antenna end
usb_w      = 12;    // opening for the cable plug (overmould included)
usb_h      = 8.5;
usb_z      = 1.6;   // USB centre above the PCB top

/* [Wiring] */
// dupont: female jumpers on the pins (needs ~20 mm under the board)
// solder: wires soldered to the pins (lower box)
wiring = "dupont";  // [dupont, solder]

/* [Buzzer module] */
bz_l        = 32;   // module PCB length
bz_w        = 13;   // module PCB width
bz_pcb_t    = 1.6;
bz_d        = 12;   // buzzer cylinder
bz_h        = 9.5;  // buzzer height above the module PCB
bz_c        = 7;    // buzzer centre from the module end
bz_hole_off = 9.5;  // M3 hole: distance from the buzzer centre (towards the pins)
bz_pins_down= true; // header pins pointing away from the buzzer (into the box)

/* [Box] */
wall     = 2;
floor_t  = 2;
lid_t    = 2;
clr      = 0.4;   // around the boards
gap      = 3;     // between DevKit and buzzer module
r        = 3;     // outer corner radius
lip_h    = 4;     // lid lip
lip_w    = 1.2;
lip_clr  = 0.15;  // per side: press fit (0.25 if too tight)
keyholes = true;
logo     = true;  // OXID wordmark engraved on the lid, next to the buzzer holes
logo_w   = 26;
logo_d   = 0.6;
vents    = true;  // diamond vents over the DevKit
vent_s   = 3;     // diamond side (rotated square): ~4.2 mm across
vent_p   = 6.5;   // grid pitch (staggered rows): ~1.6 mm bars between diamonds
vent_m   = 3;     // margin from the inner walls (the lid lip is there)

$fn = 48;

// ---- derived ----
under    = wiring == "dupont" ? 20 : 11;      // floor -> PCB bottom
esp_stack= under + pcb_t + esp_top_h + 1;
bz_stack = bz_h + bz_pcb_t
         + (bz_pins_down ? (wiring == "dupont" ? 8.5 + 9 + 2 : 8.5 + 2) : 2);
ring_r = (bz_d + 0.3)/2 + 1.2;                  // buzzer ring, outer radius
ring_m = ring_r + lip_clr + lip_w + 0.3;        // ring centre -> inner wall
in_l = max(esp_l + 2*clr, bz_l + 2*clr, bz_l - bz_c + ring_m + clr);
in_w = clr + esp_w + gap + bz_w/2 + ring_m;
in_h = max(esp_stack, bz_stack);
out_l = in_l + 2*wall;
out_w = in_w + 2*wall;
box_h = floor_t + in_h;                 // base height (lid on top)

esp_x0 = clr;                           // DevKit footprint
esp_y0 = clr;
pcb_z  = under;                         // PCB bottom
bz_x   = in_l - ring_m;                 // buzzer centre: the ring clears the lid lip
bz_y   = in_w - ring_m;
hole_x = bz_x - bz_hole_off;

if (min(end_free_usb, end_free_ant) < 2.2)
    echo("WARNING: less than 2.2 mm free at one end: the ledge there is very thin");
echo(str("REPEATER CASE: outside ", out_l, " x ", out_w, " x ", box_h + lid_t,
         " mm; inside height ", in_h, " (", wiring, ")"));

module rbox(l, w, h, rr) {
    translate([rr, rr, 0]) linear_extrude(h)
        offset(rr) square([l - 2*rr, w - 2*rr]);
}

// ---------------- base ----------------
module base() {
    difference() {
        translate([-wall, -wall, -floor_t]) rbox(out_l, out_w, box_h, r);
        // inside
        translate([0, 0, 0]) rbox(in_l, in_w, in_h + 1, max(r - wall, 0.5));
        // USB plug
        translate([-wall - 1, esp_y0 + esp_w/2 - usb_w/2, pcb_z + pcb_t + usb_z - usb_h/2])
            cube([wall + 2, usb_w, usb_h]);
        // keyholes (head 7.5, shank 4)
        if (keyholes) for (kx = [in_l/2 - 14, in_l/2 + 14])
            translate([kx, esp_y0 + esp_w/2, -floor_t - 1]) {
                cylinder(d = 7.5, h = floor_t + 2);
                hull() for (dx = [0, 6]) translate([dx, 0, 0]) cylinder(d = 4, h = floor_t + 2);
            }
    }
    // ledges under the two short ends of the DevKit (no pins there)
    led_usb = max(end_free_usb - 1, 1.2);       // 0.5 from the edge, 0.5 from the header
    led_ant = max(end_free_ant - 1, 1.2);
    translate([esp_x0 + 0.5, esp_y0 + 1, -0.01]) cube([led_usb, esp_w - 2, pcb_z + 0.01]);
    translate([esp_x0 + esp_l - 0.5 - led_ant, esp_y0 + 1, -0.01]) cube([led_ant, esp_w - 2, pcb_z + 0.01]);
    // stops: antenna end and buzzer side
    stop_h = pcb_z + pcb_t + 1;
    translate([esp_x0 + esp_l + 0.3, esp_y0 + esp_w/2 - 5, -0.01]) cube([1.5, 10, stop_h]);
    translate([esp_x0 + 0.5, esp_y0 + esp_w + 0.3, -0.01]) cube([led_usb, 1.5, stop_h]);
    translate([esp_x0 + esp_l - 0.5 - led_ant, esp_y0 + esp_w + 0.3, -0.01]) cube([led_ant, 1.5, stop_h]);
}

// ---------------- lid (assembly position: on top of the base) ----------------
module lid() {
    z0 = in_h;                              // underside of the lid
    difference() {
        union() {
            translate([-wall, -wall, z0]) rbox(out_l, out_w, lid_t, r);
            // press-fit lip
            translate([0, 0, z0 - lip_h]) difference() {
                translate([lip_clr, lip_clr, 0])
                    rbox(in_l - 2*lip_clr, in_w - 2*lip_clr, lip_h + 0.01, max(r - wall - lip_clr, 0.5));
                translate([lip_clr + lip_w, lip_clr + lip_w, -1])
                    rbox(in_l - 2*(lip_clr + lip_w), in_w - 2*(lip_clr + lip_w), lip_h + 2, 0.5);
            }
            // buzzer ring
            translate([bz_x, bz_y, z0 - 6]) difference() {
                cylinder(d = bz_d + 0.3 + 2*1.2, h = 6.01);
                translate([0, 0, -0.1]) cylinder(d = bz_d + 0.3, h = 6.3);
            }
            // post for the module screw (the module PCB sits bz_h under the lid)
            translate([hole_x, bz_y, z0 - bz_h]) cylinder(d = 6, h = bz_h + 0.01);
            // finger on the ESP32 module can
            fz = pcb_z + pcb_t + module_h + 0.3;
            translate([esp_x0 + esp_l - module_x - 3, esp_y0 + esp_w/2 - 3, fz])
                cube([6, 6, z0 - fz + 0.01]);
        }
        // the USB plug passes under the lip
        translate([-wall - 1, esp_y0 + esp_w/2 - usb_w/2, pcb_z + pcb_t + usb_z - usb_h/2])
            cube([wall + 4, usb_w, usb_h]);
        // sound holes over the buzzer
        for (p = concat([[0, 0]], [for (a = [0:60:300]) [3.2*cos(a), 3.2*sin(a)]]))
            translate([bz_x + p[0], bz_y + p[1], z0 - 1]) cylinder(d = 1.6, h = lid_t + 2);
        // pilot hole for an M3 self-tapping screw (2.5 mm)
        translate([hole_x, bz_y, z0 - bz_h - 1]) cylinder(d = 2.5, h = bz_h - 1);
        // logo, engraved on the outside, on the buzzer side, left of the holes
        if (logo)
            translate([(vent_m + bz_x - ring_r) / 2, bz_y, z0 + lid_t - logo_d])
                linear_extrude(logo_d + 1)
                    oxid_wordmark_2d(logo_w, "all", simple = logo_w < 70);
        // diamond vents over the DevKit, clear of the hold-down finger
        if (vents) {
            fx = esp_x0 + esp_l - module_x;              // finger centre
            fy = esp_y0 + esp_w/2;
            h  = vent_s / sqrt(2);                       // half diagonal
            for (j = [0 : floor(in_w / (vent_p/2))], i = [0 : floor(in_l / vent_p)])
                let(cx = vent_m + h + i*vent_p + (j % 2) * vent_p/2,
                    cy = vent_m + h + j*vent_p/2)
                if (cx + h <= in_l - vent_m && cy + h <= esp_y0 + esp_w - 1
                    && (abs(cx - fx) > 3 + h + 1.2 || abs(cy - fy) > 3 + h + 1.2))
                    translate([cx, cy, z0 - 1]) rotate([0, 0, 45])
                        translate([-vent_s/2, -vent_s/2, 0]) cube([vent_s, vent_s, lid_t + 2]);
        }
    }
}

// ---------------- boards (preview only) ----------------
module boards() {
    color("teal", 0.6) translate([esp_x0, esp_y0, pcb_z]) cube([esp_l, esp_w, pcb_t]);
    color("silver", 0.6) translate([esp_x0 + esp_l - module_x - 9, esp_y0 + esp_w/2 - 9, pcb_z + pcb_t])
        cube([18, 18, module_h]);
    color("black", 0.6) translate([esp_x0 - 1, esp_y0 + esp_w/2 - 4, pcb_z + pcb_t])
        cube([6, 8, 3]);
    color("darkblue", 0.6) translate([bz_x + bz_c - bz_l, bz_y - bz_w/2, in_h - bz_h - bz_pcb_t])
        cube([bz_l, bz_w, bz_pcb_t]);
    color("black", 0.6) translate([bz_x, bz_y, in_h - bz_h]) cylinder(d = bz_d, h = bz_h);
}

if (part == "all") {
    base();
    color("white", 0.5) lid();
    %boards();
} else if (part == "base") {
    base();
} else if (part == "lid") {
    // turned over: outer face on the bed
    translate([0, 0, in_h + lid_t]) rotate([180, 0, 0]) lid();
}
