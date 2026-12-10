# 🎨 Theme palettes

A theme in `themes/<id>.theme.yml` maps [room](../rooms/README.md) material slots such as `@wall_primary`, `@cave_skin`, and `@light` to Minecraft block states. It can tune room variant and part weights and style corridors and natural mines.

## Complete example

```yaml
formatVersion: 1
id: mossdeep

palette:
  '@wall_primary':
    contract: FULL_CUBE
    sampling:
      mode: clustered
      cellSize: 6
      blend: 0.18
    choices:
      - block: 'minecraft:tuff_bricks'
        weight: 4
      - block: 'minecraft:mossy_cobblestone'
        weight: 3

  '@floor':
    contract: FULL_CUBE
    sampling:
      mode: clustered
      cellSize: 4
      blend: 0.20
    choices:
      - block: 'minecraft:deepslate_tiles'
        weight: 5
      - block: 'minecraft:polished_tuff'
        weight: 3

  '@cave_skin':
    contract: ROCK_SURFACE
    wall-noise:
      scale: 6
      threshold: 0.50
      amplitude: 3
    sampling:
      mode: clustered
      cellSize: 4
      blend: 0.15
    choices:
      - block: 'minecraft:stone'
        weight: 5
      - block: 'minecraft:tuff'
        weight: 4

  '@light':
    contract: FULL_CUBE
    minEmission: 10
    choices:
      - block: 'minecraft:ochre_froglight'
        weight: 1

  '@container':
    contract: CHEST
    choices:
      - block: 'minecraft:chest[type=single,waterlogged=false]'
        weight: 1

variations:
  center_feature:
    fountain: 3.0
    rubble: 1.0
  corner_props:
    crates_north: 4.0
    empty: 0.5
```

## Top-level fields

Use strict YAML: no duplicate keys or aliases, maximum depth `32`. The loader accepts only the top-level fields below. When upgrading an existing pack, remove any unlisted top-level fields from custom themes before reloading.

| Field | Required | Description |
| --- | --- | --- |
| `formatVersion` | Yes | Integer `1`. |
| `id` | Yes | Unique string matching `[a-z0-9_:-]{1,64}`, referenced by `theme-pool` or `layout.floors.<floor>.theme`. |
| `palette` | Yes | Slot-name mapping covering every `slotContracts` requirement and required corridor slots such as `@floor` and `@wall_primary`. |
| `variations` | No | Group ID to option weights (each at least `0`). Overrides both `variationGroups` and `partSockets` candidate weights. |
| `corridors` | No | `straight`, `bend`, and `stairs` corridor styles. |
| `corridor-modules` | No | Up to `256` named ASCII corridor shapes. Requires `corridors.straight`; works without noise. |
| `corridor-noise` | No | Natural three-dimensional corridor noise. Requires modules and a `FULL_CUBE` rock slot. |

* [Material slots and noise](palette-and-noise.md): Contracts, required corridor slots, sampling, and rock surface noise.
* [Corridors and underground waterways](corridors.md): Styles (including `corridors.waterway`), modules, `corridor-noise`, and `waterway-junction-tag`.
