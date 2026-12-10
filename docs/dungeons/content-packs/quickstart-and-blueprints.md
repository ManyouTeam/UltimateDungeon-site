# 🚀 Quick start and bundled pack blueprints

Build a five-file pack you can validate with `/dungeon reload`. Then compare the bundled Mossdeep and Greyward packs to choose a design for your own dungeon.

## Five-file example

Create `plugins/UltimateDungeon/pack/my_crypt/` and add these files:

```text
plugins/UltimateDungeon/pack/my_crypt/
├── pack.yml
├── rooms/
│   ├── my_crypt_start.droom.json
│   └── my_crypt_hall.droom.json
├── themes/
│   └── my_crypt.theme.yml
└── profiles/
    └── my_crypt.yml
```

The example reuses Mossdeep's default encounter (`mossdeep_watch`), loot (`mossdeep_satchel` and `mossdeep_cache`), and a combat objective. See the tip below if you removed Mossdeep.

### Manifest: `pack.yml`

```yaml
id: my_crypt
version: '1.0.0'
schema: 1
enabled: true
```

### Start room: `rooms/my_crypt_start.droom.json`

An `11×7×11` stone chamber with a `3×3` doorway to the east and the required `start` POI:

```json
{
  "formatVersion": 1,
  "boundsConvention": "half_open",
  "id": "my_crypt_start",
  "size": [11, 7, 11],
  "tags": ["start"],
  "allowedRotations": [0, 90, 180, 270],
  "slotContracts": {
    "@wall": { "family": "FULL_CUBE" },
    "@floor": { "family": "FULL_CUBE" },
    "@light": { "family": "FULL_CUBE", "minEmission": 10 }
  },
  "primitives": [
    { "id": "floor", "type": "box", "min": [0, 0, 0], "max": [11, 1, 11], "slot": "@floor" },
    { "id": "roof",  "type": "box", "min": [0, 6, 0], "max": [11, 7, 11], "slot": "@wall" },
    { "id": "wall_n","type": "box", "min": [0, 1, 0], "max": [11, 6, 1],  "slot": "@wall" },
    { "id": "wall_s","type": "box", "min": [0, 1, 10],"max": [11, 6, 11], "slot": "@wall" },
    { "id": "wall_w","type": "box", "min": [0, 1, 1], "max": [1, 6, 10],  "slot": "@wall" },
    { "id": "wall_e","type": "box", "min": [10, 1, 1],"max": [11, 6, 10], "slot": "@wall" },
    { "id": "lamp",  "type": "box", "min": [5, 5, 5], "max": [6, 6, 6],   "slot": "@light" }
  ],
  "connectors": [
    {
      "id": "east_0",
      "facing": "EAST",
      "anchor": [10, 1, 5],
      "width": 3,
      "height": 3,
      "tag": "walk_3x3",
      "weight": 1,
      "aperture": { "min": [10, 1, 4], "max": [11, 4, 7] },
      "insideStand": [9, 1, 5],
      "sealSlot": "@wall"
    }
  ],
  "pois": [
    {
      "id": "spawn",
      "type": "start",
      "position": [5, 1, 5]
    }
  ]
}
```

### Combat and loot room: `rooms/my_crypt_hall.droom.json`

An `11×7×11` east-west hall with a `mob` POI and a `loot` POI; the `@chest` slot uses the `CHEST` contract.

```json
{
  "formatVersion": 1,
  "boundsConvention": "half_open",
  "id": "my_crypt_hall",
  "size": [11, 7, 11],
  "tags": ["hall"],
  "allowedRotations": [0, 90, 180, 270],
  "slotContracts": {
    "@wall": { "family": "FULL_CUBE" },
    "@floor": { "family": "FULL_CUBE" },
    "@light": { "family": "FULL_CUBE", "minEmission": 10 },
    "@chest": { "family": "CHEST" }
  },
  "primitives": [
    { "id": "floor", "type": "box", "min": [0, 0, 0], "max": [11, 1, 11], "slot": "@floor" },
    { "id": "roof",  "type": "box", "min": [0, 6, 0], "max": [11, 7, 11], "slot": "@wall" },
    { "id": "wall_n","type": "box", "min": [0, 1, 0], "max": [11, 6, 1],  "slot": "@wall" },
    { "id": "wall_s","type": "box", "min": [0, 1, 10],"max": [11, 6, 11], "slot": "@wall" },
    { "id": "wall_w","type": "box", "min": [0, 1, 1], "max": [1, 6, 10],  "slot": "@wall" },
    { "id": "wall_e","type": "box", "min": [10, 1, 1],"max": [11, 6, 10], "slot": "@wall" },
    { "id": "lamp",  "type": "box", "min": [5, 5, 5], "max": [6, 6, 6],   "slot": "@light" }
  ],
  "connectors": [
    {
      "id": "west_0",
      "facing": "WEST",
      "anchor": [0, 1, 5],
      "width": 3,
      "height": 3,
      "tag": "walk_3x3",
      "weight": 1,
      "aperture": { "min": [0, 1, 4], "max": [1, 4, 7] },
      "insideStand": [1, 1, 5],
      "sealSlot": "@wall"
    },
    {
      "id": "east_0",
      "facing": "EAST",
      "anchor": [10, 1, 5],
      "width": 3,
      "height": 3,
      "tag": "walk_3x3",
      "weight": 1,
      "aperture": { "min": [10, 1, 4], "max": [11, 4, 7] },
      "insideStand": [9, 1, 5],
      "sealSlot": "@wall"
    }
  ],
  "pois": [
    {
      "id": "guard_1",
      "type": "mob",
      "position": [5, 1, 5]
    },
    {
      "id": "chest_1",
      "type": "loot",
      "position": [5, 1, 2],
      "blockSlot": "@chest",
      "interactionStand": [5, 1, 3]
    }
  ]
}
```

