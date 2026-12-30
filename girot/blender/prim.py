"""Detal primitivlari va materiallar."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from surf import box_uv, to_object

MATS = {}


def mat(name, col=(.5, .5, .5), metal=0., rough=.5, coat=0., emis=0., alpha=1., tex=None, bump=0., flake=0.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .02
    if emis:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emis
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = tex; L.new(t.outputs[0], b.inputs["Base Color"])
        if bump:
            u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .002
            L.new(t.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])
    if flake:                                               # metallik bo'yoq zarralari
        n = nt.nodes.new("ShaderNodeTexVoronoi"); n.inputs["Scale"].default_value = 900
        c = nt.nodes.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], n.inputs["Vector"])
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = flake; u.inputs["Distance"].default_value = .0006
        L.new(n.outputs["Distance"], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])
        L.new(nt.nodes.new("ShaderNodeNewGeometry").outputs["Normal"], b.inputs["Coat Normal"])
    if alpha < 1:                                           # yupqa avtomobil oynasi
        out = nt.nodes["Material Output"]; tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs[0].default_value = (*col, 1); gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .01
        fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.5; mx = nt.nodes.new("ShaderNodeMixShader")
        L.new(fr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
        b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*col, 1); MATS[name] = m
    return m


def image(name, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h); px = np.ones((h, w, 4), np.float32); px[..., :3] = a
    im.pixels.foreach_set(px.ravel()); im.pack(); return im


def carbon_twill(n=512, k=32):
    y, x = np.mgrid[0:n, 0:n]; c = n // k
    i, j = x // c, y // c; warp = ((i + j) % 4) < 2
    t = np.where(warp, (x % c) / c, (y % c) / c); g = .5 + .5 * np.sin(np.pi * t)
    v = np.where(warp, .030, .012) * (.55 + .65 * g); return np.repeat(v[..., None], 3, 2)


def carbon_forged(n=1024, cnt=2600, seed=5):
    r = np.random.default_rng(seed); a = np.full((n, n), .02); y, x = np.mgrid[-60:60, -60:60]
    for _ in range(cnt):
        t = r.uniform(0, np.pi); w, h = r.uniform(10, 24), r.uniform(28, 58); c, s = np.cos(t), np.sin(t)
        u, v = x * c + y * s, -x * s + y * c; m = (abs(u) < w) & (abs(v) < h)
        yy, xx = (y + r.integers(n)) % n, (x + r.integers(n)) % n
        a[yy[m], xx[m]] = r.uniform(.005, .105) * (.85 + .15 * np.sin(u[m] * 1.6))
    return np.repeat(a[..., None], 3, 2) * [1, 1.02, 1.06]


def _obj(name, bm, m, ang=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(ang))
    box_uv(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def box(name, c, s, m, bev=.008, rot=(0, 0, 0), seg=2, taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
        if taper and v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(s) * .45), segments=seg, affect="EDGES", profile=.5)
    from mathutils import Euler
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(), verts=bm.verts)
    return _obj(name, bm, m)


def frame(d):
    d = Vector(d).normalized(); a = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
    u = d.cross(a).normalized(); return u, d.cross(u), d


def lathe(name, c, axis, prof, m, seg=48, ang=35, closed=False):
    """prof: [(radius, o'q bo'yicha)]."""
    u, w, d = frame(axis); c = Vector(c); bm = bmesh.new(); R = []
    for r, h in prof:
        if r < 1e-6: R.append([bm.verts.new(c + d * h)]); continue
        R.append([bm.verts.new(c + d * h + (u * math.cos(t) + w * math.sin(t)) * r) for t in np.arange(seg) * 2 * math.pi / seg])
    n = len(R)
    for a, b in ((R[i], R[(i + 1) % n]) for i in range(n if closed else n - 1)):
        for k in range(seg):
            q = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]
            q = [x for i, x in enumerate(q) if x not in q[:i]]
            if len(q) > 2: bm.faces.new(q)
    return _obj(name, bm, m, ang)


def cyl(name, a, b, r, m, r2=None, seg=24, bev=.003):
    a, b = Vector(a), Vector(b); L = (b - a).length; r2 = r if r2 is None else r2; e = min(bev, r * .3, L * .3)
    return lathe(name, a, b - a, [(0, 0), (r - e, 0), (r, e), (r2, L - e), (max(r2 - e, 0), L), (0, L)], m, seg)


def nozzle(name, p, d, r, L, m, inner, seg=40, back=None):
    """De Laval ko'rinishidagi soplo."""
    lathe(name, p, d, [(r * .55, 0), (r * .5, L * .22), (r * .72, L * .5), (r * .93, L * .8), (r, L), (r * .93, L), (r * .86, L * .8), (r * .62, L * .5), (r * .42, L * .22), (r * .42, 0)], m, seg, closed=True)
    lathe(name + "_core", p, d, [(0, L * .2), (r * .44, L * .2)], inner, seg)
    if back: lathe(name + "_back", p, d, [(0, L * .02), (r * .60, L * .02)], back, seg)


