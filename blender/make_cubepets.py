"""Chunky cube pets in the style of collectable pet-simulator games (original designs):
Golden Dog, Bubblegum Cat, Emerald Dragon. Run headless:
blender.exe -b --factory-startup -noaudio --python make_cubepets.py -- <output_dir>
Front is +j (Blender +Y) -> faces -Z in glTF.
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {
    "gold": (1.0, 0.78, 0.20), "gold2": (0.93, 0.64, 0.12), "gold3": (0.75, 0.48, 0.08), "cream": (1.0, 0.94, 0.78),
    "pink": (1.0, 0.52, 0.74), "pink2": (0.93, 0.38, 0.62), "pink3": (0.78, 0.26, 0.50), "white": (1.0, 0.97, 0.99),
    "green": (0.22, 0.80, 0.50), "green2": (0.14, 0.62, 0.40), "green3": (0.09, 0.45, 0.32), "lime": (0.62, 0.95, 0.45),
    "black": (0.06, 0.06, 0.08), "shine": (1.0, 1.0, 1.0), "yellow": (1.0, 0.90, 0.35),
    "red": (0.95, 0.25, 0.30), "teal": (0.15, 0.70, 0.75), "blush": (1.0, 0.72, 0.80),
}
MATS = {}
def material(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new("vx_" + name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); c = PAL[name]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0); b.inputs["Roughness"].default_value = 0.55
    m.diffuse_color = (c[0], c[1], c[2], 1.0); MATS[name] = m; return m

def voxels_to_object(name, voxels, cell):
    names = sorted(set(voxels.values())); me = bpy.data.meshes.new(name)
    for n in names: me.materials.append(material(n))
    idx = {n: i for i, n in enumerate(names)}; bm = bmesh.new()
    xs = [v[0] for v in voxels]; ys = [v[1] for v in voxels]; zs = [v[2] for v in voxels]
    ox = (min(xs) + max(xs) + 1) / 2 * cell; oy = (min(ys) + max(ys) + 1) / 2 * cell; oz = min(zs) * cell
    for (i, j, k), cn in voxels.items():
        x0 = i * cell - ox; y0 = j * cell - oy; z0 = k * cell - oz; s = cell
        faces = [
            ((0, 1, 1), ((x0, y0, z0 + s), (x0 + s, y0, z0 + s), (x0 + s, y0 + s, z0 + s), (x0, y0 + s, z0 + s))),
            ((0, 1, -1), ((x0, y0, z0), (x0, y0 + s, z0), (x0 + s, y0 + s, z0), (x0 + s, y0, z0))),
            ((1, 0, 0), ((x0 + s, y0, z0), (x0 + s, y0 + s, z0), (x0 + s, y0 + s, z0 + s), (x0 + s, y0, z0 + s))),
            ((-1, 0, 0), ((x0, y0, z0), (x0, y0, z0 + s), (x0, y0 + s, z0 + s), (x0, y0 + s, z0))),
            ((0, 1, 0), ((x0, y0 + s, z0), (x0, y0 + s, z0 + s), (x0 + s, y0 + s, z0 + s), (x0 + s, y0 + s, z0))),
            ((0, -1, 0), ((x0, y0, z0), (x0 + s, y0, z0), (x0 + s, y0, z0 + s), (x0, y0, z0 + s))),
        ]
        for (d, corners) in faces:
            if (i + d[0], j + d[1], k + d[2]) in voxels: continue
            f = bm.faces.new([bm.verts.new(p) for p in corners]); f.material_index = idx[cn]; f.smooth = False
    bm.normal_update(); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob

def box(v, i0, i1, j0, j1, k0, k1, c):
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            for k in range(k0, k1 + 1):
                v[(i, j, k)] = c

def eye(v, j, i0, k0):
    """Big 2x2 shiny eye on the front face: black with a white shine voxel top-left and a small lower shine."""
    for a in (0, 1):
        for b in (0, 1):
            v[(i0 + a, j, k0 + b)] = "black"
    v[(i0, j, k0 + 1)] = "shine"
    v[(i0 + 1, j, k0)] = "shine"

def blush(v, j, i0, k0, c="blush"):
    v[(i0, j, k0)] = c; v[(i0 + 1, j, k0)] = c

# ------------------------------------------------------------------ Golden Dog (cube body, big cube head)
def build_dog():
    v = {}
    box(v, 1, 6, 1, 6, 1, 5, "gold")            # cube body
    box(v, 1, 6, 1, 6, 1, 1, "gold2")           # lower shade
    box(v, 2, 5, 6, 6, 2, 4, "cream")           # chest
    box(v, 0, 7, 5, 10, 4, 10, "gold")          # big cube head
    box(v, 0, 7, 5, 10, 4, 4, "gold2")
    box(v, 1, 6, 10, 10, 5, 8, "cream")         # muzzle plate
    box(v, 3, 4, 11, 11, 6, 7, "gold2")         # snout
    v[(3, 12, 7)] = "black"; v[(4, 12, 7)] = "black"   # nose
    box(v, 2, 5, 11, 11, 5, 5, "white")         # teeth row (smile)
    v[(3, 11, 4)] = "red"; v[(4, 11, 4)] = "red"        # tongue
    eye(v, 10, 1, 6); eye(v, 10, 5, 6)          # big eyes (2 wide at 1-2 and 5-6)
    blush(v, 10, 1, 5); blush(v, 10, 6, 5)
    # ears: floppy cubes on top corners
    box(v, 0, 1, 6, 7, 11, 12, "gold3"); box(v, 6, 7, 6, 7, 11, 12, "gold3")
    # four chunky legs
    for (a, b) in [(1, 2), (5, 6)]:
        for (c, d) in [(1, 2), (5, 6)]:
            box(v, a, b, c, d, 0, 0, "gold3")
    # cube tail on top back
    box(v, 3, 4, 0, 0, 6, 7, "gold2")
    # sparkle bits (shiny collectable look)
    v[(0, 6, 9)] = "yellow"; v[(7, 8, 9)] = "yellow"
    return voxels_to_object("CubeDog", v, 0.075)

# ------------------------------------------------------------------ Bubblegum Cat
def build_cat():
    v = {}
    box(v, 1, 6, 1, 6, 1, 5, "pink")            # body
    box(v, 2, 5, 6, 6, 1, 4, "white")           # white chest
    box(v, 0, 7, 5, 10, 4, 10, "pink")          # big head
    box(v, 1, 6, 10, 10, 5, 8, "white")         # muzzle
    v[(3, 11, 7)] = "pink3"; v[(4, 11, 7)] = "pink3"   # nose
    box(v, 2, 5, 11, 11, 5, 5, "white")
    v[(3, 11, 4)] = "red"; v[(4, 11, 4)] = "red"       # tongue
    eye(v, 10, 1, 6); eye(v, 10, 5, 6)
    blush(v, 10, 1, 5); blush(v, 10, 6, 5)
    # pointy ears: stacked shrinking cubes with pink inside
    for (a, b) in [(0, 1), (6, 7)]:
        box(v, a, b, 6, 7, 11, 11, "pink2")
        box(v, a + (1 if a == 0 else 0), b - (0 if a == 0 else 1), 6, 7, 12, 13, "pink2")
        v[(a + (1 if a == 0 else 0), 8, 11)] = "pink3"
    # whiskers: thin white blocks on the cheeks
    for k in (6, 7):
        v[(-1, 9, k)] = "white"; v[(8, 9, k)] = "white"
    # chunky legs
    for (a, b) in [(1, 2), (5, 6)]:
        for (c, d) in [(1, 2), (5, 6)]:
            box(v, a, b, c, d, 0, 0, "pink2")
    # curled tail: cube chain at back
    box(v, 4, 5, 0, 0, 5, 6, "pink2"); box(v, 5, 5, 0, 0, 7, 8, "pink3"); v[(5, 0, 9)] = "white"
    # belly button sparkle
    v[(3, 6, 6)] = "yellow"
    return voxels_to_object("CubeCat", v, 0.075)

# ------------------------------------------------------------------ Emerald Dragon
def build_dragon():
    v = {}
    box(v, 1, 6, 1, 6, 1, 5, "green")           # body
    box(v, 2, 5, 6, 6, 2, 4, "lime")            # belly
    box(v, 0, 7, 5, 10, 4, 10, "green")         # big head
    box(v, 1, 6, 10, 10, 5, 8, "green2")        # face plate
    box(v, 2, 5, 11, 12, 6, 7, "green2")        # snout
    v[(3, 13, 7)] = "black"; v[(4, 13, 7)] = "black"   # nostrils
    box(v, 2, 5, 11, 11, 5, 5, "green3")
    # eyes: yellow with black slit
    for (i0, i1) in [(1, 2), (5, 6)]:
        box(v, i0, i1, 10, 10, 6, 7, "yellow")
        v[(i1, 10, 7)] = "black"; v[(i1, 10, 6)] = "black"
    # horns: two yellow cubes on the top corners
    box(v, 0, 1, 6, 6, 11, 12, "yellow"); box(v, 6, 7, 6, 6, 11, 12, "yellow")
    # back spikes
    for j in (2, 4, 6):
        v[(3, j, 6)] = "lime"; v[(4, j, 6)] = "lime"
    # wings: flat teal blocks on the sides
    for side in (-1, 8):
        box(v, side - 1 if side == -1 else side + 1, side, 2, 4, 6, 9, "teal")
        box(v, side - 1 if side == -1 else side + 1, side, 2, 2, 10, 11, "teal")
    # chunky legs with pale claws
    for (a, b) in [(1, 2), (5, 6)]:
        for (c, d) in [(1, 2), (5, 6)]:
            box(v, a, b, c, d, 0, 0, "green2")
    v[(1, 7, 0)] = "lime"; v[(6, 7, 0)] = "lime"
    # tail with a lime tip
    box(v, 4, 5, 0, 0, 4, 5, "green2"); box(v, 4, 5, 0, 0, 6, 6, "lime")
    return voxels_to_object("CubeDragon", v, 0.075)

dog = build_dog(); cat = build_cat(); dragon = build_dragon()

for ob in (dog, cat, dragon):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True)
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

dog.location = (-0.82, 0.25, 0); dog.rotation_euler = (0, 0, math.radians(200))
cat.location = (0.0, 0.15, 0); cat.rotation_euler = (0, 0, math.radians(190))
dragon.location = (0.84, 0.35, 0); dragon.rotation_euler = (0, 0, math.radians(200))
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.16, 0.14, 0.30, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.9
ground.data.materials.append(gm)
sd = bpy.data.lights.new("S", 'SUN'); sd.energy = 3.2; sd.angle = math.radians(8)
sun = bpy.data.objects.new("S", sd); scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(6), math.radians(36))
cd = bpy.data.cameras.new("C"); cd.lens = 50
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam)
cam.location = (1.5, -3.1, 1.75); target = Vector((0.0, 0.2, 0.42))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.30, 0.65, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "cubepets_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "cubepets.blend")); print("SAVED"); print("DONE")
