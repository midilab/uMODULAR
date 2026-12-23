# Front USB host port (uone)

A USB-C port on the **front** of uone for plugging in USB devices: MIDI keyboards, controllers, pads. It
works on the desk and in a rack, where the port on the top edge (J5) is behind the panel.

- Added 2026-12-23 (user request). Circuit: `esp32s3.kicad_sch`, below J5.
- Not built or tested yet: the board is not routed, and no firmware exists for it.

## What it can do

| | J5, top edge | J14, front (`USB HOST`) |
|---|---|---|
| Role | Device: power, flashing, console, USB MIDI to a computer | Host: a keyboard or controller plugs into uone |
| Power | Takes 5 V in | Gives 5 V out, up to 0.52 A |
| When | Default, and always after a reset | When the firmware selects it |

**One at a time.** The ESP32-S3 has a single USB connection, and U20 switches it between the two ports. While
J14 is in use, there is no USB console, flashing or computer MIDI on J5. J5 still powers the board.

**To flash while the firmware uses J14:** hold BOOT and press RST. Reset always switches back to J5.

## Circuit

| Ref | Part | Job |
|---|---|---|
| J14 | G-Switch **GT-USB-7051A** (C2843970) | Vertical USB-C, 16 pins, 10.5 mm high, front side |
| U20 | onsemi **FSUSB42MUX** (C11355), MSOP-10 | Switches the S3's USB pair: `USB_HOST_SEL` low = J5, high = J14. OE tied to GND (always on) |
| U21 | Silergy **SY6280AAC** (C55136), SOT-23-5 | Switches and limits J14's 5 V. No current flows back when it is off |
| R60 | 13 kΩ | Current limit: 6800 / 13 000 = 0.52 A |
| R58, R59 | 56 kΩ (C23206) | CC1 / CC2 pull-ups to `VBUS_HOST`: tell the device this is a 5 V source with default USB current |
| R61, R62 | 100 kΩ | Pull-downs on `USB_HOST_SEL` / `USB_HOST_EN`: J5 selected and J14 unpowered at boot |
| U22 | USBLC6-2SC6 (C2827654) | ESD protection for J14 |
| C48, C49, C50 | 10 µF, 22 µF, 100 nF | U21 in, U21 out, U20 supply |

| Net | GPIO | U1 pin | Meaning |
|---|---|---|---|
| `USB_HOST_SEL` | 47 | 24 | High = USB pair to J14 |
| `USB_HOST_EN` | 48 | 25 | High = 5 V on J14 |

The data pair is `USB_MCU_D±` (U1 to U20), `USB_D±` (U20 to U4 and J5) and `USB_HOST_D±` (U20 to U22 and J14).

## Firmware

1. Stop the USB device or console code.
2. Set `USB_HOST_SEL` high, then `USB_HOST_EN` high.
3. Start Espressif's USB host library and wait for a device.
4. To go back: stop the host library, `USB_HOST_EN` low, `USB_HOST_SEL` low.

- **USB MIDI needs its own driver.** The USB host library is official, but no MIDI class driver from Espressif was
  found. A community library exists (`ESP32_Host_MIDI`, not tested here).
- **USB 1.1 speed (12 Mbit/s)**, which is plenty for MIDI.
- **USB hubs:** not checked.

## Power

- **On the desk:** use a phone charger (1 A or more) on J5 when a controller is plugged into J14. A computer port
  gives only 0.5 A for uone and the controller together.
- **In a rack:** J14 gives about 4.7 V (`RACK_5V` after D43). USB allows 4.75 V or more at a normal host port and
  4.40 V at a low-power one, so it is in between: test your controller in the rack.
- Rack 5 V comes from U19, which also feeds the rest of the board.
- Large keyboards with motors or many lights can need more than 0.5 A: use their own power supply.

## Placement

- J14 is at (178.68, 46.5) on the front, directly below J5 (user choice). Its LED, D44, is below it at (178.68, 51.0), and
  the label `USB HOST` at y = 53.0, in line with the jack labels.
- U20, U21, U22 and their small parts are on the back, behind J14 and to its right. The back is clear of the
  display module, which starts at y = 53.
- **U20's footprint** is the project's own `MSOP-10_3x3mm_P0.5mm_onsemi_846AP`, from the datasheet's land pattern: 0.30 mm
  pads. KiCad's stock one has 0.35 mm pads, only 0.15 mm apart, under the board's 0.2 mm rule.
- **DRC reports two errors on J14 itself:** its plastic peg's hole is 0.42 mm from its own two GND pads, and the
  board rule asks for 0.5 mm to any edge. Both come from the connector's own footprint, so moving it changes nothing.
- **Desktop:** J14 stands 10.5 mm above the board, the tallest part on the front after the encoder.
- **Rack panel:** cut a slot of about 10 × 4.2 mm over J14. The plug's body stops 1.95 mm above the connector, so it
  doesn't have to go through the panel. Check it with the real panel height.

**Routing:** keep each USB pair together over solid GND, and as short as possible between U20, U22 and J14.
Give `VBUS` to U21 and `VBUS_HOST` to J14 wide tracks (0.5 A).

## Assembly and cost

- J14's 16 pads are 0.3 mm wide and **under the connector's body**: a soldering iron can't reach them well. Have JLCPCB
  fit it, or use solder paste and hot air.
- The whole port adds about **$2.33 / $1.61 / $0.97** per board for 5 / 10 / 50 boards, both sides assembled (`BOM.md`).
- **To leave it out**, don't fit J14, U21, U22, R58–R60, C48 and C49. Keep U20, R61 and C50: J5's data goes through U20.

## Sources

- FSUSB42 datasheet (truth table, land pattern): https://www.onsemi.com/pub/Collateral/FSUSB42-D.PDF
- SY6280AAC datasheet (current limit): https://olimex.com/Products/Components/IC/SY6280/resources/SY6280AAC.PDF
- GT-USB-7051A drawing: https://datasheet.lcsc.com/lcsc/2108072030_G-Switch-GT-USB-7051A_C2843970.pdf
- Espressif USB host library: https://docs.espressif.com/projects/esp-usb/en/latest/esp32s3/usb_host.html
- Community USB MIDI host library: https://github.com/sauloverissimo/ESP32_Host_MIDI
- Prices: JLCPCB catalog copy of 2026-12-19.
