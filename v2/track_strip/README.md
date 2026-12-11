# TRACK_STRIP — 24 buttons + 24 LEDs

Schematic for one v2 track strip: `CTRL_STRIP (LED8 + PUSH8)` and
`MAIN_STRIP (PUSH16 + LED16)`, built from the sheets in `lib/`.

## Files

- `track_strip.kicad_sch` — root schematic (A3)
- `ctrl_strip.kicad_sch` — merged `LED8 + PUSH8` sheet
- `main_strip.kicad_sch` — merged `PUSH16 + LED16` sheet

## Chain

```
MOSI: SPI_MOSI -> CTRL_STRIP LED8 -> MOSI_MID
                  MOSI_MID -> MAIN_STRIP LED16 -> SPI_MOSI_OUT (next strip)

MISO: SPI_MISO_IN (next strip) -> CTRL_STRIP PUSH8 DS
      PUSH8 Q7 -> MISO_MID
                  MISO_MID -> MAIN_STRIP PUSH16 DS
      PUSH16 Q7 -> SPI_MISO (to brain)
```

`SPI_CLOCK` and `SPI_CS` are shared by both modules. Everything is 3.3 V.

The Lib `SPI_MISO`/`SPI_MISO_OUT` names are from the module's point of view:
`SPI_MISO` is Q7 (output) and `SPI_MISO_OUT` is DS (chain input). The same is true for
`SPI_MOSI` (SER input) / `SPI_MOSI_OUT` (QH' output), but those already read in chain order.

## Bus

Global labels: `SPI_CLOCK`, `SPI_CS`, `SPI_MOSI` in; `SPI_MISO` out.
Daisy-chain ports: `SPI_MOSI_OUT` (to the next strip) and `SPI_MISO_IN` (from the next strip).
The two merged sheets connect to each other through `MOSI_MID` and `MISO_MID`.

There is no physical bus connector yet. Because the strip is a root sheet with no
on-board clock/CS/MOSI source, ERC reports three "input pin not driven" errors on the
first 74HC165/595 of the clock/CS/MOSI chains. Those disappear once the bus connector
or a parent sheet is added.

## Notes

- Switch and LED `Value` fields keep their module-local names (`push1..push16`,
  `D1..D16`, etc.). Use chain order in firmware.
- Module footprints from `lib/` are still blank; assign them before starting the PCB.