def smooth_path(P, n=10):
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def tube(name, P, r, m, seg=14, n=10, sq=None):
    P = smooth_path(P, n); bm = bmesh.new(); R = []; u = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = frame(d)[0] if u is None else (u - d * u.dot(d)).normalized(); w = d.cross(u)
        k = r(i / (len(P) - 1)) if callable(r) else r
        R.append([bm.verts.new(p + (u * math.cos(t) + w * math.sin(t)) * k) for t in np.arange(seg) * 2 * math.pi / seg])
    for a, b in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return _obj(name, bm, m)


def plate(name, pts, th, m, bev=.003):
    """Yopiq 3D kontur + qalinlik vektori."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=Vector(th), verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect="EDGES")
    return _obj(name, bm, m)


def wing(name, P, m, th=.13):
    """P: [(x,y,z,chord,burchak)] kesimlar bo'yicha aerofoil."""
    t = np.concatenate([np.linspace(1, 0, 14) ** 1.6, np.linspace(0, 1, 14)[1:] ** 1.6])
    hh = th * 5 * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4)
    h = np.where(np.arange(27) < 14, hh * .45, -hh) + .10 * 4 * t * (1 - t) * -.5
    bm = bmesh.new(); R = []
    for x, y, z, c, a in P:
        ca, sa = math.cos(a), math.sin(a)
        R.append([bm.verts.new((x, y - c * (tt * ca + hv * sa), z + c * (tt * sa + hv * ca))) for tt, hv in zip(t[:-1], h[:-1])])
    n = len(R[0])
    for a, b in zip(R, R[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return _obj(name, bm, m, 50)


def text(name, s, size, M, m, ext=.0015, font=None, shear=0., spacing=1.):
    c = bpy.data.curves.new(name, "FONT"); c.body = s; c.size = size; c.extrude = ext; c.shear = shear; c.space_character = spacing
    c.align_x = "CENTER"; c.align_y = "CENTER"; c.resolution_u = 4
    if font: c.font = font
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.transform(M); me.materials.clear(); me.materials.append(m); box_uv(me)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# --- G'IROT nishoni: G halqasi + ot boshi (konturlar o'zimizniki) ---
HORSE = [(-.30, -.52), (-.33, -.25), (-.27, .02), (-.14, .27), (.00, .43), (.03, .62), (.11, .47), (.20, .39), (.30, .22),
         (.42, .02), (.47, -.09), (.43, -.18), (.34, -.19), (.27, -.12), (.15, -.07), (.10, -.14), (.17, -.32), (.22, -.52)]
MANE = [[(-.40, -.50), (-.45, -.20), (-.37, .12), (-.20, .38), (-.04, .52), (-.17, .28), (-.29, .04), (-.35, -.25), (-.33, -.50)]]


def badge(name, M, r, chrome, cyan, dark):
    def ext(tag, pts, h0, h1, m):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, h0)) for x, y in pts])
        if f.calc_area() and f.normal.z < 0: f.normal_flip()
        g = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, 0, h1 - h0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bmesh.ops.transform(bm, matrix=M @ Matrix.Scale(r, 4), verts=bm.verts); return _obj(name + tag, bm, m, 25)
    ext("_disk", [(math.cos(t) * .98, math.sin(t) * .98) for t in np.linspace(0, 2 * np.pi, 64, endpoint=False)], 0, .05, dark)
    a = np.linspace(math.radians(38), math.radians(352), 56)                       # G halqasi (o'ngda ochiq)
    ro, ri = 1.0, .80
    ext("_G", [(math.cos(t) * ro, math.sin(t) * ro) for t in a] + [(.985, .09), (.52, .09), (.52, -.07), (.79, -.07)] + [(math.cos(t) * ri, math.sin(t) * ri) for t in a[::-1][2:]], .0, .16, chrome)
    ext("_horse", [(x * .95 - .06, y * 1.05) for x, y in HORSE], .02, .15, chrome)
    for q in MANE: ext("_mane", [(x * .95 - .06, y * 1.05) for x, y in q], .02, .12, cyan)
