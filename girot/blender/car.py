"""Uchala G'IROT modelini yig'ish. Har obyektda ob["part"] = GTA V bone nomi."""
import bpy, math, contextlib, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
import shape
from surf import *
from prim import *
import prim, hq, hq2, hq3, brand

GAP = .0028
CY = (.02, .75, 1.)

VARIANTS = {
    "gx1_street": dict(P="GX1", title="GX1 STREET", thrust=False, engine="I4", wing="duck", skirt=False, rR=(.342, .358)),
    "gx1_aero": dict(P="GX1", title="GX1 AERO-THRUST", thrust=True, engine="I4", wing="aero", skirt=True, rR=(.342, .358)),
    "gx05_apex": dict(P="GX05", title="GX05 APEX-X", thrust=True, engine="V8", wing="split", skirt=True, rR=(.345, .362)),
}


@contextlib.contextmanager
def part(name, **kw):
    a = set(bpy.data.objects)
    yield
    for o in set(bpy.data.objects) - a:
        if "part" not in o:
            o["part"] = name
            for k, v in kw.items(): o[k] = v


def materials(key):
    prim.MATS.clear()
    f = image("carbon_forged", carbon_forged()); t = image("carbon_twill", carbon_twill())
    M = {}
    if key == "gx1_street": M["paint"] = mat("paint_primary", (.012, .075, .21), .75, .3, 1, flake=.25)
    elif key == "gx1_aero": M["paint"] = mat("paint_primary", (.085, .09, .10), .85, .32, 1, flake=.25)
    else: M["paint"] = mat("paint_primary", (.70, .71, .72), .12, .30, .35, flake=.08)
    M["carbon"] = mat("carbon", tex=f if key == "gx05_apex" else t, rough=.36, coat=.55, bump=.05); M["carbon"].node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .10
    M["black"] = mat("gloss_black", (.006, .006, .007), 0, .12, 1)
    M["trim"] = mat("trim_black", (.012, .012, .013), 0, .55)
    M["dark"] = mat("void_dark", (.004, .004, .004), 0, .9)
    M["glass"] = mat("glass_window", (.30, .33, .35), alpha=.35)
    M["glassl"] = mat("glass_lens", (.93, .95, .97), alpha=.12)
    M["glassd"] = mat("glass_dark", (.10, .11, .12), alpha=.6)
    M["chrome"] = mat("chrome", (.82, .84, .86), 1, .06)
    M["badge"] = mat("badge_silver", (.80, .82, .85), .35, .28, .5)
    M["decal"] = mat("decal_silver", (.62, .64, .67), 0, .35)
    M["letter"] = mat("letter_lit", (.9, .95, 1.), emis=1.3)
    M["alu"] = mat("aluminium", (.55, .56, .58), 1, .28)
    M["steel"] = mat("steel", (.36, .36, .37), 1, .35)
    M["ti"] = mat("titanium", (.46, .41, .38), 1, .25)
    M["tiblue"] = mat("titanium_blued", (.16, .20, .52), 1, .22)
    M["rubber"] = mat("rubber", (.011, .011, .011), 0, .72)
    M["rtext"] = mat("rubber_text", (.10, .10, .10), 0, .6)
    M["rim"] = mat("rim", (.05, .052, .057), .9, .28, .6)
    M["disc"] = mat("brake_disc", (.13, .13, .135), .6, .42)
    M["caliper"] = mat("caliper", (.0, .42, .62), .2, .3, 1)
    M["cyan"] = mat("light_cyan", CY, emis=5)
    M["core"] = mat("nozzle_core", (.03, .35, 1.), emis=3)
    M["white"] = mat("light_white", (.85, .93, 1.), emis=14)
    M["red"] = mat("light_red", (1., .012, .01), emis=7)
    M["amber"] = mat("light_amber", (1., .25, .01), emis=1.5)
    M["screen"] = mat("screen", (.02, .28, .45), emis=.55)
    M["leather"] = mat("alcantara", (.022, .023, .026), 0, .85)
    M["leather2"] = mat("leather_accent", (.0, .22, .30) if key != "gx1_street" else (.30, .12, .05), 0, .5)
    M["heat"] = mat("heat_shield", (.62, .47, .20), 1, .33)
    M["tank"] = mat("copv", (.018, .020, .024), .1, .28, 1)
    M["orange"] = mat("hv_cable", (.85, .20, .01), 0, .45)
    M["batt"] = mat("battery", (.10, .11, .12), .7, .4)
    if key == "gx05_apex": hq.materials(M); hq2.materials(M); hq3.materials(M)
    return M


