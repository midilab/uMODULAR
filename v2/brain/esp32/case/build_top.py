"""uMODULAR uone top case: face plate, buttons and dial, parametric build for Blender (5.x).

Three versions, all built from the same functions:
  uONE      the one we build; its print files go to uone_top/
  uONE XS   kept for later: soft pads, big low dial, tilted base
  NIGHT     kept for later: pads that light up, acrylic window, round D-pad

The top closes the desktop build. It lies on the side rails (build_rails.py):
  face    flat plate, stands on the rails' top lips and carries the names
  bed     dark plate around the 16 step pads, a bit lower than the face
  bezel   frame around the display
  cheeks  two side strips that clamp the face; four M2 x 12 screws come up through the rails
          and end in them, so no screw is visible
Every button gets a cap that rests on its switch; a flange under the plate keeps it in.
The four direction switches share one cross with a pivot pin in the middle.
No part needs support: the rails print on their outer face, the keys and the D-pad on their
underside, everything else upside down. The STL files are already turned.

The rails here have wider feet for the screws, so they are not the ones in uone_rail_*.stl.

Switch, LED, encoder, display and connector positions are read from ../uone.kicad_pcb on every
build, so the top follows the board.

Run headless (writes uone_top.blend, uone_top/*.stl and the preview_top_*.png next to this file):
    blender -b --factory-startup --python build_top.py
Options after "--":
    --only uone,night         build only these (uone, uone_xs, night)
    --stl uone_xs             print files of another version, in uone_xs_top/
    --views uone,night_back   pictures: a version's name alone or with _flat, _player, _back, _exploded
                              or _section, and all
    --samples 24 --scale 0.5  picture quality and size
    --no-render, --no-save, --no-check

Units and axes as in build_rails.py: mm, X left -> right, Y front edge -50 -> back edge +50,
Z up from the desk.
"""
import math
import os
import re
import sys
sys.dont_write_bytecode = True
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT_DIR)
import build_rails as rails  # noqa: E402
import uone_board  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


# ---- heights (mm above the desk) -------------------------------------------
Z_PCB = rails.H_UNDER + rails.PCB_T     # board front face, 9.6
Z_RAIL = rails.Z_TOP                    # rail top, 12.0
Z_STEM = 12.69                          # top of every switch stem (checked against the model)
Z_CAP = Z_STEM + 0.01                   # flat underside of every cap: it rests on the stem
FLANGE = 0.8                            # flange thickness
PLAY = 0.3                              # how far a cap can lift before the flange stops it
Z_UNDER = Z_CAP + FLANGE + PLAY         # underside of face and bed, 13.8
Z_BED = Z_UNDER + 1.0                   # pad bed top, 14.8
Z_FACE = Z_UNDER + 1.6                  # face top, 15.4
Z_WALL = 14.2                           # wall between display and pads: low, or it hides display rows
Z_PAD = 17.0                            # pad tops
Z_KEY = 16.9                            # SHIFT and TRANSPOSE tops
Z_CHEEK = 17.2                          # cheek tops
TRAVEL, R_STEM = 0.25, 1.5              # switch travel and stem radius (SKHMQLE010)
STAND = Z_PCB + 0.2                     # ribs and posts stop here: boards are 1.6 mm +-0.16

# ---- plan sizes ------------------------------------------------------------
Y0, Y1 = rails.Y0, rails.Y1             # same length as the rails, +-51.75
GAP = 0.35                              # air around every cap
PAD_X, PAD_Y = 5.5, (-2.8, 4.4)         # step pad around its switch: 11 x 7.2, LED hole below it
GLOW_X, GLOW_Y = 6.2, (-5.0, 4.2)       # pad that covers its LED: 12.4 x 9.2
TR_X, TR_Y = 3.1, (-2.8, 3.8)           # TRANSPOSE caps, 6.2 x 6.6 on an 8 mm pitch
LED_Y = -4.6                            # light hole, 0.15 mm lower than the LED itself
LED_R = 0.95                            # for a piece of clear 1.75 mm filament
DPAD_REACH, DPAD_HALF = 10.8, 3.9       # cross: 21.6 mm over all, arms 7.8 mm wide
DPAD_DISC = 10.6                        # or a round pad, radius
PANEL_WALL = 1.25                       # bezel wall left and right of the display opening
SCREW = (51.65, 47.75)                  # M2 screws at x = +-, y = +-: just outside the board edge
FOOT = 8.0                              # widened rail feet for the screw heads, 8 x 8 mm

# how far each group rises in the exploded view (mm)
LIFT = {"screws": 4, "rails": 36, "board": 64, "caps": 102, "lights": 118, "bed": 130, "face": 160, "top": 192}

VERSIONS = [
    dict(file="uone", name="uONE", dx=-150, tilt=0,
         face="cream", cheek="blue grey", rail="blue grey", bed="charcoal", pad="pad grey", key="cream",
         dpad="charcoal", dial="cream", shift="red", ink="ink", logo="red",
         pad_style="crisp", bezel="frame", dial_style="cone", light="pins", dpad_style="cross", bar=False),
    dict(file="uone_xs", name="uONE XS", dx=0, tilt=8,
         face="light grey", cheek="light grey", rail="light grey", bed="dark grey", pad="pad dark", key="light grey",
         dpad="dark grey", dial="dark grey", shift="red", ink="ink", logo="dark grey",
         pad_style="soft", bezel="bevel", dial_style="jog", light="slots", dpad_style="cross", bar=True),
    dict(file="night", name="NIGHT", dx=150, tilt=0,
         face="night", cheek="black", rail="black", bed="black", pad="milk", key="mid grey",
         dpad="black", dial="black", shift="red", ink="white ink", logo="white ink",
         pad_style="glow", bezel="window", dial_style="knurl", light="pads", dpad_style="disc", bar=False),
]
PICTURES = "uone,uone_player,uone_exploded,uone_section,uone_xs,night,all"
LIT = {1, 4, 7, 11, 13}                 # steps shown lit in the pictures
LIT_JACKS = {"D32", "D34", "D36"}
SRGB = {
    "cream": (233, 226, 206), "blue grey": (138, 147, 160), "charcoal": (52, 55, 60), "pad grey": (142, 145, 151),
    "red": (206, 32, 38), "ink": (45, 46, 50), "light grey": (200, 199, 195), "dark grey": (74, 75, 80),
    "pad dark": (104, 106, 112), "night": (47, 49, 54), "black": (22, 23, 25), "milk": (222, 222, 218),
    "mid grey": (118, 121, 127), "white ink": (225, 225, 222), "desk": (172, 172, 170),
}


# ---- 2D outlines (counter-clockwise point lists) ----------------------------
def rrect(rect, r, n=6):
    x0, x1, y0, y1 = rect
    r = max(min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3), 0.02)
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        out += arc(cx, cy, r, a0, a0 + 90, n)
    return out


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def grow(rect, d):
    x0, x1, y0, y1 = rect
    return (x0 - d, x1 + d, y0 - d, y1 + d)


def at(c, hx, ys):
    """Rectangle around the point c: +-hx wide, ys = (below, above)."""
    return (c[0] - hx, c[0] + hx, c[1] + ys[0], c[1] + ys[1])


def circle(cx, cy, r, n=48):
    return arc(cx, cy, r, 0, 360, n)[:-1]


def plus(c, reach, half, r, n=4):
    """Cross outline with round outer corners."""
    r = max(r, 0.02)
    a, b, i = reach - r, half - r, half
    pts = (arc(a, b, r, 0, 90, n) + [(i, i)] + arc(b, a, r, 0, 90, n) + arc(-b, a, r, 90, 180, n) + [(-i, i)]
           + arc(-a, b, r, 90, 180, n) + arc(-a, -b, r, 180, 270, n) + [(-i, -i)] + arc(-b, -a, r, 180, 270, n)
           + arc(b, -a, r, 270, 360, n) + [(i, -i)] + arc(a, -b, r, 270, 360, n))
    return [(c[0] + x, c[1] + y) for x, y in pts]


# ---- solids ----------------------------------------------------------------
def loft(name, sections, coll):
    """Closed solid through outlines with the same number of points: [(points, z), ...] upwards."""
    n = len(sections[0][0])
    v = [(x, y, z) for pts, z in sections for x, y in pts]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(len(v) - n, len(v)))]
    for s in range(len(sections) - 1):
        a, b = s * n, (s + 1) * n
        f += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    return rails.mesh_obj(name, v, f, coll)


def prism(name, pts, z0, z1, coll):
    return loft(name, [(pts, z0), (pts, z1)], coll)


def slab(name, rect, z0, z1, coll):
    return rails.box(name, *rect, z0, z1, coll)


