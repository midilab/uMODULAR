# Audio DAC / codec research (uone brain)

Candidate I²S DACs and codecs to give uone a stereo audio output (and optionally an
input), so one ESP32-S3 core can run DSP: samplers, synth voices, effects.

- Researched: 2026-12-20
- Prices: USD, qty 1 (and qty 100 where useful), from the JLCPCB/LCSC catalog snapshot of
  2026-12-19 (Konnect JLCPCB database). **All parts are JLCPCB Extended** (+$3.07 feeder
  per part type per order). Re-check stock before ordering.
- JLCPCB page: `https://jlcpcb.com/partdetail/<LCSC>`
- LCSC page: `https://www.lcsc.com/product-detail/<LCSC>.html` (photos + datasheet)
- Specs below are from memory of the datasheets: **confirm in the linked datasheet** before
  choosing.

## Chosen design: PCM5100A, the Plaits DAC section (2026-12-20)

**Decision:** copy the DAC section of Mutable Instruments **Plaits**, keeping only what a
5 V USB-powered board can use. It is drawn in `audio.kicad_sch`, the `Audio` sub-sheet of
`uone`.
- **Chip:** PCM5100A, row A3 below; it is the cheapest grade of the PCM510xA family.
- **Why:**
  - It is a proven, praised module's exact circuit (section E).
  - It needs no MCLK: the DAC's PLL locks to BCK, which sidesteps the S3's missing APLL.
  - It needs no I²C setup.
  - It is in stock at JLCPCB.
  - PCM5101A / PCM5102A drop into the same footprint if more dynamic range is wanted later.

**Source:**
- Plaits v50 schematic, https://pichenettes.github.io/mutable-instruments-documentation/modules/plaits/downloads/plaits_v50.pdf (CC-BY-SA 3.0).
- Page 4, "DAC and outputs": IC5 PCM5100APW.
- Page 5: IC3 LD2981ABU33, the analog 3.3 V LDO.

### What was kept, what was dropped

| Plaits | uone `Audio` sheet | Note |
|---|---|---|
| IC5 PCM5100APW | **U5 PCM5100APWR** | Same chip (TR = tape & reel). |
| DVDD to +3V3, C16 10 µF + C17 100 nF | DVDD to `+3V3`, **C10 10 µF + C11 100 nF** | Digital side on the board's AMS1117 rail. |
| AVDD + CPVDD to +3V3_A, C28/C27 100 nF + C30 10 µF | to **`+3V3_A`**, **C12/C13 100 nF + C14 10 µF** | |
| CAPP–CAPM C29 2.2 µF; VNEG C31 2.2 µF; LDOO C18 100 nF | **C15 2.2 µF; C16 2.2 µF; C17 100 nF** | Charge pump for the ground-centred output. |
| SCK, FMT, DEMP to GND; FLT, XSMT to +3V3 | same | No MCLK, I²S format, no de-emphasis, low-latency filter, unmuted. |
| LRCK / BCK / DIN from the STM32 | **`DAC_LRCK` IO40 / `DAC_BCK` IO39 / `DAC_DIN` IO41** | Global labels from the `ESP32-S3` sheet. |
| IC3 LD2981ABU33, L5 ferrite from +12 V, C13 22 µF in, C22 10 µF out | **U6 LD2981ABU33TR, FB1 from VBUS (5 V), C20 22 µF in, C21 10 µF out** | Fed from USB VBUS instead of +12 V (dropout 375 mV @ 100 mA). |
| OUTL/OUTR: R11/R12 2.2 k + C33/C35 1 nF to GND | **R25/R26 2.2 k + C18/C19 1 nF** to `AUDIO_OUT_L` / `AUDIO_OUT_R` | RC ≈ 72 kHz. |
| TL072 inverting stage (10 k / 33 k ∥ 100 pF), 1 k to jacks | **dropped** | Needs ±12 V; it scales 2.1 Vrms up to Eurorack ±5 V. |
| Jacks J9/J10 (two mono outs) | **J6 Shou Han PJ-313D**, one 3.5 mm stereo jack on the root sheet | Tip = `AUDIO_OUT_L`, ring = `AUDIO_OUT_R`, sleeve = GND (section F). |

The output is **2.1 Vrms (≈ ±3 V peak) ground-centred line level**. That is fine for line
inputs, mixers and headphone amps (load ≥ 1 kΩ). For Eurorack level, re-add the TL072
stage on a ±12 V supply.

### BOM and JLCPCB cost

Prices are qty 1, from the JLCPCB catalog snapshot of 2026-12-19.

