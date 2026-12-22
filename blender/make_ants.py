"""Voxel-free smooth ant models for the ant farm: worker and queen.
blender.exe -b --factory-startup -noaudio --python make_ants.py -- <output_dir>
Head points +X (matches Ant Farm 3D). Built at the in-game scale (about 0.9 units long).
"""
import bpy, sys, os, math
from mathutils import Vector, Euler

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {
    "body": (0.26, 0.13, 0.06), "body_l": (0.36, 0.19, 0.09), "dark": (0.13, 0.06, 0.03),
    "stripe": (0.17, 0.08, 0.04), "eye": (0.03, 0.02, 0.02), "glint": (1.0, 1.0, 1.0),
    "queen": (0.24, 0.08, 0.05), "queen_l": (0.38, 0.14, 0.08), "gold": (1.0, 0.78, 0.22),
    "wing": (0.82, 0.88, 0.98), "ruby": (0.95, 0.15, 0.25),
}
MATS = {}
def mat(name, rough=0.42, metal=0.15, emit=0.0, alpha=1.0):
    key = name + str(alpha)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("ant_" + key); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); c = PAL[name]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = 'BLEND'
    m.diffuse_color = (c[0], c[1], c[2], alpha)
    MATS[key] = m; return m

parts = []
def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    parts.append(ob); return ob

def sphere(loc, scale, color, rot=(0, 0, 0), **kw):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1, location=loc)
    ob = bpy.context.active_object; ob.scale = scale; ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat(color, **kw)); return smooth(ob)

def box(loc, size, color, rot=(0, 0, 0), **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object; ob.scale = size; ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat(color, **kw)); return smooth(ob)

def cone(loc, r1, r2, depth, color, rot=(0, 0, 0), **kw):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r1, radius2=r2, depth=depth, location=loc)
    ob = bpy.context.active_object; ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat(color, **kw)); return smooth(ob)

def torus(loc, major, minor, color, rot=(0, 0, 0), **kw):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=24, minor_segments=10, location=loc)
    ob = bpy.context.active_object; ob.rotation_euler = Euler(rot); ob.rotation_euler.rotate_axis('X', math.radians(90)); ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat(color, **kw)); return smooth(ob)

