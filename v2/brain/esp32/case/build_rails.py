"""uMODULAR v2 case rails: parametric build for Blender (5.x).

Two side rails hold a 100 x 100 mm board by its left and right edges, so the board
floats above the desk. Each rail is pushed onto the board edge from the side; the slot is
closed at the front and back, and crush ribs hold the board.
The uone board in the scene is read from ../uone.kicad_pcb on every build
(uone_board.py, needs kicad-cli). See ../CASE.md for the research and the numbers.

Run headless (writes the .blend, the STLs and preview PNGs next to this file):
    blender -b --factory-startup --python build_rails.py
Add "-- --no-render" to skip the preview renders, or "-- --views left_rail,rails" to pick some.
or paste/run it in Blender's Text Editor, or through the Blender MCP.

Units: 1 Blender unit = 1 mm. Axes: X across the board (left -> right as seen from
the front), Y along the rails (front edge y=-50, back edge with the jacks y=+50),
Z up from the desk. KiCad board coords map as x = X_kicad - 142.94272,
y = -(Y_kicad - 84.49632).
"""
import os
import sys
sys.dont_write_bytecode = True
import bpy
import bmesh

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else bpy.path.abspath("//")
sys.path.insert(0, OUT_DIR)
import uone_board  # noqa: E402

# ---- parameters (mm) -------------------------------------------------------
PCB_W = 100.0       # board width and depth (all v2 boards)
PCB_T = 1.6         # nominal; JLCPCB finishes 1.6 mm boards at 1.44-1.76 mm (+-10 %)
ENGAGE = 3.0        # how far the board edge sits inside each rail (lip overlap)
KEEPOUT = 4.0       # part keep-out on the board, both faces (ENGAGE + 1 mm)
SLOT_GAP = 2.0      # slot height: 1.6 + 0.4 clearance (Bivar card guides: ~0.4 mm)
RIB_H = 0.55        # crush rib height below the slot ceiling -> 1.45 mm free gap
RIB_W = 1.2         # crush rib base width
RIB_RAMP = 2.0      # rib lead-in ramp at both ends
CHAMFER = 0.5       # 45 deg lead-in at the slot mouth
H_UNDER = 8.0       # desk to board underside: tallest back part 5.5 (side-entry JST) + 2.5 air
LIP_BOT = 2.0       # bottom lip thickness (fits the 2.85 mm gap under the uone OLED)
LIP_TOP = 2.0       # top lip thickness above the slot (also over the uone openings)
W_LEFT = 4.0        # left rail outside the board edge (3.0 antenna pocket + 1.0 wall)
W_RIGHT = W_LEFT    # same size as the left rail (user choice; nothing sticks out there)
FLOOR = 1.2         # least material left under the SD opening
STOP = 1.5          # end stops: close the slot past the board's front and back edges
END_GAP = 0.25      # play between the board and each end stop (board outline +-0.2 mm)

E = PCB_W / 2.0                       # board edge at x = +-E
Z_SLOT0 = H_UNDER                     # slot floor = board underside (board rests on it)
Z_SLOT1 = H_UNDER + SLOT_GAP          # slot ceiling
Z_TOP = Z_SLOT1 + LIP_TOP             # rail top
Y1 = E + END_GAP + STOP               # rail runs past the board at both ends
Y0 = -Y1

# Ribs: (y_start, y_end) along the rail.
RIBS_GENERIC = [(-44, -36), (-24, -16), (-4, 4), (16, 24), (36, 44)]
# uone: ribs only where the bottom lip is there to carry the board.
RIBS_UONE_LEFT = [(-49, -40), (-13, -5), (19, 27), (37, 45)]
RIBS_UONE_RIGHT = [(-48, -40), (-30, -22), (36, 44)]

