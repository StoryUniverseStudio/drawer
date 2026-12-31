# Drawer: notes for AI agents

One adjustable wooden drawer for Blender, with dovetailed corners and a separate front. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Drawer.blend` | One adjustable object |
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

- **Origin:** the bottom middle of the front's face. The front faces -Y and the box runs back along +Y.
- **To open it,** move the object along -Y.
- **Material slots:** `Front`, `Front end grain`, `Box`, `Box end grain`, `Bottom`. **UVs:** `UVMap`, in metres. **Attributes:** `wear`, on points, 0 to 1.
- Units are metres.

## Known traps

- **There's no handle or slide.** [Drawer slide](https://github.com/StoryUniverseStudio/drawer-slide) and [Ball slide](https://github.com/StoryUniverseStudio/ball-slide) fit, with Side gap at 13 mm.
- **It's one object,** made of several closed shapes that touch.
- **Background has no dovetails.**

## Change it

The script is `drawer/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render a back corner close up, and each kind of front, at all three detail levels.
