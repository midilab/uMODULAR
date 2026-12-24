# USB ports of uone: host and power

uone has two USB-C **ports**: `USB POWER` (power, flashing, computer) and `USB HOST`, for plugging in USB devices:
MIDI keyboards, controllers, pads. Each port has **two places for a connector**, one for each kind of build:

| Port | **Desktop build:** back edge, horizontal | **Rack build:** front, vertical |
|---|---|---|
| `USB HOST` | **J15** | **J14** |
| `USB POWER` | **J5** | **J16** |

> **⚠ Fit only one connector per port: J15 or J14, and J5 or J16.** The two places are wired together.
>
> - With both power connectors fitted, two plugged-in 5 V supplies would be joined and could damage each other.
> - With both host connectors fitted, two plugged-in devices would share the same data wires, and neither would work.

- Host port added 2026-12-23, second pair of connectors 2026-12-24 (user requests). Circuit: `esp32s3.kicad_sch`.
- Not built or tested yet: the board is not routed, and no firmware exists for it.

## What it can do

| | `USB POWER` (J5 / J16) | `USB HOST` (J15 / J14) |
|---|---|---|
| Role | Device: power, flashing, console, USB MIDI to a computer | Host: a keyboard or controller plugs into uone |
| Power | Takes 5 V in | Gives 5 V out, up to 0.52 A. It can't power uone |
| When | Default, and always after a reset | When the firmware selects it |

**One at a time.** The ESP32-S3 has a single USB connection, and U20 switches it between the two ports. While
the host port is in use, there is no USB console, flashing or computer MIDI on the power port. It still powers the board.

**To flash while the firmware uses the host port:** hold BOOT and press RST. Reset always switches back to the power port.

## Circuit

| Ref | Part | Job |
|---|---|---|
| J15 / J5 | HRO **TYPE-C-31-M-12** (C165948) | Horizontal USB-C, 16 pins, back edge: host / power (desktop build) |
| J14 / J16 | G-Switch **GT-USB-7051A** (C2843970) | Vertical USB-C, 16 pins, 10.5 mm high, front: host / power (rack build) |
| U20 | onsemi **FSUSB42MUX** (C11355), MSOP-10 | Switches the S3's USB pair: `USB_HOST_SEL` low = power port, high = host port. OE tied to GND (always on) |
| U21 | Silergy **SY6280AAC** (C55136), SOT-23-5 | Switches and limits the host port's 5 V. No current flows back when it is off |
| R60 | 13 kΩ | Current limit: 6800 / 13 000 = 0.52 A |
| R58, R59 | 56 kΩ (C23206) | CC1 / CC2 pull-ups to `VBUS_HOST`: tell the device this is a 5 V source with default USB current |
| R61, R62 | 100 kΩ | Pull-downs on `USB_HOST_SEL` / `USB_HOST_EN`: power port selected and host port unpowered at boot |
| U22 | USBLC6-2SC6 (C2827654) | ESD protection for the host port |
| C48, C49, C50 | 10 µF, 22 µF, 100 nF | U21 in, U21 out, U20 supply |

| Net | GPIO | U1 pin | Meaning |
|---|---|---|---|
| `USB_HOST_SEL` | 47 | 24 | High = USB pair to the host port |
| `USB_HOST_EN` | 48 | 25 | High = 5 V on the host port |

The data pair is `USB_MCU_D±` (U1 to U20), `USB_D±` (U20 to U4 and J5 / J16) and `USB_HOST_D±` (U20 to U22 and J15 / J14).
Both places of a port share its ESD chip and CC resistors, so nothing else changes between the two builds.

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

- **On the desk:** use a phone charger (1 A or more) on `USB POWER` when a controller is plugged into `USB HOST`. A computer port
  gives only 0.5 A for uone and the controller together.
- **In a rack:** `USB HOST` gives about 4.7 V (`RACK_5V` after D43). USB allows 4.75 V or more at a normal host port and
  4.40 V at a low-power one, so it is in between: test your controller in the rack.
