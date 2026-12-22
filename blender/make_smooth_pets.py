"""Smooth, round 'collectable pet' models in the style of modern pet-simulator games.
Original designs by Buffy: Sunny Pup, Berry Cat, Mint Dragon.
Style notes from research: simplified forms, bright saturated colours, exaggerated chibi
proportions (huge head, small body), smooth rounded-cube bodies, big glossy eyes with
two catchlights, soft blush, shiny sparkles.
Run headless:
blender.exe -b --factory-startup -noaudio --python make_smooth_pets.py -- <output_dir>
Front is +Y in Blender -> faces -Z in glTF.
"""
import bpy, sys, os, math
from mathutils import Vector, Euler

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {
    "sun": (1.0, 0.78, 0.22), "sun_d": (0.95, 0.58, 0.12), "sun_l": (1.0, 0.9, 0.55), "cream": (1.0, 0.96, 0.86),
    "berry": (1.0, 0.45, 0.70), "berry_d": (0.88, 0.26, 0.55), "berry_l": (1.0, 0.74, 0.87), "white": (1.0, 0.98, 1.0),
    "mint": (0.34, 0.86, 0.72), "mint_d": (0.16, 0.66, 0.56), "mint_l": (0.72, 0.98, 0.88),
    "eye": (0.10, 0.06, 0.14), "iris": (0.32, 0.18, 0.42), "shine": (1.0, 1.0, 1.0),
    "nose": (0.25, 0.14, 0.22), "blush": (1.0, 0.66, 0.76), "gold": (1.0, 0.86, 0.30),
    "horn": (1.0, 0.92, 0.55), "wing": (0.15, 0.62, 0.75), "spike": (1.0, 0.95, 0.6),
}
MATS = {}
def mat(name, rough=0.42, emit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new("sm_" + name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); c = PAL[name]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (c[0], c[1], c[2], 1.0)
    MATS[name] = m; return m

parts = []
def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    parts.append(ob); return ob

def sphere(loc, scale, color, rot=(0, 0, 0), segs=24, rings=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1, location=loc)
    ob = bpy.context.active_object; ob.scale = scale; ob.rotation_euler = Euler(rot)
    ob.data.materials.append(mat(color)); return smooth(ob)

def rbox(loc, size, color, bevel=0.3, rot=(0, 0, 0)):
    """Rounded cube: cube + bevel modifier, smooth shading."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object; ob.scale = size; ob.rotation_euler = Euler(rot)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = ob.modifiers.new("Bevel", 'BEVEL'); mod.width = bevel * min(size); mod.segments = 5; mod.limit_method = 'ANGLE'
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.data.materials.append(mat(color)); return smooth(ob)

def cone(loc, r, depth, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0, depth=depth, location=loc)
    ob = bpy.context.active_object; ob.rotation_euler = Euler(rot); ob.data.materials.append(mat(color)); return smooth(ob)

def cyl(loc, r, depth, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=depth, location=loc)
    ob = bpy.context.active_object; ob.rotation_euler = Euler(rot); ob.data.materials.append(mat(color)); return smooth(ob)

def eye_pair(x, z, y, size, iris="iris"):
    """Big glossy pet eye: dark oval, coloured lower iris, two white catchlights."""
    for sx in (-1, 1):
        sphere((sx * x, y, z), (size * 0.82, size * 0.42, size * 1.08), "eye")
        sphere((sx * x, y + size * 0.22, z - size * 0.34), (size * 0.56, size * 0.3, size * 0.5), iris)
        sphere((sx * x - size * 0.22, y + size * 0.42, z + size * 0.34), (size * 0.34, size * 0.22, size * 0.34), "shine")
        sphere((sx * x + size * 0.24, y + size * 0.4, z - size * 0.36), (size * 0.16, size * 0.12, size * 0.16), "shine")

def blush_pair(x, z, y, s=0.11):
    for sx in (-1, 1):
        sphere((sx * x, y, z), (s, s * 0.35, s * 0.7), "blush")

def sparkles(height):
    """Shiny variant sparkles: little gold stars floating round the pet."""
    for (x, y, z, s) in [(0.62, 0.2, height * 0.86, 0.075), (-0.66, 0.05, height * 0.6, 0.06), (0.5, -0.1, height * 1.04, 0.05)]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=s, location=(x, y, z))
        ob = bpy.context.active_object; ob.scale = (1, 1, 1.6); ob.rotation_euler = Euler((0.3, 0.4, 0.2))
        ob.data.materials.append(mat("gold")); smooth(ob)

def finish(name):
    """Join the parts into one object, set origin to the bottom centre."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]; zs = [v.co.z for v in ob.data.vertices]
    cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2; mz = min(zs)
    for v in ob.data.vertices:
        v.co.x -= cx; v.co.y -= cy; v.co.z -= mz
    ob.data.update()
    parts.clear()
    return ob

# ------------------------------------------------------------------ Sunny Pup (golden chibi dog)
def build_pup():
    rbox((0, 0.0, 0.44), (0.82, 0.74, 0.74), "sun", 0.34)                 # small round body
    sphere((0, 0.30, 0.44), (0.34, 0.16, 0.32), "cream")                  # belly / chest patch
    rbox((0, 0.06, 1.16), (0.98, 0.88, 0.86), "sun", 0.36)                # huge round head
    sphere((0, 0.55, 1.0), (0.3, 0.16, 0.22), "cream")                    # muzzle
    sphere((0, 0.71, 1.07), (0.085, 0.06, 0.06), "nose")                  # nose
    sphere((0, 0.66, 0.93), (0.05, 0.035, 0.08), "berry_d")               # tongue
    eye_pair(0.23, 1.26, 0.48, 0.135)
    blush_pair(0.36, 1.06, 0.44, 0.1)
    # floppy ears: two rounded blocks tilted out at the sides of the head
    rbox((-0.5, 0.02, 1.28), (0.22, 0.34, 0.5), "sun_d", 0.46, rot=(0.0, 0.38, 0.1))
    rbox((0.5, 0.02, 1.28), (0.22, 0.34, 0.5), "sun_d", 0.46, rot=(0.0, -0.38, -0.1))
    # four little paws and a round tail
    for sx in (-1, 1):
        for sy in (0.2, -0.22):
            sphere((sx * 0.24, sy, 0.10), (0.17, 0.17, 0.12), "sun_l")
    sphere((0, -0.46, 0.72), (0.17, 0.2, 0.2), "sun_d")
    sparkles(1.6)
    return finish("SmoothPup")

# ------------------------------------------------------------------ Berry Cat (bubblegum chibi cat)
def build_cat():
    rbox((0, 0.0, 0.42), (0.8, 0.72, 0.7), "berry", 0.34)
    sphere((0, 0.29, 0.42), (0.32, 0.15, 0.3), "white")
    rbox((0, 0.06, 1.12), (0.96, 0.86, 0.84), "berry", 0.36)
    sphere((0, 0.5, 1.0), (0.24, 0.15, 0.16), "white")                    # muzzle
    sphere((0, 0.64, 1.07), (0.07, 0.05, 0.05), "berry_d")                # tiny nose
    eye_pair(0.23, 1.24, 0.47, 0.145)
    blush_pair(0.36, 1.04, 0.42, 0.11)
    # pointy ears: cones with a pink inner face
    for sx in (-1, 1):
        cone((sx * 0.31, 0.06, 1.64), 0.22, 0.4, "berry", rot=(0, sx * 0.25, 0))
        cone((sx * 0.30, 0.2, 1.6), 0.11, 0.24, "berry_d", rot=(0, sx * 0.25, 0))
    # whiskers: thin white sticks
    for sx in (-1, 1):
        for k, dz in enumerate((0.06, -0.04)):
            cyl((sx * 0.55, 0.48, 0.99 + dz), 0.012, 0.32, "white", rot=(0, math.radians(90 - 12 * sx), sx * 0.28))
    # paws and a curled tail
    for sx in (-1, 1):
        for sy in (0.2, -0.22):
            sphere((sx * 0.23, sy, 0.10), (0.16, 0.16, 0.12), "berry_l")
    sphere((0.0, -0.44, 0.62), (0.16, 0.22, 0.18), "berry_d")
    sphere((0.16, -0.54, 0.86), (0.13, 0.16, 0.16), "berry_d")
    sphere((0.14, -0.6, 1.06), (0.11, 0.12, 0.13), "berry_l")
    sparkles(1.6)
    return finish("SmoothCat")

# ------------------------------------------------------------------ Mint Dragon (teal chibi dragon)
def build_dragon():
    rbox((0, 0.0, 0.46), (0.84, 0.76, 0.76), "mint", 0.34)
    sphere((0, 0.31, 0.46), (0.34, 0.16, 0.34), "mint_l")                 # belly plates
    for z in (0.3, 0.48, 0.66):
        sphere((0, 0.4, z), (0.26, 0.08, 0.07), "white")
    rbox((0, 0.06, 1.18), (0.98, 0.88, 0.86), "mint", 0.36)
    sphere((0, 0.52, 1.06), (0.3, 0.2, 0.2), "mint_d")                    # snout
    sphere((-0.11, 0.68, 1.1), (0.045, 0.035, 0.035), "nose")
    sphere((0.11, 0.68, 1.1), (0.045, 0.035, 0.035), "nose")
    eye_pair(0.23, 1.32, 0.47, 0.135, iris="gold")
    blush_pair(0.37, 1.1, 0.42, 0.085)
    # short horns
    for sx in (-1, 1):
        cone((sx * 0.28, 0.1, 1.72), 0.1, 0.3, "horn", rot=(0.15, sx * 0.3, 0))
    # back spikes and little rounded wings
    for (y, z, r) in [(0.0, 1.6, 0.09), (-0.2, 1.56, 0.08)]:
        cone((0, y, z), r, 0.2, "spike", rot=(-0.35, 0, 0))
    for sx in (-1, 1):
        sphere((sx * 0.56, -0.2, 0.86), (0.1, 0.26, 0.34), "wing", rot=(0.2, sx * 0.5, sx * 0.45))
        sphere((sx * 0.62, -0.3, 0.62), (0.075, 0.2, 0.24), "wing", rot=(0.2, sx * 0.6, sx * 0.55))
    # paws and tail with a gold tip
    for sx in (-1, 1):
        for sy in (0.2, -0.2):
            sphere((sx * 0.25, sy, 0.10), (0.17, 0.17, 0.12), "mint_l")
    sphere((0, -0.46, 0.5), (0.17, 0.24, 0.18), "mint_d")
    sphere((0, -0.68, 0.66), (0.14, 0.2, 0.2), "mint_d")
    sphere((0, -0.86, 0.86), (0.16, 0.12, 0.16), "gold")
    sparkles(1.7)
    return finish("SmoothDragon")

pup = build_pup(); cat = build_cat(); dragon = build_dragon()

for ob in (pup, cat, dragon):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True, export_apply=True)
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