| Qty | Ref | Part | LCSC | Lib | Each | Line |
|---|---|---|---|---|---|---|
| 1 | U5 | TI PCM5100APWR, TSSOP-20 | C131154 | Ext | $1.80 | $1.80 |
| 1 | U6 | ST LD2981ABU33TR, SOT-89-3 | C221514 | Ext | $0.86 | $0.86 |
| 1 | FB1 | Murata BLM18PG121SN1D, 0603 | C14709 | Basic | $0.015 | $0.02 |
| 1 | C20 | 22 µF 25 V X5R 0805 (CL21A226MAQNNNE) | C45783 | Basic | $0.05 | $0.05 |
| 3 | C10, C14, C21 | 10 µF 25 V X5R 0805 (CL21A106KAYNNNE) | C15850 | Basic | $0.022 | $0.07 |
| 4 | C11, C12, C13, C17 | 100 nF 50 V X7R 0603 (CC0603KRX7R9BB104) | C14663 | Basic | $0.004 | $0.02 |
| 2 | C15, C16 | 2.2 µF 16 V X5R 0603 (CL10A225KO8NNNC) | C23630 | Basic | $0.008 | $0.02 |
| 2 | C18, C19 | 1 nF 50 V X7R 0603 (CL10B102KB8NNNC) | C1588 | Basic | $0.005 | $0.01 |
| 2 | R25, R26 | 2.2 kΩ 1 % 0603 (0603WAF2201T5E) | C4190 | Basic | $0.002 | $0.004 |
| 1 | J6 | Shou Han PJ-313D, 3.5 mm stereo jack, SMD | C668608 | Ext | $0.10 | $0.10 |
| | | **Parts per board** | | | | **≈ $2.94** |

- **Joints:** ~59 solder joints × $0.0016 = $0.09/board.
- **Feeders:** 3 new Extended types (PCM5100A, LD2981, PJ-313D) = **$9.21 per order**.
- **Incremental per board, with the jack:** **5 boards ≈ $4.88, 10 ≈ $3.96, 50 ≈ $3.22**.
- **Stock:** PCM5100APWR 1,601; LD2981ABU33TR 555; PJ-313D 15,926.
  - Drop-in cheaper regulator: **LD2981CU33TR** (C222133, $0.50, stock 2,486). It has the
    same package and pinout and a looser output tolerance; it saves $0.36/board.

### Firmware notes

- **I²S setup:** standard Philips mode, ESP32 as master, no MCLK pin.
  - LRCK = fs, e.g. 48 kHz.
  - BCK = 32 × fs with 16-bit slots, or 64 × fs with 32-bit slots; the DAC's PLL derives
    its clocks from BCK in this 3-wire mode.
- **Sheet wiring:** the pins come from the `ESP32-S3` sheet as global labels.
  - IO39 = BCK, IO40 = LRCK, IO41 = DIN.
  - IO42 stays free for a future ADC's data line on the other I²S controller.
- **Power-up:** XSMT is tied high, so the DAC un-mutes as soon as clocks are valid. If pops
  matter, a later revision can drive XSMT from a GPIO.

## Does the ESP32-S3 have independent I²S? Yes, two.

From the ESP-IDF I²S guide for the S3
(https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html):

- **Two I²S controllers (I2S0, I2S1)**, each master or slave, TX and/or RX.
- **Each has its own DMA**: samples stream from RAM to the pins with no CPU copying. The
  CPU only fills a buffer when the DMA asks for one (an interrupt every few ms).
- **Each controller's TX and RX channels are separate.** They can run different clocks and
  slot setups on separate GPIOs. Only one MCLK output per controller, though: if two
  devices each need their own MCLK, put them on different controllers.
- Modes: Standard (Philips / MSB / PCM short) and **TDM (up to 16 slots)** on both ports;
  PDM raw on both; PCM↔PDM conversion on I2S0 only.
- **No built-in audio DAC.** The original ESP32 had an 8-bit DAC; the S3 does not, so an
  external DAC is required.
- **No APLL** (the audio PLL of the ESP32 / ESP32-S2). The S3 derives MCLK from the 160 MHz
  PLL with a fractional divider, so **MCLK at 44.1/48 kHz multiples has jitter**.
  Average sample rate is exact. Practical effect: prefer DACs that **build their own
  clock from BCLK with an internal PLL** (PCM510xA, TLV320AIC3104, NAU88C22), or accept
  slightly higher noise floor on MCLK-driven parts.

### DSP on one core

