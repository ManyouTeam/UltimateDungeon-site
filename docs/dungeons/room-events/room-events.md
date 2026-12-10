# 🎲 Random room events (`room_events/`)

Define events at `room_events/<id>.yml` and configure their draw pool in profile `room-events`. Each generated dungeon assigns events by weights and required categories to ordinary rooms that match the template, tags, and POIs.

## Mossdeep examples

### Beacon restricted by template and anchor (`orchard_spring.yml`)

```yaml
id: orchard_spring
task-title: '{lang:room-task.spring}'
category: signal
power: mossdeep_spring
rooms:
  - mossdeep_orchard
anchor: bell
label: '{lang:room-event.label-signal}'
seconds: 7
```

### Stealth event that matches tags and reserves spawns (`sculk_echo.yml`)

```yaml
id: sculk_echo
task-title: '{lang:room-task.sculk}'
task-display:
  wave-active: '{lang:room-task.sculk-active}'
category: sculk
power: mossdeep_sculk_echo
tags:
  - sculk_trial
encounter: mossdeep_echo_swarm
reserve-spawns: true
```

### Timed bounty with a stage-dependent boss bar (`guard_bounty.yml`)

```yaml
id: guard_bounty
task-title: '{lang:room-task.bounty}'
task-display:
  stages:
    hunting: '{lang:room-task.bounty-active}'
category: bounty
power: mossdeep_bounty
seconds: 25
kill-target: 2
weight: 2
```

Do not add `entry-message` to `room_events/*.yml`. It fails validation with `Unexpected room event field .entry-message`. To greet players on first entry, use `on-flow-first-enter` plus `send_message` in the attached Power, as in `mossdeep_spring.yml`:

```yaml
powers:
  on-flow-first-enter:
    abilities:
      discovery:
        type: send_message
        message: '{lang:dungeon-room-discovery}{lang:entry-hints.mossdeep_spring}'
```

## Event fields

IDs match `[a-z0-9_:-]{1,64}`. Lists support up to 40 unique IDs.

| Field | Default or range | Description |
| --- | --- | --- |
| `id` | Required string | Unique event ID |
| `power` | Required string | Power from `powers/*.yml` using room-flow triggers and abilities |
| `category` | Power ID | Category for `room-events.required-types` |
| `rooms` | Empty, all ordinary rooms | Match only these templates. No special rooms or templates outside `layout.rooms`. |
| `tags` | Empty | Room template must have all listed tags. |
| `anchor` | First control or first `mob` POI | Explicit ID must be a physical `altar` with `room_event_anchor`. |
| `controls` | Empty | POI ID list. Each must be a physical `altar` tagged `room_event_anchor`. |
| `reward` | `null` | Unlocked `loot` POI tagged `room_event_reward`. |
| `encounter` | `null` | Registered encounter for `room_spawn`. Matching rooms need a `mob` POI. |
| `weight` | `1`; integer `1–1000` | Draw weight |
| `seconds` | `4`; integer `1–600` | Default duration for `room_timer`, `room_effect`, and `room_message` `{seconds}`. |
| `radius` | `5`; integer `2–12` | Default radius for `room_damage` and `room_particle(radius-spread: true)`. |
| `kill-target` | `0`; integer `0–64` | Read by `room_check: kill-target`, `{kill_target}` in the task bar, and `{target}` in messages. |
| `reserve-spawns` | `false` | Reserve `mob` POIs for this event rather than normal spawns or contracts. |
| `shuffle` | `false` | Shuffle ordered control activations per run. |
| `requires-visits` | Empty | Room tags that must have been visited; used by `room_check: visits` and `{missing}`. |
| `label` | `null` | Initial floating control label, supports `{lang:...}`. |
| `locked-label` | `special-room.label-locked` | Locked reward label or language key. |
| `locked-message` | `special-room.locked` | Message or language key on clicking a locked reward. |
| `task-title` | `""` | Single-line fallback for `{dungeon_room_task}`, supports `{lang:...}` and hides at completion. |
| `task-display` | Empty mapping | Override the task by wave or stage. |
| `lock-room` | Empty mapping | `stage`, `gather-point`, and optional `gather-message`. |

## Draw pool in the profile

```yaml
room-events:
  minimum: 6
  maximum: 9
  required-types:
    ambush: 1
    signal: 1
    hazard: 1
    bounty: 1
    blessing: 1
    sculk: 1
  pool:
    - pit_watch
    - orchard_spring
    - vent_surge
    - guard_bounty
    - wind_draft
    - time_hourglass
    - sculk_echo
```

| Field | Default or range | Description |
| --- | --- | --- |
| `minimum` | `1`; `1` to minimum rooms minus 1 | Minimum draw count |
| `maximum` | `minimum`; minimum to minimum rooms minus 1 | Maximum draw count |
| `required-types` | Empty mapping | Category to guaranteed count, each `1–minimum`. Their sum cannot exceed `minimum`, and each needs a candidate in `pool`. |
| `pool` | Required list, `1–40` unique IDs | Every event must match at least one ordinary template outside `special-rooms`. |

## Lock a room

When `room_stage` sets `lock-room.stage`, the exits lock and missing teammates are gathered or guided. `room_finish` or `room_reset` unlocks the room.

```yaml
lock-room:
  stage: fighting
  gather-point: resonator
  gather-message: '&eThe exits lock once everyone enters.'
```

`stage` must match `[a-z0-9_-]{1,32}` and cannot be `idle` or `complete`. `gather-point` must reference an internal POI with an `accessPoint` in the reserved room interior and outside connector `aperture`s. The room needs at least one connector. Optional `gather-message` is nonempty, one line, at most 256 characters.

## Task bar

A profile boss bar under `events.on-run-start` that uses `{dungeon_room_task}` updates on entering the room and hides in `complete`. Fallback: `task-title`. Event combat uses `wave-active` or `wave-break` first; the latter reads encounter `interval-seconds`. Otherwise match `stages.<stage>` (ID `[a-z0-9_-]{1,32}`, not `complete`). All messages are nonempty single lines and support `{lang:...}`.

```yaml
task-title: '&cArena &8· &fPrepare to fight'
task-display:
  wave-active: '&cArena &8· &fWave {wave}/{waves} &8· &f{remaining} left'
  wave-break: '&cArena &8· &fWave {next_wave}/{waves} &8· &eStarts in {next_wave_seconds}s'
  stages:
    assembling: '&cArena &8· &fGathering the party'
    hunting: '&eBounty target &8· &f{kills}/{kill_target} &8· &7{seconds}s left'
```

| Placeholders | Meaning |
| --- | --- |
| `{wave}`, `{waves}`, `{remaining}` | Current wave, total waves, remaining enemies in the wave |
| `{next_wave}`, `{next_wave_seconds}` | Next wave and seconds until it spawns during a break |
| `{room_remaining}` | Enemies remaining across the room |
| `{seconds}` | Seconds left on the current `room_timer` |
| `{kills}`, `{kill_target}` | Kills and required kills |
| `{progress}`, `{steps}` | Completed and total sequence steps |

See [Special rooms](special-rooms.md), [Room abilities](../powers/room-abilities.md), and [Profile pools and rules](../profiles/pools-and-rules.md).
