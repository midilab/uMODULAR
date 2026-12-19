# brain (v2)

The v2 brain: the board that sits at the start of the I²C module chain. It carries the
MCU, the SD card, the two module buses and a 2.42" OLED front-panel display.

| Path | What it is |
|---|---|
| `esp32/` | KiCad project `uone`: ESP32-S3 brain, 100 x 100 mm. Design notes, pin map and bus details are in [`esp32/README.md`](esp32/README.md). |
| `Espressif.kicad_sym`, `Espressif.pretty/` | Vendored Espressif parts (`ESP32-S3-DevKitC` symbol and footprint). |
| `uMODULAR.pretty/` | The brain's own footprints (the 2.42" OLED window footprint). |

The `esp32` project's `fp-lib-table` and `sym-lib-table` point here through
`${KIPRJMOD}/../`. The library nicknames are `Espressif` and `uMODULAR`.
`lib/uMODULAR.*` at the repository root is a separate library with the track_strip
parts (PY32F003, Cherry MX switch, keyswitch LED); the brain doesn't use it.

## Board layout

- Outline 100 x 100 mm.
- All components sit on the **back** (B.Cu) apart from the OLED footprint (J4). The front
  is the panel face; J4's only front-side feature is its display window.
- The OLED window is cut in the board itself (Edge.Cuts inside J4's footprint).

## Components

| Ref | Part | Value / rating | Footprint | Notes |
|---|---|---|---|---|
| U1 | Espressif **ESP32-S3-DevKitC-1** | N16R8 (PSRAM) is fine: GPIO35–37 unused | `Espressif:ESP32-S3-DevKitC` | MCU board, plugs in on 2 x 22 pin headers. Its 3V3 pin feeds `+3V3`. Power over USB. |
| J1 | Hirose **DM3AT-SF-PEJM5** | microSD, push-pull, card detect | `Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5` | SPI mode on SPI2/FSPI. |
| J2 | JST **B5B-PH-K** | 5-pin, 2.0 mm, vertical | `Connector_JST:JST_PH_B5B-PH-K_1x05_P2.00mm_Vertical` | I²C-A bus (strict: MIDI, CV/gate). |
| J3 | JST **B5B-PH-K** | 5-pin, 2.0 mm, vertical | same as J2 | I²C-B bus (bulk: pots, LEDs, display). |
| J4 | 2.42" 128x64 **SSD1309 OLED**, I²C (MC242GX type) | 3.3 V, 52 mA max | `uMODULAR:OLED_2.42in_SSD1309_128x64_Window` | See [OLED display](#oled-display-j4). |
| D1, D2 | ST **USBLC6-4SC6** | 4-line ESD array | `Package_TO_SOT_SMD:SOT-23-6` | One per bus connector, on SDA, SCL and IRQ; rail pin on `+3V3_BUS`. |
| F1 | Polyfuse (PTC) | 1 A hold | `Fuse:Fuse_1812_4532Metric` | Between `+3V3` and the cable rail `+3V3_BUS`. Part number not chosen yet. |
| R1–R4 | Resistor | 10 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Pull-ups to `+3V3` on `SD_CS`, `SD_MOSI`, `SD_MISO`, `SD_CD`. |
| R15–R17 | Resistor | 1.2 kΩ, 0603 | same | Pull-ups to `+3V3_BUS` on I²C-A SDA, SCL, IRQ. |
| R18–R20 | Resistor | 1.2 kΩ, 0603 | same | Pull-ups to `+3V3_BUS` on I²C-B SDA, SCL, IRQ. |
| C1 | Capacitor | 100 nF, 0603 | `Capacitor_SMD:C_0603_1608Metric` | `+3V3` decoupling. |
| C2 | Capacitor | 4.7 µF, 0805 | `Capacitor_SMD:C_0805_2012Metric` | `+3V3` bulk. |

The bus pull-ups sit **on the brain only**; modules never add their own
(`../ARCHITECTURE.md`).

## OLED display (J4)

The module ordered is the AITEWIN ROBOT "2.4/2.42 inch OLED module", I²C version. It has
no datasheet of its own. It matches the QDtech/LCDwiki **MC242GX** (same pinout, address
resistor and ratings), so the footprint is drawn from the MC242GX outline drawing.
Check the drawing's dimensions against a real module before ordering boards.

| Item | Value |
|---|---|
| Controller | SSD1309, 128 x 64, monochrome |
| Module PCB | 72.0 x 43.0 mm, 1.2 mm thick |
| Mounting holes | 4 x Ø2.5 mm, 68.0 x 39.0 mm pattern |
| Iron frame | 62.1 x 38.8 mm, 2.85 mm high; opening 57.5 x 29.4 mm |
| OLED panel (glass) | 60.5 x 37.0 x 2.0 mm |
| Active area | 55.01 x 27.49 mm, pixel 0.43 mm |
| Supply | 3.3–5 V, 52 mA max (onboard 3.3 V regulator plus an SX1308 boost to about 12.6 V) |
| I²C address | 0x3C (written 0x78 in 8-bit form) by default; 0x3D with the address resistor moved to the 0x7A side |
| Header | 5 x 2.54 mm: 1 GND, 2 VCC, 3 SCL, 4 SDA, 5 RES (RES not fitted by default) |

Footprint `uMODULAR:OLED_2.42in_SSD1309_128x64_Window` (origin = window centre):

- Edge.Cuts window **57.5 x 29.4 mm**, the iron frame's opening. The frame rests against
  the back of the board, so only the display shows through.
- Pads 1–4 (GND, VCC, SCL, SDA), 2.54 mm pitch, in a vertical column at x = −33.55 mm.
  From top to bottom: SDA, SCL, VCC, GND (square pad 1 at y = +6.51 mm). RES is not used:
  the module resets itself at power-up.
- 4 x 2.2 mm NPTH holes (M2) at (±34.0, −16.8) and (±34.0, +22.2) mm.
- The module outline goes on the back silkscreen, and the courtyard covers the whole
  72 x 43 mm module on both sides, so DRC sees collisions with back-side parts.

On this board J4 is wired to **I²C-B** (`I2C_B_SCL`, `I2C_B_SDA`) and powered from
`+3V3`. That keeps ~1 KB frame updates off the strict bus and its current off the
polyfuse. No module on I²C-B may use address 0x3C. The module carries its own SDA/SCL
pull-ups in parallel with R18/R19; remove them if the bus has trouble pulling low.

**Assembly:** the module ships with its header on the back, pointing away from this
board. Desolder it and fit a 4-pin header from the module's front side instead, so the
pins go through this board. The header's 2.5 mm plastic spacer roughly matches the
2.85 mm frame height. Use M2 screws through the four holes.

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

**2.42" SSD1309 OLED, I²C (MC242GX)**
- Product page: https://www.lcdwiki.com/2.42inch_IIC_OLED_Module_SKU%3AMC242GX
- Outline drawing (the footprint is drawn from this): https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf
- Module specification: https://www.lcdwiki.com/res/MC242GX/MC242GX_Specification_EN_V1.0.pdf
- Module schematic: https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Schematic.pdf
- User manual: https://www.lcdwiki.com/res/MC242GX/2.42inch_OLED_IIC_Module_MC242GX_User_Manual_EN.pdf
- Panel specification (white): https://www.lcdwiki.com/res/MC242GX/OLED242W_SPEC.pdf
- SSD1309 controller datasheet: https://www.lcdwiki.com/res/MC242GX/SSD1309.pdf
- SSD1309 init sequence: https://www.lcdwiki.com/res/MC242GX/2.42inch_SSD1309_Init.txt
