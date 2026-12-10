# 🧱 Room template specification (`.droom.json`)

Room templates describe voxels, abstract material slots (`@slot`), connectors, POIs, random parts, and 3D model sockets. A separate [theme palette](../themes/README.md) resolves slots to actual Minecraft block states.

Coordinates are local from the minimum corner `[0, 0, 0]`, with +X east, +Y up, and +Z south. Boxes are half-open: `min` is included, `max` excluded. A floor from `[0,0,0]` to `[11,1,11]` covers X/Z 0–10 at Y=0, with player feet at Y=1. Most IDs match `[a-z0-9_:-]{1,64}`. For file names, use `[a-z0-9_-]{1,64}` so `/dungeon template` can reload them from disk.

## Top-level fields

Put strict JSON in the content pack's `rooms/`, including subdirectories. No duplicate keys or trailing commas; maximum depth `64`.

| Field | Default or requirement | Description |
| --- | --- | --- |
| `formatVersion` | Required integer `1` | Template protocol |
| `boundsConvention` | `"half_open"` | Only supported value. |
| `id` | Required `[a-z0-9_:-]{1,64}` | Must match `<id>.droom.json`. |
| `size` | Required positive integer triple | Outer box size. |
| `tags` | `[]` | E.g. `start`, `objective`, `geode` for objectives, floor pools, or connector `targetRoomTags`. |
| `allowedRotations` | `[0, 90, 180, 270]` | Unique subset of the four angles. |
| `reservedVolumes` | Full outer box | Collision boxes for irregular rooms. |
| `slotContracts` | Required object | All material slots; use `{}` for fixed vanilla blocks. |
| `primitives` | Required array | Voxel drawing; may be `[]` for an imported-only room. |
| `connectors` | Required array | External room or corridor openings; `[]` for a standalone test room. |
| `connectorOpenings` | `{}` | Draw openings only when connected. |
| `pois` | Required array | Gameplay points. |
| `voxelAsset` | `null` | External `.nbt` or `.schem` import. |
| `variationGroups` | `[]` | Seeded internal variants. |
| `partLibraries` and `partSockets` | Omitted | Together reference 1–8 `.dparts.json` libraries and define 1–12 sockets. |
| `modelSockets` | `[]` | Up to eight [3D model sockets](../display-models.md). |
| `floorZones` | `[]` | Internal areas with `id`, `priority`, `min`, `max`, and `connects`. |
| `validation` | Defaults below | If provided, requires `"minimumClearance": 2`. |

Primitive-only rooms are at most `96 × 80 × 96` and 490,000 voxels. MCP writes at most 1 MB per template. Imported structures are at most 256 blocks per axis, 8,388,608 voxels total, and 16 MiB compressed per `.nbt` or `.schem`.

## Slot contracts (slotContracts)

Slot names are not hard-coded. Choose names matching `@[a-z][a-z0-9_]*`, excluding reserved `@air`. Every slot must be defined in the theme palette with the same family and compatible requirements.

| Conventional slot | Family | Use |
| --- | --- | --- |
| `@wall_primary` | `FULL_CUBE` | Main walls, unused door seals, corridor shell |
| `@wall_accent` | `FULL_CUBE` | Trim and frames |
| `@floor` | `FULL_CUBE` | Floors; corridors require standing support |
| `@stairs` | `STAIRS` | Stair primitives and raised corridors |
| `@railing` | `FENCE` | Railings |
| `@light` | `FULL_CUBE` | Light, often `minEmission: 10` |
| `@container` | `CHEST` | Loot, usually `type: "single"` |
| `@cave_skin`, `@cave_roof`, `@cave_floor` | `ROCK_SURFACE` | Cave walls, ceilings, and floors shaped by noise |
| `@mine_rock` | `FULL_CUBE` | Natural corridor rock |

Required `family` must be one of:

| Family | Typical block |
| --- | --- |
| `FULL_CUBE` | Solid building blocks or lights |
| `STAIRS` | Stairs; required for stair primitives |
| `SLAB` | Slabs with `half` and `type` as applicable |
| `FENCE` | Connecting fences |
| `WALL` | Connecting walls |
| `PANE` | Glass panes or iron bars |
| `CHEST` | Chests, barrels, trapped chests, shulker boxes; required for loot |
| `CAMPFIRE` | Campfires and soul campfires |
| `AXIS` | Logs, basalt, chains, portals |
| `FLUID` | Water or lava |
| `AIR` | Air or void; invalid in POI `blockSlot` |
| `ROCK_SURFACE` | Carvable surface for theme noise |

