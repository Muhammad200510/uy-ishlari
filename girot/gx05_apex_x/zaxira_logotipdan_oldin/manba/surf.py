"""Sirt (surface) yordamchilari: subdiv qafas, SDF bo'yicha panel kesish, relyef."""
import bpy, numpy as np
from scipy.interpolate import PchipInterpolator


def table(d):
    """{y: qiymat} jadvalidan silliq funksiya."""
    ys = sorted(d)
    f = PchipInterpolator(ys, [d[y] for y in ys], extrapolate=False)
    lo, hi = ys[0], ys[-1]
    return lambda y: f(np.clip(y, lo, hi))


class Surf:
    """Ko'pburchakli sirt + silliq normal. Kesish asl sirt normalini saqlaydi."""

    def __init__(self, v, n, faces):
        self.v = np.asarray(v, float).reshape(-1, 3)
        self.n = np.asarray(n, float).reshape(-1, 3)
        self.f = faces

    def copy(self):
        return Surf(self.v.copy(), self.n.copy(), [list(q) for q in self.f])

    def compact(self):
        used = sorted({i for q in self.f for i in q})
        m = {o: k for k, o in enumerate(used)}
        return Surf(self.v[used], self.n[used], [[m[i] for i in q] for q in self.f])

    def split(self, fn, eps=1e-6):
        """fn(v)->skalyar. (manfiy qism, musbat qism) qaytaradi."""
        if not self.f:
            return self, self
        s = np.asarray(fn(self.v), float).copy()
        s[np.abs(s) < eps] = eps
        v, n = list(self.v), list(self.n)
        cache, neg, pos = {}, [], []
        for q in self.f:
            sg = s[q] < 0
            if sg.all():
                neg.append(q); continue
            if not sg.any():
                pos.append(q); continue
            a, b = [], []
            for k in range(len(q)):
                i, j = q[k], q[(k + 1) % len(q)]
                (a if s[i] < 0 else b).append(i)
                if (s[i] < 0) != (s[j] < 0):
                    key = (min(i, j), max(i, j))
                    if key not in cache:
                        i0, j0 = key
                        t = s[i0] / (s[i0] - s[j0])
                        nn = self.n[i0] * (1 - t) + self.n[j0] * t
                        cache[key] = len(v)
                        v.append(self.v[i0] * (1 - t) + self.v[j0] * t)
                        n.append(nn / (np.linalg.norm(nn) + 1e-12))
                    a.append(cache[key]); b.append(cache[key])
            if len(a) > 2: neg.append(a)
            if len(b) > 2: pos.append(b)
        v, n = np.array(v), np.array(n)
        return Surf(v, n, neg).compact(), Surf(v, n, pos).compact()

    def boundary(self):
        e = {}
        for q in self.f:
            for k in range(len(q)):
                i, j = q[k], q[(k + 1) % len(q)]
                e[(i, j)] = 1
        return [(i, j) for (i, j) in e if (j, i) not in e]

    def offset(self, d):
        return Surf(self.v - self.n * d, self.n, self.f)

    def flipped(self):
        return Surf(self.v, -self.n, [q[::-1] for q in self.f])

    def rim(self, d, outward=False, keep=None):
        """Chegara bo'ylab ichkariga qaytgan qirra (panel qalinligi)."""
        V, N, F = [], [], []
        for i, j in self.boundary():
            if keep is not None and not keep((self.v[i] + self.v[j]) / 2):
                continue
            a, b = self.v[i], self.v[j]
            c, e = b - self.n[j] * d, a - self.n[i] * d
            nn = np.cross(b - a, -self.n[i]); L = np.linalg.norm(nn)
            if L < 1e-12: continue
            nn = -nn / L
            k = len(V)
            V += [a, b, c, e]; N += [nn] * 4
            F.append([k + 3, k + 2, k + 1, k])
        s = Surf(V, N, F) if F else Surf(np.zeros((0, 3)), np.zeros((0, 3)), [])
        return s.flipped() if outward else s


