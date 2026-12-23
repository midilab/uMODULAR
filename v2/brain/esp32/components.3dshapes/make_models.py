"""STEP models for the uone parts KiCad has no 3D model for.

    uv run --no-project --python 3.12 --with cadquery python make_models.py [model name ...]

Frame: KiCad's model frame, mm. Origin = footprint origin, X right, Y up, Z away from the
board face. Simple shapes from the footprint outlines and the project's docs, for fit
checks and renders, not manufacturer models.
"""
import os
import sys
import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))
BLACK, CREAM, WHITE = (0.03, 0.03, 0.035), (0.85, 0.80, 0.66), (0.9, 0.9, 0.88)
METAL, GOLD = (0.70, 0.70, 0.72), (0.83, 0.62, 0.25)
GREEN = (0.05, 0.30, 0.22)
GLASS, LIT, BLUE = (0.015, 0.015, 0.02), (0.03, 0.09, 0.2), (0.03, 0.10, 0.32)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, r, z0, z1):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def cyl_x(z, r, x0, x1):
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, 0, z))


def slot_y(w, h, z, y0, y1):            # stadium section along Y
    return cq.Workplane("XZ").slot2D(w, h).extrude(-(y1 - y0)).translate((0, y0, z))


def save(name, *parts):
    if sys.argv[1:] and name not in sys.argv[1:]:
        return
    a = cq.Assembly(name=name)
    for i, (shape, rgb) in enumerate(parts):
        a.add(shape, name=f"p{i}", color=cq.Color(*rgb))
    a.export(os.path.join(OUT, name + ".step"))
    bb = a.toCompound().BoundingBox()
    print(f"{name}: x {bb.xmin:.2f}..{bb.xmax:.2f} y {bb.ymin:.2f}..{bb.ymax:.2f} z {bb.zmin:.2f}..{bb.zmax:.2f}")


# PJ-313D: body 11.5 x 6 x 5, 5 mm nose 2.5 mm past the board edge, 3.6 mm bore
save("Jack_3.5mm_ShouHan_PJ-313D_Horizontal",
     (box(0, 11.5, -3, 3, 0, 5).union(cyl_x(2.5, 2.5, -2.5, 0.1)).cut(cyl_x(2.5, 1.8, -3, 10)), BLACK))

# Stereo Thonkiconn, QingPu WQP419GR / PJ366ST (Thonk's drawing), the rack option of the dual jack
# footprints: on the front of a 1.6 mm board while the footprint is on the back, so Z is negative.
# Housing 10 x 10.5 x 9, step 1 mm, bushing 6 mm x 4.5, bore 3.6 mm; axis 9.72 mm from the board edge.
# Drawn black (user, 2026-12-23); the real stereo part is sold in green, only the mono one is black
AX, SEAT = 9.72, -1.6
house = (box(AX - 6, AX + 4.5, -5, 5, SEAT - 9, SEAT)
         .union(box(AX - 4.3, AX + 3.5, -4.1, 4.1, SEAT - 10, SEAT - 9))
         .cut(cyl(AX, 0, 1.8, SEAT - 11, SEAT - 0.5)))
bush = cyl(AX, 0, 3, SEAT - 14.5, SEAT - 10).cut(cyl(AX, 0, 1.8, SEAT - 15, SEAT - 9))
lugs = box(4.65, 4.95, -0.5, 0.5, SEAT, SEAT + 3.5).union(box(12.95, 13.25, -0.5, 0.5, SEAT, SEAT + 3.5))
sleeve = (cq.Workplane("XZ").polyline([(14.2, SEAT - 8.5), (15.3, SEAT - 8.5), (16.35, SEAT), (16.35, SEAT + 3.5),
                                       (16.05, SEAT + 3.5), (16.05, SEAT), (15.0, SEAT - 8.2), (14.2, SEAT - 8.2)])
          .close().extrude(0.4, both=True))
save("Jack_3.5mm_QingPu_WQP419GR_Vertical_OppositeSide", (house, BLACK), (bush, METAL), (lugs.union(sleeve), METAL))

# Alps SKHM: 6.2 x 6.5, body 2.6, stem 3 mm to 3.1
legs = [box(*sorted((s * 3.0, s * 4.6)), y - 0.35, y + 0.35, 0, 0.2) for s in (-1, 1) for y in (-2.25, 2.25)]
body = box(-3.1, 3.1, -3.25, 3.25, 0.05, 2.6)
for leg in legs:
    body = body.union(leg)
