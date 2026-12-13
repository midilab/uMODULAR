# uMODULAR v2 — Architecture

One brain, many modules, one cable type. Every module carries a `PY32F002A`
(~$0.09) as a bridge: it owns its peripherals and exposes one I²C node.
The brain schedules and buffers; it does not bit-bang peripherals.

## Decisions

| Topic | Decision |
|---|---|
| Module bridge | `PY32F002A` (Cortex-M0+, 20K flash, 3K RAM, 12-bit ADC, hw I²C slave + SPI + UART) |
| Module link | I²C, daisy-chained, two buses from the brain |
| Connector | JST-PH 2.0 mm, 5-pin, keyed, through-hole option |
| CV resolution | 12-bit now (`MCP4922` on bridge SPI), 16-bit later (`DAC8565`, same footprint family) |
| MIDI | direct brain UART (3 available). I²C only with IRQ + priority if pins matter |
| Logic / power | 3.3 V rail on the cable |
| First bridge module | `track_strip` — 24 buttons + 24 LEDs behind one `PY32F002A` |

Verified in the PY32F002A reference manual (§19.3.4): the I²C block is in **slave
mode by default** and stretches SCL while it services a transfer. That is what
makes the bridge schema work.

## Buses

The ESP32-S3 has two independent I²C controllers, routable to any GPIO pair.
Split by timing class, not by module type:

| Bus | Members | Profile |
|---|---|---|
| `I2C-A` (strict) | MIDI, CV/gate, anything musical | ≤6 nodes, 400–800 kHz, IRQ-driven, polled first |
| `I2C-B` (bulk) | pots, LEDs, encoders, sensors | ≤16 nodes, 100–400 kHz, lazy polling, may stall |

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
| 5 | SCL | 400–800 kHz on `I2C-A` |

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
| Brain | ESD array per connector + 1 A polyfuse between the DevKitC 3V3 pin and `+3V3_BUS` | protects the LDO and the ESP32 pins |
| Brain | no series R | the master drives the bus directly; a series R would eat VOL margin |

Adding series R on the module tap (not the through-path) is what makes this
work: the next module still sees a direct, low-capacitance bus, while a short
in this module or its cable is limited to the bridge's own pin current.

Power budget: the DevKitC 3V3 pin (AMS1117, 1 A rated, thermally lower) feeds
the whole chain through the brain fuse. One `track_strip` is ~120 mA, so ~4–6
strips are realistic before the rail needs its own supply. `+3V3` on the cable
is a convenience rail, not a power distribution network.

## Module classes

- **Bridge I/O** — bridge scans buttons/encoders/pots locally, drives LEDs.
  Reports state + events. Timestamps every edge with a capture timer.
  `track_strip` is the first one: a single `PY32F002A` drives the existing
  74HC595/165 chains on its **own** SPI, debounces locally, and exposes the
  result over I²C. No module talks SPI to the brain.
- **Bridge CV/gate** — bridge owns its real-time loop (LFO, envelope, sequencer,
  gate timing) and drives DACs over its own SPI. I²C carries parameters and
  timestamped events only. Never streams audio-rate CV.

Keeping the shift chain on the module is what makes 24+24 fit one bridge:
`SCLK`, `MOSI`, `MISO`, `CS_LED`, `CS_BTN` (~5 pins) instead of 48 direct I/O.
Use the `TSSOP20` part (17 GPIO) — I²C, chain, IRQ, SWD and local extras all
fit. The `SOP16` (14 I/O) would leave no headroom.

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

- Assign a fixed I²C address per module (UID now; a 2–3 pin strap is the cheap
  option if two identical strips must share a bus without a UID scan).
- `track_strip` bridge conversion is done (symbol + footprint vendored,
  `SPI_CS` split, 100 × 100 mm board generated, bus protection fitted).
  Next: route the board.
- Brain I²C front end is done (`v2/brain/esp32/uone.kicad_sch`): two connectors,
  1.2 k pull-ups, ESD arrays, 1 A bus fuse. The old SPI / `PUSH8` sheet is still
  in that schematic and is obsolete under v2.
- Reference "smart module" schematic (bridge + connector + protection block +
  one I/O block) before per-module boards — copy the block from `track_strip`.
- Confirm 12→16-bit DAC footprint compatibility (`MCP4922` → `DAC8565`).
