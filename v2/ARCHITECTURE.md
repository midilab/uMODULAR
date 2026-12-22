# uMODULAR v2 — Architecture

One brain, many modules, one cable type. Every module carries a small MCU
(default: `PY32F003`, ~$0.10) as a bridge: it owns its peripherals and exposes
one I²C node. The brain schedules and buffers; it does not bit-bang peripherals.

## Decisions

| Topic | Decision |
|---|---|
| Module bridge | `PY32F003` (Cortex-M0+, up to 64K flash, 8K RAM, hw I²C slave + SPI + UART) — default of the candidates below |
| Module link | I²C, daisy-chained, two buses from the brain |
| Connector | JST-PH 2.0 mm, 5-pin, keyed, through-hole option |
| CV resolution | 12-bit now (`MCP4922` on bridge SPI), 16-bit later (`DAC8565`, same footprint family) |
| MIDI | direct brain UART (3 available). I²C only with IRQ + priority if pins matter. Brain: UART1 (GPIO17/18) to 1 IN + 1 OUT on 3.5 mm TRS Type A (`brain/esp32/MIDI.md`) |
| Brain clock / gates | direct brain GPIOs, not I²C: 1 Eurorack CLOCK IN on GPIO21 (NPN level shifter, falling-edge interrupt) + 2 GATE OUTs on GPIO45/46 (0 / +5 V buffers) on 3.5 mm jacks (`brain/esp32/GATE.md`) |
| Logic / power | 3.3 V rail on the cable |
| First bridge module | `track_strip` — 24 buttons + 24 LEDs behind one `PY32F003` |
| Board / case | Every board 100 × 100 mm, no screws or holes. Desktop case: two 3D-printed side rails grip the left and right edges by 3 mm. Keep the **left and right 4 mm free of parts, both faces**, using the `CaseRail_KeepOut_4mm_100x100` footprint (`brain/esp32/CASE.md`) |

Verified in the PY32F003 datasheet (§2.14): the I²C block supports **slave mode**
and **clock stretching** (optional in the shared F002A/F003 I²C IP, enabled for
slave operation). That is what makes the bridge schema work.

## Buses

The ESP32-S3 has two independent I²C controllers, routable to any GPIO pair.
Split by timing class, not by module type:

| Bus | Members | Profile |
|---|---|---|
| `I2C-A` (strict) | MIDI, CV/gate, anything musical | ≤6 nodes, 400 kHz (800 kHz future headroom), IRQ-driven, polled first |
| `I2C-B` (bulk) | pots, LEDs, encoders, sensors | ≤16 nodes, 100–400 kHz, lazy polling, may stall |

All bridge candidates are Fast-mode I²C (100/400 kHz). 800 kHz is optional
**future headroom** on `I2C-A`, not a requirement, and it is a firmware matter on
every candidate — none guarantees it out of the box. 400 kHz already clears the
bandwidth and jitter budget with margin.

Contention is the dominant jitter source. A slow pot scan on `I2C-B` must never
delay a MIDI or CV read on `I2C-A`. That split is the whole point.

## Connector (JST-PH 5-pin)

Two per module (IN + OUT), wired 1:1 — the daisy chain is a pass-through.

| Pin | Net | Notes |
|---|---|---|
| 1 | GND | pin 1, square pad + silk "1" |
| 2 | +3V3_BUS | 2 A/contact; do not exceed ~1 A per contact on LED loads |
| 3 | IRQ | open-drain, shared per bus; two pins away from the clock |
| 4 | SDA | |
| 5 | SCL | 400 kHz on `I2C-A`; 800 kHz future headroom (firmware-verified) |

This order is fixed and is the same on the brain and on every module. IRQ sits
next to the power pair (the loudest loop) and two pins away from the clock, so
the edge-sensitive interrupt sees the least SCL coupling. IRQ is what converts
polling latency into event latency: bridge asserts, brain reads immediately, no
poll interval.

Net names: the cable rail is `+3V3_BUS` everywhere. The brain names the lines
`I2C_A_SDA/SCL/IRQ` and `I2C_B_SDA/SCL/IRQ`; a module only ever sees
`I2C_SDA/SCL/IRQ` (it does not know which bus it is on).

## Bus protection

The chain shares fate: one shorted module or mis-crimped harness can take down
everything behind it. So protection is per connector, on both sides.

