# lib

Reusable uMODULAR schematic modules and third-party parts.

## Parts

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

The `uMODULAR` library here holds the track_strip parts. The brain project
`v2/brain/esp32/` is self-contained: its `components.kicad_sym` and its own
`components.pretty` (ESP32-S3-DevKitC, the 2.42" OLED, plus copies of the parts here) live
in that folder; see `v2/brain/esp32/README.md`. Changes to footprints here are not
picked up by the brain automatically — copy them over.

## Module sheets

The v2 sheets under `v2/` are copies of these. The copies in `v2/track_strip` split
the shared `SPI_CS` into `SPI_CS_LED` (595 RCLK) and `SPI_CS_BTN` (165 SH/LD);
the copies here still use one `SPI_CS`.
