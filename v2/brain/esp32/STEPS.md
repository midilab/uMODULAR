# Step matrix: 4 × 4 buttons + 16 LEDs

Four rows of four buttons below the display, each with a red LED centred just below it, as on a
Pocket Operator. Uses: step sequencer, track / mute / pattern strips.
One sheet of 8 buttons + 8 LEDs, `pushled8.kicad_sch`, is used twice on the root: `PUSHLED8_ROW1` (buttons 1–8,
matrix rows 1–2) and `PUSHLED8_ROW2` (9–16, rows 3–4). The names come from the first layout, two rows of eight. It extends the `PUSH8` button chain (`BUTTONS.md`).

- Researched: 2026-12-22. Prices: USD, JLCPCB catalog snapshot of 2026-12-19 (Konnect
  database). Re-check stock before ordering.

## The LED

**What the Pocket Operator uses:** Teenage Engineering's spare-parts list names the
**Rohm SML-P11UT**: red, 621 nm, 1.0 × 0.6 mm, a *low-current* type specified at 1 mA. Its
datasheet gives **2.5 mcd typical at 1 mA**. That is why it does not blind: it is dim by
design. A normal indicator LED at 10–20 mA gives 100–300 mcd.

Glare comes from the current more than from the part, so a standard red LED run at a small
current does the same job for much less.

| Part | LCSC | Brightness (datasheet) | Unit | 16 LEDs | Notes |
|---|---|---|---|---|---|
| **KENTO KT-0603R** (chosen) | C2286 | 300 mcd at 20 mA | $0.008 | $0.13 | JLCPCB Basic, 9.5 M in stock, already used as D3 |
| Vishay TLMS1000-GS15 | C23070302 | 4 mcd at 2 mA | $0.131 (50+) | $2.10 | 0603, Extended. Closest to the PO part in the same footprint |
| Rohm SML-P11UT (PO part) | C510300 | 2.5 mcd at 1 mA | $0.40 (100+) – $0.65 | ≈ $10.46 | 1.0 × 0.6 mm: needs another footprint |

- **Current:** 1 kΩ from 3.3 V gives about 1.4 mA, 7 % of the 20 mA test current. Low
  current means little heat and slow ageing.
- **Brightness, estimated:** up to about 20 mcd at 1.4 mA, scaling linearly from 20 mA. This
  is not a datasheet figure: check it on the first board.
- **Dimming:** PWM on `LED_OE` dims all LEDs together, the ones on U17 included. A 15–25 % duty should land near
  the PO's level. Start there.
- **Without PWM:** fit 4.7 kΩ arrays (C1980, Basic) in place of the 1 kΩ ones, about 0.3 mA.

## Circuit (one sheet, 8 buttons)

| Part | LCSC | Role |
|---|---|---|
| Nexperia 74HC165D,653 (SO-16) | C5613 | Reads the 8 buttons, same part as U2 |
| Nexperia 74HC595D,118 (SO-16) | C5947 | Drives the 8 LEDs |
| 2 × 10 kΩ × 4 array | C29718 | Button pull-ups (pressed = 0) |
| 2 × 1 kΩ × 4 array | C20197 | LED resistors |
| 10 kΩ 0603 | C25804 | Pull-up on the button chain input |
| 2 × 100 nF 0603 | C14663 | Decoupling |
| 8 × Alps SKHMQLE010 | C139767 | Buttons, as the rest of the panel |
| 8 × KT-0603R | C2286 | LEDs, cathode to GND |

- SO-16 costs about $0.10 per chip, solders with an iron, and both types are free of JLCPCB
  feeder fees (Preferred / Basic). A first version with three rows needed QFN chips between
  the buttons; it was dropped for cost (2026-12-22).
- Eight LEDs draw about 11 mA, all sixteen about 22 mA; the eight on U17 (jacks, USB HOST, TRANSPOSE_3) add about 11 mA.
- `LED_OE` has one 10 kΩ pull-up (R44, root sheet): the LEDs are dark until firmware runs.

| Sheet | Buttons | LEDs | 74HC165 | 74HC595 | Arrays | R | C |
|---|---|---|---|---|---|---|---|
| `_ROW1` (1–8) | SW11–SW18 | D7–D14 | U11 | U12 | RN1–RN4 | R41 | C27, C28 |
| `_ROW2` (9–16) | SW19–SW26 | D15–D22 | U13 | U14 | RN5–RN8 | R42 | C29, C30 |

## Chains and pins

