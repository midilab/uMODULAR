"""uMODULAR uone Eurorack front: 3U, 20 HP, parametric build for Blender (5.x).

The same board, buttons and three versions as the desktop top case (build_top.py): uONE, uONE XS and
NIGHT. Pads, caps, D-pad, dial and pad bed are the desktop parts, unchanged. New here:
  face        flat 3U panel, 3 mm thick where the rack's rails carry it
  bezel       display frame as on the desktop, its upper side leaning back: a rack is seen from above
  jack block  the front gets taller only here, between the display and the top screws, because the jacks
              and USB-C connectors of a rack build stand 10 mm above the board. Around both USB
              connectors it is solid from the board to the front, so the plugs pull on plastic and not
              on solder joints
  bars        two flat bars behind the top and the bottom edge of the board; eight M2 screws from
              behind press the board against the face and hold the jack block
The board sits exactly in the middle of the panel.

Sizes: Doepfer A-100 construction details, https://doepfer.de/a100_man/a100m_e.htm

Run headless (writes uone_rack.blend and the preview_rack_*.png next to this file):
    blender -b --factory-startup --python build_rack.py
Options after "--": as in build_top.py. --stl uone writes the print files of a version to uone_rack/.

Units and axes as in build_rails.py: mm, X left -> right, Y bottom -> top of the module, Z towards the user.
"""
import math
import os
import sys
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT_DIR)
import build_top as top  # noqa: E402
import uone_board  # noqa: E402
from build_top import (ARGS, STAND, Z_FACE, Z_PCB, Z_UNDER, add, circle, cut, grow, lathe, loft, opt,  # noqa: E402
                       plastic, prism, prism_yz, rrect, shader, slab)

# ---- Eurorack (Doepfer) ------------------------------------------------------
WIDE, HIGH = 101.3, 128.5               # 20 HP panel, 3U
PITCH = 20 * 5.08                       # what it takes up in the rack
HOLES = [(7.5 + n * 5.08 - WIDE / 2, q * (HIGH / 2 - 3)) for n in (0, 17) for q in (-1, 1)]
SLOT = (3.4, 5.4)                       # M3 holes: 3.4 mm because prints shrink, 2 mm play sideways
INSIDE = 54.0                           # behind the panel everything stays within +-54: 108 mm fit between rails

# ---- heights -------------------------------------------------------------------
Z_RAILS = Z_FACE - 3.0                  # back of the panel = front of the rack's rails, 12.4
Z_BLOCK = 21.5                          # top of the jack block: 2 mm over the jacks' shoulders
Z_BACK = Z_PCB - 1.6 - 0.1              # what presses on the back of the board; 0.1 for copper and paint
PLUG = 6.65                             # metal part of a USB-C plug
BAR = {"top": 4.0, "bottom": 3.0}       # back of the two bars
LONG = {"top": 16, "bottom": 10}        # their M2 screws
SCREWS = [(x, q) for q in ("top", "bottom") for x in (-46.5, -17.5, 17.5, 46.5)]
Y_SCREW = 52.1
BLOCK = (-49.5, 49.5, 29.0, 57.0)       # foot of the jack block

top.LIFT.update(bars=20, block=196, nuts=226, rack=176)
top.SRGB.update({"walnut": (92, 60, 40), "inside": (30, 30, 32), "cable red": (196, 40, 36),
                 "cable yellow": (228, 176, 40), "cable black": (26, 26, 28), "board green": (38, 104, 74),
                 "display blue": (40, 62, 120), "steel grey": (176, 180, 186)})
LOOK = {"uone": dict(hill="ramp", block="blue grey"), "uone_xs": dict(hill="soft", block="light grey"),
        "night": dict(hill="steep", block="night")}
VERSIONS = [dict(s, tilt=0, dx=(i - 1) * PITCH, **LOOK[s["file"]]) for i, s in enumerate(top.VERSIONS)]
DESKTOP = ("J5", "J15", "J6", "J8", "J9", "J10", "J11")    # not fitted on a rack build
OUTPUTS = {"J9", "J11", "J6"}
PICTURES = "all,uone,uone_xs,night,uone_cables,uone_front,uone_section,uone_usb,uone_back,uone_exploded"


