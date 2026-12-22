# Eurorack clock in and gate outs (uone brain)

Research and decisions for the brain's three Eurorack-level jacks. The circuit is on the
`Gate` sub-sheet (`gate.kicad_sch`):

- **J10 = CLOCK IN**: a gate or clock from a Eurorack module, read on an interrupt pin.
- **J11 = GATE OUT 1** and **J12 = GATE OUT 2**: 0 / +5 V gates driven by GPIO pins.

All three are 3.5 mm jacks used **mono** (tip = signal, sleeve = GND, ring not connected),
the same Shou Han PJ-313D as the audio and MIDI jacks.

- Researched: 2026-12-21.
- Prices: JLCPCB catalog snapshot of 2026-12-19 (Konnect JLCPCB database). Re-check stock
  before ordering.

## What a Eurorack jack can see

From the **Doepfer A-100 technical details**, the de-facto Eurorack spec:

| Item | Value |
|---|---|
| Gate / trigger / clock level | **0 / +5 V typical**. Some modules send +8, +10 or +12 V. |
| What counts as high / low | **High above about +3 V, low below 1 V.** |
| What an input must survive | "All A-100 modules will withstand gate/trigger/clock signals up to **+12 V**." |
| Other signals that can be patched in by mistake | LFO ±2.5 V, envelope 0–8 V, audio ±5 V (10 Vpp); in practice anything between the rails, **−12 V to +12 V**. |
| Cable | Mono 3.5 mm patch cable. Sleeve = GND. |

So an input has to read a 3 V gate and survive ±12 V forever, and an output has to give
more than 3 V and survive being patched into another output, or into ±12 V.

uone has only **USB 5 V (VBUS) and 3.3 V**: no ±12 V. That rules out the op-amp and
12 V-transistor outputs that many modules use (see below).

## Clock input (J10)

### How the praised modules do it

| Module | MCU | Input circuit | Threshold | −12 V in |
|---|---|---|---|---|
| **Mutable Instruments Marbles v70** | STM32F405, 3.3 V | tip → **100 k** → MMBT3904 base; **100 k** base → GND; **1N4148** GND → base (clamp); emitter GND; collector → **10 k** to +3.3 V → MCU | ≈ 1.3–2.1 V | base clamped at −0.7 V by the diode |
| Ornament & Crime rev2e | Teensy 3.2, 3.3 V | tip → 100 k → MMBT3904; 33 k base → GND; collector to the MCU pin with its internal pull-up | ≈ 2.7 V | base at −3 V (33 k / 133 k), safe |
| Mutable Instruments Grids v02 | ATmega328, 5 V | tip → 100 k → MMBT3904; 1 M base → GND; 10 k to +5 V | ≈ 0.7 V | base at −10.9 V: the B-E junction breaks down (through 100 k), which slowly lowers hFE |
| Music Thing Workshop System Computer | RP2040, 3.3 V | tip → 100 k → MMDT3904; no base pull-down; MCU pull-up. Its note: "above 0.4 V = pulse, from Branches" | ≈ 0.4–0.7 V | unclamped |
| Electro-Smith Daisy Patch SM | STM32H750, 3.3 V | inside the module; spec: −12 V to +12 V, **100 k** input impedance | — | tolerant |

All of them use the same idea: **a series resistor in the 100 k range and an NPN
transistor as a level shifter**. The transistor isolates the MCU pin completely: the pin
only ever sees 0 V or 3.3 V, whatever is patched in.

### Chosen: the Marbles circuit

```
                                         +3V3
                                          │
                                         R36 10k
                                          │
J10 tip ── R34 100k ──┬──────┬── B  Q1    ├──── CLOCK_IN → GPIO21 (active low)
                      │      │     MMBT3904
                    R35    D6 K         E
                    100k  1N4148W       │
                      │      │ A        │
GND ──────────────────┴──────┴──────────┘
J10 sleeve = GND, ring = not connected
```

Marbles has the best margins of the five on a 3.3 V MCU: a threshold well between
Doepfer's 1 V and 3 V, a clamp diode for negative inputs, and an explicit pull-up (no
reliance on the MCU's weak internal one). All four part types are Basic at JLCPCB, and the
1N4148W is already on uone (D5, MIDI IN).