def build(key, level=4):
    C = VARIANTS[key]; P = getattr(shape, C["P"]); M = materials(key); big = C["P"] == "GX05"
    F, R, wf, wr = P["F"], P["R"], P["wf"], P["wr"]
    G = shape.GX1
    Y = lambda y: float(np.interp(y, [G["R"], G["wr"], 0, G["wf"], G["F"]], [R, wr, 0, wf, F]))
    dz = -.035 if big else 0.
    yp = lambda L: [(Y(a), b + dz) for a, b in L]            # yon kontur (y,z)
    tp = lambda L: [(a, Y(b)) for a, b in L]                 # ustki kontur (x,y)
    rf, rr = C["rR"]
    B, K = shape.body(P, level), shape.canopy(P, level)
    brand.PLACED.clear(); brand.DETAIL = 1. if level >= 4 else .3; g_ = GAP + (.0015 if big else 0)       # GX05: qirra yumaloqlash uchun zaxira
    ob = lambda s, n, m, sharp=False: to_object(s, n, M[m], sharp=sharp) if s.f else None

    # --- balandlik maydonlari: gumbaz va kuzov kesishuvi ---
    def height(S, lim):
        q = S.n[:, 2] > lim; v = S.v[q]
        k = np.round(v[:, :2] / .004).astype(int); _, i = np.unique(k, axis=0, return_index=True); v = v[i]
        L = LinearNDInterpolator(v[:, :2], v[:, 2], fill_value=-1); return lambda x, y: L(x, y)
    zk, zb = height(K, .02), height(B, .15)
    zb2 = NearestNDInterpolator(B.v[B.n[:, 2] > .15][:, :2], B.v[B.n[:, 2] > .15][:, 2])
    _, B = B.split(lambda v: np.where(v[:, 2] > .5, zk(v[:, 0], v[:, 1]) - v[:, 2], -1) * -1 - .004)
    K, _ = K.split(lambda v: zb2(v[:, 0], v[:, 1]) - v[:, 2] - .012)
    K = K if K.v[:, 2].max() > .9 else _

    def surf_z(x, y): return float(max(zb2(x, y), zk(x, y)))
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([tuple(p) for p in B.v], B.f)

    def on(o, d):
        h = bv.ray_cast(Vector(o), Vector(d)); return h[0], h[1]

    # --- g'ildirak arkalari ---
    for y, r in ((wf, rf), (wr, rr)):
        q = r + (.034 if y > 0 else .036); xi = .765 if big else .735
        _, B = B.split(lambda v: np.maximum(np.hypot(v[:, 1] - y, v[:, 2] - r) - q, np.where((v[:, 2] > .45) & (v[:, 1] > 0), xi, .46) - np.abs(v[:, 0])))
        for s in (1, -1):
            with part("chassis"):
                a = np.linspace(-.35, math.pi + .35, 40)
                V, FF = [], []
                for t in a: V += [(s * (xi - .015 if y > 0 else .47), y + math.cos(t) * q, r + math.sin(t) * q), (s * .93, y + math.cos(t) * q, r + math.sin(t) * q)]
                for i in range(len(a) - 1): FF.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
                V = np.array(V); V[:, 2] = np.minimum(V[:, 2], [zb2(p[0], p[1]) - .012 for p in V])
                ob(Surf(V, np.zeros_like(V), FF), "arch_liner", "dark", True)

    def cut(S, f, d=.018, other=True):
        """Panel yorig'i: (ichki panel, qolgan qism) + ikkala qirra."""
        a, _ = S.split(lambda v: f(v) + g_); _, b = S.split(lambda v: f(v) - g_)
        return a, b

    def opening(S, f, depth, back, rim="black", kind="chassis", holes=()):
        a, b = S.split(f); w = a.rim(depth)
        for hx, hz, hr in holes: _, w = w.split(lambda v: np.hypot(np.abs(v[:, 0]) - hx, v[:, 2] - hz) - hr)
        with part(kind):
            ob(w, "open_rim", rim, True)
            if back: ob(a.offset(depth), "open_back", back)
        return a, b

    def closed(S, name, m, d=.016):                         # panel + qaytma qirra
        if big and S.f:
            sk, wl = hq.fillet(S, d); ob(sk, name, m); ob(wl, name + "_edge", m); return
        ob(S, name, m); ob(S.rim(d), name + "_edge", m, True)

    # ================= KUZOV =================
    zl = table({R: .43 + dz, R + .25: .40 + dz, wr - .42: .30, wr + .42: .235, 0: .225, wf - .42: .225, wf + .42: .20, F: .195 + dz * .7})
    low, B = B.split(lambda v: v[:, 2] - zl(v[:, 1]))
    floor, sill = low.split(lambda v: .35 + v[:, 2] * 0 + (v[:, 2] - .02) * 0 - (np.interp(v[:, 1], [R, wr - .3, F], [.40, .155, .155]) - v[:, 2]) - .35)
    holes = [(s * x, y, .052) for s in (1, -1) for x, y in ((.42, wf + .42), (.20, wr - .24), (.38, wr - .24))] + [(s * .33, Y(-.30), .148) for s in (1, -1)]
    if C["thrust"]:
        for hx, hy, hr in holes: _, floor = floor.split(lambda v: np.hypot(v[:, 0] - hx, v[:, 1] - hy) - hr)
    if big:                                                 # tag panelining cheti soplo ichiga kirib turardi
        for hx in (.335, .52): _, floor = floor.split(lambda v: np.where(v[:, 1] < R + .40, np.hypot(np.abs(v[:, 0]) - hx, v[:, 2] - .455 - dz) - .086, 1.))
    with part("chassis", panel="floor"): closed(floor, "floor_panel", "carbon", .012)
    if big:
        for hx in (.335, .52): _, sill = sill.split(lambda v: np.where(v[:, 1] < R + .40, np.hypot(np.abs(v[:, 0]) - hx, v[:, 2] - .455 - dz) - .086, 1.))
    with part("chassis"): closed(sill, "side_sill", "carbon", .03)

    if big:                                                 # soplo va egzoz uchun haqiqiy teshik (kuzov ichidan ko'rinmasin)
        for hx, hz, hr in [(.335, .455 + dz, .086), (.52, .455 + dz, .086), (.045, .425 + dz, .0425), (.135, .425 + dz, .0425)]:
            _, B = B.split(lambda v: np.where(v[:, 1] < R + .40, np.hypot(np.abs(v[:, 0]) - hx, v[:, 2] - hz) - hr, 1.))
    # orqa fasad: chuqur qora panel
    rz = [(-.1, .47 + dz), (.80, .47 + dz), (.865, .60 + dz), (.82, .735 + dz), (.60, .765 + dz), (-.1, .775 + dz)]
    _, B = opening(B, front(rz, .012, -R - .5, -1), .055, "satin" if big else "black", "carbon", "bumper_r", [(.335, .455 + dz, .083), (.52, .455 + dz, .083), (.045, .425 + dz, .040), (.135, .425 + dz, .040)] if big else ())
    # oldingi havo kirishlari
    for q, d in (([(-.1, .185), (.36, .185), (.41, .235), (.34, .285), (-.1, .295)], .10), ([(.47, .195), (.70, .20), (.735, .30), (.69, .325), (.52, .275)], .09)):
        q = [(a, b + dz * .85) for a, b in q]
        a, B = opening(B, front(q, .012, wf + .35), d, "dark", "carbon", "bumper_f")
        if big:
            with part("bumper_f"): hq2.hexmesh("intake_mesh", a.offset(d - .022), 1, M["mesh"])
        with part("bumper_f"):                              # panjara lamellari
            x0, x1 = max(q[0][0], 0) - .02, max(p[0] for p in q); zz = [p[1] for p in q]
            for s in ((1, -1) if q[0][0] > 0 else (1,)):
                for z in np.linspace(min(zz) + .03, max(zz) - .025, 3):
                    xs = np.linspace(x0 if q[0][0] > 0 else -x1, x1, 9)
                    pts = []
                    for x in xs:
                        h, _n = on((s * x, F + 1, z), (0, -1, 0))
                        yy = float(F - P["bow"][0] * abs(x) ** 2.2 - .02)
                        pts.append((s * x, yy - .055, z))
                    tube("grille_bar", pts, .005, M["trim"], 6, 3)

    # yon havo kirishi (dvigatel sovutish) va old qanot orqasidagi jabra
    si = yp([(-.60, .33), (-.885, .36), (-.90, .50), (-.80, .655), (-.66, .70), (-.585, .60)])
    a, B = opening(B, side(si, .014, .6), .13, "dark", "carbon")
    with part("chassis"):
        if big: hq2.hexmesh("intake_mesh", a.offset(.085), 0, M["mesh"])
        for s in (1, -1):
            box("intake_blade", (s * .905, Y(-.73), .50 + dz), (.075, .030, .33), M["carbon"], .008, (math.radians(-14), 0, s * .22))
    fv = yp([(.93, .36), (.875, .36), (.86, .62), (.895, .665), (.945, .60)])
    a, B = opening(B, side(fv, .008, .6), .07, "dark", "carbon")
    if big:
        with part("chassis"): hq2.hexmesh("intake_mesh", a.offset(.040), 0, M["mesh"], .016, .0024)
    if big:                                                 # old qanot ustidagi teshiklar
        for k in range(3):
            yy = wf + .13 - k * .11
            _, B = opening(B, top([(.70, yy), (.86, yy - .035), (.86, yy - .075), (.70, yy - .04)], .006, .6), .05, "dark", "carbon")
    # faralar
    hl = tp([(.46, 2.045), (.62, 2.03), (.80, 1.86), (.885, 1.62), (.875, 1.545), (.80, 1.70), (.64, 1.915), (.47, 1.985)])
    a, B = opening(B, top(hl, .008, .32), .075 if big else .055, "black", "black", "headlight_l")
    with part("headlight_l"):
        ob(a.offset(.004), "headlight_glass", "glassl")
        if big: hq3.frit("headlight_frit", a, M["black"], .005, .0046)
        drl, _ = a.offset(.030).split(top(tp([(.45, 2.045), (.62, 2.03), (.80, 1.86), (.885, 1.62), (.875, 1.60), (.785, 1.845), (.61, 2.012), (.45, 2.027)]), .0, .3))
        ob(drl, "headlight_drl", "cyan" if key != "gx1_street" else "white")
        if big:
            ind, _ = a.offset(.034).split(top(tp([(.74, 1.790), (.80, 1.708), (.835, 1.650), (.83, 1.632), (.79, 1.690), (.735, 1.772)]), .0, .3))
            o = ob(ind, "indicator_front", "amber")
            if o: o["lid"] = "ind_f"
        if big: hq2.headlight(M, Y, zb2)
        for s in (1, -1):
            if big: hq.headlight(M, zb2, Y, s); continue
            for x, y in ((.585, 1.965), (.665, 1.89), (.735, 1.80)):
                y = Y(y); z = float(zb2(x, y)); d = Vector((s * .10, 1, -.05))
                p = Vector((s * x, y - .012, z - .040))
                box("headlight_module", p, (.055, .05, .030), M["trim"], .006)
                lathe("headlight_lens", p + Vector((0, .022, .003)), d, [(.0125, 0), (.0125, .006), (.008, .010), (0, .011)], M["white"], 20)
                lathe("headlight_ring", p + Vector((0, .022, .003)), d, [(.0135, 0), (.0135, .009), (.017, .009), (.017, 0)], M["chrome"], 20)
    # kapot (bonnet)
    bo = tp([(-.1, 1.93), (.36, 1.90), (.50, 1.72), (.545, 1.40), (.535, 1.16), (.48, 1.10), (-.1, 1.20)] if not big else [(-.1, 1.93), (.34, 1.90), (.47, 1.72), (.52, 1.40), (.52, 1.20), (.44, 1.16), (-.1, 1.28)])
    bonnet, B = cut(B, top(bo, .02, .35)); bonnet0 = bonnet
    with part("bonnet"):
        v1 = tp([(.12, 1.62), (.37, 1.56), (.43, 1.36), (.38, 1.33), (.14, 1.44)] if not big else [(.09, 1.70), (.34, 1.62), (.43, 1.36), (.40, 1.31), (.11, 1.46)])
        a, bonnet = opening(bonnet, top(v1, .012, .35), .045, "dark", "carbon", "bonnet")
        if big: hq2.hexmesh("vent_mesh", a.offset(.034), 2, M["mesh"], .016, .0024)
        for s in (1, -1):
            for t in (.25, .5, .75):
                x = .25; y = Y(1.60) * (1 - t) + Y(1.38) * t; z = float(zb2(x, y))
                box("hood_louvre", (s * x, y, z - .014), (.24, .045, .004), M["carbon"], .0015, (.5, 0, 0))
        closed(bonnet, "bonnet_skin", "paint"); ob(bonnet.offset(.016).flipped(), "bonnet_inner", "carbon")
    # dvigatel qopqog'i (boot)
    bt = tp([(-.1, -.60), (.80, -.60), (.60, -1.02), (.60, -1.80), (.54, -1.97), (-.1, -2.0)])
    ft = top(bt, .02, .4)
    boot, B = cut(B, ft)
    with part("boot"):
        closed(boot, "boot_skin", "paint"); ob(boot.offset(.016).flipped(), "boot_inner", "carbon")
    # eshiklar
    dr = yp([(.80, .275), (.845, .52), (.80, .95), (-.50, .95), (-.50, .62), (-.545, .275)])
    fd = side(dr, .02, .45)
    door, B = cut(B, fd)
    # bamperlar
    fb = lambda v: np.maximum(v[:, 2] - (.345 + dz + .12 * (v[:, 1] - wf)), (wf + .1) - v[:, 1])
    bf, B = cut(B, fb)
    with part("bumper_f"): closed(bf, "bumper_f_skin", "paint")
    fr_ = lambda v: np.maximum(v[:, 2] - (.70 + dz) - .25 * (v[:, 1] - R) * 0, v[:, 1] - (wr - .1))
    br, B = cut(B, fr_)
    with part("bumper_r"): closed(br, "bumper_r_skin", "paint")
    # tom osti pastki panel: ikkilamchi rangli yelka
    with part("chassis"): closed(B, "body_shell", "paint", .02)

    # ================= KABINA =================
    c = P["can"]; xr = table(c["xr"]); sx = lambda v: (np.abs(v[:, 0]) - xr(v[:, 1]))
    yB = Y(-.76); yW = Y(.24)
    rear, K = cut(K, lambda v: v[:, 1] - yB)
    ws, K = cut(K, lambda v: np.maximum(sx(v) + .025, yW - v[:, 1]))
    roof, K = cut(K, lambda v: sx(v) - .004)
    fdc = poly_sdf(yp([(.80, .5), (.80, 1.4), (-.50, 1.4), (-.50, .5)]), 0)
    dc, K = cut(K, lambda v: fdc(v[:, 1], v[:, 2]))
    with part("chassis"):
        closed(K, "pillar_shell", "black", .02)
        if big:
            a, roof = opening(roof, top([(-.1, Y(.16)), (.15, Y(.13)), (.12, Y(-.12)), (-.1, Y(-.16))], .015, .6), .05, "dark", "carbon", "roof_scoop")
        closed(roof, "roof_panel", "carbon", .02); ob(roof.offset(.03).flipped(), "roof_liner", "alcantara" if big else "leather")
        if big: ob(K.offset(.024).flipped(), "pillar_liner", "alcantara")
    with part("windscreen"):
        fw = lambda v: np.maximum(sx(v) + .055, yW + .035 - v[:, 1])
        g, fr1 = ws.split(fw); ob(g.offset(.002), "windscreen_glass", "glass"); ob(fr1, "windscreen_frit", "black")
        if big: hq.seal(ws, "windscreen_seal", M["seal"], .007); ob(fr1.offset(.004).flipped(), "windscreen_frit_in", "trim")
    # yon oyna eshik ichida
    zbelt = lambda y: zb2(np.interp(y, [0, 1], [.80, .80]) * np.ones_like(y), y)
    fgl = lambda v: np.maximum.reduce([-(sx(v) - .035), v[:, 1] - Y(.70), Y(-.45) - v[:, 1], K_low(v)])
    base = dc.v[:, 2].min()
    def K_low(v): return (np.interp(v[:, 1], [Y(-.5), Y(.8)], [.765 + dz, .725 + dz]) - v[:, 2])
    gl, dfr = dc.split(fgl)

    # ================= ESHIK (o'ng/chap) =================
    for s, dn, wn in ((-1, "door_dside_f", "window_lf"), (1, "door_pside_f", "window_rf")):
        half = lambda S: S.split(lambda v: -s * v[:, 0])[0]
        with part(dn):
            D, W = half(door), half(dfr); D0 = D
            if big: D, wall_ = hq.fillet(D, .045)
            # eshik terisi: yuqori rang + pastki karbon qanot
            up, lo = D.split(lambda v: (.40 + dz - .06 * v[:, 1]) - v[:, 2])
            ob(up, "door_skin", "paint"); ob(lo, "door_lower", "carbon"); ob(wall_, "door_edge", "trim") if big else ob(D.rim(.045), "door_edge", "trim", True)
            ob(D0.offset(.045).flipped(), "door_card", "hide" if big else "leather"); closed(W, "door_frame", "black", .02)
            ob(W.offset(.022).flipped(), "door_frame_in", "alcantara" if big else "leather")
            if big: hq.door(M, Y, dz, s)
            x0 = s * .80
            if not big:
                box("door_armrest", (s * .775, Y(.10), .55 + dz), (.075, .62, .045), M["leather2"], .02)
                box("door_carbon_insert", (s * .805, Y(.12), .43 + dz), (.02, .80, .12), M["carbon"], .012)
                tube("door_light", [(s * .782, Y(-.35), .60 + dz), (s * .775, Y(.1), .615 + dz), (s * .785, Y(.62), .60 + dz)], .0035, M["cyan"], 8)
                lathe("door_speaker", (s * .800, Y(.58), .40 + dz), (-s, 0, 0), [(.075, 0), (.075, .012), (.062, .016), (0, .010)], M["alu"], 36)
            h, n = on((s * 2, Y(-.36), .60 + dz), (-s, 0, 0))
            if h: box("door_handle", h + Vector((s * .001, 0, 0)), (.010, .15, .020), M["black"], .004)
            # ko'zgu + 360 kamera
            my = Y(.70); h, n = on((s * 2, my, .665 + dz), (-s, 0, 0)); h = h or Vector((s * .88, my, .67))
            m0 = Vector((s * 1.005, my - .02, .85 + dz * .6))
            tube("mirror_stalk", [h - Vector((s * .03, 0, 0)), h.lerp(m0, .55) + Vector((0, .02, -.01)), m0 + Vector((-s * .03, 0, -.02))], lambda t: .017 - .006 * t, M["carbon"], 10)
            mo = lathe("mirror_pod", m0 + Vector((0, .10, 0)), (0, -1, 0), [(0, 0), (.022, .008), (.040, .035), (.050, .085), (.050, .15), (.046, .152), (.044, .146), (0, .146)], M["carbon"], 32, 40)
            for v in mo.data.vertices: v.co.x = m0.x + (v.co.x - m0.x) * 1.75
            mg = lathe("mirror_glass", m0 + Vector((0, -.045, 0)), (0, -1, 0), [(.042, 0), (.041, .002), (0, .002)], M["chrome"], 32)
            for v in mg.data.vertices: v.co.x = m0.x + (v.co.x - m0.x) * 1.75
            camera(M, m0 + Vector((s * .03, .03, -.047)), (s * .3, 0, -1), .011)
            if big:                                         # ko'zgudagi burilish chirog'i
                o = tube("mirror_indicator", [m0 + Vector((s * q, .10 - .028 - .05 * abs(q - .02) , -.001)) for q in (.052, .070, .080)], .0032, M["amber"], 8); o["lid"] = "ind_f"
        with part(wn):
            ob(half(gl).offset(.003), "side_glass", "glass")
            if big: hq.seal(half(gl), "side_glass_seal", M["seal"]); hq3.frit("side_glass_frit", half(gl), M["black"], .014, .0036)
        with part("chassis"):                               # eshik o'rni qirrasi
            ob(half(door).rim(.075, keep=lambda p: p[2] < .60 + dz), "door_aperture", "trim", True)

    # ================= ORQA QOPQOQ (oynali) =================
    with part("boot"):
        fg = lambda v: np.maximum.reduce([sx(v) + .03, v[:, 1] - (yB - .06), Y(-1.60) - v[:, 1]])
        g, rf2 = rear.split(fg)
        ob(g.offset(.004), "engine_glass", "glassd")
        if big: hq.seal(g, "engine_glass_seal", M["seal"])
        up, sd = rf2.split(lambda v: sx(v) - .015)
        closed(up, "clam_frame", "carbon"); closed(sd, "clam_side", "paint" if not big else "carbon")
        for y in np.linspace(Y(-.95), Y(-1.50), 6):         # lamellar
            w = float(xr(y)) - .035
            wing("engine_louvre", [(x, y + .03, float(zk(x, y + .03)) + .008 if zk(x, y + .03) > 0 else .9, .075, .02) for x in np.linspace(-w, w, 9)], M["carbon"], .10)
    if big:                                                 # tom havo kirishi + akula qanoti
        with part("chassis"):
            pts = [(-.012, y, z) for y, z in ((Y(-.3), 1.075), (Y(-.74), 1.07), (Y(-.74), 1.02))]
            for s in (1, -1):
                wing("roof_scoop_side", [(s * .150, Y(.16), 1.045, .52, 0), (s * .145, Y(.10), 1.105, .42, 0)], M["carbon"], .06)
            wing("roof_scoop_lid", [(x, Y(.11), 1.118 - .5 * x * x, .46, -.03) for x in np.linspace(-.15, .15, 7)], M["carbon"], .08)
        with part("boot"):
            plate("shark_fin", [(-.007, Y(-.80), 1.02), (-.007, Y(-1.15), 1.075), (-.007, Y(-1.85), 1.06), (-.007, Y(-2.0), .98), (-.007, Y(-1.85), .82), (-.007, Y(-1.5), .89), (-.007, Y(-1.15), .955)], (.014, 0, 0), M["carbon"], .004)

    # ================= AERO =================
    nose = lambda x, e=0.: float(F - P["bow"][0] * abs(x) ** 2.2 + e)
    with part("bumper_f"):
        W = .90 if not big else .96
        for lvl, (e, z, w) in enumerate([(.055, .098 + dz * .4, W)] + ([(.015, .150 + dz * .4, W - .02)] if big or C["thrust"] else [])):
            xs = np.linspace(-w, w, 41)
            pts = [(x, nose(x, e), z + .05 * max(0, abs(x) - .72) ** 1.2) for x in xs] + [(x, max(nose(x, -.22), wf + rf + .048) if big and abs(x) > .60 else nose(x, -.22), z) for x in xs[::-4]]
            plate("splitter", pts, (0, 0, .011), M["carbon"], .003)
            if key != "gx1_street" and lvl == 0:
                tube("splitter_light", [(x, nose(x, e + .001), z + .0055 + .05 * max(0, abs(x) - .72) ** 1.2) for x in xs[4:-4]], .0028, M["cyan"], 6, 1)
        for s in (1, -1):                                   # kanardlar
            for k in range(2 if big else 1):
                y0 = wf + .60 - k * .02; x = .83 + .02 * k + (.02 if big else 0); z = .30 + .105 * k + dz
                plate("canard", [(s * (x - .10), y0, z), (s * (x + .055), y0 - .02, z + .006), (s * (x + .125), y0 - .20, z + .045), (s * (x + .02), y0 - .20, z + .045)], (0, 0, .007), M["carbon"], .002)
            plate("splitter_end", [(s * (W + .0), nose(W, .03), .10 + dz * .4), (s * (W + .0), nose(W, -.17), .10 + dz * .4), (s * (W + .015), nose(W, -.17), .20), (s * (W + .012), nose(W, -.06), .185)], (s * .008, 0, 0), M["carbon"], .002)
    with part("chassis"):                                   # yon yubkalar
        for s in (1, -1):
            xo = 1.0 if not big else 1.03
            pts = [(s * (xo - .12), Y(.93), .108), (s * (xo - .02), Y(.88), .108), (s * xo, Y(0), .108), (s * (xo + .015), Y(-.90), .108), (s * (xo - .14), Y(-.90), .108)]
            plate("side_blade", [(a, b, c_ + dz * .4) for a, b, c_ in pts], (0, 0, .012), M["carbon"], .003)
            plate("side_fin", [(s * (xo + .005), Y(-.55), .11 + dz * .4), (s * (xo + .015), Y(-.90), .11 + dz * .4), (s * (xo + .02), Y(-.90), .27), (s * (xo + .012), Y(-.78), .25)], (s * .008, 0, 0), M["carbon"], .002)
            if C["skirt"]:
                plate("vacuum_skirt", [(s * (xo - .06), Y(.90), .035), (s * (xo - .06), Y(.90), .11), (s * (xo - .06), Y(-.88), .11), (s * (xo - .06), Y(-.88), .035)], (s * .008, 0, 0), M["trim"], .002)
                tube("skirt_light", [(s * (xo - .004 + .012 * (y < 0)), Y(y), .100 + dz * .4) for y in (.80, .4, 0, -.4, -.85)], .003, M["cyan"], 6)

    # ================= ORQA =================
    zc = .605 + dz; yr = lambda x: float(R + P["bow"][1] * abs(x) ** 2.2)
    with part("taillight_l"):
        for z, hh, m in ((zc + .095, .0065, "red"), (zc + .073, .003, "red")):
            xs = np.linspace(-.80, .80, 41)
            tube("taillight_bar", [(x, yr(x) + (.030 if big else .040), z - .05 * max(0, abs(x) - .55)) for x in xs], hh, M[m], 16 if big and level > 3 else 8, 1)
        if big: hq.taillight(M, R, zc, yr)
        for s in (1, -1):
            if big: break
            for k in range(3):
                x = s * (.60 + k * .072); tube("taillight_claw", [(x, yr(x) + .04, zc + .07 - k * .006), (x + s * .028, yr(x) + .038, zc + .01), (x + s * .012, yr(x) + .042, zc - .05)], .0055, M["red"], 8)
    with part("bumper_r"):
        for z in np.linspace(zc - .10, zc + .045, 7):       # to'r
            tube("rear_grille", [(x, yr(x) + .046, z) for x in np.linspace(-.56, .56, 9)], .003, M["trim"], 6, 2)
        dset = set(bpy.data.objects)
        zd0, zd1 = .115 + dz * .5, .335 + dz
        n = 11; V, FF = [], []; xs = np.linspace(-.80, .80, 17)
        for y, z in ((wr - .30, zd0), (wr - .50, zd0 + .05), (R + .14, zd1 - .06), (R - .055, zd1)):
            V += [(x * (1 if y > R else 1), y + (.12 * abs(x) ** 2 if y < R + .2 else 0), z) for x in xs]
        for i in range(3):
            for j in range(16): FF.append([i * 17 + j, i * 17 + j + 1, (i + 1) * 17 + j + 1, (i + 1) * 17 + j])
        s0 = Surf(V, np.tile([0, 0, 1.], (len(V), 1)), FF)
        ob(s0, "diffuser_top", "carbon", True); ob(s0.offset(.012).flipped(), "diffuser", "carbon", True)
        tube("diffuser_lip", [(x, R - .055 + .12 * x * x, zd1 - .005) for x in xs], .009, M["carbon"], 8, 2)
        for x in np.linspace(-.66, .66, 8):
            yb = R - .06 + .12 * x * x
            plate("diffuser_fin", [(x - .004, wr - .36, zd0 - .01), (x - .004, wr - .55, zd0 + .055), (x - .004, yb, zd1 - .012), (x - .004, yb - .03, zd1 - .06), (x - .004, yb + .03, zd0 + .035), (x - .004, wr - .60, zd0 - .02)], (.008, 0, 0), M["carbon"], .002)
        for o in set(bpy.data.objects) - dset: o["panel"] = "floor"
        box("fog_light", (0, R - .04, zd1 - .045), (.045, .02, .055), M["red"], .008)
        box("licence_plate", (0, R + .035, zc - .025), (.52, .012, .112), M["alu"], .004)
    # chiqish quvurlari / reaktiv soplolar
    if not C["thrust"]:
        with part("exhaust"):
            for s in (1, -1):
                for dx in (0, .115):
                    x = s * (.475 + dx); p = Vector((x, yr(x) + .10, .395))
                    lathe("exhaust_tip", p, (0, -1, 0), [(.040, 0), (.043, .13), (.050, .145), (.047, .150), (.038, .13), (.036, 0)], M["ti"], 40, closed=True)
                    lathe("exhaust_core", p, (0, -1, 0), [(.037, .05), (0, .05)], M["dark"], 24)
    else:
        with part("exhaust"):                               # markaziy egzoz
            xs = (-.135, -.045, .045, .135) if big else (-.07, .07)
            for x in xs:
                p = Vector((x, R + .10, .425 + dz)); r = .037 if big else .046
                lathe("exhaust_tip", p, (0, -1, 0), [(r * .9, 0), (r, .13), (r * 1.1, .145), (r * 1.03, .15), (r * .86, .13), (r * .8, 0)], M["ti"], 36, closed=True)
                lathe("exhaust_core", p, (0, -1, 0), [(r * .85, .04), (0, .04)], M["dark"], 24)
        with part("thruster"):
            r = .078 if big else .062
            for s in (1, -1):
                for x in (.335, .52):
                    p = Vector((s * x, yr(x) + .125, .455 + dz - (.0 if big else .01)))
                    nozzle("thruster_nozzle", p, (0, -1, 0), r, .19, M["tiblue"], M["core"], 80 if big and level > 3 else 40)
                    lathe("thruster_ring", p + Vector((0, -.155, 0)), (0, -1, 0), [(r * 1.04, 0), (r * 1.14, .006), (r * 1.14, .03), (r * 1.02, .034)], M["ti"], 40, closed=True)
                    for a in np.arange(12) * math.pi / 6:
                        box("thruster_petal", p + Vector((math.cos(a) * r * .80, -.075 if big else -.10, math.sin(a) * r * .80)), (.010, .066 if big else .10, .004), M["ti"], .001, (0, -a + math.pi / 2, 0))
    # qanot
    zt = surf_z(0, R + .1)
    if C["wing"] == "duck":
        with part("misc_a"):
            wing("ducktail", [(x, R + .20 + .15 * x * x, float(zb2(x, R + .12)) + .022, .24, .16 - .05 * abs(x)) for x in np.linspace(-.80, .80, 21)], M["carbon"], .10)
    else:
        with part("misc_a"):
            if C["wing"] == "aero":
                wing("rear_wing", [(x, R + .28 + .06 * abs(x), 1.10 - .02 * abs(x), .30, .11) for x in np.linspace(-.88, .88, 21)], M["carbon"], .13)
                wing("rear_wing_flap", [(x, R + .015 + .06 * abs(x), 1.145 - .02 * abs(x), .11, .36) for x in np.linspace(-.87, .87, 21)], M["carbon"], .12)
                ends, xm, zw = [.885, -.885], .36, 1.10
            else:
                for s in (1, -1):
                    wing("split_wing", [(s * x, R + .34 - .10 * x, 1.045 + .035 * x, .34 - .06 * x, .10 + .05 * x) for x in np.linspace(.09, .97, 12)], M["carbon"], .13)
                    wing("split_wing_flap", [(s * x, R + .035 - .035 * x, 1.09 + .05 * x, .12, .38) for x in np.linspace(.09, .97, 12)], M["carbon"], .12)
                    plate("wing_inner", [(s * .085, R + .36, 1.03), (s * .085, R + .0, 1.05), (s * .085, R - .08, 1.15), (s * .085, R + .20, 1.10)], (s * .008, 0, 0), M["carbon"], .002)
                ends, xm, zw = [.975, -.975], .42, 1.055
            for x in ends:
                s = 1 if x > 0 else -1
                plate("wing_endplate", [(x, R + .31, zw + .035), (x, R + .02, zw - .10), (x, R - .10, zw - .05), (x, R - .12, zw + .12), (x, R + .16, zw + .09)], (s * .009, 0, 0), M["carbon"], .003)
                tube("wing_light", [(x + s * .010, R - .10, zw - .04), (x + s * .010, R - .115, zw + .10)], .0028, M["cyan"], 6, 4)
            for s in (1, -1):                               # oqqush bo'yin tayanch
                y0 = R + .42; z0 = float(zb2(xm, y0)) - .02
                plate("wing_mount", [(s * xm, y0 + .10, z0), (s * xm, y0 - .06, z0), (s * xm, R + .20, zw + .02), (s * xm, R + .06, zw + .075), (s * xm, R + .13, zw + .085), (s * xm, R + .27, zw + .055)], (s * .012, 0, 0), M["alu"], .003)

    # ================= NISHON va YOZUVLAR =================
    with part("bonnet"):
        y = Y(1.795); z = float(zb2(0, y)); n = Vector((0, float(zb2(0, y - .04) - zb2(0, y + .04)), .08)).normalized()
        Mx = Matrix.Translation((0, y, z - .003)) @ rot_basis((-1, 0, 0), n)
        if big: Y0 = float(R); mark = lambda nm, p, x, n_, h_, m, cf=None: brand.logo(nm, Matrix.Translation(p) @ rot_basis(x, n_), h_, M[m], .0030 if cf else .0016, .0005 if h_ > .06 else .0003, 16, cf)
        if big: mark("logo_front", (0, y, z), (-1, 0, 0), n, .156, "nickel", lambda o, d: bv.ray_cast(o, d)[0])
        else: badge("logo_front", Mx, .078, M["badge"], M["cyan"], M["black"])
    with part("bumper_r"):
        text("plate_text", C["title"].split()[0] + " G'IROT", .068, Matrix.Translation((0, R + .028, zc - .027)) @ rot_basis((1, 0, 0), (0, -1, 0)), M["trim"], .001)
        text("rear_text_r", C["title"].split()[0], .052, Matrix.Translation((.44, yr(.44) + .036, zc + .032)) @ rot_basis((1, 0, 0), (0, -1, 0)), M["letter"], .003, spacing=1.2)
        text("rear_text_l", "G'IROT", .052, Matrix.Translation((-.44, yr(.44) + .036, zc + .032)) @ rot_basis((1, 0, 0), (0, -1, 0)), M["letter"], .003, spacing=1.2)
    with part("boot" if C["wing"] != "duck" else "boot"):
        y = Y(-1.86); h = float(zb2(0, y)); n = Vector((0, -.10, 1)).normalized()
        if not big: badge("logo_rear", Matrix.Translation((0, y, h + .002)) @ rot_basis((1, 0, 0), n), .062, M["badge"], M["cyan"], M["black"])
    if big:                                                 # eski joyi akula qanoti ostida ko'milgan edi: shu o'qda, ochiq orqa tokchaga
        with part("chassis"):
            y = R + .088; h, n = on((0, y, 2), (0, 0, -1)); mark("logo_rear", h, (1, 0, 0), n if n.z > 0 else -n, .098, "nickel", lambda o, d: bv.ray_cast(o, d)[0])
            gx, gy = np.linspace(-.60, .60, 25), np.linspace(.90, 1.27, 9)      # oyna osti (kovl) paneli: old bo'lma ko'rinmasin
            V = [(x, yy, min(float(zb2(x, yy)) - .018, .665 + dz + .02)) for yy in gy for x in gx]
            ob(Surf(V, np.tile([0, 0, 1.], (len(V), 1)), [[j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i] for j in range(8) for i in range(24)]), "cowl_panel", "plast", True)
    for s in (1, -1):
        dn = "door_pside_f" if s > 0 else "door_dside_f"
        for nm, st, sz, y, z, m, pn in (("side_title", C["title"], .078, .12, .345 + dz, "chrome", dn), ("side_girot", "G'IROT", .052, 1.40 - .62 + .0, 0, "chrome", None)):
            if pn is None: continue
            with part(pn): wrap_text(nm, st, sz, s, Y(y), z, M["decal"], bv_door(door))
        with part("chassis"):
            h, n = on((s * 2, Y(1.02), .725 + dz), (-s, 0, 0))
            h2, n2 = on((s * 2, wf - .47, .735 + dz * 1.4), (-s, 0, 0))
            if h2:
                n2 = n2 if n2.x * s > 0 else -n2
                if big: mark("logo_side", h2, (0, s, 0), n2, .084, "nickel", lambda o, d: bv.ray_cast(o, d)[0])
                else: badge("logo_side", Matrix.Translation(h2 + n2 * .001) @ rot_basis((0, s, 0), n2), .042, M["badge"], M["cyan"], M["black"])
            h, n = on((s * 2, wr - .02, .86 + dz), (-s, 0, 0))
    # yonilg'i / zaryad qopqog'i (o'ng orqa qanot)
    with part("chassis"):
        for s in (1, -1):
            h, n = on((s * .84, wr + .28, 2), (0, 0, -1))
            if h: lathe("fuel_cap" if s > 0 else "charge_cap", h - n * .004, n, [(.055, 0), (.055, .006), (.050, .008), (.030, .008), (.028, .006), (0, .006)], M["alu"] if s > 0 else M["black"], 40)

    # ================= 360° KAMERALAR =================
    with part("chassis"):
        camera(M, (0, nose(0) + .002, .335 + dz), (0, 1, -.05), .012); camera(M, (0, yr(0) + .035, zc + .125 - .0), (0, -1, -.1), .012)
        for s in (1, -1):
            h, n = on((s * .74, F + 1, .36 + dz), (0, -1, 0))
            if h: camera(M, h, (s * .5, 1, 0), .009)
            h, n = on((s * .80, R - 1, .79 + dz), (0, 1, 0))
            if h: camera(M, h, (s * .5, -1, 0), .009)
        z = float(zk(0, Y(.215))); box("lidar", (0, Y(.17), z + .004), (.16, .055, .022), M["black"], .009)
        for x in (-.05, 0, .05): camera(M, (x, Y(.17) + .027, z + .005), (0, 1, 0), .006)
    with part("chassis"):
        for x, y in ((.55, wf + .52), (-.55, wf + .52), (.55, wr + .5), (-.55, wr + .5)):
            camera(M, (x, y, .118 + dz * .6), (0, 0, -1), .012)

    wheels(M, P, C, rf, rr)
    if big: interior_hq(M, Y, dz, lambda x, y: float(zk(x, y)))
    else: interior(M, P, C, Y, dz, big)
    if big:
        with part("windscreen"): hq.wiper(M, zk, zb2)
        with part("chassis", panel="floor"): hq.floor_bolts(M, Y, .0975)
    frunk(M, C, Y, wf, F, dz)
    engine(M, C, Y, wr, R, dz, big)
    underbody(M, C, Y, wf, wr, F, R, dz, big)
    # orqa/old ichki to'siqlar
    ax_a, ax_b = (.86, Y(.80), .50 + dz), (.545, Y(.34), 1.0 + dz)
    hinge = {
        "bonnet": ((0, Y(1.16), .66 + dz), (1, 0, 0), 52),
        "boot": ((0, Y(-.66), 1.06 + dz), (1, 0, 0), -48),
        "door_pside_f": (ax_a, tuple(np.subtract(ax_b, ax_a)), 74),
        "door_dside_f": ((-ax_a[0],) + ax_a[1:], (-(ax_b[0] - ax_a[0]), ax_b[1] - ax_a[1], ax_b[2] - ax_a[2]), -74),
    }
    if big:
        hq2.lids(M, Y, dz, bonnet0, boot, hinge, zb2, part)
        with part("chassis"): hq2.frunk(M, Y, dz); hq2.aero_screws(M, Y, dz, nose); hq3.cabin(M, Y, dz)
        with part("engine"): hq3.engine(M, Y, dz, wr)
    return dict(key=key, C=C, P=P, Y=Y, hinge=hinge, M=M, rR=(rf, rr))


