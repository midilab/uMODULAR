# Case: side rails for v2 boards (desktop)

Researched and designed 2026-12-21. Every v2 board is **100 × 100 mm with no screws or
holes**. The first case is two 3D-printed side rails:
- the **left** rail grips the board's left edge, and the **right** rail grips its right edge;
- each rail has a slot, closed at both ends, that is pushed onto the board edge from the side;
  crush ribs hold it by pressure;
- on a desk, the board floats between the two rails, 8 mm above the table.

The model is parametric: `case/build_rails.py` (Blender) builds the rails and writes the
`.blend`, the STLs and the previews.

![uone in its rails](case/preview_three_quarter.png)

uone also has a **top case** with buttons and a dial, screwed to its rails: see
[uone top case](#uone-top-case).

## The rule for every v2 board

**Keep the left and right 4 mm of the board free of parts, on both faces.** The rail
grips 3 mm of the edge, and the extra 1 mm is margin.

- KiCad footprint `uMODULAR:CaseRail_KeepOut_4mm_100x100`:
  - courtyards on F.CrtYd **and** B.CrtYd over both 4 × 100 mm strips, so DRC flags any part
    placed there;
  - hatched strips on F.Fab / B.Fab, plus a line at 3 mm where the rail lip ends.
  - It has no pads and no copper, and it is excluded from the BOM and the position file.
- Schematic symbol `uMODULAR:CaseRail_KeepOut` (reference `KO`, value
  `CASE RAIL KEEP-OUT 4mm L+R`): a box with two shaded strips and no pins. Place one on each
  board's root sheet, and set its footprint.
- After Update PCB, put the footprint at the **board centre**, rotation 0.
- Tracks may run under the strips, but the lip presses on them, so keep them under solder
  mask.
- The top and bottom edges are free: connectors (USB-C, jacks) go there.

## Research: how much edge a rail needs

| Source | What it says | What we take |
|---|---|---|
| Eurocard / IEC 60297-3 (Verotec KM6 catalogue, "Eurocards – Critical Dimensions") | "A 2,50 mm wide border is necessary at the top and bottom of printed circuit boards to allow clearance for fitting into card guides" | Industry guides need 2.5 mm, and they are moulded or extruded parts with tight tolerances |
| Bivar COMP-O-GIDE / GRIP-O-GIDE card guides (distributor summary) | Channel for a 1.6 mm card with about **0.4 mm** clearance; a **5.08 mm** "deep channel" for shock and vibration | Slot gap 1.6 + 0.4 = 2.0 mm; deeper engagement holds better |
| JLCPCB capabilities | Thickness tolerance ±10 % for ≥ 1.0 mm: a 1.6 mm board comes out **1.44–1.76 mm** | A plain slot can't grip every board, so crush ribs are needed |
| AISLER community, "Tolerance management between PCB and 3D printing" | The PCB is the reference; "a PCB should never be a press fit in a printed housing"; FDM rounds internal corners; Z is the least accurate axis; add lead-ins; plastics creep and expand more than FR-4 | Clearance slot + small local ribs, not a tight slot; lead-in chamfer; slot gap printed in XY |
| AON3D, "Engineering Fits" | Clearance fit: 1–2 × extrusion width; for press fits use a clearance fit with **0.2 mm crush ribs**; repeated insertion wears the ribs | Ribs give the grip; reprint with taller ribs when they wear |
| Hackaday / Dan Royer, crush ribs | Ribs deform locally, so the fit works on different printers | Same |
| Espressif ESP32-S3 Hardware Design Guidelines | Put the PCB antenna outside the base board; in the housing, keep "a clearance of at least 15 mm … in all directions"; test throughput and range | The uone left rail keeps 1–2 mm of air around the module (see RF below) |

**Chosen:** 3.0 mm engagement and a 4.0 mm keep-out.
- 3 mm is more than the 2.5 mm Eurocard border: a printed lip is less precise than a
  moulded guide.
- 1 mm of margin covers print tolerance, the chamfer and part courtyards.
- It costs 8 % of the board width, leaving 92 mm usable.
- 5 mm (Bivar's deep channel) would cost 10 mm of width for vibration resistance a desktop
  doesn't need.

## Rail design (parameters at the top of `build_rails.py`)

| Parameter | Value | Why |
|---|---|---|
| `ENGAGE` | 3.0 mm | Board edge inside the rail; the lip tip sits 3 mm in from the edge |
| `KEEPOUT` | 4.0 mm | ENGAGE + 1 mm; matches the KiCad footprint |
| `SLOT_GAP` | 2.0 mm | 1.6 mm board + 0.4 mm, as Bivar; fits a 1.76 mm board |
| `RIB_H` / `RIB_W` | 0.55 / 1.2 mm | Triangular ribs under the top lip leave 1.45 mm: 0.15 mm squeeze on a 1.6 mm board, 0.31 mm on 1.76 mm; ramped 2 mm at both ends and 45° on the sides, so the board can be pushed in from the side |
| `CHAMFER` | 0.5 mm | 45° lead-in at the slot mouth |
| `H_UNDER` | 8 mm | Desk to board underside. The tallest back parts are the side-entry bus connectors J2 / J3 (5.5 mm), which leaves about 2.5 mm of air for board flex, solder and part tolerances. The jack axis is about 2.5 mm below the board, so **plug bodies up to Ø 11 mm** clear the desk. (12 mm at first, then 16 mm for the vertical connectors; slimmed 2026-12-22 at the user's request) |
| `LIP_BOT` | 2.0 mm | Bottom lip under the board; it fits the 2.85 mm gap under the uone OLED module (see below) |
| `LIP_TOP` | 2.0 mm | Top lip, and the cover over the uone openings |
| `W_LEFT` | 4.0 mm | Left rail outside the board edge: 3 mm antenna pocket + 1 mm wall. (8.5 mm while the antenna stuck out 6 mm; U1 moved inwards 2026-12-22) |
| `W_RIGHT` | = `W_LEFT` | Right rail outside the board edge, the same size as the left one (user, 2026-12-22). Nothing sticks out there |
| `FLOOR` | 1.2 mm | Material kept under the SD opening |
| `STOP` | 1.5 mm | Closes the slot at **both ends**, front and back, so the board can't slide out and both rails line up |
| `END_GAP` | 0.25 mm | Play between the board and each end stop, for the board outline tolerance |

The section is a C: the body sits outside the board, and two lips reach 3 mm onto the
board. Below the bottom lip the rail stops at the board edge, so parts next to the strip
only need to clear the 2 mm lip, not a full-height wall. Both rails are
7 × 12 × 103.5 mm (they were 13 × 21 × 103.5 mm).

## uone specifics

uone has three parts at its side edges (positions from the live board, 2026-12-21):

| Part | Where | What the rail does |
|---|---|---|
| U1 ESP32-S3-WROOM-1 (back) | The module ends **0.3 mm inside** the left edge (moved inwards by the user, 2026-12-22), so the whole 6 mm antenna is over the board, with no copper under it; y 103.1–121.1 | `uone_rail_left` has a **closed pocket**, open only towards the board: 22 mm long, 3 mm deep, 3.3 mm of air past the antenna and 2 mm at its sides. The antenna is covered outside (1 mm wall), above and below |
| J1 microSD (back) | The socket is 1.1 mm from the left edge; the card sticks out 3.7 mm; y 71.6–85.5 | **Opening through the left wall** only at the card: 17 × 8 mm inside, flared towards the outside for a finger, with a 1.2 mm floor. The card end sits 0.3 mm inside the outer face |
| J4 OLED module (back, under the window) | The module PCB ends **1.94 mm** from the right edge, inside the 4 mm strip. **Accepted uone exception** (user, 2026-12-22): KO1 has a gap here | `uone_rail_right` has no **bottom lip** along the module (50 mm); the wall behind stays solid. The board is held by the lip before and after it |

The uone footprint `uMODULAR:CaseRail_KeepOut_4mm_100x100_uone` (KO1) leaves two gaps in
the left **back** strip at the rail openings (local y −16…4 and 12…40). The right strips have a gap at
the OLED module on both faces (local y −32.5…17.5): J4's courtyard covers the module on both
sides. The left front strip is full. Place nothing else in the gaps.

**Fit check** (2026-12-24, all 226 footprints of the current board except J13 and the front USB-C connectors, 7 mm rails; runs on every build):

| Rail | Parts touching it | Closest parts |
|---|---|---|
| `uone_rail_left` | none | J1 socket 1.54 mm, R29 1.61 mm, C43 / R55 / R56 1.74 mm, U1 1.86 mm, inserted microSD card 2.54 mm |
| `uone_rail_right` | none | J4 OLED module 1.31 mm, U6 1.69 mm, D42 1.74 mm, FB1 / FB2 1.94 mm, C20 1.99 mm |

- The board itself touches the rails only at the slot floor and the crush ribs, as planned.
- Lowest parts above the desk: J2 / J3 2.4 mm, OLED header pins 2.5 mm (assumed length: trim
  the real ones), jacks 2.9 mm. Keep loose metal off the desk under the board.
- **Highest part on the front:** the encoder shaft, 20 mm above the board (`ENCODERS.md`; no knob in the model yet). On a rack
  build the front USB-C connectors J14 and J16 stand 10.5 mm high.
- **J13 (rack power header) is left out:** it is soldered on rack builds only. At about 9 mm it is taller than
  the 8 mm under the board, so don't fit it on a board that goes in these rails.
- Mesh check: all four rails are closed meshes with 0 non-manifold edges.

**Fitting (every board):** push each rail onto its edge **from the side**. The slot is closed
at the front and back, so the board can't slide in lengthwise.

**RF:** the antenna is over the board and fully covered by the rail (user choice, 2026-12-22), with 3.3 mm
of air and a 1 mm wall in front of it. In Espressif's placement test (ESP-WROOM-02, option 4: board edge, no
copper below) the transmit power was about the same as with the antenna outside the board (+0.5 dB on
average), but the signal quality (EVM) was about 6 dB worse, which costs top speed first. That is
enough for updates, settings and wireless MIDI. Plain PLA or PETG passes 2.4 GHz, but Espressif advises 15 mm
of clearance in a housing: test Wi-Fi and BLE with the board in its rails. Keep the area under the antenna
free of copper (`README.md`, routing notes).
**Do not use carbon-filled, metal-filled or conductive filament** for this rail.

## uone top case

Designed 2026-12-30, **not printed yet**. It closes the desktop build: a face plate, a cap for every
button, a dial for the encoder, and two cheeks that clamp the plate onto the rails. Four screws
come up through the rails, so none is visible. `case/build_top.py` builds it.

![uONE](case/preview_top_uone.png)

**uONE** is the version we build. The other two stay in the same Blender file for later:

| Version | Pads | Dial | D-pad | Base |
|---|---|---|---|---|
| **uONE** (cream, blue-grey sides) | 11 × 7.2 mm, hard edges, round light below each | 16 mm knob | Cross | Flat |
| uONE XS (light grey) | 11 × 7.2 mm, soft edges, light slot below each | 22 mm, low, finger dimple | Cross | Tilted 8° |
| NIGHT (black) | 12.4 × 9.2 mm, milky, the whole pad lights up | 18 mm, ribbed | Round | Flat; acrylic window over the display |

### How it works

- **Caps:** each rests on its switch. A flange under the plate keeps it in, with 0.3 mm of play up and
  down and 0.35 mm at the sides.
- **D-pad:** one cross on SW1–SW4. A pivot pin in the middle ends 0.15 mm above the board, so the
  cross can tilt but not go down flat (`preview_top_uone_section.png`).
- **SHIFT:** as wide as the three TRANSPOSE caps above it. It presses SW8 in its middle.
- **Lights:** short pieces of clear 1.75 mm filament carry each LED's light to the top.
- **Rails:** the ones in `uone_top/` have wider feet for the screws. With the top case, print these
  **instead of** `uone_rail_left.stl` / `uone_rail_right.stl`.

### Parts

STL files in `case/uone_top/`, already turned for printing. No supports.

| File | Pieces | Colour |
|---|---|---|
| `rail_left`, `rail_right`, `cheek_left`, `cheek_right` | 1 each | Blue grey |
| `face`, `dial` | 1 each | Cream |
| `bezel` (display frame) | 1 | Cream for the first 1.8 mm, then dark |
| `bed` (around the pads), `d-pad`, `d-pad_pivot` | 1 each | Dark |
| `pad_x16` | 16 | Grey |
| `transpose_x3` | 3 | Cream |
| `shift` | 1 | Red |

Also needed: 4 × M2 × 12 mm screws, and 24 pieces of clear 1.75 mm filament (16 of 4.4 mm for the steps,
8 of 5 mm for the connector lights and TRANSPOSE).

### Assembly

1. Cut 4 mm off the encoder's plastic shaft: it then ends 16 mm above the board.
2. Glue the light pieces into the bed and the face, and the pivot pin into the D-pad.
3. Snap the bezel into the face from the front.
4. Lay both cheeks upside down on a soft cloth and put the face in them, upside down too: two pins per
   cheek fit its holes.
5. Lay in the bed, then all caps, then the board in its rails.
6. Screw through the rails into the cheeks. The screws cut their own thread (1.7 mm holes, 4 mm deep):
   tighten gently.
7. Turn it over and push the dial on.

### Checked on every build

Closed meshes; no part inside another or inside the board; every cap at rest, pressed, and pressed at each
of its four edges; the D-pad tilted in all four directions. It also prints how much of the display the
pads hide: 8 of 64 rows for someone sitting in front of it (55°), 14 at 45° and 5 at 65°.

## Printing

- **Orientation:** the STLs are exported lying on the rail's outer face (7 mm tall).
  - The slot opens upwards, so its 2.0 mm gap and the ribs are printed in XY, the accurate
    plane.
  - The antenna pocket opens upwards, and the SD opening narrows gently as it goes up.
  - No supports needed.
- **Material:** PETG is preferred: its ribs give way without cracking. PLA works.
- **Settings:** 0.4 mm nozzle, 0.2 mm layers, at least 3 walls, 20–30 % infill.
- **First print:** cut a 20 mm long piece of `rail_right.stl` in the slicer and test it on
  the real board:
  - too tight: lower `RIB_H` by 0.1;
  - loose, or once the ribs wear: raise it by 0.1.
  - Then rebuild.

## Files (`case/`)

| File | What it is |
|---|---|
| `build_rails.py` | The parametric build; all sizes at the top |
| `uone_board.py` | Loads the current board with all its 3D models from `../uone.kicad_pcb` (read only, through `kicad-cli`), leaves out the rack power header (`NOT_FITTED`: J13), puts the Eurorack jacks and the vertical USB-C connectors (`RACK_USB`: J14, J16) in their own collection, adds an inserted microSD card and runs the fit check |
| `uone_case.blend` | Scene: the four rails (collection `print`), the complete uone board, one object per part (`uone board (not printed)`), the five front jacks and two front USB-C connectors (`Eurorack connectors (rack build)`: hide it to see the desktop build), desk, camera and lights (`preview`) |
| `uone_rail_left.stl` | uone left rail: antenna pocket and SD opening |
| `uone_rail_right.stl` | uone right rail: bottom lip relieved at the OLED |
| `rail_right.stl` | Right rail, generic (other v2 boards; hidden in the scene) |
| `rail_left.stl` | Left rail, generic (other v2 boards; hidden in the scene) |
| `build_top.py` | The parametric build of the uone top case; it uses `build_rails.py` for the rails |
| `uone_top.blend` | Scene: the three versions side by side, each with the board. Select `uONE MOVE / EXPLODE` and drag its `explode` property (Object properties, Custom Properties) from 0 to 1 to take the case apart |
| `uone_top/*.stl` | Print files of uONE, rails included |
| `preview_top_*.png` | Renders of the top case: the three versions, and uONE from the front, taken apart and cut through the D-pad |
| `preview_*.png` (others) | Renders of the desktop build: three-quarter, front, back with the jacks, underside, left rail, and both uone rails from the inside |

Rebuild after changing a parameter **or moving parts on the board** (save it in KiCad first;
a separate Blender process, it doesn't touch an open
Blender):

```sh
cd v2/brain/esp32/case
blender -b --factory-startup --python build_rails.py                  # about 75 s
blender -b --factory-startup --python build_rails.py -- --no-render   # about 10 s, no previews
blender -b --factory-startup --python build_top.py -- --no-render     # top case, about 1 min, no previews
```

`build_top.py` without `--no-render` also makes its previews, which takes several minutes. `--stl uone_xs` or
`--stl night` writes the print files of the other versions. All options are at the top of the script.

Run inside an open Blender (Text Editor or the Blender MCP), the script builds a new scene
`uone_case` and saves nothing.

## Open items

- **Top case, first print:** rails, face, D-pad with its pin, SHIFT and TRANSPOSE. Test the feel of SHIFT pressed at its
  ends, and of the TRANSPOSE caps: they are only 6.2 mm wide, 8 mm apart. If they are hard to tell apart, give
  them hollow tops and make the middle one 1 mm higher.
- **Top case, lettering:** the names and the logo are in the pictures only, not in the STL files. To decide:
  a second colour in the first layer, a decal, or engraving.
- **`REF**` texts:** SW1–SW8 and SW11–SW26 (front) and J6, J8–J11 (back) each carry a stray `REF**` on the
  silkscreen, left by the placement tool. Delete them in KiCad before ordering boards.
- **KO1 Reference text:** KiCad gave the placed footprint a visible `KO1` on F.SilkS at
  the board centre. Today it falls inside the OLED window cut, so it would not print. Hide
  it in KO1's properties.
- **KO1 "Exclude from BOM":** the footprint is excluded, but the symbol is not, so DRC
  shows one schematic-parity warning. Tick *Exclude from bill of materials* on the KO1
  symbol (and on `CaseRail_KeepOut` in the library).
- **Drawn parts:** heights of F1 (part not chosen), the OLED header pins and the small
  buttons SW9 / SW10 are approximate. Measure the real OLED module before printing.
- **Blender MCP:** it could not connect on 2026-12-21. The add-on on disk is older than the
  server (expected protocol 23). The files were built with the same script in headless
  Blender 5.3.1. To use it live: run `uvx mcp-for-blender install-addon`, then in Blender
  disable and re-enable *Interface: MCP for Blender* and click *Connect to MCP server*.

## References

- Verotec KM6 subracks catalogue (Eurocard critical dimensions, 2.50 mm card-guide border): https://www.verotec.co.uk/web_book/03/03-%20Km6-1_16.pdf
- Bivar COMP-O-GIDE / GRIP-O-GIDE card guides (channel clearance, deep channel), distributor summary: https://www.superb-tech.com/passive-components/pcb-card-guides-and-board-retainers-for-rack-cards.html
- JLCPCB capabilities (board thickness tolerance): https://jlcpcb.com/capabilities/Capabilities
- AISLER community, tolerance management between PCB and 3D printing: https://community.aisler.net/t/tolerance-management-between-pcb-and-3d-printing/5540
- AON3D, engineering fits for 3D-printed assemblies (crush ribs): https://www.aon3d.com/engineering-fits-how-to-design-for-3d-printed-assemblies/
- Hackaday, crush ribs for 3D-printed press fits: https://hackaday.com/2020/10/15/adding-crush-ribs-to-3d-printed-parts-for-a-better-press-fit/
- Espressif ESP32-S3 Hardware Design Guidelines, PCB layout (module placement, housing clearance): https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html
