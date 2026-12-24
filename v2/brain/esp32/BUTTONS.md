# Front-panel buttons (uone brain)

Eight front-panel buttons read through one 74HC165 shift register (the `PUSH8` sub-sheet,
`push8.kicad_sch`):

- a 4-button D-pad (UP, DOWN, RIGHT, LEFT), left of the display;
- TRANSPOSE_1, TRANSPOSE_2 and TRANSPOSE_3 in a row, below the encoder (`ENCODERS.md`); TRANSPOSE_3 has its own LED
  (D45, `STEPS.md`);
- SHIFT below them, in the middle.

Names and places since 2026-12-23 (user request). Older notes call D4–D7 DEC, INC, SHIFT and TRANSPOSE.

This is the simple first version. The directional parts in `DIRECTIONAL.md` can
take over UP / DOWN / RIGHT / LEFT later on the same shift-register inputs.

- Researched: 2026-12-21
- Prices: USD, qty 1 unless noted. Source: the JLCPCB/LCSC catalog snapshot of 2026-12-19
  (Konnect JLCPCB database, source https://bouni.github.io/kicad-jlcpcb-tools). Re-check stock
  before ordering.
- JLCPCB page: `https://jlcpcb.com/partdetail/<LCSC>`

## The Pocket Operator button

The goal was a button that feels like the Teenage Engineering Pocket Operator's: small, flat,
with a short, crisp click.

- **TE's own spare-parts list names the PO button: Alps SKHMQKE010.** Posted on op-forums
  ("Replacement parts", 2016-04-20): "Spare part numbers for pocket operators: Button
  SKHMQKE010 (Alps) Potentiometer RK09K1130AP5 (Alps) Jack SJ-43516-SMT (CUI) LED SML-P11UT
  (Rohm)…" — https://op-forums.com/t/replacement-parts/3947
- **SKHMQLE010 (the reference part found on the forum) is the same switch with a firmer
  dome.** A PO owner whose buttons had gone hard to press replaced them with green
  SKHMQLE010s (op-forums, 2020-04-27). The plastic parts were slightly bigger than the PO
  originals, but the metal dome "fits neatly… arguably better", and the button "works
  perfectly" — https://op-forums.com/t/replace-fix-po-buttons-switches-without-soldering/17185
- Another owner ordered SKHMQKE010. Its plastic did not fit the PO case either, but swapping
  the dome worked (op-forums, 2020) —
  https://op-forums.com/t/pocket-operator-button-issue-no-sound/17487
- So on a new PCB, where nothing has to fit an old case, any SKHM part drops in on the same
  footprint. Choose by click force.

## The Alps SKHM series

From the Alps catalog (Update 2510):

| | Value |
|---|---|
| Size | 6.2 × 6.5 mm, 3.1 mm high (body 2.6 mm), SMD, gull-wing terminals |
| Feel | "Sharp feeling type", 0.25 mm travel |
| Rating | 50 mA, 12 V DC |
| Stem | Ø3 mm, pressed directly (no cap needed) |
| Ground terminal | Yes: a 5th terminal on the metal frame |

| Force | Life | Colour | Older part (12 mm tape) | Current part (16 mm tape, 3000/reel) |
|---|---|---|---|---|
| 0.98 N | 500 000 cycles | black | SKHMQKE010 (the PO part) | SKHMQKK010 |
| **1.57 N** | **300 000 cycles** | **green** | **SKHMQLE010** | SKHMQLK010 |
| 2.35 N | 200 000 cycles | red | SKHMQME010 | SKHMQMK010 |

Alps' site now lists only the …K010 parts as Standard. The …E010 parts are no longer on the
site, but they are still in stock at LCSC, and cheaper.

## Candidates

**Alps SKHM (all JLCPCB Extended)**

| Part | LCSC | Force / life | Price | Stock |
|---|---|---|---|---|
| **SKHMQLE010** | **C139767** | 1.57 N / 300k | **$0.12** (50+: $0.08) | 3,771 |
| SKHMQKE010 (PO) | C202416 | 0.98 N / 500k | $0.197 (50+: $0.155) | 2,747 |
| SKHMQME010 | C115345 | 2.35 N / 200k | $0.223 | 2,482 |
| SKHMQKK010 | C49495457 | 0.98 N / 500k | $0.523 | 2,897 |
| SKHMQLK010 | C49650571 | 1.57 N / 300k | $0.467 | **17** |
| SKHMQMK010 | C49650570 | 2.35 N / 200k | $0.339 | 20 |

**Same 6.5 × 6.2 mm size (clones; check the footprint before swapping)**

| Part | LCSC | Force / life | Price | Stock |
|---|---|---|---|---|
| G-Switch GT-TC125A-H031-L1 | C963198 | 1.6 N, 3.1 mm high / 100k | $0.153 | 2,423 |
| G-Switch GT-TC125A-H035-L5 | C2686873 | 1.6 N, 3.5 mm, IPX7 / 500k | $0.174 | 2,612 |
| XKB TS-1157-B-A | C500080 | 1.6 N / 100k | $0.057 | 2,117 |
| XKB TS-1157-C-D | C609868 | 2.6 N | $0.061 | 2,989 |
| DEALON TD-1125SR-2.5H-160 | C2905128 | 1.6 N | $0.04 | 1,408 |
| Hroparts K2-1156UX-A4SW-01 | C2909217 | — | $0.177 | 1,111 |

**Other well-known tact switches (different footprints)**

| Part | LCSC | Notes | Price | Stock |
|---|---|---|---|---|
| Omron B3FS-1000P | C271750 | 1 N, 6.3 × 6 mm, KiCad footprint exists | $0.201 | 65,884 |
| Panasonic EVQQ2B03W | C79178 | 50 gf (≈ 0.5 N), 2 000 000 cycles | $0.364 | 19,073 |
| Panasonic EVQQ2U03W | C701204 | 2.6 N / 200k | $0.305 | 22,441 |
| C&K KSC221JLFS | C221726 | 2 N, IP67 | $0.684 | 14,897 |
| E-Switch TL3342F260QG | C2886894 | 5.2 mm, 2.6 N / 100k | $0.852 | 2,996 |
| XKB TS-1187A-B-A-B | C318884 | JLCPCB **Basic**, 5.1 mm; already used for RST / BOOT (SW9 / SW10) | $0.02 | 680,327 |

## Chosen: Alps SKHMQLE010 (C139767)

- **The user's reference part**, and the cheapest genuine Alps SKHM, with the best stock.
- **Same body and footprint as the PO's SKHMQKE010.** For the exact, lighter PO feel, order
  SKHMQKE010 (C202416) instead: no board change. SKHMQME010 is the firmer option.
- **Alps quality:** 300 000 cycles, metal dome, crisp click, a ground terminal for ESD.
- **The …K010 parts are the successors** (16 mm tape, same switch). Move to SKHMQLK010 once
  LCSC has stock, if the …E010 parts run out.
- The cheap clones (XKB, DEALON) are a fallback. They are not proven on a PO-style panel.

Fields on SW1–SW8: `LCSC` = C139767, `MPN` = SKHMQLE010, `Manufacturer` = Alps Alpine,
`Function` = UP (D0) … SHIFT (D7).

## Footprint

`uMODULAR:SW_Alps_SKHM_6.2x6.5mm` (new, in `components.pretty`), drawn from the Alps catalog
drawing No. 1 (Update 2510), viewed from the mounting face:

- 5 lands, 1.6 × 1.4 mm, at x = ±4.2 mm (8.4 mm centre to centre), y = ±2.25 mm (4.5 mm
  terminal pitch), plus the ground terminal at (+4.2, 0).
- **Pad numbers:** `1` = Alps terminals 1 + 2, `2` = Alps 3 + 4 (the switch is between 1 and
  2), `SH` = Alps 5, the frame's ground terminal.
- Courtyard 10.5 × 7.0 mm. Silk: two lines along the body edges, clear of the pads. Fab: body with
  a chamfered pin-1 corner and the Ø3 stem.

The symbol is `Switch:SW_Push_Shielded`. Its `SH` pin is tied to GND, so a static discharge
into the frame goes to ground, not into a `BTN_*` line.

## Circuit (`PUSH8` sheet)

- **U2 Nexperia 74HC165D,653** (C5613, SO-16, JLCPCB "Preferred": no feeder fee, $0.096).
  Alternatives: 74HC165PW (C80696, TSSOP-16), SN74HC165DR (C61060).
- Each input has a 10 kΩ pull-up to `+3V3`, in two 4 × 10 kΩ arrays as on the step matrix (RN13 =
  D0–D3, RN14 = D4–D7, C29718); the button shorts it to GND. **Pressed = 0.**
- No RC per button: debounce in firmware (scan every 1–5 ms, accept a change after 2–3 equal
  reads).
- **CE** (pin 15) is tied to GND. **DS** (pin 10, chain in, 10 kΩ pull-up R7) takes the step
  matrix's button chain, root net `BTN_CHAIN_1` (`STEPS.md`).
- **Q7** (pin 9) → R5 2.2 kΩ → `SPI_MISO_MCU`. /Q7 (pin 7) is not connected.
- C3 100 nF on VCC.

| 74HC165 input | Pin | Net | Button | Switch |
|---|---|---|---|---|
| D0 | 11 | `BTN_UP` | UP | SW1 |
| D1 | 12 | `BTN_DOWN` | DOWN | SW2 |
| D2 | 13 | `BTN_RIGHT` | RIGHT | SW3 |
| D3 | 14 | `BTN_LEFT` | LEFT | SW4 |
| D4 | 3 | `BTN_TRANSPOSE_1` | TRANSPOSE_1 | SW5 |
| D5 | 4 | `BTN_TRANSPOSE_2` | TRANSPOSE_2 | SW6 |
| D6 | 5 | `BTN_TRANSPOSE_3` | TRANSPOSE_3 | SW7 |
| D7 | 6 | `BTN_SHIFT` | SHIFT | SW8 |

## Pins and firmware notes

| Signal | 74HC165 | WROOM-1 pad | GPIO |
|---|---|---|---|
| `SPI_CS` | PL (pin 1), the latch | 4 | 4 |
| `SPI_CLOCK` | CP (pin 2) | 5 | 5 |
| `SPI_MISO_MCU` | Q7 (pin 9) via R5 2.2 kΩ | 7 | 7 |

- **The latch is a plain GPIO, not a hardware SPI chip select.** Pull PL low to load the
  eight buttons, then high to shift. The step LEDs (74HC595) have their own latch, as on the
  v1 ctrl16: `SPI_CS2` on GPIO42.
- **Read with SPI mode 0, MSB first.** After the load, Q7 already shows **D7**, so one byte
  reads bit 7 = SHIFT … bit 0 = UP. Invert it so pressed = 1.
- **Clock ≤ 4 MHz.** That is below the 74HC165's guaranteed maximum even at a 2 V supply
  (TI: 5 MHz at 2 V, 25 MHz at 4.5 V, −40 to 85 °C), and 3.3 V sits between the two. R5
  with the pin capacitance (≈ 20 ns) costs nothing at that speed.
- `SPI_MOSI` (GPIO6) is unused by push8. It carries the step LED data (`STEPS.md`).

## Board placement

Only the switches are on the **front (F.Cu)**: it is the panel face, and the stems are pressed directly, as
on a PO. The 74HC165 and its small parts moved to the back on 2026-12-23 (user request).

| Ref | Function | Position (mm) | Rotation | Side |
|---|---|---|---|---|
| SW1 | UP | (113.6, 66.35) | 90° | front |
| SW2 | DOWN | (113.6, 82.35) | 90° | front |
| SW3 | RIGHT | (121.6, 74.35) | 90° | front |
| SW4 | LEFT | (105.6, 74.35) | 90° | front |
| SW5 | TRANSPOSE_1 | (105.6, 117.25) | 90° | front |
| SW6 | TRANSPOSE_2 | (113.6, 117.25) | 90° | front |
| SW7 | TRANSPOSE_3 | (121.6, 117.25) | 90° | front |
| SW8 | SHIFT | (113.6, 128.25) | 90° | front |
| U2 | 74HC165 | (135.6, 121.2) | 270° | back |
| RN13 | Pull-ups D0–D3 | (125.0, 122.0) | 0° | back |
| RN14 | Pull-ups D4–D7 | (128.4, 122.0) | 180° | back |
| C3 | U2 decoupling | (131.9, 125.8) | 180° | back |
| R7 | DS pull-up | (160.0, 116.6) | 0° | back, at U11's Q7 |
| R5 | Q7 series | (142.4, 125.8) | 0° | back |

- **The left column** is centred on x = 113.6, halfway between the left case rail and the display window.
- **D-pad:** centred on y = 74.35, the window's vertical centre. The pitch is 8 mm, a 1 mm
  courtyard gap between neighbours.
- **Encoder:** between the D-pad and these buttons, halfway between matrix rows 1 and 2 (`ENCODERS.md`).
- **TRANSPOSE_1 / _2 / _3** are level with row 3 of the step matrix, at the D-pad's 8 mm pitch.
- **SHIFT** is level with row 4, centred under the D-pad.
- **Do not move TRANSPOSE_1 or _2 up or sideways:** U1's GND holes come through the front between them, at x = 106.8–110.2,
  y = 108.9–112.3. They end just above TRANSPOSE_1's GND pad (same net); TRANSPOSE_2's signal pad is 0.8 mm away.
- **No printed names:** the buttons have no labels on the board. "TRANSPOSE_1" at the size of the jack labels is wider
  than the 8 mm pitch.
- **74HC165 group:** in the shift-register grid below J2 / J3 (`STEPS.md`).

## Assembly and cost

Parts per board:

| Part | Qty | Unit | Per board |
|---|---|---|---|
| SKHMQLE010 (C139767) | 8 | $0.12 (50+: $0.08) | $0.96 (50+: $0.64) |
| 74HC165D,653 (C5613) | 1 | $0.096 | $0.096 |
| 4 × 10 kΩ array (C29718) | 2 | $0.007 | $0.014 |
| 10 kΩ 0603 (C25804) | 1 | $0.002 | $0.002 |
| 2.2 kΩ 0603 (C4190) | 1 | $0.002 | $0.002 |
| 100 nF 0603 (C14663) | 1 | $0.004 | $0.004 |
| **Total** | | | **≈ $1.08** (≈ $0.76 from 7 boards up) |

- Joints: 8 × 5 + 16 + 2 × 8 + 3 × 2 = 78 → 78 × $0.0016 = $0.12 per board.
- One new Extended part type (SKHMQLE010) = $3.07 feeder fee per order. The 74HC165 is
  "Preferred" and the passives are Basic.

**The catch: the buttons and the step matrix are on the front.** JLCPCB **Economic** PCBA places one
side only (setup $8.18, stencil $1.53). Both sides need **Standard** PCBA (setup $51.12,
stencil $16.42), so **+$57.83 per order** (JLCPCB fee page, 2026-10-22). The options:

| Boards | Standard PCBA, both sides by JLCPCB | Per board |
|---|---|---|
| 5 | 5 × $1.21 + $3.07 + $57.83 = $66.93 | ≈ $13.39 |
| 10 | 10 × $0.89 + $3.07 + $57.83 = $69.75 | ≈ $6.98 |
| 50 | 50 × $0.89 + $3.07 + $57.83 = $105.15 | ≈ $2.10 |

- **Or keep Economic** and hand-solder the front. Since the shift registers moved to the back (2026-12-23), that
  is only the switches and LEDs: 40 joints for these eight buttons, 112 for the step matrix and 16 for the
  jack, USB HOST and TRANSPOSE_3 LEDs, 168 in all, plus 40 for the two front USB-C connectors on a rack build. Costs of both ways for the whole board: `BOM.md`.

## Smaller buttons (research, 2026-12-21)

The goal: the same quality and life as the SKHM in a smaller part, with a stem that works
bare on the panel and under a case's own key or plunger. Sources: the JLCPCB catalog (Konnect
database, snapshot 2026-12-19), the maker datasheets and Alps' SKRP series page.

