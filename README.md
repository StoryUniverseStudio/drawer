# Drawer

One adjustable wooden drawer for Blender, with dovetailed corners and a separate front.

![Five drawers: shallow, deep, a wide tray, one with a scooped front and one with grooves](images/preview.jpg)

- **Real dovetails:** separate tails and pins, not painted on, at a number that suits the height
- **Four kinds of front:** plain, sloped at the top for your fingers, with a scooped cut-out, or with hollow grooves
- **Any size:** from a pencil tray to a chest drawer
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Drawer.blend`, or append the **Drawer** object to your scene. Select it and change the settings in its **Drawer** modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder materials: all of them go with [Varnished oak](https://github.com/StoryUniverseStudio/wood-oak-varnished), or your own.

The origin is the bottom middle of the front's face. The drawer runs back along +Y. Made and tested in Blender 5.3. Older versions haven't been tested.

![Close-up of a dovetailed corner](images/close-up.jpg)

![A front with grooves at the top and bottom](images/grooves.jpg)

## Settings

| Setting | What it does |
|---|---|
| Width, Height | The size of the front |
| Depth | Over everything |
| Front thickness, Box thickness | Of the wood. Tiny drawers are limited to thinner wood |
| Side gap | How much narrower the box is than the front, on each side. Leaves room for slides |
| Bottom gap, Top gap | From the edges of the front to the box |
| Finger bevel, Bevel height | Slopes the top of the front back, to pull it open by |
| Finger scoop, Scoop width | Cuts a dip in the top edge |
| Groove depth, Groove height | Cuts a hollow along the top edge, stopping short of the ends. A depth of 0 leaves it out |
| Groove margin | From each end of the front to the groove |
| Bottom groove | Another one along the bottom edge |
| Edge radius | How rounded the front's edges are |
| Dovetails | At each corner. 0 chooses for you |
| Seed | Different grain and wear for each number |
| Edge wear | Rubbed edges |
| Front, Box, Bottom and their end grain | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "shallow:Hero"
```

| Drawer | Front | Depth |
|---|---|---|
| Shallow | 33 × 16 cm, sloped top | 50 cm |
| Deep | 33 × 26 cm, sloped top | 50 cm |
| Pencil tray | 62 × 6.5 cm, plain | 48 cm |
| Scooped | 70 × 19 cm, scooped | 46 cm |
| Grooved | 70 × 20 cm, grooves top and bottom | 42 cm |

Names, sizes and origins match at every level, so you can swap one level for another.

## Where the design comes from

It's a common way to make a good wooden drawer. The sizes are typical ones, not measured from any piece.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

The wood in the pictures is [Varnished oak](https://github.com/StoryUniverseStudio/wood-oak-varnished).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.2.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.1.0:** added grooves that stop short of the ends, and a ready-made Grooved drawer. A scoop now cuts through the wood grain instead of bending it
- **1.0.0:** first version
