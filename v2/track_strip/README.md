# TRACK_STRIP — 24 buttons + 24 LEDs

One v2 strip: `CTRL_STRIP (LED8 + PUSH8)` and `MAIN_STRIP (PUSH16 + LED16)`
built from the sheets in `lib/`, behind a single `PY32F003` bridge.

## Files

- `track_strip.kicad_sch` — root schematic: two I/O sheets, bridge, connectors
- `ctrl_strip.kicad_sch` — merged `LED8 + PUSH8` sheet
- `main_strip.kicad_sch` — merged `PUSH16 + LED16` sheet
- `track_strip.kicad_pcb` — 100 × 100 mm board, 24 dual keyswitches + 24 LEDs
- `fp-lib-table` / `sym-lib-table` — point at `lib/uMODULAR.*`

## Architecture

The strip is a **bus node**, not a SPI peripheral. `U10` (PY32F003) is the
only thing the brain talks to:

```
brain --I2C--> U10 --SPI--> 74HC595 LED chain  (LED8 -> LED16)
                 \---SPI--> 74HC165 button chain (PUSH8 -> PUSH16)
```

The chain is unchanged; it just moved from the brain's SPI to the bridge's
SPI. The bridge clocks/latches it, debounces buttons locally, and exposes
events + LED targets over I²C. Nothing on the strip talks to the brain's SPI.

### U10 pin map (TSSOP20)

| Pin | Port | Net | Use |
|---|---|---|---|
| 1 | PA2 | SDA_MCU | via 100 R to `I2C_SDA` |
| 2 | PA3 | SCL_MCU | via 100 R to `I2C_SCL` |
| 3 | PA4 | SPI_CS_LED | 595 RCLK |
| 4 | PA5 | IRQ_MCU | open-drain event line (100 R to `I2C_IRQ`) |
| 5 | PA6 | SPI_MISO | 165 chain Q7 |
| 6 | PA7 | SPI_MOSI | 595 SER |
| 7 | VSS | GND | |
| 9 | VCC | +3V3 | module rail, fed from `+3V3_BUS` through F1 |
| 10 | PA13 | SWDIO | programming |
| 11 | PA14 | SWCLK | programming |
| 15 | PF4 | BOOT0 | 10k to GND |
| 18 | NRST | NRST | 10k up, 100n to GND, on `J4.5` |
| 19 | PA0 | SPI_CS_BTN | 165 SH/LD |
| 20 | PA1 | SPI_CLOCK | both chains |

Spare: PA12, PB5, PB6, PB7, PF0, PF1. No address strap yet — firmware uses the
chip UID or a per-strip assignment.

This is the `PY32F003F18P6TU` **pinout F1**. The F002A is not pin-compatible —
every pin number moved and BOOT0 moved from PB6 to PF4.

### Programming

`J4` is the SWD header: `1 SWDIO, 2 SWCLK, 3 GND, 4 +3V3, 5 NRST`.

`NRST` is on the header on purpose. It is the only way to do *connect under
reset*, which is what recovers a bridge whose firmware hangs before it brings
SWD up, or whose watchdog resets the core faster than a debugger can attach.

The factory **ISP bootloader is not usable on this board**, so there is no other
way in. It needs a UART on `PA2`/`PA3` (the alternative pairs
`PA9`/`PA10`/`PA14`/`PA15` are either absent from pinout F1 or already used),
and here `PA2`/`PA3` are the I²C lines behind 100 R. SWD is the only programming
path, and `J4` carries it.

| Tool | Transport | Notes |
|---|---|---|
| `pyocd` + Puya DFP | SWD via CMSIS-DAP or J-Link | `-t py32f003x8` (this part is 64 KB flash / 8 KB RAM). The Puya DFP is not in the CMSIS index, so it has to be installed by hand. |
| Puya-patched OpenOCD 0.12 | SWD | vendor build ships in Puya's `PY32_GCC` package |
| `probe-rs` | SWD | built-in PY32 target support |
| J-Link | SWD | stock SEGGER support has no PY32; needs Puya's `JLinkDevices` installed |

Not recommended: `ST-LINK` (no PY32 support), and `puyaisp` / `PY32IspTool`
(ISP only — see above). Cheap DAPLink clones work, but a few report
`Unexpected ACK value (5)`, which is usually the probe not being powered properly
rather than a real fault.