| Part | LCSC | Size W × D × H (mm) | Stem | Force / life | Price (break) | Stock | Stock KiCad footprint | Courtyard |
|---|---|---|---|---|---|---|---|---|
| *SKHMQLE010 (current)* | C139767 | 6.2 × 6.5 × 3.1 | Ø3, 0.5 above body | 1.57 N / 300k | $0.12 (50+: $0.08) | 3,771 | none (custom) | 10.5 × 7.0 |
| **Alps SKRPANE010** | **C470426** | **4.2 × 3.2 × 2.5** | **oval ≈ 3.0 × 2.2, 0.7 above body** | **1.57 N / 1,000,000** | **$0.205 (50+: $0.168)** | 8,062 | `SW_SPST_PTS810` | **5.7 × 3.7** |
| Alps SKRPAKE010 | C19724062 | as SKRPANE010 | as SKRPANE010 | 1.0 N, 0.15 mm travel / 1,000,000 | $0.235 | 6,082 | same | same |
| Alps SKRPASE010 | C470427 | as SKRPANE010 | as SKRPANE010 | 2.55 N / 500k | $0.165 | 18,792 | same | same |
| Alps SKRPABE010 | C115360 | as SKRPANE010 | as SKRPANE010 | 1.57 N / 100k | $0.075 (100+: $0.061) | 33,972 | same | same |
| Panasonic EVQP2202M | C528967 | 4.7 × 3.5 × 2.1 | rectangular push plate | 1.6 N / 1,000,000 | $0.337 (50+: $0.268) | 8,055 | `SW_SPST_EVQP2_ShortPushTravel_H2.1mm` | 7.1 × 4.0 |
| C&K PTS647SM38 / SM50 / SM70 | C2689502 / C2689518 / C2689517 | 4.5 × 4.5 × 3.8 / 5.0 / 7.0 | Ø2.8 round | 1.8 N / 100k | $0.383 / $0.319 / $0.251 | 223 / 3,023 / 6,073 | `SW_SPST_PTS647_Sx38` / `Sx50` / `Sx70` | 7.3 × 5.4 |
| E-Switch TL3305AF260QG | C2886902 | 4.5 × 4.5 × 3.8 | round | 2.6 N / 200k (the 1.6 N / 500k versions are out of stock) | $0.324 | 5,328 | `SW_SPST_TL3305A` | 9.3 × 5.0 |
| Alps SKQGABE010 | C115351 | 5.2 × 5.2 × 1.5 | Ø2, low | 1.57 N / 500k | $0.126 | 31,766 | `SW_SPST_SKQG_WithStem` | 8.5 × 5.7 |
| Panasonic EVQPLHA15 | C79172 | 4.9 × 4.9 × 1.5 | flat plate, low | 1.6 N / 500k | $0.127 | 81,622 | `SW_SPST_Panasonic_EVQPL_3PL_5PL_PT_A15` | 6.5 × 6.4 |
| C&K KMR231GLFS | C99271 | 4.6 × 2.8 × 1.9, IP67, ground pin | low | 3 N / 150k | $0.602 | 3,428 | `SW_Push_1P1T-SH_NO_CK_KMR2xxG` | — |
| XUNPU TS-1088-AR02016 (JLCPCB **Basic**) | C720477 | 3.9 × 3 × 2.0 | round | 1.6 N / 100k | $0.05 | 1,273,218 | `SW_SPST_TS-1088-xR020` | 6.0 × 3.5 |

