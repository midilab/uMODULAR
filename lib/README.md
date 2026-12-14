# lib

Reusable uMODULAR schematic modules and third-party parts.

## Vendored parts

- `Espressif.kicad_sym` / `Espressif.pretty/ESP32-S3-DevKitC.kicad_mod` — copied from
  [espressif/kicad-libraries](https://github.com/espressif/kicad-libraries), only the
  `ESP32-S3-DevKitC` symbol and footprint. Licence: CC-BY-SA 4.0.
- `uMODULAR.kicad_sym` / `uMODULAR.pretty/` — project parts:
  - `PY32F003` (TSSOP20, pinout F1) symbol + footprint (from the PY32F003 datasheet V1.9;
    the F002A original is NRND and not pin-compatible)
  - `SW_Cherry_MX_tact_Dual` footprint: one pad set for a Cherry MX keyswitch or a
    6 mm tactile switch (geometry from the aciduino v1 board). Courtyard is notched
    for the LED pads that sit inside the switch body.
  - `LED_3mm_0805_Dual` footprint: one keyswitch LED position, populate either a
    3 mm THT LED (5.08 mm from key centre, in the Cherry MX LED bore) or an 0805
    SMD LED (7.8 mm from the centre; boards place the whole footprint rotated 180
    so the LED ends up above the key). Origin = key centre; no
    courtyard (the part lives inside the keyswitch envelope). Both variants carry
    a silk cathode bar, and the THT cathode pad is square.

The library nicknames used by the v2 projects are `Espressif` and `uMODULAR`.

## Module sheets

The v2 sheets under `v2/` are copies of these. The copies in `v2/track_strip` split
the shared `SPI_CS` into `SPI_CS_LED` (595 RCLK) and `SPI_CS_BTN` (165 SH/LD);
the copies here still use one `SPI_CS`.