# uone openings (y ranges in Blender coords; z relative to the board underside). The rails
# stay solid everywhere else.
ANT_Y = (-38.5, -16.5)      # ESP32 module y -36.6..-18.6: closed pocket, 2 mm side space
ANT_DEPTH = 3.0             # pocket depth from the board edge (the antenna ends 0.3 inside it: 3.3 air)
ANT_DOWN = 5.0              # pocket floor below the board (module is 3.2 mm high)
SD_Y = (-2.5, 14.5)         # microSD socket y -1.0..12.9: opening through the wall
SD_DOWN = 6.0               # opening floor below the board (finger room under the card)
SD_FLARE = 2.0              # how much wider the opening gets at the outer face
SD_FLARE_X = 2.0            # the flare starts this far outside the board edge (45 deg, no supports)
OLED_Y = (-17.5, 32.5)      # OLED module y -16.5..31.5: bottom lip relieved


# ---- mesh helpers ----------------------------------------------------------
def mesh_obj(name, verts, faces, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def box(name, x0, x1, y0, y1, z0, z1, coll):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_obj(name, v, f, coll)


def funnel(name, xa, ya, za, xb, yb, zb, coll):
    """Box whose cross-section changes from (ya, za) at xa to (yb, zb) at xb."""
    v = [(x, y, z) for x, ys, zs in ((xa, ya, za), (xb, yb, zb))
         for y, z in ((ys[0], zs[0]), (ys[1], zs[0]), (ys[1], zs[1]), (ys[0], zs[1]))]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    ob = mesh_obj(name, v, f, coll)
    fix_normals(ob)
    return ob


def cuts_uone_left(coll):
    xi = -(E - ENGAGE) + 0.5                 # past the lip tip, towards the board
    xf, xo = -(E + SD_FLARE_X), -(E + W_LEFT)
    z0, z1 = Z_SLOT0 - SD_DOWN, Z_SLOT1
    k = (W_LEFT - SD_FLARE_X + 0.5) / (W_LEFT - SD_FLARE_X)     # run 0.5 mm past the face
    g = SD_FLARE * k
    return [
        box("antenna", -(E + ANT_DEPTH), xi, *ANT_Y, Z_SLOT0 - ANT_DOWN, Z_SLOT1, coll),
        box("sd", xf, xi, *SD_Y, z0, z1, coll),
        funnel("sd_flare", xf + 0.01, SD_Y, (z0, z1),
               xo - 0.5, (SD_Y[0] - g, SD_Y[1] + g), (max(z0 - g, FLOOR), z1), coll),
    ]


def cuts_uone_right(coll):
    return [box("oled", E - ENGAGE - 0.5, E, *OLED_Y, Z_SLOT0 - LIP_BOT - 0.5, Z_SLOT0 + 0.5, coll)]


def prism_xz(name, pts, y0, y1, coll):
    """Extrude a closed XZ polygon (counter-clockwise seen from -Y) from y0 to y1."""
    n = len(pts)
    v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]   # caps at y0 and y1
    for i in range(n):
        j = (i + 1) % n
        f.append((i, n + i, n + j, j))
    ob = mesh_obj(name, v, f, coll)
    fix_normals(ob)
    return ob