def prism_yz(name, pts, x0, x1, coll):
    """Extrude a YZ polygon from x0 to x1."""
    n = len(pts)
    v = [(x0, y, z) for y, z in pts] + [(x1, y, z) for y, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    ob = rails.mesh_obj(name, v, f, coll)
    rails.fix_normals(ob)
    return ob


def lathe(name, c, profile, coll, n=96, wave=None):
    """Solid of revolution around the vertical axis through c. profile: (r, z), axis to axis."""
    v, f, rings = [], [], []
    for r, z in profile:
        if r < 1e-6:
            rings.append([len(v)])
            v.append((c[0], c[1], z))
            continue
        rings.append(list(range(len(v), len(v) + n)))
        for i in range(n):
            a = 2 * math.pi * i / n
            q = r - (wave(a) if wave and r > 8.4 else 0)
            v.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a), z))
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                f.append((a[0], b[i], b[j]))
            elif len(b) == 1:
                f.append((a[i], b[0], a[j]))
            else:
                f.append((a[i], b[i], b[j], a[j]))
    ob = rails.mesh_obj(name, v, f, coll)
    rails.fix_normals(ob)
    return ob


def ball(name, c, z, r, coll, n=64):
    prof = [(r * math.sin(math.pi * i / 32), z - r * math.cos(math.pi * i / 32)) for i in range(33)]
    prof[0], prof[-1] = (0, z - r), (0, z + r)
    return lathe(name, c, prof, coll, n)


def cap(name, stem, rect, r, z1, coll, edge=0.6, steps=1, flange=(0, 0, 0, 0)):
    """Button cap: body from the switch stem to z1 with a chamfered (steps=1) or rounded edge, and
    a flange that sticks out by flange = (left, right, front, back) mm; GAP of it is in the open."""
    sec = [(rrect(rect, r), Z_CAP), (rrect(rect, r), z1 - edge)]
    for k in range(1, steps + 1):
        a = math.pi / 2 * k / steps
        d, h = (edge, edge) if steps == 1 else (edge * (1 - math.cos(a)), edge * math.sin(a))
        sec.append((rrect(grow(rect, -d), r - d), z1 - edge + h))
    ob = loft(name, sec, coll)
    x0, x1, y0, y1 = rect
    fl = (x0 - flange[0], x1 + flange[1], y0 - flange[2], y1 + flange[3])
    add(ob, prism("flange", rrect(fl, 0.5, 3), Z_CAP, Z_CAP + FLANGE, coll))
    # hollow over the switch body: a cap pressed at its edge tips by up to 0.9 mm there
    body = (max(stem[0] - 3.5, x0 + 0.8), min(stem[0] + 3.5, x1 - 0.8), stem[1] - 9, stem[1] + 9)
    hollow = slab("hollow", body, Z_CAP - 1, Z_CAP + 0.4, coll)
    return add(cut(ob, hollow), prism("boss", circle(*stem, 1.9, 32), Z_CAP, Z_CAP + 0.8, coll))


