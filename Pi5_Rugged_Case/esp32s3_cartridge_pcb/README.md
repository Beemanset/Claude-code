# ESP32-S3 cartridge PCB (v0.1)

> This version uses the bare ESP32-S3-WROOM-1 module and small SMD parts. It's best for factory assembly. For hand soldering, use `../supermini_cartridge_pcb`, the carrier for an ESP32-S3 Super Mini.

This is the board for the general-purpose ESP32-S3 cartridge. It fits the 60 mm cartridge shell and plugs into the deck's 30-contact (2×15) card-edge slot.

| | |
|---|---|
| Board | 2 layers, 1.6 mm FR4, 51.2 × 56.5 mm, plus a 40.6 × 10.6 mm finger tab (for a socket with a 41.0 mm card slot) |
| Finish | ENIG, **gold fingers with a 45° bevel** on the tab edge |
| Status | Fully routed. KiCad DRC: 0 unconnected pads, 0 errors (warnings are only the module's silkscreen at the board edge) |
| Not done yet | Not built or tested. Sized for a 30-way socket with a 41.0 mm card slot, 8.8 mm deep (see `../deck_slot_pcb`). |

![top](preview_top.png) ![bottom (mirrored)](preview_bottom.png)

## Files
- `esp32s3_cartridge.kicad_pcb`: the board. It opens in KiCad 7 or later.
- `fab/esp32s3_cartridge_gerbers.zip`: Gerbers and drill files, ready to upload to JLCPCB or PCBWay.
- `fab/bom.csv` and `fab/placement_top.csv`: the parts list and pick-and-place file for factory assembly. All parts are on the top side.
- `scripts/`: the board is generated from code.
  - `build_board.py` places the parts and assigns the nets.
  - Freerouting routes it (`board.dsn` → `board.ses`).
  - `finish_board.py` imports the routes, adds the ground pours and runs DRC.

  There is no schematic sheet; the netlist is the tables below and `build_board.py`.

## Gold fingers (30)
Odd numbers are on the top side (lid side), even numbers on the bottom. Contacts 1 and 2 are on the left when you look at the top with the fingers pointing away from you. **The deck's socket must be wired to this same table.**

| # | Top | Used here | # | Bottom | Used here |
|---|---|---|---|---|---|
| 1 | GND | ✓ | 2 | 5V | ✓ |
| 3 | 5V | ✓ | 4 | GND | ✓ |
| 5 | 3V3 from Pi | – | 6 | SPI MOSI (GPIO10) | – |
| 7 | I2C SDA (GPIO2) | – | 8 | SPI MISO (GPIO9) | – |
| 9 | I2C SCL (GPIO3) | – | 10 | SPI SCLK (GPIO11) | – |
| 11 | ID_SD (GPIO0) | EEPROM | 12 | SPI CE0 (GPIO8) | – |
| 13 | ID_SC (GPIO1) | EEPROM | 14 | SPI CE1 (GPIO7) | – |
| 15 | DETECT | tied to GND | 16 | UART TXD (GPIO14) | → ESP RXD0 (470 Ω) |
| 17 | GND | ✓ | 18 | UART RXD (GPIO15) | ← ESP TXD0 (470 Ω) |
| 19 | USB D+ | → ESP IO20 | 20 | GPIO12 / PWM0 | – |
| 21 | USB D− | → ESP IO19 | 22 | GPIO13 / PWM1 | – |
| 23 | GPIO4 | – | 24 | GPIO18 (I2S) | – |
| 25 | GPIO17 | → EN / reset (1 kΩ) | 26 | GPIO19 (I2S) | – |
| 27 | GPIO27 | → IO0 / boot (1 kΩ) | 28 | GPIO20 (I2S) | – |
| 29 | GND | ✓ | 30 | GPIO21 (I2S) | – |

DETECT is tied to GND on the cartridge, so the deck can pull it up and read low when a cartridge is in.

## Circuit
- **Power:** an AMS1117-3.3 regulator takes the 5V contacts and powers the module, add-on and EEPROM. The Pi's 3V3 contact is not used. Capacitors: 10 µF in, 22 µF out, and 10 µF + 100 nF at the module.
- **Reset and boot:**
  - EN has a 10 kΩ pull-up and a 1 µF capacitor (power-on delay).
  - IO0 has a 10 kΩ pull-up.
  - The Pi drives them through 1 kΩ resistors, which are meant to stop a short if a button is pressed while the Pi holds the line high.
  - SW1 is BOOT and SW2 is RESET, both pressed through the lid's pinholes.
- **USB:** native USB on the S3 (IO19/IO20), protected by a USBLC6-2SC6 ESD chip. It shows up on the Pi as `/dev/ttyACM*`.
- **ID EEPROM:** a 24C32 at address 0x50 on ID_SD/ID_SC, with 3.9 kΩ pull-ups. WP has a 10 kΩ pull-up. To write the EEPROM, bridge solder jumper JP1.
- **LED:** IO2 through a 1 kΩ resistor.
- **Antenna:** at the back edge, with no copper under it on either layer.

## Add-on socket J2 (2×8, top)
Pin 1 (square pad) is front-right, nearest the fingers. Odd pins are the right column, even pins the left.

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3 | 2 | 5V |
| 3 | GND | 4 | GND |
| 5 | IO11 (SPI MOSI) | 6 | IO10 (SPI CS) |
| 7 | IO13 (SPI MISO) | 8 | IO12 (SPI SCK) |
| 9 | IO9 (I2C SCL) | 10 | IO8 (I2C SDA) |
| 11 | IO18 (UART1 RX) | 12 | IO17 (UART1 TX) |
| 13 | IO5 | 14 | IO4 |
| 15 | IO7 | 16 | IO6 |

## Using it from the Pi
```bash
# Reset into the bootloader: hold IO0 (GPIO27) low, pulse EN (GPIO17)
pinctrl set 27 op dl; pinctrl set 17 op dl; sleep 0.1; pinctrl set 17 ip; sleep 0.2; pinctrl set 27 ip
esptool.py --chip esp32s3 --port /dev/ttyACM0 write_flash 0x0 firmware.bin
# Normal reset: pulse EN only
pinctrl set 17 op dl; sleep 0.1; pinctrl set 17 ip
```
Release the lines by setting them back to inputs (`ip`) rather than driving them high, so the cartridge's pull-ups take over.

## Before ordering
1. The tab is 40.6 mm wide for a socket with a 41.0 mm card slot, so the fingers centre on the contacts. For a different socket, edit `TAB_W` and `PAD_L` in `build_board.py` and run the scripts again.
2. Order: 2 layers, 1.6 mm, ENIG, **Gold fingers: yes, 45° bevel**. With the factory's assembly service, use `fab/bom.csv` and `fab/placement_top.csv`, and check each part's rotation in their preview.
3. Make sure the 3D-printed lid matches: the header window, BOOT/RESET holes and LED window were updated to this layout.