Optional `supportsStanding` defaults true for `FULL_CUBE`, `STAIRS`, and `AXIS`, false otherwise. `minEmission` is `0–15` (default 0). A nonblank `connectionGroup` constrains fences, walls, or panes. A nonblank `half` supplies stair or slab `"bottom"` or `"top"`. `type` can set chests to `"single"` or slabs to `"bottom"`, `"top"`, or `"double"`. Those three fields default to null.

`ROCK_SURFACE` forbids `supportsStanding: true`, nonzero `minEmission`, `connectionGroup`, `half`, and `type`. With backed wall noise or surface noise, it must touch concrete solid non-air Minecraft blocks, not `@wall_primary` or another slot. Otherwise the whole surface can be carved away. See [palette noise](../themes/palette-and-noise.md#rock-wall-ceiling-and-floor-noise).

## Geometry validation

Omit `validation` to use defaults. If present, `minimumClearance` is required and must be 2. `requireAllConnectorsConnected`, `requireAllVariations`, and `includePoiOccupancy` default true. Rooms with part sockets always validate all combinations. `allowStepJumps` defaults false; enable to allow one-block jumps without stairs in offline pathfinding.

```json
"validation": {
  "minimumClearance": 2,
  "allowStepJumps": true
}
```

## Examples

### Minimal start room with an extraction portal

```json
{
  "formatVersion": 1,
  "boundsConvention": "half_open",
  "id": "portal_entry",
  "size": [9, 6, 9],
  "tags": ["start"],
  "allowedRotations": [0, 90, 180, 270],
  "slotContracts": {},
  "primitives": [
    { "id": "floor", "type": "box", "min": [0, 0, 0], "max": [9, 1, 9], "block": "minecraft:polished_deepslate" },
    { "id": "portal_left", "type": "box", "min": [2, 1, 4], "max": [3, 4, 5], "block": "minecraft:chiseled_deepslate" },
    { "id": "portal_right", "type": "box", "min": [6, 1, 4], "max": [7, 4, 5], "block": "minecraft:chiseled_deepslate" },
    { "id": "portal_lintel", "type": "box", "min": [2, 4, 4], "max": [7, 5, 5], "block": "minecraft:deepslate_tiles" },
    { "id": "portal_surface", "type": "box", "min": [3, 1, 4], "max": [6, 4, 5], "block": "minecraft:nether_portal[axis=x]" }
  ],
  "connectors": [],
  "pois": [
    { "id": "spawn", "type": "start", "position": [4, 1, 7] },
    { "id": "return_gate", "type": "extraction", "position": [4, 1, 4] }
  ]
}
```

This standalone example uses fixed blocks with `slotContracts: {}`, draws the Y=0 floor and the 3×3 portal, and sets `spawn` at `[4, 1, 7]` and `return_gate` in the portal. Generated network rooms should have at least one connector.

### Slot contracts, reserved volumes, floor zones, and validation

```json
{
  "slotContracts": {
    "@wall_primary": { "family": "FULL_CUBE" },
    "@floor": { "family": "FULL_CUBE", "supportsStanding": true },
    "@light": { "family": "FULL_CUBE", "minEmission": 10 },
    "@railing": { "family": "FENCE", "connectionGroup": "wooden_fence" },
    "@container": { "family": "CHEST", "type": "single" },
    "@cave_skin": { "family": "ROCK_SURFACE" }
  },
  "reservedVolumes": [
    { "min": [10, 0, 0], "max": [21, 19, 41] },
    { "min": [0, 0, 4], "max": [10, 14, 24] }
  ],
  "floorZones": [
    {
      "id": "ground",
      "priority": 0,
      "min": [0, 1, 0],
      "max": [31, 6, 41],
      "connects": ["upper_deck"]
    },
    {
      "id": "upper_deck",
      "priority": 1,
      "min": [10, 6, 0],
      "max": [21, 14, 20],
      "connects": ["ground"]
    }
  ],
  "validation": {
    "minimumClearance": 2,
    "allowStepJumps": true
  }
}
```

See [geometry and connectors](geometry-and-connectors.md), [POIs and parts](pois-and-parts.md), [structure imports and Jigsaw](structure-import-and-jigsaw.md), and [authoring tools](tools-and-mcp.md).