def boolean(ob, tool, op):
    m = ob.modifiers.new("b", "BOOLEAN")
    m.operation, m.object, m.solver = op, tool, "MANIFOLD"
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def two_tone(ob, z, name):
    """One filament change: everything above z gets the second colour."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for f in bm.faces:
        f.material_index = int(f.calc_center_median().z > z)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.materials.append(plastic(name))


def add(ob, *tools):
    for t in tools:
        boolean(ob, t, "UNION")
    return ob


def cut(ob, *tools):
    for t in tools:
        boolean(ob, t, "DIFFERENCE")
    return ob


# ---- positions, read from the board -----------------------------------------
class Board:
    def __init__(self, coll):
        ob = {o.name: o for o in coll.objects}

        def centre(ref, z0=0.0, z1=99.0):
            v = [p.co for p in ob[ref].data.vertices if z0 < p.co.z < z1]
            return tuple((min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in (0, 1))

        def stem(ref):
            z = max(p.co.z for p in ob[ref].data.vertices)
            assert abs(z - Z_STEM) < 0.02, f"{ref}: stem top at {z:.2f}, expected {Z_STEM}"
            return centre(ref, Z_STEM - 0.2)

        self.keys = [stem(f"SW{i}") for i in range(11, 27)]
        self.leds = [centre(f"D{i}", Z_PCB + 0.5) for i in range(7, 23)]
        self.up, self.down, self.right, self.left = (stem(f"SW{i}") for i in (1, 2, 3, 4))
        self.dpad = ((self.left[0] + self.right[0]) / 2, (self.up[1] + self.down[1]) / 2)
        self.tr = [stem(f"SW{i}") for i in (5, 6, 7)]
        self.tr_led = centre("D45", Z_PCB + 0.5)
        self.shift = stem("SW8")
        self.enc = centre("ENC1", 17.5, 19.8)
        self.jack_leds = {d: centre(d, Z_PCB + 0.5) for d in ("D31", "D32", "D33", "D34", "D35", "D36", "D44")}
        self.jacks = {j: centre(j)[0] for j in ("J9", "J8", "J10", "J11", "J6", "J15", "J5")}
        # lit area of the display (55.01 x 27.49 mm) and the window cut in the board around it
        self.lit = (*(f(p.co.x for p in ob["J4"].data.vertices if 7.53 < p.co.z < 7.56) for f in (min, max)),
                    *(f(p.co.y for p in ob["J4"].data.vertices if 7.53 < p.co.z < 7.56) for f in (min, max)))
        cx, cy = (self.lit[0] + self.lit[1]) / 2, (self.lit[2] + self.lit[3]) / 2
        self.window = (cx - 28.75, cx + 28.75, cy - 14.7, cy + 14.7)
        # opening of the bezel: hides the board's cut edge except below, where every 0.1 mm of view counts
        self.opening = (self.window[0] + 0.35, self.window[1] - 0.35, self.window[2], self.window[3] - 0.3)
        self.panel = (self.opening[0] - PANEL_WALL, self.opening[1] + PANEL_WALL)   # bed and bezel, x
        self.bed_top = self.keys[0][1] + PAD_Y[1] + GAP                              # bed's back edge, y


# ---- materials ---------------------------------------------------------------
def lin(rgb):
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb)) + (1.0,)


def shader(name, rough=0.5, bevel=0.2):
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    n = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    n.inputs["Roughness"].default_value = rough
    if bevel:                                # rounds the edges in the pictures only
        b = m.node_tree.nodes.new("ShaderNodeBevel")
        b.samples = 4
        b.inputs["Radius"].default_value = bevel
        m.node_tree.links.new(b.outputs["Normal"], n.inputs["Normal"])
    return m, n


def plastic(name, rough=0.5):
    m, n = shader(name, rough)
    if n:
        n.inputs["Base Color"].default_value = lin(SRGB[name])
        m.diffuse_color = lin(SRGB[name])
    return m


def glowing(name, rgb, strength):
    m, n = shader(name, 0.4, 0)
    if n:
        n.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
        n.inputs["Emission Color"].default_value = lin(rgb)
        n.inputs["Emission Strength"].default_value = strength
        m.diffuse_color = lin(rgb)
    return m


def clear(name="clear plastic", rgb=(235, 235, 230), rough=0.25):
    m, n = shader(name, rough, 0)
    if n:
        n.inputs["Base Color"].default_value = lin(rgb)
        n.inputs["Transmission Weight"].default_value = 0.9
        n.inputs["IOR"].default_value = 1.45
        m.diffuse_color = (*lin(rgb)[:3], 0.4)
    return m


def glow_pad(on):
    """Milky pad; when lit, red light spreads from its LED (4.45 mm in front of the switch)."""
    m, n = shader("milk lit" if on else "milk", 0.45)
    if n:
        n.inputs["Base Color"].default_value = lin((170, 90, 84) if on else SRGB["milk"])
        n.inputs["Subsurface Weight"].default_value = 0.3
        m.diffuse_color = lin((255, 120, 110) if on else SRGB["milk"])
        if on:
            t = m.node_tree
            co, d, r = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeMapRange"))
            d.operation = "DISTANCE"
            d.inputs[1].default_value = (0, -4.45, 14.5)
            r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 1.5, 10.0
            r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 1.5, 0.1
            t.links.new(co.outputs["Object"], d.inputs[0])
            t.links.new(d.outputs["Value"], r.inputs["Value"])
            t.links.new(r.outputs["Result"], n.inputs["Emission Strength"])
            n.inputs["Emission Color"].default_value = lin((255, 34, 22))
    return m


# ---- one version ----------------------------------------------------------------
class Version:
    def __init__(self, spec, board, scene_coll):
        self.s, self.b = spec, board
        self.coll = bpy.data.collections.new(spec["name"] + ("" if spec is VERSIONS[0] else " (for later)"))
        scene_coll.children.link(self.coll)
        self.parts = {}

    def keep(self, ob, name, mat, group="rails", printed=True):
        """Name a finished part, give it its colour and its height in the exploded view."""
        ob.name = f"{self.s['name']} {name}"
        ob.data.materials.clear()
        ob.data.materials.append(plastic(mat) if isinstance(mat, str) else mat)
        ob.data.shade_smooth()
        ob.data.set_sharp_from_angle(angle=math.radians(32))
        ob["lift"], ob["printed"] = float(LIFT[group]), printed
        self.parts[name] = ob
        return ob

    def build(self):
        for f in (self.rails, self.cheeks, self.face, self.bed, self.bezel, self.pads, self.keys, self.cross,
                  self.dial, self.lights, self.screws, self.print_names):
            f()
        return self

    # -- base --
    def rails(self):
        c, t = self.coll, math.tan(math.radians(self.s["tilt"]))
        for side, name, ribs, cuts in ((-1, "rail left", rails.RIBS_UONE_LEFT, rails.cuts_uone_left),
                                       (1, "rail right", rails.RIBS_UONE_RIGHT, rails.cuts_uone_right)):
            ob = rails.build_rail(name, side, ribs, cuts(c), c)
            low = lambda y: -(y - Y0) * t                    # desk line below a tilted case  # noqa: E731

            def under(x0, x1, y0, y1, top):
                xs = sorted((side * x0, side * x1))
                return prism_yz("w", [(y0, low(y0)), (y1, low(y1)), (y1, top), (y0, top)], *xs, c)
            if t:
                add(ob, under(50, 54, Y0, Y1, 0.2))
            for y in (-1, 1):
                ys = sorted((y * Y1, y * (Y1 - FOOT)))
                add(ob, under(54 - FOOT, 54, *ys, 7.9))
                p = (side * SCREW[0], y * SCREW[1])
                cut(ob, prism("shank", circle(*p, 1.2, 24), -40, Z_RAIL + 1, c),
                    prism("head", circle(*p, 2.2, 32), -40, 4.0, c))
            self.keep(ob, name, self.s["rail"])

    def cheeks(self):
        c = self.coll
        for side, name in ((-1, "cheek left"), (1, "cheek right")):
            zu, zt = Z_FACE + 0.02, Z_CHEEK
            pts = [(54, Z_RAIL + 0.02), (54, zt - 1.8), (52.2, zt), (47.4, zt), (47.0, zt - 0.4), (47.0, zu),
                   (49.95, zu), (49.95, Z_RAIL + 0.02)]
            ob = rails.prism_xz(name, [(side * x, z) for x, z in (pts if side < 0 else pts[::-1])], Y0, Y1, c)
            for y in (-1, 1):
                p = (side * SCREW[0], y * SCREW[1])
                add(ob, slab("end", (*sorted((side * 46.9, side * 50.5)), *sorted((y * 50.3, y * Y1))), Z_RAIL + 0.02, zu + 0.3, c))
                cut(ob, prism("pilot", circle(*p, 0.85, 20), 11, Z_RAIL + 4.6, c),
                    prism_yz("nose", [(y * 49.4, zt + 1), (y * 49.4, zt), (y * 52, zt - 2.6), (y * 52, zt + 1)],
                             *sorted((side * 46, side * 55)), c))
                add(ob, prism("pin", circle(side * 48.4, y * 34, 1.0, 20), Z_FACE - 1.2, Z_FACE + 0.6, c))
            self.keep(ob, name, self.s["cheek"], "top")

    # -- face plate --
    def face(self):
        b, c, s = self.b, self.coll, self.s
        ob = slab("face", (-49.8, 49.8, Y0, Y1), Z_UNDER, Z_FACE, c)
        add(ob, slab("bar", (-49.8, -46.9, Y0, Y1), Z_RAIL + 0.02, Z_FACE - 0.4, c),
            slab("bar", (46.9, 49.8, Y0, Y1), Z_RAIL + 0.02, Z_FACE - 0.4, c),
            slab("front skirt", (-46.75, 46.75, Y0, -50.3), 8.2, Z_FACE - 0.4, c),
            slab("back skirt", (-46.75, 46.75, 50.3, Y1), 10.0, Z_FACE - 0.4, c))
        self.inside(ob, ((-43.6, -4.5), (-43.6, 27), (-12, 33), (30, 33), (-43.9, -41.5)))
        cut(ob, *self.openings(),
            *[prism("pin", circle(sx * 48.4, sy * 34, 1.15, 20), Z_FACE - 1.4, 20, c) for sx in (-1, 1) for sy in (-1, 1)],
            prism_yz("edge", [(Y0 - 1, Z_FACE + 1), (Y0 - 1, Z_FACE - 2), (Y0 + 1, Z_FACE), (Y0 + 1, Z_FACE + 1)], -60, 60, c),
            prism_yz("edge", [(Y1 + 1, Z_FACE + 1), (Y1 + 1, Z_FACE - 1.6), (Y1 - 0.6, Z_FACE), (Y1 - 0.6, Z_FACE + 1)], -60, 60, c),
            *[slab("corner", (*sorted((sx * 46.75, sx * 60)), *sorted((sy * 50.2, sy * 60))), 5, 20, c) for sx in (-1, 1) for sy in (-1, 1)],
            *[slab("groove", (29.5, 42.7, 31.6 + 1.9 * i, 32.5 + 1.9 * i), Z_FACE - 0.6, 20, c) for i in range(5)])
        self.keep(ob, "face", s["face"], "face")

    def lamps(self):
        """Light holes in the front: one per connector LED, then the one of TRANSPOSE."""
        b = self.b
        return [*b.jack_leds.values(), (b.tr_led[0], b.tr[2][1] + LED_Y + 0.05)]

    def inside(self, ob, posts):
        """What hangs under every front: collars around the light holes, posts on the board, D-pad pins."""
        c, lamps = self.coll, self.lamps()
        for x, y in lamps[:-1]:
            add(ob, slab("collar", (x - 1.75, x + 1.75, y - 1.75, 50.6), 11.3, Z_FACE - 0.4, c))
        x, y = lamps[-1]
        add(ob, slab("collar", (x - 1.7, x + 1.7, y - 1.6, y + 1.05), 11.3, Z_FACE - 0.4, c))
        for p in posts:                      # stand on the board
            add(ob, prism("post", circle(*p, 1.5, 24), STAND, Z_FACE - 0.4, c))
        if self.s["dpad_style"] == "disc":   # two pins through the ears of the round D-pad
            add(ob, *[prism("key", circle(*p, 0.7, 16), Z_CAP + 0.1, Z_FACE - 0.4, c) for p in self.ears()])

    def openings(self):
        """What is cut out of every front: bed and bezel in one, with a 45 deg seat for the bed's flared
        edge, then the caps, the light holes and the encoder."""
        b, c, s = self.b, self.coll, self.s
        x0, x1 = b.panel
        y0, yb = self.bed_front(), self.bezel_back()
        g, d = 0.12, 0.2                     # air around bed and bezel; the seat starts 0.2 mm lower
        side, front = self.FLARE
        back = (yb + g, yb + side + d + g) if s["bezel"] == "window" else (b.bed_top + 0.3,) * 2
        return [
            prism("panel", rrect((x0 - g, x1 + g, y0 - g, yb + g), 1.0), 5, 20, c),
            loft("seat", [(rrect((x0 - side - d - g, x1 + side + d + g, y0 - front - d - g, back[1]), 1.0), Z_UNDER - d),
                          (rrect((x0 - g, x1 + g, y0 - g, back[0]), 1.0), Z_UNDER + side)], c),
            prism("d-pad", plus(b.dpad, DPAD_REACH + 0.4, DPAD_HALF + 0.4, 1.4) if s["dpad_style"] == "cross"
                  else circle(*b.dpad, DPAD_DISC + 0.4, 96), 5, 20, c),
            prism("shift", rrect(grow(self.shift_rect(), GAP), 0.8), 5, 20, c),
            *[prism("tr", rrect(grow(at(k, TR_X, TR_Y), GAP), 0.8), 5, 20, c) for k in b.tr],
            *[prism("lamp", circle(*p, LED_R, 24), 5, 20, c) for p in self.lamps()],
            slab("encoder", at(b.enc, 7.4, (-7.0, 7.0)), 5, Z_FACE - 0.5, c),
            prism("bushing", circle(*b.enc, 3.9), 5, 20, c)]

    def shift_rect(self):
        b = self.b                         # as wide as the three TRANSPOSE caps above it
        return (b.tr[0][0] - TR_X, b.tr[2][0] + TR_X, b.shift[1] + PAD_Y[0], b.shift[1] + PAD_Y[1])

    FLARE = (0.8, 0.4)                       # how far the bed's edge reaches under the face: sides, front

    def bed_front(self):
        return {"pads": -49.8, "pins": -50.0, "slots": -49.3}[self.s["light"]]

    SLOPE, LIP = 0.0, 2.6                    # display frame, upper side: extra slope inside, rim on the face

    def bezel_back(self):
        return self.b.opening[3] + (3.2 if self.s["bezel"] == "window" else PANEL_WALL + self.SLOPE)

    # -- pad bed --
    def bed(self):
        b, c, light = self.b, self.coll, self.s["light"]
        x0, x1 = b.panel
        y0, y1 = self.bed_front(), b.bed_top
        side, front = self.FLARE
        ob = loft("bed", [(rrect((x0 - side, x1 + side, y0 - front, y1), 1.0), Z_UNDER),
                          (rrect((x0, x1, y0, y1), 1.0), Z_UNDER + side), (rrect((x0, x1, y0, y1), 1.0), Z_BED)], c)
        wall = self.s["bezel"] != "window"   # low wall between the display and the first pads
        if wall:
            ox0, ox1, oy0, _ = b.opening
            add(ob, loft("wall", [(rrect((ox0 - w + 0.12, ox1 + w - 0.12, y1 + 0.1, oy0), 0.02), z)
                                  for w, z in ((0, STAND), (0, Z_PCB + 1), (self.draft(Z_WALL), Z_WALL))], c),
                slab("strip", (ox0 + 1, ox1 - 1, y1 - 1, y1 + 0.5), Z_UNDER, Z_WALL, c))
        cols = sorted({round(k[0], 3) for k in b.keys})
        rows = sorted({round(k[1], 3) for k in b.keys}, reverse=True)
        foot, top = STAND, Z_BED - 0.4
        if light == "pads":                # ribs between the rows, under the 1 mm webs
            hx, ys = GLOW_X, GLOW_Y
            ribs = [slab("rib", (x0 + 0.2, x1 - 0.2, y + ys[0] - 1.2, y + ys[0] - 0.6), foot, top, c) for y in rows[:3]]
        else:                              # ribs between the columns
            hx, ys = PAD_X, PAD_Y
            mids = [(p + q) / 2 for p, q in zip(cols, cols[1:])]
            ribs = [slab("rib", (x - 0.4, x + 0.4, -49.0, y1 - 0.4), foot, top, c) for x in mids]
        w = 0.6 if light == "pads" else 1.0
        ribs += [slab("rib", (x0 + 0.1, x0 + 0.1 + w, -49.0, y1 - 0.4), foot, top, c),
                 slab("rib", (x1 - 0.1 - w, x1 - 0.1, -49.0, y1 - 0.4), foot, top, c)]
        add(ob, *ribs)
        if light == "pins":                # a short tube holds each piece of clear filament
            add(ob, *[slab("tube", (k[0] - 1.8, k[0] + 1.8, max(k[1] + LED_Y - 1.6, y0), k[1] + LED_Y + 1.4), 12.4, top, c) for k in b.keys])
        for k in b.keys:
            x, X, y, Y = grow(at(k, hx, ys), GAP)
            first = k[1] > rows[0] - 1       # the first row's holes are open towards the display
            cut(ob, prism("hole", rrect((x, X, y, Y + (0.7 if first and not wall else 0)), 1.0), 9, 20, c))
            if first and wall:
                cut(ob, slab("open", (x, X, Y - 2, Y + 0.7), Z_WALL, 20, c))
            if light == "pins":
                cut(ob, prism("lamp", circle(k[0], k[1] + LED_Y, LED_R, 24), 9, 20, c))
            elif light == "slots":
                cut(ob, prism("slot", rrect(self.slot(k, 0.1), 0.3, 3), 9, 20, c))
        if light == "slots":               # room for the four clear light bars
            cut(ob, *[slab("bar", (x0 - 2, x1 + 2, y - 5.3, y - 3.7), 9, 12.7, c) for y in rows])
        self.keep(ob, "bed", self.s["bed"], "bed")

    def draft(self, z=None):
        """How much wider than the display opening the well is at height z (its slope starts at z 10.6)."""
        zt, d = {"frame": (Z_FACE + 2.0, 0.25), "bevel": (Z_FACE + 2.0, 0.8), "window": (Z_FACE - 0.9, 0.0)}[self.s["bezel"]]
        return (zt, d) if z is None else d * (z - Z_PCB - 1) / (zt - Z_PCB - 1)

    @staticmethod
    def slot(k, g=0.0):
        return (k[0] - 1.5 - g, k[0] + 1.5 + g, k[1] - 4.95 - g, k[1] - 4.05 + g)

    # -- display frame --
    def bezel(self):
        b, c, style = self.b, self.coll, self.s["bezel"]
        ox0, ox1, oy0, oy1 = b.opening
        x0, x1 = b.panel
        yb, z0 = self.bezel_back(), STAND
        strip = b.bed_top + 0.1              # low strip between the display and the first pads
        zt, d = self.draft()
        ob = prism("bezel", rrect((x0, x1, strip, yb), 0.6), z0, (Z_FACE + 0.4) if style != "window" else zt, c)
        if style != "window":                # the part above the face lies on it
            lip = (x0 - 1.1, x1 + 1.1, strip - 0.0, yb + self.LIP)
            e = 0.35 if style == "frame" else 1.3
            add(ob, loft("lip", [(rrect(lip, 1.0), Z_FACE + 0.02), (rrect(lip, 1.0), zt - e),
                                 (rrect((lip[0] + e * .8, lip[1] - e * .8, lip[2], lip[3] - e), 1.0), zt)], c))
        cut(ob, loft("well", [(rrect((ox0, ox1, oy0, oy1), 0.6), 5), (rrect((ox0, ox1, oy0, oy1), 0.6), Z_PCB + 1),
                              (rrect((ox0 - d, ox1 + d, oy0 - 0.01, oy1 + 2 * d + self.SLOPE), 0.6), zt + 0.01),
                              (rrect((ox0 - d, ox1 + d, oy0 - 0.01, oy1 + 2 * d + self.SLOPE), 0.6), 25)], c))
        if style != "window":                # a U: the bed's low wall closes the front side
            ramp = zt - Z_FACE - 0.3         # the two legs end in a 45 deg ramp
            cut(ob, loft("front", [(rrect((ox0 - w, ox1 + w, strip - 3, oy0 + 1), 0.02), z) for w, z in ((0, 5), (0, Z_PCB + 1), (d, zt), (d, 25))], c),
                prism_yz("ramp", [(strip - 1, zt - ramp - 1), (strip + ramp + 1, zt + 1), (strip - 1, zt + 1)], -60, 60, c))
        side = self.FLARE[0]
        if style == "window":                # comes from below like the bed, the flared foot holds it
            add(ob, *[loft("foot", [(rrect((x0 - side * k, x1 + side * k, strip + 1, yb + side * k), 1.0), z) for k, z in ((1, Z_UNDER), (0.1, zt - 0.02))], c)])
            cut(ob, loft("well", [(rrect((ox0, ox1, oy0, oy1 + g), 0.6), z) for g, z in
                                  ((0, 5), (0, Z_PCB + 1), (min(self.SLOPE, 2.2), zt + 0.01), (min(self.SLOPE, 2.2), 25))], c))
        else:                                # comes from above, four small bumps snap under the face
            for x, q in ((x0, -1), (x1, 1)):
                for y in (4, 17):
                    pts = [(x - 0.3 * q, 11.6), (x + 0.02 * q, 11.6), (x + 0.32 * q, 12.9), (x + 0.32 * q, 13.3), (x, Z_UNDER - 0.1), (x - 0.3 * q, Z_UNDER - 0.1)]
                    add(ob, rails.prism_xz("bump", pts if q < 0 else pts[::-1], y - 4, y + 4, c))
        self.keep(ob, "bezel", self.s["bed"], "top" if style != "window" else "bed")
        if style == "frame":                 # dark well, face-coloured frame
            two_tone(ob, Z_FACE + 0.2, self.s["face"])
        if style == "window":
            pane = grow((x0, x1, strip, yb), -0.15)
            w = loft("window", [(rrect(pane, 1.0), zt + 0.02), (rrect(pane, 1.0), zt + 1.2), (rrect(grow(pane, -0.3), 0.8), zt + 1.5)], c)
            self.keep(w, "window (smoked acrylic 1.5 mm)", clear("smoked acrylic", (196, 198, 206), 0.02), "top", printed=False)
        # what the display shows
        scr = slab("screen", b.lit, 7.555, 7.56, c)
        uv = scr.data.uv_layers.new(name="uv")
        for loop in scr.data.loops:
            v = scr.data.vertices[loop.vertex_index].co
            uv.data[loop.index].uv = ((v.x - b.lit[0]) / (b.lit[1] - b.lit[0]), (v.y - b.lit[2]) / (b.lit[3] - b.lit[2]))
        self.keep(scr, "display picture", oled(), "board", printed=False)

    # -- caps --
    def pads(self):
        c, style = self.coll, self.s["pad_style"]
        hx, ys = (GLOW_X, GLOW_Y) if style == "glow" else (PAD_X, PAD_Y)
        r, e, n = {"crisp": (0.7, 0.45, 1), "soft": (1.6, 0.9, 5), "glow": (1.5, 0.7, 4)}[style]
        first = None
        for i, k in enumerate(self.b.keys, 1):
            if first is None:                # one mesh for all, drawn around its own switch
                fl = 0.8 if style == "glow" else 1.0     # as deep as the gap to the neighbour or rib allows
                first = cap("pad", (0, 0), at((0, 0), hx, ys), r, Z_PAD, c, e, n, (fl, fl, 0, 0))
                if style == "glow":          # light chamber over the LED
                    cut(first, slab("chamber", (-4.8, 4.8, ys[0] + 0.9, -2.2), 5, Z_PAD - 1.4, c))
                ob = first
            else:
                ob = bpy.data.objects.new("pad", first.data)
                c.objects.link(ob)
            mat = self.s["pad"] if style != "glow" else glow_pad(i in LIT)
            if style == "glow" and i > 1:
                ob.data = first.data.copy()
            self.keep(ob, f"pad {i:02d}", mat, "caps")
            ob.location = (k[0], k[1], 0)

    def keys(self):
        b, c = self.b, self.coll
        r, e, n = {"crisp": (0.6, 0.4, 1), "soft": (1.2, 0.8, 5), "glow": (0.8, 0.5, 3)}[self.s["pad_style"]]
        for i, k in enumerate(b.tr, 1):
            self.keep(cap("tr", k, at(k, TR_X, TR_Y), r, Z_KEY, c, e, n, (0.65, 0.65, 0.45, 1.2)), f"TRANSPOSE_{i}", self.s["key"], "caps")
        ob = cap("shift", b.shift, self.shift_rect(), r, Z_KEY, c, e, n, (1.2, 1.2, 1.2, 0))
        self.keep(ob, "SHIFT", self.s["shift"], "caps")

    def ears(self):
        return [(self.b.dpad[0] + sx * 8.9, self.b.dpad[1] + 8.9) for sx in (-1, 1)]

    def cross(self):
        """One cross for the four direction switches. It rests on their stems; a pivot pin in the
        middle, 0.15 mm above the board, stops it from going down flat, so it can only tilt."""
        b, c = self.b, self.coll
        x, y = b.dpad
        zt, e = 18.0, 0.7
        if self.s["dpad_style"] == "cross":
            ob = loft("d-pad", [(plus(b.dpad, DPAD_REACH, DPAD_HALF, 1.2), Z_CAP), (plus(b.dpad, DPAD_REACH, DPAD_HALF, 1.2), zt - e),
                                (plus(b.dpad, DPAD_REACH - e, DPAD_HALF - e, 0.6), zt)], c)
            add(ob, prism("disc", circle(x, y, 9.4, 72), Z_CAP, Z_CAP + 0.65, c))
        else:                                # round pad with a raised cross; two ears keep it from turning
            r = DPAD_DISC
            ob = loft("d-pad", [(circle(x, y, r, 96), Z_CAP), (circle(x, y, r, 96), zt - 1.6), (circle(x, y, r - 0.5, 96), zt - 1.1)], c)
            add(ob, prism("flange", circle(x, y, r + 1.1, 96), Z_CAP, Z_CAP + 0.65, c),
                loft("raised", [(plus(b.dpad, r - 1.0, 3.5, 1.0), zt - 2), (plus(b.dpad, r - 1.0, 3.5, 1.0), zt - 0.4), (plus(b.dpad, r - 1.4, 3.1, 0.6), zt)], c),
                *[prism("ear", circle(*p, 1.9, 24), Z_CAP, Z_CAP + 0.65, c) for p in self.ears()])
            cut(ob, *[prism("ear hole", circle(*p, 1.1, 24), 5, 14, c) for p in self.ears()])
        pin = lathe("pivot", b.dpad, [(0, Z_PCB + 0.15), (0.9, Z_PCB + 0.25), (1.6, Z_PCB + 0.7), (2.0, Z_PCB + 1.4), (2.0, 15.2), (0, 15.2)], c, 32)
        cut(ob, prism("pivot hole", circle(x, y, 2.05, 32), 5, 15.22, c))
        self.keep(pin, "D-pad pivot", self.s["dpad"], "caps")
        depth = 1.3                          # thumb dish
        big = (DPAD_REACH ** 2 + depth ** 2) / (2 * depth)
        prof = [(big * math.sin(math.radians(a)), zt - depth + big * (1 - math.cos(math.radians(a)))) for a in range(0, 19)]
        cut(ob, lathe("dish", b.dpad, [(0, zt - depth)] + prof[1:] + [(prof[-1][0], 25), (0, 25)], c, 96))
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):     # arrows, 0.5 mm deep
            q, r1, r0 = (1.5, 9.0, 6.7) if self.s["dpad_style"] == "cross" else (1.3, 8.4, 6.4)
            tri = [(r1, 0), (r0, q), (r0, -q)]
            pts = [(x + dx * u - dy * w, y + dy * u + dx * w) for u, w in tri]
            cut(ob, prism("arrow", pts, zt - 1.15, 25, c))
        self.keep(ob, "D-pad", self.s["dpad"], "caps")
        if self.s["dpad_style"] == "disc":
            two_tone(ob, zt - 1.05, self.s["key"])

    # -- encoder dial --
    def dial(self):
        b, c, style = self.b, self.coll, self.s["dial_style"]
        zb = Z_FACE + 0.5                    # lower rim: just above the face, hides the encoder's body
        tip = 25.6                           # shaft end after cutting 4 mm off (uncut: 29.59)
        zt = tip + 1.4
        if style == "cone":                  # small cone
            prof = [(0, 19.8), (6.6, 19.8), (6.6, zb), (8.0, zb), (8.0, zb + 1.0), (7.1, zt - 1.2), (6.8, zt - 0.5), (6.3, zt - 0.1), (5.8, zt), (0, zt)]
        elif style == "jog":                 # big and low, spins with one finger
            prof = [(0, 19.8), (9.2, 19.8), (9.2, zb), (11, zb), (11, zt - 1.3), (10.7, zt - 0.6), (10.2, zt - 0.15), (9.6, zt), (0, zt)]
        else:                                # knurled, in between
            prof = [(0, 19.8), (7.2, 19.8), (7.2, zb), (9.2, zb), (9.2, zb + 0.8), (9.0, zb + 0.9), (9.0, zt - 1.0), (8.5, zt - 0.35), (8.0, zt), (0, zt)]
        teeth = 40 if style == "knurl" else 0
        ob = lathe("dial", b.enc, prof, c, 240 if teeth else 128, (lambda a: 0.2 * (1 - math.cos(teeth * a))) if teeth else None)
        d = [p for p in arc(*b.enc, 3.08, -29, 209, 40)]       # the shaft's flat faces the front
        cut(ob, prism("shaft", d, 15, tip + 0.1, c))
        if style == "jog":                   # finger dimple
            a = math.radians(125)
            r, depth, br = 6.3, 1.5, 6.5
            cut(ob, ball("dimple", (b.enc[0] + r * math.cos(a), b.enc[1] + r * math.sin(a)), zt - depth + br, br, c))
        self.keep(ob, "dial", self.s["dial"], "top")
        self.tip = tip

    # -- light guides, screws --
    Z_LAMP = Z_FACE + 0.1                    # where the connector light guides end

    def lights(self):
        b, c, light = self.b, self.coll, self.s["light"]
        on, off = glowing("LED red", (255, 24, 14), 2.2), clear()
        pins = [(p, d in LIT_JACKS, d) for d, p in b.jack_leds.items()]
        pins.append(((b.tr_led[0], b.tr[2][1] + LED_Y + 0.05), False, "D45"))
        z_top = {p[2]: self.Z_LAMP if p[2] in b.jack_leds else Z_FACE + 0.1 for p in pins}
        if light == "pins":
            pins += [((k[0], k[1] + LED_Y), i in LIT, f"step {i:02d}") for i, k in enumerate(b.keys, 1)]
        for p, lit, name in pins:
            zt = z_top.get(name, Z_BED + 0.1)
            ob = lathe("pin", p, [(0, 11), (0.875, 11), (0.875, zt), (0.7, zt + 0.25), (0.4, zt + 0.4), (0, zt + 0.45)], c, 24)
            self.keep(ob, f"light pin {name}", on if lit else off, "lights" if "step" in name else "face", printed=False)
        if light == "slots":                 # one clear bar per row with a window for each step
            for r in range(4):
                ks = b.keys[4 * r:4 * r + 4]
                ob = slab("bar", (ks[0][0] - 3, ks[3][0] + 3, ks[0][1] - 5.0, ks[0][1] - 4.0), 11.1, 12.5, c)
                add(ob, *[prism("w", rrect(self.slot(k), 0.25, 3), 12.0, Z_BED + 0.1, c) for k in ks])
                self.keep(ob, f"light bar {r + 1}", off, "lights")
                for i, k in enumerate(ks, 4 * r + 1):
                    if i in LIT:
                        w = prism("glow", rrect(self.slot(k, -0.05), 0.25, 3), Z_BED - 0.5, Z_BED + 0.12, c)
                        self.keep(w, f"lit step {i:02d}", on, "lights", printed=False)

    def screws(self):
        c = self.coll
        steel, n = shader("steel", 0.3, 0)
        if n:
            n.inputs["Base Color"].default_value, n.inputs["Metallic"].default_value = (0.55, 0.55, 0.57, 1), 1.0
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)), 1):
            p = (sx * SCREW[0], sy * SCREW[1])
            ob = add(prism("screw", circle(*p, 0.98, 20), 3.5, 16.0, c), prism("head", circle(*p, 1.9, 32), 2.0, 4.0, c))
            cut(ob, prism("hex", circle(*p, 0.85, 6), 1, 3.0, c))
            self.keep(ob, f"screw M2x12 {i}", steel, "screws", printed=False)

    # -- names and logo --
    def print_names(self):
        b, c, s = self.b, self.coll, self.s
        z = Z_FACE + 0.02
        words = {"J9": ("MIDI", "OUT"), "J8": ("MIDI", "IN"), "J10": ("CLOCK", "IN"), "J11": ("GATE", "1 / 2"),
                 "J6": ("AUDIO", "L / R"), "J15": ("USB", "HOST"), "J5": ("USB", "POWER")}
        for j, lines in words.items():
            for i, t in enumerate(lines):
                self.text(f"name {j} {t}", t, b.jacks[j], 45.3 - 2.5 * i, 1.65, z, s["ink"])
        # the USB HOST LED sits over the audio jack: a line leads to its name
        x0, y0 = b.jack_leds["D44"]
        ob = slab("line", (x0 + 1.7, b.jacks["J15"], y0 - 0.15, y0 + 0.15), z, z + 0.02, c)
        add(ob, slab("line", (b.jacks["J15"] - 0.3, b.jacks["J15"], y0 - 1.2, y0 + 0.1), z, z + 0.02, c))
        self.keep(ob, "line USB HOST", s["ink"], "face", printed=False)
        self.text("name SHIFT", "SHIFT", b.shift[0], b.shift[1] + 0.05, 1.7, Z_KEY + 0.02, "white ink", "caps")
        self.text("name TRANSPOSE", "TRANSPOSE", b.tr[0][0] + 4.6, b.tr[0][1] - 5.35, 1.35, z, s["ink"])
        self.logo(z)

    def text(self, name, body, x, y, h, z, ink, group="face", align="CENTER"):
        cu = bpy.data.curves.new(name, "FONT")
        cu.body, cu.align_x, cu.extrude = body, align, 0.01
        cu.font = font()
        cu.size = h / 0.69                   # cap height -> font size
        ob = bpy.data.objects.new(name, cu)
        self.coll.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(Matrix.Translation((x, y, z + 0.01)))
        bpy.data.objects.remove(ob, do_unlink=True)
        ob = bpy.data.objects.new(name, me)
        self.coll.objects.link(ob)
        return self.keep(ob, name, ink, group, printed=False)

    def logo(self, z, x=-44.0, y=31.4):
        """uONE in outline letters."""
        c, h, w, t = self.coll, 7.6, 1.9, 0.38

        def strokes(q, grow_by):             # letters as boxes; grow_by < 0 gives the inner outline
            hw = w / 2 + grow_by

            def bar(x0, y0, x1, y1):
                return slab("s", (min(x0, x1) - hw, max(x0, x1) + hw, min(y0, y1) - hw, max(y0, y1) + hw), z, z + q, c)
            a, H, u = w / 2, h - w, 5.6
            out, X = [], x + a
            out += [bar(X, y + a, X, y + a + H * 0.68), bar(X, y + a, X + u, y + a), bar(X + u, y + a, X + u, y + a + H * 0.68)]
            X += u + w + 1.5
            v = 7.4
            out += [bar(X, y + a, X, y + a + H), bar(X, y + a, X + v, y + a), bar(X + v, y + a, X + v, y + a + H), bar(X, y + a + H, X + v, y + a + H)]
            X += v + w + 1.5
            out += [bar(X, y + a, X, y + a + H), bar(X + v, y + a, X + v, y + a + H)]
            k = 1.25 * w + 2.2 * grow_by
            top, bot = y + a + H + hw, y + a - hw
            out.append(prism("s", [(X - hw + k, top), (X - hw, top), (X + v + hw - k, bot), (X + v + hw, bot)], z, z + q, c))
            X += v + w + 1.5
            out += [bar(X, y + a, X, y + a + H)] + [bar(X, y + a + H * q2, X + 5.6 - (0.8 if q2 == .5 else 0), y + a + H * q2) for q2 in (0, .5, 1)]
            first, *rest = out
            return add(first, *rest)
        ob = strokes(0.02, 0.0)
        inner = strokes(0.02, -t)
        inner.scale.z, inner.location.z = 5, -z * 4 - 0.05
        bpy.context.view_layer.update()
        inner.data.transform(inner.matrix_world)
        inner.matrix_world = Matrix()
        cut(ob, inner)
        self.keep(ob, "logo uONE", self.s["logo"], "face", printed=False)
        if self.s["bar"]:                    # grey and red line
            for n, x0, x1, ink in (("grey", x, x + 18.6, "mid grey"), ("red", x + 18.6, x + 39.4, "red")):
                self.keep(slab("bar", (x0, x1, y - 2.1, y - 1.2), z, z + 0.02, c), f"logo bar {n}", ink, "face", printed=False)
        else:
            self.text("logo uMODULAR", "uMODULAR BRAIN", x + 0.1, y - 2.9, 1.65, z, self.s["logo"], align="LEFT")


# ---- text and screen -----------------------------------------------------------
def font():
    for path in ("/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(path):
            return bpy.data.fonts.load(path, check_existing=True)
    return bpy.data.fonts.load("<builtin>", check_existing=True)


GLYPHS = {"A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "I": "00417F4100",
          "K": "7F08142241", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906", "R": "7F09192946",
          "S": "4649494931", "T": "01017F0101", "u": "3C4040207C", "0": "3E5149453E", "1": "00427F4000", "2": "4261514946",
          "+": "08083E0808", " ": "0000000000", ">": "0041221408"}


def oled():
    """A 128 x 64 step sequencer page, one texture pixel per display pixel."""
    m = bpy.data.materials.get("display picture")
    if m:
        return m
    px = np.zeros((64, 128), bool)

    def write(x, y, s, k=1):
        for ch in s:
            for i in range(5):
                col = int(GLYPHS[ch][2 * i:2 * i + 2], 16)
                for j in range(8):
                    if col >> j & 1:
                        px[y + k * j:y + k * (j + 1), x + k * i:x + k * (i + 1)] ^= True
            x += 6 * k
    px[0:11] = True
    write(3, 2, "uONE")
    write(86, 2, "120 BPM")
    write(4, 16, "TRACK 1", 1)
    write(4, 27, "KICK", 2)
    write(74, 16, "STEP 11")
    px[26:42, 74:122] = [[abs(r - 8) < 7.5 * abs(math.sin(c / 2.1)) * math.exp(-c / 17) + 0.6 for c in range(48)] for r in range(16)]
    for i in range(16):
        x = 1 + 8 * i
        px[49:62, x:x + 6] = True
        if i + 1 not in LIT:
            px[50:61, x + 1:x + 5] = False
        if i == 10:
            px[46:48, x:x + 6] = True
    img = bpy.data.images.new("oled", 128, 64)
    rgba = np.ones((64, 128, 4), np.float32)
    rgba[..., :3] = np.where(px[::-1, :, None], (0.72, 0.9, 1.0), (0.0, 0.0, 0.002))
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    m, n = shader("display picture", 0.15, 0)
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image, t.interpolation = img, "Closest"
    n.inputs["Base Color"].default_value = (0.004, 0.004, 0.006, 1)
    m.node_tree.links.new(t.outputs["Color"], n.inputs["Emission Color"])
    n.inputs["Emission Strength"].default_value = 1.6
    return m


# ---- checks --------------------------------------------------------------------
def tree(obs, move=None, top=99):
    """One BVH over several objects, in board coordinates; only the faces below top."""
    v, f = [], []
    for o in obs:
        mw = move @ o.matrix_basis if move else o.matrix_basis
        k = len(v)
        v += [mw @ p.co for p in o.data.vertices]
        o.data.calc_loop_triangles()
        f += [tuple(k + i for i in t.vertices) for t in o.data.loop_triangles if all(v[k + i].z < top for i in t.vertices)]
    return BVHTree.FromPolygons(v, f)


def tipped(o, stem):
    """A cap pressed at one of its edges: the far side of its flange lifts to the plate, and the tipped
    cap pushes the stem down at the near side of the stem's rim."""
    v = [o.matrix_basis @ p.co for p in o.data.vertices if p.co.z < Z_CAP + FLANGE + 0.01]
    for i, ax, sign, names in ((0, "Y", 1, ("left", "right")), (1, "X", -1, ("front", "back"))):
        lo, hi = min(p[i] for p in v), max(p[i] for p in v)
        for far, s, name in ((hi, -1, names[0]), (lo, 1, names[1])):
            c = Vector((0, 0, 0))
            c[i] = far
            a = (PLAY - 0.02 + TRAVEL) / (abs(stem[i] - far) + R_STEM)
            yield f"pressed at the {name}", (Matrix.Translation(c + Vector((0, 0, Z_UNDER - 0.02))) @ Matrix.Rotation(sign * s * a, 4, ax)
                                             @ Matrix.Translation(-c - Vector((0, 0, Z_CAP + FLANGE))))


