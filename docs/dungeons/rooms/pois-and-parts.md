# 📍 Points of interest, variants, and part libraries

POIs set room interactions and anchor points. See [structure imports and Jigsaw](structure-import-and-jigsaw.md) for importing blocks, replacing vanilla chests or spawners with `poiRules`, and offline geometry.

## Points of interest (`pois`)

| Field | Default or requirement | Description |
| --- | --- | --- |
| `id` | Required `[a-z0-9_:-]{1,64}` | Unique ID for bindings, special rooms, and Power anchors. |
| `type` | Required | One of the seven types below. |
| `position` | Required [X,Y,Z] | Local position within `size`. |
| `facing` | `null` | Cardinal direction, `UP`, or `DOWN`. Rotates with the room. |
| `blockSlot` | `null` | Declared `@slot` from `slotContracts`, not `AIR`. Omit to place no block. |
| `state` | `{}` | Additional state properties; requires `blockSlot`, cannot conflict with its `half` or `type`. |
| `interactionStand` | `null` | Standing cell used for interaction and reachability. The access point is this cell or `position`. Put it in adjacent air for solid POIs. |
| `occupiedBox` | `null` | Protected multi-block box containing `position` and inside `reservedVolumes`. |
| `profile` | `null` | Default loot or encounter ID for a `loot` or `mob` POI, even without a room binding. An explicit POI binding can replace it. |
| `tags` | `[]` | Objective and event matching and control tags. |

| Type | Block and behavior |
| --- | --- |
| `start` | No block required. Exactly one in `start-template`. |
| `extraction` | Physical block for `at-point`; optional for `portal` with an anchor in the portal or on the adjoining frame. Interact or use `/dungeon leave` in point mode. |
| `loot` | `CHEST` slot required. Tag a room-event reward `room_event_reward`. |
| `vein` | Optional physical ore slot. Override loot and chance in `room-bindings.pois`. |
| `mob` | No block. Do not use the starting room for ordinary encounters. May carry hunt tags and be a clear prerequisite. |
| `altar` | Physical for altars and switches, blockless for merchant and item controls. Used by `activate`, `repair`, `escort`, special controls, and event anchors tagged `room_event_anchor`. |
| `anchor` | Pure position for room Powers such as `location.anchor`, `room_world`, `room_objects`, and `room_players`. |

```json
"pois": [
  { "id": "spawn", "type": "start", "position": [7, 1, 12] },
  {
    "id": "exit_pedestal",
    "type": "extraction",
    "position": [7, 1, 7],
    "blockSlot": "@control_exit",
    "interactionStand": [7, 1, 8]
  },
  {
    "id": "chest_north",
    "type": "loot",
    "position": [7, 1, 2],
    "facing": "SOUTH",
    "blockSlot": "@container",
    "interactionStand": [7, 1, 3],
    "profile": "mossdeep_chest",
    "tags": ["archive_relic"]
  },
  {
    "id": "ore_vein_1",
    "type": "vein",
    "position": [3, 2, 3],
    "blockSlot": "@ore_vein",
    "interactionStand": [4, 1, 3]
  },
  {
    "id": "guard_1",
    "type": "mob",
    "position": [7, 1, 7],
    "tags": ["marked_warden"]
  },
  {
    "id": "shrine_altar",
    "type": "altar",
    "position": [7, 1, 10],
    "blockSlot": "@control_resonator",
    "interactionStand": [7, 1, 9],
    "tags": ["ancient_shrine", "room_event_anchor"]
  },
  { "id": "center_anchor", "type": "anchor", "position": [7, 3, 7] }
]
```

`blockSlot` cannot contain a fixed `minecraft:...` state. To use a fixed block at the POI, place it first with a `box` primitive or define a theme slot, and choose an adjacent air cell as the standing point.

## Variants (`variationGroups`)

A group uses a unique `id` not shared with a part socket, `selection: "exactly_one"`, a `default` candidate, and a nonempty `choices` list. Each option has `id`, nonnegative `weight`, and `primitives` (empty allowed). Select one deterministically per seed. Override weights with theme `variations.<groupId>.<choiceId>`.

```json
"variationGroups": [
  {
    "id": "center_feature",
    "selection": "exactly_one",
    "default": "fountain",
    "choices": [
      {
        "id": "fountain",
        "weight": 3.0,
        "primitives": [
          { "id": "basin", "type": "box", "min": [6, 1, 6], "max": [9, 2, 9], "slot": "@wall_primary" }
        ]
      },
      {
        "id": "rubble",
        "weight": 1.0,
        "primitives": [
          { "id": "rock", "type": "box", "min": [7, 1, 7], "max": [8, 3, 8], "slot": "@wall_primary" }
        ]
      }
    ]
  }
]
```

## Part libraries and sockets

Use `partLibraries` and `partSockets` together on a disk-loaded room. List 1–8 unique relative `.dparts.json` paths inside the room file's directory, and define 1–12 sockets. Libraries can hold at most 64 distinct parts in total; each file is limited to 1,000,000 bytes.

```json
{
  "formatVersion": 1,
  "parts": [
    {
      "id": "crate_stack",
      "size": [2, 2, 2],
      "primitives": [
        { "id": "base", "type": "box", "min": [0, 0, 0], "max": [2, 1, 2], "block": "minecraft:barrel[facing=up]" },
        { "id": "top", "type": "box", "min": [0, 1, 0], "max": [1, 2, 1], "block": "minecraft:oak_planks" }
      ]
    },
    {
      "id": "stone_pillar",
      "size": [1, 3, 1],
      "primitives": [
        { "id": "shaft", "type": "pillar", "min": [0, 0, 0], "max": [1, 3, 1], "slot": "@wall_primary" }
      ]
    }
  ]
}
```

A library requires `formatVersion: 1` and `parts` (1–64 objects), each with unique `id` matching `[a-z0-9_:-]{1,64}`, three positive `size` dimensions, and `primitives`. The host declares all slots used by the part.

A socket accepts exactly `id` (unique across sockets and variants), `origin` (local coordinates of the part origin), `default` (a choice ID), and `choices` (1–12 entries with at least one actual part). Each choice accepts only unique `id`, optional `part` ID (omitted means empty), `rotation` (default 0; `0/90/180/270`, forbidden for empty choices), and finite nonnegative `weight`.

```json
"partLibraries": ["mossdeep/furniture.dparts.json"],
"partSockets": [
  {
    "id": "corner_props",
    "origin": [2, 1, 2],
    "default": "crates_north",
    "choices": [
      { "id": "crates_north", "part": "crate_stack", "rotation": 0, "weight": 3.0 },
      { "id": "crates_east", "part": "crate_stack", "rotation": 90, "weight": 2.0 },
      { "id": "pillar", "part": "stone_pillar", "weight": 1.0 },
      { "id": "empty", "weight": 1.0 }
    ]
  }
]
```

Each rotated box `[origin, origin + rotatedSize)` must fit inside `reservedVolumes` without overlapping connector apertures, inside stands or anchor standing areas, POI standing areas/blocks/occupied boxes, or any candidate of another part socket. Internally, every socket is a variant group, so theme `variations.<socketId>.<choiceId>` can override weights, including empty choices.

## 3D display models (`modelSockets`)

Use up to eight model sockets per room with DisplayMotion. Modes include a `fixed` landmark, `preload`, and a weighted `pool`. Position and orientation rotate with the room. See [3D display models and animation](../display-models.md) for installation, presets, YAML, Blockbench, and BD Engine assets.