All stock KiCad footprints are in `Button_Switch_SMD`. All parts are JLCPCB Extended ($3.07
feeder per order) except the XUNPU (Basic).

**Decision (user, 2026-12-21): keep the SKHMQLE010 on uone.** The research below stays for
later boards that need smaller buttons.

**Pick if a smaller button is needed: Alps SKRPANE010 (C470426).**

- **Same maker and feel family as the SKHM** (Alps "sharp" tact, 0.2 mm travel), and the
  **same 1.57 N** as the current SKHMQLE010.
- **More than 3× the life:** 1,000,000 cycles against 300,000.
- **About 70 % less board area:** courtyard 5.7 × 3.7 mm against 10.5 × 7.0 mm, 4 joints
  instead of 5.
- **Works bare and in a case.** The oval stem (≈ 3.0 × 2.2 mm) rises 0.7 mm above the body,
  about the SKHM's 3 mm stem at 0.5 mm, so it presses well with a bare finger. Its flat top
  takes a case key or plunger.
- **No custom footprint.** The stock KiCad `Button_Switch_SMD:SW_SPST_PTS810` matches the Alps
  land drawing exactly (pads 5.2 × 2.8 mm outside, 3.1 × 1.5 mm inside), so it also avoids
  the "REF**" problem of Konnect-made footprints.
