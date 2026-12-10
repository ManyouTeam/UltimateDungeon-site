# 🏗️ External structure imports and jigsaw pools

Use `voxelAsset` in a `.droom.json` room to import vanilla structure-block `.nbt`, WorldEdit or Axiom Sponge `.schem` v2/v3, or a vanilla or third-party data pack's jigsaw structures. The importer reads blocks and decorative entity/block-entity NBT. Material mappings, replacements, markers, POI rules, and pools connect the assets to UltimateDungeon themes, personal loot, encounters, room locks, and objectives.

## The 12 `voxelAsset` fields

Assets belong under the pack's `rooms/` directory. Limits: **16 MiB** compressed, **256 blocks** per axis, and **8,388,608 blocks** total.

| Field | Required | Default | Rules |
| --- | --- | --- | --- |
| `format` | Yes | — | `"structure-nbt"` for vanilla `.nbt` or `"schem"` for Sponge `.schem` v2/v3. |
| `path` | Yes | — | File relative to the room's directory. Extension must match the format and the path must stay inside the directory. |
| `offset` | No | `[0, 0, 0]` | Translation into room-local coordinates. Every translated non-air block must fit inside `reservedVolumes`. |
| `sourceDataVersion` | No | Unchecked | Integer; reject the asset if its header `DataVersion` differs. |
| `materialMap` | No | `{}` | Map a source block ID or exact state to a theme `@slot` or `@air`. Every key must occur in the source. Geometry family, standing support, and connection group must match the slot contract. |
| `blockReplacements` | No | `{}` | Replace source palette blocks with fixed `minecraft:...` blocks before the material map. Every key must be in the source palette. |
| `markerBindings` | No | `{}` | Convert data markers by name or `name@x,y,z` to POIs. Supports relative `standOffset`, not explicit `position`. A missing ID becomes `nbt_<x>_<y>_<z>`. Every binding must match. |
| `poiRules` | No | `[]` | Up to 64 ordered rules converting chests, barrels, and spawners to `loot`/`mob` POIs based on block and NBT. |
| `jigsawPools` | No | — | Vanilla data pack object with `dataRoot` and `roomIds`, or relative `.jigsaw.json` file. |
| `jigsawSockets` | No | `{}` | Connector overrides by jigsaw name or `name@x,y,z`. |
| `blockGeometry` | No | — | Relative `*.block-geometry.json` override, ahead of the pack's `block-geometry.json`. |
| `discardUnsupportedData` | No | `false` | Allow unbound structure/jigsaw markers, unknown mod markers, or format-conversion `losses` to be discarded. By default they cause a load error. |

The default block list contains nine IDs: `minecraft:spawner`, `minecraft:trial_spawner`, the three command blocks, `minecraft:tnt`, `minecraft:jigsaw`, `minecraft:structure_block`, and `minecraft:structure_void`. Blocked states become air even when a material mapping matches. `poiRules`, `markerBindings`, and `jigsawPools` still take precedence and consume their markers. A blocked `poiRules.replaceBlock` or processor output is a validation error.

