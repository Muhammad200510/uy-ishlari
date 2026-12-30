"""GX05 Apex-X: yuqori sifatli detallar (dizayn va o'lchamlar o'zgarmaydi). Faqat car.build() dagi `big` tarmog'idan chaqiriladi."""
import bpy, bmesh, math, numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
from surf import Surf, join, to_object
import prim
from prim import mat, box, cyl, lathe, tube, plate, text, frame, _obj

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ---------------------------------------------------------------- materiallar
def _bump(m, scale, strength, dist, kind="VORONOI"):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links
    c = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexVoronoi" if kind == "VORONOI" else "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = strength; u.inputs["Distance"].default_value = dist
    L.new(c.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])


def forged(n=1024, cnt=5200, seed=5):
    """Kovka karbon: mayda, qirrasi aniq bo'laklar."""
    r = np.random.default_rng(seed); a = np.full((n, n), .012); y, x = np.mgrid[-44:44, -44:44]
    for _ in range(cnt):
        t = r.uniform(0, np.pi); w, h = r.uniform(5, 12), r.uniform(18, 42); c, s = np.cos(t), np.sin(t)
        u, v = x * c + y * s, -x * s + y * c; m = (abs(u) < w) & (abs(v) < h - abs(u) * .4)
        yy, xx = (y + r.integers(n)) % n, (x + r.integers(n)) % n
        a[yy[m], xx[m]] = r.choice([.006, .010, .016, .026, .045]) * (.8 + .2 * np.sin(u[m] * 2.6))
    return np.repeat(a[..., None], 3, 2) * [1, 1.02, 1.05]


