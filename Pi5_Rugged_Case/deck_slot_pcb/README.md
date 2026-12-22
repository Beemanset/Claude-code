# Deck slot board (v0.4)

This board is the deck side of the cartridge slot. It screws onto the back of the printed slot in place of the old back cap:
- **Front face:** the 30-way card-edge socket.
- **Back face:** the Pi ribbon, the 5V input and the USB lead.

| | |
|---|---|
| Board | 2 layers, 1.6 mm, 64 × 37.3 mm, any finish. Laid out for hand soldering: through-hole connectors, 0805/1206 hand-solder pads for the rest |
| Socket | 30-way (2×15) card-edge, 2.54 mm pitch, 44.4 × 9.3 mm body, 41.0 mm card slot 8.8 mm deep, **pin rows 5.08 mm apart** (measure yours with calipers before ordering) |
| Status | Fully routed. KiCad DRC: 0 unconnected pads, 0 errors. Not built or tested. |

![back (components)](preview_back_components.png) ![front (socket side, mirrored)](preview_front_socket.png)

## Connectors (back face)
- **J2, 2×20 IDC header:** a 40-way ribbon goes straight to the Pi's GPIO header, pin 1 to pin 1. Keep it under about 20 cm. In v0.2 the header is turned 180° (pin 1 at the other end) so the ribbon runs straight without a twist to a Pi hung parts-down under its NVMe raft, as in the 3D-printed deck case.
- **v0.4 change:** J2 (the Pi ribbon header) sits 2 mm lower so the ribbon plug fits under the M.2 HAT when the HAT-to-Pi spacers are 8 mm; J5 moved down beside the card socket to make room. Nothing else changed.
- **J5, 1×3 pin header (G, SDA, SCL), new in v0.3:** I2C to the Waveshare UPS Module 3S's multi-function expansion header, so the Pi can read battery voltage, current and charge (INA219). In the CARTEL case, **don't fit a header here**: solder three wires straight into J5's holes and bend them flat along the board, because a plug would hit the Pi's ribbon plug. Put female Dupont housings on the UPS end only, matched by label. Leave the UPS's I2C level jumper on **3.3V** (its default). It shares the Pi's I2C1 bus with the cartridge, so add-on boards must avoid the INA219's address (check with `i2cdetect -y 1`).
- **J3, JST-XH 2-pin, 5V IN:** connect it to your 12→5V converter. The square pad is +.
- **J4, 1×4 header, USB:** connect a USB-A to 4-pin Dupont lead from a hub port, in the order V, D−, D+, G.
  - V (VBUS) isn't connected, so the hub never feeds the slot.
  - Keep the lead short.

## Circuit
- **5V:** goes from J3 through F1 (a 1.5 A resettable fuse) to the slot. C1 (47 µF) and C2 (100 nF) sit on the slot side. D1 lights when the slot has power.
- **JP1, solder jumper (default open):** bridging it feeds the slot from the Pi's 5V pins (2 and 4) instead of J3. Use it only if you're not using J3: never fit both.
- **DETECT:** pulled up to the Pi's 3V3 through R1 (10 kΩ) and wired to **GPIO22 (pin 15)**. It reads low when a cartridge is in.
- **3V3:** finger 5 is fed from the Pi's 3V3 (pins 1 and 17), for light loads only.
- **Everything else:** each other finger connects straight to its Pi pin, as below.

| Finger | Signal | Pi pin | Finger | Signal | Pi pin |
|---|---|---|---|---|---|
| 1 | GND | GND | 2 | 5V (fused) | J3 |
| 3 | 5V (fused) | J3 | 4 | GND | GND |
| 5 | 3V3 | 1, 17 | 6 | MOSI GPIO10 | 19 |
| 7 | SDA GPIO2 | 3 | 8 | MISO GPIO9 | 21 |
| 9 | SCL GPIO3 | 5 | 10 | SCLK GPIO11 | 23 |
| 11 | ID_SD GPIO0 | 27 | 12 | CE0 GPIO8 | 24 |
| 13 | ID_SC GPIO1 | 28 | 14 | CE1 GPIO7 | 26 |
| 15 | DETECT | 15 (GPIO22) | 16 | TXD GPIO14 | 8 |
| 17 | GND | GND | 18 | RXD GPIO15 | 10 |
| 19 | USB D+ | J4 | 20 | GPIO12 | 32 |
| 21 | USB D− | J4 | 22 | GPIO13 | 33 |
| 23 | GPIO4 | 7 | 24 | GPIO18 | 12 |
| 25 | GPIO17 | 11 | 26 | GPIO19 | 35 |
| 27 | GPIO27 | 13 | 28 | GPIO20 | 38 |
| 29 | GND | GND | 30 | GPIO21 | 40 |

The socket's upper row of pins meets the cartridge's top (odd) fingers. Finger 1 is on the left as you face the slot from the front.

## Detecting a cartridge from the Pi
```bash
pinctrl set 22 ip pn          # input, no internal pull (the board has a 10k pull-up)
pinctrl get 22                # "lo" = cartridge in, "hi" = empty
```

## Files
- `deck_slot.kicad_pcb`: the board, to open in KiCad 7 or later.
- `fab/deck_slot_gerbers.zip`: the Gerbers and drill files to upload for ordering.
- `fab/bom.csv`: the parts list. The few SMD parts (0805 and 1206, hand-solder pads) are all on the connector side.
- `scripts/`: the scripts that generate the board.
  - `build_board.py` builds the unrouted board.
  - `dsn_power_class.py` sets 0.7 mm tracks for the 5V nets.
  - Freerouting routes `board.dsn`.
  - `finish_board.py` imports the routes, adds the ground pours and runs DRC.

## Assembly
1. Solder the socket on the plain face (marked SOCKET THIS SIDE), held flat against the board.
2. Solder J2, J3, J4, J5 and the small parts on the other face.
3. Slide the socket into the slot's back bay and fix the board with two M2.5 × 8 self-tapping screws.
4. Before plugging in a cartridge, power the deck and check:
   - 5V between fingers 2/3 and 1/4 at the socket
   - D1 is lit
   - `pinctrl get 22` reads hi
