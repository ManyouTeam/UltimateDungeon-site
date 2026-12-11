# 🗺️ Dungeon profiles and world generation

A profile in `pack/<pack>/profiles/<profileId>.yml` or `general_configs/profiles/<profileId>.yml` assembles a playable dungeon: background terrain, room templates, theme palettes, objectives, encounters, loot, affixes, extraction, room mechanisms, and HUD.

## ID and schema

Every profile requires a globally unique `id` matching `[a-z0-9_:-]{1,64}` and `schema: 1`. Use the ID in `/dungeon start <profileId>`.

```yaml
id: mossdeep
schema: 1
```

## Choose a layout

| Dungeon | Settings | Reference |
| --- | --- | --- |
| Fixed-size single floor | `layout.room-count` plus top-level `time-limit-seconds` | [Layout](layout-and-floors.md) |
| Single floor with size presets | `layout.sizes.*` and `layout.default-size`; omit top-level `time-limit-seconds` | [Size presets](layout-and-floors.md#fixed-size-and-size-presets-layoutsizes) |
| Surface town with sewers | `terrain` with `preserve-surface-margins`, `loops.connect-all-adjacent`, and `layout.sub-dungeon` | [Terrain](terrain.md) and [nested sub-dungeons](layout-and-floors.md#nested-sub-dungeons-layoutsub-dungeon) |
| Tower or descending dungeon | `layout.sizes`, `layout.descent`, and `layout.floors`, with `connection.type: shaft` from floor 2 onward | [Multiple floors](layout-and-floors.md#multiple-floors-layoutfloors-and-layoutdescent) |
| Two coupled floors | `connection.type: hub` on floor 2, with aligned shafts, `quotas`, and `minimum-stacked-rooms`; `shaft` from floor 3 onward | [Multiple floors](layout-and-floors.md#multiple-floors-layoutfloors-and-layoutdescent) |
| Vanilla Jigsaw structures | `layout.topology: jigsaw_stitch` plus `size` and `max_distance_from_center` | [Structure imports and Jigsaw](../rooms/structure-import-and-jigsaw.md) |
| Scattered caves and mining | `layout.topology: scattered_cave`, `layout.scattered`, and `block-interaction` | [Scattered caves and mining](scattered-caves.md) |

## Top-level fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | String | Yes | Globally unique `[a-z0-9_:-]{1,64}` |
| `schema` | Integer | Yes | Always `1` |
| `entry` | Mapping | Yes | Required `party.min` and `party.max`, permission, completion prerequisite, per-player admission checks, reconnect grace, and [inventory modes and carry rules](entry-and-economy.md). |
| `layout` | Mapping | Yes | [Start room, room pool, size, tags, loops, sub-dungeons, floors, or Jigsaw](layout-and-floors.md). |
| `time-limit-seconds` | Integer | Conditional | `5–3600` seconds. Required without `layout.sizes`, forbidden with it. |
| `theme-pool` | Weighted mapping | Yes | At least one loaded theme compatible with the platform. See [theme and objective pools](pools-and-rules.md). |
| `objective` / `objective-pool` | String or mapping | Exactly one | Fixed objective, weighted pool, or pool with difficulty and size filters. |
| `encounter` | String | Yes | Default `encounters/*.yml` ID, overridable by floors, room bindings, or the POI template's `profile`. |
| `loot` | Mapping | Yes | Both `loot.chest` (default chest table) and `loot.completion` (completion reward table). |
| `extraction` | Mapping | Yes | [Method, portal options, and conditions](pools-and-rules.md). Defaults to `at-point`; `channel-seconds` is required (`0–30`). |
| `terrain` | String or mapping | No | Preset ID, partial override, or inline [terrain](terrain.md). Defaults to void. |
| `block-interaction` | Mapping | No | [Digging, building, drops, buckets, and explosions](scattered-caves.md#set-the-rules-for-digging-and-building) (`NONE`, `TERRAIN_ONLY`, or `SANDBOX`). |
| `combat` | Mapping | No | Combat room locking (`combat.lock-mode`: `CORRIDOR_BARRIER`, `OPEN_SWARM`, or `BOUNDARY_LOCK`). See [scattered caves](scattered-caves.md#tune-loading-and-exploration). |
| `navigation` | Mapping | No | Undiscovered minimap display (`DEFAULT`, `HIDDEN`, `SIGNAL`, `OUTLINE`), `show-height-indicator`, `compass-hud`, and `sonar`. See [scattered caves](scattered-caves.md#tune-loading-and-exploration). |
| `world-border` | Mapping | No | Override [world border and shrinking zone](world-border.md) defaults. |
| `void-fall` | Mapping | No | Override [void-fall protection](entry-and-economy.md#void-fall-protection-void-fall). |
| `chat` | Mapping | No | Override global `instances.chat` [dungeon and party chat](../../features/party-and-extraction.md#dungeon-and-party-chat) defaults for this profile. |
| `open-prices` | Mapping | No | [Currency or XP fee](entry-and-economy.md#opening-prices-open-prices) paid by the leader. |
| `start-actions` | Actions | No | [Actions](../../format/action-format.md) when each player is teleported in. |
| `starter-kit` | Mapping | No | Temporary gear in `isolated` and `limited_gear`. |
| `mob-drops` | Mapping | No | Suppress vanilla mob drops or override XP. |
| `entities` | Mapping | No | [Profile-local mobs](../entities-and-encounters/entities.md) use the global format and take precedence over global IDs of the same name. |
| `difficulty` | Mapping | No | Default and maximum difficulty (`1–5`). |
| `affixes` | Mapping | No | Count and weighted pool of [affixes](../affixes/README.md) to draw without replacement. |
| `powers` | String list | No | Persistent Power IDs in `powers/*.yml`. |
| `events` | Mapping | No | [Inline Power triggers](rooms-and-hud.md) for boss bars, room entry, reconnecting, spectating, and more. |
| `room-bindings` | Mapping | No | [Room and POI overrides](rooms-and-hud.md) for encounters, loot, spawn chance, clear prerequisites and displays, EnchantedMobs powers, and combat barriers. |
| `room-events` | Mapping | No | [Random room event](../room-events/room-events.md) counts, required types, and pool. |
| `special-rooms` | Mapping | No | [Special room](../room-events/special-rooms.md) bindings for mechanisms, locked waves, merchants, and rewards. |
| `hud` | Mapping | No | Five supported text keys for corridor location, chest and extraction labels, and other HUD text. |
| `room-names` | Mapping | No | One-line room template display names for `{dungeon_room}`. |
| `district-names` | Mapping | No | One-line display names keyed by district tag for room hints and `cake` clues. |

## Further reading

* [Entry, inventories, and economy](entry-and-economy.md): Party limits, three inventory modes, carry rules, four outcomes, void-fall, prices, actions, starter kit, and mob drops.
* [Terrain](terrain.md): Four providers, procedural heights and strata, fluids, ceilings, and adaptation.
* [Layouts](layout-and-floors.md): Single and preset sizes, tags, loops, nested sub-dungeons, shafts, hubs, and Jigsaw.
* [Scattered caves and mining](scattered-caves.md): `scattered_cave` topology, free digging and building (`block-interaction`), build strategies, combat lock modes, compass HUD, and sonar.
* [World borders](world-border.md): Automatic and fixed borders, and timed or condition-triggered shrinking.
* [Pools and extraction](pools-and-rules.md): Themes, objectives, default tables, difficulty, affixes, and portal extraction.
* [Room bindings, inline events, and HUD](rooms-and-hud.md): Powers, boss bars, naming, five-level overrides, `requires-clear`, `clear-display`, `combat-barriers`, room events, and special rooms.
