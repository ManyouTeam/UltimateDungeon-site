# 📐 Geometry primitives and connectors

Primitives draw in array order. Later primitives overwrite earlier blocks at the same position. IDs must be unique across the whole template, including variants and connector openings, and their boxes must fit inside `size`.

| Type | Material | Fields and behavior |
| --- | --- | --- |
| `box` | One of `slot` or vanilla `block` | `id`, `min`, `max`; fill the half-open box. |
| `pillar` | One of `slot` or vanilla `block` | Same as box, semantically a column. |
| `bridge` | One of `slot` or vanilla `block` | Same as box, semantically a bridge deck. |
| `hollow_box` | Slot only | `id`, `min`, `max`, optional positive `thickness` (default 1), with an air interior. |
| `carve` | None | `id`, `min`, `max`; fill with air. |
| `arch` | Slot only | `id`, `min`, `max`, `opening` box inside the frame, `axis` (`X` or `Z`). Leave existing blocks in the opening untouched. |
| `stairs` | `STAIRS` slot | `id`, `origin`, horizontal `direction`, `width`, `steps`, `rise`, `run`; optional perpendicular `widthAxis` (`X`/`Z`), `fillBelow: {minY, slot}` with `@slot` or `@air`. Each tread needs two blocks of headroom; otherwise `BLOCKED_STAIR`. |
| `ascii_layer` | Legend values `@slot`, `@air`, or `"$skip"` | `id`, `origin`, equal-width `rows` (row along +X, rows advance +Z), and single-character `legend`. Draws one layer. |