# ------------------------------------------------------------------ preview
pup.location = (-0.88, 0.25, 0); pup.rotation_euler = (0, 0, math.radians(200))
cat.location = (0.0, 0.12, 0); cat.rotation_euler = (0, 0, math.radians(190))
dragon.location = (0.9, 0.3, 0); dragon.rotation_euler = (0, 0, math.radians(200))
bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.10, 0.08, 0.22, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.85
ground.data.materials.append(gm)
sd = bpy.data.lights.new("S", 'AREA'); sd.energy = 65; sd.size = 4.0; sd.color = (1.0, 0.96, 0.9)
sun = bpy.data.objects.new("S", sd); scene.collection.objects.link(sun)
sun.location = (2.2, 3.4, 3.4); sun.rotation_euler = (Vector((0, 0, 0.9)) - sun.location).to_track_quat('-Z', 'Y').to_euler()
fd = bpy.data.lights.new("F", 'AREA'); fd.energy = 20; fd.size = 4.0; fd.color = (0.7, 0.55, 1.0)
fill = bpy.data.objects.new("F", fd); scene.collection.objects.link(fill)
fill.location = (-2.8, 2.0, 1.8); fill.rotation_euler = (Vector((0, 0, 0.9)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new("C"); cd.lens = 46
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam)
cam.location = (2.0, -5.2, 2.5); target = Vector((0.0, 0.15, 0.95))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.26, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.32
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "smoothpets_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "smoothpets.blend")); print("SAVED"); print("DONE")
