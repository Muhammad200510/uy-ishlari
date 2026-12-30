"""GX05 sifat tekshiruvi: qo'shimcha rakurslar, kun/tun yorug'ligi, aks chiziqlari va logotip yaqin kadrlari.
python3 gx05_views.py <papka> <kadrlar|all> [samples] [en] [logo]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np
from mathutils import Vector, Matrix
import car, studio, prim

EXTRA = {
    "16_gildirak": ((-3.0, 2.15, .55), (-.95, 1.40, .36), 85, {}),
    "17_haydovchi": ((-.36, -.20, .865), (-.30, 1.6, .60), 19, {}),
    "18_torpeda": ((.10, -.42, .93), (-.08, .75, .50), 21, {}),
    "19_orindiqlar": ((.0, .62, .90), (0, -.50, .48), 19, {}),
    "20_kun_old": ((-5.0, 6.5, 1.35), (0, .05, .48), 57, {}),
    "21_kun_orqa_ochiq": ((5.2, -6.6, 2.3), (0, -.05, .60), 50, dict(door_dside_f=1, door_pside_f=1, bonnet=1, boot=1)),
    "22_tun_old": ((-4.6, 6.6, 1.05), (0, .05, .48), 57, {}),
    "23_tun_orqa": ((5.0, -6.5, 1.45), (0, -.15, .56), 50, {}),
    "24_aks_chiziqlari": ((-6.5, 4.6, 1.9), (0, .0, .52), 60, {}),
    "25_fara": ((-1.75, 3.55, 1.0), (-.70, 1.95, .56), 85, {}),
    "26_orqa_chiroq": ((1.9, -4.2, .95), (.55, -2.3, .60), 85, {}),
    "27_eshik_ichi": ((-2.9, 1.0, 1.55), (-.62, .10, .72), 42, dict(door_dside_f=1)),
    "29_eshik_qoplamasi": ((.30, -.30, .86), (-.95, .22, .42), 22, {}),
    "28_tom": ((-1.9, -2.7, 3.2), (0, -.45, 1.0), 50, {}),
}
ALL = {**studio.SHOTS, **EXTRA}


def world(kind):
    sc = bpy.context.scene; o = bpy.data.objects
    for n in ("key", "key.001", "key.002", "sideL", "sideR", "front", "rear"): o[n].hide_render = kind != "studio"
    if kind == "studio": sc.world = bpy.data.worlds["w"]; sc.view_settings.exposure = .35; bpy.data.materials["studio_floor"]; return
    if kind == "tun" and "oy" not in o:                    # oy nuri + ko'cha chirog'i
        for n, loc, e, c, sz in (("oy", (-7, 5, 9), 260, (.62, .74, 1), 6), ("kocha", (6, -7, 7), 330, (1, .72, .45), 2.5)):
            l = bpy.data.lights.new(n, "AREA"); l.energy = e; l.color = c; l.size = sz; q = bpy.data.objects.new(n, l); q.location = loc; studio.look(q, (0, 0, .4)); sc.collection.objects.link(q)
    for n in ("oy", "kocha"):
        if n in o: o[n].hide_render = kind != "tun"
    w = bpy.data.worlds.get(kind) or bpy.data.worlds.new(kind); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputWorld"); bg = t.nodes.new("ShaderNodeBackground"); t.links.new(bg.outputs[0], out.inputs[0])
    if kind == "kun":
        s = t.nodes.new("ShaderNodeTexSky"); s.sun_elevation = math.radians(38); s.sun_rotation = math.radians(-60); s.sun_disc = True
        t.links.new(s.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .10; sc.view_settings.exposure = 0
    elif kind == "tun": bg.inputs[0].default_value = (.010, .014, .026, 1); bg.inputs[1].default_value = .55; sc.view_settings.exposure = 1.2
    else:                                                   # zebra
        c = t.nodes.new("ShaderNodeTexCoord"); v = t.nodes.new("ShaderNodeTexWave"); v.bands_direction = "Z"; v.inputs["Scale"].default_value = 3.2
        r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; r.color_ramp.elements[1].position = .5
        t.links.new(c.outputs["Generated"], v.inputs[0]); t.links.new(v.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0]); sc.view_settings.exposure = 0


def zebra(on):
    m = bpy.data.materials.get("paint_primary"); b = m.node_tree.nodes["Principled BSDF"]
    if on:
        b["_s"] = [b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value]; b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = .02
    else: b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = b["_s"]


def main(out, sel="all", samples=32, w=1600, logo=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(out, exist_ok=True)
    info = car.build("gx05_apex"); E = studio.rig(info); cam = studio.studio(samples, (w, w * 9 // 16)); studio.SHOTS.update(EXTRA); bpy.context.scene.render.use_persistent_data = False      # aks holda oldingi kadr chiroqlari keshda qoladi
    studio.FILL.update({"17": 6, "18": 9, "19": 9, "27": 30, "29": 9})
    for s in ALL:
        if sel != "all" and not any(s.startswith(q) for q in sel.split(",")): continue
        t = time.time(); k = "kun" if "kun" in s else "tun" if "tun" in s else "zebra" if "aks" in s else "studio"
        world(k); z = k == "zebra"
        if z: zebra(1)
        for q in bpy.data.objects:                          # 13-kadr belgisi o'chirilgan chiroqlarni qayta yoqib yubormasin
            if q.type == "LIGHT" and "roofhid" in q: del q["roofhid"]
        studio.shoot(cam, E, s, os.path.join(out, s + ".png"))
        if z: zebra(0)
        print("SHOT", s, round(time.time() - t, 1), flush=True)


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]), *(sys.argv[2:3] or ["all"]), *(int(a) for a in sys.argv[3:5]))
