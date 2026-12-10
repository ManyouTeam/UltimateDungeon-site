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

Set `reward-ui: 'flipcard:<id>'` or `'spintowin:<id>'` to earn one menu opening per active player present when the room is first completed. The menu opens after a successful exit and inventory restoration. See [completion and room reward menus](../profiles/pools-and-rules.md#completion-and-room-reward-menus).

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

Only runs under `on-flow-interact` while the room is not `complete`. Choose either a virtual shop with `offers` or a direct exchange with `material`, `amount`, and `table`.

#### Virtual merchant (`offers`)

Opens the vanilla merchant interface. Optional `title` defaults to empty and supports player placeholders and colors. With `per-player: true` (default), offers are generated deterministically from the run seed and player UUID, and uses are tracked per player; false shares stock and limits. Define `1–27` offers. Optional `rolls` is an integer or a `'min~max'` / `'min-max'` range in `0–27`. Optional `then` runs when at least one valid offer opens, `else` when none do.

| Offer field | Default | Rules |
| --- | --- | --- |
| `cost` | Required | Non-air Bukkit `material` and `amount` (integer or `'min~max'` / `'min-max'`, capped by the material's stack size) |
| `cost2` | None | Optional second cost with the same format |
| `item` / `table` | Exactly one | Build [ItemFormat™](../../format/itemformat-tm/README.md), or roll a `loot/` table once per offer at the run's `rarityPercent` and `difficulty` and take its first result |
| `max-uses` | `-1` | `-1–1000`, `-1` means unlimited and `0` counts as one |
| `xp-reward` | `false` | Vanilla merchant XP orb on confirmation |
| `run-loot-only` | `true` | Require both cost slots to carry current-run loot tags |
| `weight` | `1` | Non-guaranteed draw weight `1–10000` |
| `guaranteed` | `false` | If `rolls` is configured, a qualifying offer is always added without using a roll |
| `unique` | `true` | Remove after drawing; false allows variants from repeated rolls |
| `min-difficulty` / `max-difficulty` | `0` / `0` | `0–100`; zero is unrestricted. Positive max must be at least min. |
| `min-depth` | `0` | `0–64`; zero-based `layout.floors` order. A non-layered dungeon is depth zero. |

Apply difficulty and depth filters first. Without `rolls`, stock every qualifying offer, ignoring `guaranteed`, `weight`, and `unique`. With rolls, add qualifying guaranteed offers, roll how many others to draw, and sample by weight, removing only unique draws. Output items receive the current-run loot tag. `on-room-trade` fires on each confirmed trade, not when opening the window.

```yaml
deep_merchant:
  type: room_trade
  title: '&6Deepwell Merchant · Relic Market'
  per-player: true
  rolls: '2~3'
  offers:
    # 1. Guaranteed supplies: no roll spent; outside emeralds accepted, three uses, grants XP
    steady_apple:
      guaranteed: true
      cost:
        material: EMERALD
        amount: '3~5'
      item:
        material: GOLDEN_APPLE
        amount: 2
      max-uses: 3
      xp-reward: true
      run-loot-only: false

    # 2. Dual-cost trade on floor 2 and deeper, difficulty 2–10
    reliquary_forge:
      weight: 3
      unique: true
      min-depth: 1
      min-difficulty: 2
      max-difficulty: 10
      cost:
        material: DIAMOND
        amount: '2~4'
      cost2:
        material: GOLD_INGOT
        amount: 6
      table: mossdeep_reliquary
      max-uses: 1
      run-loot-only: true

    # 3. Mystery item: multiple draws reroll the table and price
    mystery_trinket:
      weight: 5
      unique: false
      cost:
        material: GOLD_INGOT
        amount: '4~8'
      table: mossdeep_common
      max-uses: 2
      run-loot-only: true

    # 4. High-difficulty trade: difficulty 5 and above
    abyss_relic:
      weight: 2
      min-difficulty: 5
      cost:
        material: NETHERITE_SCRAP
        amount: 1
      cost2:
        material: EMERALD
        amount: '8~12'
      table: mossdeep_boss_loot
      max-uses: 1
      xp-reward: true
      run-loot-only: true
  then:
    greet:
      type: room_sound
      sound: minecraft:entity.villager.trade
  else:
    closed:
      type: room_message
      message: '&7The merchant has no offers for you today.'
```

#### Direct exchange (`material` + `amount` + `table`)

Atomically deducts `amount` (`1–2304`) of the Bukkit `material` tagged as current-run loot and awards items from `table`. All three fields and `then` are required. Lack of materials or inventory space invokes optional `else` without consuming anything.

```yaml
merchant_offer:
  type: room_trade
  material: GOLD_INGOT
  amount: 8
  table: mossdeep_reliquary
  then:
    thanks:
      type: room_message
      message: '&aTrade complete! Good luck in the deep wells.'
  else:
    poor:
      type: room_message
      message: '&cYou need 8 gold ingots from this run and enough inventory space!'
```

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

In `on-flow-ready`, place a CustomArcheology block at a non-physical `anchor` POI in an empty cell. Provide the matching CustomArcheology brush through the starter kit or another in-run item source. The referenced block must have respawning disabled.

```yaml
on-flow-ready:
  abilities:
    ruin_dig:
      type: room_archeology
      anchor: excavation
      block: suspicious_stone
```

Install the matching CustomArcheology 2.3.1 build and its PacketEvents dependency. Placed blocks are protected against breaking and explosions, and runs defaulting to `ADVENTURE` mode automatically switch players to `SURVIVAL` mode when a room uses a valid `room_archeology` block. Brushing a dungeon-placed block drops run loot that can be taken out on a successful exit. Each point can be excavated once per run. Resetting the room or unloading the instance removes only the blocks the dungeon placed, even if another archeology block has replaced one at the same coordinates.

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
