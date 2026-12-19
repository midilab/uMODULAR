# brain (v2) — ESP32-S3 core board (`uone`)

The v2 brain: the board that sits at the start of the I²C module chain. It carries the
MCU (ESP32-S3-DevKitC-1), the SD card, the two module buses and a 2.42" OLED
front-panel display. 100 x 100 mm.

The remaining `push8.kicad_sch` sheet and the `SPI_*` labels are the v1
track_strip bus and are **obsolete under v2** (every module is I²C now).

## Files

| Path | What it is |
|---|---|
| `uone.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | KiCad project, root schematic (A3) and board |
| `push8.kicad_sch` | Local copy of `lib/push8.kicad_sch` (legacy, v1 bus) |
| `components.kicad_sym` | The project's symbol library (nickname `Espressif` in `sym-lib-table`): vendored Espressif `ESP32-S3-DevKitC` symbol, CC-BY-SA 4.0 |
| `components.pretty/` | The project's footprint library (nickname `uMODULAR` in `fp-lib-table`): `ESP32-S3-DevKitC` (Espressif, CC-BY-SA 4.0), `OLED_2.42in_SSD1309_128x64_Window`, and copies of the `lib/uMODULAR.pretty` parts (`PY32F003_TSSOP-20`, `SW_Cherry_MX_tact_Dual`, `LED_3mm_0805_Dual`) |
| `sym-lib-table` / `fp-lib-table` | Project library tables, all paths `${KIPRJMOD}/…` so the folder is self-contained |

The symbol library nickname is `Espressif` (file `components.kicad_sym`); the footprint library nickname is `uMODULAR` (folder `components.pretty`).

## Board layout

- Outline 100 x 100 mm.
- All components sit on the **back** (B.Cu) apart from the OLED footprint (J4). The front
  is the panel face; J4's only front-side feature is its display window.
- The OLED window is cut in the board itself (Edge.Cuts inside J4's footprint).

## Components

| Ref | Part | Value / rating | Footprint | Notes |
|---|---|---|---|---|
| U1 | Espressif **ESP32-S3-DevKitC-1** | N16R8 (PSRAM) is fine: GPIO35–37 unused | `uMODULAR:ESP32-S3-DevKitC` | MCU board, plugs in on 2 x 22 pin headers. Its 3V3 pin feeds `+3V3`. Power over USB. |
| J1 | Hirose **DM3AT-SF-PEJM5** | microSD, push-pull, card detect | `Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5` | SPI mode on SPI2/FSPI. |
| J2 | JST **B5B-PH-K** | 5-pin, 2.0 mm, vertical | `Connector_JST:JST_PH_B5B-PH-K_1x05_P2.00mm_Vertical` | I²C-A bus (strict: MIDI, CV/gate). |
| J3 | JST **B5B-PH-K** | 5-pin, 2.0 mm, vertical | same as J2 | I²C-B bus (bulk: pots, LEDs, display). |
| J4 | 2.42" 128x64 **SSD1309 OLED**, I²C (generic 2.42OLED-IIC, dual header) | 3.3 V, 52 mA max | `uMODULAR:OLED_2.42in_SSD1309_128x64_Window` | See [OLED display](#oled-module-details-j4). |
| D1, D2 | ST **USBLC6-4SC6** | 4-line ESD array | `Package_TO_SOT_SMD:SOT-23-6` | One per bus connector, on SDA, SCL and IRQ; rail pin on `+3V3_BUS`. |
| F1 | Polyfuse (PTC) | 1 A hold | `Fuse:Fuse_1812_4532Metric` | Between `+3V3` and the cable rail `+3V3_BUS`. Part number not chosen yet. |
| R1–R4 | Resistor | 10 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Pull-ups to `+3V3` on `SD_CS`, `SD_MOSI`, `SD_MISO`, `SD_CD`. |
| R15–R17 | Resistor | 1.2 kΩ, 0603 | same | Pull-ups to `+3V3_BUS` on I²C-A SDA, SCL, IRQ. |
| R18–R20 | Resistor | 1.2 kΩ, 0603 | same | Pull-ups to `+3V3_BUS` on I²C-B SDA, SCL, IRQ. |
| C1 | Capacitor | 100 nF, 0603 | `Capacitor_SMD:C_0603_1608Metric` | `+3V3` decoupling. |
| C2 | Capacitor | 4.7 µF, 0805 | `Capacitor_SMD:C_0805_2012Metric` | `+3V3` bulk. |

The bus pull-ups sit **on the brain only**; modules never add their own
(`../../ARCHITECTURE.md`).

## Power

Everything runs from **3.3 V**. The DevKitC 3V3 pin feeds the `+3V3` rail; the 5V pin is
left unconnected (power the board over USB). `PWR_FLAG` is fitted to `+3V3` and `GND`.

`F1` (1 A polyfuse) sits between `+3V3` and the cable rail `+3V3_BUS`, so a short
on a module or a harness cannot take the DevKitC's LDO down. The DevKitC 3V3 pin
is the whole chain's supply — one `track_strip` is ~120 mA, so ~4–6 strips fit
before the chain needs its own regulator.

## Pin map

| Signal | ESP32-S3 pin | GPIO | Notes |
|---|---|---|---|
| `SD_CS` (DAT3) | 16 | 10 | |
| `SD_MOSI` (CMD) | 17 | 11 | |
| `SD_CLK` | 18 | 12 | |
| `SD_MISO` (DAT0) | 19 | 13 | |
| `SD_CD` (DET_B) | 20 | 14 | |
| `I2C_A_SDA` | 41 | 1 | strict bus, SDA |
| `I2C_A_SCL` | 40 | 2 | strict bus, SCL |
| `I2C_A_IRQ` | 8 | 15 | strict bus, shared IRQ |
| `I2C_B_SDA` | 12 | 8 | bulk bus, SDA |
| `I2C_B_SCL` | 15 | 9 | bulk bus, SCL |
| `I2C_B_IRQ` | 9 | 16 | bulk bus, shared IRQ |
| `SPI_CS` | 4 | 4 | legacy v1 bus |
| `SPI_CLOCK` | 5 | 5 | legacy v1 bus |
| `SPI_MOSI` | 6 | 6 | legacy v1 bus |
| `SPI_MISO_MCU` | 7 | 7 | legacy v1 bus |

`SD_*` uses SPI2/FSPI. DET_A is tied to GND and DET_B has a 10 k pull-up, so a
card reads low.

Both I²C buses go through the GPIO matrix, so the pin choice is firmware
routing, not hardware. The chosen pins avoid the strapping pins (0/3/45/46),
USB (19/20), UART0 (43/44) and the SD set.

## Bus

Two connectors, one per bus, JST-PH 5-pin, wired 1:1 — the brain is the start
of the chain, so it needs one connector each:

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | +3V3_BUS |
| 3 | IRQ |
| 4 | SDA |
| 5 | SCL |

Same pin order on every module (`../../ARCHITECTURE.md`).

Front end per connector:

- `J2` = `I2C-A` (strict: MIDI, CV/gate), `J3` = `I2C-B` (bulk: pots, LEDs)
- `D1` / `D2` `USBLC6-4SC6` — 4-line ESD array on SDA/SCL/IRQ
- `R15`–`R17` / `R18`–`R20` — 1.2 k pull-ups on SDA, SCL and IRQ, **on the
  brain only**; a module must never add its own
- no series resistor: the master drives the bus directly, a series R would only
  eat VOL margin (the slaves carry 100 Ω on their taps instead)

## Display

`J4` is a 2.42" 128x64 SSD1309 OLED, I²C version: the generic **"2.42OLED-IIC VER:1.1"**
board (GME12864-100 panel), sold on AliExpress under many names (WINWIN, AITEWIN ROBOT…).
Its 4-pin header is on the **left** edge and is **duplicated on the top** edge, with the
same signals on both rows.

The footprint `uMODULAR:OLED_2.42in_SSD1309_128x64_Window` cuts a 57.5 x 29.4 mm window in
the board (Edge.Cuts), the size of the iron frame's opening. The module mounts on the back
with the frame against the board, so only the display shows through the front.

**Header:** the module ships with its header on the back, pointing away from this board.
Fit a 4-pin header from the module's **front** instead, on **either** row (both rows are
pads on this board with the same pad numbers). Its 2.5 mm plastic spacer roughly matches
the ~2.85 mm frame height.

| Pin | Module | Net |
|---|---|---|
| 1 | GND | GND |
| 2 | VDD | +3V3 |
| 3 | SCL | I2C_B_SCL |
| 4 | SDA | I2C_B_SDA |

- It is on **I²C-B** (the bulk bus), so frame updates (~1 KB each) don't add latency on I²C-A.
- It is powered from `+3V3`, not `+3V3_BUS`, so it doesn't use the cable chain's polyfuse budget.
- SSD1309 address is 0x3C by default (silk "0X78", the 8-bit form); move the address
  jumper (D1/D2 pads on the back) to "0X7A" for 0x3D. No other module on I²C-B may use it.
- The back silk says 如需ACK应答，请短接D2: **"if you need ACK responses, short D2"**. If the
  ESP32 I²C driver reports NACKs, short that jumper.
- The module has its own boost converter for the panel (L2/U9 on the back) and a regulator
  (U6). Budget ~50 mA. Any on-module SDA/SCL pull-ups sit in parallel with R18/R19 (1.2 k).

### OLED module details (J4)

There is no datasheet for this board. The panel, iron frame and window are the same as the
QDtech/LCDwiki MC242GX, so those dimensions come from the
[MC242GX outline drawing](https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf).
The module PCB, holes and both headers were **measured from the seller photo** (scale taken
from the 2.54 mm pin pitch, cross-checked against the 57.5 x 29.4 mm window), so treat them
as ±0.3 mm and **check with calipers before ordering boards**.

| Item | Value | Source |
|---|---|---|
| Controller | SSD1309, 128 x 64, monochrome | |
| Module PCB | ~70.0 x 48.0 mm, with a ~22 x 3.75 mm notch in the bottom edge where the FPC wraps round | photo |
| Mounting holes | 4 x ~Ø3.5 mm (M3), ~66.0 x 43.4 mm pattern | photo |
| Iron frame | 62.1 x 38.8 mm, 2.85 mm high; opening 57.5 x 29.4 mm | MC242GX |
| OLED panel (glass) | 60.5 x 37.0 x 2.0 mm | MC242GX |
| Active area | 55.01 x 27.49 mm, pixel 0.43 mm | MC242GX |
| Headers | 2 x 4 pins, 2.54 mm: GND, VDD, SCL, SDA | photo |

Footprint `uMODULAR:OLED_2.42in_SSD1309_128x64_Window` (origin = window centre, viewed from
the board front = the display face; the module PCB centre is at y = +2.65 mm):

- Edge.Cuts window **57.5 x 29.4 mm**, the iron frame's opening.
- Left header: pads 1–4 in a vertical column at x = −33.15 mm, **GND at the top**
  (square pad 1 at y = −1.16), then VDD, SCL, SDA down to y = +6.46 mm.
- Top header: pads 1–4 in a row at y = −18.8 mm, **GND on the left** (square pad 1 at
  x = −3.81), then VDD, SCL, SDA to x = +3.81 mm.
- The module's 4 mounting holes are **not drilled** in this board: they are marked as Ø3.2 mm
  circles on the back silkscreen at (±33.0, −19.0) and (±33.0, +24.4) mm, for alignment only.
- The module outline (70 x 48 mm) and both header boxes go on the back silkscreen, and
  the courtyard covers the whole module on both sides, so DRC sees collisions with
  back-side parts.

Both rows have the same pad numbers, so the PCB treats them as one net per pin. Route each
row, or at least the one you will populate.

## Notes

- GPIO35–37 are unused, so an N16R8 (PSRAM) DevKitC is safe.
- Module footprints from `lib/` are still blank; only U1, J1, J2, J3 and J4 have
  footprints.
- The microSD is the Hirose DM3AT push-pull socket with card detect.
## References

**ESP32-S3-DevKitC-1**
- User guide: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html
- KiCad symbol and footprint source: https://github.com/espressif/kicad-libraries (CC-BY-SA 4.0)

**Hirose DM3AT-SF-PEJM5 (microSD)**
- DM3 series catalogue: https://www.hirose.com/product/en/download_file/key_name/DM3/category/Catalog/doc_file_id/49662/?file_category_id=4&item_id=195&is_series=1
- DM3AT-SF-PEJM5 drawing: https://www.hirose.com/product/en/download_file/key_name/DM3AT-SF-PEJM5/category/Drawing%20(2D)/doc_file_id/44099/?file_category_id=6&item_id=06090031000&is_series=

**JST PH (B5B-PH-K)**
- Series datasheet: http://www.jst-mfg.com/product/pdf/eng/ePH.pdf

**ST USBLC6-4SC6**
- Datasheet: https://www.st.com/resource/en/datasheet/usblc6-4.pdf

**2.42" SSD1309 OLED, I²C (generic "2.42OLED-IIC VER:1.1")**
- Seller photo the PCB, holes and headers were measured from: https://ae-pic-a1.aliexpress-media.com/kf/S0fce8d0ee72a4d638ba84747219de55fc.jpg
- MC242GX (same panel and frame) product page: https://www.lcdwiki.com/2.42inch_IIC_OLED_Module_SKU%3AMC242GX
- MC242GX outline drawing (panel, frame and window dimensions): https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf
- Module specification: https://www.lcdwiki.com/res/MC242GX/MC242GX_Specification_EN_V1.0.pdf
- Module schematic: https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Schematic.pdf
- User manual: https://www.lcdwiki.com/res/MC242GX/2.42inch_OLED_IIC_Module_MC242GX_User_Manual_EN.pdf
- Panel specification (white): https://www.lcdwiki.com/res/MC242GX/OLED242W_SPEC.pdf
- SSD1309 controller datasheet: https://www.lcdwiki.com/res/MC242GX/SSD1309.pdf
- SSD1309 init sequence: https://www.lcdwiki.com/res/MC242GX/2.42inch_SSD1309_Init.txt
