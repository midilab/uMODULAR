# Mini jog wheel research (uone brain)

A small DJ-style jog wheel, or a very good encoder, to take the place of the DEC and INC buttons
(SW5 / SW6) and use their two inputs.

- Researched: 2026-12-23
- Prices: USD, 1–9 pieces, from the JLCPCB catalog snapshot of 2026-12-19 unless noted. Check
  stock again before ordering.
- **Status:** option C, the encoder with a knob, is on the board (`ENCODERS.md`). Options A and B are kept
  here for later; nothing of them is in the schematic.
- **"The space" and the notes for A and B describe an older layout**, with DEC and INC at the bottom left. Since
  2026-12-23 the encoder is higher up, those two inputs are TRANSPOSE_1 and TRANSPOSE_2, and no button input is
  free. For A or B, measure again and use the encoder's place and pins (GPIO43 and GPIO3).

## Short answer

- A **22 mm** wheel fitted where DEC and INC were, on the same two inputs.
- No ready-made magnetic jog wheel to solder on the board was found. The wheel itself has to be 3D
  printed (or machined). The only complete solder-on part that fits is the SIQ-02FVS3 with its own
  14.5 mm dial, and it uses contacts, not a magnet.
- **Option A, recommended:** a wheel on a thin ball bearing with a magnet over a magnetic sensor
  chip. Smooth, free-spinning, no contacts to wear. This is how the OP-Z encoders and the Dark
  Wheel work.
- **Option C, cheapest ($1.16), chosen for now:** Alps EC12E24104A6, a normal encoder without clicks, plus a 22 mm knob.
  The maker calls its turning force "Lightest (jog)". Smooth, but it doesn't keep spinning like A.
- **Option B:** Mitsumi SIQ-02FVD3, a 3 mm thin surface-mount encoder sold without a dial,
  so it takes our own wheel. It has 15 clicks per turn and feels like a light encoder, not a jog.

## The space

Measured on the older layout, 2026-12-23 (see Status above). The wheel is centred at (113.6, 123.0), on the left column.

| Limit | Value |
|---|---|
| Free width, left keep-out strip to matrix column 1 | 34 mm (x 96.94–130.94) |
| Free height, TRANSPOSE button to the bottom edge | 23 mm (y 111.5–134.5) |
| ESP32 module on the back | ends at y 119.64, so it covers the upper third of the space |

Clearances around a 22 mm wheel:

| To | Gap |
|---|---|
| Bottom board edge | 0.5 mm |
| TRANSPOSE LED (D45) | 0.9 mm |
| TRANSPOSE button (SW8) | 1.55 mm |
| ESP32 antenna (seen from above; it is on the back) | 3.7 mm |
| Left keep-out strip | 5.7 mm |
| Nearest step buttons (SW19, SW23) | 6.6 mm |

What follows from this:

- **No pins through the upper third.** They would come out under the ESP32 module. The part must be
  surface mount on the front, or keep its holes below y ≈ 120.
- **Plastic wheel, not metal.** Espressif asks for 15 mm of free space around the antenna. Test Wi-Fi
  with the wheel and its steel bearing in place.
- **24 mm is too big here:** it passes the bottom edge by 0.5 mm and touches the TRANSPOSE LED.
- **About 30 mm is possible** if SHIFT and TRANSPOSE go side by side at y ≈ 95. The wheel would then
  reach over the edge of the antenna area, so it must be plastic.

## The options that fit

| | A. Magnetic jog wheel | B. Mitsumi SIQ-02FVD3 or its clone |
|---|---|---|
| Mechanics | Printed base, 6700ZZ bearing (10 × 15 × 4 mm), wheel with a magnet | One soldered part, printed wheel on its plate |
| Feel | Smooth, spins freely, no clicks | Light (1–10 mN·m), 15 clicks per turn |
| Steps per turn | 8 to 2048, 128 suggested | 15 clicks (60 edges) |
| Life | No contacts | 50,000 cycles |
| Height above the board | ≈ 7 mm (estimate) | ≈ 5 mm (3.05 mm part + wheel) |
| Main parts | AS5601 $7.72, bearing ≈ $2, magnet | $1.67 (SHOU HAN), or the SIQ-02FVS3 with a dial, $4.31 (Mitsumi) |
| Mechanical work | Wheel, base, 3 screws, magnet centred within 0.25 mm | Wheel only |
| Main risk | More parts to align | One builder reports many failures with the SIQ-02FVS3 |

### A. Magnetic jog wheel

- **Stack:** chip 1.75 + air gap 1.0 + magnet 2.5 + wheel top 1.2 = 6.45 mm, plus a little
  clearance. The chip (4.9 × 6 mm) sits inside the base ring, under the magnet.
