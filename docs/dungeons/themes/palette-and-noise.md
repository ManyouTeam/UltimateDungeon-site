# 🖌️ Material slots, sampling, and noise

Slot names match `@[a-z][a-z0-9_]*`. `@air` is reserved.

## Slot contracts

| Field | Required | Default | Description |
| --- | --- | --- | --- |
| `contract` | Yes | None | Must exactly match the room `slotContracts` family. See the 12 [room slot families](../rooms/README.md#slot-contracts-slotcontracts). |
| `connectionGroup` | No | `null` | Group ID such as `"wooden_fence"`. |
| `minEmission` | No | `0` | Integer `0–15`. Each candidate's emission must meet the higher of room and theme requirements. |
| `choices` | Yes | At least one | Each choice specifies a block state, e.g. `minecraft:mossy_stone_brick_stairs[half=bottom]`, and positive `weight`. |

```yaml
palette:
  '@railing':
    contract: FENCE
    connectionGroup: wooden_fence
    choices:
      - block: 'minecraft:oak_fence[waterlogged=false]'
        weight: 1
```

Procedural corridors need `@floor` (`FULL_CUBE`, first choice supports standing), `@wall_primary` (`FULL_CUBE` shell), and `@stairs` (`STAIRS`) whenever there is an elevation change.

Every `minecraft:...` choice is checked offline for family, standing support, and light emission. If a newer block such as `minecraft:tuff_bricks` or `minecraft:shroomlight` fails with `Missing offline block geometry`, define it in the pack's [block-geometry.json](../rooms/structure-import-and-jigsaw.md#offline-block-geometry-block-geometryjson).

## Sampling (`sampling`)

`mode` is required: `random` samples independently per block; `clustered` forms three-dimensional patches for moss, ore, or weathering. For clustered mode, `cellSize` defaults to `4` (at least 1), and `blend` defaults to `0.0` (`0.0–1.0`), with higher values softening patch edges.

**Set patch size with `cellSize`, then break up the grid with `blend`.** Three materials have equal weights in this example. Sizes 2, 4, and 8 make progressively larger clusters; blends 0.0, 0.35, and 0.75 make more blocks sample individually, including blocks inside each cluster.

![The same materials sampled randomly and in clusters across cellSize 2/4/8 and blend 0.0/0.35/0.75](../../.gitbook/assets/map-guide-06-palette-sampling.png)

## Rock wall, ceiling, and floor noise

A `ROCK_SURFACE` slot requires all candidates to be solid `FULL_CUBE` blocks. Use either `wall-noise` or `surface-noise`, not both. Voxels removed by noise become air.

* `wall-noise` requires integer `scale` (`2–64`) and decimal `threshold` (`0.0–1.0`). Retain voxels below the threshold. Optional integer `amplitude` (`0–3`) searches solid backing within one to that many blocks in the four horizontal directions. Omit it to skip backing checks.

**`scale` sets how broad the relief looks, `threshold` sets how much rock stays, and `amplitude` sets the backing search distance.** At scale 3 the features are finer than at 18. With the scale held at 8, raising the threshold from 0.30 to 0.75 keeps more of the same skin. With amplitude 1 on a three-block skin, only the layer closest to the backing qualifies. To skip the backing check, omit `amplitude`; setting it to 0 is different. The bottom pair changes only the backing: a slot fails the support check even if it resolves to stone later.

![Rock walls comparing three noise scales, three thresholds, three backing distances, and two backing types](../../.gitbook/assets/map-guide-07-wall-noise.png)

```yaml
'@cave_skin':
  contract: ROCK_SURFACE
  wall-noise:
    scale: 6
    threshold: 0.50
    amplitude: 3
  choices:
    - block: 'minecraft:stone'
      weight: 5
    - block: 'minecraft:tuff'
      weight: 4
```

* `surface-noise` requires `direction: "down"` for hanging formations or `"up"` for rising formations, integer `scale` (`2–64`), and integer `amplitude` (`0–3`) for maximum depth.

**`down` hangs from a ceiling; `up` rises from a floor.** Amplitudes 1, 2, and 3 allow progressively longer formations. At the same amplitude, scale 18 groups the relief into wider sections than scale 4.

![Ceiling and floor slices comparing direction down/up, amplitude 1/2/3, and scale 4/18](../../.gitbook/assets/map-guide-08-surface-noise.png)

```yaml
'@cave_roof':
  contract: ROCK_SURFACE
  surface-noise:
    direction: down
    scale: 7
    amplitude: 3
  choices:
    - block: 'minecraft:tuff'
      weight: 5
    - block: 'minecraft:moss_block'
      weight: 1
```

{% hint style="danger" %}
When `wall-noise` uses `amplitude`, and for all `surface-noise`, backing must be non-air and cannot start with `@`. Use concrete blocks like `minecraft:stone` or `minecraft:deepslate`. Putting `@cave_skin` or `@cave_roof` inside `@wall_primary` fails these tests and can remove the entire surface. Use concrete rock for the outside, then line its inside with `1–amplitude` blocks of `@cave_skin`, `@cave_roof`, or `@cave_floor`.
{% endhint %}
