"""GX05 Apex-X, 2-bosqich: yaqindan qaraganda haqiqiy ko'rinadigan detallar. Shakl, o'lcham va ranglar o'zgarmaydi."""
import bpy, bmesh, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
from surf import to_object
import brand
from prim import mat, box, cyl, lathe, tube, plate, text, _obj, smooth_path
from hq import strip, ribbon, basis, thread

game = lambda: brand.DETAIL < 1


def materials(M):
    P = lambda k: M[k].node_tree.nodes["Principled BSDF"].inputs
    # lak: juda mayin "apelsin po'sti" to'lqini
    nt = M["paint"].node_tree; b = nt.nodes["Principled BSDF"]; c = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 170; n.inputs["Detail"].default_value = 1
    u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .035; u.inputs["Distance"].default_value = .0012
    for l in list(b.inputs["Coat Normal"].links): nt.links.remove(l)
    nt.links.new(c.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], u.inputs["Height"]); nt.links.new(u.outputs[0], b.inputs["Coat Normal"])
    # karbon: relyefsiz tekis lak ostida, faqat rang naqshi
    nt = M["carbon"].node_tree; b = nt.nodes["Principled BSDF"]
    for l in list(b.inputs["Normal"].links): nt.links.remove(l)
    c = P("carbon"); c["Roughness"].default_value = .42; c["Specular IOR Level"].default_value = .55; c["Coat Weight"].default_value = .6; c["Coat IOR"].default_value = 1.40; c["Coat Roughness"].default_value = .07
    for q in nt.nodes:                                      # bo'laklar bir oz aniqroq ko'rinsin, umumiy rang o'sha qora
        if q.type != "TEX_IMAGE": continue
        g = nt.nodes.new("ShaderNodeGamma"); g.inputs[1].default_value = .74; uv = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.30, .30, .30); nt.links.new(uv.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Base Color"])
        r = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(q.outputs[0], r.inputs[0])   # har tola bo'lagi yorug'likni o'zicha qaytaradi
        for i, w in enumerate((.005, .045, .54, .20)): r.inputs[i + 1].default_value = w
        nt.links.new(r.outputs[0], b.inputs["Roughness"]); break
    def var(k, scale, lo, hi):                               # g'adir-budurlikning tabiiy notekisligi
        nt = M[k].node_tree; b = nt.nodes["Principled BSDF"]; c = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi
        nt.links.new(c.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    var("rubber", 9, .62, .92); var("disc", 25, .30, .46); var("steel", 40, .30, .42); var("alu", 60, .25, .31); var("ti", 40, .22, .30)
    P("rubber")["Base Color"].default_value = (.018, .018, .0185, 1)
    P("disc")["Base Color"].default_value = (.30, .30, .31, 1); P("disc")["Metallic"].default_value = .92
    P("dark")["Base Color"].default_value = (.010, .010, .011, 1)
    P("cyan")["Emission Strength"].default_value = 2.6; P("white")["Emission Strength"].default_value = 9
    for k, e in (("red", 1.5), ("brake", .7)):               # to'yingan qizil: pushtiga oqarmaydi
        P(k)["Base Color"].default_value = (.30, .002, .002, 1); P(k)["Emission Color"].default_value = (1., .006, .003, 1); P(k)["Emission Strength"].default_value = e; P(k)["Roughness"].default_value = .12; P(k)["Coat Weight"].default_value = 1
    P("bulb")["Emission Strength"].default_value = .25; P("bulb")["Base Color"].default_value = (.75, .78, .80, 1); P("bulb")["Roughness"].default_value = .15
    M["satin"] = mat("satin_black", (.012, .012, .013), 0, .48); M["mesh"] = mat("mesh_black", (.022, .022, .024), .3, .42); M["tape"] = mat("loom_tape", (.016, .016, .017), 0, .8); M["label"] = mat("label_white", (.72, .73, .74), 0, .5)


def hexmesh(name, S, ax, m, cell=.022, wall=.0030, depth=.005):
    """Havo olgich ichidagi haqiqiy asalari-uya to'r; S - teshik yamog'ining ichkariga surilgan nusxasi."""
    if not S.f: return
    if game(): cell, wall = cell * 1.5, wall * 1.4
    T = BVHTree.FromPolygons([tuple(p) for p in S.v], S.f); j, k = [q for q in range(3) if q != ax]; bm = bmesh.new(); R = cell / math.sqrt(3); lo, hi = S.v.min(0), S.v.max(0)
    for s in ((1, -1) if ax == 0 else (1,)):
        d = Vector((0, 0, 0)); d[ax] = -s
        def hit(a, b):
            o = Vector((0, 0, 0)); o[ax] = s * 4; o[j] = a; o[k] = b; return T.ray_cast(o, d)[0]
        row = 0; b = lo[k]
        while b <= hi[k]:
            a = lo[j] + (cell / 2 if row % 2 else 0)
            while a <= hi[j]:
                c = hit(a, b)
                if c and (ax != 0 or c.x * s > 0):
                    O, I, B = [], [], []
                    for q in range(6):
                        t = math.pi / 3 * q + math.pi / 6
                        for r, L in ((R, O), (R - wall, I)):
                            p = hit(a + math.cos(t) * r, b + math.sin(t) * r)
                            if p is None or (p - c).length > cell * 1.5: p = c.copy(); p[j] = a + math.cos(t) * r; p[k] = b + math.sin(t) * r
                            L.append(bm.verts.new(p))
                            if r != R and not game(): B.append(bm.verts.new(p + d * depth))
                    for q in range(6):
                        w = (q + 1) % 6; bm.faces.new((O[q], O[w], I[w], I[q]))
                        if B: bm.faces.new((I[q], I[w], B[w], B[q]))
                a += cell
            b += cell * math.sqrt(3) / 2; row += 1
    o = _obj(name, bm, m, 20)
    for p in o.data.polygons:                                # old yuzlar tashqariga qarasin (o'yinda orqa yuz ko'rinmaydi)
        s = 1 if ax else math.copysign(1, p.center.x)
        if abs(p.normal[ax]) > .5 and p.normal[ax] * s < 0: p.flip()
    o["hq_only"] = 1; return o


def frame(name, S, M, depth=.10, w=.05):
    """Qopqoq ostidagi hoshiya qoplamasi + rezina zichlagich."""
    to_object(strip(S, [(-w - .006, -depth), (-w, -.034), (-w + .006, -.028), (-.004, -.024)], [(-1, .1), (-.8, .6), (-.1, 1), (0, 1)]), name + "_trim", M["plast"])
    a = np.linspace(math.pi, 0, 7); to_object(strip(S, [(-.022 + .0055 * math.cos(t), -.026 + .0085 * math.sin(t)) for t in a], [(math.cos(t), math.sin(t)) for t in a]), name + "_seal", M["seal"])


def strut(M, hinge, deg, A, B):
    """Gaz amortizator: qopqoq bilan birga aylanadi; ochiq holatda kuzovdagi A nuqtaga aniq tushadi, yopiqda ichkarida yashirin."""
    h = Vector((0, hinge[1], hinge[2])); q = h + Matrix.Rotation(-math.radians(deg), 3, "X") @ (Vector(A) - h); q.x = A[0]; B = Vector(B)
    cyl("strut_body", B, B.lerp(q, .56), .0095, M["trim"], seg=14); cyl("strut_rod", B.lerp(q, .5), q, .0042, M["chrome"], seg=10)
    for p in (B, q): lathe("strut_ball", p - Vector((.010, 0, 0)), (1, 0, 0), [(0, 0), (.008, .003), (.0095, .010), (.008, .017), (0, .020)], M["alu"], 14)


def lids(M, Y, dz, bonnet, boot, hinge, zb2, part):
    z = lambda x, y, d: float(zb2(x, y)) - d; dn = Vector((0, 0, -1))
    with part("chassis"): frame("frunk", bonnet, M, .11, .035); frame("bay", boot, M, .10, .035)
    h, _, deg = hinge["bonnet"]
    with part("bonnet"):
        for s in (1, -1):
            strut(M, h, deg, (s * .435, h[1] + .16, z(.435, h[1] + .16, .075)), (s * .435, h[1] + .33, z(.435, h[1] + .33, .034)))
            ribbon("lid_rib", [(s * .048, y, z(.048, y, .024)) for y in np.linspace(Y(1.32), Y(1.84), 9)], .030, .012, M["carbon"], up=dn)
            ribbon("lid_rib", [(s * .475, y, z(.475, y, .024)) for y in np.linspace(Y(1.26), Y(1.64), 7)], .022, .010, M["carbon"], up=dn)
        ribbon("lid_rib", [(x, Y(1.775) - .25 * x * x, z(x, Y(1.775) - .25 * x * x, .024)) for x in np.linspace(-.36, .36, 11)], .030, .012, M["carbon"], up=dn)
        y = Y(1.875); tube("latch_loop", [(-.022, y, z(0, y, .018)), (-.020, y, z(0, y, .050)), (.020, y, z(0, y, .050)), (.022, y, z(0, y, .018))], .0038, M["steel"], 10); box("latch_plate", (0, y, z(0, y, .019)), (.075, .030, .004), M["steel"], .001)
    h, _, deg = hinge["boot"]
    with part("boot"):
        for s in (1, -1): strut(M, h, deg, (s * .60, h[1] - .20, z(.60, h[1] - .20, .085)), (s * .585, h[1] - .40, z(.585, h[1] - .40, .034)))
    with part("chassis"):
        y = Y(1.895); box("latch_body", (0, y, z(0, y, .085)), (.085, .045, .050), M["trim"], .005); box("latch_jaw", (0, y - .012, z(0, y, .057)), (.050, .018, .008), M["steel"], .002)


def hose(M, P, r=.011, m="seal"):
    P = [Vector(p) for p in P]; tube("hose", P, r, M[m], 12)
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        d = (b - a).normalized(); lathe("hose_clamp", a + d * .012, d, [(r * 1.02, 0), (r * 1.16, .0008), (r * 1.16, .0085), (r * 1.02, .0095)], M["alu"], 20); box("clamp_screw", a + d * .017 + Vector((0, 0, r * 1.25)), (.010, .007, .006), M["steel"], .001)


def screw(M, p, n, r=.006, m="alu"):
    lathe("screw", Vector(p), n, [(r, 0), (r, .0010), (r * .82, .0022), (r * .50, .0022), (r * .50, .0006), (0, .0006)], M[m], 6 if game() else 14)


def frunk(M, Y, dz):
    y0 = Y(1.20); zt = .43 + dz
    for x in (-.30, -.20, .30): hose(M, [(x, y0 + .115, zt - .035), (x * .95, y0 + .17, zt - .06), (x * .75, y0 + .20, zt - .13), (x * .6, y0 + .24, zt - .17)], .0085)
    P = smooth_path([(-.385, Y(1.26), .425 + dz), (-.372, Y(1.45), .415 + dz), (-.350, Y(1.66), .395 + dz), (-.20, Y(1.83), .360 + dz), (0, Y(1.86), .355 + dz), (.20, Y(1.83), .360 + dz), (.35, Y(1.66), .395 + dz), (.385, Y(1.30), .425 + dz)], 6)   # simlar to'plami
    for q in ((0, 0), (.007, .006), (-.006, .008)): tube("loom", [p + Vector((q[0], 0, q[1])) for p in P], .0055, M["tape"], 8, 1)
    for i in range(3, len(P) - 3, 5):
        d = (P[i + 1] - P[i]).normalized(); lathe("loom_clip", P[i] + Vector((0, 0, .004)), d, [(.0125, 0), (.0140, .001), (.0140, .007), (.0125, .008)], M["trim"], 12)
    box("fuse_box", (.17, y0 + .075, zt + .010), (.115, .085, .055), M["plast"], .007, seg=3); box("fuse_lid", (.17, y0 + .075, zt + .041), (.121, .091, .012), M["plast"], .004, seg=3)
    for k in range(5): box("fuse_rib", (.128 + k * .021, y0 + .075, zt + .048), (.004, .070, .003), M["plast"], .001)
    for s in (1, -1):                                       # ballon yorlig'i, tasma qulfi
        a, b = Vector((s * .20, Y(1.30), .345 + dz * .5)), Vector((s * .17, Y(1.74), .33 + dz)); d = (b - a).normalized(); c = a.lerp(b, .52); n = (Vector((0, 0, 1)) - d * d.z).normalized()
        T = Matrix.Translation(c + n * .0885) @ basis(d, n)
        for t, sz, yy in (("COPV 700 BAR", .021, .008), ("HAVO  H-04", .012, -.012)): text("tank_label", t, sz, T @ Matrix.Translation((0, yy, 0)), M["label"], .0002)
        for f in (.30, .70): box("band_lock", a.lerp(b, f) + n * .094, (.020, .018, .008), M["steel"], .002)
    for x in (-.34, -.17, 0, .17, .34): screw(M, (x, y0 + .0105, .50 + dz), (0, 1, 0), .008)


def aero_screws(M, Y, dz, nose):
    for s in (1, -1):
        for x in np.linspace(.12, .86, 7): screw(M, (s * x, nose(x, .035), .0985 + dz * .4 + .011 + .05 * max(0, abs(x) - .72) ** 1.2), (0, 0, 1), .0055)
        for y in np.linspace(.70, -.75, 8): screw(M, (s * .985, Y(y), .108 + dz * .4 + .012), (0, 0, 1), .0055)


def spokes(c, a, R, h, n, m):
    """Eski Y-kegaylarning aynan o'sha yo'li va eni, lekin silliq egri, qirrasi yumaloq va o'rtasi o'yiqli kesim."""
    bm = bmesh.new(); u = Vector((0, 1, 0)); v = a.cross(u); K = 5 if game() else 13
    X = [(-1, 0), (-.93, .0062), (-.76, .0092), (-.52, .0098), (-.38, .0066), (.38, .0066), (.52, .0098), (.76, .0092), (.93, .0062), (1, 0), (.80, -.026), (-.80, -.026)]
    for k in range(n):
        t0 = math.tau * (k + .5) / n                        # oraliq support ro'parasida: yozuv ko'rinadi
        for sg in (-1, 1):
            Q = np.array([(.050, 0, .36, .019), (.105, .02 * sg, .50, .013), (.165, .085 * sg * 7 / n, .68, .0105), (R, .205 * sg * 7 / n * .9, .84, .013)]); f = PchipInterpolator(Q[:, 0], Q[:, 1:]); G = []
            for r in np.linspace(.050, R, K):
                t, z, w = (float(q) for q in f(r)); d = u * math.cos(t0 + t) + v * math.sin(t0 + t); q = a.cross(d); p = c + d * float(r) + a * (h * z); G.append([bm.verts.new(p + q * (w * x) + a * y) for x, y in X])
            for A, B in zip(G, G[1:]):
                for j in range(12): bm.faces.new((A[j], A[(j + 1) % 12], B[(j + 1) % 12], B[j]))
            bm.faces.new(G[0]); bm.faces.new(G[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); _obj("rim_spokes", bm, m, 32)


def outward(o, a):
    if sum(p.normal.dot(a) for p in o.data.polygons) < 0: o.data.flip_normals()


def sidewall(M, c, a, r, R, h, y, ring_text):
    u, v = Vector((0, 1, 0)), a.cross(Vector((0, 1, 0))); bm = bmesh.new(); N = 75 if game() else 150; e = .009 if game() else .0045
    for k in range(N):                                      # radial chiziqli halqa
        t = math.tau * k / N; q = []
        for rr, zz in ((R + .026, 1.0), (R + .036, 1.004)):
            for dt, z in ((-e, 0), (0, .0010), (e, 0)): q.append(bm.verts.new(c + (u * math.cos(t + dt) + v * math.sin(t + dt)) * rr + a * (h * zz + z)))
        bm.faces.new((q[0], q[1], q[4], q[3])); bm.faces.new((q[1], q[2], q[5], q[4]))
    o = _obj("tyre_serration", bm, M["rubber"], 20); o["hq_only"] = 1; outward(o, a)
    for rr in (R + .040, r - .037): lathe("tyre_ridge", c, a, [(rr - .0014, h * 1.0), (rr - .0006, h * 1.004 + .0013), (rr + .0006, h * 1.004 + .0013), (rr + .0014, h * 1.0)], M["rubber"], 96)
    for k in (0, 1): ring_text("265/35 ZR20  99Y" if y > 0 else "345/25 ZR21  107Y", c + a * (h * 1.001), a, (R + r) / 2, .0135, math.pi / 2 + k * math.pi, M["rtext"])


def disc(M, c, a, xd, y):
    Ro = .205 if y > 0 else .195; O = lambda r, t, z: c + Vector((0, math.cos(t) * r, math.sin(t) * r)) + a * z; bm = bmesh.new()
    for k in range(8):                                      # egri ariqlar
        L = []
        for i in range(7):
            f = i / 6; r = .104 + f * (Ro - .115); t = k * math.pi / 4 + .12 + f * .42; w = .0016 / r; L.append((bm.verts.new(O(r, t - w, xd + .0186)), bm.verts.new(O(r, t + w, xd + .0186))))
        for A, B in zip(L, L[1:]): bm.faces.new((A[0], A[1], B[1], B[0]))
    outward(_obj("disc_slot", bm, M["dark"], 30), a)
    for k in range(10): t = k * math.pi / 5; lathe("bell_bolt", O(.079, t, xd + .026), a, [(.0050, 0), (.0050, .005), (.0036, .006), (0, .006)], M["ti"], 6)
    lathe("disc_edge", c, a, [(Ro + .0002, xd + .012), (Ro + .0002, xd + .0184), (Ro - .0035, xd + .0188)], M["alu"], 72)


def headlight(M, Y, zb2):
    for s in (1, -1):                                       # modullar orqasidagi pog'onali bezak qovurg'alari
        for k in range(5):
            e = k * .0105; P = [(.500 + e, 1.985 - e * .3), (.625 + e, 1.925 - e * .2), (.775 + e * .8, 1.735 + e * .4), (.846 + e * .3, 1.615 + e * .6)]
            tube("headlight_rib", [(s * x, Y(y), float(zb2(x, Y(y))) - .066 + k * .0035) for x, y in P], .0024, M["trim"] if k % 2 else M["alu"], 8, 5)