class RackBoard(top.Board):
    """The board of a rack build: jacks and USB-C connectors on the front."""

    def __init__(self, coll, rack):
        super().__init__(coll)
        for ref in DESKTOP:
            bpy.data.objects.remove(coll.objects[ref], do_unlink=True)
        self.axis, self.usb = {}, {}
        for o in list(rack.objects):
            v, ref = [p.co for p in o.data.vertices], o.name.split()[0]

            def box(z0, z1):
                q = [p for p in v if z0 < p.z < z1]
                return tuple(f(p[i] for p in q) for i in (0, 1) for f in (min, max))
            hi = max(p.z for p in v)
            if ref in uone_board.RACK_USB:
                shell = box(hi - 5, 99)
                self.usb[ref] = ((shell[0] + shell[1]) / 2, (shell[2] + shell[3]) / 2)
                self.shell = ((shell[1] - shell[0]) / 2, (shell[3] - shell[2]) / 2)
                self.mouth = hi
                self.base = max(p.z for p in v if abs(p.y - self.usb[ref][1]) > self.shell[1] + 0.3)
            else:
                b = box(hi - 2, 99)
                x, y = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
                self.axis[ref] = (x, y)
                self.shoulder = max(p.z for p in v if math.hypot(p.x - x, p.y - y) > 3.3)
                self.body = max(p.z for p in v if abs(p.x - x) > 4.5)
                self.jack = [(q[0] - x, q[1] - x, q[2] - y, q[3] - y) for q in (box(Z_PCB - 0.2, 99), box(self.body + 0.05, self.shoulder + 0.05))]
            rack.objects.unlink(o)
            coll.objects.link(o)
        assert abs(Z_BLOCK - self.shoulder - 2) < 0.1, f"jack shoulder at {self.shoulder:.2f}"
        self.stop = self.mouth - 4.7 + PLUG  # a USB plug's body stops here (socket 4.7 mm deep)
        assert self.mouth < Z_BLOCK < self.stop - 0.3, "the front keeps USB plugs from going fully in"
        self.behind = []                     # what sits on the back: (outline, height)
        for o in coll.objects:
            v = [p.co for p in o.data.vertices if p.co.z < Z_PCB - 1.7]
            if v and not o.name.startswith("board layer"):
                self.behind.append((tuple(f(p[i] for p in v) for i in (0, 1) for f in (min, max)), min(p.z for p in v)))


