// =====================================================================
//  Rugged handheld case: Raspberry Pi 5 + 5" DSI 800x480 capacitive
//  screen (V4.1 board) + IMX708 camera (Camera Module 3 size) + cooler
//
//  Pieces:  front shell (screen bezel), back shell (Pi + camera + vents),
//           4x TPU corner bumpers.
//  Joined with 4x M3 x 12 countersunk/cap screws from the front into
//  M3 heat-set inserts in the back shell towers.
//
//  All sizes in mm. MEASURE YOUR PARTS and edit the values in the
//  "MEASURE THESE" block before printing - defaults are typical values
//  for this screen type, not taken from your exact unit.
//
//  Export one piece at a time:  set PART below, then F6 + Export STL,
//  or:  openscad -D 'PART="front"' -o front.stl pi5_rugged_case.scad
// =====================================================================

PART = "assembly";   // "front" | "back" | "bumper" | "bumper_mirror" | "assembly"

// ---------------- MEASURE THESE ----------------
scr_w   = 121.0;  // screen outline width (glass/PCB, whichever is bigger)
scr_h   = 76.0;   // screen outline height
scr_t   = 6.5;    // front of glass to back of screen PCB (ignore parts on it)
view_w  = 110.0;  // visible window width  (a bit bigger than active area)
view_h  = 66.0;   // visible window height
view_dx = 0;      // window centre offset from screen centre (+ = right)
view_dy = 0;      // (+ = towards the edge where the Pi USB-C/HDMI face)

pi_z    = 11.0;   // back of screen PCB to underside of Pi board (standoffs)
pi_cx   = -12.0;  // Pi board centre from screen centre, looking at screen
pi_cy   = 8.0;    //   (+x = right, +y = top). USB/Ethernet end faces LEFT,
                  //   USB-C + micro-HDMI edge faces TOP (as in your photo)
stack   = 31.0;   // back of screen PCB to tallest part (USB stack/fan) + 2mm

cam_x   = 45.0;   // camera centre, looking at the screen (must clear Pi)
cam_y   = -8.0;
cam_h   = 6.0;    // camera PCB front face to top of lens

// ---------------- case settings ----------------
clr      = 0.5;   // fit clearance around the screen
frame    = 9.0;   // solid rugged border outside the screen (holds screws)
wall     = 3.0;   // wall / back plate thickness
lip      = 2.5;   // front bezel thickness over the screen edge
corner_r = 7.0;
insert_d = 4.0;   // hole for M3 heat-set insert (check your insert's spec)
insert_l = 6.0;
screw_d  = 3.4;
head_d   = 6.2;   // counterbore for M3 cap head
head_l   = 3.2;

bump_t   = 2.5;   // TPU bumper thickness
bump_len = 18;    // how far each bumper wraps along each side
bump_lip = 1.2;   // how far bumper lips onto front/back faces

$fn = 48;

// ---------------- derived ----------------
OW = scr_w + 2*clr + 2*frame;
OH = scr_h + 2*clr + 2*frame;
FH = lip + scr_t;            // front shell height
BH = stack + wall;           // back shell height
T  = FH + BH;                // total thickness
hole_x = scr_w/2 + clr + frame/2;
hole_y = scr_h/2 + clr + frame/2;
pi_top = FH + pi_z + 1.6;    // z of Pi top surface (assembly coords)
pi_l = 85; pi_w = 56;

// ---------------- helpers ----------------
module rbox(w, h, d, r) {
    linear_extrude(d) offset(r) offset(delta=-r) square([w, h], center=true);
}
module rslot(w, h, d, r=1.5) {   // rounded rectangle prism, centred in w/h
    linear_extrude(d, center=true) offset(r) offset(delta=-r) square([w, h], center=true);
}
module corners() {
    for (sx=[-1,1], sy=[-1,1]) translate([sx*hole_x, sy*hole_y, 0]) children();
}

// =====================================================================
//  FRONT SHELL  (z = 0 is the front face; print face-down)
// =====================================================================
module front_shell() {
    difference() {
        rbox(OW, OH, FH, corner_r);
        // screen pocket
        translate([0,0,lip]) rbox(scr_w+2*clr, scr_h+2*clr, FH, 1);
        // relief for the screen's folded flex cable on the bottom edge
        translate([0, -(scr_h/2+clr+1.5), lip+scr_t/2]) cube([70, 3, scr_t+0.02], center=true);
        // viewing window, 45-degree chamfer outward
        translate([view_dx, view_dy, 0])
            hull() {
                translate([0,0,lip-0.01]) linear_extrude(0.02) square([view_w, view_h], center=true);
                translate([0,0,-0.01]) linear_extrude(0.02) square([view_w+2*lip, view_h+2*lip], center=true);
            }
        // screw holes + counterbores
        corners() {
            translate([0,0,-1]) cylinder(d=screw_d, h=FH+2);
            translate([0,0,-0.01]) cylinder(d=head_d, h=head_l);
        }
    }
}

// =====================================================================
//  BACK SHELL  (assembly coords: from z = FH to z = T)
// =====================================================================
module port_cut_side(along, zc, w, h, side) {
    // side: "L" left wall (-x), "T" top wall (+y), "B" bottom wall (-y), "R" right
    if (side == "L") translate([-OW/2, along, zc]) rotate([0,90,0]) rslot(h, w, 4*wall);
    if (side == "R") translate([ OW/2, along, zc]) rotate([0,90,0]) rslot(h, w, 4*wall);
    if (side == "T") translate([along,  OH/2, zc]) rotate([90,0,0]) rslot(w, h, 4*wall);
    if (side == "B") translate([along, -OH/2, zc]) rotate([90,0,0]) rslot(w, h, 4*wall);
}