| Check | Value |
|---|---|
| Pull-up current (Q1 on) | 3.3 V / 10 k = 0.33 mA |
| Base current needed | 3.3 µA at hFE 100 (typ.), 8.3 µA at hFE 40 (MMBT3904 min.) |
| Current in R35 at Vbe 0.65 V | 6.5 µA |
| **Threshold** | 0.65 V + 100 k × (6.5 + 3.3) µA ≈ **1.6 V** (typ.); 2.1 V worst case; starts at ≈ 1.3 V |
| +12 V in | base current ≈ 107 µA: Q1 hard on, nothing else happens |
| −12 V in | D6 holds the base at −0.7 V and takes 113 µA. Without D6 the base would sit at −6 V, the MMBT3904's VEBO limit. |
| Input impedance | 200 k below the threshold, ≈ 100 k above (Patch SM: 100 k) |
| Speed | Turn-off storage time is a few µs; fine for 1 ms triggers and clocks into the kHz range |

**Firmware:** the circuit inverts. Jack high → Q1 on → `CLOCK_IN` low. Nothing plugged
in → `CLOCK_IN` high (R35 holds Q1 off). So **the clock edge is the falling edge**
(`GPIO_INTR_NEGEDGE`). All ESP32-S3 GPIOs can interrupt; the S3 also has a GPIO glitch
filter if a long cable ever picks up noise.

## Gate outputs (J11, J12)

### How the praised modules do it

| Module | Output circuit | Level | Fits uone? |
|---|---|---|---|
| **Mutable Instruments Grids v02** | 74HC595 at **+5 V** → **1.0 k** → tip | 0 / +5 V | **Yes**: same idea with a 3.3 → 5 V buffer |
| Mutable Instruments Marbles v70 | GPIO → 10 k → LM324 (gain 1 + 56 k / 39 k = 2.44) at ±12 V → 1.0 k → tip | 0 / +8 V | No: needs ±12 V |
| Music Thing Workshop System Computer | GPIO → 10 k → NPN; collector 10 k to +12 V, 15 k to GND | 0 / +6.5 V, inverted | No: needs +12 V, and the gate is high until the firmware starts |
| Electro-Smith Daisy Patch SM | inside the module; spec 0–5 V, 100 Ω output impedance | 0 / +5 V | Same spec as ours |
| Bare 3.3 V GPIO → resistor | — | 0 / +3.3 V | No: barely above Doepfer's 3 V, and the pin meets ±12 V directly |

The common points: **5 V or more**, a **series resistor of about 1 k** between the driver and
the tip (Grids, Marbles), and **nothing on the jack that ±12 V can damage**.

### Chosen: 3.3 → 5 V buffer + 1 k (Grids level, Patch SM spec)

```
GPIO45 ── GATE_1 ──┬── A  U9 SN74LV1T34  Y ── R39 1k ── J11 tip
                   │      VCC = VBUS (C25 100 nF)
                 R37 100k                     J11 sleeve = GND, ring = not connected
                   │
                  GND

GPIO46 ── GATE_2 ── (same: R38 100k, U10, C26, R40 1k) ── J12 tip
```

| Buffer | Why / why not |
|---|---|
| **TI SN74LV1T34** (C78541) | **Chosen.** A single buffer made for 3.3 → 5 V: VCC 1.6–5.5 V, so it works at any USB voltage. VIH 2.03 V at 5 V (the GPIO gives ≥ 2.64 V). Push-pull, ±25 mA, clamp diodes rated ±20 mA. |
| 74AHCT1G125 (UMW C20617903 $0.053, TI C7484 $0.126) | Runner-up. Same job, cheaper, but VCC must stay ≥ 4.5 V; USB VBUS on a long cable can sag close to that. Also has an OE pin to tie. |
| 74LVC1G07 (already on uone, MIDI OUT) | Open drain with a pull-up to 5 V would reuse the feeder, but its output has no clamp to VCC and an absolute max of 6.5 V: +12 V patched in would exceed it. |
| NPN + pull-up to 5 V | Basic parts only (no feeder), but it inverts, so the gate is high while the ESP32 boots, and the high side is only the pull-up resistor. |

