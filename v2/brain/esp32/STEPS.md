# Step rows: 2 × (8 buttons + 8 LEDs)

Two rows of eight buttons, each with a red LED centred between its two lower solder
joints, as on a Pocket Operator. Uses: step sequencer, track / mute / pattern strips.
One sheet, `pushled8.kicad_sch`, is used twice on the root: `PUSHLED8_ROW1` and `_ROW2`. It extends the `PUSH8` button chain (`BUTTONS.md`).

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
- **Dimming:** PWM on `LED_OE` dims all LEDs together, the jack LEDs included. A 15–25 % duty should land near
  the PO's level. Start there.
- **Without PWM:** fit 4.7 kΩ arrays (C1980, Basic) in place of the 1 kΩ ones, about 0.3 mA.

## Circuit (one row)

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
- One LED row draws about 11 mA, both about 22 mA; the six jack LEDs add about 8 mA.
- `LED_OE` has one 10 kΩ pull-up (R44, root sheet): the LEDs are dark until firmware runs.

| Row | Buttons | LEDs | 74HC165 | 74HC595 | Arrays | R | C |
|---|---|---|---|---|---|---|---|
| 1 | SW11–SW18 | D7–D14 | U11 | U12 | RN1–RN4 | R41 | C27, C28 |
| 2 | SW19–SW26 | D15–D22 | U13 | U14 | RN5–RN8 | R42 | C29, C30 |

## Chains and pins

```
buttons:  SPI_MISO → U13 (row 2) → U11 (row 1) → U2 (PUSH8) → R5 → GPIO7
LEDs:     GPIO6 SPI_MOSI → U12 (row 1) → U14 (row 2) → U17 (jacks) → LED_CHAIN_3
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
   - Send: jacks, row 2, row 1 (LEDs, 1 = on).
   - Receive: PUSH8, row 1, row 2 (buttons, 0 = pressed).
3. Pulse `SPI_CS2` high.

In every row byte, bit 0 is the left column and bit 7 the right one. In the jacks byte, bit 0
is the left jack; the bits are listed under [Jack LEDs](#jack-leds).

- **At start-up** send zeros once and pulse `SPI_CS2` *before* driving `LED_OE` low: a
  74HC595 powers up with random outputs.
- `LED_OE` is active low: brightness = 100 % − high time. Use 1 kHz or more to avoid flicker.

## Placement

All parts are on the front (F.Cu). Positions in mm.

| | Buttons y | LEDs y |
|---|---|---|
| FUNCTION_1 / 2 (existing) | 95.0 | — |
| Shift registers, arrays | 100.35 – 107.75 | |
| Row 1 | 113.1 | 117.55 |
| Row 2 | 125.1 | 129.55 |

- **Columns:** x = 104.69 + 10.973 · n (n = 0…7). The first button is under LEFT (SW4) and
  the last one's right edge is on the display window's right edge (x = 184.75).
- Buttons at 90°, LEDs at 0° (cathode beside the button's GND pad).
- **Shift registers** in one line between the controls and row 1, at 90°, y = 104.05:
  U12 (114.595), U14 (133.595), U11 (152.595), U13 (171.595). LED chain on the
  left, button chain on the right. Each has its two arrays at ± 7 mm and its capacitor beside
  the VCC pin.
- **Row pitch** 12 mm: 2 mm between the lands of the two rows (10.5 mm is the tightest).
- **As high as it goes:** the shift registers sit 0.1 mm under the control buttons' courtyard
  line, and row 1 right under them. 8.1 mm between the solder lands of the controls and row 1.
- **Pad 1 = GND, pad 2 = signal** on these buttons, the opposite of SW1–SW8 (the switch works
  either way round). SW11's upper left land lies on U1's thermal vias (GND), so it must be GND.
- U11, U13 and U14 overlap J4's front courtyard in DRC, like the control buttons and U2. The
  OLED module is on the back, so nothing collides.
- The SKHM footprint's courtyard has a notch between the lower lands for the LED.

## Jack LEDs

One more 74HC595 at the end of the LED chain (`led8.kicad_sch`, sheet `LED8_JACKS`), with one
red LED for each 3.5 mm jack. Same circuit, parts and current as a step row, without the buttons.

| Bit | 74HC595 | LED | Jack | x (mm) |
|---|---|---|---|---|
| 0 | QA | D31 | GATE OUT 2 | 105.68 |
| 1 | QB | D32 | GATE OUT 1 | 117.68 |
| 2 | QC | D33 | CLOCK IN | 129.68 |
| 3 | QD | D34 | MIDI OUT | 141.68 |
| 4 | QE | D35 | MIDI IN | 153.68 |
| 5 | QF | D36 | AUDIO | 165.68 |
| 6, 7 | QG, QH | none yet | spare | |

- **Spare outputs:** RN16 already has their 1 kΩ resistors, on pins 7 (QG) and 8 (QH). Each
  needs only an LED to GND.
- **The LEDs** are at y = 45.0, under each label. The jack's locating-peg hole (y = 43.0) is
  between the label and the LED: there is no room for an LED above it. They are turned 180°
  (cathode on the right, unlike the step LEDs), so their reference text stays off the hole.
- **The chip** is between FUNCTION_1 (SW7) and FUNCTION_2 (SW8), arranged like U2: U17 (156.0, 95.0)
  at 90°, RN15 / RN16 at ± 7 mm, y = 96.8, C33 above RN15.
- **They show what the firmware sends:** the LEDs are not wired to the jack signals.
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

The jack LEDs add about $0.16 of parts (74HC595D, 6 LEDs, 2 arrays, 1 capacitor).

- Placement: 254 joints × $0.0016 ≈ $0.41 per board.
- No new Extended part types, so no extra feeder fee.

## Sources

- Pocket Operator spare parts: https://op-forums.com/t/replacement-parts/3947
- Rohm SML-P11 datasheet: https://www.mouser.com/datasheet/2/348/sml-p11-e-1874471.pdf
- JLCPCB parts: https://jlcpcb.com/partdetail/C2286, https://jlcpcb.com/partdetail/C5613,
  https://jlcpcb.com/partdetail/C5947