module back_shell() {
    usb_edge_y = pi_cy + pi_w/2;          // y of the USB-C/HDMI edge
    sd_end_x   = pi_cx + pi_l/2;          // x of the microSD end
    difference() {
        union() {
            difference() {
                translate([0,0,FH]) rbox(OW, OH, BH, corner_r);
                translate([0,0,FH-0.01]) rbox(OW-2*wall, OH-2*wall, stack+0.01, corner_r-wall);
            }
            // screw towers
            corners() translate([0,0,FH]) cylinder(d=10, h=BH);
            // clamp tabs that press the screen into the bezel
            for (x=[-35, 35]) for (sy=[-1,1])
                translate([x, sy*(scr_h/2+clr+frame/2-wall/2-1), FH+1.5])
                    cube([8, frame-wall+2+2*2.5, 3], center=true);
            for (sx=[-1,1])
                translate([sx*(scr_w/2+clr+frame/2-wall/2-1), 0, FH+1.5])
                    cube([frame-wall+2+2*2.5, 8, 3], center=true);
            // camera mounting posts (CM3 hole pattern 21 x 12.5)
            for (dx=[-10.5,10.5], dy=[-6.25,6.25])
                translate([cam_x+dx, cam_y+dy, T-wall-max(cam_h-wall+0.5,0.5)])
                    cylinder(d=5, h=max(cam_h-wall+0.5,0.5)+0.01);
        }
        // insert holes in tower tops
        corners() translate([0,0,FH-0.01]) cylinder(d=insert_d, h=insert_l);

        // --- Pi 5 ports. Pi 5 layout measured from the USB-C/HDMI edge ---
        // Ethernet then 2x USB stacks on the LEFT wall
        port_cut_side(usb_edge_y-10.2, pi_top+14.5/2, 18, 15.5, "L");
        port_cut_side(usb_edge_y-29.1, pi_top+16.5/2, 17, 17.5, "L");
        port_cut_side(usb_edge_y-47.0, pi_top+16.5/2, 17, 17.5, "L");
        // USB-C power + 2x micro-HDMI on the TOP wall (one slot for plug bodies)
        port_cut_side(sd_end_x-25.0, pi_top+1.6, 48, 9, "T");

        // --- cooling ---
        // slotted grille over the cooler
        for (i=[-5:5])
            translate([pi_cx+i*4.2, pi_cy, T-wall/2]) rslot(2.2, 40, wall+2, 1);
        // exhaust slots in the bottom wall
        for (i=[-6:6])
            translate([pi_cx+i*5, -OH/2, FH+pi_z+stack/2-pi_z/2]) rotate([90,0,0]) rslot(2.5, 14, 4*wall, 1);

        // --- camera ---
        translate([cam_x, cam_y, T-wall-1]) cylinder(d=12, h=wall+2);                // lens hole
        translate([cam_x, cam_y, T-1]) cylinder(d=20.4, h=1.01);                     // 20mm cover-disc recess
        for (dx=[-10.5,10.5], dy=[-6.25,6.25])
            translate([cam_x+dx, cam_y+dy, T-wall-cam_h]) cylinder(d=1.8, h=cam_h+wall-1); // M2 pilot holes
    }
}

// =====================================================================
//  TPU CORNER BUMPER - fits the +x +y corner (and, rotated, -x -y).
//  Print 2x "bumper" and 2x "bumper_mirror" (for the other two corners).
// =====================================================================
module bumper() {
    c = 0.2;
    intersection() {
        difference() {
            translate([0,0,-bump_t]) rbox(OW+2*bump_t, OH+2*bump_t, T+2*bump_t, corner_r+bump_t);
            translate([0,0,-c]) rbox(OW+2*c, OH+2*c, T+2*c, corner_r+c);
            translate([0,0,-bump_t-1]) rbox(OW-2*bump_lip, OH-2*bump_lip, T+2*bump_t+2, corner_r);
        }
        translate([OW/2-bump_len, OH/2-bump_len, -bump_t-1])
            cube([bump_len+bump_t+1, bump_len+bump_t+1, T+2*bump_t+2]);
    }
}

// =====================================================================
if (PART == "front")  front_shell();
if (PART == "back")   translate([0,0,T]) rotate([180,0,0]) back_shell();   // back plate on the bed
if (PART == "bumper") bumper();
if (PART == "bumper_mirror") mirror([1,0,0]) bumper();
if (PART == "assembly") {
    color("dimgray") front_shell();
    color("black", 0.25) translate([0,0,lip]) rbox(scr_w, scr_h, scr_t, 1);
    color("green", 0.6) translate([pi_cx, pi_cy, FH+pi_z]) rbox(pi_l, pi_w, 1.6, 3);
    color("teal") translate([cam_x, cam_y, T-wall-cam_h]) rbox(25, 24, 1, 1);
    color("slategray") back_shell();
    color("orange") for (r=[0,180]) rotate([0,0,r]) { bumper(); mirror([1,0,0]) bumper(); }
}