class Rack(top.Version):
    Z_LAMP = Z_BLOCK + 0.1
    SLOPE, LIP = 2.3, 0.8                    # you look at a rack from above: the display frame leans back there

    def build(self):
        for f in (self.face, self.jack_block, self.bars, self.bed, self.bezel, self.pads, self.keys, self.cross,
                  self.dial, self.lights, self.screws, self.print_names):
            f()
        return self

    # -- panel --
    def sleeve(self):
        """Solid plastic around both USB connectors."""
        xb, y = max(self.b.usb.values())
        hx, hy = self.b.shell
        return (self.b.axis["J6"][0] + 5.45, xb + hx + 3.2, y - hy - 3.2, y + hy + 3.2)

    def face(self):
        b, c = self.b, self.coll
        x, y = WIDE / 2, HIGH / 2
        rim = (-x, x, -y, y)
        ob = loft("face", [(rrect(rim, 0.8), Z_RAILS), (rrect(rim, 0.8), Z_FACE - 0.5), (rrect(grow(rim, -0.5), 0.5), Z_FACE)], c)
        cut(ob, slab("inside", (-46.6, 46.6, -50.3, 50.3), 5, Z_UNDER, c))
        add(ob, *[slab("side", (*sorted((q * 46.6, q * x)), -50.5, 50.5), Z_PCB + 0.02, Z_RAILS + 0.2, c) for q in (-1, 1)],
            *[slab("skirt", (-x, x, *sorted((q * 50.3, q * INSIDE))), 8.2, Z_RAILS + 0.2, c) for q in (-1, 1)])
        self.inside(ob, ((-43.6, -4.5), (-43.9, -41.5), (-21, 29.6), (2, 29.6), (30, 29.6)))
        j0, j1, k0, k1 = b.jack[0]
        xs = [p[0] for p in b.axis.values()]
        ys = b.axis["J6"][1]
        bx0, bx1 = b.panel
        cut(ob, *self.openings(),
            slab("way in for the bed", (bx0 - 1.3, bx1 + 1.3, -50.75, -50), 5, Z_UNDER - 0.2, c),
            slab("jacks", (min(xs) + j0 - 0.35, max(xs) + j1 + 0.35, ys + k0 - 0.35, ys + k1 + 0.4), 5, 20, c),
            prism("usb", rrect(grow(self.sleeve(), 0.15), 1.0), 5, 20, c),
            *[prism("rack hole", rrect((hx - SLOT[1] / 2, hx + SLOT[1] / 2, hy - SLOT[0] / 2, hy + SLOT[0] / 2), SLOT[0] / 2, 8), 5, 20, c)
              for hx, hy in HOLES],
            *[prism("screw", circle(sx, Y_SCREW, 1.2, 24), 5, 20, c) for sx, q in SCREWS if q == "top"],
            *[prism("pilot", circle(sx, -Y_SCREW, 0.85, 20), 5, BAR["bottom"] + LONG["bottom"] + 0.4, c) for sx, q in SCREWS if q == "bottom"])
        self.keep(ob, "face", self.s["face"], "face")

    # -- raised part over jacks and USB --
    def hill(self):
        """Outline of the jack block at each height: (z, how far the front edge is set back, the other edges)."""
        z0, z1 = Z_FACE + 0.02, Z_BLOCK
        style = self.s["hill"]
        if style == "ramp":                  # crisp 43 deg slope
            r, prof = 1.0, [(z0, 0, 0), (z0 + 0.7, 0, 0), (z1 - 0.6, 4.6, 0), (z1, 5.2, 0.6)]
        elif style == "steep":
            r, prof = 0.8, [(z0, 0.4, 0), (z1 - 1.2, 0.8, 0), (z1, 2.0, 1.2)]
        else:                                # soft hill
            r, prof = 4.0, []
            for i in range(13):
                t = i / 12
                h = (z1 - z0) * (1 - t)
                e = sum(max(0, 1 - h / q) * w for q, w in ((2.4, 0.5), (1.2, 0.5), (0.5, 0.5)))
                prof.append((z0 + (z1 - z0) * t, 4.4 * (1 - math.cos(math.pi * t)) / 2 + e, e))
        x0, x1, y0, y1 = BLOCK
        return [(rrect((x0 + e, x1 - e, y0 + f, y1 - e), max(r - e, 0.3), 6), z) for z, f, e in prof]

    def jack_block(self):
        b, c = self.b, self.coll
        ob = loft("block", self.hill(), c)
        add(ob, prism("sleeve", rrect(self.sleeve(), 1.0), STAND, Z_FACE + 1, c))
        body, neck = b.jack
        for x, y in b.axis.values():
            q = [(x + g[0] - 0.22, x + g[1] + 0.22, y + g[2] - 0.3, y + g[3] + 0.3) for g in (body, neck)]
            cut(ob, slab("body", q[0], 5, b.body + 0.15, c), slab("neck", q[1], 5, b.shoulder + 0.02, c),
                prism("barrel", circle(x, y, 3.15, 48), 5, 30, c))
        hx, hy = b.shell
        for x, y in b.usb.values():
            def oval(g):
                return rrect((x - hx - g, x + hx + g, y - hy - g, y + hy + g), hy + g, 10)
            cut(ob, prism("foot", rrect((x - hx - 0.2, x + hx + 0.2, y - 2.5, y + 2.5), 0.4), 5, b.base + 0.2, c),
                prism("shell", oval(0.25), 5, 30, c),
                loft("lead-in", [(oval(0.25), Z_BLOCK - 0.7), (oval(1.05), Z_BLOCK + 0.1)], c))
            # six crush ribs: 0.05 mm from the shell, so it sits tight whatever the printer does
            z0, z1 = b.base + 1.0, b.mouth
            for px, py, dx, dy in ((-2.4, hy, 0, 1), (2.4, hy, 0, 1), (-2.4, -hy, 0, -1), (2.4, -hy, 0, -1), (hx, 0, 1, 0), (-hx, 0, -1, 0)):
                def rib(d):                  # d: distance from the shell
                    lo, hi = d, 0.45
                    w = 0.45
                    ax, ay = x + px, y + py
                    if dx:
                        return rrect((*sorted((ax + dx * lo, ax + dx * hi)), ay - w, ay + w), 0.02, 1)
                    return rrect((ax - w, ax + w, *sorted((ay + dy * lo, ay + dy * hi))), 0.02, 1)
                add(ob, loft("crush rib", [(rib(0.24), z0), (rib(0.05), z0 + 1.0), (rib(0.05), z1)], c))
        cut(ob, *[prism("lamp", circle(*p, top.LED_R, 24), 5, 30, c) for p in b.jack_leds.values()],
            *[prism("pilot", circle(sx, Y_SCREW, 0.85, 20), 5, BAR["top"] + LONG["top"] + 0.4, c) for sx, q in SCREWS if q == "top"])
        self.keep(ob, "jack block", self.s["block"], "block")

    # -- behind the board --
    def bars(self):
        c = self.coll
        for name, q in (("top", 1), ("bottom", -1)):
            ys = sorted((q * 46.3, q * INSIDE))
            ob = slab("bar", (-50.4, 50.4, *ys), BAR[name], Z_BACK, c)
            for (x0, x1, y0, y1), z in self.b.behind:         # room for every part on the back
                if x1 > -50.4 and x0 < 50.4 and y1 > ys[0] - 0.5 and y0 < ys[1] + 0.5:
                    cut(ob, slab("room", (x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5), z - 0.4, 20, c))
            cut(ob, *[prism("screw", circle(sx, q * Y_SCREW, 1.2, 24), 0, 20, c) for sx, n in SCREWS if n == name])
            self.keep(ob, f"bar {name}", self.s["rail"], "bars")

    # -- screws and nuts --
    def screws(self):
        c = self.coll
        steel, n = shader("steel", 0.3, 0)
        if n:
            n.inputs["Base Color"].default_value, n.inputs["Metallic"].default_value = (0.55, 0.55, 0.57, 1), 1.0
        for i, (x, name) in enumerate(SCREWS, 1):
            p, z = (x, Y_SCREW if name == "top" else -Y_SCREW), BAR[name] - 0.02
            ob = add(prism("screw", circle(*p, 0.98 if name == "top" else 0.84, 20), z - 0.5, z + LONG[name], c),
                     prism("head", circle(*p, 1.9, 32), z - 1.6, z, c))
            cut(ob, prism("hex", circle(*p, 0.85, 6), z - 3, z - 0.7, c))
            self.keep(ob, f"screw M2x{LONG[name]} {i}", steel, "screws", printed=False)
        for i, p in enumerate(HOLES, 1):
            z = Z_FACE + 0.02
            ob = add(lathe("screw", p, [(0, z), (2.9, z), (2.9, z + 1.0), (2.5, z + 1.7), (1.6, z + 2.1), (0, z + 2.2)], c, 40),
                     prism("shank", circle(*p, 1.45, 24), z - 8, z + 0.5, c))
            cut(ob, *[slab("cross", (p[0] - u, p[0] + u, p[1] - w, p[1] + w), z + 0.9, z + 5, c) for u, w in ((1.5, 0.3), (0.3, 1.5))])
            self.keep(ob, f"screw M3 {i}", plastic("black", 0.35), "rack", printed=False)
        for ref, p in self.b.axis.items():
            z = Z_BLOCK + 0.02
            ob = lathe("nut", p, [(3.02, z), (3.95, z), (3.95, z + 1.7), (3.6, z + 2.0), (3.02, z + 2.0), (3.02, z)], c, 96)
            self.keep(ob, f"nut {ref}", steel, "nuts", printed=False)

    # -- names and logo --
    def print_names(self):
        b, c, s = self.b, self.coll, self.s
        z, ink = Z_BLOCK + 0.02, s["ink"]
        words = {"J9": ("MIDI", "OUT"), "J8": ("MIDI", "IN"), "J10": ("CLOCK", "IN"), "J11": ("GATE", "1 / 2"),
                 "J6": ("AUDIO", "L / R"), "J14": ("USB", "HOST"), "J16": ("USB", "POWER")}
        for ref, lines in words.items():     # above the light, so that hanging cables never cover them
            x = {**b.axis, **b.usb}[ref][0]
            out = ref in OUTPUTS
            if out:                          # outputs: light letters on a dark field
                self.keep(prism("field", rrect((x - 4.9, x + 4.9, 50.5, 55.6), 0.7), z, z + 0.01, c), f"name field {ref}", ink, "block", printed=False)
            for i, t in enumerate(lines):
                self.text(f"name {ref} {t}", t, x, 53.4 - 2.35 * i, 1.6, z + 0.01, s["block"] if out else ink, "block")
        x0, y0 = b.jack_leds["D44"]          # the USB HOST light sits over the audio jack: a line leads to its name
        x1 = b.usb["J14"][0]
        ob = slab("line", (x0 + 1.7, x1, y0 - 0.15, y0 + 0.15), z, z + 0.02, c)
        add(ob, slab("line", (x1 - 0.3, x1, y0 - 0.1, y0 + 1.2), z, z + 0.02, c))
        self.keep(ob, "line USB HOST", ink, "block", printed=False)
        z = Z_FACE + 0.02
        self.text("name SHIFT", "SHIFT", b.shift[0], b.shift[1] + 0.05, 1.7, top.Z_KEY + 0.02, "white ink", "caps")
        self.text("name TRANSPOSE", "TRANSPOSE", b.tr[0][0] + 4.6, b.tr[0][1] - 5.35, 1.35, z, ink)
        self.logo(z, b.tr[0][0] - top.TR_X + 2, -59.0)