def rot_basis(x, z):
    z = Vector(z).normalized(); x = Vector(x); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_4x4()


def bv_door(S):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(p) for p in S.v], S.f)


def wrap_text(name, s, size, side_, y, z, m, bv):
    """Yozuvni yon sirt egriligiga yopishtirish."""
    o = text(name, s, size, rot_basis((0, side_, 0), (side_, 0, 0)), m, .0012, spacing=1.12)
    for v in o.data.vertices:
        off = v.co.x * side_; v.co.y += y; v.co.z += z
        h = bv.ray_cast(Vector((side_ * 2, v.co.y, v.co.z)), Vector((-side_, 0, 0)))[0]
        v.co.x = (h.x if h else side_ * .92) + side_ * (off + .0012)
    return o


def camera(M, p, d, r):
    p, d = Vector(p), Vector(d).normalized()
    lathe("cam360_body", p - d * r, d, [(0, 0), (r * 1.5, 0), (r * 1.5, r * 1.25), (r * 1.3, r * 1.5), (r * .95, r * 1.35), (r * .95, r)], M["trim"], 24)
    lathe("cam360_lens", p - d * r, d, [(r * .95, r * 1.1), (r * .7, r * 1.4), (0, r * 1.55)], M["black"], 24, 80)
    lathe("cam360_ring", p - d * r, d, [(r * 1.28, r * 1.5), (r * 1.14, r * 1.56), (r * 1.02, r * 1.44)], M["cyan"], 24)