def ui_driver():
    im = Image.new("RGB", (1024, 300), (3, 7, 12)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(FONT, s); C, W, G = (40, 200, 240), (225, 235, 240), (95, 115, 128)
    for i in range(40):                                     # tachometr
        x = 40 + i * 23.6; on = i < 27; d.rectangle([x, 22, x + 17, 44 + (8 if i % 5 == 0 else 0)], fill=(235, 60, 40) if i > 33 else C if on else (22, 40, 50))
    for i in range(0, 9): d.text((40 + i * 118, 62), str(i), font=f(20), fill=G, anchor="mm")
    d.text((120, 130), "D", font=f(84), fill=W, anchor="mm"); d.text((120, 200), "MANUAL", font=f(22), fill=G, anchor="mm")
    d.text((860, 118), "680 km", font=f(44), fill=W, anchor="mm"); d.text((860, 158), "MASOFA", font=f(20), fill=G, anchor="mm")
    for x, t, k, c in ((40, "YOQILG'I", .78, W), (400, "BATAREYA", .85, C), (760, "COPV", 1., (90, 150, 255))):
        d.text((x, 252), t, font=f(19), fill=G, anchor="lm"); d.rounded_rectangle([x, 270, x + 224, 282], 6, fill=(22, 36, 46)); d.rounded_rectangle([x, 270, x + 224 * k, 282], 6, fill=c)
    return im


def ui_centre():
    im = Image.new("RGB", (512, 660), (3, 7, 12)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(FONT, s); C, W, G = (40, 200, 240), (225, 235, 240), (95, 115, 128)
    d.rounded_rectangle([22, 92, 490, 470], 16, fill=(10, 20, 28), outline=(30, 60, 74), width=2)
    for k, c in enumerate(((20, 90, 110), (28, 130, 160), C)):  # masofa halqalari
        r = 150 - k * 26
        for a0 in (235, 55): d.arc([256 - r * .8, 281 - r * 1.12, 256 + r * .8, 281 + r * 1.12], a0, a0 + 70, fill=c, width=6)
    d.rounded_rectangle([216, 196, 296, 366], 30, fill=(190, 198, 204)); d.rounded_rectangle([226, 238, 286, 318], 18, fill=(24, 30, 36))
    for x, t in ((78, "OLD"), (196, "ORQA"), (316, "CHAP"), (434, "O'NG")): d.text((x, 446), t, font=f(19), fill=G, anchor="mm")
    d.line([22, 492, 490, 492], fill=(30, 60, 74), width=2)
    for x, t, s in ((100, "21°", "CHAP"), (256, "AUTO", "IQLIM"), (412, "21°", "O'NG")): d.text((x, 540), t, font=f(42), fill=W, anchor="mm"); d.text((x, 582), s, font=f(19), fill=G, anchor="mm")
    for i in range(5): d.rounded_rectangle([40 + i * 90, 620, 110 + i * 90, 632], 6, fill=C if i < 3 else (22, 40, 50))
    return im


def materials(M):
    """car.materials() dan keyin: sirtlar bir-biridan aniq farq qilsin."""
    P = lambda k: M[k].node_tree.nodes["Principled BSDF"].inputs
    p = P("paint"); p["Metallic"].default_value = .10; p["Roughness"].default_value = .38; p["Coat Weight"].default_value = 1; p["Coat Roughness"].default_value = .015
    im = prim.image("carbon_forged_hq", forged())
    for n in M["carbon"].node_tree.nodes:
        if n.type == "TEX_IMAGE": n.image = im
    P("core")["Emission Strength"].default_value *= .12            # soplo ichi: yaltiroq doira emas, xira ko'k chuqurlik
    c = P("carbon"); c["Roughness"].default_value = .30; c["Coat Weight"].default_value = .8; c["Coat Roughness"].default_value = .05
    for k, tint in (("glass", (.70, .74, .75)), ("glassl", (.96, .97, .98)), ("glassd", (.16, .17, .18))):
        nt = M[k].node_tree; fr = next(n for n in nt.nodes if n.type == "FRESNEL"); g = nt.nodes.new("ShaderNodeNewGeometry"); r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs[3].default_value = 1.5; r.inputs[4].default_value = 1 / 1.5; nt.links.new(g.outputs["Backfacing"], r.inputs[0]); nt.links.new(r.outputs[0], fr.inputs[0])   # ichkaridan ham shaffof
        next(n for n in nt.nodes if n.type == "BSDF_TRANSPARENT").inputs[0].default_value = (*tint, 1)
    M["alcantara"] = mat("suede_grey", (.040, .042, .046), 0, .95); P("alcantara")["Sheen Weight"].default_value = .12; _bump(M["alcantara"], 1400, .25, .0004, "NOISE")
    M["hide"] = mat("leather_black", (.032, .032, .034), 0, .42); _bump(M["hide"], 620, .22, .0005)
    M["hide2"] = mat("leather_teal", (.0, .15, .21), 0, .46); _bump(M["hide2"], 620, .22, .0005)
    M["carpet"] = mat("carpet", (.055, .056, .060), 0, 1.); _bump(M["carpet"], 900, .9, .002, "NOISE")
    M["plast"] = mat("plastic_soft", (.045, .046, .048), 0, .62); _bump(M["plast"], 1100, .12, .0003)
    M["thread"] = mat("thread", (.05, .55, .70), 0, .6)
    M["web"] = mat("belt_webbing", (.0, .24, .36), 0, .75); _bump(M["web"], 1500, .3, .0004, "NOISE")
    M["seal"] = mat("rubber_seal", (.010, .010, .010), 0, .55)
    M["nickel"] = mat("logo_dark_nickel", (.035, .037, .042), 1, .16)
    M["silver"] = mat("logo_chrome", (.84, .85, .87), .55, .24)
    M["redlens"] = mat("lens_red", (.16, .002, .002), 0, .08, 1); P("amber")["Emission Strength"].default_value = .10; P("amber")["Base Color"].default_value = (.42, .11, .006, 1); P("amber")["Roughness"].default_value = .15; P("amber")["Coat Weight"].default_value = 1
    M["amberlens"] = mat("lens_amber", (.30, .07, .004), 0, .10, 1)
    M["refl"] = mat("reflector", (.90, .91, .93), 1, .05)
    M["bulb"] = mat("light_reverse", (.9, .94, 1.), emis=.6); M["brake"] = mat("light_brake", (1., .012, .01), emis=5)
    M["mirror"] = mat("mirror_glass", (.88, .90, .92), 1, .01)
    for k, f in (("ui_driver", ui_driver), ("ui_centre", ui_centre)):
        a = np.asarray(f()).astype(np.float32) / 255.; i = bpy.data.images.new(k, a.shape[1], a.shape[0]); q = np.ones((*a.shape[:2], 4), np.float32); q[..., :3] = a[::-1]; i.pixels.foreach_set(q.ravel()); i.pack()
        m = mat(k, (0, 0, 0), 0, .12, .6); nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = i; b = nt.nodes["Principled BSDF"]
        nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6; M[k] = m


# ---------------------------------------------------------------- panel qirralari
def strip(S, prof, nrm):
    """Chegara bo'ylab kesim: prof [(t tashqariga, n yuqoriga)], nrm [(t, n)] normallar."""
    e = S.boundary(); T = np.zeros_like(S.v)
    for i, j in e:
        d = S.v[j] - S.v[i]; L = np.linalg.norm(d)
        if L < 1e-9: continue
        for k in (i, j): T[k] += np.cross(d / L, S.n[k])
    used = sorted({i for q in e for i in q}); mp = {i: k for k, i in enumerate(used)}
    t = T[used]; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; v, n = S.v[used], S.n[used]; K = len(used)
    V = np.vstack([v + t * a + n * b for a, b in prof]); N = np.vstack([t * a + n * b for a, b in nrm]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    F = [[mp[j] + r * K, mp[i] + r * K, mp[i] + (r + 1) * K, mp[j] + (r + 1) * K] for r in range(len(prof) - 1) for i, j in e]
    return Surf(V, N, F)


def fillet(S, d, r=.0015):
    """(yumaloqlangan qirrali teri, ichkariga qaytgan devor)."""
    c = math.sqrt(.5)
    return join(S, strip(S, [(0, 0), (r * c, -r * (1 - c)), (r, -r)], [(0, 1), (c, c), (1, 0)])), strip(S, [(r, -r), (r, -d)], [(1, 0), (1, 0)])


def seal(S, name, m, w=.006, h=.0022):
    if S.f: return to_object(strip(S, [(-w * .55, .0002), (-w * .4, h), (w * .5, h), (w * .9, -.003)], [(-.8, .6), (-.2, 1), (.3, 1), (1, .2)]), name, m)


def thread(name, lines, m, step=.0085, ln=.0055, r=.00055):
    """Choklar: [(nuqtalar, normal funksiyasi yoki vektor)] -> bitta mesh."""
    bm = bmesh.new()
    for P, N in lines:
        P = [Vector(p) for p in P]; acc = 0.
        for a, b in zip(P, P[1:]):
            L = (b - a).length
            if L < 1e-6: continue
            d = (b - a) / L; n = Vector(N).normalized(); s = d.cross(n).normalized(); x = acc
            while x < L:
                c = a + d * x; q = [c - d * ln / 2, c + s * r * 1.5 + n * r, c + d * ln / 2, c - s * r * 1.5 + n * r]
                bm.faces.new([bm.verts.new(p) for p in q]); x += step
            acc = x - L
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    from surf import box_uv
    box_uv(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o["hq_only"] = 1; return o


def screen(name, c, w, h, X, Yv, m):
    """UV 0..1 bo'lgan tekis ekran."""
    c, X, Yv = Vector(c), Vector(X).normalized(), Vector(Yv).normalized(); me = bpy.data.meshes.new(name)
    me.from_pydata([c + X * a * w / 2 + Yv * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); me.materials.append(m)
    u = me.uv_layers.new(name="UVMap 0")
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = q
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# ---------------------------------------------------------------- chiroqlar
def headlight(M, zb2, Y, s):
    for k, (x, y) in enumerate(((.585, 1.965), (.665, 1.89), (.735, 1.80))):
        y = Y(y); z = float(zb2(x, y)); d = Vector((s * .10, 1, -.05)).normalized(); p = Vector((s * x, y - .020, z - .046)); r = .0245
        lathe("headlight_bowl", p, d, [(.007, 0), (.013, .002), (.019, .008), (.0225, .017), (r, .028), (r + .0022, .0285), (r + .0025, .010), (.010, -.004), (.007, -.004)], M["refl"], 36, closed=True)
        lathe("headlight_ring", p, d, [(.0172, .010), (.0172, .0205), (.0192, .0215), (.0196, .010)], M["black"], 36, closed=True)
        lathe("headlight_lens", p, d, [(.0168, .012), (.0168, .0165), (.0148, .0225), (.0097, .0268), (0, .0285)], M["glassl"], 32, 80)
        lathe("headlight_led", p, d, [(.0092, .0100), (.0092, .0125), (.0070, .0140), (0, .0145)], M["white"], 24, 80); lathe("headlight_iris", p, d, [(.0165, .0085), (.0100, .0110), (.0095, .0100), (.0095, .0080)], M["black"], 32)
        lathe("headlight_housing", p, d, [(0, -.022), (.016, -.022), (.018, -.004), (.006, -.003)], M["trim"], 24)
        for a in range(3):                                  # sovitish qovurg'alari
            lathe("headlight_fin", p + d * (-.020 + a * .006), d, [(.017, 0), (.0215, 0), (.0215, .0022), (.017, .0022)], M["alu"], 24, closed=True)


def taillight(M, R, zc, yr):
    for s in (1, -1):
        for k in range(3):
            x = s * (.60 + k * .072); P = [(x, yr(x) + .040, zc + .07 - k * .006), (x + s * .028, yr(x) + .038, zc + .01), (x + s * .012, yr(x) + .042, zc - .05)]
            tube("taillight_pocket", [Vector(p) + Vector((0, .008, 0)) for p in P], .0125, M["redlens"], 18); tube("taillight_claw", P, .0055, M["brake"], 14)["lid"] = "brake"
        x = s * .805; P = [(x, yr(x) + .036, zc + .045), (x + s * .020, yr(x) + .034, zc + .005), (x + s * .008, yr(x) + .038, zc - .045)]     # burilish chirog'i
        tube("indicator_pocket", [Vector(p) + Vector((0, .008, 0)) for p in P], .0115, M["amberlens"], 18); tube("indicator_rear", P, .0050, M["amber"], 14)["lid"] = "ind_r"
        x = s * .66; xs = np.linspace(-.055, .055, 7)       # orqaga yurish chirog'i
        tube("reverse_pocket", [(x + a, yr(x + a) + .046, zc - .088) for a in xs], .0095, M["refl"], 10, 1); tube("reverse_lamp", [(x + a, yr(x + a) + .040, zc - .088) for a in xs], .0055, M["bulb"], 8, 1)["lid"] = "rev"
    xs = np.linspace(-.80, .80, 41)
    tube("taillight_housing", [(x, yr(x) + .050, zc + .084 - .05 * max(0, abs(x) - .55)) for x in xs], .021, M["redlens"], 12, 1)


# ---------------------------------------------------------------- g'ildirak
def tyre(M, c, a, r, R, h, s):
    """Yarim-slik protektor: 4 bo'ylama ariq + V-simon qiya ariqlar (haqiqiy geometriya)."""
    rows = [(R, .80, 0), (R + .012, .97, 0), (R + .020, .985, 0), (R + .024, 1.0, 0), (R + .040, 1.005, 0), (r - .034, .998, 0), (r - .031, .985, 0), (r - .020, .965, 0), (r - .008, .92, 1), (r - .0015, .82, 1), (r, .60, 1), (r, .565, 2), (r - .007, .555, 2), (r - .007, .475, 2), (r, .465, 2), (r, .30, 1), (r, .165, 2), (r - .007, .155, 2), (r - .007, .075, 2), (r, .065, 2), (r, 0, 0)]
    rows += [(q, -b, t) for q, b, t in rows[-2::-1]]
    n = 34; ph = [(0, 0), (.02, 1), (.15, 1), (.17, 0), (.58, 0)]; u, v = Vector((0, 1, 0)), a.cross(Vector((0, 1, 0))); bm = bmesh.new(); G = []
    for q, b, t in rows:
        ring = []
        for k in range(n):
            for f, g in ph:
                th = 2 * math.pi * (k + f + abs(b) * 1.15 * min(1, max(0, (1.0 - abs(b)) * 9))) / n
                rr = q - (.0055 if t == 1 and g and abs(b) > .2 else 0); ring.append(bm.verts.new(c + a * (h * b) + (u * math.cos(th) + v * math.sin(th)) * rr))
        G.append(ring)
    for A, B in zip(G, G[1:]):
        for k in range(len(A)): bm.faces.new((A[k], A[(k + 1) % len(A)], B[(k + 1) % len(A)], B[k]))
    return _obj("tyre", bm, M["rubber"], 28)


def rim_extra(M, c, a, R, h, s, name, logo):
    u, v = Vector((0, 1, 0)), a.cross(Vector((0, 1, 0)))
    pt = lambda t, r, z: c + (u * math.cos(t) + v * math.sin(t)) * r + a * z
    for k in range(20): t = (k + .5) * math.pi / 10; lathe("rim_bolt", pt(t, R - .0135, h * .800), a, [(.0042, 0), (.0042, .0035), (.0030, .0048), (0, .0048)], M["ti"], 6)
    for k in range(5): t = k * math.tau / 5 + .3; lathe("hub_bolt", pt(t, .0505, h * .60), a, [(.0065, 0), (.0065, .009), (.0050, .011), (.0032, .011), (.0032, .006), (0, .006)], M["alu"], 6)
    t = .55; cyl("valve_stem", pt(t, R - .022, h * .70), pt(t, R - .045, h * .80), .0036, M["trim"], seg=10)
    lathe("centre_cap", c, a, [(0, h * .802), (.0325, h * .802), (.0340, h * .785), (.0340, h * .69)], M["black"], 40)
    logo(name, c + a * (h * .802), (0, s, 0), a)


def brake_extra(M, c, a, xd, y, t0):
    R = .205 if y > 0 else .195; O = lambda r, t, z: c + Vector((0, math.cos(t) * r, math.sin(t) * r)) + a * z
    for k in range(36):                                     # shamollatish kanallari
        t = k * math.pi / 18; box("disc_vane", (0, 0, 0), (.026, .0045, .020), M["trim"], 0).data.transform(Matrix.Translation(O(R - .008, t, xd)) @ Vector((1, 0, 0)).rotation_difference(a).to_matrix().to_4x4() @ Matrix.Rotation(0, 4, "X"))
    for q in (-1, 1):
        cyl("caliper_bolt", O(.165, t0 + q * .40, xd + .044), O(.165, t0 + q * .40, xd + .054), .0075, M["alu"], seg=6)
        P = [O(r, t0 + t, xd + q * .024) for r, t in [(.198, x) for x in np.linspace(-.30, .30, 6)] + [(.140, x) for x in np.linspace(.30, -.30, 6)]]
        plate("brake_pad", P, a * (.006 * q), M["heat"], 0)
    tube("brake_line", [O(.215, t0 + .45, xd - .03), O(.19, t0 + .8, xd - .06), O(.10, t0 + 1.2, xd - .09)], .0035, M["seal"], 8)


# ---------------------------------------------------------------- salon
def pad(name, path, nrm, width, sec, M, x0, mid, side, flute=.0035, cells=11):
    """Kesimli yumshoq o'rindiq: path [(y,z)], sec: [(u, chuqurlik)] - yon yostiqlar, chok arig'i va ko'ndalang yo'llar."""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    P = np.array(path); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t /= t[-1]; cs = CubicSpline(t, P); T = np.linspace(0, 1, 45)
    U = np.array([q for q, _ in sec]); D = np.array([q for _, q in sec]); u = np.r_[-U[::-1], U[1:]] if U[0] == 0 else np.r_[-U[::-1], U]; dp = np.r_[D[::-1], D[1:]] if U[0] == 0 else np.r_[D[::-1], D]
    W = PchipInterpolator(np.linspace(0, 1, len(width)), width)(T); V, idx = [], []
    seams = {-1: [], 1: []}
    for k, tt in enumerate(T):
        y, z = cs(tt); dy, dz_ = cs(tt, 1); L = math.hypot(dy, dz_); n = np.array([dz_, -dy]) / L * nrm; e = min(1, tt / .07, (1 - tt) / .07) ** .5; row = []
        for a, b in zip(u, dp):
            f = 0
            if abs(a) < .56: f = flute * (abs(math.sin(math.pi * tt * cells)) ** .5 - .55) * (1 - (abs(a) / .56) ** 8)
            q = (b * (.35 + .65 * e) if b > 0 else b) + f - (1 - e) * .022
            row.append(len(V)); V.append((x0 + a * W[k], y + n[0] * q, z + n[1] * q))
            if abs(abs(a) - .60) < 1e-6 and .06 < tt < .94: seams[1 if a > 0 else -1].append(Vector((x0 + a * W[k], y + n[0] * (q + .0012), z + n[1] * (q + .0012))))
        idx.append(row)
    for tag, m, sel in (("_mid", mid, True), ("", side, False)):
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in V]
        for A, B in zip(idx, idx[1:]):
            for j in range(len(u) - 1):
                if (abs(u[j] + u[j + 1]) / 2 < .575) == sel: bm.faces.new((vs[A[j]], vs[A[j + 1]], vs[B[j + 1]], vs[B[j]]))
        if not sel:
            for r in (idx[0], idx[-1]): bm.faces.new([vs[i] for i in r])
        bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context="VERTS"); o = _obj(name + tag, bm, m, 60)
        # normal yo'nalishi: yostiq tashqariga qarasin
        c = np.array(cs(.5)); dd = np.array(cs(.5, 1)); nn = np.array([dd[1], -dd[0]]) * nrm; s = sum((Vector((0, *nn)).dot(p.normal) * p.area for p in o.data.polygons))
        if sel and s < 0: o.data.flip_normals()
    return seams


SEC = [(0, .010), (.15, .010), (.30, .010), (.45, .010), (.54, .008), (.575, .000), (.60, .002), (.64, .016), (.72, .036), (.81, .050), (.90, .050), (.97, .034), (1.0, .008), (.99, -.03), (.94, -.055)]


def seat(M, x, y, d, back, logo):
    st = []
    c = [(y + .275, .262 + d), (y + .318, .292 + d), (y + .318, .338 + d), (y + .285, .362 + d), (y + .20, .358 + d), (y + .06, .338 + d), (y - .08, .318 + d), (y - .165, .312 + d), (y - .20, .300 + d)]
    s1 = pad("seat_cushion", c, -1, [.215, .225, .23, .225, .21], SEC, M, x, M["hide2"], M["hide"], cells=9)
    b = [tuple(back(0, h, q))[1:] for h, q in ((-.045, .030), (-.01, .050), (.10, .050), (.22, .047), (.34, .046), (.46, .046), (.535, .040), (.562, .010), (.557, -.03))]
    s2 = pad("seat_back", b, 1, [.215, .226, .224, .198, .152, .105], [(u, q * (1.15 if q > .02 else 1)) for u, q in SEC], M, x, M["hide2"], M["hide"], cells=11)
    hd = [tuple(back(0, h, q))[1:] for h, q in ((.556, -.02), (.561, .020), (.586, .038), (.618, .041), (.648, .037), (.664, .012), (.660, -.02))]
    s3 = pad("seat_head", hd, 1, [.088, .092, .086, .070], [(u, q * .35) for u, q in SEC], M, x - math.copysign(.030, x), M["alcantara"], M["hide"], flute=0)
    a = -.42
    for q in (1, -1): cyl("seat_post", back(q * .05, .52, -.01), back(q * .05, .60, -.01), .008, M["alu"], seg=12)
    # karbon qobiq (orqa tomoni ham yopiq)
    box("seat_shell", back(0, .265, -.045), (.47, .035, .62), M["carbon"], .016, (-a, 0, 0), 3, (.58, 1)); box("seat_pan", (x, y + .055, .262 + d), (.44, .47, .06), M["carbon"], .02, (.10, 0, 0), 3)
    for q in (1, -1): box("seat_rail", (x + q * .16, y + .04, .205), (.035, .52, .030), M["steel"], .004)
    N1, N2 = Vector((0, -.05, 1)), Vector((0, math.cos(a), -math.sin(a)))
    for sm, N in ((s1, N1), (s2, N2), (s3, N2)):
        for k in (1, -1):
            for off in (0, .007): st.append(([p + Vector((k * off, 0, 0)) for p in sm[k]], N))
    # 4 nuqtali kamar: bosh suyanchiq ostidan yostiq ustidan pastga
    for q in (1, -1):
        L = [back(q * (.070 if h < .5 else .058), h, dp) for h, dp in ((.572, -.030), (.588, .015), (.560, .056), (.46, .064), (.34, .064), (.22, .065), (.10, .069), (.035, .078))]
        ribbon("belt", L, .044, .0022, M["web"]); box("belt_adjuster", back(q * .070, .40, .068), (.052, .008, .032), M["steel"], .002, (-a, 0, 0))
        p = back(0, .035, .085); ribbon("belt_lap", [Vector((x + q * .205, y - .13, .345 + d)), Vector((x + q * .15, y - .095, .362 + d)), Vector((x + q * .06, y - .085, .366 + d)), Vector((x + q * .015, y - .08, .368 + d))], .042, .0022, M["web"], up=N1)
    lathe("belt_buckle", Vector((x, y - .085, .366 + d)), (0, .25, 1), [(0, 0), (.027, 0), (.029, .004), (.027, .012), (.017, .014), (.016, .011), (0, .011)], M["steel"], 32); lathe("belt_button", Vector((x, y - .082, .377 + d)), (0, .25, 1), [(.014, 0), (.013, .004), (0, .004)], M["caliper"], 24)
    thread("seat_stitch", st, M["thread"])
    from mathutils.bvhtree import BVHTree
    hm = max((o for o in bpy.data.objects if o.name.startswith("seat_head_mid")), key=lambda o: -abs(sum(v.co.x for v in o.data.vertices) / len(o.data.vertices) - x + math.copysign(.030, x))); bv = BVHTree.FromPolygons([v.co for v in hm.data.vertices], [p.vertices[:] for p in hm.data.polygons])
    logo("logo_seat", back(-math.copysign(.030, x), .616, .050), (-1, 0, 0), N2, lambda o, d: bv.ray_cast(o, d)[0])


def ribbon(name, P, w, th, m, up=None):
    P = prim.smooth_path(P, 5); bm = bmesh.new(); R = []; X = Vector((1, 0, 0))
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if up is None: s = X; n = t.cross(X).normalized()
        else: n = up.normalized(); s = n.cross(t).normalized()
        R.append([bm.verts.new(p + s * a * w / 2 + n * b * th / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for A, B in zip(R, R[1:]):
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return _obj(name, bm, m, 30)


def vent(M, x, y, z, w, h):
    box("vent_frame", (x, y, z), (w + .014, .012, h + .014), M["alu"], .004); box("vent_dark", (x, y - .0052, z), (w, .006, h), M["dark"], .002)
    for k in range(4): box("vent_slat", (x, y - .0085, z - h / 2 + (k + .5) * h / 4), (w, .009, .0022), M["trim"], 0, (.45, 0, 0))
    box("vent_tab", (x, y - .013, z), (.008, .008, .010), M["alu"], .002)


def interior(M, Y, dz, logo, roofz):
    z0 = .17; d = dz * .5
    box("tub_floor", (0, Y(.10), z0 + .012), (1.52, 1.45, .02), M["carpet"], .004)
    box("tub_rear", (0, Y(-.66), .55), (1.36, .04, .74 + dz), M["alcantara"], .015, (.12, 0, 0), taper=(.62, 1))
    box("tub_front", (0, Y(.86), .42), (1.40, .04, .50), M["carpet"], .01)
    for s in (1, -1):
        box("tub_sill", (s * .755, Y(.10), .285), (.12, 1.36, .20), M["carbon"], .025, seg=3); box("sill_plate", (s * .755, Y(.12), .3855), (.075, .62, .003), M["alu"], .001)
        text("sill_text", "G'IROT", .045, Matrix.Translation((s * .755, Y(.12), .3872)) @ basis((0, s, 0), (0, 0, 1)), M["cyan"], .001, spacing=1.3)
        box("floor_mat", (s * .36, Y(.38), z0 + .025), (.42, .56, .008), M["carpet"], .003); ribbon("mat_edge", [(s * .36 + a * .21, Y(.38) + b * .28, z0 + .030) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))][:0] or [(s * .36 - .205, Y(.38) - .275, z0 + .030), (s * .36 + .205, Y(.38) - .275, z0 + .030)], .012, .003, M["hide2"], up=Vector((0, 0, 1)))
        plate("kick_panel", [(s * .698, Y(.42), .20), (s * .698, Y(.84), .20), (s * .698, Y(.84), .55), (s * .698, Y(.56), .55)], (s * .01, 0, 0), M["plast"], .003)
    # --- torpeda: yumshoq ustki qism, chok, pastki tizza paneli
    prof = [(Y(.53), .560 + dz), (Y(.512), .585 + dz), (Y(.500), .625 + dz), (Y(.503), .652 + dz), (Y(.520), .676 + dz), (Y(.56), .694 + dz), (Y(.64), .702 + dz), (Y(.74), .700 + dz), (Y(.84), .686 + dz), (Y(.93), .660 + dz), (Y(.90), .48), (Y(.66), .50)]
    xs = np.linspace(-.70, .70, 41); bow = lambda x: .055 * (x / .7) ** 2; bm = bmesh.new(); R_ = []; K = len(prof)
    for x in xs: R_.append([bm.verts.new((x, y - bow(x) * (1 if i < 5 else .6 if i == 5 else .25 if i == 6 else 0), z - (.012 if i < 6 else .045) * max(0, (abs(x) - .5) / .2) ** 1.5 - (.040 * (x / .6) ** 2 if i in (8, 9) else .024 * (x / .6) ** 2 if i == 7 else 0))) for i, (y, z) in enumerate(prof)])
    for A, B in zip(R_, R_[1:]):
        for j in range(K): bm.faces.new((A[j], A[(j + 1) % K], B[(j + 1) % K], B[j]))
    bm.faces.new(R_[0]); bm.faces.new(R_[-1][::-1]); _obj("dashboard", bm, M["hide"], 50)
    ln = lambda i, off: [(x, prof[i][0] - bow(x) * (1 if i < 5 else .6) + off, prof[i][1] + .0012 - .012 * max(0, (abs(x) - .5) / .2) ** 1.5) for x in xs]
    thread("dash_stitch", [(ln(5, 0), (0, -.35, 1)), (ln(5, .008), (0, -.3, 1))], M["thread"])
    face = lambda x: Y(.500) - bow(x)
    tube("dash_light", [(x, face(x) - .001, .643 + dz) for x in np.linspace(-.67, .67, 21)], .0024, M["cyan"], 6, 2)
    box("dash_carbon", (.385, Y(.490) - .012, .607 + dz), (.33, .014, .040), M["carbon"], .005); text("dash_text", "G'IROT", .03, Matrix.Translation((.385, Y(.490) - .0195, .607 + dz)) @ basis((1, 0, 0), (0, -1, 0)), M["chrome"], .001, spacing=1.3)
    for x in (-.625, -.150, .150, .625): vent(M, x, face(x) + .001, .607 + dz, .085 if abs(x) > .5 else .072, .036)
    box("knee_panel", (.385, Y(.60), .462 + dz * .4), (.50, .022, .125), M["hide"], .010, (.32, 0, 0), 3); box("glovebox_gap", (.385, Y(.60) - .0118, .466 + dz * .4), (.408, .002, .098), M["dark"], 0, (.32, 0, 0)); box("glovebox_lid", (.385, Y(.60) - .013, .466 + dz * .4), (.402, .005, .092), M["hide"], .0022, (.32, 0, 0)); box("glovebox_latch", (.385, Y(.60) - .025, .497 + dz * .4), (.060, .006, .012), M["alu"], .002, (.32, 0, 0))
    box("knee_panel", (-.36, Y(.64), .492 + dz * .4), (.46, .022, .070), M["plast"], .008, (.4, 0, 0))
    # --- ekranlar
    n = Vector((0, -math.cos(.12), math.sin(.12))); up = Vector((0, math.sin(.12), math.cos(.12))); c = Vector((-.36, Y(.515), .725 + dz))
    box("screen_driver_bezel", c, (.312, .014, .104), M["black"], .006, (-.12, 0, 0), 3); screen("screen_driver", c + n * .0074, .29, .085, (1, 0, 0), up, M["ui_driver"])
    for i, t in enumerate(("480", "KM/H")): text("cluster_text", t, .040 - i * .025, Matrix.Translation(c + n * .0080 + up * (.004 - i * .025)) @ basis((1, 0, 0), n), M["letter"], .0003)
    a = np.linspace(math.pi, 0, 19); arc = [(-.36 + .182 * math.cos(t) * (1 + .06 * abs(math.sin(2 * t))), .660 + dz + .142 * max(math.sin(t), 0) ** .50) for t in a]; bm = bmesh.new(); Q = []
    for (yy, k) in ((Y(.468), 1.0), (Y(.475), 1.035), (Y(.62), .98), (Y(.62), .93), (Y(.475), .96)): Q.append([bm.verts.new((-.36 + (x + .36) * k, yy, .660 + dz + (z - .660 - dz) * k)) for x, z in arc])
    for A, B in zip(Q, Q[1:] + Q[:1]):
        for j in range(18): bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    _obj("cluster_hood", bm, M["alcantara"], 40)
    n = Vector((0, -math.cos(.25), math.sin(.25))); up = Vector((0, math.sin(.25), math.cos(.25))); c = Vector((0, Y(.47), .598 + dz))
    box("screen_centre_bezel", c, (.186, .014, .236), M["black"], .007, (-.25, 0, 0), 3); screen("screen_centre", c + n * .0074, .17, .22, (1, 0, 0), up, M["ui_centre"])
    text("screen_text", "360° CAM", .019, Matrix.Translation(c + n * .0080 + up * .092) @ basis((1, 0, 0), n), M["letter"], .0003)
    # --- konsol
    box("console", (0, Y(.12), .32), (.205, .98, .235), M["hide"], .028, seg=4); box("console_top", (0, Y(.205), .443), (.165, .56, .016), M["carbon"], .006, (.05, 0, 0), 3)
    zt = lambda y: .4515 + (y - Y(.205)) * .05
    box("armrest", (0, Y(-.20), .452), (.150, .235, .045), M["hide2"], .020, seg=4); thread("console_stitch", [([(q * .066, Y(-.20) + e, .4735) for e in np.linspace(-.095, .095, 12)], (0, 0, 1)) for q in (1, -1)] + [([(q * .0975, Y(.12) + e, .4325) for e in np.linspace(-.44, .42, 20)], (q * .7, 0, .7)) for q in (1, -1)], M["thread"])
    for k in range(4):
        y = Y(.02) + k * .06; lathe("console_knob", (0, y, zt(y)), (0, 0, 1), [(.0205, 0), (.0205, .003), (.0175, .0035), (.0168, .018), (.0150, .020), (.0145, .0185), (0, .0185)], M["alu"], 32); lathe("knob_ring", (0, y, zt(y)), (0, 0, 1), [(.0215, 0), (.0215, .0016), (.0205, .0016)], M["cyan"], 32)
        for q in (1, -1): box("console_toggle", (q * .050, y, zt(y) + .006), (.016, .024, .010), M["alu"], .002, (.25, 0, 0)); box("toggle_base", (q * .050, y, zt(y)), (.026, .036, .004), M["black"], .001)
    y = Y(.345); box("start_guard", (0, y, zt(y) + .001), (.064, .064, .008), M["black"], .004); lathe("start_button", (0, y, zt(y) + .004), (0, 0, 1), [(.021, 0), (.021, .006), (.019, .008), (0, .0075)], M["brake"], 32); lathe("start_ring", (0, y, zt(y) + .004), (0, 0, 1), [(.0245, 0), (.0245, .005), (.0215, .006), (.0212, 0)], M["alu"], 32)
    # --- pedallar
    for x, w in ((-.44, .055), (-.33, .055), (-.25, .042)):
        box("pedal", (x, Y(.72), .29), (w, .010, .10), M["alu"], .004, (-.4, 0, 0), 2); cyl("pedal_arm", (x, Y(.735), .33), (x, Y(.80), .45), .008, M["steel"], seg=10)
        for i in range(2):
            for j in range(4): lathe("pedal_stud", (x + (i - .5) * w * .5, Y(.72) - .004 - (j - 1.5) * -.0085, .29 + (j - 1.5) * .021), (0, -.92, .39), [(.0055, 0), (.0050, .0035), (0, .0035)], M["seal"], 10)
    for s in (1, -1): box("footrest", (s * .36, Y(.80), .27), (.40, .02, .17), M["carpet"], .008, (-.5, 0, 0)); 
    box("footrest_plate", (-.585, Y(.735), .275), (.075, .010, .15), M["alu"], .004, (-.5, 0, 0)); box("footrest_plate", (.36, Y(.775), .275), (.30, .008, .11), M["alu"], .004, (-.5, 0, 0))
    # --- orqa ko'rinish ko'zgusi, shift paneli, soya to'sgichlar
    y = Y(.30); zz = roofz(0, y) - .085; c = Vector((-.0, y, zz)); q = Vector((-.10, -1, -.06)).normalized()
    box("mirror_in", (0, 0, 0), (.215, .022, .058), M["plast"], .010, seg=4).data.transform(Matrix.Translation(c) @ basis((1, 0, 0), q) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    screen("mirror_in_glass", c + q * .0113, .198, .044, basis((1, 0, 0), q).col[0].xyz, basis((1, 0, 0), q).col[1].xyz, M["mirror"])
    cyl("mirror_in_stalk", c - q * .01, (0, y + .055, roofz(0, y + .055) - .004), .008, M["plast"], seg=12); lathe("mirror_in_ball", c - q * .012, -q, [(0, 0), (.013, .004), (.013, .012), (0, .018)], M["plast"], 20)
    y = Y(.09); box("roof_console", (0, y, roofz(0, y) - .044), (.17, .15, .022), M["plast"], .008, (.06, 0, 0), 3)
    for s in (1, -1): lathe("map_light", (s * .045, y, roofz(0, y) - .054), (0, 0, -1), [(.017, 0), (.017, .003), (.014, .004), (0, .003)], M["letter"], 24)
    for k in range(3): box("roof_switch", ((k - 1) * .026, y - .048, roofz(0, y) - .054), (.018, .014, .006), M["black"], .002)
    tube("roll_hoop", [(-.60, Y(-.64), .30), (-.53, Y(-.65), .80 + dz), (-.37, Y(-.655), .958 + dz), (0, Y(-.655), 1.010 + dz), (.37, Y(-.655), .958 + dz), (.53, Y(-.65), .80 + dz), (.60, Y(-.64), .30)], .02, M["carbon"], 16)


def basis(x, z):
    z = Vector(z).normalized(); x = Vector(x); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_4x4()


def yoke(M, Y, dz, logo):
    c = Vector((-.36, Y(.365), .60 + dz)); n = Vector((0, -1, .28)).normalized(); T = Matrix.Translation(c) @ basis((1, 0, 0), n)
    pts = [(-.10, .078), (-.155, .07), (-.175, 0), (-.16, -.075), (-.09, -.092), (0, -.095), (.09, -.092), (.16, -.075), (.175, 0), (.155, .07), (.10, .078)]
    tube("yoke_rim", [T @ Vector((a, b, 0)) for a, b in pts], lambda t: .0165 + .0025 * math.exp(-((min(t, 1 - t) - .19) / .07) ** 2), M["alcantara"], 18, 8)
    for q in (1, -1):
        P = [T @ Vector((q * a, b, 0)) for a, b in ((.118, .0755), (.105, .078))]; cyl("yoke_cap", P[0], P[1] + (P[1] - P[0]) * .3, .0178, M["alu"], seg=20)
        inn = [T @ Vector((q * a, b, .0172)) for a, b in ((.128, .064), (.150, .045), (.158, .005), (.152, -.045), (.132, -.078))]; thread("yoke_stitch", [(prim.smooth_path(inn, 6), n)], M["thread"], .007, .0048)
        box("yoke_spoke", (0, 0, 0), (.115, .040, .016), M["carbon"], .006, seg=3).data.transform(T @ Matrix.Translation((q * .105, 0, 0)))
        plate("shift_paddle", [T @ Vector((q * a, b, -.034)) for a, b in ((.080, .012), (.165, .035), (.172, .085), (.150, .092), (.128, .045), (.080, .040))], T.to_3x3() @ Vector((0, 0, .004)), M["carbon"], .0012); cyl("paddle_arm", T @ Vector((q * .085, .025, -.034)), T @ Vector((q * .050, .010, -.020)), .007, M["alu"], seg=10)
        for k in range(3): lathe("yoke_button", T @ Vector((q * .100, .026 - k * .026, .0085)), n, [(.0088, 0), (.0088, .005), (.0072, .0068), (0, .0062)], (M["cyan"], M["brake"], M["alu"])[k], 20); lathe("yoke_button_ring", T @ Vector((q * .100, .026 - k * .026, .0080)), n, [(.0112, 0), (.0110, .0026), (.0092, .0030), (.0090, 0)], M["black"], 20)
        lathe("yoke_dial", T @ Vector((q * .055, -.060, .002)), n, [(.0135, 0), (.0135, .010), (.0115, .012), (0, .012)], M["alu"], 24)
    cyl("yoke_column", c - n * .01, c - n * .22, .030, M["plast"], seg=28); cyl("yoke_stalk", c - n * .075, c - n * .070 + Vector((-.135, 0, .012)), .0065, M["plast"], seg=12); cyl("yoke_stalk", c - n * .075, c - n * .070 + Vector((.135, 0, .012)), .0065, M["plast"], seg=12)
    lathe("yoke_hub", c - n * .012, n, [(.066, 0), (.066, .012), (.063, .019), (.052, .0235), (.030, .0245), (0, .0245)], M["hide"], 48); lathe("yoke_hub_ring", c - n * .012, n, [(.0672, .008), (.0672, .014), (.0660, .0145), (.0655, .008)], M["alu"], 48)
    logo("logo_yoke", c + n * .0125, (1, 0, 0), n)


def door(M, Y, dz, s):
    """Eshik ichki qoplamasi: qo'l tayanchi, tutqich, cho'ntak, oyna tugmalari, dinamik panjarasi, chok."""
    z = dz; X = lambda a: s * a
    box("door_armrest", (X(.772), Y(.10), .548 + z), (.080, .60, .040), M["hide2"], .018, seg=4); box("door_insert", (X(.8045), Y(.10), .610 + z), (.012, .74, .055), M["alcantara"], .005, seg=3)
    box("door_carbon_insert", (X(.805), Y(.12), .43 + z), (.02, .80, .12), M["carbon"], .012, seg=3); box("door_pocket", (X(.785), Y(-.02), .345 + z), (.035, .46, .085), M["plast"], .012, seg=3)
    tube("door_light", [(X(.788), Y(-.35), .585 + z), (X(.782), Y(.1), .590 + z), (X(.790), Y(.62), .580 + z)], .0026, M["cyan"], 8)
    tube("door_pull", [(X(.800), Y(.30), .500 + z), (X(.765), Y(.285), .500 + z), (X(.755), Y(.22), .500 + z), (X(.765), Y(.155), .500 + z), (X(.800), Y(.14), .500 + z)], .0085, M["alu"], 12)
    box("door_release", (X(.792), Y(.44), .605 + z), (.012, .070, .016), M["alu"], .004)
    for k in range(3): box("window_switch", (X(.768), Y(.24) + k * .034, .5705 + z), (.020, .024, .006), M["black"], .002, (.12, 0, 0))
    c = Vector((X(.8035), Y(.58), .40 + z)); lathe("door_speaker", c, (-s, 0, 0), [(.078, 0), (.078, .010), (.072, .013), (.070, .008), (0, .008)], M["alu"], 40)
    lathe("speaker_mesh", c + Vector((-s * .0065, 0, 0)), (-s, 0, 0), [(.069, 0), (.050, .006), (.022, .009), (0, .0095)], M["dark"], 32)
    for r in (.022, .038, .054): lathe("speaker_ring", c + Vector((-s * .010, 0, 0)), (-s, 0, 0), [(r, 0), (r, .005), (r - .002, .005), (r - .002, 0)], M["alu"], 32, closed=True)
    thread("door_stitch", [([(X(.7335), Y(.10) + e, .5620 + z) for e in np.linspace(-.27, .27, 16)], (-s * .7, 0, .7)), ([(X(.798), Y(.10) + e, .640 + z) for e in np.linspace(-.36, .36, 16)], (-s, 0, 0))], M["thread"])


# ---------------------------------------------------------------- tashqi mayda detallar
def wiper(M, zk, zb2):
    f = lambda x: 1.055 - .33 * x * x; Z = lambda x, y, h: float(zk(x, y)) + h; xs = np.linspace(-.40, .37, 15)
    ribbon("wiper_blade", [(x, f(x), Z(x, f(x), .004)) for x in xs], .004, .009, M["seal"], up=Vector((0, .5, 1))); ribbon("wiper_frame", [(x, f(x) + .002, Z(x, f(x), .012)) for x in xs], .011, .005, M["trim"], up=Vector((0, .5, 1)))
    p = Vector((.30, 1.175, float(zb2(.30, 1.175)) + .004)); q = Vector((-.02, f(-.02), Z(-.02, f(-.02), .022))); lathe("wiper_pivot", p - Vector((0, 0, .008)), (0, .1, 1), [(.019, 0), (.019, .018), (.015, .023), (0, .024)], M["trim"], 24)
    ribbon("wiper_arm", [p + Vector((0, 0, .014)), p.lerp(q, .35) + Vector((0, -.004, .022)), p.lerp(q, .7) + Vector((0, 0, .014)), q], .016, .006, M["trim"], up=Vector((0, .35, 1)))


def floor_bolts(M, Y, zf):
    for s in (1, -1):
        for x, ys in ((.16, 6), (.62, 6)):
            for y in np.linspace(Y(-.62), Y(.78), ys): lathe("floor_bolt", (s * x, y, zf + .0015), (0, 0, -1), [(.010, 0), (.010, .0022), (.006, .0032), (.0035, .0032), (.0035, .001), (0, .001)], M["alu"], 6)
