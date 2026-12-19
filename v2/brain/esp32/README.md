# UONE — ESP32-S3 core module

Schematic for the v2 core board: ESP32-S3-DevKitC-1 + microSD + two I²C module
buses. The remaining `push8.kicad_sch` sheet and the `SPI_*` labels are the v1
track_strip bus and are **obsolete under v2** (every module is I²C now).

## Files

- `uone.kicad_sch` — root schematic (A3)
- `push8.kicad_sch` — local copy of `lib/push8.kicad_sch` (legacy, v1 bus)
- `sym-lib-table` / `fp-lib-table` — point at `../Espressif.*` and `../uMODULAR.pretty`
  (brain parts library, see `v2/brain/README.md`)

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

Same pin order on every module (`v2/ARCHITECTURE.md`).

Front end per connector:

- `J2` = `I2C-A` (strict: MIDI, CV/gate), `J3` = `I2C-B` (bulk: pots, LEDs)
- `D1` / `D2` `USBLC6-4SC6` — 4-line ESD array on SDA/SCL/IRQ
- `R15`–`R17` / `R18`–`R20` — 1.2 k pull-ups on SDA, SCL and IRQ, **on the
  brain only**; a module must never add its own
- no series resistor: the master drives the bus directly, a series R would only
  eat VOL margin (the slaves carry 100 Ω on their taps instead)

## Display

`J4` is a 2.42" 128x64 SSD1309 OLED, I²C version (AITEWIN ROBOT listing; same board
as QDtech/LCDwiki **MC242GX**). Footprint `uMODULAR:OLED_2.42in_SSD1309_128x64_Window`
is drawn from the
[MC242GX outline drawing](https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf)
(module 72 x 43 mm, iron frame 62.1 x 38.8 x 2.85 mm, active area 55.01 x 27.49 mm).
The footprint cuts a 57.5 x 29.4 mm window in the board (Edge.Cuts), the size of the
iron frame's opening. The module mounts on the back with the frame against the board,
so only the display shows through the front. Four M2 holes (2.2 mm) match the module's
68 x 39 mm hole pattern.

**Header:** the module ships with its header on the back, pointing away from this board.
Fit a 4-pin header from the module's **front** instead. Its 2.5 mm plastic spacer
roughly matches the 2.85 mm frame height. Module pin 5 (RES) is not fitted by default
and is not used: the module resets itself at power-up.

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | +3V3 |
| 3 | I2C_B_SCL |
| 4 | I2C_B_SDA |

- It is on **I²C-B** (the bulk bus), so frame updates (~1 KB each) don't add latency on I²C-A.
- It is powered from `+3V3`, not `+3V3_BUS`, so it doesn't use the cable chain's polyfuse budget.
- SSD1309 address is 0x3C by default (the datasheet writes it as 8-bit 0x78). Move the
  module's address resistor to the 0x7A side for 0x3D. No module on I²C-B may use it.
- It draws up to 52 mA (onboard 3.3 V regulator plus an SX1308 boost to ~12.6 V for the panel).
- The module carries its own SDA/SCL pull-ups (R2/R3 on its schematic) in parallel with
  R18/R19 (1.2 k). Remove them from the module if the bus sink current gets too high.

## Notes

- GPIO35–37 are unused, so an N16R8 (PSRAM) DevKitC is safe.
- Module footprints from `lib/` are still blank; only U1, J1, J2, J3 and J4 have
  footprints.
- The microSD is the Hirose DM3AT push-pull socket with card detect.
