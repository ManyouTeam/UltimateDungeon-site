# 🗿 3D display models and animation (DisplayMotion)

## What display models add

Ordinary Minecraft decorations snap to the block grid and stay still. Display models let dungeon rooms place detailed 3D decorations and animated structures at specific positions: a giant turning windmill in Greyward's plaza, glowing amethyst columns, or small stone lanterns.

* **Packet-only visuals.** The server sends vanilla Display Entity visuals to the client without spawning physical entities or running mob AI.
* **Static and animated assets.** Build a simple model from vanilla blocks in YAML or import an animated Blockbench (`.bbmodel`) or BD Engine (`.bdengine`) model.
* **Safe fallback.** On Spigot, or without the required plugins, model placement is skipped. Dungeon construction, combat, and loot continue to work.

{% hint style="info" %}
Models have no hitbox: players and projectiles can pass through them. Use solid blocks or fences if the model needs to occupy physical space.
{% endhint %}

## Requirements

Use **Paper** with **PacketEvents** and **DisplayMotion 0.5.0**. Restart the server after installing both plugins.

## Global settings: `config.yml` → `display-models`

```yaml
display-models:
  enabled: true
  random-parts-per-run: 512
  fixed-parts-per-run: 256
```

A lantern may use three display parts; a large windmill can use more than 180. Part budgets limit the load on the client.

| Field | Default | Range | Effect |
| --- | --- | --- | --- |
| `enabled` | `true` | Boolean | Master switch. Set it to `false` and run `/dungeon reload` to clear existing models from active runs and disable the hook. |
| `random-parts-per-run` | `512` | Integer `0–4096` | Shared budget for random sockets (`fixed: false`). Later sockets are skipped once the budget is exhausted. |
| `fixed-parts-per-run` | `256` | Integer `0–4096` | Shared budget for fixed sockets (`fixed: true`), such as landmark windmills. At `0`, startup preloading is skipped too. |

Both a single room and a single model file are capped at **256 parts**. Run `/dungeon reload` after editing the settings. On upgrade, an existing `display-models.yml` remains in effect until you add the `display-models` section to `config.yml`. Copy your old values into the new section; from then on, only that section is read.

## Add a model to a content pack

Models work in folder and ZIP packs that declare `version` in `pack.yml`.

```text
plugins/UltimateDungeon/pack/<your-pack>/
├── pack.yml
├── models/
│   ├── lantern.model.yml            # Step 1: model preset
│   ├── windmill.model.yml
│   └── assets/
│       ├── greyward-lantern.yml     # Step 2: model asset（.yml / .bbmodel / .bdengine）
│       └── greyward-windmill.yml
└── rooms/
    └── my_plaza.droom.json          # Step 3: place the model through the room template's modelSockets
```

### 1. Define a preset in `models/<model-id>.model.yml`

The filename without `.model.yml` is the model ID. It must match `[a-z0-9_-]{1,64}`. The fully qualified ID combines the pack ID from `pack.yml` and the model ID, for example `greyward:windmill`. A preset accepts only these five fields:

| Field | Required | Default | Rules |
| --- | --- | --- | --- |
| `file` | Yes | — | Nonempty asset relative to `models/`, using `/` and no `..`. Each segment must match `[A-Za-z0-9_][A-Za-z0-9_. -]{0,127}` and cannot end with a period or space. Supports block-model `.yml`, Blockbench `.bbmodel`, and BD Engine `.bdengine`. |
| `animation` | No | `""` | Name of the animation to start on spawn. It must match the asset exactly, or the preset fails to load. |
| `scale` | No | `1` | Uniform size multiplier, `0.05–4`. |
| `range` | No | `48` | Visibility in blocks, `1–2048`, subject to client view distance. A landmark might use `1152`. |
| `lod` | No | `0` | Level-of-detail switch distance, `0–range`. At `0`, always render at full detail. |

Static lantern (`lantern.model.yml`):

```yaml
file: assets/greyward-lantern.yml
```

Animated long-range landmark (`windmill.model.yml`):

```yaml
file: assets/greyward-windmill.yml
animation: spin
scale: 1
range: 1152
lod: 0
```

Preset files are limited to **64 KiB** each, assets to **4 MiB** each, and all assets across loaded packs to **32 MiB** total.

### 2. Put the asset in `models/assets/`

Copy a Blockbench or BD Engine export here and reference it from `file`. Use those formats for skeletal or keyframe animation and put the animation name in `animation`. For a simpler model, assemble vanilla blocks and animate rotation directly in YAML:

```yaml
parts:
  <part-name>:
    offset: [x, y, z]       # Required: offset from the model origin in blocks
    block: 'minecraft:...'  # Required for ordinary parts: vanilla block state, not air
    size: [sx, sy, sz]      # Required for ordinary parts: dimensions in blocks
    group: false            # Optional: true makes this a pivot/parent group; omit block and size
    parent: <parent-part>       # Optional: attach to an earlier part or group and rotate with it
animations:                 # Optional: rotation animations
  <animation-name>:
    part: <part-or-group>     # Required: part or group to rotate
    degrees: [rx, ry, rz]   # Required: X, Y, and Z rotation in degrees
    ticks: 220              # Required: ticks for one rotation (20 ticks = 1 second)
    loop: true              # Optional: loop the animation; defaults to true
```

