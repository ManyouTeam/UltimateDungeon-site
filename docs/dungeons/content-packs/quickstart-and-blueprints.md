# 🚀 Quick start and bundled pack blueprints

This guide walks through a minimal **five-file content pack** that validates cleanly with `/dungeon reload` and launches right away, followed by an architectural comparison of the bundled **Mossdeep** and **Greyward** packs to help you pick a design pattern.

---

## Part 1: Five-file minimal pack

Create `plugins/UltimateDungeon/pack/my_crypt/` and add these five files:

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

{% hint style="info" %}
To keep the walkthrough compact, this profile reuses Mossdeep's objective (`mossdeep_delvers`), encounter (`mossdeep_watch`), and loot tables (`mossdeep_satchel` and `mossdeep_cache`). If you removed Mossdeep, see the standalone note at the end of this section.
{% endhint %}

### 1. Pack manifest: `pack.yml`

Declares the pack's unique ID, version, and enabled flag:

```yaml
id: my_crypt
version: '1.0.0'
schema: 1
enabled: true
```

### 2. Start room: `rooms/my_crypt_start.droom.json`

An `11×7×11` stone chamber with a `3×3` east doorway and the required `start` spawn POI:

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

### 3. Combat and loot hall: `rooms/my_crypt_hall.droom.json`

An `11×7×11` east-west hall with one `mob` spawn POI and one `loot` chest POI using the `CHEST` contract slot `@chest`:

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

### 4. Theme palette: `themes/my_crypt.theme.yml`

Maps every material slot declared in the room `slotContracts` to concrete block states:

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

### 5. Dungeon profile: `profiles/my_crypt.yml`

Combines the rooms, theme, objective, encounter, loot, and extraction settings into a playable dungeon. This profile uses `extraction.method: anywhere` so the start room does not need an extraction block; add an `extraction` POI to the start room if you switch to fixed-point or portal extraction.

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

Save the files, run `/dungeon reload`, and once validation passes, run `/dungeon start my_crypt` to try it out.

{% hint style="tip" %}
**Running without the bundled Mossdeep pack**
If you removed `mossdeep`, add three standalone files under `my_crypt/` and update `objective`, `encounter`, `loot.chest`, and `loot.completion` in `profiles/my_crypt.yml` to point to their IDs:
* `objectives/`: Any [dungeon objective](../objectives/README.md) (such as a `custom` or `scavenger` objective that does not require a separate objective room).
* `encounters/`: A basic vanilla [encounter table](../entities-and-encounters/encounters.md).
* `loot/`: A [loot table](../loot-and-keys/loot-tables.md) shared by chests and completion rewards.
{% endhint %}

---

## Part 2: Bundled pack blueprints

UltimateDungeon ships with two contrasting production packs that cover nearly the full feature set. Compare their architectures before designing your own dungeon:

| Design area | Mossdeep | Greyward |
| --- | --- | --- |
| **Theme & setting** | Five successively deeper underground cavern and mine floors | Open ruined surface town with nested B1 sewers |
| **Terrain (`terrains/`)** | `mossdeep-rock`: full-height solid rock (`clamp: [2047, 2047]`) with `stone` / `deepslate` strata and `adaptation.mode: bury` | `greyward-paving`: surface paving at `level: 84` with `patch-size: 5`, `bury`, and `preserve-surface-margins: true` |
| **Layout (`layout`)** | **Five vertical floors** (`layout.floors` + `layout.descent`): two shafts connect `canopy` into the `cavern` `hub`; `forge`, `glacier`, and `roots` descend via `shaft` connections | **Surface streets + sub-dungeon** (`layout.sub-dungeon`): surface uses `loops.maximum-length: 0` and `connect-all-adjacent: true` to open adjacent streets; two merging sewer branches run underneath |
| **Palettes (`themes/`)** | Five floor themes relying on `ROCK_SURFACE`, `wall-noise`, and `surface-noise` for organic cave walls and stalactites | One town theme centered on `clustered` masonry, timber beams, fences, and rooflines |
| **Room building** | Geometry primitives, companion `.nbt` detail structures, and `partLibraries` | Geometry primitives, 3D display models (`models/` + `modelSockets`), and `floorZones` with `clear-display` |
| **Objectives (`objectives/`)** | Weighted `objective-pool` covering resonance, combat, trail, `scavenger`, `bingo`, and staged repair | Fixed `greyward_seals` objective spanning landmarks (castle, bell tower, prison, cathedral, and arena) |
| **Events & mechanics** | Seven global `room_events/` definitions, multiple `special-rooms`, and an `affixes` pool | Landmark `combat-barriers`, three-story bell tower `clear-display` progression, and locked arena waves in `special-rooms` |
| **Mobs & loot** | Floor-specific custom mobs, vein harvesting (`on-vein-harvest`), and copper coin drops via `events.on-mob-kill` | Dedicated `mob_qualities/`, three `chest_tiers/` (exploration, supplies, vault), and gear `loot_qualities/` |
| **Extraction & HUD** | `portal` extraction (5 points), dual boss bars including `{dungeon_minimap}`, and `on-room-enter` prompts | `portal` extraction (5 points, `scope: party`) and dual boss bars including `{dungeon_minimap}` |

---

## Recommended authoring order

When building a full content pack, work through these five stages in order:

1. **Frame the run:** Read [Dungeon profiles](../profiles/README.md), [Entry, inventories, and economy](../profiles/entry-and-economy.md), and [Background terrain](../profiles/terrain.md) to decide between a buried underground dungeon and an open surface town.
2. **Design the topology:** Use [Layouts, sub-dungeons, and multiple floors](../profiles/layout-and-floors.md) and [World borders and shrinking zones](../profiles/world-border.md) to plan single-floor, multi-floor shaft, sub-dungeon, or Jigsaw layouts.
3. **Build rooms and themes:** Follow [Room templates](../rooms/README.md) (geometry, connectors, POIs, part libraries, structure imports, and MCP tools), [Theme palettes](../themes/README.md), and [3D display models](../display-models.md).
4. **Add gameplay:** Configure [Objectives](../objectives/README.md), [Mobs and encounters](../entities-and-encounters/README.md), [Loot, chests, and extraction](../loot-and-keys/README.md), and [Affixes](../affixes/README.md).
5. **Layer mechanics and polish:** Use [Room bindings, inline events, and the HUD](../profiles/rooms-and-hud.md), [Room events and special rooms](../room-events/README.md), and the [Power engine](../powers/README.md) for combat barriers, locked waves, boss bars, sounds, and particles.
