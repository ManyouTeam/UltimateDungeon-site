# 🎬 Action format

Use actions in profile `start-actions`, mob `drop-actions`, loot table `chest.open-actions` and `chest.bonus-proc.actions`, menu `open-actions` and `close-actions`, button `actions` and `fail-actions`, and condition `meet-actions` and `not-meet-actions`. Keys under `actions` can be freely named, for example `1`, `welcome`, or `sound`. Execution follows YAML order.

## Common modifiers

| Field | Type | Default | Applies to | Description |
| --- | --- | --- | --- | --- |
| `type` | String | Required | All actions | Action type ID |
| `open-once` | Boolean | `false` | Menu `open-actions` | Run only when first opened, not when entered from another menu or refreshed. |
| `click-type` | String | Unrestricted | Button `actions` | Run only for a matching click; supports combinations such as `LEFT;;SHIFT_LEFT`. |
| `all-dungeon-players` | Boolean | `false` | Mob `drop-actions` | Run once per active online party member in the same instance world at the time of the kill. |

## Placeholders

* `{player}` is the triggering player's name. Use `{player_x}`, `{player_y}`, and `{player_z}` for coordinates, `{player_pitch}` and `{player_yaw}` for rotation, and `{world}` or `{player_world}` for the current world.
* In `prompt` `actions` and `cancel-actions`, `{arg}` is chat input and `{arg_1}`, `{arg_2}`, etc. are its individual words.
* In a dungeon, string fields such as messages, titles, commands, and coordinates can also use [built-in placeholders](../placeholders/built-in-placeholders.md), `{lang:...}`, and PlaceholderAPI (`%...%`).

## Messages and effects

| `type` | Required | Optional and defaults | Effect |
| --- | --- | --- | --- |
| `message` | `message` | None | Send chat to the trigger player. |
| `announcement` | `message` | None | Broadcast to all online players. |
| `action_bar` | `message` | None | Show an action-bar message to the player. |
| `title` | `main-title`, `sub-title` | `fade-in: 0`, `stay: 0`, `fade-out: 0` (ticks) | Show a title and subtitle. |
| `sound` | `sound` | `volume: 1.0`, `pitch: 1.0` | Play a sound. Prefer a lowercase key, e.g. `minecraft:entity.experience_orb.pickup`. Bukkit constants also work. Invalid sounds are skipped and logged. |
| `particle` | `particle` | `count: 0`, `offset-x: 0`, `offset-y: 0`, `offset-z: 0`, `speed: 0` | Spawn particles at chest height (`y + 1`). |
| `effect` | `potion` | `duration: 0` (ticks), `level: 0` (level I), `ambient: true`, `particles: true`, `icon: true` | Apply a vanilla potion effect. |

```yaml
actions:
  notify:
    type: title
    main-title: '&aDungeon started'
    sub-title: '&7Good luck'
    fade-in: 10
    stay: 40
    fade-out: 10
  chime:
    type: sound
    sound: minecraft:entity.experience_orb.pickup
    volume: 1.0
    pitch: 1.2
```

## Commands and transfers

| `type` | Required | Optional and defaults | Effect |
| --- | --- | --- | --- |
| `console_command` | `command` | None | Run as console; omit the leading slash. |
| `player_command` | `command` | None | Run as the player. |
| `op_command` | `command` | None | Run with temporary operator permissions. Use with care. |
| `teleport` | `world`, `x`, `y`, `z` | `yaw` and `pitch` default to current | Teleport the player. |
| `connect` | `server` | None | Send the player to a backend through the BungeeCord or Velocity channel. |

## Entity spawning

| `type` | Required | Optional | Effect |
| --- | --- | --- | --- |
| `entity_spawn` | `entity` | `world`, `x`, `y`, `z`; omit `world` for the player's location, otherwise supply all coordinates | Spawn a vanilla Bukkit `EntityType`. |
| `mythicmobs_spawn` | `entity` | `level: 1`, `world`, `x`, `y`, `z` | Spawn a MythicMobs mob. |

## Menus and chat input

| `type` | Required | Optional | Effect |
| --- | --- | --- | --- |
| `open_menu` | `menu` | None | Open the named menu from `menus/`. |
| `close` | None | None | Close the current menu. |
| `back` | None | `menu` as a fallback when history is empty | Return to the previous menu. |
| `update_gui` | None | None | Refresh items and display conditions in place. |
| `update_title` | None | None | Refresh only the current title. |
| `prompt` | `prompt` (or `description`), `actions` | `cancel-actions`, `reopen-on-submit` (default `false`), `reopen-on-cancel` (default `true`) | Close the menu and wait for chat input for 60 seconds. Type `cancel` to cancel. On submission, pass the full `{arg}` and space-separated `{arg_1}`, `{arg_2}`, etc. to `actions`. |

{% hint style="warning" %}
Do not concatenate free-form `{arg}` input into `console_command` or `op_command`. That can allow command injection.
{% endhint %}

## Control flow

| `type` | Required | Optional | Effect |
| --- | --- | --- | --- |
| `delay` | `time` (at least 0 ticks), `actions` | None | Run the actions asynchronously after the delay (20 ticks per second). |
| `chance` | `rate` (`0–100`), `actions` | None | Run the actions with the given percentage chance. |
| `any` | `actions` | `amount` (default `1`) | Randomly select that many different actions. |
| `conditional` | `conditions`, `actions` | Handle failure under `conditions.not-meet-actions` | Run actions if all [conditions](condition-format.md) pass. |
