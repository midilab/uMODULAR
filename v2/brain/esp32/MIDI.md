# MIDI IN / OUT (uone brain)

Research and decisions for the brain's MIDI ports. The circuit is on the `MIDI` sub-sheet
(`midi.kicad_sch`): **J8 = MIDI IN**, **J9 = MIDI OUT**, two 3.5 mm TRS jacks on the same
board edge as the stereo audio out J6.

- Researched: 2026-12-21.
- Prices: JLCPCB catalog snapshot of 2026-12-19 (Konnect JLCPCB database). Re-check stock
  before ordering.

## Do we need a UART for anything else?

No, so one UART goes to MIDI.

- **Flashing and console:** native USB (USB-Serial/JTAG on GPIO19/20, J5). There is no
  CP2102N, so UART0 is not part of the programming path (`ESP32S3_EMBED.md`).
- **Module reflash ("from SD card or UART", `ARCHITECTURE.md`, uLink):** that UART is the
  host side, i.e. the brain's USB link to a computer. Modules are reflashed over I²C.
- **MIDI:** `ARCHITECTURE.md` already says "direct brain UART (3 available)".

| UART | Pins | Use |
|---|---|---|
| UART0 | GPIO43 (TX) / GPIO44 (RX) | Not used as a UART. The ROM prints its boot log on GPIO43, so it is a bad pin for MIDI OUT; it reads the encoder (`ENCODERS.md`). GPIO44 drives `LED_OE` (`STEPS.md`). |
| **UART1** | **GPIO17 (U1TXD) / GPIO18 (U1RXD)** | **MIDI.** These are UART1's IO-MUX pins: no GPIO matrix needed, no boot-time output. |
| UART2 | any pins through the GPIO matrix | Free. |

Firmware: UART1, 31 250 baud, 8-N-1, `MIDI_TX` = GPIO17, `MIDI_RX` = GPIO18.

USB keyboards and controllers plug into the front USB host port instead: `USB_HOST.md`.

## Connector: 3.5 mm TRS, Type A

Eurorack and small desktop gear carry MIDI on 3.5 mm TRS jacks. The wiring is standard
since 2018: MMA **RP-054**, "Specification for Use of TRS Connectors with MIDI Devices".