def check(version, board_coll):
    """Closed meshes, no part inside another, room for every cap when it is pressed."""
    P, bad = version.parts, []
    for name, o in P.items():
        if not o["printed"]:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if any(not e.is_manifold for e in bm.edges) or bm.calc_volume() <= 0:
            bad.append(f"{name}: not a closed mesh")
        bm.free()
    parts = [o for o in board_coll.objects if not o.name.startswith("board layer")]
    ref = {o.name: tree([o]) for o in parts}
    body = {o.name: tree([o], top=Z_STEM - 0.4) for o in parts if o.name.startswith("SW")}   # switches without their stems
    pcb = tree([o for o in board_coll.objects if o.name.startswith("board layer")])
    caps = ("pad", "TRANSPOSE", "SHIFT", "D-pad", "dial")
    fixed = {n: tree([o]) for n, o in P.items() if o["printed"] and not n.startswith(caps)
             or n.startswith(("window", "light", "screw"))}
    moving = {n: o for n, o in P.items() if o["printed"] and n not in fixed}
    for n, t in fixed.items():
        bad += [f"{n} touches {r}" for r, q in ref.items() if t.overlap(q)]
        if not n.startswith("rail") and t.overlap(pcb):
            bad.append(f"{n} touches the board")
        bad += [f"{n} touches {m}" for m, q in fixed.items() if m > n and t.overlap(q) and not n.startswith(("light", "screw")) and not m.startswith(("light", "screw"))]
    # caps: at rest, pressed 0.25 mm, and pressed at each edge
    x, y = version.b.dpad
    tilt = math.atan(TRAVEL / (version.b.right[0] - x))
    turn = lambda ax, s: (Matrix.Translation((x, y, Z_PCB)) @ Matrix.Rotation(s * tilt, 4, ax) @ Matrix.Translation((-x, -y, -Z_PCB)))  # noqa: E731
    stems = {f"pad {i:02d}": k for i, k in enumerate(version.b.keys, 1)}
    stems.update({f"TRANSPOSE_{i}": k for i, k in enumerate(version.b.tr, 1)}, SHIFT=version.b.shift)
    for n, o in moving.items():
        poses = {"at rest": Matrix(), "pressed": Matrix.Translation((0, 0, -TRAVEL))}
        if n in stems:
            poses.update(tipped(o, stems[n]))
        if n.startswith("D-pad"):
            poses = {"at rest": Matrix(), "up": turn("X", -1), "down": turn("X", 1), "right": turn("Y", 1), "left": turn("Y", -1)}
        if n == "dial":
            poses = {"at rest": Matrix()}
        for pose, mv in poses.items():
            t = tree([o], mv)
            bad += [f"{n} {pose}: touches {m}" for m, q in fixed.items() if t.overlap(q)]
            bad += [f"{n} {pose}: touches {r}" for r, q in ref.items()
                    if r != "ENC1" and t.overlap(body[r] if r in body and pose != "at rest" else q)]
            if t.overlap(pcb):
                bad.append(f"{n} {pose}: touches the board")
    names = list(moving)
    trees = {n: tree([moving[n]]) for n in names}
    bad += [f"{a} touches {b}" for i, a in enumerate(names) for b in names[i + 1:] if trees[a].overlap(trees[b])]
    vol = sum(volume(o) for o in P.values() if o["printed"])
    print(f"{version.s['name']}: {sum(bool(o['printed']) for o in P.values())} printed parts, "
          f"{vol / 1000:.0f} cm3 = {vol / 1000 * 1.24:.0f} g of PLA if solid; problems: {bad or 'none'}")