- **One footprint, several feels:**
  - SKRPAKE010 (1.0 N, close to the PO's 0.98 N);
  - SKRPASE010 (2.55 N, 500k);
  - SKRPABE010 (1.57 N, 100k, $0.075) as the budget option.
  - The C&K PTS810 (the footprint's own part) is a second source in the same 4.2 × 3.2 mm
    class, sold for "control panels, keyless entry products and remote control devices…
    reliable and long-lasting in the face of constant use" (Littelfuse/C&K).
- **All 8 SKRP parts are current** on Alps' series page (checked 2026-12-21).
- **Cost:** 8 per board = $1.64 (from 7 boards up: $1.34), against $0.96 / $0.64 for the
  SKHMQLE010.
- **Trade-off:** no ground terminal. The `SH` → GND link goes away; use `Switch:SW_Push`. The
  stem is plastic, so a static discharge has no metal to land on.

**When a case needs a taller stem** (a stem poking through the case panel): C&K PTS647 offers
3.8 / 5.0 / 7.0 mm stems on the same footprint, at only 100k cycles. **For longest life at a
higher price:** Panasonic EVQP2202M (1,000,000 cycles, $0.337).

**Not for bare use:** SKQG and EVQPL are 1.5 mm high, made to sit under a case key. The
XUNPU TS-1088 is the cheapest (Basic, no feeder fee), but it is a no-name part with 100k
cycles.

**Pitch:** the smaller part does not set the button spacing; finger comfort does (≈ 7–8 mm).
The gain is free board area between buttons for routing and labels, and a tighter bottom row.

## Open items

- **J4 front courtyard (10 DRC errors).** The OLED footprint's courtyard covers the whole
  module on **both** sides (x 120.5–191.5, y 52.5–101.5), so SW3, matrix row 1 (SW11–SW14, D7–D10)
  and the encoder (by 0.2 mm) overlap it.
  On the front there is only the window and the 4-pin header, so nothing collides
  physically. The fix is to shrink J4's front courtyard to the window plus the header
  (≈ x 126.75–185.25, y 54.2–89.55); it waits for approval.
- **Stray "REF**" texts.** Footprints made by Konnect's `create_footprint` carry a legacy
  `fp_text reference "REF**"`, which KiCad 10 loads as a literal "REF**" silk text. It sits
  next to each switch (SW1–SW8, SW11–SW26) on the front silk, and on the back silk of the five PJ-313D jacks
  (J6, J8–J11). Konnect has no tool to edit footprint text. Fix it in KiCad:
  1. In the Footprint Editor, delete the "REF**" text from the footprint.
  2. On the board, delete the 30 "REF**" texts, or run Update Footprints from Library with
     "remove text items not in library" ticked.
- **LED names on the front silk.** D7–D22 print over their switches' outlines (DRC warnings only). Hide them before
  ordering: they are on the panel face.
- **Routing:** not done.

## References

- Alps SKHM series: https://tech.alpsalpine.com/e/products/category/tact-switch/sub/02/series/skhm/
- Alps SKHM catalog (Update 2510, drawing No. 1):
  https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skhm_en_fd908969f7.pdf
- op-forums, TE spare parts: https://op-forums.com/t/replacement-parts/3947
- op-forums, PO button repair with SKHMQLE010:
  https://op-forums.com/t/replace-fix-po-buttons-switches-without-soldering/17185
- op-forums, SKHMQKE010 dome swap: https://op-forums.com/t/pocket-operator-button-issue-no-sound/17487
- TI SN74HC165 datasheet (timing, function table): https://www.ti.com/lit/ds/symlink/sn74hc165.pdf
- Nexperia 74HC165D,653 (the part fitted): https://jlcpcb.com/partdetail/C5613
- Alps SKRP series (current parts): https://tech.alpsalpine.com/e/products/category/tact-switch/sub/02/series/skrp/
- Alps SKRPANE010 (part page with the datasheet: drawing, land pattern): https://jlcpcb.com/partdetail/C470426
- C&K PTS810 (same 4.2 × 3.2 class): https://www.littelfuse.com/products/switches/tactile-switches/pts810
- C&K PTS647 (part page with the datasheet): https://jlcpcb.com/partdetail/C2689518
- Panasonic EVQP2 / EVQPL datasheets: https://jlcpcb.com/partdetail/C528967 · https://jlcpcb.com/partdetail/C79172
- JLCPCB PCBA fees: https://jlcpcb.com/help/article/pcb-assembly-price
- JLCPCB PCBA capabilities (Economic = one side): https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- Parts: https://jlcpcb.com/partdetail/C139767 · https://jlcpcb.com/partdetail/C202416
