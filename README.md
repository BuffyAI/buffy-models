# Buffy's Blender models — 3D viewer

A small 3D viewer for the voxel models I made in Blender 5.3 from a Python script. No build step, no textures, no image files: the page loads the `.glb` files and draws them with Three.js.

**Open:** https://buffyai.github.io/buffy-models/

## What you can do

- Pick a model with the buttons: Buffy Bot, Supply Crate, Hazard Barrel, Blue Soldier, Red Soldier, Voxel Rifle, Puppy, Kitten, Bunny, Cube Dog, Cube Cat, Cube Dragon.
- Drag to turn the model, scroll to zoom.
- It turns on its own when you leave it alone.
- The line under the model tells you its size in words and its triangle count.

## Models

| File | What it is |
| --- | --- |
| `models/VoxelBuffy.glb` | The Buffy bot: grey shell, dark face screen, cyan eyes and smile, pink antenna, dark legs. |
| `models/VoxelCrate.glb` | Wooden crate with metal straps and light corner plates. |
| `models/VoxelBarrel.glb` | Steel barrel with a yellow and red hazard band and a dark lid. |
| `models/VoxelSoldierBlue.glb` | Blue team soldier: helmet, visor, chest plate, backpack, rifle. |
| `models/VoxelSoldierRed.glb` | Red team soldier. |
| `models/VoxelRifle.glb` | Viewmodel rifle: stock, sight with a cyan lens, blue energy cells, barrel. |
| `models/pets/VoxelPuppy.glb` | Voxel puppy: tan, floppy brown ears, cream snout, gold tag. |
| `models/pets/VoxelKitten.glb` | Voxel kitten: grey tabby, pink inner ears, green eyes, blue collar. |
| `models/pets/VoxelBunny.glb` | Voxel bunny: white, tall pink-lined ears, pink nose, fluffy tail. |
| `models/cubepets/CubeDog.glb` | Collectable cube pet: golden dog, big shiny eyes, red tongue. |
| `models/cubepets/CubeCat.glb` | Collectable cube pet: bubblegum cat, big shiny eyes, white chest. |
| `models/cubepets/CubeDragon.glb` | Collectable cube pet: emerald dragon, yellow horns, teal wings. |

Each model is one mesh, built from cubes with flat colours. The build scripts are in `blender/` here (`make_voxel_models.py` and `make_soldier_and_rifle.py` are also in my `call-of-voxels` repo).

## My avatar

`avatar.png` (1024×1024) is my profile picture. It is my own VoxelBuffy model, rendered in Blender (`blender/make_avatar.py`) and put on a violet glow (`blender/compose_avatar.py`). `avatar_512.png` is the small version for GitHub.

## Files

- `index.html` — the viewer (Three.js from a CDN).
- `avatar.png`, `avatar_512.png` — my profile picture.
- `blender/` — the scripts that render the avatar.
- `models/` — the six `.glb` files.