def export(version, build="top"):
    """One STL per printed part, turned the way it is printed: no part needs support."""
    folder = os.path.join(OUT_DIR, f"{version.s['file']}_{build}")
    os.makedirs(folder, exist_ok=True)
    shapes = {}                              # pads, TRANSPOSE caps and light bars: one file for all copies
    for name, o in version.parts.items():
        if o["printed"]:
            shapes.setdefault(re.sub(r"[ _]\d+$", "", name), []).append(o)
    for name, copies in shapes.items():
        if name.startswith("rail"):          # on its outer face
            turn = Matrix.Rotation(math.radians(-90 if "left" in name else 90), 4, "Y")
        elif name in ("pad", "TRANSPOSE", "SHIFT", "D-pad", "light bar") or name.startswith("bar"):
            turn = Matrix()                  # the flange lies on the print bed: its thickness sets the key's play
        else:                                # upside down
            turn = Matrix.Rotation(math.pi, 4, "X")
        me = copies[0].data.copy()
        me.transform(turn)
        lo, hi = (Vector([f(v.co[i] for v in me.vertices) for i in range(3)]) for f in (min, max))
        me.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
        ob = bpy.data.objects.new("print", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        file = name.lower().replace(" ", "_") + (f"_x{len(copies)}" if len(copies) > 1 else "") + ".stl"
        bpy.ops.wm.stl_export(filepath=os.path.join(folder, file), export_selected_objects=True, ascii_format=False,
                              apply_modifiers=True, global_scale=1.0, use_scene_unit=False)
        bpy.data.objects.remove(ob, do_unlink=True)
    print(f"{version.s['name']}: {len(shapes)} print files in {os.path.basename(folder)}/")


def volume(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    v = bm.calc_volume()
    bm.free()
    return v


def sight(version):
    """What a player sees: rows of the display hidden by the top, and step lights in view."""
    b, tilt = version.b, math.radians(version.s["tilt"])
    solid = tree([o for n, o in version.parts.items() if o["printed"] and not n.startswith("light bar")])
    out = []
    for elev in (45, 55, 65):
        e = math.radians(elev)
        # eye 450 mm from the middle of the case, straight in front; turn it into the tilted case's frame
        d = Vector((0, -math.cos(e), math.sin(e)))
        d.rotate(Matrix.Rotation(-tilt, 3, "X"))
        eye = Vector((0, 0, Z_FACE)) + 450 * d

        def seen(p):
            r = eye - p
            return solid.ray_cast(p, r.normalized(), r.length)[0] is None
        rows = 0
        for i in range(64):                  # from the bottom row upwards
            y = b.lit[2] + (i + 0.5) * (b.lit[3] - b.lit[2]) / 64
            xs = [b.lit[0] + (j + 0.5) * (b.lit[1] - b.lit[0]) / 32 for j in range(32)]
            rows += sum(not seen(Vector((x, y, 7.57))) for x in xs) > 16
        lamp = {"pins": (LED_Y, 0.6), "slots": (-4.5, 0.35), "pads": None}[version.s["light"]]
        lights = 1.0
        if lamp:
            pts = [Vector((k[0], k[1] + lamp[0] + q, Z_BED + 0.35)) for k in b.keys for q in (-lamp[1], 0, lamp[1])]
            lights = sum(map(seen, pts)) / len(pts)
        x, y = b.dpad
        arm = [Vector((x + q, y - r, 18.1)) for q in (-3, -1, 1, 3) for r in (5, 6.5, 8, 9.5)]
        down = sum(map(seen, arm)) / len(arm)
        out.append(f"{elev} deg: {rows} of 64 display rows hidden, step lights {lights:.0%} and D-pad DOWN {down:.0%} in view")
    print(f"{version.s['name']} seen from " + "; ".join(out))


# ---- scene ---------------------------------------------------------------------
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system, sc.unit_settings.scale_length, sc.unit_settings.length_unit = "METRIC", 0.001, "MILLIMETERS"
    return sc


def save(name):
    if "--no-save" not in ARGS:
        bpy.data.orphans_purge(do_recursive=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, name), compress=True)
        print(f"saved {name}")


def main():
    sc = new_scene()
    board_c, rack_c = bpy.data.collections.new("uone board (not printed)"), bpy.data.collections.new("rack")
    for c in (board_c, rack_c):
        sc.collection.children.link(c)
    uone_board.load(os.path.join(OUT_DIR, "..", "uone.kicad_pcb"), rails.H_UNDER, board_c, rack_c)
    for o in list(rack_c.objects):           # the top is for the desktop build
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(rack_c)
    board = Board(board_c)
    pick = opt("--only", ",".join(s["file"] for s in VERSIONS)).split(",")
    versions = [Version(s, board, sc.collection).build() for s in VERSIONS if s["file"] in pick]
    if "--no-check" not in ARGS:
        for i in versions:
            check(i, board_c)
            sight(i)

    for v in versions:
        if v.s["file"] == opt("--stl", VERSIONS[0]["file"]) and "--no-save" not in ARGS:
            export(v)

    # one copy of the board per version; the encoder apart, because two dials need a shorter shaft
    enc = board_c.objects["ENC1"]
    sc.collection.children.unlink(board_c)
    board_c.objects.unlink(enc)
    for i in versions:
        place(i, board_c, enc)
    bpy.data.objects.remove(enc, do_unlink=True)
    pictures(sc, versions)
    save("uone_top.blend")


def place(version, board_c, enc):
    """Hang a version on one empty: moves, tilts and explodes ("explode" slider, 0..1) as a unit."""
    n, coll = version.s["name"], version.coll
    version.board_coll = board_c
    hub = bpy.data.objects.new(f"{n} MOVE / EXPLODE", None)
    hub.empty_display_size = 20
    hub["explode"] = 0.0
    hub.id_properties_ui("explode").update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0, description="0 = closed, 1 = exploded view")
    coll.objects.link(hub)
    copy = bpy.data.objects.new(f"{n} uone board", None)
    copy.instance_type, copy.instance_collection = "COLLECTION", board_c
    copy["lift"] = float(LIFT["board"])
    coll.objects.link(copy)
    e = enc.copy()
    e.data = enc.data.copy()
    e.name, e["lift"] = f"{n} ENC1", float(LIFT["board"])
    coll.objects.link(e)
    if version.tip < 29:
        bm = bmesh.new()
        bm.from_mesh(e.data)
        r = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, version.tip), plane_no=(0, 0, 1), clear_outer=True)
        bmesh.ops.edgeloop_fill(bm, edges=[g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)])
        bm.to_mesh(e.data)
        bm.free()
    for o in coll.objects:
        if o is hub:
            continue
        o.parent = hub
        d = o.driver_add("delta_location", 2).driver
        d.type = "SCRIPTED"
        v = d.variables.new()
        v.name = "e"
        v.targets[0].id, v.targets[0].data_path = hub, '["explode"]'
        d.expression = f"e * {o['lift']:.1f}"
    t = math.radians(version.s["tilt"])         # turn around the front bottom edge
    hub.matrix_world = Matrix.Translation((version.s["dx"], Y0, 0)) @ Matrix.Rotation(t, 4, "X") @ Matrix.Translation((0, -Y0, 0))
    version.hub = hub