Only `box`, `bridge`, and `pillar` accept fixed `minecraft:...` states, not simultaneously with `slot`. A missing offline geometry error means you may need a pack [block-geometry.json definition](structure-import-and-jigsaw.md#offline-block-geometry-block-geometryjson).

```json
"primitives": [
  {
    "id": "outer_shell",
    "type": "hollow_box",
    "min": [0, 0, 0],
    "max": [15, 8, 15],
    "slot": "@wall_primary",
    "thickness": 1
  },
  {
    "id": "floor_pad",
    "type": "box",
    "min": [1, 0, 1],
    "max": [14, 1, 14],
    "slot": "@floor"
  },
  {
    "id": "skylight_hole",
    "type": "carve",
    "min": [6, 7, 6],
    "max": [9, 8, 9]
  },
  {
    "id": "center_arch",
    "type": "arch",
    "min": [2, 1, 7],
    "max": [13, 6, 8],
    "slot": "@wall_primary",
    "axis": "X",
    "opening": { "min": [6, 1, 7], "max": [9, 4, 8] }
  },
  {
    "id": "altar_steps",
    "type": "stairs",
    "origin": [6, 1, 10],
    "direction": "NORTH",
    "width": 3,
    "steps": 3,
    "rise": 1,
    "run": 1,
    "slot": "@stairs",
    "fillBelow": { "minY": 1, "slot": "@wall_primary" }
  },
  {
    "id": "pillar_grid",
    "type": "ascii_layer",
    "origin": [2, 1, 2],
    "rows": [
      "P...P",
      ".....",
      "..L..",
      ".....",
      "P...P"
    ],
    "legend": {
      "P": "@wall_primary",
      "L": "@light",
      ".": "$skip"
    }
  }
]
```

## Connectors (`connectors`)

| Field | Default or requirement | Behavior |
| --- | --- | --- |
| `id` | Required `[a-z0-9_:-]{1,64}` | Unique in the room. |
| `facing` | Required | Outward `NORTH`, `SOUTH`, `EAST`, `WEST`, `UP`, or `DOWN`. |
| `anchor` | Required vector | Bottom center inside `aperture`. |
| `aperture` | Required half-open box | Door clearance. |
| `width`, `height` | Required | Width at least 1. Height at least 2 horizontally or 1 vertically. Typical walk corridors use 3×3. |
| `tag` | Required nonempty string | Must match the other end exactly. |
| `insideStand` | Required vector | Standing point with support and two blocks of headroom. |
| `sealSlot` | Required slot, not `@air` | Seal an unused port; also used by `room_close_passage`. |
| `weight` | `1.0`; nonnegative | Relative expansion weight. |
| `traversal` | `"walk"` | `walk`, `stairs`, `ladder`, or `lift`. Both ends must match. Vertical ports forbid `walk`. |
| `targetRoomTags` | `[]` | Up to 16 IDs matching `[a-z0-9_:-]{1,64}`. At least one must match if nonempty. |
| `openingSizes` | `[]` | Alternative width and height pairs. |

A horizontal aperture is one block thick along the facing, exactly `width` wide and `height` high, with `anchor.y = aperture.min.y`. Both `insideStand` and the anchor are checked for standing. A vertical aperture occupies exactly one Y layer.

### Alternative sizes

```json
{
  "id": "north_0",
  "anchor": [11, 4, 0],
  "facing": "NORTH",
  "aperture": { "min": [9, 4, 0], "max": [14, 8, 1] },
  "width": 5,
  "height": 4,
  "tag": "walk_3x3",
  "insideStand": [11, 4, 2],
  "sealSlot": "@wall_primary",
  "openingSizes": [
    { "width": 3, "height": 3 },
    { "width": 4, "height": 3 },
    { "width": 5, "height": 4 }
  ]
}
```

Use only for horizontal, non-Jigsaw `walk` ports. Both dimensions are at most 12; allow up to 16 distinct pairs, including the maximum `{width, height}`. Other pairs fit within the maximum with width at least 1 and height at least 2, centered around the anchor. The full threshold at maximum width and the adjacent inside tread need support and two blocks of clearance or validation reports `UNSAFE_VARIABLE_DOOR`. Choose a shared pair by seed and seal the excess; standing and anchor stay fixed. Fixed-section corridor modules retain the original opening size.

## Open a solid wall only when connected (`connectorOpenings`)

Supply `connectorOpenings.<connectorId>` so a closed natural wall is carved only when connected. Unused faces retain their original blocks rather than being replaced with `sealSlot`.

1. Every voxel in the base aperture must be a concrete vanilla `FULL_CUBE`, not air or a slot such as `@wall_primary`. Otherwise compilation reports `Base room needs a solid rock face at <connectorId>`.
2. Use only `box` and `carve` primitives.
3. Keep all work in `reservedVolumes`, away from other connectors' apertures or standing points (including the block above), and POI positions, access points (including the block above), and occupied boxes.
4. Carve the entire aperture to air.

In this `15 × 8 × 15` room, the north aperture is carved up front and sealed if unused. The solid `minecraft:stone` south face at Z=14 is carved into a 3×3 door only on connection.

```json
"primitives": [
  {
    "id": "outer_shell",
    "type": "hollow_box",
    "min": [0, 0, 0],
    "max": [15, 8, 15],
    "slot": "@wall_primary",
    "thickness": 1
  },
  {
    "id": "floor_pad",
    "type": "box",
    "min": [1, 0, 1],
    "max": [14, 1, 14],
    "slot": "@floor"
  },
  {
    "id": "north_door_carve",
    "type": "carve",
    "min": [6, 1, 0],
    "max": [9, 4, 1]
  },
  {
    "id": "south_rock_face",
    "type": "box",
    "min": [6, 1, 14],
    "max": [9, 4, 15],
    "block": "minecraft:stone"
  }
],
"connectors": [
  {
    "id": "north",
    "facing": "NORTH",
    "anchor": [7, 1, 0],
    "width": 3,
    "height": 3,
    "tag": "walk_3x3",
    "weight": 1.0,
    "aperture": { "min": [6, 1, 0], "max": [9, 4, 1] },
    "insideStand": [7, 1, 1],
    "sealSlot": "@wall_primary"
  },
  {
    "id": "south",
    "facing": "SOUTH",
    "anchor": [7, 1, 14],
    "width": 3,
    "height": 3,
    "tag": "walk_3x3",
    "weight": 1.0,
    "aperture": { "min": [6, 1, 14], "max": [9, 4, 15] },
    "insideStand": [7, 1, 13],
    "sealSlot": "@wall_primary"
  }
],
"connectorOpenings": {
  "south": [
    {
      "id": "south_gate_carve",
      "type": "carve",
      "min": [6, 1, 14],
      "max": [9, 4, 15]
    }
  ]
},
"validation": {
  "minimumClearance": 2,
  "allowStepJumps": false
}
```

## Reserved volumes and floor zones

The default collision volume is the full outer box. For L-shaped, T-shaped, stepped, or courtyard rooms, specify boxes in `reservedVolumes` so other rooms or corridors can occupy empty corners. All non-air voxels, POI occupied boxes, part or model sockets, and opening primitives must be fully inside.

A `floorZones` entry has unique `id`, integer `priority`, `min` and `max` within `size`, and existing `connects` IDs other than itself. Use zones for offline analysis and runtime floor membership. Zones with equal priority cannot overlap; make a nested zone higher priority.
