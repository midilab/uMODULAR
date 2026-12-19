# Embedding the ESP32-S3 on uone (replacing the plug-in DevKitC-1)

Research for putting the ESP32-S3 directly on the uone brain board instead of
plugging in an Espressif ESP32-S3-DevKitC-1 (U1, 2 × 22 headers).

- Researched: 2026-12-19
- Prices: USD, qty 1, from the JLCPCB/LCSC catalog snapshot of 2026-12-19
  (Konnect JLCPCB database, source https://bouni.github.io/kicad-jlcpcb-tools).
  Re-check stock and price before ordering.
- JLCPCB fees: https://jlcpcb.com/help/article/pcb-assembly-price (updated 2026-10-22)

## Reference designs

| Resource | What it gives | Link |
|---|---|---|
| Espressif DevKitC-1 v1.1 schematic | Official schematic (PDF). Native design files only on request from Espressif sales; no official KiCad project | https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20220413.pdf |
| DevKitC-1 user guide | Block diagram, pinout, PCB layout PDF, dimensions DXF | https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/index.html |
| Espressif KiCad library | Official module symbols and footprints (WROOM-1 etc.) | https://github.com/espressif/kicad-libraries |
| esp-dev-kits repo | Docs and factory firmware for the dev kits | https://github.com/espressif/esp-dev-kits |
| HeyPCB esp32-s3-devkit | Open KiCad DevKit clone, MIT, 4-layer, 31 × 64 mm, 30 parts | https://www.hardlabs.io/boards/heypcb--esp32-s3-devkit |
| eshelton328 esp32s3-devkit | Open KiCad board, 4-layer, WROOM-1-N16, TPS63070 buck-boost, USBLC6-2SC6 | https://www.hardlabs.io/boards/eshelton328--the-forge--esp32s3-devkit |
| ESP32-S3 Hardware Design Guidelines | Module placement, antenna keep-out, power, strapping pins | https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/ |

### What the DevKitC-1 v1.1 contains (from the schematic)

| Ref | Part | Function |
|---|---|---|
| U4 | ESP32-S3-WROOM-1 / -1U | MCU module |
| U2 | SGM2212-3.3XKC3G/TR | 5 V → 3.3 V LDO |
| U3 | CP2102N-A02-GQFN28 | USB-UART bridge (UART port) |
| J2, J4 | USB connectors | J2 = UART via CP2102N, J4 = ESP native USB (GPIO19/20) |
| Q1, Q2 | L8050QLT1G | Auto-program (DTR/RTS → EN / IO0) |
| D1, D7 | 1N5819HW | VBUS OR-ing of the two USB ports |
| D2–D4, D8–D10 | LESD5D5.0CT1G | ESD on USB lines |
| D6 | SK68XX-MINI-HS | RGB LED on GPIO38 |
| D5 | Red LED | Power indicator |
| SW1, SW2 | NTC013-AT1J | BOOT (GPIO0) and RST (EN) |
| J1, J3 | 1 × 22 headers | Pin headers |
| — | ~20 passives | EN RC (10 k + 1 µF), decoupling, CC, LED resistors |

## Recommended architecture

**WROOM-1 module, native USB only (no CP2102N).**

- The S3's built-in USB-Serial/JTAG on GPIO19/20 (already kept free on uone) flashes
  the chip and auto-resets it, so the CP2102N, its USB port and the two auto-program
  transistors are not needed.
- The WROOM module is pre-certified (FCC/CE modular approval) and works on a 2-layer
  board, as long as its antenna sits at the board edge with the keep-out from the
  design guidelines.
- The bare chip (ESP32-S3R8, C2913194, $3.06) also needs a 40 MHz crystal, flash, RF
  matching, 4 layers, RF tuning and its own certification. It saves about $2 a board,
  which isn't worth it.

### BOM for the embedded block

| Block | Part | LCSC | JLCPCB lib | Price | Stock |
|---|---|---|---|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8 | C2913202 | Extended | $5.42 | 21,565 |
| MCU (alt.) | ESP32-S3-WROOM-1-N8R8 | C2913201 | Extended | $5.08 | 11,180 |
| USB | TYPE-C-31-M-12 (16-pin USB-C) | C165948 | Extended | $0.19 | 239,744 |
| USB ESD | USBLC6-2SC6 | C2827654 | Extended | $0.05 | 224,519 |
| 3V3 LDO | AMS1117-3.3 (1 A) | C6186 | Basic | $0.20 | 705,553 |
| BOOT / RST | TS-1187A-B-A-B × 2 | C318884 | Basic | $0.04 | 680,327 |
| Passives | CC 5.1 k × 2, EN 10 k + 1 µF, 10 µF / 100 nF decoupling (~12 parts) | — | Basic | ~$0.06 | — |
| **Per board** | | | | **≈ $5.96** | |

Other parts looked up:

| Part | LCSC | Lib | Price | Note |
|---|---|---|---|---|
| ESP32-S3-WROOM-1-N8 | C2913198 | Ext | $4.36 | No PSRAM |
| ESP32-S3-WROOM-1-N16R2 | C2913205 | Ext | $5.07 | |
| ESP32-S3-WROOM-1U-N8R8 | C2980300 | Ext | $5.06 | External antenna (U.FL) |
| ESP32-S3-MINI-1-N8 | C2913206 | Ext | $4.68 | Smaller module |
| ESP32-S3R8 / ESP32-S3 / ESP32-S3FN8 (bare chips) | C2913194 / C2913192 / C2913196 | Ext | $3.06 / $2.72 / $3.22 | Need full RF design |
| SGM2212-3.3XKC3G/TR (DevKit LDO) | C3294699 | Ext | $0.57 | Only 281 in stock |
| AP2112K-3.3 (600 mA) | C23380830 | Ext | $0.11 | |
| ME6211C33M5G-N (500 mA) | C82942 | Ext | $0.05 | |
| XC6206P332MR-G | C5446 | Basic | $0.13 | 200 mA, too small for Wi-Fi peaks |
| CP2102N-A02-GQFN24 | C969151 | Ext | $1.96 | Only if a 2nd (UART) USB port is wanted |
| CH343P | C2846043 | Ext | $0.99 | Cheaper USB-UART alternative |
| SS8050 | C7420370 | Preferred | $0.01 | Auto-program transistors (UART option) |

## JLCPCB cost

Economic PCBA, single side (2026-10-22 fee table):

| Fee | Amount |
|---|---|
| Setup | $8.18 per order |
| Stencil | $1.53 |
| SMT assembly | $0.0016 per joint |
| Feeder loading | $3.07 per Extended part type (Basic free) |
| Hand soldering (THT) | $3.58 per order + $0.0164 per joint |
| Standard PCBA instead | Setup $25.56 single side, stencil $8.21, feeder $1.53 Basic/Extended |

- The embedded block adds 3 new Extended part types (module, USB-C, USBLC6-2SC6):
  3 × $3.07 = **$9.21 per order**.
- About 95 solder joints, so $0.15 per board.
- Setup and stencil are paid anyway, because uone already has SMT parts.
- The 2-layer 100 × 100 mm PCB itself stays the same (about $2 for 5 boards).

**Extra cost per board compared with the plug-in DevKit:**

| Qty | Parts + joints | Extended feeders | Total | Per board |
|---|---|---|---|---|
| 5 | $30.55 | $9.21 | $39.76 | ≈ $7.95 |
| 10 | $61.10 | $9.21 | $70.31 | ≈ $7.03 |
| 50 | $305.50 | $9.21 | $314.71 | ≈ $6.29 |

For comparison, an official DevKitC-1 plus 2 × 22 headers, plugged in by hand:
- https://www.mouser.com/en/ProductDetail/Espressif-Systems/ESP32-S3-DevKitC-1-N8R8?qs=7D1LtPJG0i2PiuUUKucutQ%3D%3D
- https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-DEVKITC-1-N8R8/15295894

Embedding also frees the header area and lowers the stack height.

## Design notes for the sub-sheet

- **Power:** USB-C VBUS → AMS1117-3.3 → `+3V3` (10 µF in/out + 100 nF at the module).
  AMS1117 dropout is ~1.1 V, so VBUS must stay above ~4.4 V; the SGM2212 or AP2112K
  have lower dropout if that becomes a problem. F1 (1 A polyfuse to `+3V3_BUS`) is
  now fed by the on-board LDO, so the LDO current budget covers the module chain too.
- **USB-C:** 5.1 k pull-downs on CC1 and CC2 (sink). D+/D− to GPIO20/GPIO19 through the
  USBLC6-2SC6.
- **EN:** 10 k pull-up + 1 µF to GND (Espressif reset RC), RST button to GND.
- **BOOT:** button from GPIO0 to GND.
- **Strapping pins** 0, 3, 45, 46: leave as on the DevKit (uone already avoids them).
- **GPIO35–37** are used by the octal PSRAM on N16R8 / N8R8: keep them unconnected.
- **Antenna:** module antenna at the board edge, no copper (any layer) under it,
  keep-out per the Espressif design guidelines.
