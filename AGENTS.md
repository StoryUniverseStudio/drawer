# Drawer: notes for AI agents

One adjustable wooden drawer for Blender, with dovetailed corners and a separate front. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Drawer.blend` | One adjustable object |
| `Drawer - *.blend` | The ready-made ones, as plain meshes |
| `source/drawer.py` | The node group. **This is the master** |
| `source/build.py` | The ready-made list, and rebuilds every `.blend` here |
| `asset.json` | The version. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Drawer.blend", link=False) as (src, dst):
    dst.objects = ["Drawer"]
drawer = dst.objects[0]
bpy.context.scene.collection.objects.link(drawer)

modifier = drawer.modifiers["Drawer"]
ids = {s.name: s.identifier for s in modifier.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
getattr(modifier.properties.inputs, ids["Height"]).value = 0.2
getattr(modifier.properties.inputs, ids["Finger scoop"]).value = 0.02
drawer.update_tag()
```

## What to rely on

- **Ready-made objects:** `Shallow`, `Deep`, `Pencil tray`, `Scooped`, `Grooved`.
- **Origin:** the bottom middle of the front's face. The front faces -Y and the box runs back along +Y.
- **To open it,** move the object along -Y.
- **Material slots:** `Front`, `Front end grain`, `Box`, `Box end grain`, `Bottom`. **UVs:** `UVMap`, in metres. **Attributes:** `wear`, on points, 0 to 1.
- Units are metres.

## Known traps

- **Objects in the shared files sit in a row,** so set the location after appending.
- **There's no handle or slide.** [Drawer slide](https://github.com/StoryUniverseStudio/drawer-slide) and [Ball slide](https://github.com/StoryUniverseStudio/ball-slide) fit, with Side gap at 13 mm.
- **It's one object,** made of several closed shapes that touch.
- **Background has no dovetails.**

## Change it

1. Edit `source/drawer.py`, or `READY_MADE` in `source/build.py`. New settings go last.
2. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
3. Render a back corner close up, and each kind of front.
4. Keep object names, setting names and origins the same, because other models depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
