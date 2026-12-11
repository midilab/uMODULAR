# UONE — ESP32-S3 core module

Schematic for the v2 core board: ESP32-S3-DevKitC-1 + microSD + one `lib/push8` module.

## Files

- `uone.kicad_sch` — root schematic (A3)
- `push8.kicad_sch` — local copy of `lib/push8.kicad_sch`
- `sym-lib-table` / `fp-lib-table` — point at `lib/Espressif.*`

## Power

Everything runs from **3.3 V**. The DevKitC 3V3 pin feeds the `+3V3` rail; the 5V pin is
left unconnected (power the board over USB). `PWR_FLAG` is fitted to `+3V3` and `GND`.

## Pin map

| Signal | ESP32-S3 pin | GPIO |
|---|---|---|
| `SD_CS` (DAT3) | 16 | 10 |
| `SD_MOSI` (CMD) | 17 | 11 |
| `SD_CLK` | 18 | 12 |
| `SD_MISO` (DAT0) | 19 | 13 |
| `SD_CD` (DET_B) | 20 | 14 |
| `SPI_CS` | 4 | 4 |
| `SPI_CLOCK` | 5 | 5 |
| `SPI_MOSI` | 6 | 6 |
| `SPI_MISO_MCU` | 7 | 7 |

`SD_*` uses SPI2/FSPI. The key/strip bus uses SPI3 through the GPIO matrix.
DET_A is tied to GND and DET_B has a 10 k pull-up, so a card reads low.

## Bus

External bus nets are global labels: `SPI_CLOCK`, `SPI_CS`, `SPI_MOSI` (out) and
`SPI_MISO` (in). The on-board PUSH8 is the **last** 74HC165 in the MISO chain:

```
track_strip SPI_MISO -> PUSH8 SPI_MISO_OUT (DS)
PUSH8 SPI_MISO (Q7)  -> 2k2 -> GPIO7
```

The Lib `SPI_MISO`/`SPI_MISO_OUT` names are from the module's point of view:
`SPI_MISO` is Q7 (output) and `SPI_MISO_OUT` is DS (chain input).

## Notes

- GPIO35–37 are unused, so an N16R8 (PSRAM) DevKitC is safe.
- Module footprints from `lib/` are still blank; only U1 and J1 have footprints.
- The microSD is the Hirose DM3AT push-pull socket with card detect.
