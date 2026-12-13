# Rugged Pi 5 Handheld Case

For a Raspberry Pi 5 mounted on the back of a **5" DSI 800x480 capacitive screen (V4.1 board)**,
with an **IMX708 camera** (Camera Module 3 size) and a heatsink-fan cooler.

![front](preview_front.png) ![back](preview_back.png)

## Files
| File | Print in | Qty |
|---|---|---|
| `stl/front.stl` (screen bezel) | PETG or ASA, face down | 1 |
| `stl/back.stl` (Pi, camera, vents) | PETG or ASA, back plate down, supports for side port holes | 1 |
| `stl/bumper.stl` | TPU 95A | 2 |
| `stl/bumper_mirror.stl` | TPU 95A | 2 |

Print settings: 4 walls, 30-40% infill, 0.2 mm layers.

## Measure first
The defaults are typical sizes for this kind of screen, not measured from your unit. Open
`pi5_rugged_case.scad` in OpenSCAD, check the **MEASURE THESE** block, then export
each part again (set `PART`, press F6, then Export STL). The most important values:
- `scr_w`, `scr_h`, `scr_t`: screen outline and thickness
- `pi_z`: standoff height between screen PCB and Pi
- `pi_cx`, `pi_cy`: where the Pi sits on the screen, which sets the port holes
- `stack`: tallest part above the screen PCB (USB stack or fan) + 2 mm

Tip: print a test of the front shell first (about 1 hour) to check the screen fit.

## Hardware
- 4x M3 x 12 cap screws, 4x M3 heat-set inserts (4 mm hole, 6 mm long)
- 4x M2 x 5 screws for the camera
- Optional: 20 mm x 1 mm clear acrylic disc glued in the camera recess

## Layout
- Ethernet + USB-A: left side. USB-C power + micro-HDMI: top edge.
- Slotted grille over the cooler, exhaust slots on the bottom edge.
- Camera faces out the back, beside the Pi.
- microSD is not reachable from outside: open the case to swap it.
