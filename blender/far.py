"""Lighter copies of the town's buildings, which are only ever seen from across the water. Reads and rewrites public/models/town.glb.
Run once after places.py has built the town: blender -b -P blender/far.py"""
import bpy, os, sys
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "models", "town.glb")
KEEP = {"Bank": 1, "Crag": .5, "Sedan": 1, "Jeep": 1, "Coach": 1, "Dhow": 1, "Lantern": .5}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    n = len(o.data.polygons); k = KEEP.get(o.name, .34)
    if len(o.data.vertices) and k < 1 and "far" not in o.data:
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode="OBJECT")
        m = o.modifiers.new("far", "DECIMATE"); m.ratio = k; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="far")
        m = o.modifiers.new("edges", "EDGE_SPLIT"); m.split_angle = .6; bpy.ops.object.modifier_apply(modifier="edges"); o.select_set(False)
    print("BUILT", o.name, n, "->", len(o.data.polygons))
out = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else F
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="WEBP", export_image_quality=84, export_yup=True, export_meshopt_compression_enable=True)