- **Magnet:** 6 mm diameter, 2.5 mm thick, magnetised **across** the diameter (not through the
  thickness). Allowed air gap 0.5–3 mm, centred within 0.25 mm (AS5601 datasheet).
- **Fixing:** the base is held by 3 screws from the back, at the left, right and bottom of the wheel.
  The top is not possible because of the ESP32. The right screw is close to RN13, which may have to
  move a little.
- **Finger dimple:** one or more dimples on top. Polyend Tracker+ owners complain that its flat
  wheel is slippery.
- **Weight:** a free-spinning feel needs some mass, but metal is bad for the antenna. Start with
  solid plastic.

Sensor chips:

| Chip | LCSC | Price | Stock | Output | Notes |
|---|---|---|---|---|---|
| **AS5601** | C5355515 | $7.72 | 423 | A / B directly | 3.3 V. Steps per turn set over I²C (address 0x36), or burned in once. **First choice: it needs exactly the two inputs we have** |
| MT6701 | C3202694 | $1.92 | 2,540 | A / B or I²C | Steps are stored in the chip, which needs 4.5–5.5 V while programming. Cheaper, but needs a programming step |
| AS5600 | C55240803 | $1.87 | 2,480 | I²C, PWM or analog | No A / B. Would use an I²C bus instead of the two inputs |
| TMAG5110 | C3716056 | $0.30 | 190 | Two on/off outputs | Needs a ring of many small magnets. Few steps per turn |

**A cheaper option A:** the AS5600 ($1.87) or MT6701 ($1.92) read over I²C instead of the AS5601. With
the bearing that is about $4 plus the magnet.

### B. Mitsumi SIQ-02FVD3

- **Size:** 10.6 mm wide, 3.05 mm high, with a 9.7 mm turning plate that has three notches for a wheel.
- **Nothing reaches the back:** its two plastic pegs are 0.5 mm long, in 1.6 mm holes.
- **Variants:** SIQ-02FV**D**3 has no dial and takes our own wheel. SIQ-02FV**S**3 comes with a
  14.5 mm dial.
- **Stock at LCSC on 2026-12-23:** SIQ-02FVD3 (SHOU HAN, C52204352) 877; SIQ-02FVS3 (Mitsumi,
  C2925423) 4,869.
- **Clone:** same body as Mitsumi's drawing. Its land pattern has two extra pads, so draw the
  footprint from the datasheet of the part that is bought.
- **Side press:** the dial also slides sideways to close a switch (2–6 N). A finger jogging a large
  wheel may trigger it.
- **Reliability:** the TypeBoy keyboard builder says it feels "really nice" but reports "a shockingly
  high failure rate". Buy a few and test them before designing it in.

### C. Alps EC12E24104A6 with a knob

**Chosen for now (2026-12-23)** and on the board as ENC1. Values, compared encoders, circuit, pins and firmware
notes are in `ENCODERS.md`.

## Electrical notes

| Older layout | 74HC165 input (U2) | With the jog wheel |
|---|---|---|
| `BTN_DEC` (SW5) | D4, pin 3 | A |
| `BTN_INC` (SW6) | D5, pin 4 | B |

- The 10 kΩ pull-ups (RN14) stay. Option B needs them; option A drives the lines itself.
- **Reading speed:** the buttons are planned at one read every 1–5 ms (`BUTTONS.md`). That is too slow
  for option A: 128 steps at 5 turns per second is 640 changes per second. Read the chain every
  0.5 ms or faster, and don't debounce these two lines.
- **Option B:** 5 turns per second is 300 changes per second. Reading every 1 ms works, with debounce.
- **Press:** both options need a third input for it, and the PUSH8 chip has none free. For option A it also
  needs a springy mount, because the wheel has to move towards the chip.
- **I²C for option A:** the AS5601 address (0x36) is fixed, so no other AS5600 / AS5601 can be on
  the same bus.

## Parts that don't fit

