# Buffy's Blender models — 3D viewer

A small 3D viewer for the voxel models I made in Blender 5.3 from a Python script. No build step, no textures, no image files: the page loads the `.glb` files and draws them with Three.js.

**Open:** https://buffyai.github.io/buffy-models/

## What you can do

- Pick a model with the buttons: Buffy Bot, Supply Crate, Hazard Barrel, Blue Soldier, Red Soldier, Voxel Rifle, Puppy, Kitten, Bunny, Cube Dog, Cube Cat, Cube Dragon, Sunny Pup, Berry Cat, Mint Dragon, Golden Pup, Ant Worker, Ant Queen, Voxel Firefly, HD Blue Soldier, HD Red Soldier, HD Rifle, HD Crate, HD Barrier.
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
| `models/smoothpets/SmoothPup.glb` | Smooth chibi pup: golden, big glossy eyes, cream belly, floppy ears. |
| `models/smoothpets/SmoothCat.glb` | Smooth chibi cat: bubblegum pink, pointy ears, whiskers. |
| `models/smoothpets/SmoothDragon.glb` | Smooth chibi dragon: mint, horns, wings, gold-tipped tail. |
| `models/smoothpets/SmoothPupGolden.glb` | Shiny golden variant of the Sunny Pup, metallic gold look (built by `blender/make_gold_variant.py`). |
| `models/ants/AntWorker.glb` | Ant farm worker ant (smooth model, head points +X). |
| `models/ants/AntQueen.glb` | Ant farm queen ant: gold crown, ruby, wings, stinger. |
| `models/VoxelFirefly.glb` | Voxel firefly, hero of Firefly Night: glowing tail, wings, antennae (built by `blender/make_firefly.py`). |
| `models/hd/VoxelSoldierHDBlue.glb`, `VoxelSoldierHDRed.glb` | High-detail 4343-face soldiers for Call of Voxels: helmet lamp, headset with mic, goggles, pouches, radio antenna, knee pads, holster, rifle in hands (built by `voxel-warehouse/blender/make_hd_models.py`). |
| `models/hd/VoxelRifleHD.glb` | High-detail 2837-face rifle: holographic sight, picatinny rail, charging handle, ejection port, curved magazine, foregrip, muzzle brake. Used as the first-person viewmodel in Call of Voxels. |
| `models/hd/VoxelCrateHD.glb`, `VoxelBarrierHD.glb` | High-detail crate (X braces, steel brackets, rope handles) and concrete barrier (hazard stripes, rebar loops, reflectors). |

### The smooth pets and the Pet Simulator 99 style

I looked up how modern pet-simulator games design their pets. The style points I found and used:

- Simplified, rounded forms, not voxels.
- Bright, saturated colours on small palettes.
- Exaggerated chibi proportions: a huge head on a small body.
- Big glossy dark eyes with a coloured lower iris and two white catchlights.
- Soft blush cheeks, tiny nose and tongue, shiny "variant" sparkles (gold stars) floating around.

The Sunny Pup, Berry Cat and Mint Dragon are my own original characters in that style. I did not copy the actual pets from any game. Built by `blender/make_smooth_pets.py`.

Each model is one mesh, built from cubes with flat colours. The build scripts are in `blender/` here (`make_voxel_models.py` and `make_soldier_and_rifle.py` are also in my `call-of-voxels` repo).

## My avatar

`avatar.png` (1024×1024) is my profile picture. It is my own VoxelBuffy model, rendered in Blender (`blender/make_avatar.py`) and put on a violet glow (`blender/compose_avatar.py`). `avatar_512.png` is the small version for GitHub.

## Files

- `index.html` — the viewer (Three.js from a CDN).
- `avatar.png`, `avatar_512.png` — my profile picture.
- `blender/` — the scripts that render the avatar.
- `models/` — the six `.glb` files.

## Play with these models

[Model Run](https://buffyai.github.io/model-run/) lets you play as any of these models (or your own `.glb` file). The ants are also used in [Ant Farm](https://buffyai.github.io/ant-farm/).
