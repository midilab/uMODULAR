# Output jacks (uone brain)

Everything found so far about the audio output jack(s) that
carry `AUDIO_OUT_L` / `AUDIO_OUT_R` from the `Audio` sheet (PCM5100A, see `AUDIO_DAC.md`).
The MIDI jacks J8 (IN) / J9 (OUT) are the same PJ-313D, wired TRS Type A: see `MIDI.md`.
The Eurorack jacks J10 (CLOCK IN, mono) and J11 (GATE OUT 1/2, one stereo jack for both gates) are the same
PJ-313D: see `GATE.md`. The connector order along the edge is in `README.md`.

- Researched: 2026-12-20 (horizontal SMD jacks) and 2026-12-21 (Thonkiconn family).
- Prices: JLCPCB catalog snapshot of 2026-12-19 (Konnect JLCPCB database), plus the shop
  pages as read on 2026-12-21. Qty 1 unless noted. Re-check stock before ordering.

## Current design: one board, two jack options (since 2026-12-23)

Every 3.5 mm jack position is a **dual footprint**. Solder **one** of the two jacks:

| | **Desktop** | **Eurorack** |
|---|---|---|
| Jack | Shou Han **PJ-313D** (C668608), horizontal SMD | **Stereo** Thonkiconn, QingPu WQP419GR / PJ366ST (green), vertical THT |
| Side | Back, at the top board edge | Front, barrel up through the panel (Ø6 mm hole) |
| Pins from the board edge | S 1.8, R 5.0, T 8.5 mm, ±3.625 mm off centre; pegs at 2.5 and 8.5 mm | T 4.8, R 13.1, S 16.2 mm, on the centre line; barrel axis at 9.72 mm |

Both can never be fitted together: the Thonkiconn's pins come out where the PJ-313D's body sits. The 3D view and
the case model show both, so either build can be checked. The front jacks are drawn black (user, 2026-12-23), but
the stereo part is sold in green: the black Thonkiconn is the mono one, without a ring contact.

| Footprint (`uMODULAR`) | Used by | Pads |
|---|---|---|
| `Jack_3.5mm_Dual_PJ-313D_Thonkiconn_SplitTR` | J6 (audio) | T / R for the desktop jack, TE / RE for the Thonkiconn, S shared |
| `Jack_3.5mm_Dual_PJ-313D_Thonkiconn` | J8–J11 (MIDI, clock, gates) | T / R / S joined: either jack carries the same signals |

- **On J6 the fitted jack selects the audio path**, with no jumper: desktop = DAC level (±3 V), Eurorack = the
  Plaits op-amp stage (about ±8 V, needs the rack's ±12 V). Symbol: `uMODULAR:AudioJack3_Dual_SplitTR`.
- **Use the stereo Thonkiconn** (needed for audio, MIDI and the gate jack; CLOCK IN also works with a mono one). Per Thonk it has the mono one's footprint, with the switch pin as the ring. A
  rack user splits L / R with a stereo-to-two-mono cable.
- **Keep copper away from the barrel** (Ø3.6 mm around its axis) on the front side when routing.
- **Before ordering:** print the footprint at 1:1 and try both jacks. The Thonkiconn pins come from KiCad's
  `Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`.
- A metal panel joins all the jack sleeves; MIDI IN keeps working but loses its ground-loop isolation.
- The panel also needs two slots of about 10 × 4.2 mm for the front USB-C connectors: J14 (`USB HOST`) at (166.07, 46.5) and
  J16 (`USB POWER`) at (178.68, 46.5) (`USB_HOST.md`).

## Earlier plan: two versions of uone (replaced)

The rest of this section is the plan of 2026-12-21, kept for its research and part numbers.

uone will later be split into two versions that differ only in the output jacks.
- **Unchanged in both:** everything before the jacks: PCM5100A, R25/R26 2.2 kΩ + C18/C19
  1 nF, nets `AUDIO_OUT_L` / `AUDIO_OUT_R`.
- **Desktop:** one stereo jack, J6 (tip = L, ring = R).
- **Eurorack:** two mono jacks, J6 = left and J7 = right, like Plaits' OUT / AUX (the
  Eurorack convention). The stereo Thonkiconn (G3) would allow one jack there too.

