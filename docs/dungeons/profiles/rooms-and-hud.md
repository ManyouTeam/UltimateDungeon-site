# 🧩 Room bindings, inline events, and HUD

## Start actions, run Powers, and inline events

`start-actions` runs [actions](../../format/action-format.md) once for each member on entry. `powers` lists persistent IDs from `powers/*.yml`, for example `[mossdeep_ambient]`. `events` uses the same structure as a Power's `powers:` mapping for behavior specific to this profile, such as boss bars and room entry messages. Optional controls are `variables`, boolean `enabled`, and `limit.random` from `0.0–1.0`. Use [run and player triggers](../powers/triggers.md), not room-only `on-flow-*` or trap-only `on-chest-trap`.

The bundled profiles create a main and room task bar at `on-run-start` and show room hints at `on-room-enter`:

```yaml
start-actions:
  welcome:
    type: sound
    sound: minecraft:entity.ender_dragon.growl
    volume: 0.6
    pitch: 1.2

events:
  on-room-enter:
    abilities:
      room-name:
        type: send_message
        message: '{lang:dungeon-room-enter}'
  on-player-respawn:
    abilities:
      death-title:
        type: send_message
        message: '{lang:dungeon-death-title}'
  on-run-start:
    abilities:
      objective:
        type: boss_bar
        id: objective
        operation: SET
        title: '{lang:hud.bossbar}{dungeon_minimap}'
        corridor-title: '{lang:hud.bossbar-corridor}{dungeon_minimap}'
        color: YELLOW
        style: SOLID
        progress: time
      room:
        type: boss_bar
        id: room
        title: '{dungeon_room_task}'
        color: BLUE
        style: SOLID
        progress: room_task
```

### Boss bar (`boss_bar`)

| Field | Default | Behavior |
| --- | --- | --- |
| `id` | Required `[a-z0-9_-]{1,32}` | Unique channel; multiple bars can coexist. |
| `operation` | `SET` | `SET` creates or updates; `REMOVE` accepts only `id` and `operation`. |
| `title` | Required for `SET` | Nonempty single line. Supports `{dungeon_minimap}` and `{dungeon_room_task}`; bars with the latter hide when no task is active. |
| `corridor-title` | `title` | Override in corridors; empty hides it there. |
| `color` | `WHITE` | `PINK`, `BLUE`, `RED`, `GREEN`, `YELLOW`, `PURPLE`, `WHITE` |
| `style` | `SOLID` | `SOLID`, `SEGMENTED_6`, `SEGMENTED_10`, `SEGMENTED_12`, `SEGMENTED_20` |
| `progress` | `full` | A preset or a quoted numeric expression. |

Set `progress: room_task` with `title: '{dungeon_room_task}'` to show the current wave, intermission countdown, survival timer, kills remaining, or completed puzzle steps. For a fixed combat measure, choose `wave_remaining` for the current wave or `room_remaining` for all waves in the room. The original `time`, `objective`, `full` and `empty` presets still work.

```yaml
# Fill the bar as players clear the current wave.
progress: "1 - {dungeon_wave_remaining} / {dungeon_wave_size}"
# Or read a run-scoped Power variable.
progress: "{var:boss_shield} / 100"
```

Available numeric tokens include `{dungeon_wave_remaining}`, `{dungeon_wave_size}`, `{dungeon_room_remaining}`, `{dungeon_room_total}`, `{dungeon_room_kills}`, `{dungeon_room_kill_target}`, `{dungeon_room_progress}`, `{dungeon_room_steps}`, `{dungeon_room_seconds}`, `{dungeon_room_total_seconds}`, and `{dungeon_wave_break_seconds}`. Expressions also accept run-scoped Power variables and numeric PlaceholderAPI values. Results are limited to 0–1; division by zero and unresolved or nonnumeric values display an empty bar.

## HUD and display names

```yaml
hud:
  room-location-corridor: '{lang:hud.room-location-corridor}'
  chest: '{lang:hud.chest}'
  chest-opened: '{lang:hud.chest-opened}'
  extraction: '{lang:hud.extraction}'
  extraction-ready: '{lang:hud.extraction-ready}'

room-names:
  mossdeep_gate: 'Mossdeep Entrance Hall'
  mossdeep_salt_crypt: 'Salt Crypt Chamber'

district-names:
  mossdeep: 'Mossdeep'
```

The five valid HUD keys are `room-location-corridor` (`{dungeon_room}` in corridors), `chest` and `chest-opened` (unopened and opened `TextDisplay` labels), and `extraction` and `extraction-ready` (before and after objective readiness). `room-names` maps template IDs to nonempty one-line names for `{dungeon_room}`; `district-names` maps `layout.district-tags` to one-line names for `cake` clues and district hints. Use `send_message` on `on-room-enter`, `on-room-first-enter`, or `on-room-discovered` for entry text.

## Room bindings (room-bindings)