def sight(version):
    """How much of the display the front hides, for eyes at different heights in front of the rack."""
    b, out = version.b, []
    solid = top.tree([o for o in version.parts.values() if o["printed"]])
    for deg in (-30, 0, 15, 30, 45):
        a = math.radians(deg)
        eye = Vector((0, 600 * math.sin(a), Z_FACE + 600 * math.cos(a)))
        rows = 0
        for i in range(64):
            y = b.lit[2] + (i + 0.5) * (b.lit[3] - b.lit[2]) / 64
            hit = 0
            for j in range(32):
                p = Vector((b.lit[0] + (j + 0.5) * (b.lit[1] - b.lit[0]) / 32, y, 7.57))
                r = eye - p
                hit += solid.ray_cast(p, r.normalized(), r.length)[0] is not None
            rows += hit > 16
        out.append(f"{abs(deg)} deg from {'below' if deg < 0 else 'above'}: {rows}")
    print(f"{version.s['name']} hidden display rows of 64, eyes " + ", ".join(out))


def fits_rack(version, board_c):
    """Does everything behind the panel stay between the rails, and inside the module's own width?"""
    bad = []
    for n, o in version.parts.items():
        v = [o.matrix_basis @ p.co for p in o.data.vertices]
        if any(abs(p.x) > WIDE / 2 + 0.01 or abs(p.y) > HIGH / 2 + 0.01 for p in v):
            bad.append(f"{n}: outside the panel")
        if not n.startswith("screw M3") and any(p.z < Z_RAILS - 0.01 and abs(p.y) > INSIDE + 0.01 for p in v):
            bad.append(f"{n}: touches the rails")
    out = {o.name: round(max(abs(p.co.x) for p in o.data.vertices) - WIDE / 2, 1) for o in board_c.objects}
    low = min(p.co.z for o in board_c.objects for p in o.data.vertices)
    print(f"{version.s['name']}: rack fit problems: {bad or 'none'}; sticks out at the side: "
          f"{ {k: v for k, v in out.items() if v > 0} or 'nothing'}; depth behind the panel {Z_RAILS - low:.1f} mm")