### Theme: `themes/my_crypt.theme.yml`

Cover every slot used in room `slotContracts`:

```yaml
formatVersion: 1
id: my_crypt_stone
palette:
  '@wall':
    contract: FULL_CUBE
    choices:
      - block: 'minecraft:stone_bricks'
        weight: 6
      - block: 'minecraft:cracked_stone_bricks'
        weight: 2
      - block: 'minecraft:mossy_stone_bricks'
        weight: 2
  '@floor':
    contract: FULL_CUBE
    choices:
      - block: 'minecraft:deepslate_tiles'
        weight: 1
  '@light':
    contract: FULL_CUBE
    minEmission: 10
    choices:
      - block: 'minecraft:sea_lantern'
        weight: 1
  '@chest':
    contract: CHEST
    choices:
      - block: 'minecraft:chest[type=single,waterlogged=false]'
        weight: 1
```

### Profile: `profiles/my_crypt.yml`

The example uses `extraction.method: anywhere`, so the start room needs no extraction block. Add an `extraction` POI to the start room if switching to fixed-point or portal extraction.

```yaml
id: my_crypt
schema: 1

entry:
  party:
    min: 1
    max: 4

time-limit-seconds: 600

layout:
  start-template: my_crypt_start
  room-count: 6
  rooms:
    - my_crypt_hall

theme-pool:
  my_crypt_stone: 1

objective: mossdeep_delvers
encounter: mossdeep_watch

loot:
  chest: mossdeep_satchel
  completion: mossdeep_cache

extraction:
  method: anywhere
  channel-seconds: 3
```

Save, run `/dungeon reload`, and try `/dungeon start my_crypt` after validation succeeds.

{% hint style="tip" %}
If you removed Mossdeep, the source guide lists three standalone definitions to put under `my_crypt/`:
* `objectives/my_crypt_kill.yml`: `id: my_crypt_kill`, `type: kill`, `target: 6`, `completion: extract`.
* `encounters/my_crypt_mobs.yml`: `id: my_crypt_mobs`, `provider: vanilla`, `min-count: 2`, `max-count: 3`, `mobs: { ZOMBIE: 3, SKELETON: 2 }`.
* `loot/my_crypt_loot.yml`: `id: my_crypt_loot`, `rolls: 2`, `entries: { bread: { weight: 1, item: { material: BREAD, amount: 4 } } }`.

Point `objective`, `encounter`, `loot.chest`, and `loot.completion` at those IDs. Check the current [objective types](../objectives/README.md), [encounter fields](../entities-and-encounters/encounters.md), and [loot schema](../loot-and-keys/loot-tables.md) before using these short definitions.
{% endhint %}

## Bundled pack blueprints

| Design area | Mossdeep | Greyward |
| --- | --- | --- |
| Setting | Five successively deeper underground cavern and mine floors | Open ruined town and nested B1 sewers |
| Terrain | `mossdeep-rock`, solid rock at all heights (`clamp: [2047, 2047]`), stone and deepslate strata, `adaptation.mode: bury` | `greyward-paving` at `level: 84` with `patch-size: 5`, `bury` and `preserve-surface-margins: true` |
| Layout | Five floors with `layout.floors` and `layout.descent`. Two shafts link `canopy` to the `cavern` hub. `forge`, `glacier`, and `roots` use `connection.type: shaft`. | Surface with `loops.maximum-length: 0` and `connect-all-adjacent: true`; `layout.sub-dungeon` uses `branches: 2` and `waterway-junction-tag` for merging sewers. |
| Palette | Five floor themes using `ROCK_SURFACE`, `wall-noise`, and `surface-noise` | One town theme with `clustered` masonry, beams, fences, and rooflines |
| Rooms | DSL shapes, `.nbt` details, and `partLibraries` | DSL, `models/` and `modelSockets`, and `floorZones` with `clear-display` |
| Objectives | Weighted `objective-pool` with resonance, combat, trail, scavenger, bingo, and staged repair | Fixed `greyward_seals` across landmarks such as the castle, bell tower, prison, cathedral, and arena |
| Events | Seven `room_events/` definitions, multiple `special-rooms`, and affixes | `combat-barriers`, sectional `clear-display` in the three-story bell tower, and arena waves in `special-rooms` |
| Combat and loot | Floor-specific mobs, vein harvesting (`on-vein-harvest`), and copper coins on `events.on-mob-kill` | Dedicated `mob_qualities/`, exploration/supplies/vault `chest_tiers/`, and gear `loot_qualities/` |
| Extraction and HUD | Five portals, two boss bars including `{dungeon_minimap}`, and `on-room-enter` hints | Five portals with `scope: party` and two boss bars including `{dungeon_minimap}` |

## Authoring order

1. Define the [profile](../profiles/README.md), [entry](../profiles/entry-and-economy.md), and [terrain](../profiles/terrain.md).
2. Choose the [layout](../profiles/layout-and-floors.md) and [world border](../profiles/world-border.md).
3. Build [rooms](../rooms/README.md), [themes](../themes/README.md), and [3D models](../display-models.md).
4. Add [objectives](../objectives/README.md), [encounters](../entities-and-encounters/README.md), [loot and extraction](../loot-and-keys/README.md), and [affixes](../affixes/README.md).
5. Use [room bindings and the HUD](../profiles/rooms-and-hud.md), [events and special rooms](../room-events/README.md), and [Powers](../powers/README.md) for combat barriers, locked waves, boss bars, sounds, and particles.