| TRS | DIN-5 pin | Current loop |
|---|---|---|
| Tip | 5 | sink (current returns to the sender here) |
| Ring | 4 | source (sender's +V through RA) |
| Sleeve | 2 | shield; GND at the sender only |

- **Type A** is the RP-054 standard (Korg, Make Noise, Daisy Patch and most Eurorack MIDI
  modules). uone is Type A.
- **Type B** swaps tip and ring (older Arturia gear). It needs a Type B adapter or a cable
  that swaps T and R.
- **To regular synths:** a 3.5 mm TRS-to-DIN Type A adapter, then a normal MIDI cable.
- **Between Eurorack modules:** a plain TRS-TRS (stereo) cable. A mono TS cable cannot
  carry MIDI: its sleeve shorts the ring.
- **Plug size:** the request said "P10" (6.35 mm in Brazil). MIDI over TRS and every
  Eurorack device use 3.5 mm ("P2"), and so does J6, so 3.5 mm was used.

### Why not one jack for IN and OUT

MIDI is a current loop: one link needs two wires (tip and ring) plus the shield. A TRS jack
has exactly one such set, so it carries one direction. IN + OUT on one jack would need a
TRRS jack and a non-standard cable that nothing else uses. Two jacks it is.

## Circuit

### Baseline

- **MIDI 1.0 Electrical Specification Update, CA-033 (2014)**: the official 3.3 V values.
- **Electro-Smith Daisy Patch Rev4**: a 3.3 V Eurorack module with TRS MIDI; the same
  values in production.
- **diyelectromusic "3V3 MIDI module"**: calls the H11L1 receiver "the now largely
  ubiquitous 3V3 MIDI circuit".

### MIDI OUT (J9)

`MIDI_TX` (GPIO17) → **U8 74LVC1G07** (open-drain buffer) → **R30 10 Ω** → tip.
`+3V3` → **RA = R31 ∥ R32 ∥ R33** (3 × 100 Ω 1206) → ring. Sleeve → GND.

- **CA-033 at 3.3 V:** RA = 33 Ω 0.5 W (ring), RC = 10 Ω 0.25 W (tip), driven by an
  open-drain buffer.
- **Why 3 × 100 Ω:** RA must survive a ring-to-GND short (any mono plug does it):
  3.3 V / 33.3 Ω = 99 mA, 0.33 W. CA-033 allows parallel resistors. Three Basic 1206s give
  33.3 Ω and 0.75 W (0.11 W each). The single 33 Ω 0.5 W part (C5713420) is an Extended part.
- **Why a buffer:** CA-033 assumes an open-drain driver. With TX idle high the buffer is
  off, so no current flows. The ESP32 pin never sees the cable. Daisy Patch drives the loop
  straight from the MCU pin; the buffer is a $0.09 safety margin.
- **R29 10 kΩ pull-up on `MIDI_TX`:** keeps the line idle while GPIO17 floats at reset, so
  no garbage byte goes out at boot.
- **Known limit:** a tip-to-ring short (no standard plug does this) while TX is low puts
  3.3 V / 43 Ω ≈ 77 mA through U8, above its 50 mA absolute maximum. The bits are short and
  the line is idle most of the time, but this is not protected.

### MIDI IN (J8)

Ring → **R27 220 Ω** → **U7 H11L1** LED anode (pin 1). Tip → LED cathode (pin 2).
**D5 1N4148W** reverse across the LED. Output pin 4 → `MIDI_RX` (GPIO18), with
**R28 270 Ω** to `+3V3` and **C22 100 nF** on VCC.

- **No DC path to ground at the input:** CA-033 forbids grounding the receiver's shield.
  The sleeve goes to GND only through **C23 100 nF** (the spec's optional RF capacitor).
- **D5:** protects the LED from reverse voltage (a Type B source, or a swapped cable).
- **Why the H11L1:**
  - It runs at 3.0–15 V, so 3.3 V is enough.
  - It turns on at 1.6 mA, and CA-033 asks for < 5 mA.
  - Its Schmitt-trigger open-collector output gives clean edges without a speed-up resistor.
  - Output is low while the LED is on, so the UART sees idle-high, start-bit-low: no
    inversion in firmware.

| Receiver | Supply | Verdict |
|---|---|---|
| **H11L1** (onsemi H11L1SR2M, C20082) | 3.0–15 V | **Chosen.** Daisy Patch, diyelectromusic, most 3.3 V designs. In stock at JLCPCB. |
| 6N138 | 5 V (PJRC) | Needs a 5 V rail and a speed-up resistor. The classic 5 V Arduino circuit. |
| 6N137 | 5 V | Mutable Yarns. Fast, but 4.5–5.5 V only. |
| PC900V | 3–15 V | CA-033's example part. Not in the JLCPCB catalog. |

## Parts and cost

| Ref | Part | LCSC | Library | Unit price |
|---|---|---|---|---|
| J8, J9 | Shou Han PJ-313D | C668608 | Extended (feeder shared with the audio jack J6) | $0.101 |
| U7 | onsemi H11L1SR2M, SMDIP-6 | C20082 | **Extended** | $0.549 (1–9), $0.430 (10–29), $0.379 (30–99) |
| U8 | Nexperia 74LVC1G07GW,125, SOT-353 | C282345 | **Extended** | $0.085 (1–49), $0.066 (50+) |
| R31–R33 | 100 Ω 1206 | C17901 | Basic | $0.005 |
| R30 | 10 Ω 1206 | C17903 | Basic | $0.005 |
| D5 | 1N4148W SOD-123 | C81598 | Basic | $0.012 |
| R27 / R28 / R29 | 220 Ω / 270 Ω / 10 kΩ 0603 | C22962 / C22966 / C25804 | Basic | $0.002 |
| C22–C24 | 100 nF 0603 | C14663 | Basic | $0.004 |

JLCPCB Economic PCBA: 45 joints × $0.0016 = $0.07 per board. Two new Extended part types
(H11L1, 74LVC1G07) = 2 × $3.07 = $6.14 per order.

| Boards | Parts + joints | Feeders | Total | Per board |
|---|---|---|---|---|
| 5 | $4.79 | $6.14 | $10.93 | **≈ $2.19** |
| 10 | $8.39 | $6.14 | $14.53 | **≈ $1.45** |
| 50 | $35.45 | $6.14 | $41.59 | **≈ $0.83** |

## Board placement

- **B.Cu (bottom)**, like everything on uone except the front panel (OLED window, the
  push8 buttons, `BUTTONS.md`, and the step matrix, `STEPS.md`).
- **J8 (IN) and J9 (OUT):** on the **top board edge**: J8 x = 153.68, J9 x = 141.68
  (y = 34.5, rotation −90°), 12 mm apart. Jack order from the USB side: USB-C J5 (178.68),
  audio J6 (165.68), **MIDI IN J8 (153.68), MIDI OUT J9 (141.68)**, then the clock / gate
  jacks J10 / J11 / J12 at x = 129.68 / 117.68 / 105.68 (`GATE.md`). Each jack has a front-silkscreen label with a triangle
  pointing at it (`MIDI IN`, `MIDI OUT`). The barrels overhang the edge 2.5 mm, as for J6.
- **The small parts** (placement of 2026-12-23, dual jacks), beside the Thonkiconn pins, clear of the OLED
  module's back-side area:
  - left of J9 (OUT): R29 → U8 (136.3, 48) → R30, with C24 below U8; right of it the three parallel
    R33 / R32 / R31, jack side up;
  - J8 (IN): R27 on its left; D5 and C23 on its right, between J8 and J6;
  - U7 at (116.35, 68.15), below the rack power connector J13, LED side up, with C22 and R28 at its output end.
- **History:** the user's layout of 2026-12-21 had J8 / J9 at x = 144 / 156. They were swapped
  the same day so the jacks follow the front-label order (J8 / J9 at 156 / 144). The user then
  shifted the whole jack row, small parts and labels by −2.32 mm in x, to the positions above.
  Earlier placements: x = 141.5 / 129.5, then 105.5 / 117.5.
- **Eurorack jacks:** J8 and J9 are dual footprints. The same signals go to a **stereo** Thonkiconn
  (PJ366ST) on the front (`JACKS.md`).

## References

- MIDI 1.0 Electrical Specification Update (CA-033, 2014):
  https://midi.org/wp-content/uploads/wpforo/default_attachments/1709416667-ca33-MIDI-10-Electrical-Specification-Update.pdf
  (overview: https://midi.org/5-pin-din-electrical-specs)
- MMA RP-054, TRS connectors with MIDI devices:
  https://midi.org/specification-for-use-of-trs-connectors-with-midi-devices
- Electro-Smith Daisy Patch Rev4 schematic:
  https://daisy.nyc3.cdn.digitaloceanspaces.com/products/patch/ES%5FDaisy%5FPatch%5FRev4.pdf
- diyelectromusic, MIDI IN for 3.3 V microcontrollers:
  https://diyelectromusic.com/2021/02/15/midi-in-for-3-3v-microcontrollers/
- diyelectromusic, 3V3 MIDI module PCB: https://diyelectromusic.com/2022/08/29/3v3-midi-module-pcb/
- PJRC MIDI library (6N138 at 5 V): https://www.pjrc.com/teensy/td_libs_MIDI.html
- Mutable Instruments Yarns schematic (6N137):
  https://raw.githubusercontent.com/pichenettes/eurorack/master/yarns/hardware_design/pcb/yarns_v03.sch
- H11L1M datasheet: https://www.onsemi.com/pdf/datasheet/h11l1m-d.pdf
- 74LVC1G07 datasheet: https://assets.nexperia.com/documents/data-sheet/74LVC1G07.pdf
