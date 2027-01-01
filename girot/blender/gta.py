"""GTA V fragment (.yft.xml) eksporti - Sollumz orqali.
python3 gta.py <variant> <chiqish papkasi>     (bpy + Sollumz addon kerak)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, io, math, struct, importlib, collections, numpy as np
from mathutils import Matrix, Vector
from PIL import Image
import car, prim, hq

SZ = "bl_ext.user_default.sollumz_dev"
NAMES = {"gx1_street": "gx1street", "gx1_aero": "gx1aero", "gx05_apex": "gx05apex"}
MASS = {"gx1_street": 1420, "gx1_aero": 1650, "gx05_apex": 1380}
DROP = -.52                                                  # yer = z -0.52 (GTA mashina markazi)
# material -> (shader, bo'yoq qatlami, tekstura)
SH = {
    "paint_primary": ("vehicle_paint1.sps", "PRIMARY", "white"), "rim": ("vehicle_paint1.sps", "WHEEL", "white"),
    "carbon": ("vehicle_generic.sps", "CUSTOM", "carbon"), "rubber": ("vehicle_tire.sps", "CUSTOM", "rubber"),
    "gloss_black": ("vehicle_paint1.sps", "CUSTOM", "white"), "caliper": ("vehicle_paint1.sps", "CUSTOM", "white"),
    "glass_window": ("vehicle_vehglass.sps", "CUSTOM", "glass"), "glass_dark": ("vehicle_vehglass.sps", "CUSTOM", "glassdark"),
    "glass_lens": ("vehicle_vehglass.sps", "CUSTOM", "lens"),
    "alcantara": ("vehicle_interior.sps", "CUSTOM", "white"), "leather_accent": ("vehicle_interior.sps", "INTERIOR_TRIM", "white"),
    "screen": ("vehicle_dash_emissive.sps", "CUSTOM", "white"),
    # GX05 yuqori sifat materiallari (hq.py)
    "ui_driver": ("vehicle_dash_emissive.sps", "CUSTOM", "ui_driver"), "ui_centre": ("vehicle_dash_emissive.sps", "CUSTOM", "ui_centre"),
    "suede_grey": ("vehicle_interior.sps", "CUSTOM", "white"), "leather_black": ("vehicle_interior.sps", "CUSTOM", "white"), "leather_teal": ("vehicle_interior.sps", "INTERIOR_TRIM", "white"),
    "carpet": ("vehicle_interior.sps", "CUSTOM", "white"), "plastic_soft": ("vehicle_interior.sps", "CUSTOM", "white"), "belt_webbing": ("vehicle_interior.sps", "CUSTOM", "white"), "thread": ("vehicle_interior.sps", "CUSTOM", "white"),
    "lens_red": ("vehicle_paint1.sps", "CUSTOM", "white"), "lens_amber": ("vehicle_paint1.sps", "CUSTOM", "white"),
}
NRM = {"leather_black": "leather_n", "leather_teal": "leather_n", "suede_grey": "fabric_n", "carpet": "fabric_n", "belt_webbing": "fabric_n", "plastic_soft": "leather_n"}
LID = {"ind_f": (5, 6), "ind_r": (7, 8), "brake": (9, 10), "rev": (12, 13)}       # GTA chiroq raqamlari: har chiroq o'z vazifasida yonadi
LIGHTS = {"light_cyan": (40, 215, 255), "light_white": (240, 247, 255), "light_red": (255, 26, 20), "light_amber": (255, 140, 20), "nozzle_core": (50, 150, 255), "letter_lit": (235, 245, 255), "light_brake": (255, 20, 14), "light_reverse": (244, 248, 255)}


def dds(path, img, dxt5=False):
    """DXT1/DXT5 + to'liq mip zanjiri."""
    w, h = img.size; lv = []; im = img.convert("RGBA")
    while True:
        b = io.BytesIO(); t = im
        if min(t.size) < 4: break
        t.save(b, "DDS", pixel_format="DXT5" if dxt5 else "DXT1"); lv.append(b.getvalue()[128:])
        im = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.LANCZOS)
    hd = struct.pack("<4s7I44x", b"DDS ", 124, 0xA1007, h, w, len(lv[0]), 0, len(lv))
    hd += struct.pack("<2I4s5I", 32, 4, b"DXT5" if dxt5 else b"DXT1", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    assert len(hd) == 128, len(hd)
    open(path, "wb").write(hd + b"".join(lv))


def normal_map(seed, blur, k, n=256):
    """Takrorlanadigan relyef teksturasi (teri / mato)."""
    f = np.fft.rfft2(np.random.default_rng(seed).normal(size=(n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y)
    h = np.fft.irfft2(f * np.exp(-(q * blur) ** 2) * q, (n, n)); h /= h.std(); dx, dy = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k
    v = np.stack([dx, dy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); return Image.fromarray(np.uint8(v * 127 + 128))


def textures(key, d):
    os.makedirs(d, exist_ok=True); s = lambda c: Image.new("RGBA", (16, 16), c)
    a = hq.forged(512, 1300) if key == "gx05_apex" else prim.carbon_twill()
    r = np.random.default_rng(1).integers(14, 26, (128, 128)).astype(np.uint8)
    T = {"white": (s((255,) * 4), 0), "nrm": (s((128, 128, 255, 255)), 0), "spec": (s((200, 200, 200, 255)), 0),
         "dirt": (s((90, 80, 66, 255)), 0), "rubber": (Image.fromarray(np.stack([r] * 3, -1)), 0),
         "carbon": (Image.fromarray(np.uint8(np.clip(a * 255 * 2.4, 0, 255))), 0),
         "glass": (s((26, 30, 34, 130)), 1), "glassdark": (s((10, 11, 13, 190)), 1), "lens": (s((235, 240, 245, 40)), 1)}
    if key == "gx05_apex":
        T["ui_driver"] = (hq.ui_driver().resize((1024, 256), Image.LANCZOS), 0); T["ui_centre"] = (hq.ui_centre().resize((512, 512), Image.LANCZOS), 0)
        T["leather_n"] = (normal_map(3, 9, .35), 0); T["fabric_n"] = (normal_map(4, 3, .40), 0)
    for n, c in LIGHTS.items():
        if key != "gx05_apex" and n in ("light_brake", "light_reverse"): continue
        T[n] = (s(c + (255,)), 0)
    out = {}
    for n, (im, al) in T.items():
        p = os.path.join(d, f"girot_{n}.dds"); dds(p, im, al); i = bpy.data.images.load(p); i.name = f"girot_{n}.dds"; out[n] = i
    return out


def shader_material(m, T, S):
    name = m.name; col = tuple(m.diffuse_color[:3])
    if name in LIGHTS: fn, layer, tex = "vehicle_lightsemissive.sps", "CUSTOM", name
    else: fn, layer, tex = SH.get(name, ("vehicle_generic.sps", "CUSTOM", "white"))
    n = S.create_shader(fn); n.name = f"{name}_{fn[:-4]}"
    for nd in n.node_tree.nodes:
        if nd.bl_idname == "ShaderNodeTexImage":
            t = {"DiffuseSampler": tex, "BumpSampler": NRM.get(name, "nrm"), "SpecSampler": "spec", "DirtSampler": "dirt"}.get(nd.name)
            if t: nd.image = T[t]; nd.texture_properties.embedded = True
    if layer != "CUSTOM": n.sz_paint_layer = layer
    else:
        c = n.node_tree.nodes.get("matDiffuseColor")
        if c: c.set_vec3((1., 1., 1.) if tex != "white" else col)
    b = n.node_tree.nodes.get("Principled BSDF")             # Blender preview: Sollumz IOR ifodasi Cycles'da qora chiqadi
    if b:
        for l in list(b.inputs["IOR"].links): n.node_tree.links.remove(l)
        b.inputs["IOR"].default_value = 1.45
    e = n.node_tree.nodes.get("emissiveMultiplier")
    if e: e.set("X", .4 if name == "nozzle_core" and "logo_dark_nickel" in bpy.data.materials else {"light_white": 8., "light_red": 5., "letter_lit": 1.5}.get(name, 3.))
    return n


def light_id(o, x):
    if o.get("lid"): return LID[o["lid"]][int(x >= 0)]
    if o.get("part") == "headlight_l": return 1 if x < 0 else 2
    if o.get("part") == "taillight_l": return 3 if x < 0 else 4
    if o.name.startswith("fog_light"): return 11
    return 0


def bone_of(o):
    p = o.get("part", "chassis")
    if p in ("chassis", "exhaust", "thruster", "thruster_v", "headlight_l", "taillight_l", "roof_scoop"): return "bodyshell"
    return p


def lod_mesh(o, ratio, mats, minsize):
    """Obyektning soddalashtirilgan nusxasi (mesh)."""
    if o["maxdim"] < minsize: return None
    if ratio >= 1: me = o.data.copy()
    else:
        me = o.data.copy(); q = bpy.data.objects.new("tmp", me); bpy.context.scene.collection.objects.link(q)
        if me.attributes.get("custom_normal"): me.attributes.remove(me.attributes["custom_normal"])
        n = len(me.polygons)
        if n > 24:
            d = q.modifiers.new("d", "DECIMATE"); d.ratio = ratio
        ev = q.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = bpy.data.meshes.new_from_object(ev)
        bpy.data.objects.remove(q); bpy.data.meshes.remove(me); me = m2; me.set_sharp_from_angle(angle=math.radians(38))
    me.materials.clear(); me.materials.append(mats[o["mat"]]); return me


HID = ("turbo", "exhaust_", "intake_runner", "spring", "copv", "hv_", "motor_fin", "charge_pipe", "lift_", "brake_disc", "disc_vane", "open_", "clam_", "engine_l", "caliper_", "cam360", "thruster_petal")


def ratio0(o):
    """GX05 VERYHIGH: mayda va kam ko'rinadigan detallar yengillashtiriladi; logotip, yozuv, ekran va kuzov terisi to'liq qoladi."""
    n = o.name
    if n.startswith(("logo_", "ui_", "screen", "headlight_l")) or "text" in n: return 1
    if n.startswith("tyre") and "serration" not in n: return .60
    if n.startswith(HID) or n.startswith(("strut", "loom", "hose", "screw", "headlight_rib", "tyre_serration", "bell_bolt", "disc_slot", "motor_fin", "turbo_scroll", "hv_cable", "charge_pipe", "copv_under", "door_pull")): return .50
    return .50 if o["maxdim"] < .15 else 1


AO = {}


def ao_init(src):
    """GX05: butun mashina bo'yicha nur daraxti (soya cho'qqi rangiga yoziladi)."""
    from mathutils.bvhtree import BVHTree
    V, F, n = [], [], 0
    for o in src:
        if "glass" in o["mat"]: continue
        m = o.data; a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); V += a.reshape(-1, 3).tolist(); F += [[i + n for i in p.vertices] for p in m.polygons]; n += len(m.vertices)
    AO["t"] = BVHTree.FromPolygons(V, F); q = (np.arange(14) + .5) / 14; f = np.arange(14) * 2.39996; r = np.sqrt(q)
    AO["d"] = np.c_[r * np.cos(f), r * np.sin(f), np.sqrt(1 - q)]


def ao(me):
    """Har cho'qqi uchun ochiqlik: 1 = ochiq, .45 = chuqur burchak."""
    k = len(me.vertices); co = np.empty(k * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(float); nn = np.empty(k * 3, np.float32); me.vertex_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3).astype(float)
    h = np.where(np.abs(nn[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); u = np.cross(h, nn); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(nn, u); P = co + nn * .003; c = np.zeros(k); ray = AO["t"].ray_cast
    for a, b, z in AO["d"]:
        D = u * a + w * b + nn * z
        for i, (p, d) in enumerate(zip(P.tolist(), D.tolist())):
            x = ray(p, d, .30)[3]
            if x is not None: c[i] += 1 - x / .30
    return np.clip(1 - c / len(AO["d"]) * .85, .45, 1)


def finish(me, o, shift, bone_inv=None):
    A = ao(me) if AO and o["mat"] not in LIGHTS and "glass" not in o["mat"] and not o["mat"].startswith("ui_") else None
    me.transform(shift)
    c = me.color_attributes.new("Color 1", "BYTE_COLOR", "CORNER"); nl = len(me.loops); a = np.ones((nl, 4), np.float32)
    if o["mat"] in LIGHTS:
        vi = np.zeros(nl, int); me.loops.foreach_get("vertex_index", vi); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
        x = co.reshape(-1, 3)[vi, 0]; a[:, 3] = np.where(x < 0, light_id(o, -1), light_id(o, 1)) / 255.
    if A is not None:
        vi = np.zeros(nl, int); me.loops.foreach_get("vertex_index", vi); a[:, :3] = A[vi][:, None]
    c.data.foreach_set("color_srgb", a.ravel())
    for n in ("UVMap 1", "UVMap 2"):
        u = me.uv_layers.new(name=n); b = np.zeros(nl * 2, np.float32); me.uv_layers["UVMap 0"].data.foreach_get("uv", b); u.data.foreach_set("uv", b)


def merge(items, name):
    """items: [(mesh, bone)] -> bitta mesh + vertex group nomlari."""
    obs = []
    for me, b in items:
        o = bpy.data.objects.new("j", me); bpy.context.scene.collection.objects.link(o)
        if b: g = o.vertex_groups.new(name=b); g.add(range(len(me.vertices)), 1., "REPLACE")
        obs.append(o)
    with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs): bpy.ops.object.join()
    obs[0].data.name = name; return obs[0]


def main(key, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module=SZ); I = lambda m: importlib.import_module(SZ + "." + m)
    S, DH, BH, CM, FP, BO = I("ydr.gta5.shader_materials"), I("tools.drawablehelper"), I("tools.blenderhelper"), I("ybn.collision_materials"), I("tools.boundhelper"), I("sollumz_properties")
    ST, LV = BO.SollumType, BO.LODLevel
    info = car.build(key, level=3); name = NAMES[key]; P, dz = info["P"], -.035 if info["C"]["P"] == "GX05" else 0
    src = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in src: o["mat"] = o.data.materials[0].name
    for o in src: o["maxdim"] = max(o.dimensions)
    for o in src: bpy.context.scene.collection.objects.unlink(o)       # depsgraph tez ishlashi uchun
    if key == "gx05_apex": ao_init(src)
    T = textures(key, os.path.join(out, name)); used = sorted({o["mat"] for o in src})
    mats = {n: shader_material(bpy.data.materials[n], T, S) for n in used}
    D = Matrix.Translation((0, 0, DROP)); rf, rr = info["rR"]; Y = info["Y"]; F, R, wf, wr = P["F"], P["R"], P["wf"], P["wr"]

    # ---------- skelet ----------
    big = info["C"]["P"] == "GX05"; xf, xr = (.8675, .8475) if big else (.8355, .8125); tid = Matrix.Identity(4); B = collections.OrderedDict()
    def bone(n, p, par="chassis", rot=None, lim=None): B[n] = (Vector(p) + Vector((0, 0, DROP)) if n != "chassis" else Vector(p), par, rot, lim)
    hg = info["hinge"]; bone("chassis", (0, 0, 0), None); bone("bodyshell", (0, 0, -DROP))
    for n in ("bonnet", "boot"):
        a = math.radians(hg[n][2]); bone(n, hg[n][0], lim=("x", min(a, 0), max(a, 0)))
    for n, w, s in (("door_dside_f", "window_lf", -1), ("door_pside_f", "window_rf", 1)):
        z = Vector(hg[n][1]).normalized(); a = math.radians(hg[n][2])
        bone(n, hg[n][0], rot=z.to_track_quat("Z", "Y").to_matrix(), lim=("z", min(a, 0), max(a, 0))); bone(w, (s * .70, Y(.1), .88 + dz), n)
    bone("windscreen", (0, Y(.75), .90 + dz)); bone("bumper_f", (0, F - .25, .27)); bone("bumper_r", (0, R + .2, .45))
    for s, l in ((-1, "l"), (1, "r")):
        for y, r, x, e in ((wf, rf, xf, "f"), (wr, rr, xr, "r")):
            bone(f"suspension_{l}{e}", (s * .40, y, r)); bone(f"hub_{l}{e}", (s * x, y, r)); bone(f"wheel_{l}{e}", (s * x, y, r))
    for s, n in ((-1, "d"), (1, "p")): bone(f"seat_{n}side_f", (s * .37, Y(-.10), .36 + dz * .5)); bone(f"handle_{n}side_f", (s * .92, Y(-.36), .60 + dz))
    bone("steeringwheel", (-.36, Y(.365), .60 + dz)); bone("engine", (0, Y(-1.05), .60)); bone("overheat", (.2, Y(-1.05), .75)); bone("overheat_2", (-.2, Y(-1.05), .75))
    bone("petrolcap", (.9, wr + .28, .85)); bone("interiorlight", (0, Y(-.1), 1.0 + dz))
    if info["C"]["thrust"]: E = [(s * x, R - .03, .455 + dz) for x in (.335, .52) for s in (-1, 1)]
    else: E = [(s * x, R + .02, .395) for x in (.475, .59) for s in (-1, 1)]
    for i, p in enumerate(E): bone("exhaust" + ("" if i == 0 else f"_{i + 1}"), p)
    for s, l in ((-1, "l"), (1, "r")):
        bone("headlight_" + l, (s * .67, F - .45, .56 + dz)); bone("taillight_" + l, (s * .67, R + .08, .66 + dz)); bone("brakelight_" + l, (s * .5, R + .08, .68 + dz))
        bone(f"indicator_{l}f", (s * .80, wf + .40, .62 + dz)); bone(f"indicator_{l}r", (s * .74, R + .10, .64 + dz)); bone("reversinglight_" + l, (s * .3, R + .05, .55 + dz)); bone("neon_" + l, (s * .9, 0, .10))
    bone("neon_f", (0, wf + .5, .10)); bone("neon_b", (0, wr - .4, .14)); bone("misc_a", (0, R + .2, 1.0))
    arm = bpy.data.armatures.new(name); A = bpy.data.objects.new(name, arm); bpy.context.scene.collection.objects.link(A)
    bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT")
    for n, (p, par, rot, lim) in B.items():
        e = arm.edit_bones.new(n); e.head = (0, 0, 0); e.tail = (0, .05, 0); e.matrix = Matrix.Translation(p) @ (rot.to_4x4() if rot else tid)
        if par: e.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    for n, (p, par, rot, lim) in B.items():
        DH.set_recommended_bone_properties(arm.bones[n])
        if not arm.bones[n].bone_properties.flags:
            for q in ("RotX", "RotY", "RotZ"): arm.bones[n].bone_properties.flags.add().name = q
        if lim:
            c = A.pose.bones[n].constraints.new("LIMIT_ROTATION"); c.owner_space = "LOCAL"
            for ax in "xyz": setattr(c, "use_limit_" + ax, True)
            setattr(c, "min_" + lim[0], lim[1]); setattr(c, "max_" + lim[0], lim[2])
    A.sollum_type = ST.FRAGMENT; dr = BH.create_empty_object(ST.DRAWABLE, name + ".mesh"); dr.parent = A

    # ---------- modellar + LOD ----------
    import time; t0 = time.time()
    LODS = ((LV.VERYHIGH, 1, 0), (LV.HIGH, .38, .02), (LV.MEDIUM, .14, .12), (LV.LOW, .05, .35), (LV.VERYLOW, .02, .75)); rep = {}
    groups = {"skel": [o for o in src if not bone_of(o).startswith("wheel_")], "wheel_lf": [o for o in src if bone_of(o) == "wheel_lf"], "wheel_lr": [o for o in src if bone_of(o) == "wheel_lr"]}
    for g, objs in groups.items():
        holder = None; wh = g != "skel"; sh = Matrix.Translation(-(B[g][0] - Vector((0, 0, DROP)))) if wh else D; done = {}
        for lv, ratio, ms in LODS:
            it = []
            for o in objs:
                if o.get("hq_only") and lv != LV.VERYHIGH: continue
                m = lod_mesh(o, 1 if o.name.startswith("logo_") and lv in (LV.VERYHIGH, LV.HIGH) and big else ratio0(o) if big and lv == LV.VERYHIGH else max(ratio, .10) if wh else ratio, mats, min(ms, .3) if wh else ms)
                if m and len(m.polygons): finish(m, o, sh); it.append((m, None if wh else bone_of(o)))
            j = merge(it, f"{g}_{lv.name.lower()}"); done[lv] = j; rep[g, lv.name] = sum(len(p.vertices) - 2 for p in j.data.polygons)
        holder = done[LV.VERYHIGH]; holder.name = g + ".model"; holder.sollum_type = ST.DRAWABLE_MODEL; holder.parent = dr
        # barcha LODlarda material va guruh indekslari bir xil bo'lishi kerak
        slots = [m.name for m in holder.data.materials]; vg = [x.name for x in holder.vertex_groups]
        for lv, j in done.items():
            if j is not holder:
                loc = [m.name for m in j.data.materials]; mp = np.array([slots.index(n) for n in loc]); mi = np.zeros(len(j.data.polygons), int); j.data.polygons.foreach_get("material_index", mi)
                gm = {x.index: vg.index(x.name) for x in j.vertex_groups}
                w = collections.defaultdict(list)
                for v in j.data.vertices:
                    for q in v.groups: w[gm[q.group]].append(v.index)
                me = j.data; me.materials.clear()
                for n in slots: me.materials.append(bpy.data.materials[n])
                me.polygons.foreach_set("material_index", mp[mi])
                if w:
                    for x in list(j.vertex_groups): j.vertex_groups.remove(x)
                    for n in vg: j.vertex_groups.new(name=n)
                    for k, idx in w.items(): j.vertex_groups[k].add(idx, 1., "REPLACE")
            holder.sz_lods.get_lod(lv).mesh = j.data; j.data.use_fake_user = True
            if j is not holder: bpy.data.objects.remove(j)
        holder.sz_lods.active_lod_level = LV.VERYHIGH
        if wh: BH.add_child_of_bone_constraint(holder, A, g); holder.sollumz_is_physics_child_mesh = True
        else: BH.add_armature_modifier(holder, A)

    print("LOD_S", round(time.time() - t0), flush=True)
    # ---------- kolliziya ----------
    comp = BH.create_empty_object(ST.BOUND_COMPOSITE, name + ".col"); comp.parent = A
    names = [m.name for m in CM.collisionmats]; cache = {}
    def cmat(n):
        if n not in cache: cache[n] = CM.create_collision_material_from_index(names.index(n))
        return cache[n]
    import bmesh
    def hull(b, pts, m, mass, glass=False, dec=.12):
        bm = bmesh.new(); inv = arm.bones[b].matrix_local.inverted()
        seen = set()
        for p in pts:
            k = tuple(np.round(np.array(p) / .03).astype(int))
            if k in seen: continue
            seen.add(k); bm.verts.new(inv @ (Vector(p) + Vector((0, 0, DROP))))
        r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=.16, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(b + ".col"); bm.to_mesh(me); bm.free(); me.materials.append(cmat(m))
        o = BH.create_blender_object(ST.BOUND_GEOMETRY, b + ".col", me); o.parent = comp; BH.add_child_of_bone_constraint(o, A, b); o.child_properties.mass = mass
        if b not in ("bodyshell",): pass
        for f in ("vehicle_not_bvh", "vehicle_bvh"): setattr(o.composite_flags1, f, True)
        for f in ("map_weapon", "map_dynamic", "map_cover", "map_vehicle", "vehicle_not_bvh", "vehicle_bvh", "vehicle_box", "ped", "ragdoll", "animal", "animal_ragdoll", "object", "projectile", "explosion", "forklift_forks", "test_weapon", "test_camera", "test_ai", "test_script", "test_vehicle_wheel"):
            setattr(o.composite_flags2, f, True)
        o.child_properties.shattermap_mode = "MANUAL_NO_SHATTERMAP" if glass else "NO"
        arm.bones[b].sollumz_use_physics = True; return o
    pts = lambda *pre: [tuple(v.co) for o in src if o.name.startswith(pre[0]) and (len(pre) < 2 or o.get("part") == pre[1]) for v in o.data.vertices]
    Mk = MASS[key]; bs = pts("body_shell") + pts("floor_panel")
    for i, (a, b_) in enumerate(((F, wf - .45), (wf - .45, wr + .45), (wr + .45, R))):
        hull("chassis", [(x, y, max(z, .17)) for x, y, z in bs if b_ - .03 <= y <= a + .03 and (i == 1 or abs(x) < .70 or z > .62)], "CAR_METAL", Mk * (.18, .34, .20)[i])
    hull("chassis", pts("roof_panel") + pts("pillar_shell"), "CAR_METAL", Mk * .02)
    for b, pre, m, ms, gl in (("bonnet", "bonnet_skin", "CAR_METAL", 12, 0), ("boot", "boot_skin", "CAR_METAL", 18, 0), ("door_dside_f", "door_skin", "CAR_METAL", 22, 0), ("door_pside_f", "door_skin", "CAR_METAL", 22, 0),
                              ("window_lf", "side_glass", "CAR_GLASS_WEAK", 3, 1), ("window_rf", "side_glass", "CAR_GLASS_WEAK", 3, 1), ("windscreen", "windscreen_glass", "CAR_GLASS_MEDIUM", 8, 1),
                              ("bumper_f", "bumper_f_skin", "CAR_PLASTIC", 12, 0), ("bumper_r", "bumper_r_skin", "CAR_PLASTIC", 12, 0), ("misc_a", "rear_wing" if key == "gx1_aero" else "split_wing" if big else "ducktail", "CAR_PLASTIC", 6, 0)):
        hull(b, pts(pre, b), m, ms, gl)
    for s, l in ((-1, "l"), (1, "r")):
        for y, r, x, w, e in ((wf, rf, xf, .265, "f"), (wr, rr, xr, .345, "r")):
            a = np.arange(20) * math.pi / 10
            hull(f"wheel_{l}{e}", [(s * x + q * w / 2, y + math.cos(t) * r, r + math.sin(t) * r) for t in a for q in (-1, 1)], "RUBBER", 24)
    A.fragment_properties.lod_properties.unbroken_cg_offset = (0, 0, -.10)
    ph = arm.bones
    for b in ("window_lf", "window_rf", "windscreen"): ph[b].group_properties.strength = 20
    for b in ("chassis", "wheel_lf", "wheel_rf", "wheel_lr", "wheel_rr"): ph[b].group_properties.strength = -1
    ph["chassis"].sollumz_use_physics = True

    for o in src: bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True); bpy.context.view_layer.update()
    os.makedirs(out, exist_ok=True)
    for o in bpy.data.objects: o.select_set(False)
    A.select_set(True); bpy.context.view_layer.objects.active = A
    import time; t0 = time.time(); r = bpy.ops.sollumz.export_assets(directory=out); print("EXPORT_S", round(time.time() - t0))
    for im in bpy.data.images: 
        if im.source == "FILE" and not im.packed_file: im.pack()
    v = getattr(A, "vehicle_render_preview", None)
    if v: setattr(v, "body_color_1", {"gx1_street": (.012, .075, .21), "gx1_aero": (.085, .09, .10), "gx05_apex": (.70, .71, .72)}[key]); setattr(v, "body_color_4", (.05, .05, .057))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + "_sollumz.blend"), compress=True)
    print("EXPORT", r, "bones", len(arm.bones), "tris", rep)


if __name__ == "__main__": main(sys.argv[1], os.path.abspath(sys.argv[2]))
