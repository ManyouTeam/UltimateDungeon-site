# 🛠️ Advanced room control abilities

The plugin provides four advanced room abilities: `room_players`, `room_world`, `room_objects`, and `room_control`. Like the [22 basic abilities](room-abilities.md), they work only under `on-flow-*`. An omitted `anchor` is the current control or the event's primary POI.

## `room_players`

Requires `operation`. Default `scope` is `PLAYER`; also accepts `ROOM` and `RUN` except where noted. Uses `anchor` for a destination, and `amount` (`-100–100`), `mode` (`ADD` by default, `SET`, or `MULTIPLY`), or `lock` for the applicable operations.

### CHECKPOINT

Sets the target players' respawn checkpoint at `anchor`. Skips a destination that fails `isSafePowerDestination`.

```yaml
save_checkpoint:
  type: room_players
  operation: CHECKPOINT
  scope: RUN
  anchor: boss_entry
```

### LIVES

Adjusts remaining lives with `mode` and integer `amount` (default `1`). Clamps the result to `0–100`.

```yaml
grant_extra_life:
  type: room_players
  operation: LIVES
  scope: ROOM
  mode: ADD
  amount: 1
```

### REVIVE

Revives downed or spectating players in scope. Fires `on-player-revive` and `on-flow-player-revive`. Use `ROOM` or `RUN` to revive teammates.

```yaml
revive_party:
  type: room_players
  operation: REVIVE
  scope: RUN
```

### SPECTATE

Locks an already spectating player's camera if the spectator-lock conditions are met. Only `scope: PLAYER` is allowed. The `lock` field applies only here, and if specified must be `true`; false is not an unlock.

```yaml
lock_spectator_cam:
  type: room_players
  operation: SPECTATE
  scope: PLAYER
  lock: true
```

### TELEPORT

Moves active players in scope to `anchor`, updates their dungeon room, and skips an unsafe `isSafePowerDestination` result.

```yaml
warp_arena:
  type: room_players
  operation: TELEPORT
  scope: ROOM
  anchor: arena_center
```

### LEAVE

Immediately settles each affected player individually and removes them from the run (`settleFromPower(run, player, false)`).

### FINISH

Settles a successful run for the whole team (`settleFromPower(run, context.player(), true)`). Ignores `scope`.

```yaml
complete_dungeon:
  type: room_players
  operation: FINISH
```

## `room_world`

`RoomMechanisms` tracks temporary changes. `RESET` or `room_reset` restores them. Each room can track **8192** changed blocks; additional writes are rejected. Blocks must be within the room, loaded chunks, and world height, and may not be containers or other `TileState` blocks, nonempty POI blocks, closed combat barriers, or connector apertures. A solid-block write is canceled atomically if a player not riding a platform occupies the destination.

### SET

Place `1–64` `blocks.<id>.{x, y, z, data}` relative to `anchor`, rotating offsets with the room. Each component is `-32–32`; `data` is vanilla `BlockData` and defaults to `minecraft:air`. `physics` defaults to false.

```yaml
build_bridge:
  type: room_world
  operation: SET
  anchor: bridge_start
  physics: false
  blocks:
    b1: { x: 0, y: 0, z: 1, data: 'minecraft:stone_bricks' }
    b2: { x: 0, y: 0, z: 2, data: 'minecraft:stone_bricks' }
```

### MOVE

Step a group of non-air, non-`TileState` blocks in `direction`: `NORTH`, `SOUTH`, `EAST`, `WEST`, `UP`, or `DOWN`. Horizontal direction and offsets rotate with the room. Carries active nonspectating players standing on top while there is space. Stops at a blocked or unwritable destination or if a passenger lacks room.

`id` defaults to the config path and prevents another active task with that ID. Requires `1–64` `blocks.<id>.{x, y, z}` with offsets `-32–32` from `anchor`, with no `data`. `steps` defaults to `1` (`1–32`); `interval` to `4` (`1–100` ticks).

```yaml
lift_platform:
  type: room_world
  operation: MOVE
  id: elevator_1
  anchor: lift_origin
  direction: UP
  steps: 6
  interval: 5
  blocks:
    p1: { x: 0, y: 0, z: 0 }
    p2: { x: 1, y: 0, z: 0 }
```

### PUSH

Registers a non-`TileState` block at `anchor` as a pushable puzzle piece. The same `id` (config path by default) does not reset a piece that has moved. A push slides up to `steps` (`1–32`, default `16`) or until blocked, at `interval` ticks per step (`1–100`, default `2`). Use `room_check.block` to detect arrival.

```yaml
register_crate:
  type: room_world
  operation: PUSH
  id: emerald_crate
  anchor: crate_spawn
  steps: 1
  interval: 2
```

### ACCESS

Temporarily allows `PLACE`, `BREAK`, and/or `BUCKET` in required `access`. The cube is centered on `anchor` and includes each offset within `radius` along all three axes. `radius` defaults to `0` (`0–12` blocks). `id` defaults to the config path. Player changes are recorded and restored on reset.

```yaml
allow_bridge_build:
  type: room_world
  operation: ACCESS
  id: chasm_zone
  anchor: chasm_center
  radius: 4
  access:
    - PLACE
    - BREAK
```

### TILE

Overlays a loaded `.droom.json` `template` at `anchor` with the floor theme and room rotation. Template volume (X × Y × Z) may not exceed **4096 blocks**. Both `include-air` and `physics` default to false; enable the first to overwrite with air and the second to apply vanilla physics.