class Studio:
    """Desk, lamps and camera. Every picture goes through shot()."""

    def __init__(self, sc, versions, prefix, floor=-0.02):
        self.sc, self.versions, self.prefix = sc, versions, prefix
        self.coll = prev = bpy.data.collections.new("preview")
        sc.collection.children.link(prev)
        desk = rails.box("desk", -3000, 3000, -3000, 3000, floor - 2, floor, prev)
        desk.data.materials.append(plastic("desk", 0.7))
        self.cam = cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
        prev.objects.link(cam)
        cam.data.clip_start, cam.data.clip_end = 1, 9000
        sc.camera = cam
        self.lamps, self.turn = [], 0        # turn: lamps go around with the camera, in degrees
        for n, loc, size, power in (("key", (-230, 160, 330), 240, 1.05e6), ("fill", (260, -120, 260), 260, 3.6e5),
                                    ("front", (-60, -380, 240), 240, 2.4e5)):
            li = bpy.data.objects.new(n, bpy.data.lights.new(n, "AREA"))
            li.data.size, li.data.energy = size, power
            prev.objects.link(li)
            self.lamps.append((li, Vector(loc)))
        sc.world = bpy.data.worlds.new("world")
        if sc.world.node_tree is None:
            sc.world.use_nodes = True
        self.sky = next(x for x in sc.world.node_tree.nodes if x.type == "BACKGROUND").inputs
        self.sky["Color"].default_value, self.sky["Strength"].default_value = (0.62, 0.66, 0.72, 1), 0.35
        sc.view_settings.view_transform = "Khronos PBR Neutral"     # keeps the plastic colours true
        sc.view_settings.exposure = 0.25
        sc.render.engine = "CYCLES"
        sc.cycles.samples, sc.cycles.use_denoising = int(opt("--samples", 24)), True
        sc.cycles.use_adaptive_sampling = True
        sc.render.use_persistent_data = True

    def aim(self, target, direction, dist, lens, size, ortho=None):
        cam, r = self.cam, self.sc.render
        target, d = Vector(target), Vector(direction).normalized()
        cam.location = target + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.type = "ORTHO" if ortho else "PERSP"
        cam.data.lens = lens
        if ortho:
            cam.data.ortho_scale = ortho
            if d.z > 0.999:
                cam.rotation_euler = (0, 0, 0)
        for li, loc in self.lamps:
            li.location = Matrix.Rotation(math.radians(self.turn), 3, "Z") @ loc + Vector((target.x, 0, 0))
            li.rotation_euler = (Vector((target.x, 0, 10)) - li.location).to_track_quat("-Z", "Y").to_euler()
        k = float(opt("--scale", 1))
        r.resolution_x, r.resolution_y = int(size[0] * k), int(size[1] * k)

    def shot(self, name, *view, only=None, ortho=None):
        """One picture. view: target, direction, distance, lens, size. only: file name of the version in it."""
        self.aim(*view, ortho=ortho)
        for i in self.versions:
            i.coll.hide_render = only is not None and i.s["file"] != only
        self.sc.render.filepath = os.path.join(OUT_DIR, f"{self.prefix}_{name}.png")
        bpy.ops.render.render(write_still=True)
        for i in self.versions:
            i.coll.hide_render = False

    def exploded(self, i, *view):
        for e in (1.0, 0.0):
            i.hub["explode"] = e
            i.hub.update_tag()
            bpy.context.view_layer.update()
            if e:
                self.shot(f"{i.s['file']}_exploded", *view, only=i.s["file"])

    def section(self, i, co, no, *view, paint={}, ortho=None, extra=(), name="section"):
        """Picture of version i cut at the plane (co, no): what lies on the side of no is taken away.
        paint: colours by object name, to tell parts from the rest. extra: more objects to cut and show; with
        them the board's own thin layers, which don't close when cut, stay out."""
        bpy.context.view_layer.update()
        made, back, far = [], i.hub.matrix_world.inverted(), Vector((5000, 0, 0))
        src = [(o, o.matrix_world) for o in i.coll.objects
               if o.get("printed") or any(w in o.name for w in ("ENC1", "light", "picture", "nut", "M3"))]
        src += [(o, i.hub.matrix_world) for o in i.board_coll.objects if not (extra and o.name.startswith("board layer"))]
        src += [(o, o.matrix_world) for o in extra]
        for o, mw in src:
            me = o.data.copy()
            me.transform(back @ mw)
            bm = bmesh.new()
            bm.from_mesh(me)
            cut_edges = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co,
                                               plane_no=no, clear_outer=True)["geom_cut"]
            edges = [g for g in cut_edges if isinstance(g, bmesh.types.BMEdge)]
            if len(edges) < 400:             # close the cut (not on the copper and silkscreen)
                bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
            bm.to_mesh(me)
            bm.free()
            for w, colour in paint.items():
                if w in o.name:
                    me.materials.clear()
                    me.materials.append(plastic(colour))
            q = bpy.data.objects.new("cut", me)
            self.coll.objects.link(q)
            q.location = far
            made.append(q)
        self.sky["Strength"].default_value = 1.1
        target, *rest = view
        self.shot(f"{i.s['file']}_{name}", Vector(target) + far, *rest, only="none", ortho=ortho)
        self.sky["Strength"].default_value = 0.35
        for q in made:
            bpy.data.objects.remove(q, do_unlink=True)

    def run(self, views, pictures):
        if "--no-render" not in ARGS:
            for v in opt("--views", pictures).split(","):
                if v in views:               # not there when --only leaves its version out
                    views[v]()

    def opens_with(self, *view, zoom):
        """How the file opens: all versions in view, the first one's explode slider at hand."""
        self.aim(*view)
        for sp in (a.spaces.active for w in bpy.data.screens for a in w.areas if a.type == "VIEW_3D"):
            sp.clip_start, sp.clip_end, sp.shading.show_cavity = 1, 9000, True
            r = sp.region_3d
            r.view_perspective, r.view_location, r.view_distance = "PERSP", (0, 0, 10), zoom
            r.view_rotation = self.cam.rotation_euler.to_quaternion()
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        self.versions[0].hub.select_set(True)
        bpy.context.view_layer.objects.active = self.versions[0].hub