`J4.4` is `+3V3`, the rail *after* `F1`. Use it as VTref (sense only); do not let
a programmer drive 3V3 into it, or it back-feeds the bus through the fuse.

### Bus

**Plug the strip into `I2C-B`**, the port for user input. In `I2C-A` it still works, but its
buttons are polled, because pin 3 is the clock there. The firmware must not drive pin 3
before the brain enables it (uLink `LINE`).

`J2` / `J3` are 5-pin JST-PH 2.0 mm, wired 1:1 (pass-through). This pin order is
the standard for every uMODULAR module and for the brain:

| Pin | Net | Notes |
|---|---|---|
| 1 | GND | square pad, silk "1" at both connectors |
| 2 | +3V3_BUS | passes J2→J3 untouched; the module taps it through `F1` |
| 3 | I2C_IRQ | two pins away from the clock. `IRQ` on `I2C-B`, `SYNC` on `I2C-A` |
| 4 | I2C_SDA | |
| 5 | I2C_SCL | |

### Bus protection

Fitted on the module so a fault stays on the module:

- `D25` `USBLC6-4SC6` — 4-line ESD array on SDA/SCL/IRQ at the connector
  (one part covers both J2 and J3; the pass-through is the same net).
- `F1` 0.5 A polyfuse — from `+3V3_BUS` to the module's own `+3V3` rail. The bus
  rail itself is not fused in-line, so a dead strip cannot brown out the chain.
- `R62`–`R64` 100 Ω — between the bus nets and U10's `SDA_MCU`/`SCL_MCU`/
  `IRQ_MCU`, limiting fault current into the bridge. They sit on the tap, not in
  the through-path, so the next module still sees the direct bus. 100 Ω keeps
  the low-level at ~0.32 V; 220 Ω would push it to ~0.6 V and eat the I²C VOL
  margin.
- Pull-ups are **not** on the module; the brain owns them (1.2 k per line).

## PCB

100 × 100 mm, 19.05 mm pitch, keys on the front, ICs/passives on the back and
the illumination LEDs on the front above each key. The grid is packed as
tightly as 1u keycaps allow (caps just touch) and then centred, so the keycap
margin is 2.375 mm on all four sides (switch body margin 4.1 mm).

```
8b-1   8b-2   8b-3   8b-4
16b-1  16b-2  16b-3  16b-4   8b-5
16b-5  16b-6  16b-7  16b-8   8b-6
16b-9  16b-10 16b-11 16b-12  8b-7
16b-13 16b-14 16b-15 16b-16  8b-8
```

`8b-N` = `SW(16+N)` / `D(16+N)`; `16b-N` = `SW N` / `D N`. The grid order is
the intended panel order, **not** the shift-chain order — firmware maps one to
the other.

### Keyswitch footprint

`uMODULAR:SW_Cherry_MX_tact_Dual` (from the aciduino v1 board) takes either a
Cherry MX keyswitch **or** a 6 mm tactile switch on the same pads:

- Cherry MX: pads 1/2 at the standard Cherry positions
- 6 mm tact: pads 1/1/2 at `(0.3, 7.4)`, `(-6.2, 7.4)`, `(0.3, 2.9)`; the fourth
  leg is left unsoldered. Body stays centred on the key, like the aciduino.

Same pad numbering either way: pin 1 = signal, pin 2 = GND.

Part families that fit the pads:

- **Keyswitch** — any Cherry MX-compatible PCB-mount switch: Cherry MX1A
  (Red/Brown/Blue), Gateron KS-8/KS-9, Kailh MX. 2 electrical pins + centre peg.
- **Tactile** — 6 × 6 mm THT, 4 legs: Omron B3F-1000, generic TS-1088. Clip the
  fourth leg (the pad is omitted to clear the Cherry pin).

### LED footprint (THT or SMD, one footprint)

`uMODULAR:LED_3mm_0805_Dual`, origin = key centre. Each key has one `D` part
which may be built either way:

| Variant | Pads | Position | Notes |
|---|---|---|---|
| 3 mm THT | 1.8/0.9 mm, 2.54 pitch, pad 1 square = cathode, silk cathode bar | 5.08 mm above key centre | inside the Cherry MX LED bore (aciduino position); hand-solder |
| 0805 SMD | 0.975 × 1.4 mm, cathode bar on silk | 7.8 mm above key centre | just above the switch base, inside the key footprint; 1.1 mm copper gap to the THT pads, 0.3 mm to the switch base; pick-and-place |