def wheels(M, P, C, rf, rr):
    ed = P["cols"][5][0]
    for y, r, w, xo in ((P["wf"], rf, .265, .968 if C["P"] == "GX1" else 1.0), (P["wr"], rr, .345, .985 if C["P"] == "GX1" else 1.02)):
        for s in (1, -1):
            nm = "wheel_" + ("l" if s < 0 else "r") + ("f" if y > 0 else "r")
            c = Vector((s * (xo - w / 2), y, r)); a = Vector((s, 0, 0)); h = w / 2
            with part(nm):
                R = r * .745                                # disk radiusi (20-21")
                hq5 = C["P"] == "GX05"
                if hq5: hq.tyre(M, c, a, r, R, h, s)
                else: lathe("tyre", c, a, [(R, h * .80), (R + .012, h * .97), (R + .035, h * 1.0), (r - .028, h * .985), (r - .010, h * .93), (r - .002, h * .80), (r, h * .55), (r, h * .56), (r - .007, h * .55), (r - .007, h * .47), (r, h * .46),
                                     (r, h * .16), (r - .007, h * .15), (r - .007, h * .07), (r, h * .06), (r, -h * .06), (r - .007, -h * .07), (r - .007, -h * .15), (r, -h * .16), (r, -h * .46), (r - .007, -h * .47), (r - .007, -h * .55), (r, -h * .56),
                                     (r - .002, -h * .80), (r - .012, -h * .94), (r - .03, -h), (R, -h * .85)], M["rubber"], 96)
                lathe("rim_barrel", c, a, [(R + .004, h * .82), (R + .002, h * .90), (R - .010, h * .90), (R - .016, h * .80), (R - .022, h * .30), (R - .03, -h * .8), (R, -h * .84), (R + .004, -h * .8), (R - .01, 0)], M["rim"], 96, closed=True)
                lathe("rim_lip", c, a, [(R + .001, h * .905), (R - .008, h * .915), (R - .010, h * .895)], M["alu"], 96)
                n = 10 if C["P"] == "GX05" else 7
                if hq5: hq2.spokes(c, a, R - .008, h, n, M["rim"]); hq2.sidewall(M, c, a, r, R, h, y, ring_text)
                else: spokes(c, a, R - .008, h, n, M["rim"], False)
                lathe("rim_hub", c, a, [(0, h * .28), (.066, h * .28), (.066, h * .50), (.055, h * .62), (.036, h * .66), (0, h * .66)], M["rim"], 40)
                if hq5: hq.rim_extra(M, c, a, R, h, s, "logo_wheel", _mark(.040, M["silver"], .0014))
                lathe("centre_lock", c, a, [(.034, h * .60), (.034, h * .76), (.028, h * .80), (.018, h * .80), (.015, h * .70), (0, h * .70)], M["alu"] if s < 0 else M["alu"], 6 * 4)
                lathe("centre_ring", c, a, [(.041, h * .655), (.041, h * .69), (.035, h * .69)], M["cyan"] if C["thrust"] else M["chrome"], 32)
                for k, st in enumerate(("G'IROT  SPORT", "G'IROT  SPORT")):
                    ring_text(st, c + a * (h * .998), a, (R + r) / 2 + .002, .036, k * math.pi, M["rtext"])
            with part("hub_" + nm[6:]):
                xd = h * .02
                lathe("brake_disc", c, a, [(.085, xd - .018), (.205 if y > 0 else .195, xd - .018), (.205 if y > 0 else .195, xd + .018), (.085, xd + .018)], M["disc"], 72, closed=True)
                lathe("brake_bell", c, a, [(.09, xd - .02), (.09, xd + .024), (.06, xd + .035), (0, xd + .035)], M["alu"], 36)
                for k in range(48):
                    t = k * math.pi / 24; rr_ = (.115, .145, .175)[k % 3]
                    lathe("disc_hole", c + Vector((0, math.cos(t) * rr_, math.sin(t) * rr_)), a, [(.005, xd + .0184), (0, xd + .0184)], M["dark"], 8)
                if C["P"] == "GX05": hq.brake_extra(M, c, a, xd, y, 0 if y < 0 else math.pi); hq2.disc(M, c, a, xd, y)
                t0 = 0 if y < 0 else math.pi                # support o'q orqasida/oldida
                pts = []
                for t in np.linspace(-.52, .52, 9): pts.append((t, .222))
                bm = []
                outer = [c + a * (xd - .045) + Vector((0, math.cos(t0 + t) * .225, math.sin(t0 + t) * .225)) for t in np.linspace(-.5, .5, 9)]
                inner = [c + a * (xd - .045) + Vector((0, math.cos(t0 + t) * .135, math.sin(t0 + t) * .135)) for t in np.linspace(.42, -.42, 7)]
                plate("brake_caliper", outer + inner, a * .092, M["caliper"], .008)
                tt = c + a * (xd + .0485) + Vector((0, math.cos(t0) * .182, 0))
                text("caliper_text", "G'IROT", .0205 if C["P"] == "GX05" else .024, Matrix.Translation(tt) @ rot_basis((0, 0, 1 if (y < 0) == (s > 0) else -1), a), M["chrome"], .001)
            with part("chassis"):                           # osma
                i = Vector((s * .40, y, r))
                for dz_, dy in ((.10, .14), (.10, -.14), (-.10, .17), (-.10, -.17)):
                    cyl("wishbone", c - a * (h * .8) + Vector((0, 0, dz_)), (s * .36, y + dy, r + dz_ * .8), .011, M["steel"], seg=12)
                cyl("driveshaft", c - a * h * .5, (s * .15, y, r - .01), .018, M["steel"], seg=16)
                e = Vector((s * (.40 if y > 0 else .34), y + (.02 if y > 0 else -.02), r + (.13 if y > 0 else .29))); b = c - a * (h * .8) + Vector((0, .0, -.06))
                cyl("damper", b, b.lerp(e, .55), .021, M["alu"]); cyl("damper_rod", b.lerp(e, .5), e, .011, M["chrome"])
                sp = []; u, v, d = frame(e - b)
                for k in range(90): sp.append(b.lerp(e, .28 + .62 * k / 89) + (u * math.cos(k * .45) + v * math.sin(k * .45)) * .034)
                tube("spring", sp, .0048, M["caliper"], 6, 1)


