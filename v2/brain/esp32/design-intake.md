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
| Audio DAC | Mutable Instruments Plaits v50 schematic (plaits_v50.pdf), p.4 "DAC and outputs" (IC5 PCM5100A) and p.5 (IC3 LD2981) | TL072 inverting output stage (and its 1 k series R, covered by R25/R26 2.2 k) omitted; jacks J9/J10 kept as two mono outputs J6 (L) / J7 (R). Desktop version (current): Shou Han PJ-313D TRS jacks, bottom side at the board edge, tip = signal, ring open. Eurorack version (later): the Plaits Thonkiconns, top side, tip + switch tied (JACKS.md); analog LDO fed from VBUS (5 V) instead of +12 V; digital DVDD on the board's AMS1117 +3V3 | User asked for "only the dac usable part"; no ±12 V on uone; output destination not decided (AUDIO_DAC.md) |
| MIDI IN / OUT | MIDI 1.0 Electrical Specification Update CA-033 (2014), 3.3 V sender and receiver figures; Electro-Smith Daisy Patch Rev4 schematic (MIDI section) | DIN-5 replaced by 3.5 mm TRS Type A (MMA RP-054) jacks J8 (IN) / J9 (OUT), PJ-313D like J6/J7; RA 33 Ω 0.5 W built from 3 × 100 Ω 1206 in parallel (33.3 Ω, 0.75 W); receiver H11L1 (PC900V not stocked at JLCPCB); Daisy's direct UART drive replaced by a 74LVC1G07 open-drain buffer (CA-033's assumed driver) with a 10 kΩ input pull-up; Daisy's Type B jumper pads omitted | User asked for Eurorack-style TRS MIDI with 3.3 V logic, 1 IN + 1 OUT beside the audio jacks; Basic parts for RA; see MIDI.md |

## calculations
| Ref | Quantity | Formula | Inputs and sources | Result | Chosen value | Margin |
|---|---|---|---|---|---|---|
| CC pull-downs | Rd | USB Type-C spec sink Rd | USB-C spec | 5.1 kΩ | 5.1 kΩ 1% | — |
| EN RC | τ | R·C | Espressif HW guidelines (10 k, 1 µF) | 10 ms | 10 kΩ / 1 µF | per guideline |
| Power LED | R | (3.3 − 2.0) / 1.3 mA | KT-0603R Vf ~2.0 V | 1 kΩ | 1 kΩ | ~1.3 mA |
| DAC output RC | f−3dB | 1 / (2π·R·C) | Plaits R11/C33 2.2 kΩ, 1 nF | ≈ 72 kHz | 2.2 kΩ / 1 nF | above audio band |
| U6 headroom | Vin − Vout | 5 − 3.3 | LD2981 dropout 375 mV @ 100 mA (JLCPCB/LCSC data) | 1.7 V | — | ample |
| R31–R33 (MIDI OUT RA) | Short-circuit dissipation | P = V² / R | Ring shorted to GND (any mono plug); 3.3 V, 33.3 Ω; CA-033 | 99 mA, 0.33 W | 3 × 100 Ω 1206 (0.25 W each) | 0.11 W each, 2.3× |
| R27 / U7 (MIDI IN) | Loop current | I = (Vs − Vf − Vol) / (RA + 220 Ω + RC) | H11L1 LED Vf ≈ 1.2 V; CA-033 3.3 V sender (33 + 10 Ω) and classic 5 V sender (220 + 220 Ω) | 7.6 mA (3.3 V sender), 5.5 mA (5 V sender) | 220 Ω, as CA-033 | H11L1 IF(on) ≤ 1.6 mA: > 3× |
| R28 (MIDI IN) | Output pull-up | I = 3.3 V / R | Daisy Patch Rev4 (270 Ω); H11L1 open-collector output | 12 mA when low | 270 Ω | H11L1 IO 50 mA max |