def build_ant(name, queen=False):
    """Worker and queen share the plan; the queen is bigger with wings, a crown and a ruby."""
    b = "queen" if queen else "body"; bl = "queen_l" if queen else "body_l"
    gs = 1.32 if queen else 1.0              # queen gaster is much bigger
    # ---- gaster (abdomen) with dark stripes
    gx = -0.34 - (0.1 if queen else 0)
    sphere((gx, 0, 0.15), (0.3 * gs, 0.216 * gs, 0.21 * gs), b)
    sphere((gx + 0.06, 0, 0.19), (0.22 * gs, 0.17 * gs, 0.16 * gs), bl)          # top highlight lobe
    for sx in (-0.07, 0.03):
        sphere((gx + sx * gs, 0, 0.15), (0.028, 0.222 * gs, 0.216 * gs), "stripe")
    if queen:
        # stinger tip
        cone((gx - 0.42, 0, 0.15), 0.05, 0.0, 0.16, "dark", rot=(0, math.radians(-90), 0))
    # ---- petiole (waist)
    sphere((-0.13, 0, 0.15), (0.075, 0.065, 0.065), "dark")
    # ---- thorax
    sphere((0.015, 0, 0.17), (0.19, 0.145, 0.135), b)
    sphere((0.03, 0, 0.225), (0.13, 0.1, 0.09), bl)
    # ---- head
    sphere((0.31, 0, 0.18), (0.18, 0.16, 0.165), b)
    sphere((0.34, 0, 0.26), (0.13, 0.12, 0.09), bl)
    # compound eyes with a white glint
    for sy in (-1, 1):
        sphere((0.4, sy * 0.105, 0.22), (0.055, 0.045, 0.055), "eye", rough=0.12, metal=0.3)
        sphere((0.425, sy * 0.118, 0.245), (0.016, 0.013, 0.016), "glint", rough=0.05, metal=0.0)
    # mandibles: curved pair of small cones
    for sy in (-1, 1):
        cone((0.49, sy * 0.06, 0.15), 0.035, 0.008, 0.14, "dark", rot=(0, math.radians(90), sy * -0.45))
        cone((0.55, sy * 0.035, 0.145), 0.025, 0.005, 0.1, "body", rot=(0, math.radians(95), sy * 0.75))
    # antennae: two segments per side, elbowed
    for sy in (-1, 1):
        box((0.46, sy * 0.075, 0.3), (0.022, 0.02, 0.17), "dark", rot=(sy * -0.35, 0.85, 0))
        box((0.57, sy * 0.12, 0.39), (0.02, 0.018, 0.16), "dark", rot=(sy * -0.55, 1.45, 0))
        sphere((0.63, sy * 0.14, 0.44), (0.022, 0.022, 0.028), "body_l")
    # six legs: coxa (out), femur (up-out), tibia (down to the ground)
    hips = [-0.09, 0.03, 0.15]
    for li, hx in enumerate(hips):
        for sy in (-1, 1):
            fwd = [0.5, 0.05, -0.5][li]
            # upper segment: from the thorax out and up
            box((hx + fwd * 0.07, sy * 0.2, 0.24), (0.028, 0.03, 0.3), "dark",
                rot=(sy * -1.05, 0, 0))
            # knee ball
            sphere((hx + fwd * 0.12, sy * 0.32, 0.33), (0.045, 0.045, 0.045), b)
            # lower segment: down to the ground, slightly forward / back
            box((hx + fwd * 0.2, sy * 0.4, 0.16), (0.024, 0.026, 0.36), "dark",
                rot=(sy * 0.45, fwd * 0.35, 0))
            sphere((hx + fwd * 0.28, sy * 0.5, 0.015), (0.03, 0.03, 0.02), "dark")
    # ---- queen extras: wings, crown, ruby
    if queen:
        for sy in (-1, 1):
            sphere((-0.08, sy * 0.15, 0.36), (0.3, 0.02, 0.11), "wing", rot=(sy * 0.35, 0.12, sy * 0.5), rough=0.15, metal=0.0, alpha=0.55)
            sphere((0.02, sy * 0.2, 0.31), (0.2, 0.018, 0.08), "wing", rot=(sy * 0.45, 0.05, sy * 0.7), rough=0.15, metal=0.0, alpha=0.45)
        torus((0.31, 0, 0.345), 0.105, 0.022, "gold", rough=0.28, metal=0.9)
        for a in range(5):
            th = a * math.pi * 2 / 5
            cone((0.31 + math.cos(th) * 0.105, math.sin(th) * 0.105, 0.375), 0.028, 0.0, 0.09, "gold", rough=0.28, metal=0.9)
        sphere((0.31, 0, 0.41), (0.035, 0.035, 0.035), "ruby", rough=0.1, metal=0.2)
        sphere((0.3, 0, 0.43), (0.012, 0.012, 0.012), "glint", rough=0.05, metal=0.0)
    # join into one object
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    zs = [v.co.z for v in ob.data.vertices]; xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
    ox = (min(xs) + max(xs)) / 2; oy = (min(ys) + max(ys)) / 2; mz = min(zs)
    for v in ob.data.vertices:
        v.co.x -= ox; v.co.y -= oy; v.co.z -= mz
    ob.data.update(); parts.clear()
    return ob

worker = build_ant("AntWorker", False); queen = build_ant("AntQueen", True)
for ob in (worker, queen):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True, export_apply=True)
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

# ---- preview: top-down 3/4 view on sand colour
worker.location = (0.0, 0.55, 0.0); worker.rotation_euler = (0, 0, math.radians(-12))
queen.location = (0.0, -0.45, 0.0); queen.rotation_euler = (0, 0, math.radians(8))
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("Sand"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.62, 0.48, 0.32, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.95
ground.data.materials.append(gm)
sd = bpy.data.lights.new("S", 'SUN'); sd.energy = 3.4; sd.angle = math.radians(10)
sun = bpy.data.objects.new("S", sd); scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(38), math.radians(10), math.radians(30))
fd = bpy.data.lights.new("F", 'SUN'); fd.energy = 1.2; fd.color = (0.8, 0.85, 1.0)
fill = bpy.data.objects.new("F", fd); scene.collection.objects.link(fill); fill.rotation_euler = (math.radians(60), 0, math.radians(-120))
cd = bpy.data.cameras.new("C"); cd.lens = 55
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam)
cam.location = (1.55, -1.25, 1.55); target = Vector((0.05, 0.05, 0.12))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.5, 0.45, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "ants_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ants.blend")); print("SAVED"); print("DONE")