* Declare **1–256** parts. Names must match `[a-zA-Z0-9_-]{1,64}`.
* Declare a parent before any child that names it.
* Each `offset` component must be between `-64` and `64`. Each `size` component must be greater than `0` and at most `64`.
* Each `degrees` component must be between `-3600` and `3600`; `ticks` must be `1–6000`. YAML assets support rotation on one or more axes. For complex translation, use `.bbmodel` or `.bdengine`.

The stone lantern stacks a base, a wooden post, and a shroomlight:

```yaml
parts:
  foot:
    offset: [0, 0.13, 0]
    block: minecraft:mossy_stone_bricks
    size: [0.68, 0.26, 0.68]
  post:
    offset: [0, 0.7, 0]
    block: minecraft:dark_oak_planks
    size: [0.22, 0.9, 0.22]
  lamp:
    offset: [0, 1.36, 0]
    block: minecraft:shroomlight
    size: [0.43, 0.43, 0.43]
```

In the windmill, the empty `axle` group is the pivot. The blades use `parent: axle`; the pivot rotates `-360°` around Z every 220 ticks (11 seconds):

```yaml
parts:
  tower_base:
    offset: [0, 4.0, 0]
    block: minecraft:stone_bricks
    size: [3.0, 8.0, 3.0]
  axle:
    offset: [0, 10.3, 2.77]
    group: true
  blade_up:
    parent: axle
    offset: [0, 2.5, 0]
    block: minecraft:oak_planks
    size: [0.8, 5.0, 0.2]
  blade_down:
    parent: axle
    offset: [0, -2.5, 0]
    block: minecraft:oak_planks
    size: [0.8, 5.0, 0.2]
animations:
  spin:
    part: axle
    degrees: [0, 0, -360]
    ticks: 220
    loop: true
```

### 3. Place a socket in the room's `.droom.json`

Add `modelSockets` at the top level of the room template:

```json
"modelSockets": [
  {
    "id": "plaza_windmill",
    "preload": true,
    "origin": [23, 9, 23],
    "occupiedBox": { "min": [19, 9, 21], "max": [28, 24, 27] },
    "fixed": true,
    "pool": { "windmill": 1 }
  },
  {
    "id": "southeast_relic",
    "origin": [31, 4, 30],
    "occupiedBox": { "min": [31, 4, 30], "max": [32, 6, 31] },
    "chance": 0.6,
    "yaw": 90,
    "pool": { "amethyst": 2, "lantern": 3 }
  }
]
```

| Field | Required | Default | Rules |
| --- | --- | --- | --- |
| `id` | Yes | — | Unique in the room; matches `[a-z0-9_-]{1,64}`. |
| `origin` | Yes | — | Room-local `[x, y, z]` anchor. The actual spawn is at `(x + 0.5, y, z + 0.5)`. The anchor must be inside the box and `occupiedBox.min.y` must equal `origin.y`. |
| `occupiedBox` | Yes | — | Half-open `[min, max)` box containing the model and its animation sweep. Maximum dimensions: X `12`, Y `24`, Z `12`; maximum volume `2048` blocks. |
| `yaw` | No | `0` | Extra horizontal rotation in degrees, added to the room's rotation. |
| `chance` | No | `1` | Spawn probability `0.0–1.0`, deterministic for the room seed. Must be `1` for a fixed socket. |
| `fixed` | No | `false` | A fixed socket must have `chance: 1` and exactly one model in `pool`. It places before random sockets and uses the fixed budget. |
| `preload` | No | `false` | May be `true` only for a fixed socket. Builds the room before entry and places the model as soon as the room is ready. Use for landmarks visible from far away. |
| `pool` | Yes | — | Map of `1–64` model references to integer weights `1–1000`. Short IDs such as `lantern` use the current pack; use `greyward:lantern` for another pack. |

**Load-time checks.** A room may have up to **8** sockets. Each box must be fully inside `reservedVolumes` and must not intersect a connector's `aperture`, its `insideStand` or headroom, or a POI's position, interaction stand, or `occupiedBox`. A missing preset referenced in a pool prevents the reload from taking effect.

**Placement at runtime.** Ordinary sockets place on the first entry into a ready room. Fixed sockets take priority; within each group, sockets sort lexicographically by `id`. Preloaded models place as soon as construction finishes, except on floors with `prebuild: false`, where they wait for room entry. A later socket overlapping an earlier placement is silently skipped, as is any box that terrain projection would shift outside `reservedVolumes`. The block at `origin.y - 1` must be solid (`isSolid()`), and every block inside the box must be air. If the chunk is not ready, placement retries after it loads near a player. All model handles are destroyed when the run finishes, aborts, or the plugin shuts down.

## Troubleshooting

* **Nothing appears after a successful reload.** Check the startup log for Paper, PacketEvents, and DisplayMotion 0.5.0. Check `enabled`, both budgets, and the socket's `chance`. Ensure the anchor rests on a solid block; air, water, and slabs do not provide support. Even a torch or grass inside the box can fail the clearance check.
* **The preset reports an unknown field or invalid path.** Use only `file`, `animation`, `scale`, `range`, and `lod`. The path must stay inside `models/` and cannot point to another `.model.yml`.
* **You need a model from another pack.** Use a qualified key such as `"greyward:amethyst": 2` in the pool. The prefix is the `id` in the other `pack.yml`, not its folder or ZIP name.
