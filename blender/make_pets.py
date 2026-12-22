"""Voxel pets (puppy, kitten, bunny) for a pet game. Run headless:
blender.exe -b --factory-startup -noaudio --python make_pets.py -- <output_dir>
Front of every pet is +j (Blender +Y), so in glTF they face -Z.
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {
    "tan": (0.80, 0.58, 0.34), "tan2": (0.68, 0.47, 0.26), "cream": (0.95, 0.86, 0.72),
    "dbrown": (0.35, 0.22, 0.12), "black": (0.07, 0.07, 0.08), "white": (0.95, 0.95, 0.96),
    "white2": (0.84, 0.85, 0.88), "grey": (0.55, 0.57, 0.62), "grey2": (0.42, 0.44, 0.49),
    "pink": (1.0, 0.62, 0.72), "green": (0.25, 0.85, 0.35), "blue": (0.25, 0.55, 0.95),
    "nose": (0.85, 0.45, 0.55), "gold": (0.95, 0.78, 0.25),
}
MATS = {}
def material(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new("vx_" + name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); c = PAL[name]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0); b.inputs["Roughness"].default_value = 0.75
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

# ------------------------------------------------------------------ puppy (cell 0.06, about 0.66 m long)
def build_puppy():
    v = {}
    box(v, 2, 5, 1, 7, 1, 4, "tan")                 # body
    box(v, 2, 5, 1, 7, 1, 1, "tan2")               # belly shade
    box(v, 3, 4, 7, 7, 2, 3, "cream")              # chest
    box(v, 1, 6, 8, 11, 3, 7, "tan")               # head
    box(v, 2, 5, 11, 11, 4, 6, "tan2")             # muzzle base
    box(v, 3, 4, 12, 13, 4, 5, "cream")            # snout
    box(v, 3, 4, 13, 13, 5, 5, "black")            # nose
    box(v, 2, 2, 11, 11, 6, 6, "black"); box(v, 5, 5, 11, 11, 6, 6, "black")   # eyes
    v[(2, 11, 5)] = "cream"; v[(5, 11, 5)] = "cream"
    box(v, 1, 1, 8, 9, 7, 9, "dbrown"); box(v, 6, 6, 8, 9, 7, 9, "dbrown")     # floppy ears
    box(v, 2, 3, 2, 3, 0, 0, "cream"); box(v, 4, 5, 2, 3, 0, 0, "cream")       # front paws
    box(v, 2, 3, 6, 7, 0, 0, "cream"); box(v, 4, 5, 6, 7, 0, 0, "cream")       # back paws
    box(v, 2, 3, 1, 3, 0, 0, "tan2"); box(v, 4, 5, 1, 3, 0, 0, "tan2")
    box(v, 2, 3, 5, 7, 0, 0, "tan2"); box(v, 4, 5, 5, 7, 0, 0, "tan2")
    box(v, 3, 4, 0, 0, 4, 5, "tan"); box(v, 3, 4, 0, 0, 6, 6, "cream")         # tail up
    box(v, 3, 4, 12, 12, 2, 3, "gold")             # collar tag
    return voxels_to_object("VoxelPuppy", v, 0.06)

# ------------------------------------------------------------------ kitten (grey tabby)
def build_kitten():
    v = {}
    box(v, 2, 5, 1, 6, 1, 4, "grey")               # body
    box(v, 3, 4, 2, 6, 1, 2, "white")              # white belly / chest
    box(v, 1, 6, 6, 9, 3, 7, "grey")               # head
    box(v, 2, 5, 9, 9, 4, 6, "grey2")              # cheeks
    box(v, 3, 4, 9, 9, 4, 5, "white")              # muzzle
    v[(3, 10, 5)] = "pink"; v[(4, 10, 5)] = "pink" # nose
    box(v, 2, 2, 9, 9, 6, 6, "green"); box(v, 5, 5, 9, 9, 6, 6, "green")        # eyes
    v[(2, 9, 6)] = "black"; v[(5, 9, 6)] = "black"
    # ears
    for (a, b) in [(1, 2), (5, 6)]:
        v[(a, 7, 8)] = "grey"; v[(b, 7, 8)] = "grey"
        v[(a, 7, 9)] = "grey"; v[(b, 7, 9)] = "grey"
        v[(a + (1 if a == 1 else 0), 7, 8)] = "pink"
    v[(1, 7, 10)] = "grey2"; v[(6, 7, 10)] = "grey2"
    # stripes on the head and back
    for j in (2, 4):
        box(v, 2, 5, j, j, 4, 4, "grey2")
    box(v, 3, 4, 7, 8, 7, 7, "grey2")
    # paws
    box(v, 2, 3, 6, 7, 0, 0, "white"); box(v, 4, 5, 6, 7, 0, 0, "white")
    box(v, 2, 3, 1, 2, 0, 0, "white"); box(v, 4, 5, 1, 2, 0, 0, "white")
    # tail: goes back and curls up
    box(v, 4, 5, 0, 0, 3, 4, "grey"); box(v, 4, 5, 0, 0, 5, 6, "grey2"); box(v, 4, 4, 0, 0, 7, 7, "grey")
    box(v, 3, 4, 9, 9, 3, 3, "blue")               # blue collar
    return voxels_to_object("VoxelKitten", v, 0.06)

# ------------------------------------------------------------------ bunny (white, long ears)
def build_bunny():
    v = {}
    box(v, 2, 5, 1, 5, 0, 4, "white")              # body
    box(v, 2, 5, 1, 5, 0, 0, "white2")             # belly shade
    box(v, 3, 4, 5, 5, 1, 3, "white2")             # chest
    box(v, 1, 6, 5, 8, 3, 6, "white")              # head
    box(v, 2, 5, 8, 8, 4, 5, "white2")             # face shade
    v[(3, 9, 4)] = "nose"; v[(4, 9, 4)] = "nose"   # pink nose
    v[(2, 8, 5)] = "black"; v[(5, 8, 5)] = "black" # eyes
    v[(2, 8, 4)] = "pink"; v[(5, 8, 4)] = "pink"   # cheeks
    # long ears: two towers with pink inside
    for i in (2, 5):
        box(v, i, i, 5, 6, 7, 10, "white")
        v[(i, 6, 8)] = "pink"; v[(i, 6, 9)] = "pink"; v[(i, 6, 10)] = "grey" if False else "pink"
    box(v, 1, 1, 5, 6, 7, 8, "white"); box(v, 6, 6, 5,6, 7, 8, "white") if False else None
    # whiskers (tiny blocks on the sides of the muzzle)
    v[(1, 8, 4)] = "white2"; v[(6, 8, 4)] = "white2"
    # feet: big bunny feet at the front
    box(v, 2, 3, 5, 7, 0, 0, "white2"); box(v, 4, 5, 5, 7, 0, 0, "white2")
    box(v, 2, 3, 1, 2, 0, 0, "white2"); box(v, 4, 5, 1, 2, 0, 0, "white2")
    # fluffy tail
    box(v, 2, 3, 0, 0, 2, 3, "white"); box(v, 4, 5, 0, 0, 2, 3, "white")
    box(v, 3, 4, 0, 0, 1, 4, "white")
    return voxels_to_object("VoxelBunny", v, 0.06)

puppy = build_puppy(); kitten = build_kitten(); bunny = build_bunny()

for ob in (puppy, kitten, bunny):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True)
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

# preview
puppy.location = (-0.62, 0.15, 0); puppy.rotation_euler = (0, 0, math.radians(200))
kitten.location = (0.06, 0.25, 0); kitten.rotation_euler = (0, 0, math.radians(195))
bunny.location = (0.66, 0.05, 0); bunny.rotation_euler = (0, 0, math.radians(185))
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("G"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.22, 0.28, 0.24, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.95
ground.data.materials.append(gm)
sd = bpy.data.lights.new("S", 'SUN'); sd.energy = 3.6; sd.angle = math.radians(8)
sun = bpy.data.objects.new("S", sd); scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(48), math.radians(6), math.radians(38))
cd = bpy.data.cameras.new("C"); cd.lens = 50
cam = bpy.data.objects.new("C", cd); scene.collection.objects.link(cam)
cam.location = (1.35, -2.55, 1.45); target = Vector((0.02, 0.12, 0.22))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.62, 0.80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.65
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "pets_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "pets.blend")); print("SAVED"); print("DONE")