def spokes(c, a, R, h, n, m, forged):
    import bmesh
    bm = bmesh.new(); u = Vector((0, 1, 0)); v = a.cross(u)
    for k in range(n):
        t0 = 2 * math.pi * k / n
        for sg in (-1, 1):                                  # Y-kegaylar
            P = [(.050, 0, .36, .019), (.105, .02 * sg, .50, .013), (.165, .085 * sg * 7 / n, .68, .0105), (R, .205 * sg * 7 / n * (1.0 if not forged else .9), .84, .013)]
            ring = []
            for i, (r, t, z, w) in enumerate(P):
                d = u * math.cos(t0 + t) + v * math.sin(t0 + t); q = a.cross(d); p = c + d * r + a * (h * z)
                ring.append([bm.verts.new(p + q * w), bm.verts.new(p + q * w * .55 + a * .010), bm.verts.new(p - q * w * .55 + a * .010), bm.verts.new(p - q * w), bm.verts.new(p - q * w * .8 - a * .026), bm.verts.new(p + q * w * .8 - a * .026)])
            for A, B in zip(ring, ring[1:]):
                for j in range(6): bm.faces.new((A[j], A[(j + 1) % 6], B[(j + 1) % 6], B[j]))
            bm.faces.new(ring[0]); bm.faces.new(ring[-1][::-1])
    prim._obj("rim_spokes", bm, m, 28)


