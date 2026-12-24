# BOM and cost: uone

What one uone board costs, with the PCB and JLCPCB assembly (PCBA). Recalculated 2026-12-24 from
the board for the **desktop build** (221 parts: both USB-C ports on the back edge, one gate jack, the encoder), with part prices of 2026-12-21 (2026-12-19 for the
parts marked ²). All prices in USD.

| Per board | 5 boards | 10 boards | 50 boards |
|---|---|---|---|
| **Both sides assembled by JLCPCB** | **$56.58** | **$36.63** | **$20.96** |
| With the display (~$15) | ~$72 | ~$52 | ~$36 |
| Back assembled, front hand-soldered | ~$34 | ~$25 | ~$18 |
| With the display (~$15) | ~$49 | ~$40 | ~$33 |

The USB host port (`USB_HOST.md`) is $1.69 / $1.23 / $0.72 of the first line. The encoder
with its six small parts (`ENCODERS.md`) is $1.49 / $1.13 / $0.90, without a knob.

Not included: shipping, taxes, the encoder knob, the printed case and the other items under
[What could change these numbers](#what-could-change-these-numbers).

## Parts

221 parts of 56 types, plus the display. This is the desktop build: PJ-313D jacks and horizontal USB-C connectors. "Each" is the price at 5 boards; the three totals are per board,
at the price break for that many boards. Stock is from 2026-12-21.

| # | Part | MPN | LCSC | Library | Refs | Qty | Each | ×5 | ×10 | ×50 | Stock |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ESP32-S3 module, 16 MB flash, 8 MB PSRAM | ESP32-S3-WROOM-1-N16R8 | [C2913202](https://jlcpcb.com/partdetail/C2913202) | Extended | U1 | 1 | 5.421 | 5.421 | 4.756 | 4.237 | 17,561 |
| 2 | Alps front button | SKHMQLE010 | [C139767](https://jlcpcb.com/partdetail/C139767) | Extended | SW1–SW8, SW11–SW26 | 24 | 0.080 | 1.920 | 1.920 | 1.920 | 3,169 |
| 3 | Audio DAC | PCM5100APWR | [C131154](https://jlcpcb.com/partdetail/C131154) | Extended | U5 | 1 | 1.801 | 1.801 | 1.532 | 1.363 | 1,535 |
| 4 | microSD socket ¹ | DM3AT-SF-PEJM5 | [C114218](https://jlcpcb.com/partdetail/C114218) | Extended | J1 | 1 | 1.383 | 1.383 | 1.158 | 1.036 | 2,614 |
| 5 | Encoder, soldered by hand ² | EC12E24104A6 | [C351237](https://jlcpcb.com/partdetail/C351237) | Extended | ENC1 | 1 | 1.145 | 1.145 | 0.940 | 0.837 | 1,151 |
| 6 | 3.3 V audio regulator | LD2981ABU33TR | [C221514](https://jlcpcb.com/partdetail/C221514) | Extended | U6 | 1 | 0.861 | 0.861 | 0.686 | 0.598 | 554 |
| 7 | I²C bus connector, side entry | S5B-PH-SM4-TB(LF)(SN) | [C265104](https://jlcpcb.com/partdetail/C265104) | Extended | J2, J3 | 2 | 0.340 | 0.680 | 0.680 | 0.552 | 4,541 |
| 8 | MIDI IN optocoupler | H11L1SR2M | [C20082](https://jlcpcb.com/partdetail/C20082) | Extended | U7 | 1 | 0.549 | 0.549 | 0.430 | 0.379 | 18,417 |
| 9 | 3.5 mm TRS jack | PJ-313D | [C668608](https://jlcpcb.com/partdetail/C668608) | Extended | J6, J8–J11 | 5 | 0.101 | 0.505 | 0.405 | 0.355 | 15,778 |
| 10 | Bus ESD protection ¹ | USBLC6-4SC6 | [C111212](https://jlcpcb.com/partdetail/C111212) | Extended | D1, D2 | 2 | 0.230 | 0.460 | 0.460 | 0.362 | 15,149 |
| 11 | USB-C connector, horizontal (power and host ports) | TYPE-C-31-M-12 | [C165948](https://jlcpcb.com/partdetail/C165948) | Extended | J5, J15 | 2 | 0.186 | 0.372 | 0.372 | 0.294 | 226,833 |
| 12 | 74HC165 button shift register | 74HC165D,653 | [C5613](https://jlcpcb.com/partdetail/C5613) | Preferred | U2, U11, U13 | 3 | 0.096 | 0.288 | 0.288 | 0.198 | 180,915 |
| 13 | 74HC595 LED shift register | 74HC595D,118 | [C5947](https://jlcpcb.com/partdetail/C5947) | Basic | U12, U14, U17 | 3 | 0.095 | 0.285 | 0.285 | 0.195 | 454,090 |
| 14 | USB switch ² | FSUSB42MUX | [C11355](https://jlcpcb.com/partdetail/C11355) | Extended | U20 | 1 | 0.276 | 0.276 | 0.276 | 0.212 | 27,378 |
| 15 | Gate out buffer | SN74LV1T34DCKR | [C78541](https://jlcpcb.com/partdetail/C78541) | Extended | U9, U10 | 2 | 0.127 | 0.254 | 0.254 | 0.228 | 14,163 |
| 16 | 22 µF 0805 | CL21A226MAQNNNE | [C45783](https://jlcpcb.com/partdetail/C45783) | Basic | C6, C20, C44, C45, C49 | 5 | 0.050 | 0.250 | 0.250 | 0.205 | 4,163,820 |
| 17 | Rack audio op-amp | TL072HIDR | [C4370389](https://jlcpcb.com/partdetail/C4370389) | Extended | U18 | 1 | 0.207 | 0.207 | 0.207 | 0.163 | 21,594 |
| 18 | 3.3 V regulator, 1 A | AMS1117-3.3 | [C6186](https://jlcpcb.com/partdetail/C6186) | Basic | U3 | 1 | 0.200 | 0.200 | 0.200 | 0.155 | 675,502 |
| 19 | Red LED 0603 | KT-0603R | [C2286](https://jlcpcb.com/partdetail/C2286) | Basic | D3, D7–D22, D31–D36, D44, D45 | 25 | 0.008 | 0.200 | 0.200 | 0.200 | 9,372,885 |
| 20 | 10 µF 0805 | CL21A106KAYNNNE | [C15850](https://jlcpcb.com/partdetail/C15850) | Basic | C5, C7, C10, C14, C21, C40, C46–C48 | 9 | 0.022 | 0.198 | 0.198 | 0.153 | 8,260,745 |
| 21 | Rack 12 V → 5 V converter | TPS54202DDCR | [C191884](https://jlcpcb.com/partdetail/C191884) | Extended | U19 | 1 | 0.169 | 0.169 | 0.169 | 0.132 | 97,700 |
| 22 | 100 nF 0603 ¹ | CC0603KRX7R9BB104 | [C14663](https://jlcpcb.com/partdetail/C14663) | Basic | C1, C3, C8, C9, C11–C13, C17, C22–C30, C33, C38, C39, C41, C42, C50, C53, C54 | 25 | 0.004 | 0.100 | 0.100 | 0.100 | 36,240,660 |
| 23 | RGB status LED | WS2812B-2020-V6 | [C52917434](https://jlcpcb.com/partdetail/C52917434) | Extended | D4 | 1 | 0.091 | 0.091 | 0.091 | 0.073 | 950,672 |
| 24 | USB ESD protection | USBLC6-2SC6 | [C2827654](https://jlcpcb.com/partdetail/C2827654) | Extended | U4, U22 | 2 | 0.045 | 0.090 | 0.090 | 0.070 | 216,402 |
| 25 | USB host 5 V switch ² | SY6280AAC | [C55136](https://jlcpcb.com/partdetail/C55136) | Extended | U21 | 1 | 0.086 | 0.086 | 0.086 | 0.068 | 65,487 |
| 26 | MIDI OUT buffer | 74LVC1G07GW,125 | [C282345](https://jlcpcb.com/partdetail/C282345) | Extended | U8 | 1 | 0.085 | 0.085 | 0.085 | 0.066 | 11,745 |
| 27 | USB / rack power switch | AO3401A | [C15127](https://jlcpcb.com/partdetail/C15127) | Basic | Q2 | 1 | 0.079 | 0.079 | 0.079 | 0.062 | 1,670,097 |
| 28 | Schottky diode, 1 A | B5819W SL | [C8598](https://jlcpcb.com/partdetail/C8598) | Basic | D41–D43 | 3 | 0.024 | 0.072 | 0.072 | 0.072 | 1,479,461 |
| 29 | 10 µH inductor, 5 × 5 mm | ANR5020T100M | [C7427106](https://jlcpcb.com/partdetail/C7427106) | Extended | L1 | 1 | 0.060 | 0.060 | 0.060 | 0.060 | 20,202 |
| 30 | Polyfuse 1812, 1.1 A hold ¹ | SMD1812B110TF/33 | [C269134](https://jlcpcb.com/partdetail/C269134) | Extended | F1 | 1 | 0.059 | 0.059 | 0.059 | 0.059 | 373,968 |
| 31 | 4 × 1 kΩ array | 4D03WGJ0102T5E | [C20197](https://jlcpcb.com/partdetail/C20197) | Basic | RN3, RN4, RN7, RN8, RN15, RN16 | 6 | 0.009 | 0.054 | 0.054 | 0.054 | 414,462 |
| 32 | 6.2 V zener | BZT52C6V2 | [C19077403](https://jlcpcb.com/partdetail/C19077403) | Preferred | D37–D40 | 4 | 0.013 | 0.052 | 0.052 | 0.052 | 164,623 |
| 33 | 4 × 10 kΩ array | 4D03WGJ0103T5E | [C29718](https://jlcpcb.com/partdetail/C29718) | Basic | RN1, RN2, RN5, RN6, RN13, RN14 | 6 | 0.007 | 0.042 | 0.042 | 0.042 | 1,262,923 |
| 34 | RST / BOOT button | TS-1187A-B-A-B | [C318884](https://jlcpcb.com/partdetail/C318884) | Basic | SW9, SW10 | 2 | 0.020 | 0.040 | 0.040 | 0.040 | 663,836 |
| 35 | Ferrite 120 Ω 0603 | BLM18PG121SN1D | [C14709](https://jlcpcb.com/partdetail/C14709) | Basic | FB1, FB2 | 2 | 0.014 | 0.028 | 0.028 | 0.028 | 3,152,163 |
| 36 | 10 kΩ 0603 ¹ | 0603WAF1002T5E | [C25804](https://jlcpcb.com/partdetail/C25804) | Basic | R1–R4, R7, R23, R29, R36, R41, R42, R44, R49, R50, R57 | 14 | 0.002 | 0.028 | 0.028 | 0.028 | 46,227,898 |
| 37 | 1N4148W diode | 1N4148W | [C81598](https://jlcpcb.com/partdetail/C81598) | Basic | D5, D6 | 2 | 0.012 | 0.024 | 0.024 | 0.024 | 2,902,930 |
| 38 | 1 nF 0603 | CL10B102KB8NNNC | [C1588](https://jlcpcb.com/partdetail/C1588) | Basic | C18, C19, C34, C35 | 4 | 0.005 | 0.020 | 0.020 | 0.020 | 5,022,008 |
| 39 | 4.7 µF 0805 ¹ | CL21A475KAQNNNE | [C1779](https://jlcpcb.com/partdetail/C1779) | Basic | C2 | 1 | 0.019 | 0.019 | 0.019 | 0.019 | 1,546,752 |
| 40 | 1.2 kΩ 0603 ¹ | 0603WAF1201T5E | [C22765](https://jlcpcb.com/partdetail/C22765) | Basic | R15–R20 | 6 | 0.003 | 0.018 | 0.018 | 0.018 | 1,473,815 |
| 41 | 1 kΩ 0603 | 0603WAF1001T5E | [C21190](https://jlcpcb.com/partdetail/C21190) | Basic | R24, R39, R40, R45, R46, R53, R54, R65, R66 | 9 | 0.002 | 0.018 | 0.018 | 0.018 | 32,729,851 |
| 42 | 2.2 µF 0603 | CL10A225KO8NNNC | [C23630](https://jlcpcb.com/partdetail/C23630) | Basic | C15, C16 | 2 | 0.008 | 0.016 | 0.016 | 0.016 | 2,495,268 |
| 43 | 100 Ω 1206 | 1206W4F1000T5E | [C17901](https://jlcpcb.com/partdetail/C17901) | Basic | R31–R33 | 3 | 0.005 | 0.015 | 0.015 | 0.015 | 1,425,918 |
| 44 | 100 pF 0603 | CL10C101JB8NNNC | [C14858](https://jlcpcb.com/partdetail/C14858) | Basic | C36, C37, C43 | 3 | 0.005 | 0.015 | 0.015 | 0.015 | 5,151,805 |
| 45 | 100 kΩ 0603 | 0603WAF1003T5E | [C25803](https://jlcpcb.com/partdetail/C25803) | Basic | R34, R35, R37, R38, R55, R61, R62 | 7 | 0.002 | 0.014 | 0.014 | 0.014 | 17,391,848 |
| 46 | NPN transistor | MMBT3904 | [C20526](https://jlcpcb.com/partdetail/C20526) | Basic | Q1 | 1 | 0.010 | 0.010 | 0.010 | 0.010 | 3,270,921 |
| 47 | 2.2 kΩ 0603 | 0603WAF2201T5E | [C4190](https://jlcpcb.com/partdetail/C4190) | Basic | R5, R25, R26, R47, R48 | 5 | 0.002 | 0.010 | 0.010 | 0.010 | 4,550,930 |
| 48 | 1 µF 0603 | CL10A105KB8NNNC | [C15849](https://jlcpcb.com/partdetail/C15849) | Basic | C4 | 1 | 0.009 | 0.009 | 0.009 | 0.009 | 12,399,563 |
| 49 | 5.1 kΩ 0603 | 0603WAF5101T5E | [C23186](https://jlcpcb.com/partdetail/C23186) | Basic | R21, R22, R63, R64 | 4 | 0.002 | 0.008 | 0.008 | 0.008 | 12,511,551 |
| 50 | 10 nF 0603 ² | 0603B103K500NT | [C57112](https://jlcpcb.com/partdetail/C57112) | Basic | C51, C52 | 2 | 0.004 | 0.008 | 0.008 | 0.008 | 4,043,001 |
| 51 | 10 Ω 1206 | 1206W4F100JT5E | [C17903](https://jlcpcb.com/partdetail/C17903) | Basic | R30 | 1 | 0.005 | 0.005 | 0.005 | 0.005 | 1,433,292 |
| 52 | 33 kΩ 0603 | 0603WAF3302T5E | [C4216](https://jlcpcb.com/partdetail/C4216) | Basic | R51, R52 | 2 | 0.002 | 0.004 | 0.004 | 0.004 | 1,908,749 |
| 53 | 13 kΩ 0603 | 0603WAF1302T5E | [C22797](https://jlcpcb.com/partdetail/C22797) | Basic | R56, R60 | 2 | 0.002 | 0.004 | 0.004 | 0.004 | 508,510 |
| 54 | 56 kΩ 0603 ² | 0603WAF5602T5E | [C23206](https://jlcpcb.com/partdetail/C23206) | Basic | R58, R59 | 2 | 0.002 | 0.004 | 0.004 | 0.004 | 654,341 |
| 55 | 220 Ω 0603 | 0603WAF2200T5E | [C22962](https://jlcpcb.com/partdetail/C22962) | Basic | R27 | 1 | 0.002 | 0.002 | 0.002 | 0.002 | 2,799,685 |
| 56 | 270 Ω 0603 | 0603WAF2700T5E | [C22966](https://jlcpcb.com/partdetail/C22966) | Basic | R28 | 1 | 0.002 | 0.002 | 0.002 | 0.002 | 626,915 |
| | **Parts total per board** | | | | | **221** | | **18.62** | **16.86** | **14.87** | |
| 57 | 2.42" OLED, SSD1309, 128 × 64, I²C, 4-pin | generic module | – | – | J4 | 1 | ~15 | ~15 | ~15 | ~15 | – |

- **Desktop or rack build:** every jack position takes a PJ-313D or a Thonkiconn (`JACKS.md`), and each USB-C port takes a
  horizontal or a vertical connector. **Fit only one connector per port**, never both (`USB_HOST.md`).
- **Rack build, changes to the order:**
  - leave out the five PJ-313D: saves $0.86 / $0.61 / $0.43 per board;
  - fit J14 and J16 instead of J5 and J15: 2 × GT-USB-7051A ([C2843970](https://jlcpcb.com/partdetail/C2843970), Extended,
    $0.414 each at 5 or 10 boards, $0.314 at 50; stock 5,681 ²): adds $0.46 / $0.46 / $0.33 per board;
  - both sides assembled that makes $56.17 / $36.48 / $20.85 per board.
- **Rack build, bought and soldered by the user:** five stereo Thonkiconns (about £0.49 each at Thonk) and
  the power connector J13 (2×5 box header, [C5665](https://jlcpcb.com/partdetail/C5665), $0.10). Not in the totals.
- KO1 (case-rail keep-out) is only a drawing; there is nothing to buy.
- **Library:** Basic and Preferred parts have no feeder fee on Economic PCBA. 21 of the 56 types are
  Extended. Standard PCBA charges a feeder fee for every type.

- **² Newer parts** (USB host port, vertical USB-C, encoder): price and stock from the catalog of 2026-12-19.

### ¹ Parts without a part number in the schematic

These refs have no LCSC number yet. The parts below were picked only to price them; **confirm
them before ordering**, then add the numbers to the schematic.

| Refs | Priced with | Notes |
|---|---|---|
| C1 | C14663, 100 nF 50 V X7R | Same part as the other 100 nF |
| C2 | C1779, 4.7 µF 25 V X5R | Basic |
| R1–R4 | C25804, 10 kΩ 1 % | Same part as the other 10 kΩ |
| R15–R20 | C22765, 1.2 kΩ 1 % | Basic |
| D1, D2 | C111212, ST USBLC6-4SC6, $0.230 | Original ST. Cheaper copies: TECH PUBLIC C5197386, $0.048 |
| F1 | C269134, Brightking SMD1812B110TF/33, $0.059 | 1.1 A hold, 1.95 A trip, 33 V, 2 mm high. Alternative: TECHFUSE mSMD110-33V, C70119, $0.068 |
| J1 | C114218, Hirose DM3AT-SF-PEJM5, $1.383 | The same MPN with suffix (21), C49260564, is $0.884: check what the suffix means first |

## PCB

2 layers, FR-4, 1.6 mm, 100 × 100 mm.

| Boards | Order | Per board | Source |
|---|---|---|---|
| 5 | $4.00 | $0.80 | Comparison site |
| 10 | $5.00 | $0.50 | Comparison site |
| 50 | ~$48 | ~$0.96 | Estimated between its prices for 30 ($32.80) and 100 ($85.40) boards |

- JLCPCB advertises $2 for five boards; per a third-party report it now applies only to orders from its desktop app.
- **Keep the board at 100 × 100 mm or less:** 101 mm is listed at about $9.
- **0.2 mm vias under U1 can be made:** JLCPCB lists 0.15 mm as its smallest hole on 2 layers.
  KiCad's 0.3 mm rule still flags them in DRC. Check the quote for an extra charge.

## Assembly

864 solder joints per board (desktop build): 168 on the front (buttons and LEDs), 696 on the back
(the display header, J13, the Thonkiconn holes and the 5 joints of the encoder are not counted: they are soldered by hand).
Economic PCBA does one side only, so assembling both sides needs Standard PCBA.

### Option A: Standard PCBA, both sides

| Fee per order | 5 or 10 boards | 50 boards |
|---|---|---|
| Setup, double-sided | $51.12 | $51.12 |
| Stencils, double-sided | $16.42 | $16.42 |
| Feeder loading, 55 part types × $1.53 | $84.15 | $84.15 |
| Fixtures (2 up to 29 boards, 3 up to 99) | $16.42 | $24.63 |
| Stencil storage | $4.93 | $4.93 |
| Fixture storage | $4.93 | $4.93 |
| Packing | $0.50 | $0.50 |
| Parts placement check | $0.45 | $0.45 |
| **Total per order** | **$178.92** | **$187.13** |

| Per board | 5 boards | 10 boards | 50 boards |
|---|---|---|---|
| Parts | $18.62 | $16.86 | $14.87 |
| PCB | $0.80 | $0.50 | $0.96 |
| Soldering, 864 joints × $0.0016 | $1.38 | $1.38 | $1.38 |
| Share of the fees | $35.78 | $17.89 | $3.74 |
| **Total per board** | **$56.58** | **$36.63** | **$20.96** |
| **Total order** | **$283** | **$366** | **$1,048** |

### Option B: Economic PCBA on the back, front soldered by hand

| Fee per order | |
|---|---|
| Setup | $8.18 |
| Stencil | $1.53 |
| Feeder loading, 19 Extended types × $3.07 | $58.33 |
| **Total per order** | **$68.04** |

| Per board | 5 boards | 10 boards | 50 boards |
|---|---|---|---|
| Parts, front ones included | $18.62 | $16.86 | $14.87 |
| PCB | $0.80 | $0.50 | $0.96 |
| Soldering the back, 696 joints × $0.0016 | $1.11 | $1.11 | $1.11 |
| Share of the fees | $13.61 | $6.80 | $1.36 |
| **Total per board** | **$34.14** | **$25.27** | **$18.31** |

- You solder 173 joints per board: the 24 buttons, the 24 LEDs and the encoder. On a rack build, add the two vertical USB-C
  connectors J14 and J16 (20 joints each). They are the hard ones: their pads are 0.3 mm wide and under the body. Use
  solder paste and hot air.
- The front parts are a separate order, with their own shipping.
- Not checked: whether every back part is accepted for Economic PCBA.

## Display

Bought separately and soldered by hand (4 pins). Prices seen 2026-12-22: $12.79 (Walmart
marketplace, 4-pin I²C) and $15.65 (eBay, I²C / SPI). ~$15 is used here. Check the size and pin order
against `README.md` before buying.

## Where the money goes

- **At 5 boards, the assembly fees are 63 %** of the cost; at 50 boards they are 18 %. Ordering 10
  boards instead of 5 costs only about $80 more in total.
- **Largest parts at 5 boards:** the ESP32 module ($5.42), the 24 Alps buttons ($1.92), the audio DAC ($1.80)
  and the microSD socket ($1.38): 57 % of the parts cost.
- **Fewer part types** save $1.53 each per order on Standard PCBA.

## What could change these numbers

- **Shipping, import duty and taxes** are not included.
- **X-ray check:** JLCPCB requires it for packages with hidden joints. The ESP32 module has a pad
  underneath, so it may apply: $1.64 per piece up to 10, $0.82 from 11 to 50.
- **Spare parts:** JLCPCB may add a few extra small parts for machine losses.
- **Fees that may not apply:** stencil storage, fixture storage and the placement check
  are counted here as listed on the fee page. Without them an order is $10.31 cheaper.
- **Lowest stock:** LD2981ABU33TR (554), EC12E24104A6 (1,151), PCM5100APWR (1,535), DM3AT-SF-PEJM5 (2,614),
  SKHMQLE010 (3,169, 24 per board; 3,771 two days earlier). 50 boards need 1,200 of these buttons.
- **Assembly estimates in `BUTTONS.md`** are lower, because they leave out the fixture and storage fees.
- The JLCPCB quote page gives the final price once the board is routed.

## Sources

- Part prices and stock: JLCPCB catalog copy of 2026-12-21 (parts marked ²: 2026-12-19), https://bouni.github.io/kicad-jlcpcb-tools
- Assembly fees (page dated 2026-10-22, read again 2026-12-23): https://jlcpcb.com/help/article/pcb-assembly-price
- PCB capabilities, hole sizes: https://jlcpcb.com/capabilities/pcb-capabilities
- PCB prices, comparison site (checked by the site 2026-12-03, read again 2026-12-23): https://pcbtools.eu/pcb-price-comparison
- Display: https://www.walmart.com/ip/6118914408 and https://www.ebay.com/itm/335543250746
