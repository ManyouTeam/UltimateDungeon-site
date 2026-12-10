# 🎲 Theme pools, objective pools, and extraction

Configure these fields on the profile to control the theme, objective, difficulty scaling, and extraction on each run:

```yaml
theme-pool:
  mossdeep: 1

objective-pool:
  mossdeep_resonance: 4
  mossdeep_delvers:
    weight: 2
    min-difficulty: 3
    sizes:
      - medium
      - large
  mossdeep_trail:
    weight: 1
    max-difficulty: 2

encounter: mossdeep_watch
loot:
  chest: mossdeep_satchel
  completion: mossdeep_cache

extraction:
  method: portal
  points: 5
  scope: party
  channel-seconds: 10

difficulty:
  default: 1
  max: 5

affixes:
  count: 1
  pool:
    lucky: 2
    extended: 2
    crowded: 1
    enraged: 1
```

## Theme pool (`theme-pool`)

Draw the base theme by weight. Individual floors can override it in `layout.floors.<floor>.theme`. A theme must support the current `paper` or `spigot` platform and compile successfully for all candidate rooms and their allowed rotations.

## Objectives (`objective` or `objective-pool`)

Set exactly one. `objective` accepts a single ID or a map of IDs to weights. Use `/dungeon start <profile> --objective=<objectiveId>` to request one directly.

`objective-pool` accepts `1–32` entries and supports difficulty and size filters. An integer entry is a weight in `1–10000` with no filters. A mapping accepts:

| Field | Type | Default and range | Description |
| --- | --- | --- | --- |
| `weight` | Integer | `1` (`1–10000`) | Draw weight |
| `min-difficulty` | Integer | Unlimited (`1–5`) | Minimum final difficulty |
| `max-difficulty` | Integer | Unlimited (`1–5`) | Maximum final difficulty |
| `sizes` | String list | All sizes | Nonempty unique list of IDs from `layout.sizes`. Forbidden if sizes are not configured. |

Apply the filters using the chosen size and final difficulty after affixes, even when an objective is requested with `--objective=`.

## Default encounter and loot

| Field | Description |
| --- | --- |
| `encounter` | Required string ID from `encounters/*.yml`, the lowest fallback priority. |
| `loot.chest` | Required string ID from `loot/*.yml`, used unless a floor, binding, or POI specifies a replacement. |
| `loot.completion` | Required string ID for settlement rewards for each qualifying member on `COMPLETE`. |