# ---- scene ---------------------------------------------------------------------
def main():
    sc = top.new_scene()
    board_c, rack_c = bpy.data.collections.new("uone board (not printed)"), bpy.data.collections.new("rack")
    for c in (board_c, rack_c):
        sc.collection.children.link(c)
    uone_board.load(os.path.join(OUT_DIR, "..", "uone.kicad_pcb"), Z_PCB - 1.6, board_c, rack_c, leave_out=frozenset())
    board = RackBoard(board_c, rack_c)
    bpy.data.collections.remove(rack_c)
    pick = opt("--only", ",".join(s["file"] for s in VERSIONS)).split(",")
    versions = [Rack(s, board, sc.collection).build() for s in VERSIONS if s["file"] in pick]
    if "--no-check" not in ARGS:
        for i in versions:
            top.check(i, board_c)
            fits_rack(i, board_c)
            sight(i)
    for v in versions:
        if v.s["file"] == opt("--stl", ""):
            top.export(v, "rack")
    enc = board_c.objects["ENC1"]            # apart: its shaft is cut shorter
    sc.collection.children.unlink(board_c)
    board_c.objects.unlink(enc)
    for i in versions:
        top.place(i, board_c, enc)
    bpy.data.objects.remove(enc, do_unlink=True)
    pictures(sc, versions)
    top.save("uone_rack.blend")