Highest to lowest: profile `room-bindings.<templateId>.pois.<poiId>` → template POI `profile` → profile room binding `encounter` or `loot` → floor default → profile `encounter` or `loot.chest`.

Room-level `encounter` requires a non-start room with at least one `mob` POI. Room-level `loot` requires a `loot` POI. Other fields are `power` / `power-level` for EnchantedMobs, `combat-barriers`, and the `pois` mapping.

| POI type | Allowed fields |
| --- | --- |
| `mob` in non-start rooms | `encounter`, `chance`, `requires-clear`, and `clear-display` |
| `loot` | `loot`, `chance`, and `requires-clear` |
| `vein` | `loot` and `chance` only |

An empty mapping or unrecognized key fails loading. `chance` is integer `0–100`, default `100`. `requires-clear` applies to `mob`, `loot`, and barriers, never veins. It requires a nonempty list of ordinary, guaranteed (chance `100`), same-room `mob` POIs outside the starting room, excluding special-room `spawns`. Every wave at every prerequisite must be cleared. Cycles and self-dependencies fail with `Circular requires-clear dependencies`.

### Clear progress (`clear-display`)

Bind a `mob` POI to a `floorZones` ID. The zone must contain that POI, and only one display can bind to each zone in a room. The required nonempty `label` names the area, and required nonempty `progress` supports `{lang:...}`, `{stage}`, `{remaining}`, and `{total}`. Optional nonempty `completed` shows the clear result. The HUD displays progress to players in the zone.

### Combat barriers (`combat-barriers.<id>`)

Set required integer triples `min` (inclusive) and `max` (exclusive) in room-local coordinates, a non-interactable `FULL_CUBE` `block` such as `minecraft:iron_block` or `minecraft:waxed_cut_copper`, and mandatory same-room `requires-clear` POIs. The barrier must be inside `reservedVolumes` and avoid connector `aperture` and `insideStand`, as well as POI `position`, `accessPoint`, and `occupiedBox`. Barriers cannot overlap and must occupy compiled air only. A room can have at most 64 barrier blocks in total.

### EnchantedMobs powers

Use a list of IDs with sibling `power-level` (e.g. `12`, `'12~18'`, or `{ min: 12, max: 18 }` with minimum at least one). A mapping can instead contain `powers`, nested `power-level`, `on-damage` and other EnchantedMobs triggers, and `enabled`, `hide-name`, `placeholder`, or `limit`. Do not set both nested and sibling `power-level`.

### Greyward three-story belfry example

```yaml
room-bindings:
  greyward_bell_tower:
    combat-barriers:
      gallery_gate:
        min: [9, 10, 3]
        max: [10, 13, 8]
        block: minecraft:waxed_cut_copper
        requires-clear:
          - gate_guard
      bell_chamber_gate:
        min: [12, 20, 15]
        max: [13, 23, 18]
        block: minecraft:waxed_cut_copper
        requires-clear:
          - gallery_crossbows
    pois:
      gate_guard:
        encounter: greyward_tower_guard
        clear-display:
          zone: gatehall
          label: '{lang:greyward-tower.gatehall}'
          progress: '{lang:clear-display.progress}'
          completed: '{lang:greyward-tower.gallery-open}'
      gallery_crossbows:
        encounter: greyward_tower_crossbows
        requires-clear:
          - gate_guard
        clear-display:
          zone: gallery
          label: '{lang:greyward-tower.gallery}'
          progress: '{lang:clear-display.progress}'
          completed: '{lang:greyward-tower.bell-chamber-open}'
      bell_guard:
        encounter: greyward_tower_wardens
        requires-clear:
          - gallery_crossbows
        clear-display:
          zone: bell_chamber
          label: '{lang:greyward-tower.bell-chamber}'
          progress: '{lang:clear-display.progress}'
          completed: '{lang:greyward-tower.vault-open}'
      bell_vault:
        loot: greyward_bell_vault
        requires-clear:
          - bell_guard
```

## Random events and special rooms

Use profile `room-events` to draw events for ordinary rooms from `room_events/`, with counts, required types, and a pool.

```yaml
room-events:
  minimum: 2
  maximum: 4
  required-types:
    - ambush
  pool:
    guard_bounty: 3
    orchard_spring: 2
    sculk_echo: 2
```

Use `special-rooms` to bind mechanisms and locked waves to a specific template.

```yaml
special-rooms:
  greyward_arena:
    power: greyward_arena_raid
    task-title: '{lang:greyward-arena.task}'
    spawns:
      - western_entry
      - northern_entry
      - eastern_entry
    encounter: greyward_arena_raid
    reward: champion_cache
    lock-room:
      stage: assembling
      gather-point: ring_center
      gather-message: '{lang:greyward-arena.sealed}'
```

See [random room events](../room-events/room-events.md), [special rooms](../room-events/special-rooms.md), and [room abilities](../powers/room-abilities.md).