def fix_normals(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def rib(name, xc, y0, y1, coll):
    """Crush rib hanging from the slot ceiling, ramped at both ends."""
    zt = Z_SLOT1 + 0.3                       # embedded 0.3 mm in the lip
    za = Z_SLOT1 - RIB_H
    w = RIB_W / 2 + 0.3 * (RIB_W / 2) / RIB_H
    v = [(xc - w, y0, zt), (xc + w, y0, zt), (xc + w, y1, zt), (xc - w, y1, zt),
         (xc, y0 + RIB_RAMP, za), (xc, y1 - RIB_RAMP, za)]
    f = [(0, 1, 2, 3), (0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1), (3, 2, 5)]
    ob = mesh_obj(name, v, f, coll)
    fix_normals(ob)
    return ob


def boolean(target, tool, op):
    m = target.modifiers.new(name=f"{op}_{tool.name}", type="BOOLEAN")
    m.operation = op
    m.object = tool
    solvers = [i.identifier for i in m.bl_rna.properties["solver"].enum_items]
    m.solver = "EXACT" if "EXACT" in solvers else solvers[0]
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def profile(side):
    """C-shaped rail section in XZ for side -1 (left) or +1 (right)."""
    s = side
    xo, xe, xl = s * (E + (W_LEFT if s < 0 else W_RIGHT)), s * E, s * (E - ENGAGE)   # outer face, board edge, lip tip
    c = CHAMFER
    pts = [(xo, 0), (xe, 0), (xe, Z_SLOT0 - LIP_BOT), (xl, Z_SLOT0 - LIP_BOT),
           (xl, Z_SLOT0 - c), (xl + s * c, Z_SLOT0), (xe, Z_SLOT0), (xe, Z_SLOT1),
           (xl + s * c, Z_SLOT1), (xl, Z_SLOT1 + c), (xl, Z_TOP), (xo, Z_TOP)]
    return pts if s < 0 else pts[::-1]


def build_rail(name, side, ribs, cuts, coll):
    ob = prism_xz(name, profile(side), Y0, Y1, coll)
    xe, xl = side * E, side * (E - ENGAGE)
    lo, hi = sorted((xe, xl))
    # end stops: close the slot at the front and at the back
    for y0, y1 in ((Y0, -E - END_GAP), (E + END_GAP, Y1)):
        boolean(ob, box("stop", lo, hi, y0, y1, Z_SLOT0 - 0.01, Z_SLOT1 + 0.01, coll), "UNION")
    for i, (a, b) in enumerate(ribs):
        boolean(ob, rib(f"rib{i}", side * (E - ENGAGE / 2), a, b, coll), "UNION")
    for c in cuts:
        boolean(ob, c, "DIFFERENCE")
    return ob


def check(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume()
    bm.free()
    print(f"{ob.name}: {len(ob.data.polygons)} faces, non-manifold edges {nm}, volume {vol:.0f} mm3")
    return nm


def material(name, rgba):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = rgba
    if m.node_tree is None:          # Blender < 5 needs nodes switched on
        m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
    return m


# ---- scene -----------------------------------------------------------------
def main():
    if bpy.app.background:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
    else:                            # live Blender: build in a new scene, keep the user's
        sc = bpy.data.scenes.new("uone_case")
        bpy.context.window.scene = sc
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 0.001
    sc.unit_settings.length_unit = "MILLIMETERS"

    print_c = bpy.data.collections.new("print")
    ref_c = bpy.data.collections.new("uone board (not printed)")
    sc.collection.children.link(print_c)
    sc.collection.children.link(ref_c)
    rack_c = bpy.data.collections.new("Eurorack connectors (rack build)")
    sc.collection.children.link(rack_c)

    m_rail = material("rail PLA", (0.95, 0.45, 0.10, 1))

    rails = [
        build_rail("uone_rail_left", -1, RIBS_UONE_LEFT, cuts_uone_left(print_c), print_c),
        build_rail("uone_rail_right", +1, RIBS_UONE_RIGHT, cuts_uone_right(print_c), print_c),
        build_rail("rail_left", -1, RIBS_GENERIC, [], print_c),
        build_rail("rail_right", +1, RIBS_GENERIC, [], print_c),
    ]
    for r in rails:
        r.data.materials.clear()         # booleans leave an empty slot behind
        r.data.materials.append(m_rail)
        r.color = m_rail.diffuse_color
    for r in rails[2:]:              # generic pair, for the other v2 boards
        r.hide_set(True)
        r.hide_render = True

    # the current uone board, straight from the KiCad file
    uone_board.load(os.path.join(OUT_DIR, "..", "uone.kicad_pcb"), H_UNDER, ref_c, rack_c)
    hits = [h for r in rails[:2] for h in uone_board.fit_report(r, ref_c)]
    uone_board.desk_report(ref_c)
    if hits:
        print("WARNING: parts collide with the rails:", hits)

    bad = sum(check(r) for r in rails)
    if bad:
        print("WARNING: non-manifold edges, check the booleans")

    # STL export, each rail turned onto its outer face (print orientation, no supports)
    import math
    from mathutils import Matrix
    for r in rails:
        side = -1 if "left" in r.name else 1
        me = r.data.copy()
        me.transform(Matrix.Rotation(math.radians(90 * side), 4, "Y"))   # outer face down
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
        me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
        tmp = bpy.data.objects.new(r.name + "_print", me)
        sc.collection.objects.link(tmp)
        bpy.ops.object.select_all(action="DESELECT")
        tmp.select_set(True)
        bpy.context.view_layer.objects.active = tmp
        path = os.path.join(OUT_DIR, r.name + ".stl")
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, ascii_format=False,
                              apply_modifiers=True, global_scale=1.0, use_scene_unit=False)
        zmax = max(v.co.z for v in me.vertices)
        print(f"exported {path} (print height {zmax:.1f} mm)")
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.meshes.remove(me)

    # desk, camera and lights for the previews
    from mathutils import Vector
    prev_c = bpy.data.collections.new("preview")
    sc.collection.children.link(prev_c)
    desk = box("desk", -2000, 2000, -2000, 2000, -1, -0.02, prev_c)
    desk.data.materials.append(material("desk", (0.55, 0.55, 0.56, 1)))
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    prev_c.objects.link(cam)
    cam.data.clip_start, cam.data.clip_end = 1, 5000
    sc.camera = cam
    for n, loc, size, power in (("key", (-150, -120, 260), 160, 5e5), ("fill", (220, 60, 160), 200, 2e5),
                                ("back", (0, 260, 120), 160, 2.5e5),
                                ("under", (-60, -60, -260), 200, 6e5)):
        li = bpy.data.objects.new(n, bpy.data.lights.new(n, "AREA"))
        li.data.size, li.data.energy = size, power
        li.location = loc
        li.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        prev_c.objects.link(li)
    sc.world = bpy.data.worlds.new("world")
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1100, 715
    try:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 16
        sc.render.use_persistent_data = True
        sc.cycles.use_denoising = True
    except TypeError as err:
        print("Cycles not available, keeping", sc.render.engine, err)

    def shot(fname, loc, target=(0, 0, 8), lens=35):
        cam.location = loc
        d = Vector(target) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)

    def shot_rails():                # the two uone rails alone, seen from the board side
        ref_c.hide_render = True
        left, right = rails[0], rails[1]
        left.location.x, right.location.x = 25, 0
        right.hide_render = True
        shot("preview_left_rail_inside.png", (110, -70, 75), target=(-28, 0, 10), lens=42)
        right.hide_render, left.hide_render = False, True
        shot("preview_right_rail_inside.png", (-60, -70, 75), target=(53, 0, 10), lens=42)
        left.hide_render = False
        left.location.x = 0
        ref_c.hide_render = False

    views = {
        "three_quarter": lambda: shot("preview_three_quarter.png", (-150, -190, 140), lens=52),
        "front": lambda: shot("preview_front.png", (0, -420, 42), lens=105),
        "left_rail": lambda: shot("preview_left_rail.png", (-190, -50, 60), target=(-55, -2, 10), lens=50),
        "back_jacks": lambda: shot("preview_back_jacks.png", (90, 210, 60), target=(0, 20, 8), lens=48),
        "rails": shot_rails,
    }

    def underside():
        desk.hide_render = True
        shot("preview_underside.png", (-60, -110, -190), target=(0, 0, 8), lens=42)
        desk.hide_render = False
    views["underside"] = underside
    # "--views a,b" renders only those; "--no-render" none
    pick = sys.argv[sys.argv.index("--views") + 1].split(",") if "--views" in sys.argv else list(views)
    if bpy.app.background and "--no-render" not in sys.argv:
        rack_c.hide_render = True        # the previews show the desktop build
        for v in pick:
            views[v]()
        rack_c.hide_render = False

    if bpy.app.background:
        bpy.context.preferences.filepaths.save_version = 0   # no .blend1 backups
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "uone_case.blend"), compress=True)
        print("saved", os.path.join(OUT_DIR, "uone_case.blend"))


if __name__ == "__main__":
    main()
