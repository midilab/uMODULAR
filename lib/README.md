# lib

Reusable uMODULAR schematic modules and third-party parts.

## Vendored parts

- `Espressif.kicad_sym` / `Espressif.pretty/ESP32-S3-DevKitC.kicad_mod` — copied from
  [espressif/kicad-libraries](https://github.com/espressif/kicad-libraries), only the
  `ESP32-S3-DevKitC` symbol and footprint. Licence: CC-BY-SA 4.0.
- `uMODULAR.kicad_sym` / `uMODULAR.pretty/` — project parts:
  - `PY32F002A` (TSSOP20) symbol + footprint (pinout from the PY32F002A datasheet V0.2)
  - `SW_Cherry_MX_tact_Dual` footprint: one pad set for a Cherry MX keyswitch or a
    6 mm tactile switch (geometry from the aciduino v1 board).

The library nicknames used by the v2 projects are `Espressif` and `uMODULAR`.

## Module sheets

The v2 sheets under `v2/` are copies of these. The copies in `v2/track_strip` split
the shared `SPI_CS` into `SPI_CS_LED` (595 RCLK) and `SPI_CS_BTN` (165 SH/LD);
the copies here still use one `SPI_CS`.
