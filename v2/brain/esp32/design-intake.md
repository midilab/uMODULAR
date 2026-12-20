# Design intake: uone (brain, ESP32-S3 embedded)

## scope
State: given — Source: user, 2026-12-19 (replace plug-in DevKitC-1 with embedded ESP32-S3)
- Functional blocks: ESP32-S3-WROOM-1-N16R8 MCU sub-sheet (`esp32s3.kicad_sch`), USB-C
  power/programming (native USB, no USB-UART bridge), 3V3 LDO, BOOT/RST buttons,
  power LED, WS2812B-2020 RGB status LED; microSD; two I²C module buses; legacy SPI
  (PUSH8 sheet); 2.42" OLED (I²C B); stereo I²S audio DAC sub-sheet (`audio.kicad_sch`,
  PCM5100A, Plaits-derived; user request 2026-12-20).
- Interfaces: USB-C (USB 2.0 FS device, 5 V sink), 2 × JST-PH 5-pin bus connectors,
  microSD, OLED 4-pin header, Wi-Fi/BLE via pre-certified module.

## rails
- VBUS: 5 V from USB-C; source limit = host port (500 mA USB 2.0 default, more from
  chargers). State: given — Source: user (one USB-C, native USB).
- +3V3: 3.3 V; continuous + peak ≤ ~1 A total (ESP32 ~0.5 A Wi-Fi peaks + OLED +
  bus chain); source AMS1117-3.3 (1 A); feeds F1 (1 A polyfuse) → +3V3_BUS.
  State: given — Source: user answer "up to ~1 A total", 2026-12-19.
  Note: 1 A at (5 − 3.3) V = 1.7 W in SOT-223 — needs copper area; VBUS ≥ 4.4 V for
  AMS1117 dropout.
- +3V3_A: 3.3 V analog rail for the DAC (U5 AVDD + CPVDD only); source LD2981ABU33
  (U6, 100 mA) from VBUS through ferrite FB1, as Plaits does from +12 V.
  State: decided — Source: Plaits v50 schematic p.5 (IC3), user choice of the Plaits DAC
  2026-12-20.

## fab
State: given — Source: user (JLCPCB)
- Fabricator and service tier: JLCPCB, Economic PCBA
- Capability source and retrieval date: https://jlcpcb.com/help/article/pcb-assembly-price, 2026-12-19

## stackup
State: decided — Source: existing board file (2 copper layers)
- 2-layer FR-4, 1.6 mm (JLCPCB default)
- Copper weight: 1 oz outer
- Ground: B.Cu ground pour; no copper under the module antenna (both layers)

## mechanical
State: given — Source: existing board
- 100 × 100 mm outline; module antenna at a board edge with Espressif keep-out;
  USB-C at a board edge; OLED window per J4 footprint.

## environment
State: hypothesis — confirm with user
- Indoor desktop/studio use, 0–40 °C, handled USB connector (ESD on USB lines).

## compliance
State: decided — Source: architecture choice (pre-certified WROOM module)
- Rely on module's FCC/CE modular approval; no other targets stated.

## assembly
State: given — Source: user (JLCPCB)
- JLCPCB SMT, top side; THT headers/connectors hand-soldered or JLCPCB manual assembly.

## test
State: decided — Source: architecture
- Program and debug over native USB (USB-Serial/JTAG, GPIO19/20); BOOT (GPIO0) and
  RST (EN) buttons for manual download mode.

## departures

## circuit departures
| Block | Baseline (document, revision, figure) | Departure | Reason and evidence |
|---|---|---|---|
| MCU + USB + power | Espressif ESP32-S3-DevKitC-1 v1.1 schematic (SCH_ESP32-S3-DevKitC-1_V1.1_20220413) | No CP2102N / UART USB port / auto-program transistors; single USB-C on native USB; AMS1117-3.3 instead of SGM2212-3.3; WS2812B-2020 instead of SK68XX-MINI; USBLC6-2SC6 instead of discrete LESD5D5 | User choice; native USB-Serial/JTAG flashes and resets; Basic/available JLCPCB parts (ESP32S3_EMBED.md) |
| Audio DAC | Mutable Instruments Plaits v50 schematic (plaits_v50.pdf), p.4 "DAC and outputs" (IC5 PCM5100A) and p.5 (IC3 LD2981) | TL072 inverting output stage omitted; jacks J9/J10 (two mono) replaced by one stereo TRS jack J6 (Shou Han PJ-313D, root sheet); analog LDO fed from VBUS (5 V) instead of +12 V; digital DVDD on the board's AMS1117 +3V3 | User asked for "only the dac usable part"; no ±12 V on uone; output destination not decided (AUDIO_DAC.md) |

## calculations
| Ref | Quantity | Formula | Inputs and sources | Result | Chosen value | Margin |
|---|---|---|---|---|---|---|
| CC pull-downs | Rd | USB Type-C spec sink Rd | USB-C spec | 5.1 kΩ | 5.1 kΩ 1% | — |
| EN RC | τ | R·C | Espressif HW guidelines (10 k, 1 µF) | 10 ms | 10 kΩ / 1 µF | per guideline |
| Power LED | R | (3.3 − 2.0) / 1.3 mA | KT-0603R Vf ~2.0 V | 1 kΩ | 1 kΩ | ~1.3 mA |
| DAC output RC | f−3dB | 1 / (2π·R·C) | Plaits R11/C33 2.2 kΩ, 1 nF | ≈ 72 kHz | 2.2 kΩ / 1 nF | above audio band |
| U6 headroom | Vin − Vout | 5 − 3.3 | LD2981 dropout 375 mV @ 100 mA (JLCPCB/LCSC data) | 1.7 V | — | ample |

## electrical checks
| Block | Check | Inputs and sources | Result |
|---|---|---|---|
| Whole project | ERC (kicad-cli 10.0.9), 2026-12-19 | uone.kicad_sch + sub-sheets | 0 errors, 1 warning (SPI_MOSI one-pin net, legacy, accepted) |
| ESP32-S3 sheet | GPIO → net mapping vs. old DevKit U1 | netlist export | All 15 signal nets identical |
| ESP32-S3 sheet | Unconnected pins / orphans | validate_component_connections, find_orphan_items | none |
| Audio sheet | Unconnected pins / orphans / overlaps, 2026-12-20 | validate_component_connections, find_orphan_items, check_schematic_overlaps | none |
| Whole project | ERC (kicad-cli 10.0.9), 2026-12-20, after J6 | uone.kicad_sch + sub-sheets | 0 errors, 1 warning SPI_MOSI (accepted) |

## sheet plans
| Sheet | Page size | Block | Members | Nets in | Nets out | Power | Flow position |
|---|---|---|---|---|---|---|---|
| esp32s3.kicad_sch | A3 | MCU | WROOM-1, USB-C, USBLC6-2SC6, AMS1117, buttons, LEDs, passives | — | SD_*, SPI_MISO_MCU, VBUS (hier.); I2C_*, SPI_CS/CLOCK/MOSI, DAC_BCK/LRCK/DIN (global) | +3V3, GND (global) | USB → LDO → module left-to-right |
| audio.kicad_sch | A4 | Audio DAC | PCM5100A, LD2981, FB1, 12 caps, 2 R | VBUS (hier.); DAC_BCK/LRCK/DIN (global) | AUDIO_OUT_L/R (hier.) | +3V3, GND (global); +3V3_A (local) | VBUS → LDO top-left; DAC centre; RC → outputs right |

## board decisions

## placement checkpoint

## layout physics