def join(*ss):
    v, n, f, o = [], [], [], 0
    for s in ss:
        if not s.f: continue
        v.append(s.v); n.append(s.n); f += [[i + o for i in q] for q in s.f]; o += len(s.v)
    if not v: return Surf(np.zeros((0, 3)), np.zeros((0, 3)), [])
    return Surf(np.vstack(v), np.vstack(n), f)


def poly_sdf(pts, r=0.0):
    """2D ko'pburchak uchun ishorali masofa (ichkari < 0), r - burchak yumaloqligi."""
    P = np.asarray(pts, float)

    def f(X, Y):
        p = np.stack([X, Y], -1)
        d = np.full(len(p), 1e9); s = np.ones(len(p))
        for i in range(len(P)):
            a, b = P[i], P[i - 1]
            e, w = b - a, p - a
            t = np.clip((w @ e) / (e @ e), 0, 1)
            d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1))
            c1, c2 = p[:, 1] >= a[1], p[:, 1] < b[1]
            c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
            s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        return s * np.sqrt(d) - r
    return f


def side(pts, r=.03, xmin=.3):
    """Yon ko'rinish (y,z) konturi, |x|>xmin."""
    g = poly_sdf(pts, r)
    return lambda v: np.maximum(g(v[:, 1], v[:, 2]), xmin - np.abs(v[:, 0]))


def top(pts, r=.03, zmin=.3):
    """Ustki ko'rinish (|x|,y) konturi."""
    g = poly_sdf(pts, r)
    return lambda v: np.maximum(g(np.abs(v[:, 0]), v[:, 1]), zmin - v[:, 2])


def front(pts, r=.02, ymin=1.2, sgn=1):
    """Old (sgn=1) yoki orqa (sgn=-1) ko'rinish (|x|,z) konturi."""
    g = poly_sdf(pts, r)
    return lambda v: np.maximum(g(np.abs(v[:, 0]), v[:, 2]), ymin - sgn * v[:, 1])


def subdivide(verts, faces, creases=(), level=4):
    """Catmull-Clark; creases: [(i,j,w)]."""
    me = bpy.data.meshes.new("cage"); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    if creases:
        w = {(min(i, j), max(i, j)): c for i, j, c in creases}
        at = me.attributes.new("crease_edge", "FLOAT", "EDGE")
        for e in me.edges:
            at.data[e.index].value = w.get((min(e.vertices), max(e.vertices)), 0)
    ob = bpy.data.objects.new("cage", me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = level
    m.boundary_smooth = "PRESERVE_CORNERS"
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh()
    v = np.zeros(len(em.vertices) * 3); em.vertices.foreach_get("co", v)
    n = np.zeros_like(v); em.vertices.foreach_get("normal", n)
    f = [list(p.vertices) for p in em.polygons]
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return Surf(v.reshape(-1, 3), n.reshape(-1, 3), f)


def to_object(s, name, mat, coll=None, sharp=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in s.v], [], s.f)
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if not sharp and len(s.v):
        me.normals_split_custom_set_from_vertices([tuple(p) for p in s.n])
    box_uv(me)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def box_uv(me, scale=2.0):
    """Metrik box-proyeksiya UV (karbon teksturasi uchun, 1 UV = 0.5 m)."""
    if not me.polygons: return
    uv = me.uv_layers.get("UVMap 0") or me.uv_layers.new(name="UVMap 0")
    nl = len(me.loops)
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    vi = np.zeros(nl, int); me.loops.foreach_get("vertex_index", vi)
    fn = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3)
    tot = np.zeros(len(me.polygons), int); me.polygons.foreach_get("loop_total", tot)
    ax = np.repeat(np.abs(fn).argmax(1), tot); p = co[vi]
    U = np.where(ax == 0, p[:, 1], p[:, 0]); V = np.where(ax == 2, p[:, 1], p[:, 2])
    uv.data.foreach_set("uv", np.stack([U, V], -1).ravel() * scale)