- Dual Xtensa LX7 @ 240 MHz with SIMD/PIE vector instructions (Espressif `esp-dsp`
  library: FIR, IIR, FFT, dot products optimised for the S3).
- The N16R8 module on uone has **8 MB octal PSRAM**: sample memory for a sampler, long
  delay/reverb lines.
- Pattern: Wi-Fi/BT and the UI/I²C bus tasks on core 0; a high-priority audio task
  **pinned to core 1** fills the I²S DMA buffers (e.g. 48 kHz, 64–256-sample blocks =
  1.3–5.3 ms latency).
- The second I²S controller is free for an ADC (effects input / sampling) or a second
  stereo output; or use **TDM** on one controller for 4–8 channels with a TDM-capable
  codec.

### Pins

Standard-mode I²S needs 3 GPIOs (BCLK, WS/LRCK, DOUT), +1 for DIN (input), +1 for
MCLK if the part needs it. Free on uone today (see `README.md` pin map):
IO17, IO18, IO21, IO39–42, IO47, IO48 (avoid strapping 3/45/46; 35–37 are PSRAM).
I²S goes through the GPIO matrix, so any of these work. Example: BCLK IO39, WS IO40,
DOUT IO41, DIN IO42, MCLK IO21. Codecs with I²C control can share **I²C-B** (or a
local bus).

**Now used by the chosen DAC:** IO39 (BCK), IO40 (LRCK) and IO41 (DIN). Still free:
IO17, IO18, IO21, IO42, IO47 and IO48.

## A. DAC only (stereo out): recommended for synth / sampler playback