def rack(st):
    """Rails, case and blank panels: only for the pictures."""
    c = st.coll
    alu, n = shader("aluminium", 0.35, 0)
    if n:
        n.inputs["Base Color"].default_value, n.inputs["Metallic"].default_value = (0.78, 0.78, 0.8, 1), 1.0
    made, x = [], 1.5 * PITCH + 0.6
    for q in (-1, 1):
        z = Z_RAILS - 0.02
        pts = [(55.6, z), (55.6, z - 11), (66.8, z - 11), (66.8, z + 2.6), (64.8, z + 2.6), (64.8, z), (63.6, z), (63.6, z - 3.2), (58.9, z - 3.2), (58.9, z)]
        made.append((prism_yz("rack rail", [(q * y, h) for y, h in pts], -x, x, c), alu))
        made.append((slab("case wall", (-x, x, *sorted((q * 67, q * 72))), -40, 15.5, c), plastic("inside", 0.7)))
        made.append((slab("case side", (*sorted((q * x, q * (x + 9))), -72, 72), -40, 20, c), plastic("walnut", 0.45)))
    made.append((slab("case floor", (-x, x, -72, 72), -42, -40, c), plastic("inside", 0.7)))
    for ob, m in made:
        ob.data.materials.append(m)
    st.rails = [ob for ob, _ in made if ob.name.startswith("rack rail")]
    st.blanks = {}
    for s in VERSIONS:                       # stands in for the versions that are not in the picture
        w, h = WIDE / 2, HIGH / 2
        ob = prism("blank panel", rrect((s["dx"] - w, s["dx"] + w, -h, h), 0.3), Z_RAILS, Z_RAILS + 2, c)
        add(ob, *[prism("screw", circle(s["dx"] + hx, hy, 2.8, 32), Z_RAILS + 1, Z_RAILS + 3.6, c) for hx, hy in HOLES])
        ob.data.materials.clear()
        ob.data.materials.append(plastic("black", 0.4))
        ob.hide_render = True
        ob.hide_set(True)
        st.blanks[s["file"]] = ob


def cables(st, v):
    """USB plug in USB POWER, patch cables in CLOCK IN and AUDIO."""
    c, b, dx, made = st.coll, v.b, v.s["dx"], []

    def wire(points, r, mat):
        cu = bpy.data.curves.new("cable", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 6, 24
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(points) - 1)
        for bp, p in zip(sp.bezier_points, points):
            bp.co, bp.handle_left_type, bp.handle_right_type = (p[0] + dx, p[1], p[2]), "AUTO", "AUTO"
        ob = bpy.data.objects.new("cable", cu)
        c.objects.link(ob)
        ob.data.materials.append(plastic(mat, 0.45))
        made.append(ob)

    def solid(ob, mat):
        ob.location.x = dx
        ob.data.materials.append(mat if not isinstance(mat, str) else plastic(mat, 0.45))
        ob.data.shade_smooth()
        ob.data.set_sharp_from_angle(angle=math.radians(35))
        made.append(ob)
    steel = bpy.data.materials["steel"]
    x, y = b.usb["J16"]
    z = b.stop
    solid(prism("usb plug", rrect((x - 4.17, x + 4.17, y - 1.28, y + 1.28), 1.27, 8), z - PLUG, z + 0.1, c), steel)
    solid(loft("usb plug", [(rrect((x - g, x + g, y - k, y + k), k - 0.05, 8), h) for g, k, h in
                            ((5.4, 2.7, z), (5.8, 3.0, z + 0.5), (5.8, 3.0, z + 17), (4.2, 2.6, z + 20), (2.6, 2.4, z + 21))], c), "cable black")
    solid(lathe("usb plug", (x, y), [(0, z + 20), (2.6, z + 20), (2.2, z + 31), (0, z + 31)], c, 32), "cable black")
    wire([(x, y, z + 28), (x + 1, y + 6, z + 52), (x + 8, y + 44, z + 74), (x + 14, y + 110, z + 60)], 1.9, "cable black")
    for ref, mat, side in (("J10", "cable yellow", -6), ("J6", "cable red", 5)):
        x, y = b.axis[ref]
        z = Z_BLOCK + 2.9
        solid(lathe("plug", (x, y), [(0, z - 2), (1.75, z - 2), (1.75, z), (4.0, z), (4.0, z + 17), (3.2, z + 18.5), (2.4, z + 19), (2.0, z + 27), (0, z + 27)], c, 40), mat)
        wire([(x, y, z + 25), (x + side * 0.4, y + 8, z + 48), (x + side * 2, y + 50, z + 62), (x + side * 3, y + 112, z + 44)], 1.55, mat)
    for o in made:
        o.hide_render = True
        o.hide_set(True)
    return made


