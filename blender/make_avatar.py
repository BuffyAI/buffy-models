"""Render the Buffy bot avatar (1024x1024) in Blender from the voxel model. Headless:
blender.exe -b --factory-startup -noaudio --python make_avatar.py -- <glb_path> <out_png>
"""
import bpy, sys, os, math
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
glb, out = args[0], args[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in scene.objects if o.type == 'MESH']
print("IMPORTED", [o.name for o in objs])

# put the model on the ground at origin, facing +Y (camera side)
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.context.view_layer.update()
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
for o in objs:
    for corner in o.bound_box:
        w = o.matrix_world @ Vector(corner)
        mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
        maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
cx = (mins.x + maxs.x) / 2; cy = (mins.y + maxs.y) / 2; cz = (mins.z + maxs.z) / 2
for o in objs:
    o.location.x -= cx; o.location.y -= cy; o.location.z -= mins.z
    o.rotation_euler.z += math.radians(18)   # slight 3/4 turn so it has some depth
    o.location = (o.location.x * math.cos(math.radians(18)) - o.location.y * math.sin(math.radians(18)),
                  o.location.x * math.sin(math.radians(18)) + o.location.y * math.cos(math.radians(18)), o.location.z)
    for p in o.data.polygons:
        p.use_smooth = False
bpy.context.view_layer.update()
h = maxs.z - mins.z
print("SIZE", round(maxs.x - mins.x, 3), round(maxs.y - mins.y, 3), round(h, 3))

# camera: front, a little above, square frame
cd = bpy.data.cameras.new("Cam"); cd.lens = 50
cam = bpy.data.objects.new("Cam", cd); scene.collection.objects.link(cam)
cam.location = (0.0, 4.6, h * 0.62)
target = Vector((0.0, 0.0, h * 0.52))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

# lights
kd = bpy.data.lights.new("Key", 'AREA'); kd.energy = 24; kd.size = 3.2; kd.color = (1.0, 0.93, 0.85)
key = bpy.data.objects.new("Key", kd); scene.collection.objects.link(key)
key.location = (2.2, 3.4, 2.6); key.rotation_euler = (Vector((0, 0, h * 0.55)) - key.location).to_track_quat('-Z', 'Y').to_euler()
fd = bpy.data.lights.new("Fill", 'AREA'); fd.energy = 5; fd.size = 3.0; fd.color = (0.62, 0.45, 1.0)
fill = bpy.data.objects.new("Fill", fd); scene.collection.objects.link(fill)
fill.location = (-2.6, 1.8, 1.4); fill.rotation_euler = (Vector((0, 0, h * 0.55)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
bd = bpy.data.lights.new("Back", 'AREA'); bd.energy = 18; bd.size = 3.0; bd.color = (1.0, 0.3, 0.85)
back = bpy.data.objects.new("Back", bd); scene.collection.objects.link(back)
back.location = (-0.6, -2.8, 1.9); back.rotation_euler = (Vector((0, 0, h * 0.5)) - back.location).to_track_quat('-Z', 'Y').to_euler()

w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.03, 0.12, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.12
scene.world = w

scene.render.resolution_x = 1024; scene.render.resolution_y = 1024; scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