```
buttons:  SPI_MISO → U13 (9–16) → U11 (1–8) → U2 (PUSH8) → R5 → GPIO7
LEDs:     GPIO6 SPI_MOSI → U12 (1–8) → U14 (9–16) → U17 (jacks) → LED_CHAIN_3
```

`SPI_MISO` and `LED_CHAIN_3` are the free ends, ready for more.

| Signal | WROOM-1 pad | GPIO | Role |
|---|---|---|---|
| `SPI_CS` | 4 | 4 | Loads all three 74HC165 (low = load) |
| `SPI_CLOCK` | 5 | 5 | Shared clock |
| `SPI_MOSI` | 6 | 6 | LED data |
| `SPI_MISO_MCU` | 7 | 7 | Button data |
| `SPI_CS2` | 35 | 42 | Shows the LED data (rising edge) |
| `LED_OE` | 36 | 44 | LED enable, active low, PWM |

GPIO44 is the UART0 RX pin. uone flashes and logs over native USB, so it is free; do not use
the UART0 console for input.

## Firmware

SPI mode 0, MSB first, ≤ 4 MHz. One 3-byte transfer reads the buttons and sends the LEDs:

1. Pulse `SPI_CS` low, then high.
2. Transfer 3 bytes.
   - Send: jacks, LEDs 9–16, LEDs 1–8 (1 = on).
   - Receive: PUSH8, buttons 1–8, buttons 9–16 (0 = pressed).
3. Pulse `SPI_CS2` high.

