# ⚡ Custom objectives (`custom`)

When no built-in objective fits, use `type: custom` with `powers` triggers, the `advance_objective` ability, and the `objective_progress` condition. For example, count vein harvests, time spent holding a floor, defenses without deaths, or several stages.

## Select one counter mode

A custom objective requires `powers` and exactly one of `target` or `tasks`.

| Mode | Configuration | Limits | Dynamic values | Completion |
| --- | --- | --- | --- | --- |
| Single counter | Top-level `target` | `1–100000` | `by-difficulty`, `by-size`, and `by-party-size` | `progress >= target` |
| Multiple tasks | Top-level `tasks.<taskId>` | `1–32` tasks; IDs match `[a-z0-9_:-]{1,64}`. Each target is `1–100000` and their sum is at most `100000`. | Fixed integers only | Each task reaches its own target; total progress is the sum. |

Each task accepts only `name` and `target`. The optional single-line `name` supports `{lang:...}`, appears in `/dungeon status`, and defaults to the task ID. The required `target` is a fixed integer.

## Advance progress from Powers

Objective Powers are run-scoped; they cannot use `on-flow-*` or `on-chest-trap`. Set `type: advance_objective` and configure:

| Field | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `mode` | String | No | `add` | `add` increments or decrements, `set` assigns `amount`, and `reset` zeros progress. |
| `amount` | Integer | No | `1` | Delta or value, clamped to `[0, target]`. Omit with `mode: reset`. |
| `task` | String | Required for multi-task `add` or `set` | None | Existing task ID. In multi-task `reset`, omit to reset all tasks. |

Notifications, `on-objective-progress`, and boss bar updates occur only when a count actually changes. Calling `advance_objective` with `mode`, `amount`, or `task` from `on-objective-progress` is ignored to prevent recursion. If all parameters (`mode`, `amount`, `task`, and `rule`) are omitted, the ability attempts the legacy interaction with the POI block the player's crosshair targets within `6` blocks.

### Check progress (`objective_progress`)

| Field | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `min` | Integer | No | `0` | Inclusive lower bound |
| `max` | Integer | No | Current target cap | Inclusive upper bound, at least `min` |
| `ready` | Boolean | No | Unchecked | Whether the overall objective or selected task has completed |
| `task` | String | No | Overall progress | Task ID to check |

## Bind a boss bar to the objective

Use `type: boss_bar` with `progress: objective` in `powers.on-run-start`. This ties the fill ratio to `objectiveProgress / objectiveTarget`. Each progress change refreshes the party's bar text and fill immediately:

```yaml
powers:
  on-run-start:
    abilities:
      goal_bar:
        type: boss_bar
        id: custom-goal
        title: '{dungeon_objective} · {dungeon_progress}/{dungeon_target}'
        color: GREEN
        progress: objective
```

## Messages

Custom objectives have no built-in `messages.*` keys. Multi-task mode lists `<task name> <current>/<target>` in task order at startup, on progress changes, and on `/dungeon status`. Single-counter mode shows the default progress line in status. Use `message`, `title`, `actionbar`, and `boss_bar` abilities for custom feedback.

## YAML examples

### Mining and defense with a reset on death

```yaml
id: mine_and_defend
type: custom
name: 'Deep Mine and Defend'
start-message: '&eHarvest &f5 &eveins and kill &f10 &eguards. Any party death resets progress.{dungeon_extract_hint}'
completion: extract
tasks:
  veins:
    name: '&bHarvest veins'
    target: 5
  kills:
    name: '&cKill guards'
    target: 10
powers:
  on-vein-harvest:
    abilities:
      add_vein:
        type: advance_objective
        task: veins
        amount: 1
  on-mob-kill:
    conditions:
      ordinary:
        type: event_source
        regular: true
    abilities:
      add_kill:
        type: advance_objective
        task: kills
        amount: 1
  on-player-death:
    abilities:
      reset_all:
        type: advance_objective
        mode: reset
```

### Hold a floor with a dynamic target and boss bar

```yaml
id: hold_cavern
type: custom
name: '{lang:objectives.hold_cavern.name}'
start-message: '&aHold the cavern floor for &f{dungeon_target} &arun ticks, then extract{dungeon_extract_hint}'
completion: extract
target:
  by-difficulty:
    '<=2': 20
    '>=3': 35
powers:
  on-run-start:
    abilities:
      progress-bar:
        type: boss_bar
        id: hold-cavern-bar
        title: '{dungeon_objective} · {dungeon_progress}/{dungeon_target}'
        color: GREEN
        progress: objective
  on-run-tick:
    conditions:
      in-cavern:
        type: run_floor
        floor: cavern
      not-done:
        type: objective_progress
        ready: false
    abilities:
      hold:
        type: advance_objective
        mode: add
        amount: 1
```