save("SW_Alps_SKHM_6.2x6.5mm", (body, METAL), (cyl(0, 0, 1.5, 2.6, 3.1), BLACK))

# XKB TS-1187A: 5.1 x 5.1 x 1.5
save("SW_Push_1P1T_XKB_TS-1187A", (box(-2.55, 2.55, -2.55, 2.55, 0, 1.2), METAL), (cyl(0, 0, 1, 1.2, 1.5), BLACK))

# JST S5B-PH-SM4-TB: side entry, 13.9 x 7.6 x 5.5, mouth at -Y, leads at +Y
shell = (box(-6.95, 6.95, -4.4, 1.6, 0, 5.5)
         .union(box(-6.95, -6.15, 1.5, 3.2, 0, 5.5)).union(box(6.15, 6.95, 1.5, 3.2, 0, 5.5))
         .cut(box(-6.1, 6.1, -5, 0.6, 0.6, 4.9)))
pins = None
for i in range(5):
    x = -4 + 2 * i
    pin = box(x - 0.25, x + 0.25, -3.6, 2.2, 2.5, 3.0).union(box(x - 0.25, x + 0.25, 1.7, 2.2, 0, 3.0)) \
        .union(box(x - 0.25, x + 0.25, 1.7, 4.2, 0, 0.5))
    pins = pin if pins is None else pins.union(pin)
save("JST_PH_S5B-PH-SM4-TB_1x05-1MP_P2.00mm_Horizontal", (shell, CREAM), (pins, METAL))

# HRO TYPE-C-31-M-12: shell 8.94 x 3.26 x 7.3, mouth at -Y
save("USB_C_Receptacle_HRO_TYPE-C-31-M-12",
     (slot_y(8.94, 3.26, 1.63, -3.65, 3.65).cut(slot_y(8.34, 2.66, 1.63, -4, 2.6)), METAL),
     (box(-3.3, 3.3, -3.0, 2.7, 1.28, 1.98), BLACK))

# G-Switch GT-USB-7051A (datasheet drawing), vertical USB-C, 10.5 mm: shell 8.94 x 3.16, base 8.3 x 3.8,
# four shell pins 1.2 mm long at +-2.4 / +-2.15. A mated plug's body stops 1.95 mm above the mouth
def slot_z(w, h, z0, z1):               # stadium section along Z
    return cq.Workplane("XY").slot2D(w, h).extrude(z1 - z0).translate((0, 0, z0))


shell = slot_z(8.94, 3.16, 0.6, 10.5).cut(slot_z(8.34, 2.56, 5.8, 11))
for x in (-2.4, 2.4):
    for s in (-1, 1):
        shell = (shell.union(box(x - 0.25, x + 0.25, *sorted((s * 1.4, s * 2.3)), 0.7, 1.0))
                 .union(box(x - 0.25, x + 0.25, *sorted((s * 2.0, s * 2.3)), -1.2, 1.0)))
base = box(-4.15, 4.15, -1.9, 1.9, 0.05, 2.0).cut(box(-3.3, 3.3, -2, 2, 0, 1.2))
base = base.union(cyl(-3.75, 0, 0.275, -0.65, 0.1)).union(cyl(3.75, 0, 0.275, -0.65, 0.1))
leads = None
for i in range(8):
    for s in (-1, 1):
        lead = box(-2.89 + 0.79 * i, -2.64 + 0.79 * i, *sorted((s * 0.4, s * 1.09)), 0, 0.6)
        leads = lead if leads is None else leads.union(lead)
save("USB_C_Receptacle_G-Switch_GT-USB-7051A_Vertical",
     (shell.cut(base), METAL), (base.union(box(-3.345, 3.345, -0.35, 0.35, 5.8, 10.3)), BLACK), (leads, GOLD))

