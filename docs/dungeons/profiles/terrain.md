# ⛰️ Background terrain (`terrain`)

Dungeons use a void by default. Choose solid underground rock, paved or hilly surface terrain, vanilla dimension generation, or an external provider such as Terra. Reusable presets live in `pack/<pack>/terrains/*.yml` or `general_configs/terrains/*.yml` and require a root `id` matching `[a-z0-9_:-]{1,64}`.

| Setting | Approach |
| --- | --- |
| Enclosed mine | `procedural`, `height.clamp: [2047, 2047]`, `adaptation.mode: bury`, e.g. `mossdeep-rock`. |
| Paved town | `procedural` without height layers, a surface palette in `strata`, and `bury` with `preserve-surface-margins: true`, e.g. `greyward-paving`. |
| Hills and lava caverns | `procedural` with `fbm` or `ridge`, optional `fluid` and `ceiling`, and `bury` or `beard_thin`. |
| Floating or isolated arena | Omit terrain, or set `void` with `none`. |
| Vanilla or external world | `vanilla` or `external` with a `generator` such as `"Terra:OVERWORLD"`. |

## Set terrain in a profile

Omit it for void with `adaptation.mode: none`; use `terrain: mossdeep-rock` for a preset; set `terrain.preset` and fields for a partial override; or define a complete inline terrain. Overrides merge mappings by field and replace entire lists such as `strata` or `height.layers`. You cannot change the preset's `type` (`terrain overrides cannot change the provider of preset`). Inline terrain defaults to `layout.start-y` and standalone presets default to `80`.

## Providers and common fields

| Provider | Offline sampling | Behavior |
| --- | --- | --- |
| `void` | Yes, empty | `type`, `level`, `biome`, and `adaptation`; only `none` adaptation. |
| `procedural` | Yes | Same common fields plus `height`, `strata`, `fluid`, `ceiling`, and optional `bedrock-floor-y` (`-2048–2047`, fills everything at or below that Y with `minecraft:bedrock`). Deterministic by seed. Supports all adaptation modes and [Jigsaw terrain matching](../rooms/structure-import-and-jigsaw.md). |
| `vanilla` | No | Common fields plus `environment`. |
| `external` | No | Common fields plus `environment`, required `generator`, optional `biome-provider`. |

`level` is `-48–288` and procedural surface starts at `level - 1`. `biome` sets one vanilla `minecraft:<id>`, e.g. `minecraft:taiga`; do not combine it with an external `biome-provider`. For `vanilla` and `external`, `environment` is `NORMAL`, `NETHER`, or `THE_END` (default `NORMAL`). An add-on can declare a dependency on UltimateDungeon and register a provider with `TerrainManager.INSTANCE.register(provider)` in `onEnable()`. Unknown fields fail validation.

## Procedural terrain

### Height

Add `height.layers` in order to `level - 1`, clamp, then round down to `surfaceY`. `height.clamp` defaults to `[-2048, 2047]`; two ascending integers in this range. `[2047, 2047]` produces solid rock. No layers means flat.

| Layer type | Fields and ranges |
| --- | --- |
| `constant` | Required `value` (`-4096–4096`). Add a fixed offset. |
| `sine` | `amplitude` default 1, `-4096–4096`; `frequency` default 0.015, `0.000001–2`; `direction` default `[1, 0]`, two values `-2–2` not both zero. Generates random-phase waves along [X, Z]. |
| `simplex` | Same amplitude and frequency. Single smooth 2D Simplex wave field. |
| `fbm` | Same amplitude and frequency; `octaves` default 3 (integer 1–12), `lacunarity` default 2.0 (1–4), `gain` default 0.5 (0–1). Layered Simplex for hills. |
| `ridge` | Same settings as `fbm`; `1 - abs(simplex)` for sharper ridges and canyons. |

#### Choose the landform, then tune the detail

Omit `height.layers` for a flat surface; `constant` moves the entire surface up or down. With one seed, region, and camera, `sine` makes bands, `simplex` gives one scale of variation, `fbm` adds detail at several scales, and `ridge` emphasizes higher ridges.

![The same region rendered as flat, sine, simplex, fbm, and ridge terrain](../../.gitbook/assets/map-guide-01-terrain-waves.png)

Compare one change at a time. The cross-sections use `Z = 0` with a flat reference of `Y = 63`:

* **Taller hills:** increase `amplitude` (4 / 12 / 24).
* **Closer hills:** increase `frequency` (0.006 / 0.020 / 0.060).
* **Finer detail:** increase `octaves` (1 / 3 / 6) to add smaller scales. Increase `gain` to make those details more visible; 0.3 favors the broad shapes more than 0.8.

![Four comparisons of amplitude, frequency, octaves, and gain, with matched-scale height slices](../../.gitbook/assets/map-guide-02-terrain-noise.png)

### Strata

Required, nonempty `strata` fill down from `surfaceY`. Each entry needs `depth` (`-1` or `1–4096`). `-1` fills to `min-y` or the world bottom. Optional `min-y` (`-2048–2047`) stops that layer and lets the next layer continue below it. Use either a single `block` or a nonempty `palette`. Repeat blocks in the palette for greater weight. Only palettes accept `patch-size` (default 1, `1–1024`) for deterministically chosen square patches. An unlimited layer without `min-y` must be last, including in `bed-strata`. For stone above zero and deepslate below, set the stone layer to `depth: -1` and `min-y: 0`.