Use the [global import settings](../global-options.md#external-structure-import-rules) to add blocked IDs or exempt a default ID. For example, a mechanism may need TNT; keep construction markers such as jigsaws, structure blocks, and structure voids blocked unless the build needs them. Allowing a block does not restore extra entity or block-entity NBT. Unbound marker NBT still follows `discardUnsupportedData`. Offline room tools use the built-in list.

The [global import allowlists](../global-options.md) select decorations such as frames, paintings, armor stands, and signs. Signs retain plain text rather than clickable commands, imported entities are protected from damage and equipment changes, and the temporary world cleans them up at the end of the run.

## Convert chests and spawners with `poiRules`

The first matching entry wins. Explicit `pois` and `markerBindings` take priority. A room accepts up to 64 rules.

| Field | Default | Rules |
| --- | --- | --- |
| `match.blocks` | Required | One or more vanilla IDs without block properties, e.g. `minecraft:chest`. |
| `match.hasNbt` | `[]` | Every listed dot-separated NBT path must exist, e.g. `LootTable` or `SpawnData.entity.id`. |
| `replaceBlock` | `minecraft:air` | Safe vanilla block written at the position; must be air (can be omitted) if `poi.blockSlot` is set. |
| `poi.idPrefix` | Required | Matches `[a-z0-9_:-]{1,64}`. Output is `<idPrefix>_<x>_<y>_<z>` using source coordinates, stable after room rotation. |
| `poi.type` | Required | `loot` or `mob` only. |
| `poi.blockSlot` | `null` | Placed `@slot`. Required for `loot` (`CHEST` family) and whenever `state` is present. |
| `poi.state` | `{}` | Additional block state properties on the slot. |
| `poi.facing` | `null` | Overrides inherited facing. |
| `poi.inheritFacing` | Same as `standByFacing` | Inherits source `facing`. With a slot and a horizontal direction, fills in the slot's facing property. |
| `poi.standByFacing` | `false` | Stand one block forward. Requires horizontal facing and excludes `standOffset`. For an upward-facing barrel, supply a horizontal facing or use an offset. |
| `poi.standOffset` | `null` | Relative `[dx, dy, dz]` offset for interaction; mutually exclusive with `standByFacing`. |
| `poi.profile` | `null` | Loot table or encounter ID. Supports `{nbt.<path>}`. |
| `poi.tags` | `[]` | Extra tags. Supports `{nbt.<path>}`. |

In `poi.profile` and `poi.tags`, `{nbt.LootTable}` or `{nbt.SpawnData.entity.id}` extracts a source string or number. Missing or blank values fail loading, so include their paths in `match.hasNbt`.

```json
"voxelAsset": {
  "format": "structure-nbt",
  "path": "wda/keep/hall.nbt",
  "poiRules": [
    {
      "match": {
        "blocks": ["minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest"],
        "hasNbt": ["LootTable"]
      },
      "poi": {
        "idPrefix": "hall_loot",
        "type": "loot",
        "blockSlot": "@container",
        "profile": "keep_treasure",
        "standByFacing": true,
        "tags": ["{nbt.LootTable}"]
      }
    },
    {
      "match": {
        "blocks": ["minecraft:spawner"],
        "hasNbt": ["SpawnData.entity.id"]
      },
      "replaceBlock": "minecraft:air",
      "poi": {
        "idPrefix": "hall_mob",
        "type": "mob",
        "profile": "keep_guard",
        "tags": ["{nbt.SpawnData.entity.id}"]
      }
    }
  ]
}
```

To retain vanilla loot with personal chest handling, use `vanilla-loot.tables` in the UD loot table (such as `keep_treasure`). For spawners that use `SpawnData.id`, add a rule for that path.

## Jigsaw pools and socket overrides

### Vanilla data pack object (recommended)

Put the pack's `data` folder under `rooms/` (for example `rooms/wda/data`) and put an object in `voxelAsset.jigsawPools`:

```json
"jigsawPools": {
  "dataRoot": "wda/data",
  "roomIds": {
    "wda:keep/hall": "keep_hall",
    "wda:keep/stair": "keep_stair",
    "wda:keep/terminator": "keep_terminator"
  }
}
```

The importer follows jigsaw `pool` references and fallbacks, reading `data/<namespace>/worldgen/template_pool/<path>.json` and referenced `worldgen/processor_list/<path>.json`.

### Standalone `.jigsaw.json` library

Set `voxelAsset.jigsawPools` to a relative path such as `"keep/pools.jigsaw.json"`:

```json
{
  "formatVersion": 1,
  "roomIds": {
    "demo:hall": "demo_hall"
  },
  "pools": [
    {
      "name": "demo:corridors",
      "fallback": "minecraft:empty",
      "elements": [
        {
          "weight": 10,
          "element": {
            "element_type": "minecraft:single_pool_element",
            "location": "demo:hall",
            "projection": "rigid",
            "processors": "minecraft:empty"
          }
        }
      ]
    }
  ]
}
```

| Item | Limits and support |
| --- | --- |
| JSON file | Up to 256 KiB (262,144 bytes) per library, template pool, or processor list. |
| Count | Up to 128 pools, 128 elements per pool, and 512 `roomIds` mappings. |
| Fallback | At most 8 levels. Cycles are rejected. |
| Weight | Integer `1–10000`. |
| Element type | `minecraft:single_pool_element`, `minecraft:legacy_single_pool_element`, or `minecraft:empty_pool_element`; other types fail loading. |
| Projection | `rigid` or `terrain_matching`. Terrain matching projects column by column and is only for terminal fragments without POIs. |

### The seven `jigsawSockets` fields

Each jigsaw creates `jigsaw_<x>_<y>_<z>`. Override by `name` or `name@x,y,z` using original source coordinates.

| Field | Default | Rules |
| --- | --- | --- |
| `width` | Vanilla `1`; standalone `3` | Opening width `1–256`. |
| `height` | Vanilla horizontal `2`, vertical `1`; standalone `3` | Horizontal `2–256`; vertical `1–256`. |
| `sealSlot` | `"@wall_primary"` | Theme slot sealing unused openings. |
| `apertureOffset` | `[0, 0, 0]` | Move the opening from the jigsaw block to the actual passage. The lookup key still uses the source block position. |
| `insideStandOffset` | One block opposite `facing` | Relative to the shifted opening anchor. |
| `traversal` | Horizontal `walk`; vertical `ladder` | `walk`, `stairs`, `ladder`, or `lift`. |
| `tag` | `"<traversal>_<width>x<height>"` | Both ends must match. |

When several sockets point to the same opening, the plugin tries them in seed order and connects at most one. Unselected sockets do not seal an opening already used.

### Use a pool in a dungeon profile

Set `topology: jigsaw_stitch` and configure depth and background terrain. See [Layout, floors, and topology](../profiles/layout-and-floors.md) and [Terrain generation](../profiles/terrain.md).

```yaml
layout:
  topology: jigsaw_stitch
  room-count: 24
  start-y: 80
  size: 6
  max_distance_from_center: 160
terrain:
  type: procedural
  level: 79
  adaptation:
    mode: beard_thin
```

## Supported structure processors

With `jigsawPools.dataRoot`, inline and named processor lists are supported, with up to **64 processors per list** and **128 rules per `minecraft:rule`**:

Place up to two loot chests in place of wooden planks in each child structure:

```json
{
  "processor_type": "minecraft:capped",
  "limit": 2,
  "delegate": {
    "processor_type": "minecraft:rule",
    "rules": [{
      "input_predicate": {"predicate_type": "minecraft:tag_match", "tag": "#minecraft:planks"},
      "location_predicate": {"predicate_type": "minecraft:always_true"},
      "output_state": {"Name": "minecraft:chest"},
      "block_entity_modifier": {"type": "minecraft:append_loot", "loot_table": "minecraft:chests/simple_dungeon"}
    }]
  }
}
```

| Processor | What it does |
| --- | --- |
| `minecraft:capped` | Runs `delegate` after the ordinary passes and accepts up to `limit` changed blocks per piece. Use a nonnegative integer or a vanilla integer provider, such as `minecraft:uniform`. |
| `minecraft:protected_blocks` | Skips writes over terrain matching `value`: a block ID, list of IDs, or block tag. |
| `minecraft:gravity` | Places a block at the heightmap's first free Y plus its source Y and `offset` (default `0`). `heightmap` defaults to `WORLD_SURFACE_WG`. Requires an offline-sampleable non-void background and enough vertical reservation. |
| `minecraft:block_age`, `minecraft:blackstone_replace` | Age stone and related shapes (`mossiness`) or replace compatible blocks with blackstone variants. |
| `minecraft:lava_submerged_block` | Preserves sampled lava instead of placing a block that lacks a full collision shape, as determined by UD's offline block geometry. |
| `minecraft:jigsaw_replacement` | Uses an unbound source jigsaw's `final_state`. `structure_void` means no write. Jigsaws already bound as UD connectors or POIs keep their existing behavior. |
| `minecraft:nop`, `minecraft:block_ignore`, `minecraft:block_rot`, `minecraft:rule` | The ordinary passes support the existing ignore, decay and predicate-based rules. |

- **Tags:** `minecraft:tag_match` works in both `input_predicate` and `location_predicate`; the `tag` field accepts `#minecraft:planks` or `minecraft:planks`. UD includes the Minecraft 26.3 block tags and reads pack definitions from `data/<namespace>/tags/block/<path>.json`. Pack tags can reference other tags and use `replace: true`. Local tag changes affect the content revision.
- **Loot:** `append_loot` sets a server-registered loot table and a deterministic seed on the output (for example a chest or suspicious gravel). `passthrough` and `clear` control retained imported data; `append_static` accepts only `LootTable` and optional `LootTableSeed`. Raw block-entity NBT is still filtered. Processor output follows the schematic import block list.
- **Other predicates:** Block tests support `always_true`, `block_match`, `random_block_match`, `blockstate_match`, and `random_blockstate_match`. Position tests also support `linear_pos` and `axis_aligned_linear_pos` (`min_chance`, `max_chance`, `min_dist`, `max_dist`, `axis`).

## Offline block geometry (`block-geometry.json`)

Offline geometry and theme validators use bundled `block-geometry-defaults.json` for shape, standing support, light, and connection groups. If the built-in table does not contain a block (for example newer `minecraft:tuff_bricks` or an unmapped `minecraft:cherry_leaves`, `minecraft:hay_block`, or `minecraft:shroomlight`), loading or `/dungeon template validate` reports:

```text
Missing offline block geometry for minecraft:tuff_bricks; define it in block-geometry.json
```

Create `block-geometry.json` beside `pack.yml` or under `general_configs/` to share definitions across the pack. Set `voxelAsset.blockGeometry` to a relative `*.block-geometry.json` file to override the pack entry for just that room.

Files can be at most **128 KiB (131,072 bytes)** and contain up to **512 definitions**. The built-in file uses `presets` and `rules` with `blocks` or a regex `pattern`, `shape`, and optional state test `when`. Pack and room files instead map plain vanilla block IDs (no states) to these fields:

| Field | Default | Rules |
| --- | --- | --- |
| `family` | Required | All 12 slot-contract families plus `FENCE_GATE` and `OTHER`. Use `OTHER` for partial decorations such as grass, flowers, leaves, hoppers, or amethyst buds. |
| `supportsStanding` | True for `FULL_CUBE` | Can players and mobs stand on the top face? |
| `lightEmission` | `0` | Integer `0–15`, used by `@light` slot `minEmission`. |
| `sturdyFaces` | All six for `FULL_CUBE`, otherwise empty | Subset of `NORTH`, `SOUTH`, `EAST`, `WEST`, `UP`, `DOWN`, case-insensitive. |
| `wallArmCover` | All four horizontal faces for `FULL_CUBE`, otherwise empty | Horizontal directions only; controls side-arm connections to walls and fences. |
| `wallPostCover` | True for `FULL_CUBE` | Covers the center post when above a wall. |
| `connectionGroup` | `null` | Nonempty group name if present, such as `wooden_fence`. |

Examples from Greyward and Mossdeep:

```json
{
  "minecraft:tuff_bricks": { "family": "FULL_CUBE" },
  "minecraft:hay_block": { "family": "FULL_CUBE" },
  "minecraft:shroomlight": { "family": "FULL_CUBE", "lightEmission": 15 },
  "minecraft:cherry_leaves": { "family": "OTHER" },
  "minecraft:medium_amethyst_bud": { "family": "OTHER" },
  "minecraft:redstone_wall_torch": { "family": "OTHER", "lightEmission": 7 }
}
```

After editing geometry, run `/dungeon reload` and start a new instance.