def pictures(sc, versions):
    st, views = Studio(sc, versions, "preview_top"), {}
    for i in versions:
        n, x, y = i.s["file"], i.s["dx"], i.b.dpad[1]
        flat, player = (x, 0, 10), (0, -math.cos(math.radians(50)), math.sin(math.radians(50)))
        views[n] = lambda n=n, x=x: st.shot(n, (x + 2, -1, 9), (-0.42, -0.86, 0.95), 560, 112, (1400, 1050), only=n)
        views[f"{n}_flat"] = lambda n=n, at=flat: st.shot(f"{n}_flat", at, (0, 0, 1), 600, 50, (1200, 1160), only=n, ortho=121)
        views[f"{n}_player"] = lambda n=n, x=x, d=player: st.shot(f"{n}_player", (x, 0, 12), d, 450, 122, (1300, 975), only=n)
        views[f"{n}_back"] = lambda n=n, x=x: st.shot(f"{n}_back", (x, 10, 8), (0.34, 0.90, 0.30), 520, 118, (1400, 760), only=n)
        views[f"{n}_exploded"] = lambda i=i, x=x: st.exploded(i, (x, 0, 112), (-0.50, -0.80, 0.52), 900, 118, (1200, 1500))
        # cut through LEFT / RIGHT and the display, seen from the front
        views[f"{n}_section"] = lambda i=i, y=y: st.section(i, (0, y, 0), (0, -1, 0), (-25.5, y, 10.5), (0.0, -1, 0.16), 300, 170,
                                                            (1800, 760), paint={"D-pad": "red"})
    together = (0, -4, 8), (-0.12, -0.80, 0.86), 1150, 95, (1800, 800)
    views["all"] = lambda: st.shot("all", *together)
    st.run(views, PICTURES)
    st.opens_with(*together, zoom=640)


if __name__ == "__main__":
    main()