| Where | Parts | Job |
|---|---|---|
| Every module | `USBLC6-4SC6` 4-line ESD array on SDA/SCL/IRQ at the connector | cable ESD / hot-plug clamp |
| Every module | 0.5 A polyfuse on the **module's own** +3V3 tap (bus rail passes J2→J3 untouched) | a dead module cannot brown out the chain |
| Every module | 100 Ω series R between the bus nets and the bridge pins | limits fault current into the PY32, keeps VOL in spec (220 Ω would put 0.6 V on the bus), pass-through stays direct |
| Brain | 1.2 k pull-ups on SDA, SCL, IRQ per bus (only here) | bus bias, 100 pF–400 pF rise time |
| Brain | ESD array per connector + 1 A polyfuse between the on-board 3.3 V LDO and `+3V3_BUS` | protects the LDO and the ESP32 pins |
| Brain | no series R | the master drives the bus directly; a series R would eat VOL margin |

Adding series R on the module tap (not the through-path) is what makes this
work: the next module still sees a direct, low-capacitance bus, while a short
in this module or its cable is limited to the bridge's own pin current.

Power budget: the on-board 3.3 V LDO (AMS1117, 1 A rated, thermally lower) feeds
the whole chain through the brain fuse. One `track_strip` is ~120 mA, so ~4–6
strips are realistic before the rail needs its own supply. `+3V3` on the cable
is a convenience rail, not a power distribution network.

## Module classes

- **Bridge I/O** — bridge scans buttons/encoders/pots locally, drives LEDs.
  Reports state + events. Timestamps every edge with a capture timer.
  `track_strip` is the first one: a single `PY32F003` drives the existing
  74HC595/165 chains on its **own** SPI, debounces locally, and exposes the
  result over I²C. No module talks SPI to the brain.
- **Bridge CV/gate** — bridge owns its real-time loop (LFO, envelope, sequencer,
  gate timing) and drives DACs over its own SPI. I²C carries parameters and
  timestamped events only. Never streams audio-rate CV.

Keeping the shift chain on the module is what makes 24+24 fit one bridge:
`SCLK`, `MOSI`, `MISO`, `CS_LED`, `CS_BTN` (~5 pins) instead of 48 direct I/O.
Use the `TSSOP20` part (17 GPIO) — I²C, chain, IRQ, SWD and local extras all
fit. The `SOP16` (14 I/O) would leave no headroom.

## Bridge MCU — candidates

The bridge needs little: hardware I²C **slave** (with SCL stretching), one SPI
master, ~13 GPIO, SWD, 3.3 V, TSSOP20. Any small Cortex-M0+ clears it. The real
filter is distribution, not specs.

The original pick, `PY32F002A`, is **NRND** (not recommended for new designs).
`PY32F003` is the current sibling: same toolchain, same I²C block, more flash/RAM.

Adopted part: **`PY32F003F18P6TU`** (pinout F1, TSSOP20). It is **not**
pin-compatible with the F002A — every pin number moved and BOOT0 moved from PB6
to PF4 — so the symbol, footprint, `track_strip` schematic and netlist were
swapped. This was cheap because the board was still unrouted; doing it later
would have meant a real U10 rework.

| Part | Core | Flash / RAM | Package | Price (1 pc) | China | EU / LatAm | Firmware | Verdict |
|---|---|---|---|---|---|---|---|---|
| **`PY32F003`** (Puya) | Cortex-M0+, 32 MHz | up to 64 K / 8 K | TSSOP20 (P2P STM8S003) | ~$0.11–0.17 | strong (LCSC/Taobao) | LCSC worldwide; not usually DigiKey/Mouser | near-zero (same family/toolchain as F002A) | **default** |
| `STM32G031F6P6` (ST) | Cortex-M0+, 64 MHz | 32 K / 8 K | TSSOP20 | ~$0.80–1.20 | strong | **DigiKey / Mouser / LCSC — everywhere** | low (same M0+ core, new HAL) | **fallback** for local-distributor stock + long lifecycle |
| `CH32V003F4P6` (WCH) | RISC-V QingKe, 48 MHz | 16 K / 2 K | TSSOP20-175mil | ~$0.10 | strongest | weak: limited / fluctuating DigiKey/Mouser stock | high (RISC-V port, new toolchain, 1-wire SDI, tight 2 KB RAM) | cost-only; not recommended |

Selection rule:

- Need only "orderable from LCSC, ships worldwide" → **`PY32F003`**. Cheapest
  current part, least firmware work.
- Need local-distributor stock / second source / long lifecycle in EU or LatAm →
  **`STM32G031F6P6`**. ~6× the price, same M0+ core, cheap port.