## electrical checks
| Block | Check | Inputs and sources | Result |
|---|---|---|---|
| Whole project | ERC (kicad-cli 10.0.9), 2026-12-19 | uone.kicad_sch + sub-sheets | 0 errors, 1 warning (SPI_MOSI one-pin net, legacy, accepted) |
| ESP32-S3 sheet | GPIO → net mapping vs. old DevKit U1 | netlist export | All 15 signal nets identical |
| ESP32-S3 sheet | Unconnected pins / orphans | validate_component_connections, find_orphan_items | none |
| Audio sheet | Unconnected pins / orphans / overlaps, 2026-12-20 | validate_component_connections, find_orphan_items, check_schematic_overlaps | none |
| Whole project | ERC (kicad-cli 10.0.9), 2026-12-20, after J6 | uone.kicad_sch + sub-sheets | 0 errors, 1 warning SPI_MOSI (accepted) |
| Root sheet | J6/J7 Thonkiconn swap, 2026-12-21: orphans / unconnected pins / overlaps, then ERC | find_orphan_items, validate_component_connections, check_schematic_overlaps, kicad-cli 10.0.9 | none / none / none; ERC 0 errors, 1 warning SPI_MOSI (accepted) |
| PCB | Update from schematic, 2026-12-21 | live KiCad IPC | old J6 (PJ-313D) removed; J6/J7 added on F.Cu at (174.5, 92) / (187, 92); pads S = GND, T + TN = AUDIO_OUT_L / AUDIO_OUT_R |
| Root sheet | Back to the desktop jacks, 2026-12-21: J6/J7 = PJ-313D (AudioJack3), R pins no-connect; orphans / unconnected pins / overlaps, then ERC | same tools | none / none / none; ERC 0 errors, 1 warning SPI_MOSI (accepted) |
| PCB | Update from schematic, 2026-12-21 | live KiCad IPC | Thonkiconn J6/J7 removed; PJ-313D J6/J7 on B.Cu, origins (192.94, 89.5) / (192.94, 101.5), rotation 180°; pads S = GND, T = AUDIO_OUT_L / AUDIO_OUT_R, R unconnected; S pads 1.8 mm and T pads 8.5 mm in from the edge |
| MIDI sheet | New `MIDI` sub-sheet, 2026-12-21: orphans / unconnected pins / overlaps; ESP32-S3 sheet orphans; ERC on the root | find_orphan_items, validate_component_connections, check_schematic_overlaps, run_erc | none / none / none; none; ERC 0 errors, 1 warning SPI_MOSI (accepted) |
| MIDI sheet | Net check, 2026-12-21 | get_net_components, get_component_nets | `MIDI_TX` = U1 pad 10 (GPIO17), R29, U8 pin 2; `MIDI_RX` = U1 pad 11 (GPIO18), R28, U7 pin 4; J8 ring → R27 → U7 pin 1, J8 tip → U7 pin 2; J8 sleeve → C23 only; J9 tip → R30 → U8 pin 4, J9 ring → R31–R33 → `+3V3`, J9 sleeve GND |
| PCB | Update from schematic + placement, 2026-12-21 | live KiCad IPC, check_clearance (courtyard) | 15 MIDI footprints added, all on B.Cu; J9 / J8 at (129.5, 34.5) / (141.5, 34.5), rotation −90°, next to J6/J7; no courtyard overlaps, smallest gap 0.42 mm (J9–R32); parts clear of the OLED module's back-side area (y ≥ 52.5) by 0.55 mm |

## sheet plans
| Sheet | Page size | Block | Members | Nets in | Nets out | Power | Flow position |
|---|---|---|---|---|---|---|---|
| esp32s3.kicad_sch | A3 | MCU | WROOM-1, USB-C, USBLC6-2SC6, AMS1117, buttons, LEDs, passives | — | SD_*, SPI_MISO_MCU, VBUS (hier.); I2C_*, SPI_CS/CLOCK/MOSI, DAC_BCK/LRCK/DIN (global) | +3V3, GND (global) | USB → LDO → module left-to-right |
| audio.kicad_sch | A4 | Audio DAC | PCM5100A, LD2981, FB1, 12 caps, 2 R | VBUS (hier.); DAC_BCK/LRCK/DIN (global) | AUDIO_OUT_L/R (hier.) | +3V3, GND (global); +3V3_A (local) | VBUS → LDO top-left; DAC centre; RC → outputs right |
| midi.kicad_sch | A4 | MIDI IN / OUT | J8, J9 (PJ-313D), H11L1, 74LVC1G07, 1N4148W, 7 R, 3 C | MIDI_TX (global) | MIDI_RX (global) | +3V3, GND (global) | IN top: jack → R → opto → MIDI_RX right; OUT bottom: MIDI_TX left → buffer → R → jack right |

## board decisions

## placement checkpoint

## layout physics
