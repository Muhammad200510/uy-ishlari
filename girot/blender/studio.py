"""Studiya, kamera va ochilish holatlari."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from prim import mat


def look(o, t, roll=0):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()


def studio(samples=64, res=(1600, 900)):
    sc = bpy.context.scene; col = bpy.data.collections.new("STUDIO"); sc.collection.children.link(col)
    add = lambda o: (col.objects.link(o), o)[1]
    me = bpy.data.meshes.new("cyc")
    me.from_pydata([(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [], [(0, 1, 2, 3)])
    fl = mat("studio_floor", (.055, .058, .063), 0, .30); me.materials.append(fl)
    nt = fl.node_tree; b = nt.nodes["Principled BSDF"]; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3; nz.inputs["Detail"].default_value = 10
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .16; mr.inputs[4].default_value = .5
    nt.links.new(nz.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], ln.inputs[0])   # pol fonga singib ketadi
    m2 = nt.nodes.new("ShaderNodeMapRange"); m2.inputs[1].default_value = 5; m2.inputs[2].default_value = 16; m2.inputs[3].default_value = 1; m2.inputs[4].default_value = 0; m2.interpolation_type = "SMOOTHSTEP"
    nt.links.new(ln.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs[0], b.inputs["Alpha"])
    add(bpy.data.objects.new("cyc", me))

    def area(name, loc, tgt, sx, sy, e, c=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.energy = e; l.color = c
        o = add(bpy.data.objects.new(name, l)); o.location = loc; look(o, tgt); return o
    for x in (-1.9, 0, 1.9): o = area("key", (x, 0, 4.4), (x * .8, 0, 0), .55, 7.5, 190); o.rotation_euler = (0, x * -.12, 0)
    area("sideL", (-6.5, 1, 2.2), (0, 0, .5), 7, .7, 230, (.88, .95, 1)); area("sideR", (6.5, -1, 2.2), (0, 0, .5), 7, .7, 230, (.88, .95, 1))
    area("front", (0, 7.5, 2.6), (0, 0, .5), 4.5, .9, 170); area("rear", (0, -7.5, 2.8), (0, 0, .5), 4.5, .9, 200)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    wt = w.node_tree; bg = wt.nodes["Background"]; bg.inputs[1].default_value = 1       # ufqda yorug' gradient
    g = wt.nodes.new("ShaderNodeNewGeometry") if False else wt.nodes.new("ShaderNodeTexCoord"); sp = wt.nodes.new("ShaderNodeSeparateXYZ"); rp = wt.nodes.new("ShaderNodeValToRGB")
    wt.links.new(g.outputs["Generated"], sp.inputs[0]); wt.links.new(sp.outputs[2], rp.inputs[0]); wt.links.new(rp.outputs[0], bg.inputs[0])
    e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.050, .060, .074, 1); e[1].position = .45; e[1].color = (.010, .013, .018, 1)
    fill = bpy.data.lights.new("fill", "AREA"); fill.size = 1.2; fill.energy = 0; add(bpy.data.objects.new("fill", fill))
    cam = add(bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))); sc.camera = cam
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = samples; cy.use_denoising = True; cy.adaptive_threshold = .03
    cy.max_bounces = 7; cy.transparent_max_bounces = 16; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = .35; sc.render.use_persistent_data = True
    return cam


def rig(info):
    """Har harakatlanuvchi qism uchun ilgak (hinge) - ochish uchun."""
    E = {}
    for n, (p, ax, deg) in info["hinge"].items():
        e = bpy.data.objects.new("HINGE_" + n, None); e.empty_display_size = .1; bpy.context.scene.collection.objects.link(e)
        z = Vector(ax).normalized(); e.rotation_mode = "QUATERNION"
        e.matrix_world = Matrix.Translation(p) @ z.to_track_quat("Z", "Y").to_matrix().to_4x4(); e["open_deg"] = deg; E[n] = e
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        p = {"window_lf": "door_dside_f", "window_rf": "door_pside_f"}.get(o.get("part"), o.get("part"))
        if p in E and o.type == "MESH": o.parent = E[p]; o.matrix_parent_inverse = E[p].matrix_world.inverted()
    for e in E.values(): e["rest"] = [x for r in e.matrix_world for x in r]
    return E


def pose(E, **op):
    for n, e in E.items():
        r = list(e["rest"]); m = Matrix((r[0:4], r[4:8], r[8:12], r[12:16]))
        e.matrix_world = m @ Matrix.Rotation(math.radians(e["open_deg"]) * op.get(n, 0), 4, "Z")
    bpy.context.view_layer.update()


OPEN_D = dict(door_dside_f=1, door_pside_f=1)
#        nom: (kamera, nishon, linza, ochilish)
SHOTS = {
    "01_old_34": ((-5.0, 6.5, 1.25), (0, .05, .48), 57, {}),
    "02_orqa_34": ((5.0, -6.5, 1.65), (0, -.15, .56), 50, {}),
    "03_old": ((0, 9.5, .85), (0, 0, .56), 100, {}),
    "04_orqa": ((0, -9.5, .95), (0, 0, .58), 100, {}),
    "05_chap_yon": ((-10, 0, .85), (0, 0, .55), 62, {}),
    "06_ong_yon": ((10, 0, .85), (0, 0, .55), 62, {}),
    "07_ustki": ((0, -.05, 11), (0, -.05, 0), 66, {}),
    "08_ostki": ((0, 0, -9), (0, 0, 0), 66, {}),
    "09_ostki_kesim": ((0, 0, -9), (0, 0, 0), 66, {}),
    "10_eshiklar_ochiq": ((-3.7, 5.5, 1.75), (0, .05, .68), 50, OPEN_D),
    "11_kapot_ochiq": ((-1.9, 4.9, 2.35), (0, 1.0, .55), 50, dict(bonnet=1)),
    "12_dvigatel_ochiq": ((1.7, -4.1, 3.3), (0, -1.12, .66), 50, dict(boot=1)),
    "13_salon": ((-1.0, -1.75, 2.05), (-.02, .22, .50), 40, {}),
    "14_logotip": ((-.35, 3.3, 1.45), (0, 1.75, .50), 95, {}),
}
FILL = {"10": 60, "11": 45, "12": 60, "13": 35, "14": 8}
ROOF = ("roof_", "windscreen", "pillar_shell", "lidar", "cam360", "roll_hoop", "window")


def shoot(cam, E, name, path):
    loc, tgt, lens, op = SHOTS[name]; sc = bpy.context.scene
    pose(E, **op); cam.location = loc; cam.data.lens = lens; cam.data.clip_start = .05
    look(cam, tgt)
    under = "ostki" in name; cut = "kesim" in name
    if name.startswith("07"): cam.rotation_euler = (0, 0, -math.pi / 2)
    if under: cam.rotation_euler = (math.pi, 0, -math.pi / 2)
    for o in bpy.data.objects:
        if o.name == "cyc": o.hide_render = under
        if o.get("panel") == "floor": o.hide_render = cut
        if name.startswith("13") or o.get("roofhid"):
            h = name.startswith("13") and (o.name.startswith(ROOF) or o.get("part") in ("boot", "misc_a", "windscreen", "roof_scoop"))
            o["roofhid"] = 1; o.hide_render = o.hide_render and cut or bool(h)
        if o.get("light_under"): o.hide_render = not under
    if under and "u0" not in bpy.data.objects:
        for i, x in enumerate((-2.6, 0, 2.6)):
            l = bpy.data.lights.new("u", "AREA"); l.shape = "RECTANGLE"; l.size = 1.0; l.size_y = 7; l.energy = 170
            o = bpy.data.objects.new(f"u{i}", l); o.location = (x, 0, -4.2); o.rotation_euler = (math.pi, x * .13, 0); o["light_under"] = 1; sc.collection.objects.link(o)
    f = bpy.data.objects["fill"]; f.location = Vector(loc) + Vector((.3, 0, .8)); look(f, tgt); f.data.energy = FILL.get(name[:2], 0)
    sc.render.filepath = path; sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
