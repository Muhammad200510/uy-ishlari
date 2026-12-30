"""GX05 haqiqiy joylarda: suratga olingan HDRI yorug'lik + asfalt/beton pol + haqiqiy linza xiraligi.
python3 gx05_photo.py <papka> <kadrlar|all> [samples] [en]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
from mathutils import Vector
import car, studio
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hdri")
#   joy: (kuch, ekspozitsiya, pol rangi, pol g'adirligi, turi)
ENV = {"warehouse": (1.0, .55, (.135, .130, .120), (.28, .62), "beton"), "city": (1.0, .75, (.050, .050, .052), (.55, .85), "asfalt"), "sunset": (1.0, .75, (.085, .080, .078), (.40, .75), "asfalt"), "venice": (1.0, -.25, (.040, .041, .045), (.12, .60), "asfalt"), "workshop": (.8, .35, (.10, .10, .10), (.25, .55), "beton")}
#   kadr: joy, HDRI burilishi, kamera, nishon, linza, diafragma, ochilish
SH = {
    "p01_ombor_old": ("warehouse", 40, (-4.6, 6.0, 1.05), (0, .10, .50), 60, 5.6, {}),
    "p02_ombor_orqa": ("warehouse", 200, (4.4, -6.0, 1.20), (0, -.15, .55), 55, 5.6, {}),
    "p03_shahar_old": ("city", 60, (-5.6, 5.4, .75), (0, .05, .55), 62, 5.6, {}),
    "p04_shahar_yon": ("city", 150, (-8.6, -.6, .95), (0, -.05, .55), 60, 5.6, {}),
    "p05_kechki_old": ("sunset", 55, (4.9, 5.7, .85), (0, .10, .52), 58, 5.6, {}),
    "p06_tun_orqa": ("venice", 30, (3.9, -5.7, .95), (0, -.20, .55), 52, 4, {}),
    "p07_ochiq": ("warehouse", 40, (-3.9, 5.7, 1.85), (0, .0, .62), 46, 8, dict(door_dside_f=1, door_pside_f=1, bonnet=1)),
    "p08_gildirak": ("warehouse", 40, (-3.3, 2.35, .52), (-1.0, 1.38, .36), 85, 5.6, {}),
    "p09_fara": ("city", 60, (-2.1, 4.2, .95), (-.66, 1.95, .52), 85, 8, {}),
    "p10_orqa_chiroq": ("warehouse", 200, (1.7, -4.3, .95), (.45, -2.35, .58), 85, 8, {}),
    "p11_dvigatel": ("warehouse", 200, (1.5, -3.7, 2.2), (0, -1.15, .66), 50, 11, dict(boot=1)),
    "p12_kapot_osti": ("warehouse", 40, (-1.2, 3.9, 1.95), (0, 1.5, .48), 52, 11, dict(bonnet=1)),
    "p15_karbon": ("warehouse", 200, (2.9, -2.6, 1.9), (.55, -.95, .92), 60, 11, {}),
    "p13_salon": ("warehouse", 200, (-.05, -.55, .92), (-.08, .75, .54), 21, 16, {}),
    "p14_eshikdan": ("warehouse", 40, (-2.5, -.75, 1.05), (-.1, .22, .56), 38, 11, dict(door_dside_f=1)),
}

EV = {"p13": 1.5, "p14": 1.1, "p11": .5, "p12": .5, "p08": .5, "p07": .2}  # yaqin va ichki kadrlar: suratkash kabi ochroq


def ground():
    me = bpy.data.meshes.new("pol"); me.from_pydata([(-60, -60, .003), (60, -60, .003), (60, 60, .003), (-60, 60, .003)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("pol", me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("pol"); m.use_nodes = True; me.materials.append(m); nt = m.node_tree; N = lambda t: nt.nodes.new("ShaderNode" + t); L = nt.links.new; b = nt.nodes["Principled BSDF"]; co = N("TexCoord")
    def noise(s, d=8, r=.6): n = N("TexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; n.inputs["Roughness"].default_value = r; L(co.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]
    def rng(x, *v):
        r = N("MapRange"); L(x, r.inputs[0])
        for i, q in enumerate(v): r.inputs[i + 1].default_value = q
        return r
    big, fine = noise(.55, 10, .65), noise(230, 3); v = N("TexVoronoi"); v.inputs["Scale"].default_value = 115; L(co.outputs["Object"], v.inputs["Vector"])
    st = rng(big, .3, .7, .62, 1.30); gr = rng(v.outputs["Color"], 0, 1, .62, 1.40); gr.name = "dona"; mu = N("Math"); mu.operation = "MULTIPLY"; L(st.outputs[0], mu.inputs[0]); L(gr.outputs[0], mu.inputs[1])
    mx = N("VectorMath"); mx.operation = "SCALE"; mx.name = "rang"; L(mu.outputs[0], mx.inputs["Scale"]); L(mx.outputs[0], b.inputs["Base Color"])
    ro = rng(noise(.9, 9, .7), .35, .65, .3, .7); ro.name = "gadir"; L(ro.outputs[0], b.inputs["Roughness"])
    ad = N("Math"); L(v.outputs["Distance"], ad.inputs[0]); L(fine, ad.inputs[1]); bu = N("Bump"); bu.name = "rel"; bu.inputs["Distance"].default_value = .003; L(ad.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
    ln = N("VectorMath"); ln.operation = "LENGTH"; L(co.outputs["Object"], ln.inputs[0]); f = rng(ln.outputs["Value"], 5.5, 17, 1, 0); f.interpolation_type = "SMOOTHSTEP"; L(f.outputs[0], b.inputs["Alpha"]); return m


def scene(gm, env, rot):
    st, ex, col, (r0, r1), kind = ENV[env]; sc = bpy.context.scene; w = bpy.data.worlds.new(env); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    t = nt.nodes.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(os.path.join(H, env + ".exr"), check_existing=True); t.interpolation = "Linear"; c = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(rot)
    nt.links.new(c.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = st; sc.view_settings.exposure = ex + EV.get(gm["kadr"], 0)
    n = gm.node_tree.nodes; n["rang"].inputs[0].default_value = col; n["gadir"].inputs[3].default_value = r0; n["gadir"].inputs[4].default_value = r1; a = kind == "asfalt"
    n["rel"].inputs["Strength"].default_value = .75 if a else .06; n["dona"].inputs[3].default_value = .5 if a else .93; n["dona"].inputs[4].default_value = 1.6 if a else 1.06


def main(out, sel="all", samples=48, w=1920):
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(out, exist_ok=True); info = car.build("gx05_apex"); E = studio.rig(info); cam = studio.studio(samples, (w, w * 9 // 16)); sc = bpy.context.scene
    for o in bpy.data.collections["STUDIO"].objects:
        if o.name != "cam": o.hide_render = o.hide_viewport = True
    sc.render.use_persistent_data = False; sc.cycles.sample_clamp_indirect = 6; gm = ground()
    for k, (env, rot, loc, tgt, lens, f, op) in SH.items():
        if sel != "all" and not any(k.startswith(q) for q in sel.split(",")): continue
        studio.pose(E, **op); gm["kadr"] = k[:3]; scene(gm, env, rot); cam.location = loc; cam.data.lens = lens; cam.data.clip_start = .03; studio.look(cam, tgt)
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = f; d = Vector(tgt) - Vector(loc); hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(loc), d.normalized()); cam.data.dof.focus_distance = (hit[1] - Vector(loc)).length if hit[0] else d.length
        sc.render.filepath = os.path.join(out, k + ".png"); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("SHOT", k, flush=True)


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]), *(sys.argv[2:3] or ["all"]), *(int(a) for a in sys.argv[3:5]))