```yaml
summon_shrine:
  type: room_world
  operation: TILE
  anchor: shrine_origin
  template: mini_altar_overlay
  include-air: false
```

### TOGGLE

Switches a vanilla `Openable` block (door, trapdoor, gate) or `Powerable` block (lever, button) at `anchor` and applies physics. Both halves of a door update together.

### CONNECTOR

Seals or opens a room connector using iron bars. Unlike `room_close_passage`, works in any room (`requireLeaf = false`). Requires `connector` matching `[a-z0-9_:-]{1,64}`. `mode` is `OPEN`, `CLOSE`, or `TOGGLE` (default).

```yaml
seal_north_gate:
  type: room_world
  operation: CONNECTOR
  connector: north
  mode: CLOSE
```

### RESET

No specific fields. Immediately restores temporary blocks, cancels movement, removes access regions and pushables, unseals managed connectors, and removes room objects.

## `room_objects`

Manages room-lifetime objects, cleaned up on `room_reset` or `room_world: RESET`. Requires `kind` and `id`, with IDs matching `[a-z0-9_-]{1,32}` and scoped to `kind/id`. `operation` is `SET` (create or replace, default), `REMOVE`, or `TOGGLE`.

### HOLOGRAM

Creates a nonpersistent `TextDisplay` with `Billboard.CENTER` at `anchor`. `text` defaults to empty; supports colors and continuously refreshes `{var:<key>}` from run state.

### BOSS_BAR

Creates and updates a room bar for active players in `scope` (`ROOM` by default, also `PLAYER` or `RUN`); removes it when they leave scope. `text` defaults to empty and accepts run variables. Bukkit `color` and `style` default to `RED` and `SOLID`. `progress` is `0–1`, default `1.0`; `progress-variable` reads a run variable and takes precedence.

```yaml
show_forge_bar:
  type: room_objects
  kind: BOSS_BAR
  id: forge_heat
  operation: SET
  scope: ROOM
  text: '&6Forge heat: {var:heat_pct}%'
  color: YELLOW
  style: SEGMENTED_10
  progress-variable: heat_ratio
```

### CHUNKS

Keeps chunks around the `anchor` chunk loaded until removal or reset. `radius` is `0–2` chunks (default `0`), giving a `1×1`, `3×3`, or `5×5` square.

### NPC

Uses Citizens to create a room-bound temporary NPC at `anchor`. `entity` is a Bukkit `EntityType`, default `PLAYER`; `text` defaults to empty and accepts `{var:...}`. Reset destroys the NPC.

```yaml
spawn_guide_npc:
  type: room_objects
  kind: NPC
  id: dungeon_sage
  operation: SET
  anchor: sage_spot
  entity: VILLAGER
  text: '&eRuins Sage'
```

## `room_control`

Requires `operation`. Accepted operation-specific fields include `anchor`, `name`, `value`, `amount` (`1–64`), `radius` (`1–32`), `scope` (`PLAYER` by default, also `ROOM` or `RUN`), `material`, `drop`, `table`, `title`, `caster-ticks` (`1–1200`), `key-id`, and `dungeon-only`.

### STATUS

Writes `value` (default empty) to `run.powerStatus`. Read it with `{dungeon_status}` or a `run_state.status` condition.

### DIFFICULTY

Sets difficulty to `amount` (integer `1–64`, default `1`), clamped between `1` and the profile's `difficulty.max`.

### ITEM

Creates `amount` (`1–64`, default `1`, limited to stack size) of a required non-air Bukkit `material`. Tags it as current-run loot. `drop: true` drops at `anchor`; false (default) puts it in each player's inventory in `scope`, dropping overflow at the anchor. Optional `key-id` matches `[a-z0-9_-]{1,64}` and makes a key for `room_key`; `dungeon-only` is false by default and prevents extraction when true.

```yaml
drop_crypt_key:
  type: room_control
  operation: ITEM
  material: TRIPWIRE_HOOK
  amount: 1
  key-id: mossdeep-crypt
  dungeon-only: true
  drop: false
  scope: PLAYER
```

### REWARD

Opens a separate reward container per player in `scope`. Each player's selection persists when reopened, keyed by room instance and config path. `table` defaults to profile `loot.chest`; `title` defaults to `"Rewards"`.

```yaml
open_personal_stash:
  type: room_control
  operation: REWARD
  scope: PLAYER
  table: mossdeep_reliquary
  title: '&5Hidden Relic Cache'
```

### MYTHIC_SKILL

Requires MythicMobs. Casts required skill `name` at `anchor` using a valid same-world `SOURCE`, or a temporary `Marker` if none is available. `amount` is a skill level/power (`1–64`, default `1`). To support delayed skills, `caster-ticks` keeps the temporary caster for `1–1200` ticks (default `200`).

### MYTHIC_SIGNAL

Requires MythicMobs. Sends required signal `name` to MythicMobs entities within `radius` (`1–32` blocks, default `16`) of `anchor`. `caster-ticks` sets the temporary marker lifetime (`1–1200`, default `200`).

```yaml
trigger_boss_phase2:
  type: room_control
  operation: MYTHIC_SIGNAL
  anchor: boss_center
  name: PHASE_TWO
  radius: 24
  caster-ticks: 100
```

See [Room abilities](room-abilities.md), [Triggers](triggers.md), [Conditions and modifiers](conditions-and-modifiers.md), [General abilities](abilities.md), and [Room events](../room-events/README.md).