def ring_text(s, c, a, r, size, t0, m):
    o = text("tyre_text", s, size, Matrix.Identity(4), m, .0008, spacing=1.3); u = Vector((0, 0, 1)); v = u.cross(a) if False else a.cross(u)
    for p in o.data.vertices:
        t = t0 - p.co.x / r; q = r + p.co.y
        p.co = c + (u * math.cos(t) + v * math.sin(t)) * q + a * p.co.z


def _mark(h, m, ext=.0012):
    return lambda nm, p, x, n, cf=None: brand.logo(nm, Matrix.Translation(p) @ rot_basis(x, n), h, m, ext, .0002, 10, cf)


def interior_hq(M, Y, dz, roofz):
    with part("chassis"): hq.interior(M, Y, dz, None, roofz)
    for s, n in ((-1, "seat_dside_f"), (1, "seat_pside_f")):
        with part("chassis", seat=n):
            x = s * .37; y = Y(-.12); d = dz * .5; a = -.42
            back = lambda px, h, dep, x=x: Vector((x + px, y - .20 + math.sin(a) * h + math.cos(a) * dep, .34 + d + math.cos(a) * h - math.sin(a) * dep))
            hq.seat(M, x, y, d, back, _mark(.066, M["silver"]))
    with part("steeringwheel"): hq.yoke(M, Y, dz, _mark(.068, M["silver"]))