Both the switch and the LED footprint are placed **rotated 180°**: the LED
sits above the key centre, the switch reference is printed below the key, and
the switch pins end up at the bottom of the key.

The two pad pairs share a net and are tied by a 0.3 mm F.Cu track in the board
file, so either population works without extra routing. Populate one, not both.

- `D1`..`D24`, green, **220 R series → ~4.5 mA at 3.3 V** (needs a green with
  Vf ≈ 2.0–2.3 V; 525 nm "emerald" parts at Vf 3.0 V+ will be too dim).
  - 0805: XINGLIGHT `XL-2012SYGC` (LCSC C965816, ~$0.006–0.009 each) or
    LITEON `LTST-C170GKT` (LCSC C125090, ~$0.017–0.029)
  - 3 mm THT: Kingbright WP7113 (green)
- No courtyard on the LED footprint: both parts sit inside the keyswitch
  envelope, so the switch footprint's courtyard has a notch for the LED pads
  instead of fighting them.

### Assembly (Seeed Fusion)

- **All SMD on both sides is fab-assembled**: 24 × 0805 LEDs on the front,
  resistors/caps/SOIC/TSSOP on the back. SMD LEDs are machine-placed; Seeed
  explicitly warns that LEDs are temperature-sensitive in manual soldering.
- **THT is hand work**: 24 switches, 3 connectors, and the THT LEDs if that
  variant is built. Keeping the LEDs SMT avoids 24 hand-soldered LED joints.
- DIY builders can hand-solder the 0805 LEDs (or use the THT variant) instead
  of ordering the LED line.

### Back-side parts

- `U1`, `U2`, `U5` = 74HC165, `U3`, `U4`, `U6` = 74HC595 (SOIC-16)
- `U10` = PY32F003 (TSSOP-20, pinout F1), `J4` = SWD header
- `R`/`C` = 0805 SMD
- `F1` polyfuse (1206), `D25` ESD array (SOT-23-6) — the protection block, in
  the free strip above key row 1
- silk `1` at pin 1 of `J2` and `J3` (GND) so a harness cannot be crimped backwards

Placement is grouped by shift-chain segment so routing is short and crossing-free:

- each 165 sits in a column gap next to the eight buttons it scans
  (`U1` = SW1-8, `U2` = SW9-16, `U5` = SW17-24)
- each 595 sits beside the eight LEDs it drives (`U3` = D1-8, `U4` = D9-16,
  `U6` = D17-24)
- each key's **LED series resistor** is in the gap above the key, each
  **button pull-up** in the gap below it — both land straight on the pad they
  serve, so the back layer is a set of short vertical runs
- one decoupling cap per IC

### External-interface cluster (top-right)

The free cell at the top-right corner holds every external-interface part, so
the strict I²C link, its protection and the service port stay in one place:

- `J2` (bus in) and `J3` (bus out) side by side on the top edge
- `U10` directly below them, `J4` (SWD) on the right edge under `J3`
- `C8` (decoupling), `C7`/`R60` (NRST), `R61` (BOOT0) packed around `U10`
- `C9` (100 nF from `+3V3_BUS` to GND) beside `J3`, for long cables (`ARCHITECTURE.md`)
- `R62`–`R64` (100 R bus taps) between the connectors and `U10`

This is what keeps `SDA_MCU`/`SCL_MCU` at 3.0 mm and 9.2 mm and `NRST`/`SWDIO`/
`SWCLK` at 13/26/18 mm of ratsnest. The cost is on the shift chains, which are
long nets anyway; total ratsnest still fell ~7 % versus a centre-placed bridge.

The MISO chain pull-ups (`R1`, `R9`, `R11`, `R36`, `R38`) stay in the
`COLX[2]` column gap. They belong to `U1`/`U2`/`U5`, not to `U10`, so
`SPI_MISO` is the one net that got longer (+64 mm) now that the bridge moved
away from that column.

Nets are assigned from the schematic; the board is **not routed yet** (331
unconnected items = the ratsnest). DRC is clean apart from those unconnected
items.

## Open

- Route the board (2-layer is enough).
- Add a fixed I²C address scheme when a second strip is built.
- `J4` has no `BOOT0`, by design: ISP is unreachable on this board, so a BOOT0
  pin would only add a way to boot a module into system memory by accident.
  Firmware must not remap `PA13`/`PA14` to GPIO — reset-and-connect on `J4` is
  the only recovery path.
