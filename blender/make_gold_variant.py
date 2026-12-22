"""Make a shiny Golden variant of the Sunny Pup (collectable 'variant' look) and render a preview.
blender.exe -b --factory-startup -noaudio --python make_gold_variant.py -- <SmoothPup.glb> <out_dir>
"""
import bpy, sys, os, math, colorsys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
glb, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb)
obs = [o for o in scene.objects if o.type == 'MESH']
print("IMPORTED", [o.name for o in obs])

def goldify(col):
    """Turn a material colour into a shaded gold: bright things go pale gold, dark things deep bronze."""
    r, g, b, a = col
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    # keep the white shine dots white
    if s < 0.12 and v > 0.85:
        return (1.0, 1.0, 1.0, 1.0)
    # keep the nose / dark eye parts dark bronze, everything else gold
    nr = min(1.0, 0.45 + lum * 0.62)
    ng = min(1.0, 0.26 + lum * 0.50)
    nb = min(1.0, 0.02 + lum * 0.22)
    return (nr, ng, nb, 1.0)

seen = set()
for o in obs:
    for slot in o.material_slots:
        m = slot.material
        if not m or m.name in seen: continue
        seen.add(m.name)
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if not bsdf: continue
        c = bsdf.inputs["Base Color"].default_value
        nc = goldify((c[0], c[1], c[2], 1.0))
        bsdf.inputs["Base Color"].default_value = nc
        bsdf.inputs["Metallic"].default_value = 0.55
        bsdf.inputs["Roughness"].default_value = 0.22
        m.diffuse_color = nc
print("MATERIALS", len(seen))
obs[0].name = "SmoothPupGolden"; obs[0].data.name = "SmoothPupGolden"

bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "SmoothPupGolden.glb"), export_format='GLB', use_selection=True, export_apply=True)
print("EXPORTED", sum(len(o.data.polygons) for o in obs), "faces")

# render: single model, dark stage with a warm glow
for o in obs: o.location = (0, 0, 0); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.radians(200))
bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.04, 0.03, 0.08, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.85
ground.data.materials.append(gm)
sd = bpy.data.lights.new("S", 'AREA'); sd.energy = 55; sd.size = 4.0; sd.color = (1.0, 0.95, 0.85)
sun = bpy.data.objects.new("S", sd); scene.collection.objects.link(sun)
sun.location = (2.2, 3.4, 3.4); sun.rotation_euler = (Vector((0, 0, 0.9)) - sun.location).to_track_quat('-Z', 'Y').to_euler()
fd = bpy.data.lights.new("F", 'AREA'); fd.energy = 18; fd.size = 4.0; fd.color = (0.55, 0.45, 1.0)
fill = bpy.data.objects.new("F", fd); scene.collection.objects.link(fill)
fill.location = (-2.8, 2.0, 1.8); fill.rotation_euler = (Vector((0, 0, 0.9)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new("C"); cd.lens = 50
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam)
cam.location = (0.85, -2.55, 1.42); target = Vector((0.0, 0.1, 0.95))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.08, 0.2, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "golden_pup_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED"); print("DONE")
