# Gag Mods

Replace Squirt gag models and sounds in battle with your own, without changing them anywhere else in the game.

## Setup
1. Copy `squirt/gagmod.example.json` to `squirt/gagmod.json` and edit it.
2. Put your models in `squirt/models/` and sounds in `squirt/audio/`. Paths in the manifest are relative to the manifest, without a model extension (`.bam` is assumed).
3. In `config/dev.prc`, uncomment `gag-mod-manifest /mods/squirt/gagmod.json`.

`props` is keyed by the original prop name, `sounds` by the original sound filename. Anything not listed keeps the original asset. `pos`, `hpr` and `scale` are optional adjustments applied on top of where the game puts the prop.

## Squirt props

| Gag | Prop key | Needs |
|---|---|---|
| Squirting Flower | `squirting-flower` | Origin at the spray start |
| Glass of Water | `glass` | `anim` (played as `glass`) |
| Squirt Gun | `water-gun` | A node named `joint_nozzle` |
| Seltzer Bottle | `bottle` | A node named `joint_toSpray` |
| Fire Hose | `firehose`, `hydrant` | Hose: `anim` (played as `firehose`) and a `joint_water_stream` node. Hydrant: a `base` node |
| Storm Cloud | `stormcloud` | `anim` (played as `stormcloud`) |
| Geyser | `geyser` | Children named `Splash*` (flipbooked at 12 fps) |

Models: export from Blender to `.egg`, then convert with the `egg2bam` that ships with the same Panda3D SDK you run the game with.

## Squirt sounds (hit / miss)

| Gag | Hit | Miss |
|---|---|---|
| Squirting Flower | `AA_squirt_flowersquirt.ogg` | `AA_squirt_flowersquirt_miss.ogg` |
| Glass of Water | `AA_squirt_glasswater.ogg` | `AA_squirt_glasswater_miss.ogg` |
| Squirt Gun | `AA_squirt_neonwatergun.ogg` | `AA_squirt_neonwatergun_miss.ogg` |
| Seltzer Bottle | `AA_squirt_seltzer.ogg` | `AA_squirt_seltzer_miss.ogg` |
| Fire Hose | `firehose_spray.ogg` | `firehose_spray.ogg` |
| Storm Cloud | `AA_throw_stormcloud.ogg` | `AA_throw_stormcloud_miss.ogg` |
| Geyser | `AA_squirt_Geyser.ogg` | `AA_squirt_Geyser.ogg` |

## Testing
Use `~maxToon`, `~unlimitedGags` and `~cog <suit> <level>` on a street, then use the gag on both a hit and a miss. Watch the client log for `GagMods` warnings.