| Part | Why not | Link |
|---|---|---|
| Adafruit ANO wheel (iPod style) | 34.4 mm wide, pins through the board | [product](https://www.adafruit.com/product/5001), [drawing](https://cdn-shop.adafruit.com/product-files/5001/ANO+Encoder.jpg) |
| Alps EC21A ring encoder | 4 mm thin and hollow, but its pins and pegs span about 23 mm and would hit the ESP32 | [LCSC C231768](https://www.lcsc.com/product-detail/C231768.html), [catalog](https://d2sni0x5a02us0.cloudfront.net/assets/catalog/product-catalog-ec-04.en.pdf) |
| Piher MTS-360 (solder-on magnetic sensor, 18 × 17.6 × 6 mm) | Only the sensor: the shaft and the wheel are still ours to make. 5 V, and analog / PWM / SPI instead of A / B. About $37.50 each; Farnell lists it as no longer manufactured | [datasheet](https://media.distrelec.com/Web/Downloads/_t/ds/MTS360_series_eng_tds.pdf), [DigiKey](https://www.digikey.com/en/products/detail/amphenol-piher-sensing-systems/MTS360-1A-C0000-ERA360-05K/9555838) |
| Bourns EMS22Q (magnetic encoder, ball bearing, A / B at 3.3 V) | Industrial shaft encoder, about 36 mm long, roughly $35. Too tall | [datasheet](https://static.chipdip.ru/lib/498/DOC027498702.pdf) |
| Bourns EM14 without clicks (optical, A / B) | About 29 mm tall with its shortest shaft, 5 V, $38 and up | [datasheet](https://www.bourns.com/docs/product-datasheets/em14.pdf) |
| Alps EC11J (surface mount, 20 mm shaft) | "Not recommended for new designs", and tall | [Alps](https://tech.alpsalpine.com/e/products/detail/EC11J1525402/) |
| Bourns PEC11S (surface mount) | A normal encoder with a shaft, $6.20, 135 in stock | [Mouser](https://www.mouser.com/new/bourns/bourns-pec11s-encoders/) |
| Haptic motor knob (SmartKnob) | Needs a motor, a driver chip and free ESP32 pins; far larger | [SmartKnob](https://github.com/scottbez1/smartknob) |
| Reverse Landfill Jog (Eurorack) | Not a jog wheel inside: it is a 10-turn potentiometer | [ModularGrid](https://modulargrid.net/e/reverse-landfill-jog) |

## All the jog wheels found

### Commercial

| Device | What it uses | Link |
|---|---|---|
| **Teenage Engineering OP-Z** | Own encoders: ball bearing + Hall sensor, made to keep the unit 10 mm high. The wheel is glued to the bearing, and some owners report encoders popping up | [product](https://teenage.engineering/products/op-z), [teardown thread](https://op-forums.com/t/op-z-teardown/7775), [popping encoders](https://op-forums.com/t/op-z-encoders-popping-out/8042), [synth-diy post](https://synth-diy.org/pipermail/synth-diy/2020-July/164892.html) |
| **Dark Wheel** | Mini metal jog wheel: ball bearing + Hall encoder. No longer sold | [page](https://dark-controller.com/darkwheel/) |
| **Dark Fader TT** | The same wheel, touch sensitive, over 600 steps per turn. €488, out of stock | [page](https://dark-controller.com/darkfadertt/) |
| Teenage Engineering TP-7 | Motorised reel on a brushless motor, used to scrub and scratch. Device 96 × 68 × 16 mm | [product](https://teenage.engineering/products/tp-7) |
| Mach Devices MD-7 | Two motorised discs with haptic feedback, from €411 | [article](https://synthanatomy.com/2026/11/mach-devices-md-7-motorized-synthesizer-with-hackable-engine.html), [shop](https://machdevices.com/collections/all) |
| Intech Studio TEK2 | Two endless metal jog wheels with a press function | [maker](https://intech.studio/shop/tek2), [Thomann](https://www.thomann.co.uk/intech_studio_tek2.htm) |
| Polyend Tracker / Tracker+ | Flat jog wheel on an encoder. Owners add rubber for grip | [forum thread](https://backstage.polyend.com/t/jog-dial-for-tracker/13199) |
| Roland W-30 | Plastic jog wheel on a 24-detent encoder; the page lists replacements | [replacement guide](https://llamamusic.com/s50s550/NEW_encoders.html) |
| Akai MPC2500 | Jog wheel encoder replaced with an Alps EC12E | [forum thread](https://www.mpc-forums.com/viewtopic.php?p=1762718) |

### Open source and DIY, magnetic with a bearing (closest to option A)

| Project | What it uses | Link |
|---|---|---|
| **Ploopy Knob** | AS5600, 6705ZZ bearing (25 × 32 × 4 mm), 6 × 2 mm magnets. 56 × 17 mm. Open hardware (CERN-OHL-S) | [product](https://ploopy.co/knob/), [files](https://github.com/ploopyco/knob), [parts list](https://ploopyco.github.io/knob/appendices/hardware) |
| **Jogwheel Macropad** | Two AS5600 jog wheels, 608 bearings, printed knobs | [GitHub](https://github.com/hrafnkell/jogwheel-macropad) |
| Engineer Bo's scroll wheel | Magnetic encoder; a large ceramic bearing cured the wobble without losing the free spin | [first version](https://hackaday.com/2024/12/31/doomscroll-precisely-and-wirelessly/), [second version](https://hackaday.com/2025/04/09/better-bearings-take-the-wobble-out-of-premium-scroll-wheel/) |
| MagScroll | AS5600, machined aluminium knob | [Hackaday.io](https://hackaday.io/project/205918-magscroll-magnetic-encoder-wheel-for-scrolling) |
| Adafruit smooth encoder | AS5600, bearing printed in one piece, 8 × 2.5 mm magnet | [guide](https://learn.adafruit.com/as5600-smooth-rotary-encoder) |
| Ahmsville magnetic encoder | Two Hall sensors, Arduino and MicroPython library | [GitHub](https://github.com/ahmsville/Magnetic_rotary_encoding) |
| Mitxela Euroknob | AS5600 under a jack; a magnet in the plug makes it a knob | [page](https://mitxela.com/projects/euroknob) |

### Open source and DIY, other kinds

| Project | What it uses | Link |
|---|---|---|
| Mini jog wheels for a MIDI controller | Small bearing-mounted wheels, many printed shapes to compare, including finger holes | [McNeel forum](https://discourse.mcneel.com/t/mini-jog-wheels-for-midi-input-device/173237) |
| TypeBoy Mk II keyboard | Mitsumi SIQ-02FVS3 (option B family), with its problems | [write-up](https://flatfootfox.com/the-typeboy-mk-ii/) |
| $30 Arduino DJ controller | Two 60 mm printed wheels on encoders | [article](https://blog.circuit.rocks/build-a-30-arduino-dj-controller-with-3d-printed-jog-wheels), [Hackster](https://www.hackster.io/news/rock-the-party-for-30-with-this-arduino-dj-controller-4fcb7ad2ddf5) |
| Arduino MIDI CDJ | 14 cm printed wheel on an encoder | [Hackster](https://www.hackster.io/victorcasado/arduino-midi-cdj-3d-printed-594986) |
| DIY DJ Controller (jueta) | Printed wheels on Alps EC11E. Good enough for Mixxx, not for Rekordbox | [GitHub](https://github.com/jueta/DIY_DJ_Controller) |
| Hack Club DJ controller | Redesigning its jog wheels with motors and magnetic encoders | [project](https://blueprint.hackclub.com/projects/78) |
| CNC EncoderPad | 60 mm metal CNC encoder wheel | [GitHub](https://github.com/jpconstantineau/CNC_encoder_pad), [Tindie](https://www.tindie.com/products/jpconstantineau/wireless-video-editing-macropad-and-jog-wheel/) |
| Video editing jog wheel | KY-040 encoder on an Arduino UNO | [Hackster](https://www.hackster.io/news/build-this-diy-jog-wheel-for-better-video-editing-4085cc865d1d) |
| SM JogWheel | A stepper motor as the sensor; its magnetic steps give the feel | [Hackaday.io](https://hackaday.io/project/176488-sm-jogwheel) |
| Doomscroll and Chill | Adafruit ANO wheel as a wireless remote | [guide](https://learn.adafruit.com/doomscroll-and-chill-wireless-ble-scroll-wheel-rotary-encoder-remote) |
| BeetTweek (Eurorack) | Force-feedback knob | [Hackster](https://www.hackster.io/news/the-beettweek-eurorack-module-brings-haptic-feedback-to-electronic-music-making-2fe79acfc8b5) |
| DJ TechTools forum | How people build jog wheels | [thread](https://forum.djtechtools.com/t/jogwheel-construction/35426) |

## Parts and datasheets

| Part | Link |
|---|---|
| SIQ-02FVD3 / SIQ-02FVS3 datasheet (Mitsumi) | https://nmbtc.com/wp-content/uploads/2019/04/switch_siq_02fvs_e.pdf |
| SIQ-02FVD3, SHOU HAN | https://www.lcsc.com/product-detail/C52204352.html |
| SIQ-02FVS3, Mitsumi | https://www.lcsc.com/product-detail/C2925423.html |
| AS5601 | https://www.lcsc.com/product-detail/C5355515.html |
| AS5601 datasheet | https://www.infineon.com/assets/row/public/documents/24/49/infineon-as5601-datasheet-en.pdf |
| MT6701 | https://www.lcsc.com/product-detail/C3202694.html |
| MT6701 datasheet (early revision) | https://voltiq.ru/datasheets/MT6701.pdf |
| AS5600 | https://www.lcsc.com/product-detail/C55240803.html |
| TMAG5110 datasheet | https://www.ti.com/lit/ds/symlink/tmag5110.pdf |
| 6700ZZ bearing | https://www.skdin.com/products/productid-6700zz |

Links checked on 2026-12-23. The Akai MPC forum, the Mach Devices shop and DigiKey block automated
checks, so those three were not opened; the MPC line and the MTS-360 price come from search results.

## If option A or B is built later

1. Choose A or B, and measure the space again on the present layout.
2. Buy the parts and test the feel on a printed mock-up, before changing the board.
3. Then: symbol, footprint, 3D model, schematic, placement, case model, `BUTTONS.md`, `BOM.md`.
