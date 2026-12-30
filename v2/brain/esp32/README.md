# brain (v2) — ESP32-S3 core board (`uone`)

The v2 brain: the board that sits at the start of the I²C module chain. It carries the
MCU (ESP32-S3-WROOM-1-N16R8 module, embedded on the `ESP32-S3` sub-sheet), the SD card, the two module buses, a 2.42" OLED
front-panel display, a stereo I²S audio DAC (`Audio` sub-sheet), MIDI IN / OUT on
3.5 mm TRS jacks (`MIDI` sub-sheet), a Eurorack clock input and two gate outputs on one stereo jack
(`Gate` sub-sheet), USB-C ports for power and for USB controllers, eight front-panel buttons on a 74HC165 (`PUSH8` sub-sheet), and a
4 × 4 matrix of 16 buttons + 16 LEDs for steps, tracks and mutes (`PUSHLED8_ROW1`, `_ROW2`), an LED for each 3.5 mm jack
(`LED8_JACKS`), and a smooth encoder for a jog-style knob (ENC1). 100 x 100 mm.

## Files

| Path | What it is |
|---|---|
| `uone.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | KiCad project, root schematic (A3) and board |
| `esp32s3.kicad_sch` | `ESP32-S3` sub-sheet (A3): WROOM-1 module, USB power port and USB host port (two connectors each, fit one), 3V3 LDO, BOOT/RST, power and RGB LEDs |
| `audio.kicad_sch` | `Audio` sub-sheet (A4): PCM5100A stereo DAC with its own analog 3.3 V LDO, the DAC section of Mutable Instruments Plaits |
| `eurorack.kicad_sch` | `Eurorack` sub-sheet (A4): rack power input (±12 V, 12 V → 5 V converter) and the Plaits op-amp output stage, used only with the Eurorack audio jack |
| `midi.kicad_sch` | `MIDI` sub-sheet (A4): MIDI IN (H11L1 opto) and MIDI OUT (74LVC1G07 buffer) on TRS Type A jacks, CA-033 3.3 V values |
| `gate.kicad_sch` | `Gate` sub-sheet (A4): Eurorack CLOCK IN (NPN level shifter, Mutable Marbles circuit) and two 0 / +5 V GATE OUTs on one stereo jack (SN74LV1T34 buffer + 1 kΩ each) |
| `push8.kicad_sch` | `PUSH8` sub-sheet (A4): 74HC165 reading the 8 front-panel buttons (D-pad, TRANSPOSE_1 to _3, SHIFT), Alps SKHMQLE010 |
| `pushled8.kicad_sch` | 8 buttons + 8 LEDs (A4), used twice: `PUSHLED8_ROW1` (matrix rows 1–2), `_ROW2` (rows 3–4) |
| `led8.kicad_sch` | `LED8_JACKS` sub-sheet (A4): 74HC595 at the end of the LED chain, LEDs of the five jacks (two on the gate jack), the USB host port and the TRANSPOSE_3 button |
| `ESP32S3_EMBED.md` | Research and JLCPCB cost for embedding the ESP32-S3 (replaces the plug-in DevKitC-1) |
| `AUDIO_DAC.md` | Research on I²S DACs / codecs, the chosen Plaits-derived design and its JLCPCB cost |
| `MIDI.md` | MIDI research: UART choice, TRS Type A, receiver comparison, circuit values and JLCPCB cost |
| `GATE.md` | Eurorack clock in / gate out research: Doepfer levels, five praised modules compared, chosen circuits, pins and JLCPCB cost |
| `USB_HOST.md` | The USB-C host port for MIDI keyboards and controllers, and which USB-C connectors to fit on a desktop or rack build: circuit, firmware steps, power, placement, limits |
| `JACKS.md` | The dual jack footprint (solder a desktop PJ-313D or a Eurorack Thonkiconn) and the output jack research |
| `BUTTONS.md` | Front-panel button research (Pocket Operator Alps SKHM), the push8 circuit, button map, placement and JLCPCB cost |
| `STEPS.md` | Step matrix: Pocket Operator LED research, circuit, chain order, firmware, placement and JLCPCB cost |
| `DIRECTIONAL.md` | Research on directional / joystick + encoder parts (a later upgrade of the D-pad) |
| `ENCODERS.md` | The jog-style encoder ENC1: compared parts, circuit, pins, firmware notes, placement and knob |
| `JOG-WHELL.md` | Research on a real mini jog wheel (bearing + magnet): the space, the options that fit, and links to every jog wheel found (not built) |
| `CASE.md` | Desktop case research and design: 3D-printed side rails, the 4 mm left / right keep-out rule for every v2 board, uone's SD opening, antenna pocket and OLED relief, printing; and uone's top case with its buttons and dial |
| `case/` | Blender files for the cases: `build_rails.py` (side rails), `build_top.py` (desktop top case), `build_rack.py` (Eurorack 3U front), `uone_board.py` (loads the current uone board and checks the fit), their `.blend` files, print files (STL) and preview renders |
| `BOM.md` | Full parts list with prices, PCB and JLCPCB assembly costs, and the total per board for 5, 10 and 50 boards |
| `design-intake.md` | Design requirements record (rails, fab, assembly…) |
| `components.kicad_sym` | The project's symbol library (nicknames `Espressif` and `uMODULAR` in `sym-lib-table`, same file): vendored Espressif `ESP32-S3-DevKitC` symbol (CC-BY-SA 4.0) and `CaseRail_KeepOut` (KO1, the case-rail keep-out marker) |
| `components.3dshapes/` | 3D models (STEP) for the parts KiCad's library has none for: OLED module, PJ-313D, stereo Thonkiconn, SKHM, TS-1187A, JST PH SMD, USB-C (horizontal J5 / J15 and vertical J14 / J16), 1812 polyfuse, WS2812B-2020, the EC12E encoder, and a draft knob for it (not used yet). Simple shapes for fit checks and renders, made by `make_models.py` (the command is in the file). If you run *Update Footprints from Library* with 3D models on J2, J3, J5, J14, F1, D4, SW9, SW10 or ENC1, KiCad puts its own missing path back |
| `components.pretty/` | The project's footprint library (nickname `uMODULAR` in `fp-lib-table`): `ESP32-S3-DevKitC` (Espressif, CC-BY-SA 4.0), `OLED_2.42in_SSD1309_128x64_Window_TopHeader` (used) and `OLED_2.42in_SSD1309_128x64_Window` (dual header, kept for later), `Jack_3.5mm_ShouHan_PJ-313D_Horizontal` (J6, J8–J11, drawn from the Shou Han datasheet), `SW_Alps_SKHM_6.2x6.5mm` (SW1–SW8, SW11–SW26, from the Alps catalog drawing), `CaseRail_KeepOut_4mm_100x100` (any v2 board) and `CaseRail_KeepOut_4mm_100x100_uone` (KO1, with the SD / antenna gaps), and copies of the `lib/uMODULAR.pretty` parts (`PY32F003_TSSOP-20`, `SW_Cherry_MX_tact_Dual`, `LED_3mm_0805_Dual`) |
| `sym-lib-table` / `fp-lib-table` | Project library tables, all paths `${KIPRJMOD}/…` so the folder is self-contained |

The symbol library nicknames are `Espressif` and `uMODULAR` (both the file `components.kicad_sym`); the footprint library nickname is `uMODULAR` (folder `components.pretty`).

## Board layout

- Outline 100 x 100 mm.
- The **front** has only the display (J4), 24 buttons (SW1–SW8, SW11–SW26), the 24 LEDs (D7–D22,
  D31–D36, D44, D45), the vertical USB-C connectors of a rack build (J14, J16) and the encoder (ENC1). Everything else sits on the **back** (B.Cu), the shift registers included (since 2026-12-23).
- The front is the panel face. Left column, top to bottom: D-pad, encoder (`ENCODERS.md`) beside matrix rows 1 and 2,
  TRANSPOSE_1 / _2 / _3 at row 3, SHIFT at row 4 (`BUTTONS.md`). On the right: the display window, with the 4 × 4 step matrix below it, exactly as
  wide as the window (`STEPS.md`).
- The OLED window is cut in the board itself (Edge.Cuts inside J4's footprint).
- No screws or holes: the board is held by two 3D-printed side rails (`CASE.md`). Keep the
  left and right 4 mm free of parts on both faces. KO1 (`CaseRail_KeepOut_4mm_100x100_uone`,
  at the board centre) marks the strips with courtyards, so DRC flags any part in them. On
  uone the left back strip has gaps for the microSD (J1) and the ESP32 antenna (U1), where
  the left rail has an SD opening and an antenna pocket, and the right strips have one for the OLED module (J4).

## Components

| Ref | Part | Value / rating | Footprint | Notes |
|---|---|---|---|---|
| U1 | Espressif **ESP32-S3-WROOM-1-N16R8** (LCSC C2913202) | 16 MB flash, 8 MB octal PSRAM | `RF_Module:ESP32-S3-WROOM-1` | On the `ESP32-S3` sub-sheet. GPIO35–37 (PSRAM) left unconnected. Antenna must sit at a board edge with Espressif's keep-out. |
| J5 | HRO **TYPE-C-31-M-12** (C165948) | USB-C 16P, USB 2.0 | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | `USB POWER` port, back edge (**desktop build**). Power and native USB (GPIO19/20, USB-Serial/JTAG). R21/R22 5.1 kΩ on CC1/CC2 (sink). |
| J16 | G-Switch **GT-USB-7051A** (C2843970) | USB-C 16P, vertical, 10.5 mm high | `Connector_USB:USB_C_Receptacle_G-Switch_GT-USB-7051x` | `USB POWER` port, front (**rack build**). Same nets as J5: **fit J5 or J16, never both**. |
| J15 | HRO **TYPE-C-31-M-12** (C165948) | as J5 | same as J5 | `USB HOST` port, back edge (**desktop build**), beside J5. For keyboards and controllers. See `USB_HOST.md`. |
| U4 | **USBLC6-2SC6** (C2827654) | 2-line USB ESD | `Package_TO_SOT_SMD:SOT-23-6` | On D+/D−, rail pin on VBUS. |
| J14 | G-Switch **GT-USB-7051A** (C2843970) | USB-C 16P, vertical, 10.5 mm high | `Connector_USB:USB_C_Receptacle_G-Switch_GT-USB-7051x` | `USB HOST` port, front (**rack build**). Same nets as J15: **fit J15 or J14, never both**. |
| U20 | onsemi **FSUSB42MUX** (C11355) | USB 2.0 switch, MSOP-10 | `uMODULAR:MSOP-10_3x3mm_P0.5mm_onsemi_846AP` | Back side. Connects the S3's USB pair to the power port J5 / J16 (default) or the host port J15 / J14. C50 100 nF. |
| U21 | Silergy **SY6280AAC** (C55136) | 5 V switch, 0.52 A limit | `Package_TO_SOT_SMD:SOT-23-5` | Back side. The host port's 5 V, off at boot. R60 13 kΩ sets the limit; C48 10 µF in, C49 22 µF out. |
| U22 | **USBLC6-2SC6** (C2827654) | as U4 | same as U4 | Back side. ESD protection for the host port. |
| R58, R59 / R61, R62 | Resistor | 56 kΩ / 100 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Back side. The host port's CC pull-ups / pull-downs that keep the host port off at boot. |
| U3 | **AMS1117-3.3** (C6186) | 1 A LDO, SOT-223 | `Package_TO_SOT_SMD:SOT-223-3_TabPin2` | VBUS → `+3V3`. C5 10 µF in, C6 22 µF out. |
| SW9, SW10 | XKB **TS-1187A-B-A-B** (C318884) | 5.1 x 5.1 mm tact | `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A` | SW9 = RST (EN to GND), SW10 = BOOT (GPIO0 to GND). EN has R23 10 kΩ + C4 1 µF. |
| D3 | **KT-0603R** red LED (C2286) | 0603 | `LED_SMD:LED_0603_1608Metric` | Power LED on `+3V3` through R24 1 kΩ. |
| D4 | **WS2812B-2020** (C52917434) | addressable RGB, 3.3–5.3 V | `LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm` | Status LED on GPIO38 (`RGB_DIN`), powered from `+3V3`, C9 100 nF. |
| C7, C8 | Capacitor | 10 µF 0805, 100 nF 0603 | | Module `3V3` decoupling. |
| J1 | Hirose **DM3AT-SF-PEJM5** | microSD, push-pull, card detect | `Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5` | SPI mode on SPI2/FSPI. |
| J2 | JST **S5B-PH-SM4-TB** (LCSC C265104) | 5-pin, 2.0 mm, side entry, SMD | `Connector_JST:JST_PH_S5B-PH-SM4-TB_1x05-1MP_P2.00mm_Horizontal` | I²C-A bus (strict: MIDI, CV/gate). |
| J3 | JST **S5B-PH-SM4-TB** (LCSC C265104) | 5-pin, 2.0 mm, side entry, SMD | same as J2 | I²C-B bus (user input: buttons, pots; also the display). |
| J4 | 2.42" 128x64 **SSD1309 OLED**, I²C (generic 2.42OLED-IIC, dual header; top row used) | 3.3 V, 52 mA max | `uMODULAR:OLED_2.42in_SSD1309_128x64_Window_TopHeader` | See [OLED display](#oled-module-details-j4). |
| D1, D2 | ST **USBLC6-4SC6** | 4-line ESD array | `Package_TO_SOT_SMD:SOT-23-6` | One per bus connector, on SDA, SCL and pin 3 (SYNC / IRQ); rail pin on `+3V3_BUS`. |
| F1 | Polyfuse (PTC) | 1 A hold | `Fuse:Fuse_1812_4532Metric` | Between `+3V3` and the cable rail `+3V3_BUS`. Part number not chosen yet. |
| R1–R4 | Resistor | 10 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Pull-ups to `+3V3` on `SD_CS`, `SD_MOSI`, `SD_MISO`, `SD_CD`. |
| KO1 | Case-rail keep-out marker (no part) | 4 mm strips, left and right | `uMODULAR:CaseRail_KeepOut_4mm_100x100_uone` | No pads; excluded from BOM and position files; courtyards on both faces. See `CASE.md`. |
| R15–R17 | Resistor | 1.2 kΩ, 0603 | same | Pull-ups to `+3V3_BUS` on I²C-A SDA, SCL, SYNC. |
| R18–R20 | Resistor | 1.2 kΩ, 0603 | same | Pull-ups to `+3V3_BUS` on I²C-B SDA, SCL, IRQ. |
| C1 | Capacitor | 100 nF, 0603 | `Capacitor_SMD:C_0603_1608Metric` | `+3V3` decoupling. |
| C53, C54 | Capacitor | 100 nF, 0603 | same | `+3V3_BUS` to GND, one per bus connector, for long cables (`ARCHITECTURE.md`). |
| C2 | Capacitor | 4.7 µF, 0805 | `Capacitor_SMD:C_0805_2012Metric` | `+3V3` bulk. |
| U5 | TI **PCM5100APWR** (C131154) | stereo DAC, 32-bit / 384 kHz, 100 dB, 2.1 Vrms ground-centred | `Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm` | On the `Audio` sub-sheet. Hardware mode, no MCLK (PLL from BCK). See [Audio](#audio). |
| U6 | ST **LD2981ABU33TR** (C221514) | 100 mA low-noise LDO, SOT-89 | `Package_TO_SOT_SMD:SOT-89-3` | VBUS → FB1 → `+3V3_A` (DAC analog rail). C20 22 µF in, C21 10 µF out. |
| FB1 | Murata **BLM18PG121SN1D** (C14709) | 120 Ω @ 100 MHz, 0603 | `Inductor_SMD:L_0603_1608Metric` | Ferrite between VBUS and U6. |
| C10–C19 | Capacitors | 10 µF / 100 nF / 2.2 µF / 1 nF | 0805 / 0603 | U5 decoupling (DVDD, AVDD, CPVDD), charge pump CAPP–CAPM and VNEG 2.2 µF, LDOO 100 nF, output RC 1 nF. |
| R25, R26 | Resistor | 2.2 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Output RC with C18/C19 (≈ 72 kHz), as in Plaits. |
| J6 | Shou Han **PJ-313D** (C668608) **or** stereo Thonkiconn | 3.5 mm stereo TRS jack, no switch | `uMODULAR:Jack_3.5mm_Dual_PJ-313D_Thonkiconn_SplitTR` | Audio out; **the fitted jack selects the path** (see [Audio](#audio)). Desktop jack: tip = `AUDIO_OUT_L`, ring = `AUDIO_OUT_R`, sleeve = GND. On the root sheet. **Bottom side** (B.Cu) at the top board edge: the footprint origin is the jack's front face, on the board outline; the barrel overhangs 2.5 mm. Thonkiconn (front side): tip = `RACK_OUT_L`, ring = `RACK_OUT_R`. See `JACKS.md`. |
| J8, J9 | Shou Han **PJ-313D** (C668608), ×2 | 3.5 mm TRS jack; PJ-313D or Thonkiconn, same signals | `uMODULAR:Jack_3.5mm_Dual_PJ-313D_Thonkiconn` | **J8 = MIDI IN, J9 = MIDI OUT**, TRS Type A (tip = DIN 5, ring = DIN 4, sleeve = DIN 2). On the `MIDI` sheet. Bottom side, top board edge (J9 x = 105.68, J8 x = 117.68). See [MIDI](#midi). |
| U7 | onsemi **H11L1SR2M** (C20082) | Schmitt-trigger opto, 3.0–15 V, SMDIP-6 | `Package_DIP:SMDIP-6_W9.53mm` | MIDI IN receiver. R27 220 Ω in, D5 1N4148W reverse, R28 270 Ω pull-up, C22 100 nF. |
| U8 | Nexperia **74LVC1G07GW** (C282345) | open-drain buffer, SOT-353 | `Package_TO_SOT_SMD:SOT-353_SC-70-5` | MIDI OUT driver. R29 10 kΩ pull-up on its input, C24 100 nF. |
| R30, R31–R33 | Resistor | 10 Ω / 3 × 100 Ω, 1206 | `Resistor_SMD:R_1206_3216Metric` | MIDI OUT RC (tip) and RA = 33.3 Ω 0.75 W (ring), CA-033 3.3 V values. |
| C23 | Capacitor | 100 nF, 0603 | `Capacitor_SMD:C_0603_1608Metric` | MIDI IN sleeve to GND (RF only; no DC path, per CA-033). |
| J10, J11 | Shou Han **PJ-313D** (C668608), ×2 | 3.5 mm TRS jack; PJ-313D or Thonkiconn, same signals | `uMODULAR:Jack_3.5mm_Dual_PJ-313D_Thonkiconn` | **J10 = CLOCK IN** (tip = signal, ring not connected), **J11 = GATE OUT 1/2, stereo** (tip = gate 1, ring = gate 2); sleeve = GND on both. On the `Gate` sheet. Bottom side, top board edge (J10 x = 129.68, J11 x = 141.68). See [Clock and gates](#clock-and-gates). |
| SW1–SW8 | Alps **SKHMQLE010** (C139767), ×8 | 6.2 x 6.5 x 3.1 mm tact, 1.57 N, 300 000 cycles, ground terminal | `uMODULAR:SW_Alps_SKHM_6.2x6.5mm` | Front side. SW1–SW4 = UP / DOWN / RIGHT / LEFT, SW5–SW7 = TRANSPOSE_1 / _2 / _3, SW8 = SHIFT. The Pocket Operator's SKHM family. `SH` (frame) to GND. See [Buttons](#buttons). |
| ENC1 | Alps **EC12E24104A6** (C351237) | encoder without clicks, 24 pulses per turn, 20 mm shaft | `Rotary_Encoder:RotaryEncoder_Alps_EC12E_Vertical_H20mm` | Front side, through-hole, for a plastic knob up to 22 mm. See `ENCODERS.md`. |
| R63, R64 / R65, R66 / C51, C52 | Resistor / resistor / capacitor | 5.1 kΩ / 1 kΩ / 10 nF, 0603 | `Resistor_SMD:R_0603_1608Metric`, `Capacitor_SMD:C_0603_1608Metric` | Back side. ENC1's pull-ups, series resistors and filters, for A / B. |
| U2 | Nexperia **74HC165D,653** (C5613) | 8-bit PISO shift register, SO-16 | `Package_SO:SOIC-16_3.9x9.9mm_P1.27mm` | Back side. On the `PUSH8` sheet: PL = `SPI_CS`, CP = `SPI_CLOCK`, Q7 → R5 2.2 kΩ → `SPI_MISO_MCU`, CE to GND, C3 100 nF. |
| RN13, RN14 | UNI-ROYAL **4D03WGJ0103T5E** (C29718), ×2 | 4 × 10 kΩ array | `Resistor_SMD:R_Array_Convex_4x0603` | Back side. SW1–SW8 pull-ups to `+3V3` (pressed = 0), same part as the step matrix. |
| R7 | Resistor | 10 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Back side. Pull-up on U2's chain-in DS. |
| R5 | Resistor | 2.2 kΩ, 0603 | same | Back side. In series with U2's Q7, on the button data line. |
| SW11–SW26 | Alps **SKHMQLE010** (C139767), ×16 | as SW1–SW8 | `uMODULAR:SW_Alps_SKHM_6.2x6.5mm` | Front side. Step buttons 1–16, left to right, top to bottom. See `STEPS.md`. |
| D7–D22 | **KT-0603R** red LED (C2286), ×16 | 0603, ≈ 1.4 mA | `LED_SMD:LED_0603_1608Metric` | Front side. Step LEDs, one under each step button. |
| D31–D36, D44, D45 | **KT-0603R** red LED (C2286), ×8 | as D7–D22 | same | Front side. Jack LEDs above the 3.5 mm jacks, at the board edge: one each, two on the gate jack. D44 is the USB host LED, beside the audio LED above J6; D45 is on the TRANSPOSE_3 button (SW7). See `STEPS.md`. |
| U11, U13 | Nexperia **74HC165D,653** (C5613) | as U2 | `Package_SO:SOIC-16_3.9x9.9mm_P1.27mm` | Back side. Step buttons 1–8 (U11) and 9–16 (U13), chained into U2. |
| U12, U14 | Nexperia **74HC595D,118** (C5947) | 8-bit SIPO shift register, SO-16 | same | Back side. Step LEDs 1–8 (U12) and 9–16 (U14). |
| U17 | Nexperia **74HC595D,118** (C5947) | as U12 | same | Back side. Jack, USB HOST and TRANSPOSE_3 LEDs, last in the LED chain. |
| RN1, RN2, RN5, RN6 | UNI-ROYAL **4D03WGJ0103T5E** (C29718) | 4 × 10 kΩ array | `Resistor_SMD:R_Array_Convex_4x0603` | Back side. Step button pull-ups. |
| RN3, RN4, RN7, RN8, RN15, RN16 | 4 × 1 kΩ array (C20197) | 1 kΩ | same | Back side. Step LED resistors; RN15 / RN16 for the LEDs on U17. |
| R41, R42, R44 | Resistor | 10 kΩ, 0603 | `Resistor_SMD:R_0603_1608Metric` | Back side. Pull-ups on the two button-chain inputs and on `LED_OE`. |
| C27–C30, C33 | Capacitor | 100 nF, 0603 | `Capacitor_SMD:C_0603_1608Metric` | Back side. One per step shift register; C33 for U17. |
| Q1 | **MMBT3904** (C20526) | NPN, SOT-23 | `Package_TO_SOT_SMD:SOT-23` | CLOCK IN level shifter: R34 100 kΩ in, R35 100 kΩ base to GND, D6 1N4148W clamp, R36 10 kΩ pull-up to `+3V3`. |
| U9, U10 | TI **SN74LV1T34DCKR** (C78541) | 3.3 → 5 V single buffer, SC-70-5 | `Package_TO_SOT_SMD:SOT-353_SC-70-5` | GATE OUT drivers on VBUS. R37/R38 100 kΩ pull-downs on the inputs, R39/R40 1 kΩ to J11 tip / ring, C25/C26 100 nF. |

**Connector order and front labels (user, 2026-12-24).** Along the top edge, left to right seen from the front:

| Front label | Connector | x (mm) | LED |
|---|---|---|---|
| `MIDI OUT` | J9 | 105.68 | D31 |
| `MIDI IN` | J8 | 117.68 | D32 |
| `CLOCK IN` | J10 | 129.68 | D33 |
| `GATE OUT 1/2` | J11 | 141.68 | D34 (gate 1), D35 (gate 2) |
| `AUDIO L/R` | J6 | 153.68 | D36 |
| `USB HOST` | J15 on the back edge or J14 on the front | 166.07 | D44, beside D36 above the audio jack |
| `USB POWER` | J5 on the back edge or J16 on the front | 178.68 | – |

- **From behind, a desktop user sees the reverse order:** `USB POWER` is at the far left, `USB HOST` next to it.
- **Fit one connector per USB port:** the horizontal ones (J5, J15) on a desktop build, the vertical ones (J16, J14) on a
  rack build. The vertical ones are at y = 46.5, right below the horizontal ones.
- **Labels:** F.SilkS, 1.0 mm text, each with a small filled triangle pointing at the edge. The 3.5 mm jacks' labels sit just
  below the Thonkiconn holes (text centre y = 53.0), so they stay readable with either jack; their triangle is inside the
  drawn barrel circle (y = 44.0–44.9). The USB labels are above the vertical connectors (y = 38.8).

The bus pull-ups sit **on the brain only**; modules never add their own
(`../../ARCHITECTURE.md`).

### Back-side placement (2026-12-24)

Connectors, the front buttons and LEDs, the module U1 and the display stay where the user put
them. The other parts sit with their own circuit:

| Group | Where (x, y in mm) | Why |
|---|---|---|
| U4, R21, R22 | below J5, behind J16 (177–181, 43–51) | ESD clamp and CC resistors of the power port, close to both of its connectors |
| U22, R58, R59 | below J15, behind J14 (164–168, 43–51) | ESD clamp and CC resistors of the host port, close to both of its connectors |
| U20, U21, R60–R62, C48–C50 | between the two ports (162–175, 38–52) | USB switch in the middle, close to both ESD clamps. U21 has its 5 V input capacitor and its limit resistor beside its pins |
| U3, C5, C6, F1 | between U1 and J2 (126.9, 103–120) | Short `+3V3` to the module and to the bus fuse; far from the audio |
| C8, C7, C4, R23 | above U1's pins 1–4 (99–106, 99–102) | Module decoupling and the EN delay |
| D3, R24, SW9 (RST), SW10 (BOOT) | above U1, y = 86–96 | Close to the module; RST on the EN pin's side. BOOT is above the encoder's pins, its label beside it |
| D4, C9 | below U1's pin 31 (112.8, 124.3) | 3 mm from the `RGB_DIN` pin |
| R63–R66, C51, C52 | behind ENC1, below its pins (111.3 and 115.9, 95–100) | Pull-ups and filters at the encoder |
| C1, C2, R1–R4 | beside J1's contacts | Card supply and pull-ups |
| D1, R15–R17 / D2, R18–R20 | left of J2 / between J2 and J3 | ESD and pull-ups next to the bus pins, out of the cables' way |
| C53 / C54 | right of J2 / right of J3 (152.5, 111.1) and (172, 111.7) | On the GND and `+3V3_BUS` side of each connector; the strip behind the pins belongs to the OLED module |
| R29, U8, C24, R30–R33 | both sides of J9 (97–114, 47–51) | MIDI OUT buffer and resistors at the jack |
| R27, D5, C23 | both sides of J8 (115, 48) and (124, 37–42) | MIDI IN series resistor, clamp and RF capacitor at the jack |
| R34–R36, Q1, D6 | left of J10 | CLOCK IN level shifter at the jack |
| R37–R40, U9, U10, C25, C26 | left of J11 (131–140, 47–52) | Two equal rows, gate 1 above gate 2, each in signal order; the capacitors are at the VCC pins |
| R25, C18, R45, D37, D38 / R26, C19, R46, D39, D40 | both sides of J6 (143–161, 36–51) | The desktop output filter and DAC protection end the long trace at the jack |
| Q2, R57 | right of J5 (186.5, 36–40) | USB / rack switch next to the USB connector |
| J13 | below J9 / J8 (97–118, 52–62) | Rack power cable, away from the audio. It is about 9 mm tall: not for boards in the desktop rails |
| D41 | left of J9 (99.5, 44.0) | Polarity diode for the rack's +12 V, above J13 |
| U19, L1, C40–C45, R55, R56 | between J13 and J1 (97–112, 62–70) | Compact 5 V converter, far from the DAC and 16 mm above the antenna area |
| D43 | beside J1 (117, 83.4) | On the way from the converter to `VBUS` |
| U7, C22, R28 | between J13 and C2 (112–120, 62–78) | MIDI IN optocoupler, with its output towards U1 |
| U18, R47–R54, C34–C39, C46, C47 | above U5 (170–185, 102–112) | Op-amp stage at the DAC outputs; left channel on the left, right channel on the right |
| D42, FB2 | above FB1 (187, 102–108) | ±12 V entry to the op-amp |
| U2, U11–U14, U17, RN1–RN8, RN13–RN16, C3, C27–C30, C33, R5, R7, R41, R42, R44 | below J2 / J3 (123–169, 116–134) | Shift registers right behind the step matrix, as a 3 × 2 grid with their arrays between them (user, 2026-12-23) |
| U5, U6, FB1 and their capacitors | lower right corner (170–189, 107–128) | At least 65 mm from the Wi-Fi antenna and from the USB connector |

**J2 / J3 cables:** they leave downwards, over the shift registers. Keep y = 112.0–115.8 (x = 130–170) free of
parts for the plugs, and place nothing taller than the SO-16 chips (1.75 mm) below that strip.

> **⚠ Before routing: keep the ESP32 antenna area empty.** No tracks, vias, copper pour or parts, on
> **either face**, from the left board edge to **x = 99.25**, between **y = 88.1 and 134.5**.
>
> - U1's antenna sits over the board there. Copper under it costs far more Wi-Fi / Bluetooth range than
>   the board material does.
> - U1's footprint has a rule area that blocks it, so DRC reports violations and the GND pour stays out.
>   Don't delete it, and don't route around U1 on that side. If U1 moves, the area moves with it.
> - The area is also labelled on the board, on the `User.Comments` layer (not printed).
> - Just outside it, use solid GND with plenty of stitching vias.
> - Source: placement option 4 in Espressif's
>   [module placement guide](https://www.espressif.com/sites/default/files/documentation/esp-wroom-02_pcb_design_and_module_placement_guide_0.pdf)
>   (measured on an ESP-WROOM-02).

**Routing notes:**

- **Audio out:** U5 pins 6 / 7 go up, then through the free strip x = 181–185 above y = 111, under the
  display to R25 / R26. Keep both traces together with GND beside them, and cross the USB pair only once,
  at a right angle.
- **Rack audio:** `RACK_OUT_L` / `_R` go from R53 / R54 (y = 102.7) up under the display to J6's Thonkiconn pins.
- **±12 V:** from D41 and J13 (upper left) across to D42 / FB2 (right side). Keep both lines away from the audio
  outputs, and cross them only at a right angle.
- **5 V converter:** keep the `BUCK_SW` copper small, on the back only, with solid GND in front of it.
- **Under the Thonkiconn barrels:** no front copper within 1.8 mm of (jack x, 44.2).
- **Under the D-pad:** no front tracks or vias within 2 mm of (113.6, 74.35). The pivot pin of the top case
  touches the board there (`CASE.md`).
- **`VBUS` for the audio regulator:** its own branch from J5 down the right side to FB1.
- **I²S (BCK, LRCK, DIN):** the old path on the back (y = 122–126) is now taken by the shift registers. Use the
  free strip between J2 / J3 and the chips (back, y = 112.0–115.8, x = 130–170), or the front between
  matrix rows 2 and 3. Keep the lines away from the audio outputs.
- **Keep away from the audio outputs:** the SPI clock and `LED_OE` (PWM dimming).
- **USB D+ / D−:** as pairs, J5 → U4 → U20 and J15 → U22 → U20, both short, then U20 → U1 pins 13 / 14. The vertical connectors
  J16 and J14 sit on the same pairs: keep the piece of track that ends at the empty connector as short as possible.
- **USB 5 V:** wide tracks for J5 / J16 → Q2 (`VBUS_USB`), `VBUS` → U21 and `VBUS_HOST` → J15 / J14.
- **2 layers (final, user, 2026-12-22):** GND pour on both faces, stitched with vias. Keep the front
  copper behind U5 and U18 (x = 170–185, y = 102–124) as solid GND as far as possible. Since 2026-12-23 the
  last matrix column (SW18, SW22, D14, D18) sits there: take its button and LED tracks out by the shortest way,
  and not across the DAC or op-amp outputs. The LED tracks carry the PWM dimming.
- **SD card:** J1 → U1's right side through the free lane x = 119.5–123. Beside the encoder's
  right tab (y = 99–102.5) it is narrower: x = 120.7–123.
- **Encoder:** `ENC_B` runs from R66 to U1 pin 15, close by; `ENC_A` from R65 to pin 37, on U1's far side. Both are slow
  signals; keep them out of the antenna area. If they cross badly, swap A and B: only the counting direction changes.
- **GND:** one net, not split into analog and digital. Put copper and vias around
  U3's tab for heat.

## Power

Everything runs from **3.3 V**. `VBUS` comes from the USB power port (J5 or J16, through Q2) or from the rack, and feeds the on-board **AMS1117-3.3** (U3),
which drives `+3V3`. `PWR_FLAG` is on `VBUS` (in the `ESP32-S3` sheet) and `GND`.

The `+3V3` budget is **~1 A total** (ESP32 Wi-Fi peaks ~0.5 A, OLED ~50 mA, the module
chain). At 1 A the LDO dissipates (5 − 3.3) × 1 = 1.7 W, so give U3's tab a generous copper
area. The AMS1117 needs VBUS ≥ ~4.4 V (1.1 V dropout).

`F1` (1 A polyfuse) sits between `+3V3` and the cable rail `+3V3_BUS`, so a short
on a module or a harness cannot take the LDO down. One `track_strip` is ~120 mA,
so ~4–6 strips fit before the chain needs its own regulator.

**USB or rack** (`Eurorack` and `ESP32-S3` sheets):
- **Rack input:** J13, 2×5 header: pins 1–2 = −12 V (red stripe), 3–8 = GND, 9–10 = +12 V. D41 / D42 block a
  reversed cable.
- **5 V:** U19 (TPS54202) makes `RACK_5V` (5.18 V), which feeds `VBUS` through D43 (≈ 4.7 V, above the
  AMS1117's minimum).
- **Q2 (AO3401A)** joins USB power (`VBUS_USB`) to `VBUS`. It is on with USB only, and `RACK_5V` turns it off, so
  the rack never feeds the USB port. Both can be plugged in at once.

**USB host port:** U21 passes `VBUS` to J15 / J14 (`VBUS_HOST`) only when the firmware asks for it, up to 0.52 A. That comes
on top of uone's own use, so plug the `USB POWER` port into a charger, not a computer, when a controller is plugged in (`USB_HOST.md`).
The host port only gives power: it can't feed uone.

The audio DAC's analog side (AVDD, CPVDD) has its **own rail, `+3V3_A`**: VBUS → FB1 →
U6 LD2981 (100 mA low-noise LDO), as in Plaits. Its digital side (DVDD, mode pins) is on
`+3V3`. `VBUS` reaches the `Audio` sheet through a sheet pin from the `ESP32-S3` sheet;
a second `PWR_FLAG` marks U6's input (after the ferrite).

## Pin map

| Signal | WROOM-1 pad | GPIO | Notes |
|---|---|---|---|
| `SD_CS` (DAT3) | 18 | 10 | |
| `SD_MOSI` (CMD) | 19 | 11 | |
| `SD_CLK` | 20 | 12 | |
| `SD_MISO` (DAT0) | 21 | 13 | |
| `SD_CD` (DET_B) | 22 | 14 | |
| `I2C_A_SDA` | 39 | 1 | strict bus, SDA |
| `I2C_A_SCL` | 38 | 2 | strict bus, SCL |
| `I2C_A_SYNC` | 8 | 15 | strict bus, pin 3 = **`SYNC` output**: one pulse per clock tick, push-pull, idle low |
| `I2C_B_SDA` | 12 | 8 | input bus, SDA |
| `I2C_B_SCL` | 17 | 9 | input bus, SCL |
| `I2C_B_IRQ` | 9 | 16 | input bus, shared IRQ input |
| `SPI_CS` | 4 | 4 | button latch: PL of U2, U11, U13 (plain GPIO; low = load the buttons) |
| `SPI_CLOCK` | 5 | 5 | clock of all the button and LED shift registers |
| `SPI_MOSI` | 6 | 6 | LED data: U12 (LEDs 1–8), then U14 (9–16) |
| `SPI_MISO_MCU` | 7 | 7 | button data: U2 Q7 via R5 2.2 kΩ (step matrix chained behind U2) |
| `SPI_CS2` | 35 | 42 | LED latch: RCLK of U12, U14, U17 |
| `LED_OE` | 36 | 44 | LED enable, active low; PWM dims all step LEDs. R44 10 k pull-up keeps them dark at boot |
| `USB_D-` / `USB_D+` | 13 / 14 | 19 / 20 | native USB (USB-Serial/JTAG), through U20 to the power port (J5 / J16) or the host port (J15 / J14). At the module the nets are `USB_MCU_D-` / `USB_MCU_D+` |
| `USB_HOST_SEL` | 24 | 47 | High = USB pair to the host port (J15 / J14). R61 100 k pull-down: power port at boot |
| `USB_HOST_EN` | 25 | 48 | High = 5 V on the host port (U21). R62 100 k pull-down: off at boot |
| `BOOT` | 27 | 0 | SW10 to GND (download mode) |
| `EN` | 3 | — | SW9 to GND, 10 k / 1 µF RC |
| `RGB_DIN` | 31 | 38 | WS2812B-2020 status LED (D4) |
| `DAC_BCK` | 32 | 39 | I²S bit clock to U5 (the DAC's PLL locks to it) |
| `DAC_LRCK` | 33 | 40 | I²S word select to U5 |
| `DAC_DIN` | 34 | 41 | I²S data to U5 |
| `MIDI_TX` | 10 | 17 | UART1 TX (U1TXD, IO-MUX pin) to the MIDI OUT buffer U8 |
| `MIDI_RX` | 11 | 18 | UART1 RX (U1RXD, IO-MUX pin) from the MIDI IN opto U7 |
| `CLOCK_IN` | 23 | 21 | Eurorack clock from J10 via Q1. **Active low**: interrupt on the falling edge |
| `GATE_1` | 26 | 45 | Gate out 1, J11 tip, via U9. Strapping pin (VDD_SPI): R37 100 k pull-down keeps it 0 at reset |
| `GATE_2` | 16 | 46 | Gate out 2, J11 ring, via U10. Strapping pin (boot mode): R38 100 k pull-down keeps it 0 at reset |
| `ENC_A` | 37 | 43 | Encoder ENC1, counted by PCNT. Prints the boot log at reset; R65 1 kΩ protects it |
| `ENC_B` | 15 | 3 | Encoder ENC1. Strapping pin for the JTAG source only, ignored by default |

`SD_*` uses SPI2/FSPI. DET_A is tied to GND and DET_B has a 10 k pull-up, so a
card reads low.

Both I²C buses go through the GPIO matrix, so the pin choice is firmware
routing, not hardware. The chosen pins avoid the strapping pins (0/3/45/46),
USB (19/20), UART0 (43/44) and the SD set. The two gate outputs use 45/46 on purpose:
an output with a pull-down is the one safe load for a pin that must be low at reset. The encoder uses 3 and 43
because they were the last free ones.

**Free GPIOs:** none. The last two, 3 and 43, went to the encoder (user, 2026-12-23), so the firmware console must
use USB-Serial/JTAG, not UART0. All eight PUSH8 inputs are used too.

## Audio

The `Audio` sub-sheet is the DAC section of Mutable Instruments **Plaits** (v50 schematic,
page 4 "DAC and outputs" plus the analog LDO from page 5; CC-BY-SA 3.0), with only the parts
usable on a 5 V USB-powered board:

- **U5 PCM5100A in hardware mode**, the same strapping as Plaits:
  - `FMT` = GND (I²S format);
  - `DEMP` = GND (de-emphasis off);
  - `FLT` = `+3V3` (low-latency filter);
  - `XSMT` = `+3V3` (unmuted);
  - `SCK` = GND (no MCLK: the internal PLL runs from BCK, so the ESP32-S3's jittery
    fractional MCLK is never used).
- **Wiring:** 3 GPIOs, any I²S controller in standard (Philips) mode, ESP32 as master, e.g.
  48 kHz / 16- or 32-bit.
- **Outputs `AUDIO_OUT_L` / `AUDIO_OUT_R`:** 2.1 Vrms (≈ ±3 V peak) ground-centred line level
  after a 2.2 kΩ / 1 nF RC, then two back-to-back 6.2 V zeners and 1 kΩ in series, which protect the DAC
  from a wrong patch.
  - They leave the sheet as sheet pins and go to the stereo jack **J6** on the root sheet.
  - **Desktop jack:** one Shou Han PJ-313D on the bottom side at the
    top board edge. Tip = L, ring = R, sleeve = GND. A mono plug hears L only; it shorts R
    to ground behind R26 (2.2 kΩ), which does no harm.
  - Load ≥ 1 kΩ: it is a line out. Headphones work, but quietly.
  - No cable detection: a switch contact would put the ±3 V signal on a GPIO.
- **Outputs `RACK_OUT_L` / `RACK_OUT_R` (Eurorack jack):** Plaits' op-amp stage (U18 TL072H, `Eurorack` sheet),
  gain 2.7, about ±8 V full scale.
  - It takes its own feed from the DAC pins and reaches only the Thonkiconn holes of J6.
  - It runs only from the rack's ±12 V: with a Thonkiconn and USB power alone there is no usable sound.
  - Use a **stereo** Thonkiconn: a mono one ties its switch pin (the right channel here) to the tip when unplugged.
- **Firmware:** needs a desktop / rack setting. The op-amp inverts, so rack mode must send inverted samples.

Research, alternatives and cost are in `AUDIO_DAC.md`.

## MIDI

The `MIDI` sub-sheet gives the brain one MIDI IN (J8) and one MIDI OUT (J9) on 3.5 mm TRS,
**Type A** (MMA RP-054), the Eurorack / small-desktop format. Values follow the MIDI 1.0
Electrical Specification Update **CA-033** for 3.3 V senders, as in the Electro-Smith Daisy
Patch.

- **UART1** at 31 250 baud, 8-N-1: `MIDI_TX` = GPIO17, `MIDI_RX` = GPIO18. No other UART is
  needed on uone (flashing is native USB), so UART2 stays free (UART0's RX pin, GPIO44, now drives `LED_OE`).
- **OUT (J9):** GPIO17 → U8 74LVC1G07 (open drain) → R30 10 Ω → tip; `+3V3` → R31∥R32∥R33
  (33.3 Ω) → ring; sleeve GND.
- **IN (J8):** ring → R27 220 Ω → H11L1 LED → tip, D5 reverse; H11L1 output with R28 270 Ω
  to `+3V3` → GPIO18. The sleeve reaches GND only through C23 100 nF (no ground loop).
- **Cables:** TRS-TRS (stereo) between Eurorack modules; a 3.5 mm TRS-to-DIN **Type A**
  adapter to a regular synth. A mono TS cable does not carry MIDI.
- **Why two jacks, not one:** a MIDI link is a current loop on tip + ring, so one TRS jack
  carries one direction.

Research, receiver comparison and cost: `MIDI.md`.

## Clock and gates

The `Gate` sub-sheet gives the brain one Eurorack **CLOCK IN** (J10, mono) and two **GATE OUTs** on
one stereo jack (J11: tip = gate 1, ring = gate 2, sleeve = GND). Eurorack gates are
0 / +5 V, high above about 3 V, and every input must survive ±12 V (Doepfer A-100).

- **CLOCK IN (J10) → GPIO21:** the Mutable Instruments Marbles clock input. Tip → R34
  100 kΩ → Q1 MMBT3904 base, R35 100 kΩ base to GND, D6 1N4148W clamps negative inputs, R36
  10 kΩ collector pull-up to `+3V3`. Threshold ≈ 1.6 V, safe from −12 V to +12 V. The
  circuit inverts: **jack high = `CLOCK_IN` low**, so the firmware interrupts on the falling
  edge. Nothing plugged in reads high.
- **GATE OUT 1/2 (J11) ← GPIO45 / GPIO46:** U9 / U10 SN74LV1T34 on VBUS turn the 3.3 V GPIO
  into a 0 / +5 V gate, then R39 / R40 1 kΩ to J11, the Mutable Grids output level.
  The 1 kΩ and the buffer's ±20 mA clamps survive a short to GND or a patch into ±12 V.
  R37 / R38 100 kΩ pull-downs keep the gates at 0 V while the ESP32 boots, and keep the
  strapping pins at 0.
- **Cable for both gates:** 3.5 mm stereo plug to two mono plugs, a "breakout" or "insert" cable. A headphone splitter
  doesn't work: it sends the same signal to both ends. A plain mono patch cable gives gate 1 only, and does no harm.
- **No ±12 V needed.** The op-amp and 12 V-transistor outputs of Marbles and the Music Thing
  Workshop Computer were left out for that reason.

Research, module comparison and cost: `GATE.md`.

## Buttons

The `PUSH8` sub-sheet reads eight front-panel buttons through one **74HC165** (U2) on the
`SPI_*` lines:

| 74HC165 | Button | Switch | Front position |
|---|---|---|---|
| D0 | UP | SW1 | D-pad, left of the display |
| D1 | DOWN | SW2 | D-pad |
| D2 | RIGHT | SW3 | D-pad |
| D3 | LEFT | SW4 | D-pad |
| D4 | TRANSPOSE_1 | SW5 | below the encoder, left, level with matrix row 3 |
| D5 | TRANSPOSE_2 | SW6 | below the encoder, middle |
| D6 | TRANSPOSE_3 | SW7 | below the encoder, right; its LED is D45 |
| D7 | SHIFT | SW8 | under TRANSPOSE_2, level with matrix row 4 |

- **The buttons:** Alps SKHMQLE010, the same SKHM family as the Teenage Engineering Pocket
  Operator, on the front side. The D-pad is centred on the display window's vertical centre;
  the whole left column is centred between the left case rail and the window.
- **The signals:** 10 kΩ pull-ups, so **pressed = 0**. Latch with `SPI_CS` (GPIO4, low =
  load), then read one byte in SPI mode 0, MSB first, ≤ 4 MHz: bit 7 = SHIFT … bit 0 = UP.
- **Assembly:** these and the step matrix are on the front, so JLCPCB needs Standard (double-sided)
  PCBA, or hand-soldering: 24 buttons and 24 LEDs, 168 joints. See `BOM.md`.

Research, footprint, placement and cost: `BUTTONS.md`.

### Step matrix

Four rows of 4 buttons with a red LED under each (SW11–SW26, D7–D22), below the display and as wide as
its window. Button 1 is top left, 16 bottom right. The buttons chain
into U2, so one 3-byte SPI transfer reads all 24 buttons and sends the 16 step LEDs and the eight
jack, USB HOST and TRANSPOSE_3 LEDs. PWM on
`LED_OE` sets the brightness of all of them. LED choice, byte order and cost: `STEPS.md`.

## Bus

Two connectors, one per bus, JST-PH 5-pin, wired 1:1 — the brain is the start
of the chain, so it needs one connector each:

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | +3V3_BUS |
| 3 | `SYNC` on `J2`, `IRQ` on `J3` |
| 4 | SDA |
| 5 | SCL |

Same pin order on every module (`../../ARCHITECTURE.md`).

Both lie flat on the back of the board and open towards the **front edge** (the OLED module
blocks the other side). They take the same `PHR-5` plug as the vertical B5B-PH-SM4-TB used
before 2026-12-22, and stand 5.5 mm off the board instead of 8.6 mm with a cable plugged in.
Keep tall parts out of the first few mm in front of them, where the plug sticks out.

Front end per connector:

- `J2` = `I2C-A` (modules that follow the clock: CV, gates, later MIDI), `J3` = `I2C-B` (user input:
  buttons, encoders, pots)
- `D1` / `D2` `USBLC6-4SC6` — 4-line ESD array on SDA/SCL/IRQ
- `R15`–`R17` / `R18`–`R20` — 1.2 k pull-ups on SDA, SCL and IRQ, **on the
  brain only**; a module must never add its own. On `SYNC`, R17 does no harm (2.75 mA while the line is low)
- no series resistor: the master drives the bus directly, a series R would only
  eat VOL margin (the slaves carry 100 Ω on their taps instead)

## Display

`J4` is a 2.42" 128x64 SSD1309 OLED, I²C version: the generic **"2.42OLED-IIC VER:1.1"**
board (GME12864-100 panel), sold on AliExpress under many names (WINWIN, AITEWIN ROBOT…).
Its 4-pin header is on the **left** edge and is **duplicated on the top** edge, with the
same signals on both rows.

The footprint `uMODULAR:OLED_2.42in_SSD1309_128x64_Window_TopHeader` cuts a 57.5 x 29.4 mm window in
the board (Edge.Cuts), the size of the iron frame's opening. The module mounts on the back
with the frame against the board, so only the display shows through the front.

**Header:** the module ships with its header on the back, pointing away from this board.
Fit a 4-pin header from the module's **front** instead, on the **top** row: only the top
header has pads on this board. The left header is disabled (see below). Its 2.5 mm plastic spacer roughly matches
the ~2.85 mm frame height.

| Pin | Module | Net |
|---|---|---|
| 1 | GND | GND |
| 2 | VDD | +3V3 |
| 3 | SCL | I2C_B_SCL |
| 4 | SDA | I2C_B_SDA |

- It is on **I²C-B** with the input modules. Send frames (~1 KB each) in pieces of 32 bytes or less, 20–30
  per second, or they hold the buttons back (`../../ARCHITECTURE.md`, *The display on `I2C-B`*).
- It is powered from `+3V3`, not `+3V3_BUS`, so it doesn't use the cable chain's polyfuse budget.
- SSD1309 address is 0x3C by default (silk "0X78", the 8-bit form); move the address
  jumper (D1/D2 pads on the back) to "0X7A" for 0x3D. No other module on I²C-B may use it.
- The back silk says 如需ACK应答，请短接D2: **"if you need ACK responses, short D2"**. If the
  ESP32 I²C driver reports NACKs, short that jumper. Better: always short it, so a real error can be told from
  a display that never answers.
- The module has its own boost converter for the panel (L2/U9 on the back) and a regulator
  (U6). Budget ~50 mA. Any on-module SDA/SCL pull-ups sit in parallel with R18/R19 (1.2 k).

### OLED module details (J4)

There is no datasheet for this board. The panel, iron frame and window are the same as the
QDtech/LCDwiki MC242GX, so those dimensions come from the
[MC242GX outline drawing](https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf).
The module PCB, holes and both headers were **measured from the seller photo** (scale taken
from the 2.54 mm pin pitch, cross-checked against the 57.5 x 29.4 mm window), so treat them
as ±0.3 mm and **check with calipers before ordering boards**.

| Item | Value | Source |
|---|---|---|
| Controller | SSD1309, 128 x 64, monochrome | |
| Module PCB | ~70.0 x 48.0 mm, with a ~22 x 3.75 mm notch in the bottom edge where the FPC wraps round | photo |
| Mounting holes | 4 x ~Ø3.5 mm (M3), ~66.0 x 43.4 mm pattern | photo |
| Iron frame | 62.1 x 38.8 mm, 2.85 mm high; opening 57.5 x 29.4 mm | MC242GX |
| OLED panel (glass) | 60.5 x 37.0 x 2.0 mm | MC242GX |
| Active area | 55.01 x 27.49 mm, pixel 0.43 mm | MC242GX |
| Headers | 2 x 4 pins, 2.54 mm: GND, VDD, SCL, SDA | photo |

J4 uses `uMODULAR:OLED_2.42in_SSD1309_128x64_Window_TopHeader`, the **top-header-only**
variant: the left header has no pads or holes, only its outline on the back silkscreen.
The dual-header footprint `uMODULAR:OLED_2.42in_SSD1309_128x64_Window` stays in the library
with identical geometry; set J4's footprint back to it to re-enable the left header.

Footprint geometry (origin = window centre, viewed from
the board front = the display face; the module PCB centre is at y = +2.65 mm):

- Edge.Cuts window **57.5 x 29.4 mm** with **1 mm corner radii**, the iron frame's opening (the active area corners stay inside the arcs).
- Left header (dual-header footprint only): pads 1–4 in a vertical column at x = −33.15 mm, **GND at the top**
  (square pad 1 at y = −1.16), then VDD, SCL, SDA down to y = +6.46 mm.
- Top header: pads 1–4 in a row at y = −18.8 mm, **GND on the left** (square pad 1 at
  x = −3.81), then VDD, SCL, SDA to x = +3.81 mm.
- The module's 4 mounting holes are **not drilled** in this board: they are marked as Ø3.2 mm
  circles on the back silkscreen at (±33.0, −19.0) and (±33.0, +24.4) mm, for alignment only.
- The module outline (70 x 48 mm) and both header boxes go on the back silkscreen, and
  the courtyard covers the whole module on both sides, so DRC sees collisions with
  back-side parts.

In the dual-header footprint both rows have the same pad numbers, so the PCB treats them as
one net per pin.

## Notes

- GPIO35–37 are used by the N16R8's octal PSRAM and are left unconnected.
- `LED_CHAIN_3` is the free end of the LED chain (ERC gives two one-pin warnings for it, on the root and on `LED8_JACKS`); it is kept for more LEDs.
- Module footprints from `lib/` are still blank.
- The microSD is the Hirose DM3AT push-pull socket with card detect.
## References

**ESP32-S3-WROOM-1 (embedded)**
- Module datasheet: https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf
- Reference design (DevKitC-1 v1.1 schematic): https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20220413.pdf
- Hardware design guidelines: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/
- Research and cost: `ESP32S3_EMBED.md`

**USB host port (FSUSB42MUX, SY6280AAC, GT-USB-7051A)**
- Datasheets, firmware and cost: `USB_HOST.md`

**Audio DAC (PCM5100A, Plaits-derived)**
- PCM5100A datasheet: https://www.ti.com/lit/ds/symlink/pcm5100a.pdf
- Plaits schematic (v50, PDF): https://pichenettes.github.io/mutable-instruments-documentation/modules/plaits/downloads/plaits_v50.pdf
- Plaits hardware files (Eagle, BOM): https://github.com/pichenettes/eurorack/tree/master/plaits/hardware_design
- Mutable Instruments documentation: https://pichenettes.github.io/mutable-instruments-documentation/modules/plaits/
- Research and cost: `AUDIO_DAC.md`

**MIDI (TRS Type A)**
- MIDI 1.0 Electrical Specification Update (CA-033): https://midi.org/wp-content/uploads/wpforo/default_attachments/1709416667-ca33-MIDI-10-Electrical-Specification-Update.pdf
- MMA RP-054 (TRS): https://midi.org/specification-for-use-of-trs-connectors-with-midi-devices
- Daisy Patch Rev4 schematic: https://daisy.nyc3.cdn.digitaloceanspaces.com/products/patch/ES%5FDaisy%5FPatch%5FRev4.pdf
- Research and cost: `MIDI.md`

**Front-panel buttons (Alps SKHM, 74HC165)**
- Alps SKHM catalog: https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skhm_en_fd908969f7.pdf
- op-forums, Pocket Operator spare parts: https://op-forums.com/t/replacement-parts/3947
- TI SN74HC165 datasheet: https://www.ti.com/lit/ds/symlink/sn74hc165.pdf
- Research and cost: `BUTTONS.md`

**Jog-style encoder (Alps EC12E24104A6)**
- Datasheet page, compared parts and firmware: `ENCODERS.md`

**Clock in / gate out (Eurorack)**
- Doepfer A-100 technical details: https://doepfer.de/a100_man/a100t_e.htm
- Marbles v70 schematic: https://pichenettes.github.io/mutable-instruments-documentation/modules/marbles/downloads/marbles_v70.pdf
- Grids v02 schematic: https://pichenettes.github.io/mutable-instruments-documentation/modules/grids/downloads/grids_v02.pdf
- SN74LV1T34 datasheet: https://www.ti.com/lit/ds/symlink/sn74lv1t34.pdf
- Research and cost: `GATE.md`

**Hirose DM3AT-SF-PEJM5 (microSD)**
- DM3 series catalogue: https://www.hirose.com/product/en/download_file/key_name/DM3/category/Catalog/doc_file_id/49662/?file_category_id=4&item_id=195&is_series=1
- DM3AT-SF-PEJM5 drawing: https://www.hirose.com/product/en/download_file/key_name/DM3AT-SF-PEJM5/category/Drawing%20(2D)/doc_file_id/44099/?file_category_id=6&item_id=06090031000&is_series=

**JST PH (S5B-PH-SM4-TB, plug PHR-5)**
- Series datasheet: http://www.jst-mfg.com/product/pdf/eng/ePH.pdf

**ST USBLC6-4SC6**
- Datasheet: https://www.st.com/resource/en/datasheet/usblc6-4.pdf

**2.42" SSD1309 OLED, I²C (generic "2.42OLED-IIC VER:1.1")**
- Seller photo the PCB, holes and headers were measured from: https://ae-pic-a1.aliexpress-media.com/kf/S0fce8d0ee72a4d638ba84747219de55fc.jpg
- MC242GX (same panel and frame) product page: https://www.lcdwiki.com/2.42inch_IIC_OLED_Module_SKU%3AMC242GX
- MC242GX outline drawing (panel, frame and window dimensions): https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Size.pdf
- Module specification: https://www.lcdwiki.com/res/MC242GX/MC242GX_Specification_EN_V1.0.pdf
- Module schematic: https://www.lcdwiki.com/res/MC242GX/2.42inch_IIC_Module_MC242GX_Schematic.pdf
- User manual: https://www.lcdwiki.com/res/MC242GX/2.42inch_OLED_IIC_Module_MC242GX_User_Manual_EN.pdf
- Panel specification (white): https://www.lcdwiki.com/res/MC242GX/OLED242W_SPEC.pdf
- SSD1309 controller datasheet: https://www.lcdwiki.com/res/MC242GX/SSD1309.pdf
- SSD1309 init sequence: https://www.lcdwiki.com/res/MC242GX/2.42inch_SSD1309_Init.txt