- `CH32V003` wins on unit price only; the RISC-V port, 2 KB RAM and distributor
  weakness make it a poor fit for this architecture.

I²C rate: all three are Fast-mode (100/400 kHz) — see [Buses](#buses). None
guarantees 800 kHz out of the box; 400 kHz meets the latency and jitter budget.

## Programming and debug

Every module carries the same **1x05 SWD header**: `1 SWDIO, 2 SWCLK, 3 GND,
4 +3V3, 5 NRST` (`J4` on `track_strip`).

Rules that come out of that, and apply to every module:

- **No BOOT0 on the header.** The factory ISP bootloader needs a UART on
  `PA2`/`PA3` (or `PA9`/`PA10`/`PA14`/`PA15`). On `PY32F003` pinout F1 `PA2`/`PA3`
  are the I²C pins, so ISP is **unreachable** on a bridge as built. A BOOT0 pin
  would therefore buy nothing and only add a way to boot a module into system
  memory by accident — a dead module on the bench. BOOT0 stays 10k to GND.
- **NRST must be on the header.** With no ISP, connect-under-reset is the only
  recovery path for a bridge that hangs before it brings SWD up, or whose
  watchdog resets the core faster than a debugger can attach.
- **Never remap `PA13`/`PA14` to GPIO in firmware.** That kills SWD with no ISP
  fallback, leaving a module that needs the chip reworked to reflash.
- **`+3V3` on the header is the rail *after* the module polyfuse.** Use it as
  VTref (sense only). Never let a programmer drive 3V3 into it: that back-feeds
  the bus through the fuse.

Toolchain, best option first:

| Tool | Notes |
|---|---|
| `pyocd` + Puya DFP | `-t py32f003x8` for the 64 K/8 K part. The Puya DFP is not in the CMSIS index, so install it by hand. |
| Puya-patched OpenOCD 0.12 | vendor build, ships in Puya's `PY32_GCC` |
| `probe-rs` | built-in PY32 target support |
| J-Link | works, but needs Puya's `JLinkDevices`; stock SEGGER has no PY32 |

`ST-LINK` is not supported. Cheap DAPLink clones work; the `Unexpected ACK
value (5)` reports are usually an under-powered probe, not a chip fault.

**Not yet verified on silicon:** the probe path above is researched, not
proven. Before trusting it, flash a real `PY32F003` with `pyocd` and confirm
connect-under-reset on `J4` actually recovers a hung image.

## Firmware protocol: uLink

Brain and modules talk **uLink** (repo `uLink/`, spec in `uLink/PROTOCOL.md`).
It is the contract any brain can implement, with or without uCtrl. In short:

- **Self-describing parameters.** Every module exposes a table of 16-bit
  parameters in typed groups (`PARAM_DESC`). The brain sets and gets them, and
  bulk-sets ranges (24 LEDs in one 52-byte write).
- **Events, not polling, on `I2C-A`.** Notifying parameters queue events
  timestamped at the edge (100 µs ticks). A node holds IRQ low while its queue
  is non-empty, so the line is level-triggered (HID-over-I²C style) and an edge
  can't be lost. Reads carry a sequence ack, so a corrupted read is resent, not dropped.
- **`LATCH` broadcast** (I²C general call). `LATCHED` parameters (CV, gates)
  stage on `SET` and all change on one general-call write, across modules.
- **Integrity.** SMBus PEC (CRC-8) on every frame. Frames are ≤ 72 bytes, so they
  fit the default Wire buffers.
- **Addressing (closes the open item).** No straps. A new module picks an
  address from a 32-address dynamic pool by hashing its UID. The brain reads
  IDENTIFY; two modules on one address merge on SDA and fail the PEC, so the
  brain re-rolls them, then assigns a stable address keyed by UID. The module
  persists it. Simulated: 16 random new modules enumerate in ~0.3 s; after that,
  boot is a single scan.
- **Field update without SWD.** A uLink bootloader on every module, reflashed by
  the brain from SD card or UART (`.ulf` files, `uLink/tools/ulf.py`).

### Bridge flash layout (`PY32F003x8`)

| Region | Address | Notes |
|---|---|---|
| uLink bootloader | `0x08000000` | 4 KB target (8 KB if the measured Thumb size needs it), write-protected |
| image header | `0x08001000` | 32 B header, area padded to 256 B for vector-table alignment |
| app | `0x08001100` | link address of every module app; VTOR relocated |
| node config | last page | persisted uLink address |

Power-loss safety comes from the order of writes. `BEGIN` erases the header
first and `COMMIT` writes it last, after an image CRC-32 check, so any
interruption leaves a module that boots into its bootloader and can be flashed
again. SWD + NRST on `J4` stay the factory and last-resort path, and every rule
in [Programming and debug](#programming-and-debug) still applies.

## Latency budget

Music rule: latency ≤5 ms is fine; **jitter** is the enemy. Target <1–2 ms
jitter on `I2C-A`.

| Signal | Typical | Notes |
|---|---|---|
| Pots | 0.3–1 ms | bridge scans continuously + oversamples |
| Buttons | 5–10 ms | EXTI + short debounce, timestamped |
| LEDs | 0.1–0.25 ms | animate on bridge; brain sends targets |
| CV (parameters) | 0.11–0.27 ms | ≤1 kHz updates |
| Gate out | 0.1–0.25 ms | bridge timer for tight gates |
| MIDI in | 1–2 ms | direct UART |
| Brain clock in / gate out | µs range | direct GPIO interrupt / write on the brain, no bus hop (`brain/esp32/GATE.md`) |
| Audio-rate CV | — | generated on bridge, never over I²C |

## Brain-side rules (ESP32-S3)

1. Critical task ~priority 10–15 on core 0; **never above 22** (23–24 are
   WiFi/BT/IPC).
2. IRQ-driven reads; ring buffer (~0.4 µs) for streams, queue for events.
3. `IRAM_ATTR` + `ESP_INTR_FLAG_IRAM` on MIDI/CV/GPIO ISRs — flash writes
   otherwise blind them for ~30 ms.
4. **Never `portMAX_DELAY` in a producer.** `Wire.requestFrom()` can stall ~1 s
   on timeout; that turns into priority inversion and a watchdog reboot.
   Use finite timeouts + a drop counter.
5. No flash writes during performance.
6. Radio off during performance; WiFi/BT TX preempts user tasks.
7. Keep pull-ups at 1–2.2 kΩ; stay under 400 pF; shorter cable on `I2C-A`.

## Bridge firmware rules

- Service I²C from hardware/interrupt, never a blocking superloop —
  otherwise the bridge becomes the jitter floor.
- Timestamp events before buffering; the brain recovers true timing even if
  the read was late.
- Keep transactions short; packet state, not raw samples.

## Scaling

- ~16 modules per bus before 400 pF bites (≈25 pF/module: bridge pins +
  two connectors + one 10–15 cm cable).
- Beyond that, in order: second bus (free) → `TCA9548A` 8-channel mux
  ($1–2) → CAN/RS-485 backbone for long or noisy runs.
- 112 usable 7-bit addresses are not the limit; capacitance is.

## Open items

- ~~Assign a fixed I²C address per module~~ → resolved by uLink UID addressing
  (see [Firmware protocol: uLink](#firmware-protocol-ulink)); no straps needed.
- **Phase 0 silicon gate** for uLink on `PY32F003`: I²C slave at 400 kHz with
  clock stretching against the ESP32-S3, **general-call** acceptance, VTOR
  relocation to `0x08001100`, flash page erase/program from code (confirm the
  128 B page / 4 KB sector), WRP on the bootloader sectors, bootloader code size
  with `arm-none-eabi-gcc -Os`, and whether Arduino-PY32 Wire works in target
  mode (decides the Arduino vs LL path for module apps).
- `track_strip` bridge conversion is done (symbol + footprint vendored,
  `SPI_CS` split, 100 × 100 mm board generated, bus protection fitted,
  `PY32F003F18P6TU` swapped in). Next: route the board.
- Brain I²C front end is done (`v2/brain/esp32/uone.kicad_sch`): two connectors,
  1.2 k pull-ups, ESD arrays, 1 A bus fuse. The brain's own
  front panel stays on SPI, not I²C: 24 buttons and 16 LEDs on 74HC165 / 74HC595 chains
  (`brain/esp32/BUTTONS.md`, `brain/esp32/STEPS.md`).
- Reference "smart module" schematic (bridge + connector + protection block +
  one I/O block) before per-module boards — copy the block from `track_strip`.
- Confirm 12→16-bit DAC footprint compatibility (`MCP4922` → `DAC8565`).
- Prove the programming path on real silicon: flash a `PY32F003` with `pyocd`
  and confirm connect-under-reset via `J4.5` rescues a hung image. The toolchain
  in [Programming and debug](#programming-and-debug) is researched, not tested.