def pictures(sc, versions):
    st, views = top.Studio(sc, versions, "preview_rack", floor=-42.1), {}
    rack(st)
    leads = cables(st, versions[0])
    w = versions[0].b.window                 # the board as a plain slab: its real layers don't close when cut
    slabs = [add(slab("cut board", (-50, 50, w[3], 50), 8, 9.58, st.coll), slab("b", (-50, 50, -50, w[2]), 8, 9.58, st.coll),
                 slab("b", (-50, w[0], -50, 50), 8, 9.58, st.coll), slab("b", (w[1], 50, -50, 50), 8, 9.58, st.coll))]
    slabs[0].data.materials.clear()
    slabs[0].data.materials.append(plastic("board green"))
    slabs[0].hide_render = True
    slabs[0].hide_set(True)

    def cut_view(v, name, *view, ortho):
        """Cut through USB POWER, the display and the last pad column, seen from the right."""
        st.turn, slabs[0].location.x = 90, v.s["dx"]
        x = v.b.usb["J16"][0]
        empty(st, True)
        st.section(v, (x, 0, 0), (1, 0, 0), *view, ortho=ortho, name=name,
                   paint={"J4": "display blue", "J13": "mid grey", "J16": "steel grey", "usb plug": "cable red", "bed": "dark grey"},
                   extra=slabs + st.rails + [o for o in leads if o.name.startswith("usb plug")])
        empty(st, False)
        st.turn = 0

    def alone(name, v, *view, ortho=None, plugged=False):
        for f, o in st.blanks.items():
            o.hide_render = f == v.s["file"]
        for o in leads:
            o.hide_render = not plugged
        st.shot(name, *view, only=v.s["file"], ortho=ortho)
        for o in (*st.blanks.values(), *leads):
            o.hide_render = True

    def exploded(v, x):
        empty(st, True, keep_desk=True)
        st.exploded(v, (x, 0, 108), (-0.56, -0.74, 0.52), 980, 118, (1200, 1500))
        empty(st, False)
    for v in versions:
        n, x = v.s["file"], v.s["dx"]
        views[n] = lambda v=v, n=n, x=x: alone(n, v, (x + 1, 1, 9), (-0.36, -0.72, 1.05), 640, 124, (1250, 1350))
        views[f"{n}_front"] = lambda v=v, n=n, x=x: alone(f"{n}_front", v, (x, 0, 10), (0, 0, 1), 600, 50, (1200, 1500), ortho=150)
        views[f"{n}_cables"] = lambda v=v, n=n, x=x: alone(f"{n}_cables", v, (x + 4, 22, 20), (-0.62, -0.62, 0.72), 520, 118, (1400, 1050), plugged=True)
        views[f"{n}_back"] = lambda v=v, n=n, x=x: alone_from_behind(st, v)
        views[f"{n}_exploded"] = lambda v=v, x=x: exploded(v, x)
        views[f"{n}_section"] = lambda v=v: cut_view(v, "section", (0, 0, 13), (1, 0, 0), 400, 100, (2000, 860), ortho=142)
        views[f"{n}_usb"] = lambda v=v: cut_view(v, "usb", (0, 39, 17), (1, 0, 0), 400, 100, (1300, 1000), ortho=52)
    together = (0, -2, 6), (-0.10, -0.62, 1.0), 1250, 104, (2000, 1000)
    views["all"] = lambda: st.shot("all", *together)
    st.run(views, PICTURES)
    st.opens_with(*together, zoom=640)


def empty(st, yes, keep_desk=False):
    """Take rails, case and desk out of the picture, or bring them back."""
    for o in st.coll.objects:
        if o.name.startswith(("rack rail", "case") + (() if keep_desk else ("desk",))):
            o.hide_render = yes


def alone_from_behind(st, v):
    """The module out of the rack, seen from behind."""
    empty(st, True)
    lamps, st.lamps = st.lamps, [(li, Vector((loc.x, loc.y, -loc.z))) for li, loc in st.lamps]
    st.sky["Strength"].default_value = 0.9
    st.shot(f"{v.s['file']}_back", (v.s["dx"], 0, 6), (0.10, 0.62, -1.0), 640, 124, (1250, 1250), only=v.s["file"])
    st.sky["Strength"].default_value, st.lamps = 0.35, lamps
    empty(st, False)


if __name__ == "__main__":
    main()
