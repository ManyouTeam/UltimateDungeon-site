# ⚙️ Room flow, interaction, and combat abilities (22)

The plugin provides these 22 basic `room_*` abilities for [random room events](../room-events/room-events.md) and [special rooms](../room-events/special-rooms.md). Use them only under `on-flow-*`; using them in profile `events:`, objective `powers:`, or other triggers fails loading. For abilities with `anchor`, the default is the current interaction point or the event's primary POI. To override it, use a POI ID in the room template.

## Stage, timing, and progress

### `room_stage`

Sets the current stage (required `stage` matching `[a-z0-9_-]{1,32}`) and clears active positioning-puzzle state. If the stage matches `lock-room.stage`, exits lock immediately and stay locked until `room_finish` or `room_reset`. Optional `label` replaces the floating control label; `room_check` can test `stage:<name>`.

```yaml
arm:
  type: room_stage
  stage: armed
  label: '&eMechanism armed. Pull the release lever.'
```

### `room_step`

Adds one to sequence `progress`. Optional `label` replaces the completed control's floating label.

```yaml
advance:
  type: room_step
  label: '&a✓ Node charged'
```

### `room_count`

Adds one to event `kills`, typically under `on-flow-kill` with `room_check: kill-target`. No ability-specific fields.

```yaml
count_kill:
  type: room_count
```

### `room_timer`

Defines a deadline (`ready: false`, default) or a ready time (`ready: true`). The deadline is available to `room_check: expired`, `room_actions` via `{remaining_seconds}`, and `task-display` via `{seconds}`. The ready time is tested by `room_check: ready`. `seconds` is `1–600` and defaults to event `seconds` or special-room `time-seconds`. Add optional `offset` `0–120` seconds (default `0`).

```yaml
start_countdown:
  type: room_timer
  seconds: 30
  offset: 5
  ready: false
```

### `room_channel`

Records the triggering player as `channeler` and their position as `channelOrigin` for movement and interruption checks. No ability-specific fields.

```yaml
begin_channel:
  type: room_channel
```

### `room_finish`

Sets stage `complete`, releases the room lock, and cleans up remaining event mobs unless `keep-encounter: true`. Optional `label` sets the completed control text; `unlock: true` unlocks the room's `reward` chest. Both Boolean options default to false.

Set `reward-ui: 'flipcard:<id>'` or `'spintowin:<id>'` to earn one menu opening per active player present when the room is first completed. The menu opens after a successful exit and inventory restoration. See [Completion and room reward menus](../loot-and-keys/reward-menus.md).

```yaml
complete_room:
  type: room_finish
  label: '&a✓ Mechanism solved'
  unlock: true
  keep-encounter: false
```

### `room_reset`

Resets the mechanic, sequence state, and temporary blocks/objects created by `room_world` or `room_objects`. Optional `label` sets the control text. `unlock` opens the reward chest and `keep-encounter` preserves spawned mobs; both default to false.

```yaml
reset_puzzle:
  type: room_reset
  label: '&eRight-click to restart the trial'
  unlock: false
```

### `room_notify`

Required `signal` matches `[a-z0-9_-]{1,32}` and fires `on-flow-signal-<signal>`. `scope` defaults to `ROOM`; `RUN` broadcasts to all ready listeners in the instance. Each room handles a given signal once per chain, with a cap of 256 deliveries per chain.

```yaml
broadcast_arm:
  type: room_notify
  signal: furnace-arm
  scope: RUN
```

## Passage control, keys, trading, and positioning

### `room_close_passage`