def interior(M, P, C, Y, dz, big):
    z0 = .17
    with part("chassis"):
        # vanna
        box("tub_floor", (0, Y(.10), z0 + .012), (1.52, 1.45, .02), M["trim"], .004)
        box("tub_rear", (0, Y(-.66), .55), (1.36, .04, .74 + dz), M["leather"], .015, (.12, 0, 0), taper=(.62, 1))
        box("tub_front", (0, Y(.86), .42), (1.40, .04, .50), M["trim"], .01)
        for s in (1, -1): box("tub_sill", (s * .755, Y(.10), .285), (.12, 1.36, .20), M["carbon"], .025)
        for s in (1, -1): text("sill_text", "G'IROT", .045, Matrix.Translation((s * .755, Y(.25), .3865)) @ rot_basis((0, s, 0), (0, 0, 1)), M["cyan"], .001, spacing=1.3)
        # asboblar paneli
        import bmesh
        prof = [(Y(.52), .60 + dz), (Y(.50), .655 + dz), (Y(.56), .695 + dz), (Y(.74), .70 + dz), (Y(.93), .665 + dz), (Y(.90), .48), (Y(.66), .50)]
        bm = bmesh.new(); R_ = []
        for x in np.linspace(-.70, .70, 15):
            k = .055 * (x / .7) ** 2; R_.append([bm.verts.new((x, y - k * (i < 3), z - .012 * (abs(x) > .6))) for i, (y, z) in enumerate(prof)])
        for A, B in zip(R_, R_[1:]):
            for j in range(len(prof)): bm.faces.new((A[j], A[(j + 1) % 7], B[(j + 1) % 7], B[j]))
        bm.faces.new(R_[0]); bm.faces.new(R_[-1][::-1]); prim._obj("dashboard", bm, M["leather"], 50)
        tube("dash_light", [(x, Y(.505) - .055 * (x / .7) ** 2 - .004, .655 + dz) for x in np.linspace(-.66, .66, 15)], .003, M["cyan"], 6, 2)
        box("dash_carbon", (.36, Y(.488), .628 + dz), (.52, .012, .035), M["carbon"], .005)
        text("dash_text", "G'IROT", .03, Matrix.Translation((.36, Y(.488) - .007, .628 + dz)) @ rot_basis((1, 0, 0), (0, -1, 0)), M["chrome"], .001, spacing=1.3)
        # konsol
        box("console", (0, Y(.12), .33), (.20, .98, .24), M["leather"], .03)
        box("console_top", (0, Y(.18), .452), (.17, .66, .014), M["carbon"], .006, (.05, 0, 0))
        for k in range(4): lathe("console_knob", (0, Y(.02) + k * .07, .455 + k * .003), (0, 0, 1), [(.018, 0), (.017, .016), (0, .017)], M["alu"], 24)
        box("start_button", (0, Y(.36), .478), (.04, .04, .014), M["red"], .006)
        scr = lambda n, p, s, r: (box(n + "_bezel", p, (s[0] + .014, .012, s[1] + .014), M["black"], .005, r), box(n, (p[0], p[1] - .0065, p[2] - .001), (s[0], .003, s[1]), M["screen"], .001, r))
        scr("screen_centre", (0, Y(.47), .565 + dz), (.17, .22), (-.25, 0, 0))
        scr("screen_driver", (-.36, Y(.515), .725 + dz), (.29, .085), (-.12, 0, 0))
        for i, t in enumerate(("480", "KM/H")):
            text("cluster_text", t, .045 - i * .025, Matrix.Translation((-.36, Y(.515) - .012, .735 + dz - i * .032)) @ rot_basis((1, 0, 0), (0, -1, -.12)), M["white"], .0004)
        text("screen_text", "360° CAM", .022, Matrix.Translation((0, Y(.47) - .016, .64 + dz)) @ rot_basis((1, 0, 0), (0, -1, -.25)), M["white"], .0004)
        for s in (1, -1):                                   # pedal / oyoq joyi
            box("footrest", (s * .36, Y(.80), .30), (.40, .03, .20), M["alu"], .008, (-.5, 0, 0))
        for x in (-.44, -.33, -.25): box("pedal", (x, Y(.72), .29), (.05, .012, .10), M["alu"], .004, (-.4, 0, 0))
        tube("roll_hoop", [(-.60, Y(-.58), .30), (-.53, Y(-.58), .80 + dz), (-.37, Y(-.56), .97 + dz), (0, Y(-.55), 1.03 + dz), (.37, Y(-.56), .97 + dz), (.53, Y(-.58), .80 + dz), (.60, Y(-.58), .30)], .02, M["carbon"], 12)
    for s, n in ((-1, "seat_dside_f"), (1, "seat_pside_f")):
        with part("chassis", seat=n):
            x = s * .37; y = Y(-.12); d = dz * .5
            box("seat_base", (x, y + .05, .285 + d), (.42, .50, .10), M["leather"], .035, (.13, 0, 0), 4)
            box("seat_cushion", (x, y + .07, .335 + d), (.27, .44, .05), M["leather2"], .02, (.13, 0, 0), 3)
            for q in (1, -1): box("seat_bolster", (x + q * .185, y + .05, .355 + d), (.075, .46, .10), M["leather"], .03, (.13, 0, 0), 4)
            a = -.42
            def back(px, h, dep): return Vector((x + px, y - .20 + math.sin(a) * h + math.cos(a) * dep * 1, .34 + d + math.cos(a) * h - math.sin(a) * dep))
            box("seat_back", back(0, .28, 0), (.46, .09, .60), M["leather"], .04, (-a, 0, 0), 4, (.82, 1))
            box("seat_shell", back(0, .28, -.05), (.48, .03, .62), M["carbon"], .012, (-a, 0, 0), 2, (.82, 1))
            box("seat_back_pad", back(0, .25, .045), (.25, .04, .42), M["leather2"], .018, (-a, 0, 0), 3)
            for q in (1, -1): box("seat_wing", back(q * .195, .24, .07), (.07, .12, .40), M["leather"], .03, (-a, 0, 0), 4)
            box("seat_head", back(0, .64, .01), (.25, .085, .18), M["leather"], .035, (-a, 0, 0), 4, (.8, 1))
            badge("logo_seat", Matrix.Translation(back(0, .64, .054)) @ rot_basis((-1, 0, 0), (0, math.cos(a), -math.sin(a))), .042, M["badge"], M["cyan"], M["leather"])
            for q in (1, -1): box("belt", back(q * .085, .30, .072), (.045, .005, .52), M["caliper"], .001, (-a, 0, 0))
    with part("steeringwheel"):
        c = Vector((-.36, Y(.365), .60 + dz)); n = Vector((0, -1, .28)).normalized(); T = Matrix.Translation(c) @ rot_basis((1, 0, 0), n)
        pts = [(-.10, .078), (-.155, .07), (-.175, 0), (-.16, -.075), (-.09, -.092), (0, -.095), (.09, -.092), (.16, -.075), (.175, 0), (.155, .07), (.10, .078)]
        tube("yoke_rim", [T @ Vector((a, b, 0)) for a, b in pts], .0165, M["leather"], 12, 6)
        cyl("yoke_column", c, c - n * .22, .028, M["trim"])
        for q in (1, -1):
            tube("yoke_spoke", [T @ Vector((q * .05, 0, 0)), T @ Vector((q * .168, .005, 0))], .012, M["carbon"], 8)
            for k in range(3): lathe("yoke_button", T @ Vector((q * .085, .03 - k * .03, .012)), n, [(.009, 0), (.008, .008), (0, .008)], (M["cyan"], M["red"], M["alu"])[k], 14)
        lathe("yoke_hub", c - n * .012, n, [(.062, 0), (.060, .02), (0, .024)], M["carbon"], 32)
        badge("logo_yoke", T @ Matrix.Translation((0, 0, .013)), .034, M["badge"], M["cyan"], M["black"])


def tank(M, a, b, r, name="copv_tank"):
    a, b = Vector(a), Vector(b); L = (b - a).length
    pr = [(0, 0)] + [(r * math.sin(t), r * .8 * (1 - math.cos(t))) for t in np.linspace(.2, math.pi / 2, 7)]
    pr += [(q, L - h) for q, h in pr[::-1]]
    lathe(name, a, b - a, pr, M["tank"], 40)
    d = (b - a).normalized()
    for f in (.30, .70): lathe("copv_band", a + d * L * f, d, [(r, -.012), (r * 1.03, -.010), (r * 1.03, .010), (r, .012)], M["cyan"] if f == .30 else M["alu"], 40)
    cyl("copv_valve", b - d * .004, b + d * .035, .014, M["alu"], seg=16)


def frunk(M, C, Y, wf, F, dz):
    with part("chassis"):
        y0, y1 = Y(1.20), Y(1.88)
        box("frunk_floor", (0, (y0 + y1) / 2, .235), (.78, y1 - y0, .012), M["trim"], .003)
        for s in (1, -1): box("frunk_wall", (s * .40, (y0 + y1) / 2 - .02, .33), (.012, y1 - y0 - .04, .20), M["carbon"], .003)
        box("frunk_back", (0, y0, .40 + dz), (.86, .02, .32), M["carbon"], .003)
        box("radiator", (0, Y(1.96), .27 + dz * .6), (.66, .05, .16), M["alu"], .006, (.35, 0, 0))
        for k in range(16): box("radiator_fin", (-.31 + k * .0413, Y(1.96) + .02, .27 + dz * .6), (.004, .05, .15), M["trim"], .0, (.35, 0, 0))
        for x, m in ((-.30, "orange"), (-.20, "screen"), (.30, "alu")):
            box("fluid_reservoir", (x, y0 + .07, .43 + dz), (.075, .075, .11), M["batt"], .012); cyl("fluid_cap", (x, y0 + .07, .48 + dz), (x, y0 + .07, .51 + dz), .022, M[m] if m != "screen" else M["caliper"])
        if C["thrust"]:
            for s in (1, -1): tank(M, (s * .20, Y(1.30), .345 + dz * .5), (s * .17, Y(1.74), .33 + dz), .088)
            box("valve_block", (0, Y(1.52), .36 + dz * .5), (.10, .16, .08), M["alu"], .008)
            for s in (1, -1):
                tube("thruster_line", [(s * .17, Y(1.78), .33 + dz), (s * .06, Y(1.80), .37 + dz), (s * .03, Y(1.60), .38 + dz)], .009, M["steel"], 10)
                tube("thruster_line2", [(s * .05, Y(1.50), .36 + dz), (s * .30, Y(1.56), .37 + dz), (s * .46, Y(1.66), .26)], .010, M["steel"], 10)
        else:                                               # yuk joyi
            box("luggage_tub", (0, Y(1.50), .31), (.66, .44, .14), M["leather"], .03)
            box("luggage_bag", (-.06, Y(1.50), .40), (.46, .34, .13), M["leather2"], .045, (0, 0, 0), 4)
            for x in (-.2, .08): box("luggage_strap", (x, Y(1.50), .402), (.03, .348, .134), M["trim"], .03, seg=3)
        tube("hv_cable", [(-.36, y0 + .02, .36), (-.37, Y(1.45), .39 + dz), (-.33, Y(1.80), .33 + dz)], .011, M["orange"], 10)


def turbo(M, c, s, k=1.):
    c = Vector(c); a = Vector((s, 0, 0))
    lathe("turbo_core", c - a * .05 * k, a, [(0, 0), (.036 * k, 0), (.036 * k, .1 * k), (0, .1 * k)], M["steel"], 28)
    for q, m, R in ((-.055, "ti", .060), (.055, "alu", .066)):
        P = [c + a * q * k + Vector((0, math.cos(t), math.sin(t))) * (R * k * (.62 + .13 * t / 5.6)) for t in np.linspace(0, 5.6, 18)]
        P.append(P[-1] + (P[-1] - P[-2]) * 1.6)
        tube("turbo_scroll", P, lambda t: (.016 + .017 * t) * k, M[m], 14, 2)
    lathe("turbo_inlet", c + a * .06 * k, a, [(.030 * k, 0), (.036 * k, .06 * k), (.039 * k, .065 * k), (.033 * k, .06 * k), (.02 * k, 0)], M["alu"], 28, closed=True)