# Alps EC12E, no switch (datasheet drawing): body 13.2 x 12.4 x 5, bushing 6.8 mm to 10, insulated 6 mm shaft
# to 20 with a 7 mm long flat (4.5 mm thick), two tabs 14 mm apart outside. Pin A is the origin, axis at (7.5, -2.5)
EX, EY = 7.5, -2.5
case = box(EX - 6.6, EX + 6.6, EY - 6.2, EY + 6.2, 0, 4.2)
plate = box(EX - 5.1, EX + 6.6, EY - 6.2, EY + 6.2, 4.2, 5).union(cyl(EX, EY, 3.4, 5, 10))
for s in (-1, 1):
    plate = plate.union(box(EX - 1, EX + 1, *sorted((EY + s * 6.2, EY + s * 7)), -1.0, 5))
    plate = plate.union(box(EX - 1, EX + 1, *sorted((EY + s * 5.0, EY + s * 6.0)), -3.5, 0))
leads = None
for y in (0, -2.5, -5):
    lead = box(-0.15, 0.9, y - 0.4, y + 0.4, 0.3, 0.6).union(box(-0.15, 0.15, y - 0.4, y + 0.4, -3.5, 0.6))
    leads = lead if leads is None else leads.union(lead)
shaft = cyl(EX, EY, 3, 10, 20).cut(box(EX + 1.5, EX + 4, EY - 4, EY + 4, 13, 21))
save("RotaryEncoder_Alps_EC12E_Vertical_H20mm", (case, GREEN), (plate, METAL), (leads, METAL), (shaft, BLACK))

# 22 x 15 mm jog knob for it (own shape, not a bought part): hollow over the bushing, grip grooves, finger dimple
knob = cyl(EX, EY, 11, 6.5, 21.5).faces(">Z").edges().chamfer(1.0).faces("<Z").edges().chamfer(0.4)
knob = knob.cut(cyl(EX, EY, 4, 6, 10.5)).cut(cyl(EX, EY, 3, 6, 20.2).cut(box(EX + 1.5, EX + 4, EY - 4, EY + 4, 13, 21)))
knob = knob.cut(cq.Workplane("XY").polarArray(11.5, 0, 360, 30).circle(0.8).extrude(12.5).translate((EX, EY, 7.2)))
knob = knob.cut(cq.Workplane("XY").sphere(6.08).translate((EX - 5.8, EY, 26.08)))  # 8 wide, 1.5 deep, 0.5 above the bore
assert knob.solids().size() == 1
save("Knob_Jog_D22mm_H15mm_Shaft6mmD", (knob, BLACK))

# 1812 polyfuse: part not chosen, 1.2 mm height assumed
save("Fuse_1812_4532Metric", (box(-1.75, 1.75, -1.6, 1.6, 0, 1.2), BLACK),
     (box(-2.25, -1.75, -1.6, 1.6, 0, 1.2).union(box(1.75, 2.25, -1.6, 1.6, 0, 1.2)), METAL))

save("LED_WS2812B-2020_PLCC4_2.0x2.0mm", (box(-1.1, 1.1, -1, 1, 0, 0.84), WHITE))

# 2.42" OLED: footprint on the front, module behind a 1.6 mm board, so Z is negative
def d(below):
    return -1.6 - below

frame = (box(-31.05, 31.05, -22.1, 16.7, d(2.85), d(0))
         .cut(box(-28.75, 28.75, -14.7, 14.7, d(4), d(-1)))
         .cut(box(-30.3, 30.3, -21.25, 15.85, d(4), d(0.4))))
pcb = box(-35, 35, -26.65, 21.35, d(4.45), d(2.85)).cut(box(-11, 11, -27, -22.9, d(5), d(2)))
for x in (-33, 33):
    for y in (-2.65 - 21.7, -2.65 + 21.7):
        pcb = pcb.cut(cyl(x, y, 1.75, d(6), d(1)))
hdr = box(-4.13, -3.49, 18.48, 19.12, d(5.5), 1.5)
for i in range(1, 4):
    hdr = hdr.union(box(-4.13 + 2.54 * i, -3.49 + 2.54 * i, 18.48, 19.12, d(5.5), 1.5))
save("OLED_2.42in_SSD1309_128x64_Window_TopHeader",
     (frame, METAL), (pcb, BLUE), (hdr, GOLD),
     (box(-30.25, 30.25, -21.2, 15.8, d(2.5), d(0.5)), GLASS),
     (box(-27.505, 27.505, -13.76, 13.73, d(0.5), d(0.45)), LIT),
     (box(-5.08, 5.08, 17.53, 20.07, d(2.85), d(0)).cut(hdr), BLACK))