| Check | Value |
|---|---|
| Gate high | ≈ VBUS (5 V) into a 100 k input; ≥ 4.5 V into a 10 k LED-driver input |
| Output impedance | 1 k + ≈ 25 Ω |
| Shorted to GND (patch cable to a sleeve) | 5 mA, continuous OK |
| Patched into +12 V (stiff) | (12 − 5 − 0.5) V / 1 k = 6.5 mA into VBUS through the upper clamp, within ±20 mA |
| Patched into −12 V (stiff) | (12 − 0.5) V / 1 k = 11.5 mA through the lower clamp, within ±20 mA |
| Patched into another module's output (≈ 1 k) | about half of the above |
| During boot | R37 / R38 and the ESP32's own weak pull-downs hold the buffer inputs low: **both gates stay at 0 V** until the firmware drives them |

## Pins

After MIDI (GPIO17/18) the clean free GPIOs were 3, 21, 42, 47, 48, plus 43/44 (UART0,
boot log) and 45/46 (strapping). 42 was kept for the LED latch (now `SPI_CS2`, `STEPS.md`) and 47/48 for
the encoder, so:

| Jack | Net | GPIO | Why this pin |
|---|---|---|---|
| J10 CLOCK IN | `CLOCK_IN` (active low) | **GPIO21** | Clean pin, interrupt capable, RTC GPIO (can also wake the chip from sleep). Not a strapping pin, so the 10 k pull-up is harmless at reset. |
| J11 GATE OUT 1 | `GATE_1` | **GPIO45** | Strapping pin for VDD_SPI: it must read **0** at reset for the WROOM-1's 3.3 V flash. The gate's 100 k pull-down holds it at 0, which is what Espressif wants there anyway. |
| J12 GATE OUT 2 | `GATE_2` | **GPIO46** | Strapping pin for boot mode / ROM log: **0** is the default and is needed for download mode. Same 100 k pull-down. |

GPIO45 and GPIO46 are full input/output pins on the S3 (ESP-IDF GPIO summary; on the
ESP32-S2, 46 is input-only, not on the S3). The strapping latches sample them only at
reset; after that they are ordinary GPIOs. Outputs with pull-downs are the safe use for
them: an input from outside could hold them high at reset and stop the board booting.

**Left free after this:** 3 (the last ADC1 pin), 42, 47, 48, and 43/44 (UART0).

## Grounding

The jack sleeves join uone's GND (USB ground) to the Eurorack case ground. Gates and
clocks don't mind, but if the computer and the case ground differ, the stereo audio out J6
may hum. If it does: power uone from a USB charger or a battery instead of the computer,
or use a USB isolator.

## Parts and cost

| Ref | Part | LCSC | Library | Unit price |
|---|---|---|---|---|
| J10–J12 | Shou Han PJ-313D | C668608 | Extended (feeder shared with J6, J8, J9) | $0.101 |
| U9, U10 | TI SN74LV1T34DCKR, SC-70-5 | C78541 | **Extended** | $0.127 (1–49), $0.114 (50+) |
| Q1 | MMBT3904, SOT-23 | C20526 | Basic | $0.010 |
| D6 | 1N4148W, SOD-123 | C81598 | Basic | $0.012 |
| R34, R35, R37, R38 | 100 kΩ 0603 | C25803 | Basic | $0.002 |
| R36 | 10 kΩ 0603 | C25804 | Basic | $0.002 |
| R39, R40 | 1 kΩ 0603 | C21190 | Basic | $0.002 |
| C25, C26 | 100 nF 0603 | C14663 | Basic | $0.004 |

Parts ≈ $0.60 per board. JLCPCB Economic PCBA: ≈ 55 joints × $0.0016 = $0.09 per board.
One new Extended part type (SN74LV1T34) = $3.07 per order.

