"""python3 render.py <variant> <papka> [kadr,kadr..] [samples] [en] - bpy bilan render."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, car, studio, time
key, out = sys.argv[1:3]; shots = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "all" else list(studio.SHOTS)
sm = int(sys.argv[4]) if len(sys.argv) > 4 else 96; w = int(sys.argv[5]) if len(sys.argv) > 5 else 1600
bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(out, exist_ok=True)
t = time.time(); info = car.build(key); E = studio.rig(info); print("BUILD", key, round(time.time() - t, 1), "s", len(bpy.data.objects), "obj", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "poly")
cam = studio.studio(sm, (w, w * 9 // 16))
if os.environ.get("GPREV"): bpy.context.scene.cycles.adaptive_threshold = .1
for s in studio.SHOTS:
    if any(s.startswith(q) for q in shots):
        t = time.time(); studio.shoot(cam, E, s, os.path.join(out, s + ".png")); print("SHOT", s, round(time.time() - t, 1), flush=True)
