"""Har bir o'rnatilgan logotipni asl SVG bilan solishtirish: python3 logo_check.py <papka> [samples]
Chap - asl SVG, o'rta - modeldagi belgi shu burchakdan, o'ng - farq xaritasi (oq = mos, qizil = yetishmaydi, ko'k = ortiqcha)."""
import sys, os, io; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np, resvg_py
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
import car, studio, brand
UZ = {"logo_front": "Kapot", "logo_rear": "Orqa qopqoq", "logo_side": "Old qanot", "logo_wheel": "G'ildirak", "logo_yoke": "Rul", "logo_seat": "O'rindiq", "logo_engine": "Dvigatel"}
W = 480


def svg():
    im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_path=brand.SVG, width=2280, height=2400)))).convert("RGBA"); a = np.asarray(im)[..., 3] > 127
    ys, xs = np.where(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def main(out, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(out, exist_ok=True); car.build("gx05_apex"); studio.studio(samples, (W, W)); sc = bpy.context.scene
    ref = svg(); H = int(W / 1.25); s = Image.fromarray(np.uint8(ref * 255)).resize((round(ref.shape[1] * H / ref.shape[0]), H), Image.LANCZOS); R = Image.new("L", (W, W)); R.paste(s, ((W - s.width) // 2, (W - H) // 2)); R = np.asarray(R) > 127
    cd = bpy.data.cameras.new("lc"); cam = bpy.data.objects.new("lc", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = "ORTHO"; cd.clip_start = .001; f = bpy.data.objects["fill"]; ok = True; rows = []
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24); meshes = [o for o in bpy.data.objects if o.type == "MESH"]; cnt = {}
    wm = bpy.data.materials.new("mask"); wm.use_nodes = True; nt = wm.node_tree; e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0]); obs = [o for o in meshes if o.name.startswith("logo_")]
    logos = {}
    for n, M, h in brand.PLACED: logos.setdefault(n, []).append((M, h))
    for n, L in logos.items():
        mine = sorted([o for o in obs if o.name.split(".")[0] == n], key=lambda o: o.name); assert len(mine) == len(L), n
        for (M, h), o in zip(L, mine):
            cam.matrix_world = M @ Matrix.Translation((0, 0, .06 if n == "logo_yoke" else .12 if n != "logo_engine" else .055)); cd.ortho_scale = h * 1.25
            f.matrix_world = M @ Matrix.Translation((-h * 2, h * 3, max(.35, h * 4))); f.rotation_euler = (M.translation - f.matrix_world.translation).to_track_quat("-Z", "Y").to_euler(); f.data.energy = 2.2 if h > .05 else .25; f.data.size = .4
            sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = .35; sc.cycles.samples = samples; p = os.path.join(out, o.name + ".png"); sc.render.filepath = p; bpy.ops.render.render(write_still=True); shot = Image.open(p).convert("RGB")
            dg = bpy.context.evaluated_depsgraph_get(); vis = tot = 0; me = o.data                 # belgi haqiqatan ko'rinadimi (botmagan, to'silmagan)
            N = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
            for pl in me.polygons:
                if pl.normal.dot(N) > .9 and pl.area > 1e-9:
                    tot += pl.area; ht = sc.ray_cast(dg, pl.center + N * (.05 if n in ("logo_yoke", "logo_engine") else .11), -N); vis += pl.area * bool(ht[0] and ht[4].name == o.name)
            vis /= tot; ok &= vis > .98
            hid = [(q, q.hide_render) for q in meshes]; keep = o.data.materials[0]; ww = sc.world
            for q in meshes: q.hide_render = q is not o
            o.data.materials[0] = wm; sc.world = None; sc.cycles.samples = 4; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0; sc.render.filepath = p; bpy.ops.render.render(write_still=True); G = np.asarray(Image.open(p).convert("L")) > 127
            o.data.materials[0] = keep; sc.world = ww
            for q, v in hid: q.hide_render = v
            os.remove(p); iou = (R & G).sum() / (R | G).sum(); mir = (R[:, ::-1] & G).sum() / (R[:, ::-1] | G).sum(); good = iou > .97 and iou > mir; ok &= bool(good)
            d = np.zeros((W, W, 3), np.uint8); d[R & G] = 255; d[R & ~G] = (255, 40, 40); d[G & ~R] = (40, 90, 255)
            im = Image.new("RGB", (W * 3 + 20, W + 40), (24, 28, 34)); a = Image.new("RGB", (W, W), "white"); a.paste((16, 25, 29), mask=Image.fromarray(np.uint8(R * 255))); im.paste(a, (0, 40)); im.paste(shot, (W + 10, 40)); im.paste(Image.fromarray(d), (2 * W + 20, 40))
            cnt[n] = cnt.get(n, 0) + 1; ImageDraw.Draw(im).text((10, 6), f"{UZ[n]} {cnt[n] if len(L) > 1 else ''}  -  asl SVG | modelda | farq     moslik {iou * 100:.1f}%   ko'rinishi {vis * 100:.0f}%", font=F, fill="white"); rows.append(im)
            print("LOGO", o.name, round(iou, 4), "ko'zgu", round(mir, 3), "ko'rinadi", round(vis, 3), "OK" if good and vis > .98 else "FARQ", flush=True)
    k = 2; S = Image.new("RGB", (rows[0].width * k + 20, (rows[0].height + 14) * -(-len(rows) // k)), (60, 64, 70))
    for i, im in enumerate(rows): S.paste(im, ((i % k) * (im.width + 20), (i // k) * (im.height + 14)))
    S.save(os.path.join(out, "logotip_solishtirish.jpg"), quality=92); print("HAMMASI", "OK" if ok else "FARQ BOR", len(rows))


if __name__ == "__main__": main(os.path.abspath(sys.argv[1]), *(int(a) for a in sys.argv[2:3]))
