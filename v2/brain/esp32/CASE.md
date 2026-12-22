# Case: side rails for v2 boards (desktop)

Researched and designed 2026-12-21. Every v2 board is **100 × 100 mm with no screws or
holes**. The first case is two 3D-printed side rails:
- the **left** rail grips the board's left edge, and the **right** rail grips its right edge;
- each rail has a slot the board edge slides into, like a cartridge, and crush ribs hold it
  by pressure;
- on a desk, the board floats between the two rails, 12 mm above the table.

The model is parametric: `case/build_rails.py` (Blender) builds the rails and writes the
`.blend`, the STLs and the previews.

![uone in its rails](case/preview_three_quarter.png)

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
| Espressif ESP32-S3 Hardware Design Guidelines | Put the PCB antenna outside the base board; in the housing, keep "a clearance of at least 15 mm … in all directions"; test throughput and range | The uone left rail opens a window around the module |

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
| `RIB_H` / `RIB_W` | 0.55 / 1.2 mm | Triangular ribs under the top lip leave 1.45 mm: 0.15 mm squeeze on a 1.6 mm board, 0.31 mm on 1.76 mm; ramped 2 mm at both ends and 45° on the sides, so the board can slide in or be pushed in from the side |
| `CHAMFER` | 0.5 mm | 45° lead-in at the slot mouth |
| `H_UNDER` | 12 mm | Desk to board underside. The tallest back-side parts: the uone OLED module stack (2.85 mm frame + module PCB + its own parts), the ESP32 module 3.1 mm, the PJ-313D jacks 5 mm. The jack axis sits about 2.5 mm below the board, so plug bodies up to Ø 19 mm clear the desk |
| `LIP_BOT` | 2.0 mm | Bottom lip under the board; it fits the 2.85 mm gap under the uone OLED module (see below) |
| `LIP_TOP` | 3.0 mm | Top lip, and the bridge over the uone windows |
| `W_OUT` | 8.0 mm | Rail body outside the board edge |
| `STOP` | 1.5 mm | Closes the slot behind the back edge (jack side). Both rails stop the board on the same line, which lines them up |

The section is a C: the body sits outside the board, and two lips reach 3 mm onto the
board. Below the bottom lip the rail stops at the board edge, so parts next to the strip
only need to clear the 2 mm lip, not a full-height wall. Each rail is 11 × 17 × 101.5 mm.

## uone specifics

uone has three parts at its side edges (positions from the live board, 2026-12-21):

| Part | Where | What the rail does |
|---|---|---|
| U1 ESP32-S3-WROOM-1 (back) | The module overhangs the left edge by **6.05 mm** (antenna outside the board, as Espressif recommends); y 101.6–119.6 | `uone_rail_left` has an **antenna window**: board y 96.5–124.5, cut through the rail from the desk up to the slot ceiling. The antenna sits inside the rail's footprint (its tip is 1.95 mm from the outer face) and is open below and to the side; only the 3 mm bridge passes 2 mm above it |
| J1 microSD (back) | The socket is 1.1 mm from the left edge; the card sticks out 3.7 mm; y 71.6–85.5 | **SD window**: board y 68.5–88.5, same cut; a finger reaches the push-push card from the side |
| J4 OLED module (back, under the window) | The module PCB ends **1.94 mm** from the right edge, under the board, behind its 2.85 mm frame | Kept as is: the right rail's 2 mm bottom lip slides into the 2.85 mm gap between this board and the module PCB, with **0.85 mm** to spare. **DRC flags it** (KO1 ↔ J4, front and back courtyards): decide in the layout |

The uone footprint `uMODULAR:CaseRail_KeepOut_4mm_100x100_uone` (KO1) leaves two gaps in
the left **back** strip at the windows (local y −16…4 and 12…40). The left front strip and
the right strips are full.

**Fit check** (2026-12-22, all 107 footprints of the current board; runs on every build):

