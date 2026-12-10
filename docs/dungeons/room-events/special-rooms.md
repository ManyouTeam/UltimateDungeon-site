# 🏛️ Special rooms (`special-rooms`)

In `profiles/<ID>.yml`, assign `special-rooms.<templateId>` to a fixed template. Every generated instance of that template gets the configured puzzle, locked boss fight, merchant, floating item control, or discovery prerequisite. Random room events do not apply to these templates.

## Mossdeep examples

```yaml
special-rooms:
  # Example 1: Floating item control and locked multi-wave boss fight
  mossdeep_arena:
    power: mossdeep_boss
    task-title: '{lang:room-task.arena}'
    task-display:
      wave-active: '{lang:room-task.arena-wave}'
      wave-break: '{lang:room-task.arena-break}'
    controls:
      - horn
    item-controls:
      horn: goat_horn
    spawns:
      - watch
    reward: store
    encounter: mossdeep_raiders
    label: '{lang:mossdeep.horn}'
    lock-room:
      stage: fighting
      gather-point: horn

  # Example 2: Villager merchant control
  mossdeep_exchange:
    power: mossdeep_trade
    task-title: '{lang:room-task.trade}'
    controls:
      - counter
    merchant-controls:
      counter: minecraft:toolsmith
    label: '{lang:mossdeep.trade-counter}'

  # Example 3: Shuffled multi-control puzzle
  mossdeep_chimes:
    power: mossdeep_chimes
    task-title: '{lang:room-task.chimes}'
    task-display:
      stages:
        sequence: '{lang:room-task.chimes-sequence}'
    controls:
      - bass
      - tenor
      - alto
    reward: store
    shuffle: true
    label: '{lang:special-room.label-rune}'
    time-seconds: 35

  # Example 4: Unlock by exploring other rooms, with a readiness preview
  mossdeep_smugglers:
    power: mossdeep_hideout
    task-title: '{lang:room-task.hideout}'
    reward: store
    requires-visits:
      - mill
    preview-ready: true
```

Use strictly lowercase `merchant-controls` and `item-controls` values matching `[a-z0-9_:-]{1,64}`, e.g. `counter: minecraft:toolsmith` or `counter: toolsmith` and `horn: goat_horn`. Uppercase `ARMORER` or `GOLD_INGOT` fails with `Expected an ID at ...`.

## Fields

| Field | Default or range | Description |
| --- | --- | --- |
| `power` | Required string | Power using room-flow triggers and abilities. |
| `label` | `null` | Initial floating control label. Supports `{lang:...}`. |
| `task-title` | `""` | Single-line task hint for `{dungeon_room_task}`, separate from the control label. |
| `task-display` | Empty | Wave or stage override. |
| `controls` | Empty | If present, `1–8` unique `altar` POI IDs. |
| `merchant-controls` | Empty | Control ID to lowercase profession; stationary invulnerable villager at a blockless altar. Right-click fires `on-flow-interact`. |
| `item-controls` | Empty | Control ID to lowercase item material; floating clickable item at a blockless altar. Hides at `complete`. |
| `reward` | `null` | Physical `loot` POI with the `CHEST` contract. |
| `spawns` | Empty | If present, `1–8` unique `mob` POI IDs. |
| `encounter` | `null` | Encounter ID for `room_spawn`. |
| `time-seconds` | `30`; `1–600` | Default for `room_timer`, `room_effect`, and `{seconds}` in `room_message`. |
| `shuffle` | `false` | Shuffle ordered controls each run. |
| `kill-target` | `0`; `0–64` | Required kills. |
| `requires-visits` | Empty | If present, `1–8` unique room tags. |
| `count-normal-kills` | `false` | Count kills from ordinary room spawns toward the target. |
| `preview-ready` | `false` | Preview unlocked reward state before activation using current kills and visits. |
| `lock-room` | Empty | Lock stage, gather point and optional gather message. |

## Validation

* The template must occur in `layout.rooms`, must not be `layout.start-template`, and is excluded from `room-events.pool`.
* `controls`, `spawns`, and `requires-visits` cannot be empty when set. Each requires 1–8 unique entries.
* A reward is a `loot` POI with a physical block whose slot family's `CHEST`.
* Every merchant or item control is listed in `controls`, and no ID can be both. Regular controls are physical `altar` POIs. Merchant controls are blockless altars with `position = accessPoint` and a lowercase profession in `Registry.VILLAGER_PROFESSION`. Item controls are blockless altars with lowercase non-air item materials (`material.isItem() && !material.isAir()`).
* With an encounter, `spawns` cannot be empty and `kill-target <= encounter.count * encounter.waves * spawns.size()`. With `count-normal-kills: true` and a positive target, guaranteed ordinary mobs must meet it, excluding objective or event points and any point with chance below `100`.
* Reward, control, and spawn POIs must not match the main objective or have `room_event_anchor` or `room_event_reward`. Their binding chance must equal `100`. Special spawns cannot have `room-bindings.pois.<id>.encounter` overrides.
* Every required visit tag must appear on another template in `layout.rooms`.
* A lock gather point must be inside the reserved room volume with `accessPoint` outside all connector apertures. The room needs at least one connector.

## Locks and task bars

Use the same [format and precedence as room events](room-events.md). `lock-room.stage` matches `[a-z0-9_-]{1,32}` and excludes `idle` and `complete`. Set an internal `gather-point` and optionally a one-line `gather-message` up to 256 characters. `room_stage` locks exits at the chosen stage; `room_finish` or `room_reset` unlocks them.

With `{dungeon_room_task}` in the profile boss bar, `task-display` refreshes from `wave-active`, `wave-break`, or `stages.<stage>` (not `complete`). Available placeholders: `{wave}`, `{waves}`, `{remaining}`, `{next_wave}`, `{next_wave_seconds}`, `{room_remaining}`, `{seconds}` (remaining room timer), `{kills}`, `{kill_target}`, `{progress}`, `{steps}`.

See [Room abilities](../powers/room-abilities.md) and [POIs and parts](../rooms/pois-and-parts.md).