def engine(M, C, Y, wr, R, dz, big):
    with part("engine"):
        d = dz * .7; ye = Y(-1.05)
        box("engine_bay_floor", (0, Y(-1.35), .215), (.84, 1.15, .012), M["trim"], .003)
        for s in (1, -1): box("engine_frame", (s * .47, Y(-1.30), .60 + d), (.035, 1.20, .035), M["alu"], .006, (.04, 0, 0))
        for a, b in (((-.47, Y(-.80)), (.47, Y(-1.75))), ((.47, Y(-.80)), (-.47, Y(-1.75)))):
            cyl("engine_brace", (*a, .735 + d), (*b, .70 + d), .012, M["alu"], seg=14)
        if C["engine"] == "V8":
            box("engine_block", (0, ye - .02, .40 + d), (.34, .62, .28), M["alu"], .02)
            for s in (1, -1):
                q = s * .72; n = Vector((math.sin(q), 0, math.cos(q)))
                c = Vector((0, ye - .02, .50 + d)) + n * .15
                box("cylinder_head", c, (.20, .60, .11), M["steel"], .012, (0, q, 0)); box("valve_cover", c + n * .085, (.165, .58, .065), M["carbon"], .022, (0, q, 0), 3)
                for k in range(4):
                    y = ye + .20 - k * .145; cyl("ignition_coil", c + n * .11 + Vector((0, y - c.y, 0)), c + n * .135 + Vector((0, y - c.y, 0)), .020, M["caliper"], seg=16)
                    tube("exhaust_header", [(s * .22, y, .53 + d), (s * .30, y - .015, .53 + d), (s * .335, y - .04, .47 + d), (s * .345, ye - .22 + k * .02, .43 + d)], .019, M["ti"], 12)
                    tube("intake_runner", [(s * .125, y, .665 + d), (s * .10, y, .715 + d), (s * .045, y, .72 + d)], .021, M["alu"], 12)
                text("cover_text", "G'IROT V8", .042, Matrix.Translation(c + n * .1185) @ rot_basis((0, s, 0), n), M["chrome"], .001, spacing=1.15)
                turbo(M, (s * .36, ye + .12, .60 + d), s, .95); turbo(M, (s * .37, ye - .36, .57 + d), s, 1.0)
                tube("charge_pipe", [(s * .40, ye + .16, .66 + d), (s * .30, ye + .27, .72 + d), (s * .10, ye + .26, .735 + d)], .024, M["alu"], 14)
                tube("charge_pipe", [(s * .41, ye - .33, .63 + d), (s * .32, ye - .42, .70 + d), (s * .10, ye - .32, .735 + d)], .024, M["alu"], 14)
            box("intake_plenum", (0, ye - .02, .735 + d), (.15, .56, .075), M["carbon"], .03, seg=4)
            if big: _mark(.110, M["silver"], .002)("logo_engine", (0, ye - .05, .7725 + d), (1, 0, 0), (0, 0, 1))
            else: badge("logo_engine", Matrix.Translation((0, ye - .05, .772 + d)) @ rot_basis((-1, 0, 0), (0, 0, 1)), .055, M["badge"], M["cyan"], M["black"])
        else:
            box("engine_block", (0, ye, .42), (.30, .50, .34), M["alu"], .02); box("cylinder_head", (0, ye, .625), (.26, .50, .09), M["steel"], .012)
            box("valve_cover", (0, ye, .695), (.23, .49, .07), M["carbon"], .025, seg=4)
            for k in range(4):
                y = ye + .17 - k * .115
                cyl("ignition_coil", (0, y, .728), (0, y, .75), .020, M["caliper"], seg=16)
                tube("exhaust_header", [(.13, y, .62), (.20, y, .62), (.25, y - .02, .57), (.27, ye - .12 + k * .02, .50)], .021, M["ti"], 12)
                tube("intake_runner", [(-.13, y, .63), (-.20, y, .66), (-.26, y, .64)], .023, M["alu"], 12)
            box("intake_plenum", (-.29, ye, .62), (.10, .48, .11), M["carbon"], .04, seg=4)
            turbo(M, (.31, ye + .16, .60), 1, .95); turbo(M, (.31, ye - .17, .60), 1, .95)
            tube("charge_pipe", [(.36, ye + .20, .66), (.22, ye + .32, .72), (-.10, ye + .33, .71), (-.28, ye + .27, .64)], .026, M["alu"], 14)
            tube("charge_pipe", [(.36, ye - .13, .67), (.24, ye - .31, .72), (-.10, ye - .33, .71), (-.28, ye - .27, .64)], .026, M["alu"], 14)
            text("cover_text", "2.2 TWIN-TURBO", .036, Matrix.Translation((.068, ye, .7305)) @ rot_basis((0, 1, 0), (0, 0, 1)), M["chrome"], .001, spacing=1.1)
            text("cover_text2", "G'IROT", .036, Matrix.Translation((-.068, ye, .7305)) @ rot_basis((0, 1, 0), (0, 0, 1)), M["chrome"], .001, spacing=1.2)
        # uzatmalar qutisi + elektr motor
        box("gearbox", (0, wr - .02, .37), (.28, .40, .26), M["alu"], .03, seg=3, taper=(.8, .92))
        lathe("rear_motor", (-.20, wr, .36), (1, 0, 0), [(0, 0), (.135, 0), (.14, .01), (.14, .39), (.135, .40), (0, .40)], M["batt"], 40)
        for k in range(8): lathe("motor_fin", (-.17 + k * .048, wr, .36), (1, 0, 0), [(.14, 0), (.15, 0), (.15, .01), (.14, .01)], M["alu"], 40, closed=True)
        box("inverter", (0, wr - .04, .585 + d), (.42, .24, .10), M["batt"], .015); text("inverter_text", "800V HYBRID", .030, Matrix.Translation((0, wr - .04, .636 + d)) @ rot_basis((1, 0, 0), (0, 0, 1)), M["orange"], .0006)
        for s in (1, -1):
            tube("hv_cable", [(s * .12, wr + .08, .62 + d), (s * .24, wr + .22, .60 + d), (s * .43, wr + .55, .50), (s * .42, Y(-.66), .36)], .012, M["orange"], 10)
            box("intercooler", (s * .56, Y(-.86), .47 + d), (.09, .20, .26), M["alu"], .008)
            for k in range(9): box("intercooler_fin", (s * .56, Y(-.86) - .085 + k * .021, .47 + d), (.098, .004, .24), M["trim"], 0)
        if C["thrust"]:
            for s in (1, -1):
                tank(M, (s * .36, wr + .02, .50 + d), (s * .36, wr - .52, .50 + d), .085)
                tube("thruster_manifold", [(s * .36, wr - .54, .50 + d), (s * .40, wr - .60, .47 + d), (s * .43, R + .16, .455 + dz)], .016, M["steel"], 12)
        box("rear_storage", (0, wr - .42, .52 + d), (.42, .24, .14), M["leather"], .03, seg=3)


def underbody(M, C, Y, wf, wr, F, R, dz, big):
    """Taglik ichidagi tizimlar (pastki kesim ko'rinishi uchun)."""
    z = .165
    with part("chassis", system="under"):
        for s in (1, -1):
            box("battery_pack", (s * .45, Y(.08), z + (.004 if big else .012)), (.50, 1.24, .038 if big else .055), M["batt"], .01)
            for k in range(6): box("battery_module", (s * .45, Y(.60) - k * .205, z - .017), (.44, .18, .010), M["steel"], .004)
            tube("exhaust_pipe", [(s * .20, Y(-.95), .26), (s * .10, Y(-1.10), z + .035), (s * .09, wr, z + .035), (s * .10, wr - .30, z + .03), (s * .16, wr - .52, .30 + dz), (s * (.07 if C["thrust"] else .50), R + .14, .40 + dz * .9)], .030, M["ti"], 16)
            lathe("cat_converter", (s * .10, Y(-1.02), z + .035), (0, -1, 0), [(.03, 0), (.05, .04), (.05, .17), (.03, .21)], M["heat"], 28)
            lathe("resonator", (s * .095, wr - .05, z + .035), (0, -1, 0), [(.03, 0), (.050, .03), (.050, .22), (.03, .25)], M["steel"], 28)
            cyl("cross_member", (s * .02, Y(.80), z), (s * .62, Y(.95), z), .018, M["alu"])
        box("exhaust_tunnel", (0, Y(-.72), z + .055), (.30, 1.30, .012), M["heat"], .004)
        box("coolant_spine", (0, Y(.10), z + .015), (.10, 1.40, .05), M["alu"], .01)
        for x in (-.03, .03): tube("coolant_pipe", [(x, Y(.80), z - .02), (x, Y(0), z - .02), (x, Y(-.55), z - .02)], .012, M["caliper"], 10)
        lathe("front_motor", (-.17, wf, .27), (1, 0, 0), [(0, 0), (.105, 0), (.11, .01), (.11, .33), (.105, .34), (0, .34)], M["batt"], 36)
        cyl("steering_rack", (-.40, wf + .16, .24), (.40, wf + .16, .24), .020, M["alu"])
        tube("hv_cable", [(.20, wf - .05, .20), (.17, Y(.90), z - .015), (.15, Y(.2), z - .02), (.15, Y(-.6), z - .02), (.17, wr + .2, .22)], .012, M["orange"], 10)
        if C["thrust"]:
            for s in (1, -1): tank(M, (s * .30, Y(-.62), z + .035), (s * .30, Y(-1.02), z + .035), .055, "copv_under")
    if C["thrust"]:
        zf = .112 + dz * .5
        with part("thruster_v", system="under"):            # vertikal ko'tarilish soplolari
            for s in (1, -1):
                for x, y in ((.42, wf + .42), (.20, wr - .24), (.38, wr - .24)):
                    zz = zf + .078 + (.012 if y < 0 else 0)
                    nozzle("lift_nozzle", (s * x, y, zz + .02), (0, 0, -1), .050, .10, M["tiblue"], M["core"], 32)
                tube("lift_line", [(s * .42, wf + .42, .22), (s * .30, wf + .30, .24), (s * .20, wf + .20, .28)], .012, M["steel"], 10)
        with part("chassis", system="fan"):                 # vakuum ventilyatorlar
            for s in (1, -1):
                c = Vector((s * .33, Y(-.30), zf - .004)); r = .135
                lathe("fan_duct", c, (0, 0, 1), [(r, 0), (r + .012, 0), (r + .012, .05), (r, .05)], M["ti"], 48, closed=True)
                lathe("fan_back", c, (0, 0, 1), [(r, .035), (0, .035)], M["dark"], 40)
                lathe("fan_hub", c, (0, 0, 1), [(0, -.002), (.030, .002), (.036, .02), (.036, .035)], M["alu"], 28)
                for k in range(11):
                    a = k * 2 * math.pi / 11; u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-math.sin(a), math.cos(a), 0))
                    plate("fan_blade", [c + u * .034 - v * .012 + Vector((0, 0, .006)), c + u * (r - .004) - v * .026 + Vector((0, 0, .004)), c + u * (r - .004) + v * .020 + Vector((0, 0, .026)), c + u * .034 + v * .012 + Vector((0, 0, .022))], (0, 0, .003), M["alu"], 0)
