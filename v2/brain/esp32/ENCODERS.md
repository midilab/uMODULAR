# Jog-style encoder (uone brain)

A normal rotary encoder that feels as close as possible to a DJ jog wheel: smooth, no clicks, light to
turn. It sits on the left of the front, between the D-pad and the TRANSPOSE buttons.

- Researched and added to the board: 2026-12-23
- Prices: USD, 1–9 pieces. Check stock again before ordering.
- **Status: in the schematic and on the board as ENC1.** The feel is not tested yet: buy one and try it with
  a knob before ordering boards.
- Real jog wheels (bearing + magnet) and all the links found are in `JOG-WHELL.md`.

## The choice: Alps EC12E24104A6

It is the lightest of Alps' EC12E encoders without clicks, and Alps itself calls its turning force
"Lightest (jog)".

| | Value |
|---|---|
| Clicks | None |
| Steps per turn | 24 pulses, 96 steps when every A / B change is counted |
| Turning force | 10 mN·m at most (the other EC12E without clicks: 25 and 40) |
| Life | 30,000 turns |
| Press function | None |
| Contacts | 0.5–5 mA, bounce up to 3 ms while turning |
| Size | 12.4 × 13.2 mm body, 6 mm plastic shaft with a flat, tip 20 mm above the board |
| Price and stock (LCSC, 2026-12-23) | $1.16, 1,151 pieces ([C351237](https://www.lcsc.com/product-detail/C351237.html)) |

**What it can't do:** it stops when you let go. Only a wheel on a ball bearing keeps spinning
(`JOG-WHELL.md`, option A).

### Compared parts

All without clicks and with 24 pulses per turn:

| Part | LCSC | Price | Stock | Turning force | Life |
|---|---|---|---|---|---|
| **Alps EC12E24104A6** | C351237 | $1.16 | 1,151 | 10 mN·m max | 30,000 |
| Bourns PEC16-4020F-N0024 | C22402301 | $1.72 | 7 | 1–7 mN·m | 100,000 |
| Bourns PEC12R-4020F-N0024 | C24563840 | $1.73 | 95 | 1–7 mN·m | 30,000 |
| Bourns PEC11R-4015F-N0024 | C22402500 | $2.65 | 42 | 1–7 mN·m | 30,000 |
| Alps EC12E2430803 | C470684 | $0.85 | 1,143 | 25 ± 15 mN·m | 15,000 |

- The PEC16 lasts longest, but few are in stock, it is rated for 100 turns per minute at most, and its fit on the
  board was not checked.
- **Bourns part numbers:** `40xx` has no clicks, `42xx` has 24. The `N` means no switch.
- **Ruled out for price:** magnetic and optical encoders sold as complete parts, $35 and up (Piher MTS-360, Bourns EMS22Q,
  Bourns EM14). See `JOG-WHELL.md`.

## Circuit

On the root sheet. A and B have the same parts:

| Part | A | B | Why |
|---|---|---|---|
| Pull-up to `+3V3`, 5.1 kΩ | R63 | R64 | 0.65 mA through the closed contact; it needs at least 0.5 mA |
| Series resistor, 1 kΩ | R65 | R66 | With the capacitor, filters short spikes. R65 also protects GPIO43 (below) |
| Capacitor to GND, 10 nF | C51 | C52 | At the ESP32 side of the series resistor |
| Net | `ENC_A` | `ENC_B` | |
| **ESP32 pin** | **GPIO43** (pad 37) | **GPIO3** (pad 15) | The last two free pins |

The common pin C and the two metal tabs go to GND.

**Why direct pins and not button inputs:** those go through a shift register that has to be polled.
On its own pins, the ESP32's pulse counter (PCNT) counts every step in hardware, even while the firmware is busy.

- **GPIO43 prints the boot log at every reset.** If the encoder contact happens to be closed then, the pin
  would drive straight into GND. R65 limits that to 3.3 mA. The log only makes A wiggle before the firmware starts.
- **GPIO3 is a strapping pin**, but only for the JTAG source, and the ESP32 ignores it unless an eFuse is burned.
  Either level at reset is fine.
- **No GPIO is free any more.** GPIO3 was also the last free analog (ADC1) pin.

## Firmware

- **PCNT:** one unit, two channels, both edges of A and B: 96 counts per turn. A bouncing contact counts one
  up and one down again, so it cancels out.
- **Speed:** 5 turns per second is 480 counts per second, far below the counter's limit.
- **Glitch filter:** switch it on. It only removes very short spikes (1 µs in Espressif's example); the 3 ms
  bounce is handled by the counting.
- **Starting point:** Espressif's `rotary_encoder` example does the same with an EC11.
- **Direction:** if it counts the wrong way, swap the sign in the firmware.
- **Jog feel:** use the speed as well as the steps (faster turn = larger jumps), and let the value coast after a quick
  turn if a spinning wheel is wanted.
- **Console on USB-Serial/JTAG, not UART0.** UART0's output is GPIO43, now an input.

## Placement

| Ref | Position (mm) | Rotation | Side |
|---|---|---|---|
| ENC1 (pin A) | (116.1, 93.25), shaft at **(113.6, 100.75)** | 270° | front |
| R63, R65, C51 | (115.9, 95.8 / 97.7 / 99.6), below pin A | 0° / 180° / 180° | back |
| R64, R66, C52 | (111.3, 95.8 / 97.7 / 99.6), below pin B | 0° / 0° / 180° | back |

The shaft is centred under the D-pad and halfway between matrix rows 1 and 2 (user, 2026-12-23).

**The pins and tabs go through the board**, so the parts behind it made room:

- the pins point up, because the ESP32 module starts right below the tabs;
- the ESP32 module moved 1.5 mm down, with the parts next to it;
- the BOOT button moved 2.8 mm up, and its label is now beside it.

| From | To | Gap |
|---|---|---|
| Encoder tabs | ESP32 pads (back); the closest are 6, 7 and 8 | 0.39 mm |
| Right tab | Display module's edge (back) | 0.5 mm |
| Pins | BOOT button's clear area (back) | 0.25 mm |
| 22 mm knob | TRANSPOSE_2 (SW6), body / stem | 2.4 / 4.0 mm |
| 22 mm knob | D-pad DOWN (SW2), body | 4.3 mm |
| 22 mm knob | Display window | 6.3 mm |
| 22 mm knob | Nearest step buttons (SW11, SW15), body | 6.9 mm |

## Knob

- **22 mm is the practical limit.** TRANSPOSE_2's stem is then 4 mm from the knob, which may be tight for a finger beside a
  tall knob. A 16 mm knob leaves 7 mm. Try both on the first board.
- **Plastic, not metal:** the ESP32 antenna starts 3.5 mm from the knob (seen from above). Test Wi-Fi with the knob on.
- **Height:** the bare shaft ends 20 mm above the board, already the tallest part on the front. For a lower knob, cut the
  shaft by a few mm. The flat is only 7 mm long and the knob needs part of it.
- **3D model:** only the encoder is shown on the board. The knob will be designed with the 3D front interface (user,
  2026-12-23). A first 22 × 15 mm draft is kept in `components.3dshapes/Knob_Jog_D22mm_H15mm_Shaft6mmD.step`, not used
  anywhere yet; its shaft hole has no printing clearance.

## Assembly

The encoder is through-hole, with 5 joints (3 pins, 2 tabs). It is priced in `BOM.md` as soldered by hand.

- **Solder it before the display module**, which ends 0.5 mm from the right tab.
- **Check for solder bridges** between the tabs (GND) and the ESP32 pads next to them: pads 6–8 carry the SPI bus and an
  interrupt line.

## Links

| Part | Link |
|---|---|
| EC12E24104A6, LCSC | https://www.lcsc.com/product-detail/C351237.html |
| EC12E24104A6, maker's page | https://tech.alpsalpine.com/e/products/detail/EC12E24104A6/ |
| PEC16 datasheet | https://www.bourns.com/docs/product-datasheets/pec16.pdf |
| ESP32-S3 pulse counter (PCNT) | https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/pcnt.html |
| `rotary_encoder` example | https://github.com/espressif/esp-idf/tree/master/examples/peripherals/pcnt/rotary_encoder |

## Open

1. Buy one encoder and a knob, and test the feel and the finger room at TRANSPOSE_2.
2. Test Wi-Fi with the knob fitted.
