# Eurorack clock in and gate outs (uone brain)

Research and decisions for the brain's Eurorack clock input and its two gate outputs. The circuit is on the
`Gate` sub-sheet (`gate.kicad_sch`):

- **J10 = CLOCK IN**: a gate or clock from a Eurorack module, read on an interrupt pin.
- **J11 = GATE OUT 1/2**: two 0 / +5 V gates driven by GPIO pins, on one **stereo** jack: tip = gate 1, ring = gate 2,
  sleeve = GND.

Both are the same jack position as audio and MIDI: a Shou Han PJ-313D (desktop) or a Thonkiconn (rack, `JACKS.md`).
J10 is used mono (ring not connected).

## One stereo jack for both gates (user, 2026-12-24)

Until then each gate had its own jack (J11 and J12). J12 was removed to make room for a second USB-C port on the back edge.

| What you plug into J11 | Gate 1 | Gate 2 |
|---|---|---|
| 3.5 mm stereo plug to **two mono plugs** ("breakout" or "insert" cable) | on the tip cable | on the ring cable |
| Plain mono patch cable | works | shorted to GND by the plug, through R40: about 5 mA, no harm |
| Headphone splitter (stereo to two stereo) | **wrong cable** | both ends carry the same contacts |

- The circuit and the pins are the same as before: only the jack changed, so no GPIO was freed.
- **On a rack build, solder a stereo Thonkiconn here.** A mono one gives gate 1 only.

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
| Cable | Mono 3.5 mm patch cable. Sleeve = GND. J11 needs a stereo-to-two-mono cable to reach gate 2. |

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

## Gate outputs (J11)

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
                 R37 100k                     J11 sleeve = GND
                   │
                  GND

GPIO46 ── GATE_2 ── (same: R38 100k, U10, C26, R40 1k) ── J11 ring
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
the encoder (since 2026-12-23 they drive the USB host port, `USB_HOST.md`), so:

| Jack | Net | GPIO | Why this pin |
|---|---|---|---|
| J10 CLOCK IN | `CLOCK_IN` (active low) | **GPIO21** | Clean pin, interrupt capable, RTC GPIO (can also wake the chip from sleep). Not a strapping pin, so the 10 k pull-up is harmless at reset. |
| J11 tip, gate 1 | `GATE_1` | **GPIO45** | Strapping pin for VDD_SPI: it must read **0** at reset for the WROOM-1's 3.3 V flash. The gate's 100 k pull-down holds it at 0, which is what Espressif wants there anyway. |
| J11 ring, gate 2 | `GATE_2` | **GPIO46** | Strapping pin for boot mode / ROM log: **0** is the default and is needed for download mode. Same 100 k pull-down. |

GPIO45 and GPIO46 are full input/output pins on the S3 (ESP-IDF GPIO summary; on the
ESP32-S2, 46 is input-only, not on the S3). The strapping latches sample them only at
reset; after that they are ordinary GPIOs. Outputs with pull-downs are the safe use for
them: an input from outside could hold them high at reset and stop the board booting.

**Left free after this:** 3 (the last ADC1 pin), 42, 47, 48, and 43/44 (UART0). Since then all of them were used: the pin map is in `README.md`.

## Grounding

The jack sleeves join uone's GND (USB ground) to the Eurorack case ground. Gates and
clocks don't mind, but if the computer and the case ground differ, the stereo audio out J6
may hum. The same happens through the bus cable of a rack-powered module. What to do is in
`../../ARCHITECTURE.md`, *Power and ground*: power uone from the rack, or from a charger or a
battery, or use a USB isolator.

## Parts and cost

| Ref | Part | LCSC | Library | Unit price |
|---|---|---|---|---|
| J10, J11 | Shou Han PJ-313D | C668608 | Extended (feeder shared with J6, J8, J9) | $0.101 |
| U9, U10 | TI SN74LV1T34DCKR, SC-70-5 | C78541 | **Extended** | $0.127 (1–49), $0.114 (50+) |
| Q1 | MMBT3904, SOT-23 | C20526 | Basic | $0.010 |
| D6 | 1N4148W, SOD-123 | C81598 | Basic | $0.012 |
| R34, R35, R37, R38 | 100 kΩ 0603 | C25803 | Basic | $0.002 |
| R36 | 10 kΩ 0603 | C25804 | Basic | $0.002 |
| R39, R40 | 1 kΩ 0603 | C21190 | Basic | $0.002 |
| C25, C26 | 100 nF 0603 | C14663 | Basic | $0.004 |

Parts ≈ $0.50 per board. JLCPCB Economic PCBA: ≈ 49 joints × $0.0016 = $0.08 per board.
One new Extended part type (SN74LV1T34) = $3.07 per order.

| Boards | Parts + joints | Feeders | Total | Per board |
|---|---|---|---|---|
| 5 | $2.89 | $3.07 | $5.96 | **≈ $1.19** |
| 10 | $5.77 | $3.07 | $8.84 | **≈ $0.88** |
| 50 | $28.87 | $3.07 | $31.94 | **≈ $0.64** |

## Board placement

- **B.Cu (bottom)**, like everything on uone except the front panel (OLED window, the
  push8 buttons, `BUTTONS.md`, and the step matrix, `STEPS.md`) and the front jacks and USB-C of a rack build.
- **Positions:** J10 CLOCK IN at x = 129.68 and J11 GATE OUT 1/2 at x = 141.68, between MIDI IN and audio; y = 34.5,
  rotation −90°. The full connector order is in `README.md`. The barrels overhang the edge 2.5 mm.
- **Front labels (F.SilkS):** `CLOCK IN` and `GATE OUT 1/2`, 1.0 mm text centred at y = 53.0, just below the Thonkiconn
  holes, and a filled triangle (1.6 × 0.9 mm, y = 44.0–44.9) pointing at the edge.
- **LEDs:** D33 above J10; D34 (gate 1) and D35 (gate 2) side by side above J11 (`STEPS.md`).
- **The small parts** (2026-12-24), beside their jack's Thonkiconn pins, clear of the OLED module's back-side area (y ≥ 52.5):
  - left of J10: R34 → D6 in a row, with R36, Q1 (124.2, 50.6) and R35 below;
  - left of J11: two equal rows in signal order, R37 → U9 → C25 → R39 for gate 1 (y ≈ 48) and R38 → U10 → C26 → R40
    for gate 2 (y ≈ 51). Each capacitor is right at its buffer's VCC pin.
- No courtyard overlaps.
- **Routing (not done yet):** `CLOCK_IN`, `GATE_1` and `GATE_2` run to the module U1
  (pads 23 / 26 / 16); `VBUS` comes from the USB power port or the rack.
- **Eurorack version (`JACKS.md`):** the same positions take a Thonkiconn on the front. J11 needs the stereo one (PJ366ST).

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
