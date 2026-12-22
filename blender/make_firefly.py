"""Voxel firefly for Firefly Night, in the same style as the other voxel models.
blender.exe -b --factory-startup -noaudio --python make_firefly.py -- <output_dir>
"""
import bpy, sys, os, math
from mathutils import Vector, Euler

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

MATS = {}
def mat(name, col, emit=0.0, rough=0.5, metal=0.0, alpha=1.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*col, 1.0)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha; m.blend_method = 'BLEND'
    m.diffuse_color = (*col, alpha); MATS[name] = m; return m

C = {
    "body": (0.42, 0.3, 0.12), "dark": (0.16, 0.1, 0.05), "wing": (0.8, 0.9, 1.0),
    "yellow": (1.0, 0.88, 0.35), "glow": (1.0, 0.78, 0.2), "eye": (0.05, 0.05, 0.08), "white": (1, 1, 1),
}
V = 0.05  # voxel size
parts = []
def vox(x, y, z, m, sx=1, sy=1, sz=1):
    bpy.ops.mesh.primitive_cube_add(size=V, location=(x * V, y * V, z * V))
    ob = bpy.context.active_object; ob.scale = (sx, sy, sz)
    ob.data.materials.append(mat(m, C[m], emit=4.0 if m == "glow" else (1.2 if m == "yellow" else 0.0), rough=0.6 if m not in ("glow", "yellow") else 0.3))
    parts.append(ob); return ob
def box(x, y, z, w, d, h, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x * V, y * V, z * V))
    ob = bpy.context.active_object; ob.scale = (w * V, d * V, h * V); ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat(m, C[m], emit=4.0 if m == "glow" else (1.2 if m == "yellow" else 0.0), rough=0.6 if m not in ("glow", "yellow") else 0.3))
    parts.append(ob); return ob

# ---- glowing tail lantern: layered voxels getting bigger to the back, emission glow
vox(-4, 0, 3, "glow", 2, 2, 2)
vox(-5, 0, 3, "glow", 1, 3, 3)
vox(-4, 0, 4, "yellow", 1.6, 2.2, 1)
vox(-6, 0, 3, "glow", 1, 2, 2)
# ---- thorax + neck
vox(-2, 0, 3, "body", 1, 2, 2)
vox(-1, 0, 3, "dark", 1, 1.4, 1.4)
# ---- head: block with big eyes and a smile
vox(0, 0, 3, "body", 2, 2.2, 2.2)
vox(1, 0, 3, "body", 1, 2, 2)
vox(2, 0, 3, "body", 1, 1.8, 1.8)
# eyes on the front (+X) sides
vox(3, 1, 3.3, "eye", 0.9, 0.9, 1.2)
vox(3, -1, 3.3, "eye", 0.9, 0.9, 1.2)
vox(3.2, 1, 3.5, "white", 0.5, 0.45, 0.45)
vox(3.2, -1, 3.5, "white", 0.5, 0.45, 0.45)
# smile line and two antennae
vox(3.1, 0, 2.3, "dark", 0.6, 1.0, 0.5)
box(3.6, 0.9, 5.2, 0.5, 0.5, 2.2, "dark", rot=(0, -0.5, 0.2))
box(3.6, -0.9, 5.2, 0.5, 0.5, 2.2, "dark", rot=(0, -0.5, -0.2))
vox(4.4, 1.5, 6.3, "yellow", 1, 1, 1)
vox(4.4, -1.5, 6.3, "yellow", 1, 1, 1)
# ---- legs: 3 pairs, tiny dark sticks down
for z in (2.4, 2.0, 1.6):
    for sy in (1, -1):
        box(z - 2.0 - 2, sy * 1.3, 1.8, 0.5, 0.5, 1.6, "dark", rot=(sy * 0.4, 0.25, 0))
# ---- wings: two pairs of flat see-through voxel plates up and back, slightly angled
for sy in (1, -1):
    box(-2.0, sy * 2.6, 6.6, 5.0, 0.35, 3.0, "wing", rot=(sy * 0.55, 0.25, sy * 0.3))
    box(-1.0, sy * 4.4, 5.4, 3.4, 0.3, 2.2, "wing", rot=(sy * 0.8, 0.35, sy * 0.55))
# wing material translucent
for m, ma in [(m, mat("wing", C["wing"], rough=0.2)) for m in bpy.data.materials if m.name == "wing"]:
    pass
for mm in bpy.data.materials:
    if mm.name == "wing":
        b = mm.node_tree.nodes.get("Principled BSDF"); b.inputs["Alpha"].default_value = 0.45; mm.blend_method = 'BLEND'

# join all
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join(); ob = bpy.context.active_object; ob.name = "VoxelFirefly"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# centre on x/y, sit on z=0
xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]; zs = [v.co.z for v in ob.data.vertices]
cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2; mz = min(zs)
for v in ob.data.vertices: v.co.x -= cx; v.co.y -= cy; v.co.z -= mz
ob.data.update()
print("EXPORT_FACES", len(ob.data.polygons))

bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
blend = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models", "VoxelFirefly.blend")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "VoxelFirefly.glb"), export_format='GLB', use_selection=True, export_apply=True)
print("EXPORTED", ob.name)

# ---- preview render on deep night blue, with a soft warm pool under the tail
ob.location = (0, 0, 0.25); ob.rotation_euler = (0, 0, math.radians(-22))
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0)); g = bpy.context.active_object
gm = bpy.data.materials.new("Night"); gm.use_nodes = True
gb = gm.node_tree.nodes.get("Principled BSDF"); gb.inputs["Base Color"].default_value = (0.05, 0.08, 0.14, 1); gb.inputs["Roughness"].default_value = 0.7
g.data.materials.append(gm)
# lights: sun key, sun rim, and a warm point light near the tail glow (no shadows from the point light)
kd = bpy.data.lights.new("K", 'SUN'); kd.energy = 1.5; kd.angle = math.radians(12); kd.color = (0.8, 0.88, 1.0)
k = bpy.data.objects.new("K", kd); scene.collection.objects.link(k); k.rotation_euler = (math.radians(42), 0, math.radians(38))
rd = bpy.data.lights.new("R", 'SUN'); rd.energy = 0.7; rd.color = (1.0, 0.86, 0.62)
r = bpy.data.objects.new("R", rd); scene.collection.objects.link(r); r.rotation_euler = (math.radians(58), 0, math.radians(-128))
pd = bpy.data.lights.new("P", 'POINT'); pd.energy = 6; pd.color = (1.0, 0.8, 0.35); pd.shadow_soft_size = 0.2; pd.use_shadow = False
p = bpy.data.objects.new("P", pd); scene.collection.objects.link(p); p.location = (-0.85, 0.1, 0.6)
cd = bpy.data.cameras.new("C"); cd.lens = 62
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam)
cam.location = (1.25, -1.75, 1.15); tgt = Vector((-0.15, 0.0, 0.3))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.05, 0.1, 1); scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "firefly_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED"); print("DONE")