| Boards | Parts + joints | Feeders | Total | Per board |
|---|---|---|---|---|
| 5 | $3.44 | $3.07 | $6.51 | **≈ $1.30** |
| 10 | $6.87 | $3.07 | $9.94 | **≈ $0.99** |
| 50 | $34.35 | $3.07 | $37.42 | **≈ $0.75** |

## Board placement

- **B.Cu (bottom)**, like everything on uone except the front panel (OLED window, the
  push8 buttons, `BUTTONS.md`, and the step rows, `STEPS.md`).
- **Jack order on the top board edge**, from the USB side, matching the front labels:
  USB-C J5 (x = 178.68), audio J6 (165.68), MIDI IN J8 (153.68), MIDI OUT J9 (141.68),
  **CLOCK IN J10 (129.68), GATE OUT 1 J11 (117.68), GATE OUT 2 J12 (105.68)**. All at
  y = 34.5, rotation −90°, 12 mm apart. (The user shifted the row by −2.32 mm in x after the
  first placement at 181 … 108; the small parts and labels moved with it.) The barrels overhang the edge 2.5 mm, as for J6.
- **Front labels (F.SilkS):** `CLOCK IN`, `GATE OUT 1`, `GATE OUT 2`, 1.0 mm text centred at
  y = 40.3 with a filled triangle (1.6 × 1.1 mm, y = 38.2–39.3) pointing at the jack. They sit
  between the jack's two locating-peg holes (y = 37.0 and 43.0).
- **The small parts:** in two rows (y = 47.8 / 50.8) under their jack, clear of the OLED
  module's back-side area (y ≥ 52.5):
  - under J10 (x = 129.68): R34, R35, D6 (row 1, x = 124.68 / 128.18 / 132.68), Q1
    (125.68, 50.5), R36 (129.68, row 2);
  - under J11 (x = 117.68): R37, U9, R39 (row 1, x = 114.18 / 117.68 / 121.18), C25 (row 2);
  - under J12 (x = 105.68): R38, U10, R40 (row 1, x = 102.18 / 105.68 / 109.18), C26
    (row 2).
- No courtyard overlaps. The smallest gaps are 0.27 mm (Q1 to R34 / R35) and 0.4 mm (D6 to
  J10). Q1 clears the OLED area by 0.3 mm.
- **Routing (not done yet):** `CLOCK_IN`, `GATE_1` and `GATE_2` run to the module U1
  (pads 23 / 26 / 16); `VBUS` comes from the USB-C J5.
- **Eurorack version (later, see `JACKS.md`):** three mono Thonkiconns (PJ398SM), the
  same as the audio outs.

## References

- Doepfer A-100 technical details (levels, +12 V tolerance, high / low thresholds):
  https://doepfer.de/a100_man/a100t_e.htm
- Mutable Instruments Marbles v70 schematic (clock inputs p. 3, gate outputs p. 4):
  https://pichenettes.github.io/mutable-instruments-documentation/modules/marbles/downloads/marbles_v70.pdf
- Mutable Instruments Grids v02 schematic:
  https://pichenettes.github.io/mutable-instruments-documentation/modules/grids/downloads/grids_v02.pdf
- Ornament & Crime rev2e schematic: https://github.com/mxmxmx/O_C/blob/master/hardware/o_c_rev2e_schematic.pdf
- Music Thing Modular Workshop System Computer Rev 1.0.0 schematic (p. 5):
  https://github.com/TomWhitwell/Workshop_Computer/blob/main/documentation/computer_Rev_1_0_0_Schematic.pdf
- Electro-Smith Daisy Patch SM datasheet v1.0.5 (gate in / out specs):
  https://daisy.nyc3.cdn.digitaloceanspaces.com/products/patch-sm/ES_Patch_SM_datasheet_v1.0.5.pdf
- ESP32-S3 datasheet v2.2, Boot Configurations (strapping pins):
  https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf
- ESP-IDF GPIO & RTC GPIO, ESP32-S3:
  https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html
- SN74LV1T34 datasheet: https://www.ti.com/lit/ds/symlink/sn74lv1t34.pdf
- SN74AHCT1G125 datasheet: https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf
