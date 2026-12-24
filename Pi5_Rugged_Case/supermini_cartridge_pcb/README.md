# ESP32-S3 Super Mini cartridge carrier (v0.1)

This is a hand-solderable cartridge board. An ESP32-S3 Super Mini dev board solders flat onto it, and it has the same gold fingers, outline, add-on socket position and screw holes as the module version (`../esp32s3_cartridge_pcb`).

| | |
|---|---|
| Board | 2 layers, 1.6 mm FR4, 51.2 × 56.5 mm, plus a 40.6 × 10.6 mm finger tab |
| Finish | ENIG, **gold fingers with a 45° bevel** |
| Soldering | All through-hole. The only exceptions are the fingers and one solder jumper. |
| Status | Fully routed. KiCad DRC: 0 unconnected pads, 0 errors. Not built or tested. |

![top](preview_top.png) ![bottom (mirrored)](preview_bottom.png)

## Fitting the Super Mini
- **Orientation:** USB-C toward the fingers, so its antenna end faces the back of the cartridge.
- **Fit it flat:** push the supplied header pins through both boards **without the plastic spacer**, solder both sides and trim. Soldered this way it fits under the existing lid.
- **Insulate first:** put a layer of Kapton tape on the carrier under the Super Mini before fitting it. Its underside has bare pads (battery, extra GPIO), and the carrier has solder-masked tracks and vias there.
- **Row spacing:** the footprint assumes the two pin rows are 15.24 mm (0.6") apart, with 9 pins a side at 2.54 mm. **Measure yours before ordering.** I took this from the product photo.

Super Mini pins used (seen from the top, USB-C at the top):

| Left | Use | Right | Use |
|---|---|---|---|
| TX (GPIO43) | → Pi RXD (470 Ω) | 5V | 5V from the fingers |
| RX (GPIO44) | ← Pi TXD (470 Ω) | GND | GND |
| 1 | add-on | 3V3 | add-on, ID EEPROM |
| 2 | add-on | 13 | SPI MISO |
| 3 | add-on | 12 | SPI SCK |
| 4 | add-on | 11 | SPI MOSI |
| 5 | UART1 TX | 10 | SPI CS |
| 6 | UART1 RX | 9 | I2C SCL |
| 7 | spare | 8 | I2C SDA |

## Add-on socket J2 (2×8)
Pin 1 (square pad) is front-right, nearest the fingers. It matches the dot on the lid.

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3 | 2 | 5V |
| 3 | GND | 4 | GND |
| 5 | IO11 (SPI MOSI) | 6 | IO10 (SPI CS) |
| 7 | IO13 (SPI MISO) | 8 | IO12 (SPI SCK) |
| 9 | IO9 (I2C SCL) | 10 | IO8 (I2C SDA) |
| 11 | IO6 (UART1 RX) | 12 | IO5 (UART1 TX) |
| 13 | IO2 | 14 | IO1 |
| 15 | IO4 | 16 | IO3 |

GPIO3 is a strapping pin. It's fine as an input or output once the board has booted, but don't hold it low at power-up.

## Link to the Pi
- **UART, always connected:** Pi GPIO14/15 ↔ Super Mini RX/TX, through 470 Ω resistors. On the Pi: `/dev/ttyAMA0`, with `enable_uart=1`.
- **USB, optional:** the Super Mini only has USB on its own USB-C socket. Wire a small **USB-C male plug breakout** to pads J5 (5V, D−, D+, GND) with short wires and plug it into the Super Mini.
  - The Pi then sees it as `/dev/ttyACM0` and can flash it: `esptool.py --chip esp32s3 --port /dev/ttyACM0 write_flash 0 firmware.bin`.
  - The S3's built-in USB puts itself into flashing mode, so no BOOT/EN wiring is needed.
  - If it won't connect, hold BOOT with a paperclip through the lid and press RESET.
- **Reset/boot lines:** the Super Mini doesn't bring EN or GPIO0 out to a pin, so fingers 25 and 27 (Pi GPIO17/27) aren't used on this cartridge.
- **ID EEPROM:** a 24C32 (DIP-8) at 0x50 on ID_SD/ID_SC, with 3.9 kΩ pull-ups to the Super Mini's 3V3. WP is pulled up through 10 kΩ; bridge JP1 to write the EEPROM.
- **DETECT:** tied to GND with a wire link (R11).

The 30-finger map is the same as `../esp32s3_cartridge_pcb/README.md`.

## Files
- `supermini_cartridge.kicad_pcb`: the board, to open in KiCad 7 or later.
- `fab/supermini_cartridge_gerbers.zip`: the Gerbers to upload for ordering. Order 2 layers, 1.6 mm, ENIG, **gold fingers: yes, 45° bevel**.
- `fab/bom.csv`: the parts list.
- `scripts/`: the scripts that generate the board (build, route, finish), as in the other boards.

## Soldering order
1. Kapton tape on the carrier where the Super Mini goes.
2. Super Mini, flat.
3. The low parts: the resistors (standing up), the capacitor, the wire link and the DIP-8 (solder it directly: an IC socket would be too tall for the lid).
4. The 2×8 add-on socket.
5. Optional: the USB-C plug lead.
