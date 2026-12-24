# Design intake: uone (brain, ESP32-S3 embedded)

## scope
State: given — Source: user, 2026-12-19 (replace plug-in DevKitC-1 with embedded ESP32-S3)
- Functional blocks: ESP32-S3-WROOM-1-N16R8 MCU sub-sheet (`esp32s3.kicad_sch`), USB-C
  power/programming (native USB, no USB-UART bridge), 3V3 LDO, BOOT/RST buttons,
  power LED, WS2812B-2020 RGB status LED; microSD; two I²C module buses; front-panel
  buttons (PUSH8 sheet: 74HC165 + 8 Alps SKHMQLE010 — D-pad, TRANSPOSE_1 / _2 / _3, SHIFT;
  user requests 2026-12-21 and 2026-12-23, `BUTTONS.md`); a smooth encoder
  for a jog-style knob, ENC1, on GPIO43 / GPIO3 (user request 2026-12-23, `ENCODERS.md`; the knob comes with the 3D front
  interface); a 4 × 4 step matrix of 16 buttons + 16 red LEDs
  (`pushled8.kicad_sch` × 2; user request 2026-12-22, `STEPS.md`); eight LEDs on a third 74HC595: the five jacks
  (two on the gate jack), the USB host port and the TRANSPOSE_3 button (`led8.kicad_sch`; user requests 2026-12-22 to 2026-12-24); 2.42" OLED (I²C B); stereo I²S audio DAC sub-sheet (`audio.kicad_sch`,
  PCM5100A, Plaits-derived; user request 2026-12-20); MIDI IN / OUT sub-sheet
  (`midi.kicad_sch`); Eurorack clock in + 2 gate outs sub-sheet (`gate.kicad_sch`;
  user request 2026-12-21; both gates on one stereo jack since 2026-12-24).
- Interfaces: USB-C power port (USB 2.0 FS device, 5 V sink) and USB-C host port (USB 2.0 FS host, 5 V source, 0.52 A;
  user requests 2026-12-23 and 2026-12-24, `USB_HOST.md`; one of the two uses the data pair at a time). Each has two
  connector places on the same nets, **fit one**: desktop J5 / J15 (back edge), rack J16 / J14 (front); 2 × JST-PH 5-pin bus connectors,
  microSD, OLED 4-pin header, Wi-Fi/BLE via pre-certified module.

## rails
- VBUS: 5 V from USB-C through Q2, or from the rack (J13 +12 V → U19 5.18 V → D43, ≈ 4.7 V; user request
  2026-12-23); source limit = host port (500 mA USB 2.0 default, more from
  chargers). State: given — Source: user (one USB-C, native USB).
- VBUS_HOST: 5 V for the host port (J15 / J14), from VBUS through U21 (SY6280AAC, limit 6800 / 13 k = 0.52 A), off at boot. On top of the
  board's own use: the power port needs a charger, not a computer port, when a controller is plugged in.
- ±12 V: rack only (J13), for the audio op-amp U18 and U19. Not present on USB.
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
State: decided — Source: existing board file (2 copper layers); confirmed by the user, 2026-12-22
- Departure: the RF module would call for 4 layers. Mitigation: certified module with its antenna
  off the board, GND pour on both faces with stitching vias, audio placed away from USB and Wi-Fi.
- 2-layer FR-4, 1.6 mm (JLCPCB default)
- Copper weight: 1 oz outer
- Ground: B.Cu ground pour; no copper under the module antenna (both layers)

## mechanical
State: given — Source: existing board; case rule from the user, 2026-12-21
- 100 × 100 mm outline; module antenna at a board edge with Espressif keep-out;
  USB-C at a board edge; OLED window per J4 footprint.
- All v2 boards: 100 × 100 mm, no screws or holes. Desktop case = two 3D-printed side rails
  gripping the left and right edges (`CASE.md`, `case/`). Rail engagement 3 mm; **4 mm part
  keep-out on the left and right edges, both faces** (Eurocard card-guide border 2.5 mm,
  Verotec KM6; + FDM margin). Marked by KO1 `CaseRail_KeepOut_4mm_100x100_uone`.
- uone exception (user, 2026-12-21): the left rail has an opening for the microSD (J1) and a
  closed pocket for the ESP32-S3 module + antenna (U1); the KO1 back strip has gaps there.
- uone exception (user, 2026-12-22): J4's OLED module reaches 1.94 mm from the right edge.
  It stays; the right rail has no bottom lip there, and KO1 has a gap.
- Rails hold the board 8 mm above the desk (user, 2026-12-22: as slim as is safe, now that J2 / J3
  are side-entry). Tallest back part 5.5 mm: do not place anything taller there.
