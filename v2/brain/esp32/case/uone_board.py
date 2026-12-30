"""The real uone board for the case model, always read from ../uone.kicad_pcb.

KiCad exports the board, copper, silkscreen and all parts with their 3D models (GLB, to a
temp dir). Parts missing from KiCad's library have project models in ../components.3dshapes.
Only the inserted microSD card is drawn here. The board file is only read. Used by
build_rails.py.

Local part coordinates are the footprint's own (as in the board file); heights are measured
away from the board face the part sits on.
"""
import math
import os
import re
import subprocess
import tempfile

import bmesh
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

CX, CY = 142.94272, 84.49632        # board centre in KiCad
T = 1.6
B = 0.08                            # KiCad draws back parts this far below the board face
RACK = " Eurorack jack"             # name suffix of the front jacks, kept in their own collection
RACK_USB = {"J14", "J16"}           # front USB-C connectors: fitted on rack builds instead of J15 / J5
NOT_FITTED = {"J13"}                # rack power header: soldered on rack builds only, too tall for the case


def footprints(pcb):
    """{ref: (x, y, angle, side)} with side +1 = front, -1 = back."""
    out = {}
    for b in re.split(r"\n\t\(footprint ", open(pcb).read())[1:]:
        ref = re.search(r'"Reference" "([^"]+)"', b).group(1)
        at = [float(v) for v in re.search(r"\n\t\t\(at ([^)]+)\)", b).group(1).split()]
        side = 1 if re.search(r'\n\t\t\(layer "([^"]+)"', b).group(1) == "F.Cu" else -1
        out[ref] = (at[0], at[1], math.radians(at[2] if len(at) > 2 else 0), side)
    return out


def parked(fps):
    """Parts put aside next to the board in KiCad (none now): not on the board, so not drawn."""
    return {r for r, (x, y, _, _) in fps.items() if abs(x - CX) > 50.1 or abs(y - CY) > 50.1}


def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1)
    n.inputs["Roughness"].default_value = rough
    n.inputs["Metallic"].default_value = metal
    if emit:
        n.inputs["Emission Color"].default_value = (*rgb, 1)
        n.inputs["Emission Strength"].default_value = emit
    return m


class Part:
    """Draws simple solids in one footprint's local coordinates."""

    def __init__(self, ref, name, fp, z0, coll):
        self.x, self.y, self.a, self.side = fp
        self.z0, self.coll, self.name = z0, coll, f"{ref} {name}"

    def world(self, x, y, h):
        c, s = math.cos(self.a), math.sin(self.a)
        kx, ky = self.x + x * c + y * s, self.y - x * s + y * c
        z = self.z0 + (T + h if self.side > 0 else -h)
        return (kx - CX, -(ky - CY), z)

    def box(self, x0, x1, y0, y1, h0, h1, m):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        bm = bmesh.new()
        lo = [bm.verts.new(self.world(u, v, h0)) for u, v in pts]
        hi = [bm.verts.new(self.world(u, v, h1)) for u, v in pts]
        bm.faces.new(lo)
        bm.faces.new(hi)
        for i in range(4):
            bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        self.coll.objects.link(ob)
        return ob


def draw_card(fps, z0, coll):
    """An inserted microSD card, 11 x 15 mm, 3.7 mm past the board edge (not a board part)."""
    p = Part("J1", "microSD card", fps["J1"], z0, coll)
    p.box(-5.93, 5.07, -13.72, 1.28, 0.7, 1.4, mat("card black", (0.02, 0.02, 0.022), 0.45))


