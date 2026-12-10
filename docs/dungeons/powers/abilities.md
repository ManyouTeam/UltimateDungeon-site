# 🧩 General-purpose Power abilities (25)

These are the **25 abilities** publicly registered by the plugin. They work in standalone Powers, profile `events:`, objective `powers:`, and room `on-flow-*` triggers. For the 24 room-flow-only types, see [Room abilities](room-abilities.md) and [Advanced room control](room-advanced-abilities.md).

## Common fields

See [Ability gates and their order](README.md#ability-gates-and-their-order).

| Field | Default | Rules |
| --- | --- | --- |
| `type` | Required | Ability ID |
| `conditions` | Empty | [Power conditions](conditions-and-modifiers.md) checked before execution |
| `times` / `limit.times` | `0` | Integer `0–2000`, with zero unlimited |
| `cooldown` / `limit.cooldown` | `0.0` | Independent cooldown `0–600` seconds |
| `random` / `limit.random` | `1.0` | Probability `0.0–1.0` |
| `cooldown-message` | None | At most once per second per player; supports `{remaining}` and `{power_id}` |
| `rate` | `1.0` | Weight `0–1000000`; only on direct children of `any_of.abilities` |

`set_passage` is an internal ability and `type: set_passage` fails with `Unknown ability set_passage`. Use `room_close_passage`, `room_open_passage`, or `room_world` with `operation: CONNECTOR` for a room passage.

## Control flow and state

### `conditional`

Executes **every** case whose conditions pass. Supply `cases.<id>.conditions` and `cases.<id>.abilities` for each of up to eight cases. Optional `else-abilities` runs only if none matched.

### `any_of`

Draws without replacement from required `abilities`, weighted by each direct child's `rate` (default `1.0`, `0–1000000`). `amount` defaults to `1`, range `0–8`.

### `delay`

Runs required `abilities` after `ticks` or `delay` (one required, `1–1200` ticks). Canceled at run end, room reset, or player departure.

### `repeat`

Runs required `abilities` immediately, then every `interval` or `period` (default `20`, `1–1200` ticks) through `duration` or `duration-ticks` (default `0`, `0–1200` ticks). Requires `duration / interval <= 32`. Stops on room reset or departure.

### `sequence`

Each activation executes the next of `1–8` `steps.<id>.abilities` in YAML order. `loop` defaults to `true`; false stops after the final step. `room_reset` returns to step 1.

### `limit`

Groups required `abilities` under shared `conditions`, `times`, `cooldown`, or `random` gates. The group has no other behavior.

### `nearby_entities`

Filters entities in the same room, nearest first. Runs `abilities` for each as `TARGET`, then runs `after-abilities` once with `{target_count}` if at least one matched.

| Field | Default | Rules |
| --- | --- | --- |
| `target` / `location` / `distance` / `offset` | `CONTEXT` | [Location selectors](conditions-and-modifiers.md#selectors) for the center |
| `radius` or `radius-x/y/z` | `5.0` | Search radius `0–32` blocks |
| `max-targets` | `0` | Integer `0–128`, zero unlimited |
| `include-source` / `exclude-target` | `false` / `false` | Include the source or exclude the original target |
| `include-living` / `include-items` / `include-non-living` / `include-armor-stands` | `true` / `false` / `false` / `false` | Entity categories |
| `direction-source` / `max-angle` | `SOURCE` / unlimited | View cone, angle `0–180` degrees |
| `match-entity` | Empty | [Entity rules](../../format/match-format.md#entity-rules) |
| `abilities` / `after-abilities` | First required | Per-target and completion actions |

### `state`

Reads and writes numeric state and can call back at a threshold.

| Field | Default | Rules |
| --- | --- | --- |
| `scope` | `POWER` | Current Power, `RUN` (display with `{var:<key>}`), `PLAYER` within this run, or `PERSISTENT` in player PDC across runs |
| `key` | `default` | Outside Power scope, matches `[a-z0-9_-]{1,48}` |
| `owner` / `state-target` / `per-target` | `SOURCE` / `TARGET` / `false` | Power-scope ownership and optional isolation per target |
| `operation` | `ADD` | `ADD`, `SUBTRACT`, `SET`, or `CLEAR` |
| `amount` | `1.0` | `-1000000–1000000` |
| `maximum` | Unlimited | Cap `0–1000000` |
| `duration` | `0.0` | Expiration `0–3600` seconds. Persistent values cannot expire. |
| `trigger-at` | None | Callback threshold `0.000001–1000000`, inclusive |
| `consume-trigger-value` | `false` | Subtract threshold while keeping the remainder |
| `clear-on-trigger` | `true` | Clear on trigger when consumption is disabled |
| `trigger-abilities` / `on-increase` / `on-decrease` / `on-unchanged` | None | Threshold and change-specific callbacks |

## Entity effects

### `fire` and `freeze`

Each defaults `target` to `TARGET`. `fire-ticks` / `freeze-ticks` default to `60`, range `0–1200` ticks. For both, `accumulate: false` (default) **adds** to existing ticks; `true` **replaces** them.

### `set_health` and `set_absorption`

Set living entity health or absorption hearts. For both, `target` defaults to `SOURCE` and `amount` defaults to `10`, range `0–2048`. Both accept formulas with `health` and `max-health`; `set_health` additionally supports `damage` and `original`.

### `set_velocity`

| Field | Default | Rules |
| --- | --- | --- |
| `target` | `TARGET` | Entity |
| `operation` | `SET` | Replace, `ADD`, `SCALE` by `multiplier`, or componentwise `MULTIPLY` |
| `direction` | `VECTOR` | Uses `x/y/z`; also `LOOK`, `LOOK_HORIZONTAL`, `RANDOM_HORIZONTAL_SIDE`, `RANDOM_SIDE`, `SOURCE_TO_TARGET`, `TARGET_TO_SOURCE`, `UP` |
| `x/y/z`, `strength`, `vertical`, `multiplier` | `0` vector, strength `1`, vertical `0`, multiplier `1` | Components and magnitudes `-4–4` |
| `preserve-vertical` / `minimum-vertical` | `false` / unlimited | Preserve original vertical speed, floored at `minimum-vertical`, then add `vertical` |
| `minimum-x/y/z` / `maximum-x/y/z` | Unlimited | Final per-axis bounds `-4–4` |
| `reset-fall-distance` | `false` | Reset fall distance to avoid fall damage |

### `potion_effect`

`target` defaults to `TARGET`; `potion` to `slowness`. `duration` defaults to `60` (`1–6000` ticks); `amplifier` defaults to `0` (`0–5`, zero is level I). `ambient`/`particles`/`icon` default to `false`/`true`/`true`. `accumulate` extends duration when true (default false). Above `infinite-duration-threshold` (default `999999`, range `0–1000000`), duration is infinite.

### `remove_potion_effect`

`target` defaults to `TARGET`. Supply `potion` or `potions` (up to 32 IDs or `ALL`, `BENEFICIAL`, `HARMFUL`, `NEUTRAL`). `max-effects` is `-1–32`; default `-1` means unlimited.

### `potion_cloud`

Affects active players in the same room and is removed on room reset. Location fields `target`, `location`, `distance`, and `offset` default to `CONTEXT`. Cloud `radius` is `0.5–32` blocks (default `3.0`), `duration` `1–1200` ticks (default `100`). `potion` defaults to `poison`; `potion-duration` defaults to `60` (`1–6000` ticks); `potion-amplifier` defaults to `0` (`0–5`). `accumulate` defaults to false.

## Audiovisual effects

### `particle`

Place particles at a location (default `CONTEXT` via `target`, `location`, `distance`, `offset`). Requires a Bukkit `particle` name; absolute-position `VIBRATION` particles are unsupported.

| Field | Default | Range / meaning |
| --- | --- | --- |
| `count` | `1` | `0–100` |
| `offset-x/y/z` | `0` | Spread `0–8` |
| `extra` | `0` | Speed/additional data `0–8` |
| `block` / `item` | None | Material for block/item particles |
| `color` / `from` / `to` / `size` | None | RGB colors and size `0.01–4` for dust and transitions |
| `value` / `delay` / `duration` | None | Special data: value `0–8`, delay/duration `0–60` |

### `sound`

Uses the same location fields, default `CONTEXT`. Requires a Bukkit `sound` name. `volume` defaults to `1.0` (`0–4`), `pitch` to `1.0` (`0–2`).

### `send_message`

Send either `message` or the `messages` list to the associated player. Resolves `{player}`, `{level}`, Power variables, `{lang:...}`, and `{var:...}`.

### `boss_bar`

Creates or updates the active player's top HUD bar. Requires a unique `id` matching `[a-z0-9_-]{1,32}`. `operation` defaults to `SET` and requires a single-line `title`. Optional `corridor-title` is shown in corridors. `REMOVE` accepts only `id` and `operation`. Bukkit `color` defaults to `WHITE` and `style` to `SOLID`. `progress` defaults to `full` and accepts [presets and numeric expressions](../profiles/rooms-and-hud.md#boss-bar-boss_bar).

## Dungeon control

### `adjust_run_time`

Required integer `seconds` from `-3600` to `3600`. Positive adds time; negative subtracts. Fires a cancellable `DungeonTimeChangeEvent`.

### `advance_objective`

`rule` advances a selected Bingo square or active Elixir rule by a positive integer `amount` (default `1`). Custom objective `mode` is `add`, `set`, or `reset`; `amount` is the increment or value, and `task` is required for multi-task objectives except with `reset`. With no arguments, submit the objective block within six blocks of the crosshair. An action with any progress arguments is skipped under `on-objective-progress`, including in delayed or nested children retaining the trigger context.

### `give_run_loot`

`table` defaults to the profile `loot.chest` and must be an existing ID matching `[a-z0-9_-]+`. `drop: false` (default) delivers to inventory; true drops at the event or player's feet if the event has no location.

### `spawn_encounter`

`encounter` defaults to the profile encounter and must be an existing ID matching `[a-z0-9_-]+`. Spawns a wave near the player immediately.

### `request_extraction`

No specific fields. Requests extraction, as with `/dungeon leave`.

For dispatch and context, see the [trigger index](triggers.md) and [selectors, conditions, and modifiers](conditions-and-modifiers.md).