- U1 moved inwards to (106.0, 110.635) (user, 2026-12-22) so that both rails can be 7 mm wide: the whole
  antenna is over the board, ending 0.3 mm inside the edge. Accepted departure from Espressif's "antenna
  outside the base board"; the main use of the device is not Wi-Fi. No copper on either face at x < 99.25,
  y 86.6–134.5 (U1's footprint rule area; also labelled on `Cmts.User`). No board notch.
- J5 (USB-C) moved to y = 37.9 (user, 2026-12-22): its mouth was 0.72 mm inside the board
  edge, now 0.25 mm outside.

## environment
State: hypothesis — confirm with user
- Indoor desktop/studio use, 0–40 °C, handled USB connector (ESD on USB lines).

## compliance
State: decided — Source: architecture choice (pre-certified WROOM module)
- Rely on module's FCC/CE modular approval; no other targets stated.

## assembly
State: given — Source: user (JLCPCB); front side added by user request 2026-12-21
- JLCPCB SMT. Back (B.Cu): everything except the front panel. Front (F.Cu): only the
  buttons SW1–SW8 and SW11–SW26, the LEDs D7–D22, D31–D36, D44 and D45, the encoder
  ENC1 (through-hole) and, on rack builds only, the vertical USB-C J14 / J16 and the Thonkiconns. The shift registers and their small parts
  moved to the back, below J2 / J3 (user, 2026-12-23).
- Two build variants from one board (user, 2026-12-23 / 24): desktop = PJ-313D + J5 / J15; rack = Thonkiconns + J16 / J14 + J13.
- THT headers/connectors hand-soldered or JLCPCB manual assembly.
- Open (user decision): two populated sides need JLCPCB **Standard** PCBA (+$57.83 per
  order over Economic, fee page 2026-10-22), or Economic for the back and the front parts
  hand-soldered (168 joints, plus 5 for ENC1; on a rack build also J14 / J16, 40 joints, with paste and hot air). See `BOM.md`.

## test
State: decided — Source: architecture
- Program and debug over native USB (USB-Serial/JTAG, GPIO19/20); BOOT (GPIO0) and
  RST (EN) buttons for manual download mode.

## departures

## circuit departures
| Block | Baseline (document, revision, figure) | Departure | Reason and evidence |
|---|---|---|---|
| MCU + USB + power | Espressif ESP32-S3-DevKitC-1 v1.1 schematic (SCH_ESP32-S3-DevKitC-1_V1.1_20220413) | No CP2102N / UART USB port / auto-program transistors; single USB-C on native USB; AMS1117-3.3 instead of SGM2212-3.3; WS2812B-2020 instead of SK68XX-MINI; USBLC6-2SC6 instead of discrete LESD5D5 | User choice; native USB-Serial/JTAG flashes and resets; Basic/available JLCPCB parts (ESP32S3_EMBED.md) |
| Audio DAC | Mutable Instruments Plaits v50 schematic (plaits_v50.pdf), p.4 "DAC and outputs" (IC5 PCM5100A) and p.5 (IC3 LD2981) | Two output paths since 2026-12-23: desktop = R25/R26 + 1 nF, 6.2 V zeners and 1 k, no op-amp; Eurorack = Plaits TL072 stage (TL072H, own 2.2 k / 1 nF from the DAC pins) on rack ±12 V. Jacks J9/J10 (two mono outputs) replaced by one dual footprint J6: PJ-313D or stereo Thonkiconn, and the fitted jack selects the path (JACKS.md); analog LDO fed from VBUS (5 V) instead of +12 V; digital DVDD on the board's AMS1117 +3V3 | User asked for "only the dac usable part"; later (2026-12-23) asked for a board that serves desktop or rack, transparent to whoever solders the jack |
| MIDI IN / OUT | MIDI 1.0 Electrical Specification Update CA-033 (2014), 3.3 V sender and receiver figures; Electro-Smith Daisy Patch Rev4 schematic (MIDI section) | DIN-5 replaced by 3.5 mm TRS Type A (MMA RP-054) jacks J8 (IN) / J9 (OUT), PJ-313D like J6; RA 33 Ω 0.5 W built from 3 × 100 Ω 1206 in parallel (33.3 Ω, 0.75 W); receiver H11L1 (PC900V not stocked at JLCPCB); Daisy's direct UART drive replaced by a 74LVC1G07 open-drain buffer (CA-033's assumed driver) with a 10 kΩ input pull-up; Daisy's Type B jumper pads omitted | User asked for Eurorack-style TRS MIDI with 3.3 V logic, 1 IN + 1 OUT beside the audio jacks; Basic parts for RA; see MIDI.md |
| Clock in / gate out | Clock in: Mutable Instruments Marbles v70 schematic p.3 "Inputs" (T/X clock inputs: 100 k series, 100 k base pull-down, 1N4148 clamp, MMBT3904, 10 k pull-up to 3.3 V). Gate out: Mutable Instruments Grids v02 schematic (74HC595 at 5 V → 1.0 k → jack) | Clock in: Marbles' normalization-probe resistor (R76 to the jack switch) omitted, the PJ-313D has no switch. Gate out: Grids' 5 V shift register replaced by a 3.3 → 5 V SN74LV1T34 buffer on VBUS per output, with a 100 k pull-down on its input (the GPIOs are the strapping pins 45/46); PJ-313D or Thonkiconn jacks; since 2026-12-24 both gates share one stereo jack J11 (tip = gate 1, ring = gate 2), J12 removed | uone has only 5 V and 3.3 V (no ±12 V for Marbles' op-amp outputs); 3.3 V ESP32 GPIOs; GPIO45/46 must be 0 at reset (ESP32-S3 datasheet v2.2, §3); see GATE.md |

| Front-panel buttons | Local `lib/push8.kicad_sch` (v1 ctrl16 74HC165 key reader: D0–D7 10 k pull-ups, CE to GND, Q7 → 2.2 k → MISO, DS chain-in pull-up) | Switch row rebuilt: 8 × Alps SKHMQLE010 on `Switch:SW_Push_Shielded`, with the frame terminal `SH` tied to GND (ESD path on a front panel); D-lines named `BTN_UP` … `BTN_TRANSPOSE` with local labels instead of long wires; /Q7 no-connect kept. Values unchanged | User request 2026-12-21 (D0–D3 = UP, DOWN, RIGHT, LEFT; D4 / D5 = DEC / INC; D6 / D7 = SHIFT / TRANSPOSE; since 2026-12-23 D4–D7 = TRANSPOSE_1 / _2 / _3, SHIFT); Alps catalog drawing No. 1 (ground terminal); `BUTTONS.md` |

## calculations
| Ref | Quantity | Formula | Inputs and sources | Result | Chosen value | Margin |
|---|---|---|---|---|---|---|
| CC pull-downs | Rd | USB Type-C spec sink Rd | USB-C spec | 5.1 kΩ | 5.1 kΩ 1% | — |
| EN RC | τ | R·C | Espressif HW guidelines (10 k, 1 µF) | 10 ms | 10 kΩ / 1 µF | per guideline |
| Power LED | R | (3.3 − 2.0) / 1.3 mA | KT-0603R Vf ~2.0 V | 1 kΩ | 1 kΩ | ~1.3 mA |
| DAC output RC | f−3dB | 1 / (2π·R·C) | Plaits R11/C33 2.2 kΩ, 1 nF | ≈ 72 kHz | 2.2 kΩ / 1 nF | above audio band |
| U6 headroom | Vin − Vout | 5 − 3.3 | LD2981 dropout 375 mV @ 100 mA (JLCPCB/LCSC data) | 1.7 V | — | ample |
| RN13, RN14 (buttons) | Current when pressed | I = 3.3 V / 10 kΩ | Alps SKHM rating 50 mA, 12 V DC | 0.33 mA | 10 kΩ (v1 push8) | 150× below the rating |
| U2 / R5 (push8) | Max SPI clock | TI SN74HC165 fclock(max) at 2 V and 4.5 V; RC = R5 · (pin + trace C ≈ 10 pF) | 5 MHz at 2 V, 25 MHz at 4.5 V (−40 to 85 °C); 2.2 kΩ | RC ≈ 22 ns | ≤ 4 MHz | below the 2 V limit; RC ≪ 125 ns half period |
| R31–R33 (MIDI OUT RA) | Short-circuit dissipation | P = V² / R | Ring shorted to GND (any mono plug); 3.3 V, 33.3 Ω; CA-033 | 99 mA, 0.33 W | 3 × 100 Ω 1206 (0.25 W each) | 0.11 W each, 2.3× |
| R27 / U7 (MIDI IN) | Loop current | I = (Vs − Vf − Vol) / (RA + 220 Ω + RC) | H11L1 LED Vf ≈ 1.2 V; CA-033 3.3 V sender (33 + 10 Ω) and classic 5 V sender (220 + 220 Ω) | 7.6 mA (3.3 V sender), 5.5 mA (5 V sender) | 220 Ω, as CA-033 | H11L1 IF(on) ≤ 1.6 mA: > 3× |
| R28 (MIDI IN) | Output pull-up | I = 3.3 V / R | Daisy Patch Rev4 (270 Ω); H11L1 open-collector output | 12 mA when low | 270 Ω | H11L1 IO 50 mA max |
| Q1 / R34 / R35 (CLOCK IN) | Switching threshold | Vin = Vbe + R34 · (Vbe / R35 + Ic / hFE) | Vbe 0.65 V; Ic = 3.3 V / R36 10 k = 0.33 mA; MMBT3904 hFE 100 typ., 40 min.; Doepfer: high > 3 V, low < 1 V | 1.6 V typ., 2.1 V worst; conduction starts ≈ 1.3 V | 100 k / 100 k / 10 k (Marbles) | 0.9 V below 3 V, 0.3 V above 1 V |
| D6 (CLOCK IN) | Base voltage at −12 V in | without D6: −12 · R35 / (R34 + R35); with D6: −Vf | MMBT3904 VEBO 6 V | −6 V without (at the limit); −0.7 V with, 113 µA in D6 | 1N4148W | 8.6× below VEBO |
| R39 / R40 (GATE OUT) | Clamp current when patched into ±12 V | I = (12 − 5 − 0.5) / 1 k and (12 − 0.5) / 1 k | SN74LV1T34 IOK ±20 mA (TI datasheet); Grids 1.0 k | 6.5 mA (+12 V), 11.5 mA (−12 V); 5 mA into a short | 1 kΩ | 1.7× at −12 V |
| U9 / U10 (GATE OUT) | Input high level | VIH(min) at VCC 4.5–5.5 V vs GPIO VOH | SN74LV1T34: VIH 2.03 V; ESP32-S3 VOH ≥ 0.8 · 3.3 V = 2.64 V | 0.61 V margin | SN74LV1T34 | works at any VBUS 1.6–5.5 V |
| RN3/4, RN7/8, RN15/16 (step and jack LEDs) | LED current | I = (3.3 − Vf) / R | KT-0603R Vf 1.8–2.4 V | 0.9–1.5 mA, ≈ 1.4 mA typ.; 22 mA for the 16 step LEDs, 11 mA for the 8 LEDs on U17 | 1 kΩ | 13× below the 20 mA test current; ≈ 11 mA per 74HC595 |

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
| Root sheet | Audio out to one stereo jack, 2026-12-21: J7 and its wires/labels deleted; J6 ring no-connect removed, ring wired to `AUDIO_OUT_R`; orphans / unconnected pins / overlaps, then ERC | find_orphan_items, validate_component_connections, check_schematic_overlaps, run_erc | none / none / none; ERC 0 errors, 1 warning SPI_MOSI (accepted) |
| PCB | Update from schematic + J7 removal, 2026-12-21 | live KiCad IPC | J6 pads S = GND, R = `AUDIO_OUT_R`, T = `AUDIO_OUT_L`; J7 footprint deleted; J6 kept at the user's position (168, 34.5), rotation −90°, B.Cu; follow-up dry run: no changes |
| Gate sheet | New `Gate` sub-sheet, 2026-12-21: orphans / unconnected pins / overlaps; ESP32-S3 and root orphans; ERC on the root | find_orphan_items, validate_component_connections, check_schematic_overlaps, run_erc | none / none / none; none / none; ERC 0 errors, 1 warning SPI_MOSI (accepted) |
| Gate sheet | Net check, 2026-12-21 | kicad-cli netlist export | `CLOCK_IN` = U1 pad 23 (GPIO21), Q1 C, R36; `GATE_1` = U1 pad 26 (GPIO45), R37, U9 pin 2; `GATE_2` = U1 pad 16 (GPIO46), R38, U10 pin 2; J10 T → R34 → base node (R35, D6 K, Q1 B); U9 / U10 pin 4 → R39 / R40 → J11 / J12 T; U9 / U10 VCC + C25 / C26 on `/VBUS`; J10–J12 S = GND, R unconnected |
| PCB | Update from schematic + placement, 2026-12-21 | live KiCad IPC, check_clearance (courtyard) | 16 footprints added and flipped to B.Cu; U1 pads 16 / 23 / 26 reassigned; J10 / J11 / J12 at (108 / 120 / 132, 34.5), rotation −90°; small parts in rows y = 47.8 / 50.8 under their jacks; no courtyard overlaps, smallest gap 0.45 mm (U9–J11); clear of U7 (1.44 mm) and of the OLED back-side area (y ≥ 52.5) |
| PCB | Jack reorder + front labels, 2026-12-21 | live KiCad IPC, check_clearance (courtyard), run_drc (saved board), kicad-cli F.SilkS render | Order from the USB side: J5 181, J6 168, J8 MIDI IN 156, J9 MIDI OUT 144, J10 CLOCK IN 132, J11 GATE OUT 1 120, J12 GATE OUT 2 108 (J8↔J9 and J10↔J12 swapped, their small parts moved under them); no courtyard overlaps, smallest gap 0.27 mm (Q1–R34/R35); 7 F.SilkS labels (1.0 mm text, y = 40.3) + filled triangles (y = 38.2–39.3) between the jacks' peg holes; DRC: no violation on F.SilkS. Remaining DRC items predate this change: unrouted nets; 0.2 mm thermal vias in the WROOM-1 footprint (min hole 0.3 mm); footprint silk at the board edge / over pads |

| Board | User shift of the top-edge jack row, 2026-12-21 (after commit d10e08e) | get_component_list (live) | J5 178.68, J6 165.68, J8 153.68, J9 141.68, J10 129.68, J11 117.68, J12 105.68 (−2.32 mm in x); their small parts and front labels moved with them. Docs updated to these positions |
| PUSH8 sheet | Rebuild, 2026-12-21: stale v1 symbols (refs "SW?/R?/U?" from `umodular_libs`) re-annotated and deleted, 20 symbols re-placed (U2, C3, R5–R14, SW1–SW8); GND hierarchical labels on SW pins 2 / SH, `BTN_*` labels on SW pin 1 and on U2 D0–D7; /Q7 no-connect; LCSC / MPN / Manufacturer / Function fields | find_orphan_items, check_schematic_overlaps, run_erc (root) | none / none; ERC 0 errors, 1 warning SPI_MOSI (accepted, now reserved for led8) |
| PUSH8 sheet | Net check, 2026-12-21 | kicad-cli netlist export | `BTN_UP` = SW1-1, R8, U2-11; `BTN_DOWN` = SW2-1, R9, U2-12; `BTN_RIGHT` = SW3-1, R10, U2-13; `BTN_LEFT` = SW4-1, R11, U2-14; `BTN_DEC` = SW5-1, R12, U2-3; `BTN_INC` = SW6-1, R13, U2-4; `BTN_SHIFT` = SW7-1, R14, U2-5; `BTN_TRANSPOSE` = SW8-1, R6, U2-6; SW1–8 pins 2 and SH, U2-8, U2-15, C3-1 on GND; pull-ups, R7, U2-16, C3-2 on `+3V3`; `SPI_CS` = U1-4 / U2-1; `SPI_CLOCK` = U1-5 / U2-2; Q7 → R5 → `SPI_MISO_MCU` = U1-7; DS = R7 (`SPI_MISO`) |
| PCB | Update from schematic + placement, 2026-12-21 | live KiCad IPC, get_component_pads, run_drc (saved board) | 20 footprints added, all on F.Cu: D-pad SW1–SW4 around (107.5, 74.35), pitch 8 mm; SW5 / SW6 (103.5 / 111.5, 95); SW7 / SW8 (136.435 / 165.185, 95); U2 (124.5, 109) r180 with R / C columns at x = 118.6 / 130.4. DRC: 3 new errors `courtyards_overlap` J4 ↔ SW3 / SW7 / SW8 (J4's front courtyard covers the whole module; shrinking it awaits user approval), new silk warnings (0603 reference texts in the U2 cluster; one "REF**" text per switch from Konnect's legacy `fp_text`). No clearance or electrical errors from push8 |
| Root sheet / PCB | Case-rail keep-out KO1, 2026-12-21: symbol `uMODULAR:CaseRail_KeepOut` placed on the root sheet, Update PCB (only KO1 added), KO1 centred at (142.94272, 84.49632), DRC with live sync | update_pcb_from_schematic, set_component_placements, run_drc | KO1 ↔ J4 courtyard overlaps (2: front and back), the expected OLED conflict; no overlap with U1 or J1 (gaps); 1 new parity warning, KO1 "Exclude from BOM" differs between footprint and symbol. No other new items |
| Case rails | Fit check against the full current board, 2026-12-22 | `case/build_rails.py` + `case/uone_board.py` (kicad-cli 10.0.9 GLB, Blender 5.3.1 BVH) | No part touches a rail; closest: J4 OLED module 1.31 mm (right), J1 1.54 / U1 1.90 mm (left); J2 / J3 9.9 mm above the desk with 16 mm rails |
| Step rows | New `pushled8.kicad_sch` × 2 (SO-16 shift registers), 2026-12-22: ERC on the root, orphans, overlaps, net check | run_erc, find_orphan_items, check_schematic_overlaps, kicad-cli netlist export | ERC 0 errors, 1 warning (`LED_CHAIN_2` one-pin net, the free chain end, accepted; the SPI_MOSI warning is gone); none / none; every row's BTN / LEDQ / LED nets and both chains as in `STEPS.md` |
| PCB | Step rows placed, 2026-12-22 | live KiCad IPC, run_drc (live sync) | 51 footprints added on F.Cu, no existing part moved; no new courtyard, clearance or edge errors except U11 / U13 / U14 inside J4's front courtyard (18 J4 overlaps, was 15; the module is on the back); 12 U1 drill sizes as before |
| PUSH8 sheet / PCB | Same arrangement as the step rows (user request), 2026-12-22: R6, R8–R14 replaced by arrays RN13 / RN14 (C29718); U2, C3, R5, R7 moved between SW7 and SW8 | run_erc, find_orphan_items, kicad-cli netlist export, run_drc (live sync) | ERC 0 errors, 1 warning (`LED_CHAIN_2`, accepted); every `BTN_*` net = switch pin 1 + array pin + U2 input; no clearance or edge errors; 12 J4 front-courtyard overlaps (was 18), 12 U1 drill sizes as before |
| Case rails | Model rebuilt with the step rows and the new PUSH8 layout, 2026-12-22 | `case/build_rails.py` | All 152 footprints in the scene, none missing a 3D model; no part touches a rail; same closest parts (J4 1.31 mm, J1 1.54 mm, U1 1.90 mm); rail STLs unchanged |
| Jack LEDs | New `led8.kicad_sch` (U17, RN15, RN16, C33, D31–D36) at the end of the LED chain, 2026-12-22: ERC, orphans, overlaps, Update PCB, placement, DRC | run_erc, find_orphan_items, check_schematic_overlaps, update_pcb_from_schematic (live IPC), run_drc (saved board) | ERC 0 errors, 2 warnings, both the free chain end `LED_CHAIN_3` (accepted); 10 footprints added on F.Cu, no existing part changed; 4 new J4 front-courtyard overlaps (16 in all; the module is on the back), 12 U1 drill sizes as before; no clearance errors |
| PCB | PUSH8 group (U2, RN13, RN14, C3, R5, R7) and jack-LED group (U17, RN15, RN16, C33) swapped (user request, routing), 2026-12-22 | set_component_placements (live IPC), run_drc (saved board) | PUSH8 now between INC and SHIFT, jack LEDs between SHIFT and TRANSPOSE; nets unchanged; still 16 J4 courtyard overlaps and 12 U1 drill sizes, no other errors |
| PCB / case rails | U1 moved 4 mm by the user; C4, C7–C9, R23, D4, U3, C5, C6, F1, D1, D2, R15–R20, J2, J3 moved +4 mm in x to follow it; both rails 7 mm, 2026-12-22 | set_component_placements (live IPC), run_drc (live sync), `case/build_rails.py` | No clearance errors; 14 courtyard overlaps: 13 J4 as before, 1 new KO1 ↔ U1 (U1's courtyard includes its antenna clear area; no body conflict); 12 U1 drill sizes as before; no part touches a rail, U1 0.95 mm |
| PCB / case rails | U1 and its nearby parts moved a further +2.36 mm by the user; U3, C5, C6, F1, D1, D2, R15–R20, J2, J3 moved +2.36 mm in x to restore the 3.8 mm lane beside U1; RST / BOOT labels redrawn above SW9 / SW10; antenna note added on `Cmts.User`, 2026-12-22 | set_component_placements (live IPC), run_drc (live sync), `case/build_rails.py` | No clearance errors; same 14 courtyard overlaps and 12 U1 drill sizes; no part touches a rail, J1 1.54 mm, U1 1.86 mm |
| PCB / case rails | Dual jacks, op-amp stage and rack power placed, 2026-12-23 | update_pcb_from_schematic, flip_component, set_component_placements (live IPC), run_drc, `case/build_rails.py` | 202 footprints; no new DRC errors; no part touches a rail; J13 left out of the desktop model (rack only, too tall); rail STLs unchanged |
| PCB / case rails | 4 × 4 step matrix, new left column, shift registers on the back, 2026-12-23 | flip_component, set_component_placements (live IPC), run_drc (live sync), `case/build_rails.py` | 69 parts moved, 29 of them flipped to the back; nets unchanged; no new DRC errors; no part touches a rail, same closest parts as before; rail STLs unchanged |
| PUSH8 / LED8_JACKS sheets, PCB | Buttons FUNCTION_1 / FUNCTION_2 renamed SHIFT / TRANSPOSE (nets `BTN_SHIFT`, `BTN_TRANSPOSE`; older rows here use the new names); D44 (USB-C) and D45 (TRANSPOSE) added on U17 QG / QH, 2026-12-23 (user request) | run_erc, kicad-cli netlist comparison, update_pcb_from_schematic, set_component_placements, update_footprints_from_library (live IPC), run_drc, `case/build_rails.py` | ERC 0 errors, the 2 accepted `LED_CHAIN_3` warnings; only the renamed and the two new LED nets differ; 204 footprints, no existing part moved; SW1–SW8 refreshed from the library (courtyard notch for the LED, pads unchanged); DRC: same 26 errors as before; no part touches a rail, rail STLs unchanged |
| esp32s3 / led8 sheets, PCB | Front USB host port added, 2026-12-23 (user request): J14, U20–U22, R58–R62, C48–C50; `USB_HOST_SEL` / `USB_HOST_EN` on GPIO47 / 48; D44 now marks J14 | run_erc, kicad-cli netlist comparison, update_pcb_from_schematic, flip_component, set_component_placements (live IPC), run_drc, `case/build_rails.py` | ERC: the 2 accepted `LED_CHAIN_3` warnings; 216 footprints; DRC: the 26 earlier errors + 2 inside J14's own footprint (peg hole to its GND pads 0.42 mm, rule 0.5 mm); no part touches a rail |
| Root / esp32s3 sheets, PCB | Encoder ENC1 (Alps EC12E24104A6), R63–R66, C51, C52 added, 2026-12-23 (user request): `ENC_A` / `ENC_B` on GPIO43 / GPIO3 instead of the two PUSH8 inputs planned earlier the same day; SW5 / SW6 parked below the board | run_erc, kicad-cli netlist comparison, update_pcb_from_schematic, flip_component, set_component_placements (live IPC), run_drc, `case/build_rails.py` | ERC: the 2 accepted `LED_CHAIN_3` warnings; only the encoder nets are new; 223 footprints; DRC: the same 28 errors as before, a few more silkscreen warnings from overlapping back references; no part touches a rail |
| PUSH8 / LED8_JACKS sheets, PCB / case rails | D4–D7 renamed TRANSPOSE_1 / _2 / _3, SHIFT (nets `BTN_TRANSPOSE_1` … `BTN_SHIFT`, `LED_TRANSPOSE_3`; older rows here use the old names); encoder between the D-pad and these buttons; SW5 / SW6 back on the board, 2026-12-23 (user request) | run_erc, find_orphan_items, check_schematic_overlaps, kicad-cli netlist comparison, update_pcb_from_schematic, set_component_placements (live IPC), run_drc (live sync), `case/build_rails.py` | ERC: the 2 accepted `LED_CHAIN` warnings; only the renamed nets differ; 223 footprints, 20 moved; DRC: the 28 earlier errors + 1 more J4 courtyard overlap (ENC1, 0.2 mm; the module itself is 0.5 mm away on the back); no part touches a rail; `uone_rail_left.stl` changed (antenna pocket 1.5 mm lower) |
| PCB | Step buttons SW11–SW26 turned 90° clockwise, 2026-12-23 (user request) | set_component_placements (live IPC), run_drc (live sync), saved-file comparison, `case/build_rails.py` | Only the rotation of these 16 parts changed; DRC: 25 errors, 4 fewer (matrix row 2 no longer overlaps J4's courtyard), nothing new except silkscreen warnings (LED names over the button outlines); no part touches a rail; rail STLs unchanged |
| gate / led8 / esp32s3 sheets, PCB, case model | Both gates on stereo jack J11, J12 removed; second connector per USB port (J15 host, J16 power); connectors re-ordered with their circuits; D31–D36 / D44 re-assigned left to right, 2026-12-24 (user request) | run_erc, find_orphan_items, check_schematic_overlaps, kicad-cli netlist comparison, update_pcb_from_schematic, set_component_placements (live IPC), run_drc (live sync), saved-file comparison, `case/build_rails.py` | ERC: the 2 accepted `LED_CHAIN` warnings; only the planned nets differ; 224 footprints, 52 moved, no side or footprint changed; every pad matches the schematic; DRC: the 25 earlier errors + 2 inside J16's own footprint (peg hole to its GND pads, as J14); no part touches a rail; rail STLs unchanged |
| Root / esp32s3 sheets, PCB, case model | Bus pin 3 split by port, 2026-12-24 (user request): net `I2C_A_IRQ` renamed `I2C_A_SYNC` (GPIO15, now an output); C53, C54 (100 nF, `+3V3_BUS` to GND) at J2 and J3 for long cables; bus note on the root sheet rewritten and moved off the Gate sheet; `I2C-A SYNC` / `I2C-B IRQ` on the back silk, drawn as shapes | run_erc, kicad-cli netlist comparison, update_pcb_from_schematic, flip_component, set_component_placements, import_svg_logo (live IPC), run_drc (live sync), `case/build_rails.py` | ERC: the 2 accepted `LED_CHAIN` warnings; only the renamed net and the 2 capacitors differ; 226 footprints, none moved; DRC: no new errors, 2 more overlapping back references; no part touches a rail; rail STLs unchanged |

## sheet plans
| Sheet | Page size | Block | Members | Nets in | Nets out | Power | Flow position |
|---|---|---|---|---|---|---|---|
| esp32s3.kicad_sch | A3 | MCU | WROOM-1, 4 × USB-C (two per port, fit one), 2 × USBLC6-2SC6, FSUSB42MUX, SY6280AAC, AMS1117, buttons, LEDs, passives | — | SD_*, SPI_MISO_MCU, VBUS (hier.); I2C_*, SPI_CS/CLOCK/MOSI, DAC_BCK/LRCK/DIN (global) | +3V3, GND (global) | USB → LDO → module left-to-right |
| audio.kicad_sch | A4 | Audio DAC | PCM5100A, LD2981, FB1, 12 caps, 2 R | VBUS (hier.); DAC_BCK/LRCK/DIN (global) | AUDIO_OUT_L/R (hier.) | +3V3, GND (global); +3V3_A (local) | VBUS → LDO top-left; DAC centre; RC → outputs right |
| eurorack.kicad_sch | A4 | Rack power + audio stage | J13, 3 × B5819W, TPS54202, TL072H, ferrite, 10 µH, 14 C, 10 R | DAC_OUTL/R (hier.) | VBUS, RACK_OUT_L/R (hier.); RACK_5V (global) | ±12 V (local), GND (global) | Power top, op-amp rows below, left to right |
| midi.kicad_sch | A4 | MIDI IN / OUT | J8, J9 (PJ-313D), H11L1, 74LVC1G07, 1N4148W, 7 R, 3 C | MIDI_TX (global) | MIDI_RX (global) | +3V3, GND (global) | IN top: jack → R → opto → MIDI_RX right; OUT bottom: MIDI_TX left → buffer → R → jack right |
| push8.kicad_sch | A4 | Front-panel buttons | 74HC165, 8 × SKHMQLE010, 2 × 4 × 10 k arrays, 10 k, 2.2 k, 100 nF | SPI_CS, SPI_CLOCK; sheet pin `SPI_MISO_OUT` = DS chain in (root net `SPI_MISO`, R7 pull-up) (hier.) | sheet pin `SPI_MISO` = Q7 via R5 (root net `SPI_MISO_MCU`, GPIO7) (hier.) | VCC = +3V3, GND (hier.) | Switch row top; 74HC165 left, pull-up arrays right |
| gate.kicad_sch | A4 | Clock in / gate out | J10, J11 (PJ-313D or Thonkiconn), MMBT3904, 1N4148W, 2 × SN74LV1T34, 7 R, 2 C | VBUS (hier.); GATE_1, GATE_2 (global) | CLOCK_IN (global) | +3V3, GND (global) | CLOCK IN top: jack left → R → NPN → CLOCK_IN right; GATE OUT 1 / 2 below: GATE_x left → buffer → R → J11 tip / ring right |
| pushled8.kicad_sch (× 2) | A4 | Step row | 74HC165D, 74HC595D, 8 × SKHMQLE010, 8 × KT-0603R, 4 arrays, 10 k, 2 × 100 nF | BTN_CHAIN_IN, LED_CHAIN_IN (hier.); SPI_CLOCK, SPI_CS, SPI_CS2, LED_OE (global) | BTN_CHAIN_OUT, LED_CHAIN_OUT (hier.) | +3V3, GND (global) | Switches and LEDs top; 74HC165 left, 74HC595 right |
| led8.kicad_sch | A4 | Jack, USB HOST and TRANSPOSE_3 LEDs | 74HC595D, 8 × KT-0603R, 2 × 4 × 1 k arrays, 100 nF | LED_CHAIN_IN (hier.); SPI_CLOCK, SPI_CS2, LED_OE (global) | LED_CHAIN_OUT (hier.) | +3V3, GND (global) | LEDs top; 74HC595 left, arrays right |

## board decisions

## placement checkpoint
State: **reopened 2026-12-24** by the new connector order and the second USB-C places (before that by the USB host port, the encoder and the turned step buttons); waiting for the user's review. The layout before it was accepted
the same day (after review in KiCad and Blender).
- **New connector order, 2026-12-24 (user request):** left to right MIDI OUT, MIDI IN, CLOCK IN, GATE OUT 1/2, AUDIO, USB HOST, USB
  POWER, each with its own small parts. J5, J10, U4 and Q2 did not move. The host port has its horizontal connector J15 beside J5 and its
  vertical one J14 below it; the power port got the vertical J16 below J5. D44 (USB host LED) sits beside D36 (audio LED) above J6, like the
  two gate LEDs above J11 (user, same day; it was below the host port at first). Positions: `README.md`.
  - Estimated signal length (without GND and `+3V3`): 5004 → 4916 mm. MIDI IN is about 44 mm shorter and the USB pair to U1 about
    13 mm; audio is a few mm longer.
  - U21 is turned 90° so that it clears the peg holes of J14 and J16 (0.88 mm from its pads).
- **Step buttons turned, 2026-12-23 (user request):** SW11–SW26 turned 90° clockwise about their own centres (90° → 0°).
  Lands now left and right; the LEDs did not move. SW1–SW8 were not turned.
- **Encoder and left column, 2026-12-23 (user request):** ENC1 on the front with its shaft at (113.6, 100.75), centred under the
  D-pad and between matrix rows 1 and 2. TRANSPOSE_1 / _2 / _3 at row 3, SHIFT at row 4, D45 on TRANSPOSE_3. ENC1 is
  through-hole, so on the back U1 moved 1.5 mm down with D4 / C9, SW10 (BOOT) moved to (113.6, 89.2), and C4, C7, C8, R23,
  R63–R66, C51 and C52 were placed around its pins and tabs. The left case rail's antenna pocket follows U1.
- **USB host port, 2026-12-23 (user request):** J14 on the front directly below J5, D44 moved below it (178.68, 51.0), label
  `USB HOST`. 11 new parts on the back, behind and right of J14. Moved to make room: D39, D40, R21, R22, R57, Q2.
  U20 uses the datasheet's land pattern (0.30 mm pads) instead of KiCad's MSOP-10 (0.35 mm), to keep the 0.2 mm clearance.
- **New front layout, 2026-12-23 (user request):** step buttons as a 4 × 4 matrix below the display, in equal cells as
  wide as its window; SHIFT / TRANSPOSE under the D-pad at matrix rows 1 / 2; DEC / INC between rows 3 and 4; the six shift
  registers with 23 small parts moved to the back, below J2 / J3 (user: "if the six chips dont fit nicely move to the
  back"). The left column is at x = 113.6, so that no button pad touches U1's GND holes. 69 parts moved, no net
  changed. DRC: same 26 errors as before (13 J4, 1 KO1 ↔ U1, 12 U1 drills). Positions: `STEPS.md`, `BUTTONS.md`.
- **Accepted trade-offs:** the J2 / J3 cables run over the chips; the last matrix column is in front of U5 / U18, so the GND
  copper there is no longer unbroken (routing note in `README.md`).
- **Dual jacks and rack parts, 2026-12-23 (user request):** 40 parts added, all on the back; J6 replaced and J8–J12
  changed to the dual footprints at the same positions. 35 parts moved: D31–D36, U7, C22, R28, D5 and the small
  parts behind the jacks. Six jack labels moved to y = 53.0. DRC: same 26 errors as before (13 J4 and
  1 KO1 ↔ U1 courtyards, 12 U1 drills); more silkscreen warnings from overlapping back references. No net differences from the schematic.
- **Open:** routing; 1:1 paper test of the dual footprint with both real jacks.

Earlier passes, 2026-12-22 (user request):
- **Held by the user:** J1–J3, J5, J6, J8–J12, U1, the front SW and D LEDs.
  Also left in place: J4 (display), KO1, and the front shift registers with their arrays.
- **Moved:** 70 back-side parts, by circuit (table in `README.md`). On the front, C27–C30 and
  R44 were only turned 180°, so the signal pad or `+3V3` pad faces the chip.
- **Second pass, same day:** the user moved SW9, SW10, D3 and R24 above U1. Then SW9 / SW10 swapped
  (RST left, BOOT right, as U1's pins), D3 / R24 moved to their left to free the SD lane, D4 / C9
  moved under U1's pin 31. The cable lane is now empty. DRC: same 28 errors.
- **Third pass, same day (user request):** step rows moved up (y = 108.2 / 121.4) and their shift
  registers to the bottom edge (y = 130.5), for 3.2 mm of label space above every button. 51 front
  parts moved, nets unchanged. DRC: 25 errors (13 J4 front courtyard, 12 U1 drills), none new.
- **Checks (first pass):** live KiCad IPC; 75 parts changed, no other; nets and sides unchanged. DRC: same
  28 errors as before (16 J4 front courtyard, 12 U1 0.2 mm drills), no new ones. No part in
  the rail strips. More silkscreen warnings, from reference texts in the tighter groups.
- **Estimated signal length** (without GND and `+3V3`): 4880 → 4280 mm.
- **Trade-off:** U5 is not at J6. The gap under the jacks is 6.25 mm high and the chip needs
  7 mm; the only spot big enough is behind the USB connector.

## layout physics
