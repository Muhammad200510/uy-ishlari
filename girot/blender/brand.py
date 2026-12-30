"""Brend logotipi: shakl FAQAT girot-logo.svg dan olinadi (mask -> haqiqiy boolean kesim).
Hech qanday kontur bu faylda yozilmagan; nisbat bir xil masshtabda, ko'zgusiz."""
import os, re, math, bpy, numpy as np
import xml.etree.ElementTree as ET
from mathutils import Matrix, Vector
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

SVG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "girot-logo.svg")
NS = "{http://www.w3.org/2000/svg}"
PLACED = []                                                  # (nom, matritsa, balandlik) - tekshiruv renderlari uchun


def _flat(d, n):
    """Absolyut M/L/C/Z yo'lini nuqtalarga ochish."""
    tk = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d); out, i, cmd = [], 0, None
    num = lambda k: [float(x) for x in tk[i:i + k]]
    while i < len(tk):
        if tk[i].isalpha():
            cmd = tk[i]; i += 1
            assert cmd in "MLCZ", cmd
            if cmd == "Z": continue
        if cmd in "ML": out.append(tuple(num(2))); i += 2
        else:
            p0 = np.array(out[-1]); a = np.array(num(6)).reshape(3, 2); i += 6
            for t in np.arange(1, n + 1) / n: out.append(tuple((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * a[0] + 3 * (1 - t) * t * t * a[1] + t ** 3 * a[2]))
    return Polygon(out)


def shape(n=12):
    """SVG koordinatasidagi yakuniy shakl: asosiy kontur - 5 ta mask kesimi."""
    r = ET.parse(SVG).getroot(); main = [p for p in r.findall(NS + "path")]; cuts = [p for p in r.find(NS + "mask").iter(NS + "path")]
    assert len(main) == 1 and len(cuts) == 5
    g = _flat(main[0].get("d"), n).difference(unary_union([_flat(c.get("d"), n) for c in cuts]))
    return [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if p.area > .01]


DETAIL = 1.                                                 # o'yin eksportida egri chiziq bo'laklari kamroq (kamida 10: SVG bilan moslik > 99%)


def logo(name, M, height, m, ext=.0012, bev=.0004, n=12, conform=None):
    """M: x - o'ngga (tomoshabinga nisbatan), y - yuqoriga, z - tashqariga. height - belgi balandligi (m).
    conform(p, d) -> sirt nuqtasi: belgi egri panelga botmasdan yopishadi."""
    P = shape(max(10, round(n * DETAIL))); b = np.array([p.bounds for p in P]); x0, y0 = b[:, :2].min(0); x1, y1 = b[:, 2:].max(0); k = height / (y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = ext / 2; c.bevel_depth = bev; c.bevel_resolution = 1 if DETAIL >= 1 else 0; c.offset = -bev
    for p in P:
        for ring in [p.exterior, *p.interiors]:
            q = [((x - cx) * k, -(y - cy) * k) for x, y in list(ring.coords)[:-1]]                 # SVG y pastga -> y yuqoriga
            s = c.splines.new("POLY"); s.points.add(len(q) - 1); s.use_cyclic_u = True
            for a, (x, y) in zip(s.points, q): a.co = (x, y, 0, 1)
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    zmin = min(v.co.z for v in me.vertices)
    N = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    for v in me.vertices:
        h = v.co.z - zmin; w = M @ Vector((v.co.x, v.co.y, 0))
        if conform:
            s = conform(w + N * .08, -N)
            if s: w = s
        v.co = w + N * (h - .0002)
    me.materials.clear(); me.materials.append(m)
    from surf import box_uv
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(30)); box_uv(me)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); PLACED.append((name, M.copy(), height)); return o