The [five-level binding precedence](rooms-and-hud.md#room-bindings-room-bindings) is individual POI → template `profile` → room binding → floor default → profile default. See [Keys and carry-out rules](../loot-and-keys/keys-and-extraction.md) for keys and `dungeon-only` loot.

### Completion and room reward menus

Add `completion-ui` to the profile's existing `loot` section. It is an extra award; `loot.completion` still points to the item reward table.

```yaml
loot:
  chest: ruins_chest
  completion: ruins_clear
  completion-ui: 'flipcard:ruins_bonus'
```

`room_finish.reward-ui` uses the same reference format, including `'spintowin:wheels/ruins_bonus'` for a SpinToWin wheel (requires ArcMenu). Use a dedicated free reward UI if players should not pay: the provider still controls prices, draws, and rewards.

UltimateDungeon opens one earned menu after the player exits and their original inventory is restored. In Velocity mode, install the reward providers on the entry server; workers save the rewards there through the shared inventory directory. If a menu cannot open, or more rewards are queued, use `/dungeon rewards` outside the dungeon. Each reward grants one opening, not one draw.

If the server stops while opening a menu, the reward remains under `reward-uis` in the player's inventory record. An entry marked in `reward-uis-opening` is not retried automatically. After confirming the provider did not grant a reward, stop the server and clear only that entry's opening marker to allow another attempt.

## Difficulty and affixes (`difficulty` and `affixes`)

`difficulty.max` is `1–5` (default `1`); `difficulty.default` is `1–max` (default `1`). With `difficultySteps = difficulty - 1`:

1. Scalable encounters spawn one more mob per wave and step: `clamp(base + difficultySteps + extraMobs, 1, 8)`.
2. The default mob quality table adds `0.07` to the health multiplier, `0.04` to the attack multiplier, and `2` to the EnchantedMobs Power budget per step. Elite and rare quality progress uses `clamp((depth + 0.25 * difficultySteps) / qualityDepthSpan, 0, 1)`. Configure `health-per-difficulty`, `attack-per-difficulty`, and `power-per-difficulty` in [mob quality tables](../entities-and-encounters/mob-qualities.md).
3. Extra chest rolls are `floor(difficultySteps / 2)`.
4. Loot entries and `objective-pool` apply `min-difficulty` and `max-difficulty`.
5. `room_damage` with `scale-difficulty: true` scales its damage.

`affixes.count` draws that many [affixes](../affixes/README.md) without replacement from the weighted `affixes.pool`. Default `0`, maximum the pool size.

## Extraction (`extraction`)

| Field | Type | Default or range | Description |
| --- | --- | --- | --- |
| `method` | String | `at-point` | `at-point`: right-click or use `/dungeon leave` within `radius` of an `extraction` POI. `anywhere`: run the command anywhere in the dungeon. `portal`: step into portal blocks. |
| `channel-seconds` | Required integer | `0–30` | `0` is instant. Otherwise stand still, or stay inside the portal in portal mode. |
| `radius` | Integer | `3` (`1–64` blocks) | Interaction radius in `at-point` mode. |
| `conditions` | Conditions | Empty | Optional additional [conditions](../../format/condition-format.md). |

### Portal-only settings

The four fields below are invalid unless `extraction.method: portal`.

```yaml
extraction:
  method: portal
  points: 5
  max-uses-per-point: 1
  scope: individual
  activate-on-ready: true
  channel-seconds: 3
```

| Field | Type | Default or range | Description |
| --- | --- | --- | --- |
| `points` | Integer | Unset (`1–144`) | Number of rooms planned for extraction. Both Mossdeep and Greyward use `5`. A positive value removes the requirement for a start-room `extraction` POI. Limited individual extraction raises the minimum if needed for the party. |
| `max-uses-per-point` | Integer | `0`, unlimited | Each portal loses one use per extracted player. Omit, use zero, or use a negative value for unlimited. When depleted, only the interior blocks are removed; the frame and exhausted marker remain. |
| `scope` | String | `individual` for limited uses, `party` otherwise | `individual` settles only the player entering. `party` after objective completion extracts all eligible members if the portal has enough uses. Before completion only the early-extracting member settles. |
| `activate-on-ready` | Boolean | `false` | For `completion: extract`, light the portal when the objective is ready and close it if progress falls below the target. Exhausted portals do not reopen. |

* **Construction:** Use any frame blocks and fill the interior with `minecraft:nether_portal[axis=x]` or `minecraft:nether_portal[axis=z]`. This extracts players rather than taking them to the Nether. One `extraction` POI per connected interior, anchored in the interior or its adjoining frame. A solid frame anchor needs `interactionStand`. Interiors of separate portals may not touch.
* **Individual quotas:** If `scope: individual` and `max-uses-per-point > 0`, require at least `max(points, ceil(party size / max-uses-per-point))` distinct extraction rooms. Each counts once and must have a guaranteed `extraction` POI. The run is cancelled before world creation if the size or pool cannot meet the quota.
* **Channeling:** The action bar shows a countdown if `channel-seconds > 0`. Moving inside a single portal is allowed; leaving it, taking damage, or a room-event lock interrupts the channel and fires `on-extraction-interrupt`.
* **Minimap:** Discovered portals show as gray rings, cyan after the objective is ready, and gray again on depletion. Exhausted portals are not used for directional hints.

With live teammates left, an individually extracted player enters spectator mode (`on-player-spectate`). Use `/dungeon leave` to exit. A player also returns automatically once no teammate is available or the run ends. Spectators are not counted as alive and use no additional portal charges.