In every step byte, bit 0 is the first button or LED (1 or 9) and bit 7 the last (8 or 16). In the jacks byte, bit 0
is the left jack; the bits are listed under [Jack, USB HOST and TRANSPOSE_3 LEDs](#jack-usb-host-and-transpose_3-leds).

- **At start-up** send zeros once and pulse `SPI_CS2` *before* driving `LED_OE` low: a
  74HC595 powers up with random outputs.
- `LED_OE` is active low: brightness = 100 % − high time. Use 1 kHz or more to avoid flicker.

## Placement

Layout of 2026-12-23 (user request). Buttons and LEDs are on the front, all other parts on the back.
Positions in mm.

| Matrix row | Buttons | Button y | LED y |
|---|---|---|---|
| 1 | 1–4: SW11–SW14, D7–D10 | 95.25 | 99.7 |
| 2 | 5–8: SW15–SW18, D11–D14 | 106.25 | 110.7 |
| 3 | 9–12: SW19–SW22, D15–D18 | 117.25 | 121.7 |
| 4 | 13–16: SW23–SW26, D19–D22 | 128.25 | 132.7 |

- **Columns:** x = 134.4375, 148.8125, 163.1875, 177.5625. The display window (x = 127.25–184.75) is split into four
  equal cells of 14.375 mm, with each button in the middle of its cell.
- **Rows:** pitch 11 mm. The first row's switch bodies start 2.9 mm below the display window; the last row's LEDs end
  1.3 mm above the board edge.
- **Button caps, later:** each cell is 14.375 × 11 mm, so four caps side by side fill the window's width. Make them a
  little smaller, for example 13.9 × 10.5 mm. The LED sits 4.45 mm below the switch centre, under the
  cap: it needs a small window or translucent plastic.
- **Labels:** ≈ 2.8 mm is left between an LED and the switch below it. Without caps there are ≈ 4.4 mm between the lands
  of neighbouring switches in a row.
- **Buttons at 0°** since 2026-12-23 (user request: 90° clockwise from the first layout), so their solder lands are on the
  left and right; the ground terminal is on the right. SW1–SW8 stay at 90°. LEDs at 0°.
- **Pad 1 = GND, pad 2 = signal** on these buttons, the opposite of SW1–SW8 (the switch works
  either way round).
- **Tracks:** the GND lands (pad 1) are the upper pair and the signal lands (pad 2) the lower pair. Each pair is joined
  inside the switch, so a row's GND can run straight through the four buttons.

**Shift registers, on the back below J2 / J3:** a 3 × 2 grid with the arrays between the chips and the capacitors and
resistors in the gap between the two rows. They were tried in the free lower left corner of the front first: too tight,
and in the way of the ESP32's tracks.

| y | x = 135.6 | x = 149.6 | x = 163.6 |
|---|---|---|---|
| 121.2 | U2 (270°) | U12 (270°) | U11 (90°) |
| 130.4 | U17 (90°) | U14 (90°) | U13 (90°) |

| Part | Position | Rotation | Part | Position | Rotation |
|---|---|---|---|---|---|
| RN1 | (156.6, 119.34) | 0° | RN15 | (128.4, 126.6) | 0° |
| RN2 | (156.6, 123.06) | 180° | RN16 | (128.4, 131.2) | 180° |
| RN3 | (142.6, 123.06) | 0° | C27 | (167.3, 116.6) | 180° |
| RN4 | (142.6, 119.34) | 180° | C28 | (145.9, 125.8) | 0° |
| RN5 | (142.6, 128.54) | 0° | C29 | (167.3, 125.8) | 180° |
| RN6 | (156.6, 132.26) | 180° | C30 | (153.3, 125.8) | 180° |
| RN7 | (156.6, 128.54) | 180° | C33 | (139.3, 125.8) | 180° |
| RN8 | (142.6, 132.26) | 180° | R41 / R42 / R44 | (160.0 / 163.1 / 149.4, 125.8) | 180° / 180° / 0° |

- U2's own small parts are listed in `BUTTONS.md`.
- **Cables:** the J2 / J3 cables run over the chips (1.75 mm high). The first part is 3.9 mm below the connectors.

## Jack, USB HOST and TRANSPOSE_3 LEDs

One more 74HC595 at the end of the LED chain (`led8.kicad_sch`, sheet `LED8_JACKS`), with one
red LED for each 3.5 mm jack signal (two on the gate jack), one for the USB host port and one on the TRANSPOSE_3 button. Same circuit, parts and current as the step LEDs.

| Bit | 74HC595 | LED | Shows | Position (mm) |
|---|---|---|---|---|
| 0 | QA | D31 | MIDI OUT | (105.68, 35.5) |
| 1 | QB | D32 | MIDI IN | (117.68, 35.5) |
| 2 | QC | D33 | CLOCK IN | (129.68, 35.5) |
| 3 | QD | D34 | GATE OUT 1 | (139.9, 35.5) |
| 4 | QE | D35 | GATE OUT 2 | (143.46, 35.5) |
| 5 | QF | D36 | AUDIO | (151.9, 35.5) |
| 6 | QG | D44 | USB HOST | (155.46, 35.5) |
| 7 | QH | D45 | TRANSPOSE_3 (SW7) | (121.6, 121.7) |

- **Bits 0 to 6 follow the connectors from left to right.** They changed on 2026-12-24 with the new connector order.
- **D44 and D45** were added on 2026-12-23 (user request). U17 has no free output left.
  D44 was the USB-C LED at first; it now marks the USB host port (`USB_HOST.md`); D45 is 4.45 mm below SW7, like the step LEDs.
- **The jack LEDs** are at y = 35.5, above each jack at the board edge (since 2026-12-23): the Thonkiconn's
  body covers the old place at y = 45.0. The LEDs on U17 are turned
  180° (cathode on the right, unlike the step LEDs), except D45.
- **Two pairs, each 3.56 mm apart:** the two gate LEDs above J11, and above J6 the audio LED (left) with the USB host LED
  (right) (user, 2026-12-24).
- **The chip**, U17, is on the back with the other shift registers; RN15 / RN16 and C33 are beside it (positions above).
- **They show what the firmware sends:** the LEDs are not wired to the jack signals, the USB
  power or the TRANSPOSE_3 button.
- **Reference numbers** skip U15, U16, C31, C32 and D23–D30: the dropped third row still
  reserves them inside `pushled8.kicad_sch`.

## Cost per board

| Part | Qty | Per board |
|---|---|---|
| SKHMQLE010 | 16 | $1.92 (50+: $1.28) |
| KT-0603R | 16 | $0.13 |
| 74HC165D | 2 | $0.19 |
| 74HC595D | 2 | $0.19 |
| Arrays, resistors, capacitors | 15 | $0.09 |
| **Total** | | **≈ $2.52** (≈ $1.88 with 50+ buttons) |

The LEDs on U17 add about $0.18 of parts (74HC595D, 8 LEDs, 2 arrays, 1 capacitor).

- Placement: 254 joints × $0.0016 ≈ $0.41 per board.
- No new Extended part types, so no extra feeder fee.

## Sources

- Pocket Operator spare parts: https://op-forums.com/t/replacement-parts/3947
- Rohm SML-P11 datasheet: https://www.mouser.com/datasheet/2/348/sml-p11-e-1874471.pdf
- JLCPCB parts: https://jlcpcb.com/partdetail/C2286, https://jlcpcb.com/partdetail/C5613,
  https://jlcpcb.com/partdetail/C5947