- Rack 5 V comes from U19, which also feeds the rest of the board. `USB POWER` can be plugged in at the same time, for
  flashing or a computer: Q2 keeps the two supplies apart.
- Large keyboards with motors or many lights can need more than 0.5 A: use their own power supply.

## Placement

- **Order (user, 2026-12-24):** seen from the front, `USB HOST` is at x = 166.07 and `USB POWER` at x = 178.68, the right end
  of the top edge. Seen from behind, on the desk, `USB POWER` is at the far left with `USB HOST` next to it.
- **Horizontal connectors** J15 and J5 are on the back at the top edge (y = 37.9). They are 12.61 mm apart; a USB-C plug may be up to
  12.35 mm wide, so two plugs fit side by side with little room to spare. Check it with your own cables.
- **Vertical connectors** J14 and J16 are on the front, right below them (y = 46.5).
- **LED:** D44 is at the board edge above the audio jack, at (155.46, 35.5), to the right of the audio LED D36 (user, 2026-12-24).
- **Labels:** `USB HOST` and `USB POWER` at y = 38.8.
- **Small parts:** on the back, between the ports. Each port's ESD chip sits between its two connectors (U22 host, U4 power), and U20 in
  the middle. U21 (turned 90°) stands between the peg holes of J14 and J16, 0.88 mm from both. The back is clear of the display
  module, which starts at y = 53.
- **U20's footprint** is the project's own `MSOP-10_3x3mm_P0.5mm_onsemi_846AP`, from the datasheet's land pattern: 0.30 mm
  pads. KiCad's stock one has 0.35 mm pads, only 0.15 mm apart, under the board's 0.2 mm rule.
- **DRC reports two errors each on J14 and J16:** the plastic peg's hole is 0.42 mm from the connector's own two GND pads, and the
  board rule asks for 0.5 mm to any edge. Both come from the connector's own footprint, so moving it changes nothing.
- **Rack panel:** cut two slots of about 10 × 4.2 mm, over J14 and J16. The plug's body stops 1.95 mm above the connector, so it
  doesn't have to go through the panel. Check it with the real panel height.

**Routing:** keep each USB pair together over solid GND, and short between U20, the ESD chip and both connectors. The track to the
empty connector is a dead end: at this speed (12 Mbit/s) a centimetre does no harm, but keep it as short as you can.
Give `VBUS_USB`, `VBUS` to U21 and `VBUS_HOST` wide tracks.

## Assembly and cost

- **Desktop build:** fit J5 and J15, leave J14 and J16 empty. **Rack build:** fit J14 and J16, leave J5 and J15 empty.
- The vertical connectors' 16 pads are 0.3 mm wide and **under the body**: a soldering iron can't reach them well. Have JLCPCB
  fit it, or use solder paste and hot air.
- The host port adds about **$1.69 / $1.23 / $0.72** per board for 5 / 10 / 50 boards on a desktop build. A rack build costs about
  the same: two vertical connectors cost $0.46 more per board than two horizontal ones ($0.33 at 50) (`BOM.md`).
- **To leave the host port out**, don't fit J14, J15, U21, U22, R58–R60, C48 and C49. Keep U20, R61 and C50: the power port's data goes
  through U20.

## Sources

- FSUSB42 datasheet (truth table, land pattern): https://www.onsemi.com/pub/Collateral/FSUSB42-D.PDF
- SY6280AAC datasheet (current limit): https://olimex.com/Products/Components/IC/SY6280/resources/SY6280AAC.PDF
- GT-USB-7051A drawing: https://datasheet.lcsc.com/lcsc/2108072030_G-Switch-GT-USB-7051A_C2843970.pdf
- Espressif USB host library: https://docs.espressif.com/projects/esp-usb/en/latest/esp32s3/usb_host.html
- Community USB MIDI host library: https://github.com/sauloverissimo/ESP32_Host_MIDI
- Prices: JLCPCB catalog copy of 2026-12-19.