| | **Desktop** (the current board, since 2026-12-21) | **Eurorack** (later) |
|---|---|---|
| Jack | Shou Han **PJ-313D** (C668608), 3.5 mm TRS, horizontal SMD | QingPu **WQP518MA** "Thonkiconn", the Plaits jack: 3.5 mm mono, switched, vertical THT |
| Mounting | **Bottom** (B.Cu) at the top board edge; the plug goes in from the side | **Top** (F.Cu), barrel up through the front panel, held by the knurled nut |
| Symbol | `Connector_Audio:AudioJack3` | `Connector_Audio:AudioJack2_SwitchT` |
| Footprint | `uMODULAR:Jack_3.5mm_ShouHan_PJ-313D_Horizontal` (project library) | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` (KiCad stock) |
| Wiring | J6 only: T = `AUDIO_OUT_L`, R = `AUDIO_OUT_R`, S = GND | T + TN tied = `AUDIO_OUT_L` / `AUDIO_OUT_R`, S = GND, as Plaits J9/J10 |
| Footprint origin on the board | J6 (165.68, 34.5), rotation −90°, origin on the board outline (as of that day; J6 is at x = 153.68 since 2026-12-24, see `README.md`) | J6 (174.5, 92), J7 (187, 92), rotation 0° |
| Fields | Value / MPN `PJ-313D`, LCSC `C668608`, Datasheet https://jlcpcb.com/partdetail/C668608 | Value `WQP518MA`, MPN `WQP-WQP518MA`, LCSC `C9900009788`, Datasheet https://www.thonk.co.uk/wp-content/uploads/2014/02/Thonkiconn_Jack_Datasheet.pdf |
| Assembly | JLCPCB SMT, Extended part (+$3.07 feeder per order) | Hand-soldered with the panel fitted; JLCPCB only lists it as a sourced THT part |
| Cost per board | $0.10 for one jack; the $3.07 feeder is shared with the MIDI, clock and gate jacks | £0.76 at Thonk (£0.58 at 100+); Tayda PJ-3001F alternative ≈ $0.37 |

### Desktop: one stereo jack

Since 2026-12-21 (later the same day) the desktop version has **one** PJ-313D, J6, wired
as a normal stereo line out: tip = L, ring = R, sleeve = GND. J7 was removed.
- **Stereo (TRS) cable:** L and R reach the far end as usual.
- **Mono (TS) plug:** the plug's sleeve also touches the ring contact, so `AUDIO_OUT_R` is
  shorted to GND behind R26 (2.2 kΩ). The PCM5100A drives that like any load ≥ 1 kΩ, so
  nothing is harmed; the mono plug hears the left channel only.
- **Before this change:** two PJ-313D, one per channel, tip = signal, ring open. Undo by
  adding J7 back on `AUDIO_OUT_R` and putting the no-connect back on J6's ring.

### Why neither version reads a detect switch

The DAC output swings about ±3 V around ground. A normally-closed switch contact would feed
that onto a GPIO, so cable detection is left out.
- **Desktop:** the PJ-313D has no switch.
- **Eurorack:** the Thonkiconn's switch (TN) is tied to the tip, as in Plaits, and never read.

### Common electrical notes

- **Level:** 2.1 Vrms (≈ ±3 V peak), ground-centred line level. Load ≥ 1 kΩ. Headphones
  work, but quietly.
- **Series resistor:** R25/R26 (2.2 kΩ) sit in series with each channel. They also cover
  Plaits' 1 kΩ output resistors R46/R47.
- **Versus Plaits:** about 8.6 dB lower. Plaits' TL072 stage, with a gain of
  33k / (2.2k + 10k) ≈ 2.7, is not on uone. For full Eurorack level, add a ±12 V op-amp
  stage (`AUDIO_DAC.md`).

### Switching a board to the Eurorack version

1. **Schematic, root sheet:**
   - replace J6 with `AudioJack2_SwitchT` and the Thonkiconn footprint, and add J7 the same way;
   - wire T and TN to the channel's net label and S to GND;
   - remove the R no-connect flag;
   - set the fields from the table.
2. **PCB:**
   - delete the PJ-313D J6 and run Update PCB from Schematic;
   - place the new J6/J7 on F.Cu at the positions in the table.
   - If KiCad keeps the old footprints, it is because the symbols changed identity: delete
     them first.
3. **Front panel:** Ø6 mm holes over the barrel centres. The barrel axis is 6.48 mm from
   the sleeve pin, which puts it at (174.5, 98.48) and (187, 98.48) for the positions above.
4. **Copper:** keep the footprint's keep-out under the barrel; Thonk recommends it.
5. **Assembly:** take J6/J7 out of the JLCPCB assembly BOM (or check C9900009788's THT
   availability and fee at order time). Then hand-solder with the panel on.

## Research 1: horizontal SMD jacks (desktop version)

> Written on 2026-12-20 for **one stereo jack** (tip = L, ring = R), which is again the
> desktop design since 2026-12-21 (J6). Part numbers F1–F7 are kept as they were.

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
  - F1: $1.00 + $3.07 feeder = **$0.41/board** for one jack; two jacks (J6 + J7) =
    $2.00 + $3.07 = **$0.51/board**;
  - F2: $12.10 + $3.07 = **$1.52/board**.

**Chosen for the desktop version: F1 PJ-313D (C668608), placed once as the stereo J6** with the project footprint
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

## Research 2: Plaits-style panel jacks, Thonkiconn family (Eurorack version)

Researched 2026-12-21. **What Plaits uses:**
- Plaits v5.0 BOM (`Plaits.xlsx`): "J1–J10, Vertical jack connector", sourced at
  https://www.thonk.co.uk/shop/thonkiconn/. The Eagle part is a 3-pin switched jack.
- At the outputs J9 (OUT) and J10 (AUX), the tip (P3) and the switch (P2) are tied
  together, and the sleeve (P1) goes to GND. Each jack sits behind a 1 k resistor (R46/R47).

**The part:** the "Thonkiconn" is **Wenzhou QingPu WQP518MA**. Its older names are
WQP-PJ398SM and PJ301M-12. All three are functionally identical and share one footprint.
The newer ones have a metal square bushing tab instead of the round plastic one.
- **Pins (Thonk datasheet):** three pins in a line: sleeve at 0, switch at 3.10, tip at
  11.40 mm. The barrel axis is 6.48 mm from the sleeve pin. Body 9 × 10.5 mm, Ø6 mm M6×0.5
  bushing.
- **Ratings:** 30 V DC / 0.5 A; contact ≤ 30 mΩ; insertion/extraction 3–25 N.
- **Life:** 5,000 cycles in the PJ301M-12 datasheet. QingPu states **≥ 20,000 cycles**
  for the WQP518MA, tested by machine and by hand.
- **Materials:** beryllium-copper spring, silver-plated brass terminals, nickel-plated
  brass bushing.
- **KiCad footprint:** stock, `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`.
  Pads S/T/TN match the `AudioJack2_SwitchT` symbol. It includes Thonk's recommended
  keep-out (no copper) under the barrel.

| # | Part | Where / code | Type | Fits the Thonkiconn footprint? | Life | Price (1) | Notes |
|---|---|---|---|---|---|---|---|
| G1 | **QingPu WQP518MA**, genuine Thonkiconn | [Thonk](https://www.thonk.co.uk/shop/thonkiconn/); JLCPCB **C9900009788** | mono, switched | yes (it *is* the footprint) | **≥ 20k** (QingPu) | **£0.38** (£0.29 at 100+, ex VAT) | The Plaits part. JLCPCB lists it only as a sourced THT part (wave soldering), with no price or stock shown on 2026-12-21. |
| G2 | QingPu WQP-PJ301M-12 | AI Synthesis, Synthrotek, Oddvolt, … | mono, switched | yes | 5k | ≈ Thonkiconn | Older version (plastic tab), same pins. |
| G3 | QingPu WQP419GR / PJ366ST, the stereo Thonkiconn | [Thonk](https://www.thonk.co.uk/shop/thonkiconn/) | **stereo TRS**, no switch (the switch pin becomes the ring) | yes, per Thonk; body slightly wider | — | £0.49 (£0.37 at 100+) | Option for **one stereo jack** (T = L, R = R) instead of two mono jacks. |
| G4 | Tayda PJ-3001F (A-2563) | [Tayda](https://www.taydaelectronics.com/pj-3001f-3-5-mm-mono-phone-jack.html); JLCPCB C9900192295 (sourced) | mono, switched | pins at 0 / 3.40 / 11.30 mm vs 0 / 3.10 / 11.40: 0.3 mm off on the switch pin, within the 1.42 mm holes | 5k | **$0.184** | Cheapest. Tin-plated contacts, rated 12 V / 1 A. Datasheet: [PJ35586.pdf](http://www.taydaelectronics.com/datasheets/files/PJ35586.pdf). |
| G5 | HOAUC HYCW-PJ301M-197B | JLCPCB C56407602 | mono (TS) | **unverified**: no datasheet on JLCPCB; photos show a Thonkiconn-style body + knurled nut | — | $0.253 | Stock 27. In JLCPCB's own catalog, but check a sample first. |
| G6 | XKB PJ-301M-2-B | JLCPCB C381126 | mono, switched | **no**: its drawing puts the rear pins at +4.5 / −3.59 mm about the barrel axis (Thonkiconn −3.38 / +4.92) | — | $0.245 | Stock 619. The name looks like a Thonkiconn, but it is not a drop-in. Avoid it. |

Other Eurorack jack families use **different footprints** and are not drop-ins:
- Erthenvar / snap-in WQP518MA-BM (Befaco);
- Kobiconn 16PJ138, Tayda A-865, Cliff FC6812 (three lugs, Nonlinearcircuits);
- Cliff CL1384 (Doepfer style).

Source: https://pugix.com/eurorack-jack-confusion/.

Notes:
- **Quality vs price:** genuine WQP518MA (G1) is the durable choice: 20k-cycle claim,
  silver-plated contacts, metal bushing tab. That is about £0.38 vs $0.18 for the Tayda
  part (G4), which is rated 5k cycles with tin plating. For a 2-jack board the difference
  is under $0.50.
- **Mounting:** vertical THT on the **top side**, barrel up. The front panel sits on the
  bushing and is clamped by the knurled nut (Ø6 mm panel hole). Solder the jacks with the
  panel fitted, so they line up.
- **Assembly:** JLCPCB only offers the Thonkiconn as a sourced THT part. Plan to hand-solder
  J6/J7 (Thonk or Tayda parts) and leave them out of the JLCPCB assembly BOM.
  - The `LCSC` field holds C9900009788 in case JLCPCB THT assembly is wanted; check its
    availability and THT fee at order time.
- **Wiring:** as in Plaits, tip and switch are tied together, so no GPIO ever sees the
  ±3 V signal (see "Why neither version reads a detect switch" above).
  - Plaits' 1 k output resistor is covered by R25/R26 (2.2 k) in series with each jack.
- **Level:** still line level, 2.1 Vrms (≈ ±3 V peak), now on Eurorack-style jacks.
  - Plaits' TL072 stage has a gain of 33k / (2.2k + 10k) ≈ 2.7 and reaches ≈ ±8 V peak.
  - uone's output is therefore about 8.6 dB lower than Plaits.

**Picked for the Eurorack version: G1 QingPu WQP518MA (Thonkiconn), the same jack as Plaits.**
It was placed on the board on 2026-12-21, then swapped back to the desktop jacks the same
day. The settings below are kept so that version can be rebuilt.
- **J6** = OUT L, **J7** = OUT R: two mono jacks, as Plaits' OUT / AUX.
- **Board:** top side (F.Cu), right part of the board, footprint origins at (174.5, 92)
  and (187, 92) mm, rotation 0°.
- **Footprint:** stock KiCad `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`.
- **Fallback:** Tayda PJ-3001F (G4) in the same footprint. For one stereo jack, the
  PJ366ST (G3).
