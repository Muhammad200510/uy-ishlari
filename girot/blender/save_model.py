"""python3 save_model.py <variant> <papka> <nom> - studiyali .blend va .glb (1-kadr yopiq, 60-kadr hammasi ochiq)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, car, studio
key, out, name = sys.argv[1:4]
bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(out, exist_ok=True)
E = studio.rig(car.build(key)); cam = studio.studio(96, (1920, 1080)); sc = bpy.context.scene
c, t, l, _ = studio.SHOTS["10_eshiklar_ochiq"]; cam.location = c; cam.data.lens = l; studio.look(cam, t)
for fr, v in ((1, 0), (60, 1), (90, 1), (150, 0)):          # ochilib-yopilish animatsiyasi
    studio.pose(E, **{n: v for n in E})
    for e in E.values(): e.keyframe_insert("rotation_quaternion", frame=fr)
sc.frame_start, sc.frame_end = 1, 150; sc.frame_set(1)
fl = bpy.data.collections.new("OST_PANEL"); sc.collection.children.link(fl)          # yashirilsa ostki mexanizm ko'rinadi
for o in list(bpy.data.objects):
    if o.get("panel") == "floor":
        for q in list(o.users_collection): q.objects.unlink(o)
        fl.objects.link(o)
print("OST_PANEL", len(fl.objects))
for im in bpy.data.images:
    if im.source == "FILE" and not im.packed_file: im.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(out, name + ".blend")), compress=True)
bpy.data.objects.remove(bpy.data.objects["cyc"])
bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + ".glb"), export_apply=True, export_cameras=False, export_lights=False, export_image_format="JPEG", export_animation_mode="SCENE")
print("SAVED", name, sorted(E))
