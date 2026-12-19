# Directional input research (uone brain)

Candidate parts for a digital, tactile directional control on the uone board:
a "PS2 thumbstick feel" but with click switches instead of analog pots,
optionally with a rotary encoder in the same part.

- Researched: 2026-12-19
- Prices: USD, qty 1, from the JLCPCB/LCSC catalog snapshot of 2026-12-19
  (Konnect JLCPCB database, source https://bouni.github.io/kicad-jlcpcb-tools).
  All parts are JLCPCB **Extended** (per-part setup fee). Re-check stock before ordering.
- JLCPCB page: `https://jlcpcb.com/partdetail/<LCSC>`
- LCSC page: `https://www.lcsc.com/product-detail/<LCSC>.html` (photos + datasheet)

## Library status

- **No footprint or symbol exists** for any of these parts in the KiCad stock
  libraries or in the project libs (`components.pretty` / `components.kicad_sym`).
  The closest stock symbols (`Switch:SW_*`) are generic; the chosen part needs a
  custom footprint + symbol drawn from its datasheet into the project libs.

## Wiring notes

- Directional click switches: 4 directions + center = 5 switches to a common
  pin (8 directions on RKJXM/RKJXL). Each line → GPIO with pull-up (internal is
  fine), or spare PY32F003 inputs. Debounce in firmware.
- Encoder parts add 2 lines (A/B quadrature) + common; usual RC filter
  (10k pull-up + 10nF) optional.
- Check each datasheet for the exact common pin(s) — some 5-way switches have
  two commons or a separate center-push circuit.

## A. Directional + encoder (tilt/slide + push + rotate)

| # | Part | LCSC | Style | Size / mount | Price | Stock | Links |
|---|---|---|---|---|---|---|---|
| A1 | **Alps RKJXT1F42001** | C160841 | Metal stick, 4-dir tilt (9° max) + center push + encoder (30 detents / 15 pulses) | 17×17×10.5 mm, THT | $5.22 | 5,274 | [JLCPCB](https://jlcpcb.com/partdetail/C160841) · [Alps](https://tech.alpsalpine.com/e/products/detail/RKJXT1F42001/) · [photo](https://tech.alpsalpine.com/cms.media/product_detail_main_rkjxt1f42001_eeb74e011c.jpg) · [catalog PDF](https://tech.alpsalpine.com/cms.media/product_catalog_mu_02_rkjxt1f_en_9fa93dd1ce.pdf) |
| A2 | **Mitsumi SIQ-02FVS3** (original) | C2925423 | Flat jog knob: 4-dir slide + push + encoder | ~14.5×14.5 mm, SMD | $4.31 | 5,541 | [JLCPCB](https://jlcpcb.com/partdetail/C2925423) · [datasheet](https://www.alldatasheet.com/datasheet-pdf/pdf/176540/MITSUMI/SIQ-02FVS3.html) |
| A3 | SAMZO SIQ-02FVS3 (clone) | C29780879 | Same as A2 | 14.5×14.5 mm, SMD-6P | $2.75 | 706 | [JLCPCB](https://jlcpcb.com/partdetail/C29780879) |
| A4 | XUNPU SIQ-02FVS3 (clone) | C42416825 | Same as A2 | SMD | $3.27 | 923 | [JLCPCB](https://jlcpcb.com/partdetail/C42416825) |
| A5 | HanElectricity SIQ-02FVS3 (clone) | C41430892 | Same as A2 | SMD | $1.88 | 422 | [JLCPCB](https://jlcpcb.com/partdetail/C41430892) |
| A6 | SHOU HAN SIQ-02FVD3 | C52204352 | Variant of A2 ("D" version) — check datasheet for knob/shaft difference | SMD | $1.67 | 879 | [JLCPCB](https://jlcpcb.com/partdetail/C52204352) |

Not PCB parts (panel-mount industrial joystick encoders), for reference only:
Nidec CJ25 (https://www.nidec-components.com/e/product/list/021/),
Carling CKJ series (https://www.carlingtech.com/digital-switching-ckj-series).

## B. Digital stick (thumbstick feel, no encoder)

| # | Part | LCSC | Style | Size / mount | Price | Stock | Links |
|---|---|---|---|---|---|---|---|
| B1 | **Alps RKJXM1015004** | C97432 | Metal stick, 8-dir (10–12° max) + center push | 11×11×6.6 mm, THT | $5.54 | 1,034 | [JLCPCB](https://jlcpcb.com/partdetail/C97432) · [Alps](https://tech.alpsalpine.com/e/products/detail/RKJXM1015004/) · [photo](https://tech.alpsalpine.com/cms.media/product_detail_main_rkjxm1015004_53cc2a3303.jpg) |
| B2 | Alps RKJXL100401V | C160838 | Metal stick, 8-dir (12°±3°) + center push, low profile | 13×13×6.4 mm, THT | $5.33 | 147 | [JLCPCB](https://jlcpcb.com/partdetail/C160838) · [Alps](https://tech.alpsalpine.com/e/products/detail/RKJXL100401V/) · [photo](https://tech.alpsalpine.com/cms.media/product_detail_main_rkjxl100401v_5de42e3e63.jpg) |

## C. Directional click (4-dir + center push, tactile)

### 7.5 mm, SKRH-style (interchangeable footprint family)

| # | Part | LCSC | Notes | Price | Stock | Links |
|---|---|---|---|---|---|---|
| C1 | **Alps SKRHABE010** | C139794 | Original. 7.35×7.5×1.8 mm, 4-dir 1.23 N / 0.25 mm, center 2.35 N / 0.15 mm, 200k cycles, guide bosses. Needs a cap | $0.77 | 5,634 | [JLCPCB](https://jlcpcb.com/partdetail/C139794) · [Alps](https://tech.alpsalpine.com/e/products/detail/SKRHABE010/) · [photo](https://tech.alpsalpine.com/cms.media/product_detail_main_skrhabe010_d3afc47863.jpg) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1809191940_ALPSALPINE-SKRHABE010_C139794.pdf) |
| C2 | Alps SKRHADE010 | C202415 | SKRH, other stem/option | $0.84 | 2,272 | [JLCPCB](https://jlcpcb.com/partdetail/C202415) |
| C3 | Alps SKRHAAE010 | C202423 | SKRH, other stem/option | $0.95 | 1,337 | [JLCPCB](https://jlcpcb.com/partdetail/C202423) |
| C4 | Alps SKRHACE010 | C209766 | SKRH, other stem/option | $1.17 | 1,102 | [JLCPCB](https://jlcpcb.com/partdetail/C209766) |
| C5 | XKB TM-4175-B-B | C465996 | SKRH clone | $0.78 | 3,358 | [JLCPCB](https://jlcpcb.com/partdetail/C465996) |
| C6 | JXT WS-4175 | C53207707 | SKRH clone | $0.60 | 1,021 | [JLCPCB](https://jlcpcb.com/partdetail/C53207707) |
| C7 | LXWCONN YZ-A07-02 5H | C55269395 | SKRH clone | $0.51 | 980 | [JLCPCB](https://jlcpcb.com/partdetail/C55269395) |
| C8 | XUNPU WS-1002-ACW05026 | C42377834 | SKRH clone | $0.48 | 928 | [JLCPCB](https://jlcpcb.com/partdetail/C42377834) |
| C9 | G-Switch GT-TCA06F-H050-L1 | C3019725 | 7.4 mm, square tilt stem | $0.55 | 910 | [JLCPCB](https://jlcpcb.com/partdetail/C3019725) |

Other SKRH codes seen: SKRHANE010 (C55098148, out of stock), SKRHADE011 (C602036, 180 pcs, $0.48).

### Smaller

| # | Part | LCSC | Size | Price | Stock | Links |
|---|---|---|---|---|---|---|
| C10 | Alps SKRVABE010 | C370964 | 6.5×6.4 mm, SMD-10P | $0.72 | 2,116 | [JLCPCB](https://jlcpcb.com/partdetail/C370964) |
| C11 | SHOU HAN 7\*7\*5-6P WX | C2858286 | 7×7 mm, SMD | $0.29 | 2,285 | [JLCPCB](https://jlcpcb.com/partdetail/C2858286) |
| C12 | SHOU HAN 7\*7\*5-6P-L WX | C2858287 | 7×7 mm, longer stem | $0.42 | 8,994 | [JLCPCB](https://jlcpcb.com/partdetail/C2858287) |
| C13 | SHOU HAN 7\*7\*6-6P-L WX | C2858289 | 7×7 mm, 6 mm tall | $0.42 | 3,926 | [JLCPCB](https://jlcpcb.com/partdetail/C2858289) |
| C14 | Hanbo SKLYABE012 / SKLYABE013 | C47326484 / C47326485 | 7.5×7.5 mm, square tilt stem | $0.34 / $0.46 | 1,033 / 1,146 | [012](https://jlcpcb.com/partdetail/C47326484) · [013](https://jlcpcb.com/partdetail/C47326485) |

### 10 mm, tall stem ("5D rocker" style, usable without a cap)

| # | Part | LCSC | Mount | Price | Stock | Links |
|---|---|---|---|---|---|---|
| C15 | SHOU HAN 10\*10\*9-6P WX | C2858290 | SMD-6P | $0.45 | 17,050 | [JLCPCB](https://jlcpcb.com/partdetail/C2858290) |
| C16 | Hroparts K1-1506SN-01 | C145910 | SMD | $1.06 | 2,205 | [JLCPCB](https://jlcpcb.com/partdetail/C145910) |
| C17 | Hroparts K1-1506DN-01 | C145911 | THT | $1.08 | 240 | [JLCPCB](https://jlcpcb.com/partdetail/C145911) |
| C18 | XKB TM-2027 | C318948 | SMD-6P | $1.15 | 1,580 | [JLCPCB](https://jlcpcb.com/partdetail/C318948) |
| C19 | Hanbo SKLYABE017 | C47326489 | SMD-6P, square stem | $0.51 | 1,087 | [JLCPCB](https://jlcpcb.com/partdetail/C47326489) |
| C20 | LCKELEC LCK-TKLYABE0G1 | C54769749 | SMD-10P | $0.54 | 2,851 | [JLCPCB](https://jlcpcb.com/partdetail/C54769749) |
| C21 | XUNPU WS-1001-ACW09026 | C42377833 | SMD-6P, 10.5×10 mm | $0.49 | 2,021 | [JLCPCB](https://jlcpcb.com/partdetail/C42377833) |
| C22 | XUNPU WS-1004-ARL10026 | C42377836 | THT-6P, 10.2 mm | $0.59 | 2,545 | [JLCPCB](https://jlcpcb.com/partdetail/C42377836) |

Hobby modules for prototyping (not for the PCB): SparkFun 5-way tactile switch
(https://www.sparkfun.com/5-way-tactile-switch.html), SparkFun Qwiic Navigation
Switch (https://www.sparkfun.com/sparkfun-qwiic-navigation-switch.html).

## Rejected (analog, not digital)

| Part | LCSC | Why |
|---|---|---|
| C&K THB001P | C2685355 | Thumbstick, 2-axis **analog (resistive)** + center select |
| Alps RKJXV1224005 | C146170 | ThumbPointer, analog; Not Recommended for New Designs |
| Alps RKJXK122000D | C470769 | Analog 10k pot joystick, no center push, 3 pcs stock |

## Shortlist / next step

- With encoder: **A1 RKJXT1F42001** (stick feel) or **A2 SIQ-02FVS3** (low flat knob, SMD;
  A3/A5 as cheaper clones).
- Click only: **C1 SKRHABE010** (C5–C8 as drop-in second sources), or **C15** if no cap wanted.
- Pick one → fetch datasheet → create footprint + symbol in `components.pretty` /
  `components.kicad_sym` via Konnect → add to `uone.kicad_sch`.