Temporarily seals one **leaf-room** opening with iron bars. Requires an unsealed connector with no entity blocking the opening. `connector` is required and matches `[a-z0-9_:-]{1,64}`. Runs required `then` on success or optional `else` on failure. For arbitrary connectors, use [`room_world: CONNECTOR`](room-advanced-abilities.md#connector).

```yaml
seal_exit:
  type: room_close_passage
  connector: north
  then:
    warn:
      type: room_message
      message: '&cThe north passage is sealed!'
      room: true
```

### `room_open_passage`

Unseals all passages in this room closed by `room_close_passage` or `room_key`. No ability-specific fields.

```yaml
unseal_exit:
  type: room_open_passage
```

### `room_key`

Only in `on-flow-interact`. Checks the player's main hand for the material, key ID, and run PDC tag. Consumes one matching key and runs `then` if not already unlocked; otherwise runs `else` if configured.

| Field | Default | Rules |
| --- | --- | --- |
| `key` | Required | Bukkit material, e.g. `TRIPWIRE_HOOK` |
| `key-id` | None | `[a-z0-9_-]{1,64}`; matches loot or the `room_control: ITEM` key |
| `run-loot` | `true` | Require current-run loot; blocks copies brought from outside |
| `connector` | None | Check that this connector can be locked before consuming |
| `then` / `else` | `then` required | Success and failure branches |

```yaml
unlock_crypt:
  type: room_key
  key: TRIPWIRE_HOOK
  key-id: mossdeep-crypt
  run-loot: true
  then:
    finish:
      type: room_finish
      unlock: true
  else:
    deny:
      type: room_message
      message: '&cYou need the Salt Crypt key to open this lock!'
```

### `room_trade`

Only runs under `on-flow-interact` while the room is not `complete`. Supports two mutually exclusive modes:
* **Virtual merchant shop (`offers`):** Vanilla trading UI with dual costs, ItemFormat™ or loot-table outputs, use limits, XP rewards, run-loot restrictions, weighted `rolls`, and difficulty/depth filters.
* **Direct exchange (`material` + `amount` + `table`):** Atomically deducts run-loot materials and awards items from a loot table.

See [Dungeon virtual merchants (`room_trade`)](room-trade.md) for the full field reference, draw rules, and examples.

### `room_presence`

Only under `on-flow-tick`. In required `zones`, map POI IDs to `1–4` online living, non-spectating players each; the sum must be `1–4`. All zones must satisfy their count for required `seconds` (`1–600`) before required `then` runs. `radius` is `0.25–4.0` blocks, default `1.0`.

```yaml
coop_plates:
  type: room_presence
  zones:
    plate_left: 1
    plate_right: 1
  radius: 1.25
  seconds: 3
  then:
    open:
      type: room_finish
      unlock: true
```

### `room_totem`

Only under `on-flow-ready`. Registers a MythicTotem altar in a protected room and emits `on-flow-signal-<signal>` once per room instance per run when all configured `slots` are placed and matched. Requires **MythicTotem**.

* `totem`: Either an inline recipe section (`mode`, `layout` or 3D `layouts` + optional `core-blocks`, `explains`) registered via MythicTotem's `ExternalTotemManager`, or a string ID referencing a passive vanilla `BlockPlaceEvent` recipe loaded by MythicTotem.
* `signal`: Target signal name (triggers `on-flow-signal-<signal>` in the same Power).
* `slots`: Maps `1–64` distinct non-physical `anchor` POI IDs to solid, non-falling vanilla block materials matching `totem`.

See [Build a totem in a protected dungeon](mythic-totem.md) for full examples and protection rules.

### `room_archeology`

Only under `on-flow-ready`. Places a non-respawning **CustomArcheology** block at a non-physical `anchor` POI in an empty cell, with block/explosion protection and single-use carry-out loot. Requires the matching **CustomArcheology 2.3.1** build and **PacketEvents**.

* `anchor`: Non-physical `anchor` POI ID in an empty cell.
* `block`: Non-respawning CustomArcheology block ID.

See [CustomArcheology excavation (`room_archeology`)](custom-archeology.md) for full setup, Velocity placement, and protection rules.

## Combat, effects, and actions

### `room_spawn`

Spawns the configured room-event/special-room `encounter` at its `spawns` unless a spawned encounter is still active. `seed` defaults to `"room-flow"` as the special-room spawn salt. `count-uncredited-deaths` defaults to false; true counts trap and terrain deaths for clearing the wave but issues no kill reward or `on-flow-kill`. Mobs disappearing through unload or burrowing are still replaced.

```yaml
spawn_wave:
  type: room_spawn
  seed: forge-trial
  count-uncredited-deaths: true
```

### `room_damage`

Hits active players within `radius` (`1–32`, defaults to event radius) of `anchor` (primary POI by default). Base `amount` is `0–100`, default `0`. `scale-difficulty: true` adds the current run difficulty (default false). Optional `hit-message` / `miss-message` support `{lang:...}`.

### `room_effect`

Applies a vanilla potion `effect` to all active players in the room. Required namespaced ID, e.g. `minecraft:speed`. `seconds` is `1–600` and defaults to event `seconds`; `amplifier` is `0–10`, default `0` (level I).

### `room_message`

Supply either literal `message` (supports colors and `{lang:...}`) or system language `key`. `room: true` broadcasts to all active players in the room; default false sends to the trigger player. `sequence` defaults to false: `{target}` is `kill-target`; true uses the number of controls.

Other placeholders: `{seconds}` is the **configured total duration**, not remaining time; `{step}` is the one-based interacted control; `{progress}` is completed steps; `{kills}` is counted kills; `{missing}` lists unsatisfied visit tags.

### `room_sound` and `room_particle`

Both support an optional `anchor`. `room_sound` requires a namespaced `sound` such as `minecraft:block.bell.use`; `volume` defaults to `1.0` (`0–5`) and `pitch` to `1.0` (`0–2`). `room_particle` requires a Bukkit `particle` that needs no extra data and a `count` of `1–100`. `x`, `y`, `z`, and `speed` default to zero and accept `0–12`; `radius-spread: true` uses half the event radius as spread.

### `room_actions`

Runs `1–8` [actions](../../format/action-format.md) under required `actions`. Only these nine types are allowed: `message`, `action_bar`, `title`, `sound`, `particle`, `effect`, `player_command`, `console_command`, and `op_command`.

`scope` is `PLAYER` (trigger player, default), `ROOM` (active room players), or `RUN` (all active instance players). Optional `countdown` matches `[a-z0-9_-]{1,32}` and allows one dispatch per player per remaining second for that ID in the room; skips at zero. `{remaining_seconds}` is available in all action text, including `title.sub-title`, and is rounded up (zero before start or after expiry). Under `on-flow-player-*` and `on-flow-run-*`, `scope: PLAYER` also delivers to the triggering player while downed, spectating, or finalizing.

For player state, temporary blocks, moving platforms, object control, rewards, and MythicMobs hooks, continue to [Advanced room control](room-advanced-abilities.md).