def load(pcb, z0, coll, rack_coll, leave_out=frozenset(NOT_FITTED)):
    """Import the board so its underside is at z0. Returns its objects.

    Dual jack footprints carry two models, only one is ever soldered: the desktop jack goes to
    coll with the board, the Eurorack jack to rack_coll. So do the front USB-C connectors
    (RACK_USB). Any other second model (a knob on ENC1, later) stays with the board.
    leave_out: parts that are not drawn; a rack build passes none, so its power header shows.
    """
    with tempfile.TemporaryDirectory() as tmp:
        glb = os.path.join(tmp, "uone.glb")
        r = subprocess.run(["kicad-cli", "pcb", "export", "glb", "-f", "--subst-models",
                            "--include-silkscreen", "--include-soldermask", "--include-pads",
                            "--user-origin", f"{CX}x{CY}mm", "-o", glb, pcb],
                           capture_output=True, text=True)
        if not os.path.exists(glb):
            raise RuntimeError("kicad-cli GLB export failed:\n" + r.stdout + r.stderr)
        no_model = re.findall(r"Could not add 3D model for (\w+)", r.stdout + r.stderr)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    # The importer may or may not apply the scene's mm unit scale: measure the board.
    xs = [(o.matrix_world @ v.co).x for o in new if o.type == "MESH" for v in o.data.vertices]
    k = 1000 if max(xs) - min(xs) < 1 else 1
    to_mm = Matrix.Translation((0, 0, z0)) @ Matrix.Scale(k, 4)

    def model_of(o):                     # nearest named ancestor: "U1" (2nd model "U1.001"), else the board
        while o:
            m = re.fullmatch(r"([A-Z]+\d+)(\.\d+)?", o.name)
            if m:
                return m.group(1), o.name
            o = o.parent
        return "board", "board"

    def top(items):
        return max((mw @ v.co).z for o, mw in items for v in o.data.vertices)

    fps = footprints(pcb)
    aside = parked(fps)
    models = {}
    for o in new:
        if o.type == "MESH":
            ref, node = model_of(o)
            models.setdefault(ref, {}).setdefault(node, []).append((o, to_mm @ o.matrix_world))
    groups = {}
    for ref, nodes in models.items():
        first, *second = sorted(nodes.values(), key=top) if len(nodes) > 1 else nodes.values()
        groups[ref] = first
        if second:                       # the taller one stands on the front
            groups[ref + (RACK if ref.startswith("J") else " knob")] = second[0]
    out = []
    for name in [n for n in groups if n.split()[0] in leave_out | aside]:
        del groups[name]
    for ref, items in groups.items():
        for i, (o, mw) in enumerate(items):
            me = o.data.copy()
            me.transform(mw)
            if ref == "board" and aside:             # pads and silkscreen of the parked parts
                bm = bmesh.new()
                bm.from_mesh(me)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if max(abs(v.co.x), abs(v.co.y)) > 50.1], context="VERTS")
                bm.to_mesh(me)
                bm.free()
            ob = bpy.data.objects.new("tmp", me)
            coll.objects.link(ob)
            out.append((ref, ob))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for ref in groups:
        obs = [ob for r, ob in out if r == ref]
        if ref != "board" and len(obs) > 1:          # one object per part
            bpy.ops.object.select_all(action="DESELECT")
            for ob in obs:
                ob.select_set(True)
            bpy.context.view_layer.objects.active = obs[0]
            bpy.ops.object.join()
            obs = obs[:1]
        for ob in obs:
            ob.name = ref if ref != "board" else "board layer"
            if ref.endswith(RACK) or ref in RACK_USB:
                coll.objects.unlink(ob)
                rack_coll.objects.link(ob)
    draw_card(fps, z0, coll)
    bpy.data.orphans_purge(do_recursive=True)
    co = [v.co for o in coll.objects if o.name.startswith("board layer") for v in o.data.vertices]
    for i in (0, 1):
        lo, hi = min(c[i] for c in co), max(c[i] for c in co)
        assert abs(lo + 50) < 0.1 and abs(hi - 50) < 0.1, f"board not 100 mm / centred: {lo} {hi}"
    have = {o.name.split()[0].split(".")[0] for c in (coll, rack_coll) for o in c.objects}
    missing = sorted(set(fps) - have - {"KO1"} - leave_out - aside)
    print(f"board: {len(fps)} footprints; model file not found: {no_model or 'none'};"
          f" not in the scene: {missing or 'none'};"
          f" left out (rack only): {sorted(leave_out & set(fps)) or 'none'};"
          f" parked beside the board: {sorted(aside) or 'none'};"
          f" Eurorack connectors: {sorted(o.name.split()[0] for o in rack_coll.objects) or 'none'}")
    return list(coll.objects)


def fit_report(rail, coll, near=3.0):
    """Which board objects touch the rail, and which parts come closest to it."""
    def tree(o):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        t = BVHTree.FromBMesh(bm)
        bm.free()
        return t
    rt, hits, close = tree(rail), [], []
    rv = [v.co for v in rail.data.vertices]
    for o in coll.objects:
        if o.name.startswith("board layer"):
            continue
        t = tree(o)
        if rt.overlap(t):
            hits.append(o.name)
            continue
        g = min(min(rt.find_nearest(v.co)[3] for v in o.data.vertices),
                min(t.find_nearest(c)[3] for c in rv))
        if g < near:
            close.append((round(g, 2), o.name))
    print(f"{rail.name}: parts touching the rail: {hits or 'none'}; closest (mm): {sorted(close) or 'none < 3'}")
    return hits


def desk_report(coll):
    low = sorted((round(min(v.co.z for v in o.data.vertices), 2), o.name) for o in coll.objects)[:4]
    print("lowest parts, height above the desk (mm):", low)