**Layers fill from the top down.** Here `depth: 3` fills Y 63 through 61. The stone layer has `depth: -1` but stops at `min-y: 55`; andesite takes over at 54. Below the slice, the same `48 × 48` surface goes from speckles at `patch-size: 1` to larger tiles at 3 and 6. Neighboring tiles of the same material can merge visually.

![Layer thickness and cutoff above surface swatches at patch sizes 1, 3, and 6](../../.gitbook/assets/map-guide-03-terrain-strata.png)

### Fluid and ceiling

`fluid.block` must be `minecraft:water` or `minecraft:lava`. Fill above `surfaceY` through inclusive `fluid.level` (`-2048–2047`). Optional `fluid.bed-strata` replaces the surface layer in submerged columns; after it runs out, ordinary `strata` continues.

Above the surface and at or above `ceilingY`, fill with required `ceiling.block`. Base height is `level + offset-above-level` (required offset `0–4096`). `noise-amplitude` defaults to zero (`0–2048`) and adds Simplex noise at frequency `0.025`.

**Water and ceiling heights have different references.** `fluid.level: 62` is an absolute Y coordinate. Only lower ground floods, and only submerged columns get the sand `bed-strata`. The ceiling starts at `level: 64` plus `offset-above-level: 22`, or Y 86. Setting `noise-amplitude` to 6.5 makes the roof uneven without changing the pool or bed.

![Matching cavern scenes and slices with ceiling noise amplitudes 0 and 6.5; the water and bed stay fixed](../../.gitbook/assets/map-guide-04-terrain-cavern.png)

```yaml
# Example: Cavern terrain with an uneven ceiling and lava lake.
id: magma_cavern
type: procedural
level: 64
biome: minecraft:basalt_deltas
height:
  clamp: [48, 82]
  layers:
    - type: fbm
      amplitude: 10
      frequency: 0.02
      octaves: 3
strata:
  - block: minecraft:blackstone
    depth: 4
  - block: minecraft:deepslate
    depth: -1
fluid:
  level: 56
  block: minecraft:lava
  bed-strata:
    - block: minecraft:magma_block
      depth: 2
ceiling:
  block: minecraft:basalt
  offset-above-level: 36
  noise-amplitude: 6.5
adaptation:
  mode: bury
```

## Room adaptation

| Field | Default | Purpose |
| --- | --- | --- |
| `mode` | `none` | `none` (required for void), `bury` (remove excess background within reserved volumes), or `beard_thin` (add short foundations; offline sampling required). |
| `foundation-block` | `minecraft:stone` | Solid foundation block in `beard_thin`. |
| `max-depth` | `12` (`0–2048`) | Maximum foundation depth. |
| `min-y` | `-56` (`-2048–2047`) | Lowest adaptation Y. |
| `preserve-surface-margins` | `false` | Only for offline `bury`. Preserve original surface along DSL room margins with no written blocks or carving. Explicit corridors, indoor voids, fully buried rooms, and schematics are unchanged. |

**Match the adaptation to the problem.** A slope can overlap a room on one side and leave it suspended on the other. The cutaways show four cases: `none` adds no foundation and imported schematics can retain background overlaps; `bury` clears the reserved space; `beard_thin` fills beneath a solid floor up to `max-depth`; `bury + preserve-surface-margins` still clears the interior but keeps the unwritten exterior edges of an open DSL room.

![Room adaptation cutaways: no foundation, excavation, a four-block foundation cap, and preserved surface margins](../../.gitbook/assets/map-guide-05-terrain-adaptation.png)

## Bundled presets

Mossdeep fills the full height with stone at or above `Y = 0` and deepslate below. `bury` carves rooms and corridors out of it.

```yaml
id: mossdeep-rock
type: procedural
level: 260
height:
  clamp:
    - 2047
    - 2047
strata:
  - block: minecraft:stone
    depth: -1
    min-y: 0
  - block: minecraft:deepslate
    depth: -1
adaptation:
  mode: bury
```

Greyward uses flat land at `Y = 83`, a one-block tiled surface with `patch-size: 5`, and preserved surface margins.

```yaml
id: greyward-paving
type: procedural
level: 84
strata:
  - depth: 1
    patch-size: 5
    palette:
      - minecraft:cobblestone
      - minecraft:stone
      - minecraft:stone
      - minecraft:andesite
      - minecraft:andesite
      - minecraft:andesite
      - minecraft:andesite
      - minecraft:andesite
  - block: minecraft:tuff
    depth: 3
  - block: minecraft:stone
    depth: -1
adaptation:
  mode: bury
  preserve-surface-margins: true
```

`subterranean_deepslate` (`general_configs/terrains/subterranean_deepslate.yml`) fills Y=4–112 with stone over a deepslate/tuff/andesite palette and caps both the bottom (`bedrock-floor-y: 3`) and top (`ceiling.block: minecraft:bedrock`) with bedrock for [scattered cave mining runs](scattered-caves.md).

```yaml
id: subterranean_deepslate
type: procedural
level: 113
bedrock-floor-y: 3
strata:
  - block: minecraft:stone
    depth: 20
  - palette:
      - minecraft:deepslate
      - minecraft:deepslate
      - minecraft:tuff
      - minecraft:andesite
    patch-size: 5
    depth: -1
ceiling:
  offset-above-level: 0
  block: minecraft:bedrock
adaptation:
  mode: bury
```