| # | Part | LCSC | Key specs | Clock | Package | Price (1 / 100) | Stock | Links |
|---|---|---|---|---|---|---|---|---|
| A1 | **TI PCM5102APWR** | C107671 | 32-bit, ≤384 kHz, **112 dB** DNR, **2.1 Vrms ground-centred** line out (charge pump, no DC caps), single 3.3 V, hardware config (no I²C) | **Internal PLL from BCLK: no MCLK** | TSSOP-20 | $1.68 / $1.14 | 49 | [JLCPCB](https://jlcpcb.com/partdetail/C107671) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2409291903_Texas-Instruments-PCM5102APWR_C107671.pdf) · [TI](https://www.ti.com/product/PCM5102A) |
| A1b | TI PCM5102APW (tube) | C1520792 | same die as A1 | same | TSSOP-20 | $2.70 / $1.69 | 75 | [JLCPCB](https://jlcpcb.com/partdetail/C1520792) |
| A2 | **TI PCM5101APW** | C1540128 | same family, **106 dB** | same | TSSOP-20, **pin-compatible** | $2.31 / $1.51 | 124 | [JLCPCB](https://jlcpcb.com/partdetail/C1540128) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2303020530_Texas-Instruments-PCM5101APW_C1540128.pdf) |
| A3 | **TI PCM5100APWR** ✅ **chosen** (Plaits) | C131154 | same family, **100 dB** | same | TSSOP-20, **pin-compatible** | $1.80 / $1.19 | **1,601** | [JLCPCB](https://jlcpcb.com/partdetail/C131154) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1806121226_Texas-Instruments-PCM5100APWR_C131154.pdf) |
| A4 | TI PCM5102AQPWRQ1 (automotive) | C2651644 | AEC-Q100 grade of A1 | same | TSSOP-20 | $2.85 | 0 | [JLCPCB](https://jlcpcb.com/partdetail/C2651644) |
| A5 | ESS ES9023P | C2760388 | 24-bit 192 kHz, ~112 dB class, line-level out | needs MCLK | SOP-16 | $1.98 / $1.25 | 2,561 | [JLCPCB](https://jlcpcb.com/partdetail/C2760388) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2409021201_ESS-Tech-ES9023P_C2760388.pdf) |
| A6 | Cirrus WM8524 | C146242 | 24-bit 192 kHz, 2 Vrms ground-referenced line driver | needs MCLK | TSSOP-16 | $1.75 / $1.14 | 201 | [JLCPCB](https://jlcpcb.com/partdetail/C146242) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1810251712_Cirrus-Logic-WM8524CGEDT-R_C146242.pdf) |
| A7 | Cirrus CS4344-CZZR | C8952 | 24-bit 192 kHz, ~105 dB, tiny; output DC-biased (coupling caps); 0–70 °C grade | needs MCLK | TSSOP-10 | $1.36 / $0.86 | 5,295 | [JLCPCB](https://jlcpcb.com/partdetail/C8952) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1811020008_Cirrus-Logic-CS4344-CZZR_C8952.pdf) |
| A8 | Cirrus CS4361 | C2667102 | **6-channel** 24-bit DAC (3 stereo outs) | needs MCLK | TSSOP-20 | $1.57 / $1.16 | 3,766 | [JLCPCB](https://jlcpcb.com/partdetail/C2667102) |
| A9 | ESS ES9018K2M | C2688377 | high-end 32-bit, needs a separate output op-amp stage | needs MCLK | QFN-28 | $3.53 / $2.35 | 567 | [JLCPCB](https://jlcpcb.com/partdetail/C2688377) |

### Budget DACs

| # | Part | LCSC | Notes | Package | Price (1 / 100) | Stock | Links |
|---|---|---|---|---|---|---|---|
| A10 | **ESHINE CJC4344H** | C41417669 | CS4344-compatible clone, 24-bit, MCLK, -40–85 °C | MSOP-10 | **$0.27** / $0.19 | 12,457 | [JLCPCB](https://jlcpcb.com/partdetail/C41417669) |
| A11 | Everest ES7148 | C365752 | 24-bit stereo DAC, MCLK, 3.3 V | QFN-12 2.5×2.5 | $0.40 / $0.24 | 5,607 | [JLCPCB](https://jlcpcb.com/partdetail/C365752) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1912111437_Everest-semi-Everest-Semiconductor-ES7148_C365752.pdf) |
| A12 | Everest ES7149 | C365753 | as ES7148, differential output | QFN-12 | $0.47 / $0.28 | 3,253 | [JLCPCB](https://jlcpcb.com/partdetail/C365753) |
| A13 | Everest ES8156 | C2887138 | 24-bit stereo DAC, I²C config, headphone-capable | QFN-20 3×3 | $0.59 / $0.40 | 5,045 | [JLCPCB](https://jlcpcb.com/partdetail/C2887138) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2209100430_Everest-semi-Everest-Semiconductor-ES8156_C2887138.pdf) |
| A14 | Titan TM8211 (PT8211 clone) | C22381766 | **16-bit**, LSB-justified (use 16-bit slots), no MCLK, noisy: lo-fi only | SOP-8 | $0.13 / $0.09 | 6,615 | [JLCPCB](https://jlcpcb.com/partdetail/C22381766) |
| A15 | Princeton PT8211-S | C5260468 | original of A14 | SOP-8 | $0.72 / $0.46 | 5,392 | [JLCPCB](https://jlcpcb.com/partdetail/C5260468) |

## B. Codecs (stereo in + out): needed for effects and live sampling

| # | Part | LCSC | Key specs | Clock / control | Package | Price (1 / 100) | Stock | Links |
|---|---|---|---|---|---|---|---|---|
| B1 | **TI TLV320AIC3104** | C181753 | stereo ADC + DAC, line/headphone out, mic/line in, 8–96 kHz | **PLL can run from BCLK**; I²C | VQFN-32 5×5 | $1.58 / $1.00 | **10,770** | [JLCPCB](https://jlcpcb.com/partdetail/C181753) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1806111850_Texas-Instruments-TLV320AIC3104IRHBR_C181753.pdf) · [TI](https://www.ti.com/product/TLV320AIC3104) |
| B2 | **Everest ES8388** | C365736 | stereo 24-bit ADC + DAC, headphone out; the codec on ESP32-LyraT / AI-Thinker ESP32-A1S boards, drivers in `esp-adf` and Arduino libs | MCLK; I²C | QFN-28 4×4 | **$1.10** / $0.71 | **30,788** | [JLCPCB](https://jlcpcb.com/partdetail/C365736) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_1912111437_Everest-semi-Everest-Semiconductor-ES8388_C365736.pdf) |
| B3 | Nuvoton NAU88C22 | C914209 | stereo codec, up to 192 kHz DAC, built-in PLL, line/headphone/speaker out | PLL; I²C | QFN-32 5×5 | $1.18 / $0.78 | 7,027 | [JLCPCB](https://jlcpcb.com/partdetail/C914209) · [datasheet](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2206101045_Nuvoton-Tech-NAU88C22YG_C914209.pdf) |
| B4 | Everest ES8389 | C22380673 | newer stereo codec, 8–192 kHz | I²C | QFN-24 3×3 | $0.87 / $0.54 | 13,516 | [JLCPCB](https://jlcpcb.com/partdetail/C22380673) |
| B5 | ESHINE CJC8988 | C7431490 | WM8988-class stereo codec clone | I²C | QFN-28 4×4 | $0.91 / $0.55 | 4,015 | [JLCPCB](https://jlcpcb.com/partdetail/C7431490) |
| B6 | Cirrus CS4270 | C1323229 | pro-grade 24-bit 192 kHz stereo codec (~105 dB), no headphone amp | MCLK; I²C or HW | TSSOP-24 | $1.93 / $1.72 | 790 | [JLCPCB](https://jlcpcb.com/partdetail/C1323229) · [datasheet](https://www.lcsc.com/datasheet/lcsc_datasheet_2206061400_Cirrus-Logic-CS4270-CZZR_C1323229.pdf) |
| B7 | Cirrus CS4272 | C2151111 | pro 24-bit 192 kHz codec (~114 dB DAC) | MCLK; I²C or HW | TSSOP-28 | $4.12 / $2.79 | 756 | [JLCPCB](https://jlcpcb.com/partdetail/C2151111) |
| B8 | TI PCM3060 | C2651841 | 24-bit 96/192 kHz codec, differential out | MCLK; I²C/SPI or HW | TSSOP-28 | $4.67 / $3.37 | 379 | [JLCPCB](https://jlcpcb.com/partdetail/C2651841) |

Not in stock / not suitable: WM8960 (0 stock, $13), WM8731 ($17), SGTL5000 ($5–9, low
stock), ADAU1761 ($9, DSP codec, overkill), ES8311 / NAU88C10 (mono only).

### Separate ADC to pair with an A-section DAC (on the second I²S controller)

| # | Part | LCSC | Notes | Price (1 / 100) | Stock |
|---|---|---|---|---|---|
| C1 | **TI PCM1808PWR** | C55513 | 24-bit stereo ADC, 99 dB, TSSOP-14, needs MCLK (256/384/512 fs) | $0.63 / $0.38 | 41,207 |
| C2 | Everest ES7243E | C2929446 | stereo ADC, QFN-20, I²C | $0.55 / $0.31 | 13,302 |
| C3 | Everest ES7210 | C365743 | **4-channel** ADC (TDM), QFN-32 | $0.88 / $0.55 | 20,632 |

## Output level / analog stage

- PCM510xA: 2.1 Vrms (≈ ±3 V peak) ground-centred, directly usable as consumer/pro
  line out into ≥1 kΩ.
  - The datasheet application uses a 470 Ω + 2.2 nF RC.
  - Plaits, and therefore uone, uses 2.2 kΩ + 1 nF.
  - Either way, add ESD / series R at the jack.
- MCLK parts (CS4344, CJC4344H, ES7148…): output rides on a DC bias: AC-couple with
  ~10 µF + pull-down at the jack.
- For modular (Eurorack-style ±5 V / 10 Vpp audio) add an op-amp gain stage (~×1.7)
  on a bipolar supply, which uone does not have today.

## D. HiFiBerry DAC+ style (PCM5122): what it is and what it costs

**HiFiBerry DAC+ / DAC+ Pro use the TI PCM5122** ("Burr-Brown 192 kHz/24-bit" in their
datasheet, https://www.hifiberry.com/docs/data-sheets/datasheet-dac-pro/; measured by
Archimago, https://archimago.blogspot.com/2016/10/measurements-hifiberry-dac-pro-pcm5122.html).
The DAC+ Pro is discontinued (replaced by the DAC2 Pro). HiFiBerry does not publish the
schematic; the board follows the PCM5122 datasheet's typical application.

PCM5122 vs PCM5102A (A1): **same analog core**: 112 dB, 2.1 Vrms ground-centred
DirectPath output, TSSOP. What the PCM5122 adds:

- **I²C/SPI control**: digital volume, mute, selectable digital filters (the "DSP program"
  options in alsamixer), de-emphasis, GPIOs.
- **Can be the I²S clock master.** The DAC+ **Pro**'s upgrade is exactly this: low-jitter
  crystal oscillators feed the PCM5122's SCK, the DAC generates BCLK/LRCK, and the host
  is the I²S slave. On the ESP32-S3 (no APLL, fractional MCLK divider) this is the one
  real clock-quality fix: run I²S as **slave** and let the DAC's crystal set the timing.
  One oscillator is enough if everything runs at 48 kHz (24.576 MHz); the Pro has a
  second one (22.5792 MHz) for 44.1 kHz music.

### "Pro" circuit BOM for uone (one 24.576 MHz oscillator, 48 kHz family)

| Qty | Part | LCSC | Lib | Each | Line |
|---|---|---|---|---|---|
| 1 | **TI PCM5122PWR**, TSSOP-28 | C962071 | Ext | $3.26 | $3.26 |
| 1 | 24.576 MHz 3.3 V CMOS oscillator, 2520 (Interquip 1651-24575-BTBEYA) | C3003263 | Ext | $0.33 | $0.33 |
| 1 | Low-noise 3.3 V LDO for AVDD/CPVDD, TI LP5907MFX-3.3, SOT-23-5 | C80670 | Ext | $0.16 | $0.16 |
| 1 | 3.5 mm stereo jack, SMD (PJ-320D) | C431535 | Ext | $0.05 | $0.05 |
| 2 | Ferrite bead 0805 (supply split DVDD / analog) | C1015 | Basic | $0.02 | $0.04 |
| 4 | 10 µF 0805 (supply bulk, LDO in/out) | C15850 | Basic | $0.022 | $0.09 |
| 6 | 100 nF 0603 (supply decoupling, oscillator) | C14663 | Basic | $0.004 | $0.02 |
| 2 | 2.2 µF 0603 (charge-pump flying cap, VNEG) | C23630 | Basic | $0.008 | $0.02 |
| 2 | 1 µF 0603 (LDOO, VCOM) | C15849 | Basic | $0.009 | $0.02 |
| 2 | 470 Ω 0603 (output RC) | C23179 | Basic | $0.002 | $0.004 |
| 2 | 2.2 nF 0603 (output RC) | C1604 | Basic | $0.004 | $0.008 |
| 2 | 10 k 0603 (XSMT pull-up, mode/addr strap) | C25804 | Basic | $0.002 | $0.004 |
| | **Parts per board** | | | | **≈ $4.00** |

- ~90 solder joints × $0.0016 = $0.14/board.
- **4 new Extended feeders** (PCM5122, oscillator, LDO, jack) = **$12.28 per order**.
- Per board, incremental: **5 boards ≈ $6.60, 10 ≈ $5.37, 50 ≈ $4.39**.
- Uses I²S: BCLK, LRCK, DOUT (3 GPIO, ESP32 as slave) + control on I²C-B (or SPI).
  The oscillator's enable can be driven by a PCM5122 GPIO, like the Pro.

For comparison, the **PCM5102A** circuit (A1): chip $1.68 + ~12 Basic passives (~$0.08)
+ jack $0.05 ≈ **$1.81/board**, 2 Extended feeders ($6.14/order): **10 boards ≈ $2.43
each**. Same analog output; no I²C, no master-clock mode.

### Sourcing warning

**PCM5122 has 0 stock at JLCPCB today** (C962071 and C1540085). Options:

- JLCPCB Global Sourcing / consigned parts from Mouser or DigiKey (TI stocks it widely;
  price not checked here).
- **PCM5121PW** (C1540083, $2.57, 15 in stock): same TSSOP-28 family and pinout, 106 dB.
- **PCM5242RHBR** (C471871, $2.05, 359 in stock): same family, **differential** output,
  VQFN-32; needs a differential-to-single-ended op-amp stage, so more parts.

## E. Comparison with well-known Eurorack DSP modules

Converters used by praised modules, from the Mutable Instruments documentation key-data
tables (https://pichenettes.github.io/mutable-instruments-documentation/modules/) and the
Daisy docs (https://docs.daisy.audio/libDaisy/group__codec/):

| Module | MCU | Converter | Audio format actually used |
|---|---|---|---|
| MI **Plaits** | STM32F373 @ 72 MHz | **PCM5100A** (= A3, our cheapest PCM510x grade) | out 48 kHz **16-bit** |
| MI **Clouds** | STM32F405 @ 168 MHz | WM8731 codec | 32 kHz processing, 16-bit or 8-bit µ-law buffer |
| MI **Rings** | STM32F405 @ 168 MHz | WM8731 codec | 48 kHz **16-bit** I/O |
| MI **Elements** | STM32F405 @ 168 MHz | WM8731 codec | 32 kHz **16-bit** |
| MI **Beads** | STM32H743 @ 480 MHz | PCM3060 codec (B8) | 48 kHz 16-bit down to 24 kHz µ-law modes |
| Electro-Smith **Daisy** (used by many modules) | STM32H750 @ 480 MHz | AK4556 → WM8731 → PCM3060 by board revision; Seed 3: 32-bit/192 kHz codec | 48 kHz typical |

What this says:

- **The converter is not what makes these modules sound good.** Most run 16-bit at 32–48
  kHz (≈ 96 dB theoretical), below what any A/B-section part here can do. A
  PCM5100A (100 dB), PCM5102A (112 dB) or TLV320AIC3104 is at or above the WM8731 those
  modules use.
- What does matter, in order: the **DSP code** (band-limited oscillators, anti-aliasing,
  interpolation), the **analog stage** (op-amp scaling to ±5 V / 10 Vpp, output
  filtering, low-noise supply, grounding), and **clean clocking/layout** (on uone, keep
  the DAC analog supply and ground away from the ESP32 Wi-Fi bursts).
- ESP32-S3 (2× LX7 @ 240 MHz, single-precision FPU, 8 MB PSRAM) sits around the
  STM32F405 class (Clouds/Rings/Elements) for DSP; the H7-based Beads / Daisy have more
  headroom and faster internal RAM.
- **Not** in that league: TM8211 / PT8211 (A14/A15): true 16-bit lo-fi parts with poor
  linearity and noise, fine for a chiptune character, not a Plaits-class output.
- CJC4344H (A10) is a CS4344-class clone: specs on paper beat the WM8731 DAC, but it is a
  clone from a small vendor; check a few boards before committing to it.

## F. Output jack (3.5 mm stereo, SMD)

Researched 2026-12-20, same JLCPCB snapshot. The jack carries `AUDIO_OUT_L` / `AUDIO_OUT_R`:
- **Wiring:** tip = L, ring = R, sleeve = GND.
- **Pole count:** a plain 3-pole **TRS** jack is all that is needed.
- **No switch:** a detect switch cannot be read safely. The DAC output swings ±3 V around
  ground, and a normally-closed tip switch would feed that onto a GPIO.
- **Placement:** uone has every part on the back (B.Cu), so the jack sits on the back at a
  board edge, mouth facing out, plug going in from the side.
- **Headphones:** the output is line level (≥ 1 kΩ load). Headphones work, but quietly; a
  headphone amp is out of scope.
- **Fee:** every jack below is JLCPCB Extended (+$3.07 feeder per order).

**Every datasheet below rates 5,000 insertion cycles**, the Same Sky (CUI) part and the
generic Shou Han parts alike. What separates them is anchoring (pads and pegs), price and
whether KiCad already has the footprint.

| # | Part | LCSC | Poles / switch | Anchoring | Size (L×W×H) | Price (1) | Stock | KiCad footprint | Links |
|---|---|---|---|---|---|---|---|---|---|
| F1 | **Shou Han PJ-313D** | C668608 | **TRS, no switch** (A sleeve, B ring, C tip per drawing) | **6 SMD pads** (each contact soldered on both sides) + 2 Ø1.1 pegs | 14 × 8 × 5 mm | **$0.10** | 15,926 | none, build from datasheet | [JLCPCB](https://jlcpcb.com/partdetail/C668608) |
| F2 | **Same Sky SJ-3523-SMT-TR** | C4991872 | TRS, no switch | 3 SMD pads + 2 pegs | 19 × 9 × 5 mm | $1.21 | 1,662 | `Connector_Audio:Jack_3.5mm_CUI_SJ-3523-SMT_Horizontal` | [JLCPCB](https://jlcpcb.com/partdetail/C4991872) · [datasheet](https://www.sameskydevices.com/product/resource/sj-352x-smt.pdf) |
| F3 | Same Sky SJ-3524-SMT-TR | C20182907 | TRS + **tip switch** (NC to tip) | 4 SMD pads + 2 pegs | 17 × 6 × 5 mm | $1.02 | 708 | `…CUI_SJ-3524-SMT_Horizontal` | [JLCPCB](https://jlcpcb.com/partdetail/C20182907) · [datasheet](https://www.sameskydevices.com/product/resource/sj-352x-smt.pdf) |
| F4 | Shou Han PJ-327A 5JJ | C668605 | TRS + switch pair on pins 4/5 (JLCPCB says TRRS; the drawing shows sleeve/tip/ring + switch) | 5 pads + 2 pegs | 14.2 × 9 × 4.6 mm | $0.145 | 19,739 | none | [JLCPCB](https://jlcpcb.com/partdetail/C668605) |
| F5 | Shou Han PJ-342 | C668606 | stereo with switch contacts (7 terminals in drawing) | multi-pad + 2 pegs | 14 × 6.4 × 4.5 mm | $0.174 | **77,918** | none | [JLCPCB](https://jlcpcb.com/partdetail/C668606) |
| F6 | XKB PJ-3254A-SMT | C388631 | 4-pole, panel nut style with O-ring | — | 15.5 × 8.8 × 5.65 mm | $1.05 | 1,587 | none | [JLCPCB](https://jlcpcb.com/partdetail/C388631) |
| F7 | Shou Han PJ-320D | C431535 | **TRRS** headset jack, 4 pads | smallest, weakest | 12.1 × 6.1 × 5 mm | $0.053 | 76,981 | `…PJ320D_Horizontal` | [JLCPCB](https://jlcpcb.com/partdetail/C431535) |

Notes:
- **F1 PJ-313D** is the cheapest jack that is also well anchored. Its datasheet layout
  (6 × 1.5 mm-wide pads in two rows 9 mm apart overall, 2 × Ø1.4 holes 6 mm apart, 2.5 mm
  from the mouth) is simple to draw as a footprint.
- **F2 SJ-3523-SMT** is the brand option with a footprint already in KiCad.
  - Same Sky's datasheet rev 1.07 (04/2025) **modified the housing**: compare the KiCad
    footprint with the current recommended layout before ordering.
  - Datasheet values: 1 A, −25…85 °C, insertion/withdrawal 0.3–3 kg.
- **F3**'s tip switch is a normally-closed contact *to the tip signal*, not an isolated
  detect switch. Tied to GND it would only short the unloaded output to ground (behind the
  2.2 k) when no plug is in.
- **F7** is the split-keyboard TRRS jack. A TRS plug works in it (the sleeve bridges R2 and
  S), but it is the weakest mechanically: fine inside a box, poor for a panel jack that gets
  cables yanked.
- **Cost per order at 10 boards:**
  - F1: $1.00 + $3.07 feeder = **$0.41/board**;
  - F2: $12.10 + $3.07 = **$1.52/board**.

**Chosen (2026-12-20): F1 PJ-313D (C668608), placed as J6** with the project footprint
`uMODULAR:Jack_3.5mm_ShouHan_PJ-313D_Horizontal`:
- Pads S / R / T match KiCad's `Connector_Audio:AudioJack3` symbol, each doubled on both
  sides of the body.
- 2 × Ø1.4 mm NPTH for the pegs.
- The origin is on the body's front face, which is the PCB edge; the barrel overhangs 2.5 mm.
- The footprint was drawn from the Shou Han approval drawing: **check a real part against
  it before the first order.**

**Recommendation was: F1 PJ-313D (C668608).** It is stereo TRS, has no switch to worry about,
has the best anchoring of the cheap parts, has the same 5,000-cycle rating as the
brand part, costs $0.10, and is in deep stock. Fallback with a ready-made KiCad footprint:
F2 SJ-3523-SMT-TR.

## Shortlist / recommendation

1. **Output only (synth, sampler playback): PCM5100A / 5101A / 5102A** (A1–A3). One
   footprint, three grades: pick by budget and stock at order time. No MCLK means
   the S3's jittery MCLK does not matter, no I²C config, ground-centred line out, TI part
   with an automotive grade. About **$1.2–1.8 + ~10 passives**, 1 extended feeder.
2. **Input + output (effects, live sampling): TLV320AIC3104** (B1). TI, in stock,
   PLL can lock to BCLK (sidesteps the MCLK jitter), line and headphone outputs.
   Cheapest alternative with the largest ESP32 software base: **ES8388** (B2).
3. **Best quality in + out on separate chips:** PCM5102A (out, I2S0) + PCM1808 (in, I2S1).
   Costs one more extended feeder; PCM1808 needs MCLK from the S3.
4. **Cheapest stereo out:** CJC4344H (A10) at $0.27 or ES7148 (A11). Fine for most
   synth sounds; needs MCLK and AC coupling.

5. **HiFiBerry DAC+ Pro style (PCM5122 + oscillator, section D):** best clocking on the
   S3 (DAC is master), digital volume and filters over I²C; ≈ $2.2 more per board than
   PCM5102A and 2 more feeders, and the PCM5122 must be sourced outside JLCPCB stock.

**Picked (2026-12-20): option 1, the PCM5100A as wired in Plaits.** See
[Chosen design](#chosen-design-pcm5100a-the-plaits-dac-section-2026-12-20).
- **Schematic:** `audio.kicad_sch`, symbol `Audio:PCM5100A`.
- **Footprint:** `Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm`.
- **Pins:** IO39 / IO40 / IO41.

Options 2–5 stay here for later boards:
- an audio input;
- Eurorack-level outputs;
- DAC-as-clock-master.

Output jack: **J6 Shou Han PJ-313D**, a 3.5 mm stereo jack (see
[section F](#f-output-jack-35-mm-stereo-smd)).