| Rail | Parts touching it | Closest parts |
|---|---|---|
| `uone_rail_left` | none | J1 socket and U1 2.09 mm, inserted microSD card 2.70 mm |
| `rail_right` | none | J4 OLED module 0.85 mm |

- The board itself touches the rails only at the slot floor and the crush ribs, as planned.
- Lowest parts above the desk: J2 / J3 5.9 mm (about 4 mm with a cable plugged in: JST gives
  8 mm mounted height), OLED header pins about 6.5 mm (assumed length), jacks 6.9 mm.
- Mesh check: all three rails are closed meshes with 0 non-manifold edges.

**Fitting uone:** push the left rail onto the left edge **from the side**, with the stop
against the back edge. Slide or push the right rail on the same way. The antenna and the
SD card stick out past the edge, so the left rail can't slide on from the front.
For the other v2 boards, either rail can be slid on from the front.

**RF:** the window leaves the antenna open, but plastic still sits within 15 mm (the bridge
above it, the rail posts beside it). Check Wi-Fi and BLE range with the board in its rails,
as Espressif asks for any housing.

## Printing

- **Orientation:** the STLs are exported lying on the rail's outer face (11 mm tall).
  - The slot opens upwards, so its 2.0 mm gap and the ribs are printed in XY, the accurate
    plane.
  - The windows become vertical through-cuts.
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
| `uone_board.py` | Loads the current board with all its 3D models from `../uone.kicad_pcb` (read only, through `kicad-cli`), adds an inserted microSD card and runs the fit check |
| `uone_case.blend` | Scene: the three rails (collection `print`), the complete uone board, one object per part (`uone board (not printed)`), desk, camera and lights (`preview`) |
| `uone_rail_left.stl` | uone left rail with the SD and antenna windows (print orientation) |
| `rail_right.stl` | Right rail, generic (uone and every other v2 board) |
| `rail_left.stl` | Left rail, generic (other v2 boards; hidden in the scene) |
| `preview_*.png` | Renders: three-quarter, front, back with the jacks, underside, left rail |

Rebuild after changing a parameter **or moving parts on the board** (save it in KiCad first;
a separate Blender process, it doesn't touch an open
Blender):

```sh
cd v2/brain/esp32/case
blender -b --factory-startup --python build_rails.py                  # about 75 s
blender -b --factory-startup --python build_rails.py -- --no-render   # about 10 s, no previews
```

Run inside an open Blender (Text Editor or the Blender MCP), the script builds a new scene
`uone_case` and saves nothing.

## Open items

- **J4 in the right strip:** move the OLED ≥ 2.1 mm left (J4 x ≤ 153.9) to meet the
  rule, or keep it as a uone exception, relying on the 0.85 mm under-lip clearance. Moving
  it also moves the window, and with it SW3 and the D-pad.
- **KO1 Reference text:** KiCad gave the placed footprint a visible `KO1` on F.SilkS at
  the board centre. Today it falls inside the OLED window cut, so it would not print. Hide
  it in KO1's properties.
- **KO1 "Exclude from BOM":** the footprint is excluded, but the symbol is not, so DRC
  shows one schematic-parity warning. Tick *Exclude from bill of materials* on the KO1
  symbol (and on `CaseRail_KeepOut` in the library).
- **I²C cables:** J2 / J3 (vertical JST-PH) with a plug leave 4 mm to the desk for the wires
  to bend. Tight: raise `H_UNDER` to about 16 mm, or use the side-entry PH version.
- **USB-C (J5) sits too far in:** its mouth is 0.72 mm inside the board edge (footprint
  outline y 35.22, edge 34.50). A plug's overmould is taller than the socket, so it can hit
  the board edge before it is fully in. Move J5 at least 0.72 mm towards the edge.
- **Drawn parts:** heights of F1 (part not chosen), the OLED header pins and the small
  buttons SW9 / SW10 are approximate. Measure the real OLED module before printing: the
  0.85 mm depends on its 2.85 mm frame.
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
