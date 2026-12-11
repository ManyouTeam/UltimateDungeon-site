# 🏪 Dungeon virtual merchants (`room_trade`)

`room_trade` powers in-dungeon trading for random room events and special rooms. It runs **only under `on-flow-interact` while the room is not in the `complete` stage**, and supports two mutually exclusive modes:

1. **Virtual merchant shop (`offers`):** Opens the vanilla villager trading UI with optional dual costs, fixed items or loot-table rolls, per-offer use limits, XP rewards, current-run loot restrictions, guaranteed + weighted random draws, and difficulty/depth filters.
2. **Direct exchange (`material` + `amount` + `table`):** Atomically deducts a tagged run-loot material from the interacting player's inventory and awards items from a loot table.

---

## Mode A: Virtual merchant shop (`offers`)

### Top-level fields

| Field | Type | Required | Default | Rules |
| :--- | :--- | :--- | :--- | :--- |
| `offers` | Mapping | Yes | None | `1–27` named offer entries (`offers.<offerId>`). |
| `title` | String | No | `""` | Merchant GUI title (supports colors and player placeholders). |
| `per-player` | Boolean | No | **`true`** | `true` generates offers deterministically per player (run seed + player UUID) with independent use counts; `false` shares stock and use limits across the party. |
| `rolls` | Integer or `'min~max'` / `'min-max'` | No | All qualifying offers | Number of non-guaranteed offers to draw (`0–27`). **When omitted, every offer passing difficulty/depth filters is stocked, ignoring `guaranteed`, `weight`, and `unique`.** |
| `then` | Abilities | No | Empty | Runs when at least one valid offer opens. |
| `else` | Abilities | No | Empty | Runs when no valid offers can be built. |

### Offer entry fields (`offers.<offerId>`)

| Field | Default | Rules |
| :--- | :--- | :--- |
| `cost` | Required | Non-air Bukkit `material` and `amount` (integer or `'min~max'` / `'min-max'`, capped by the material's max stack size). |
| `cost2` | None | Optional second payment slot with the same format as `cost`. |
| `item` / `table` | Exactly one | Build with [ItemFormat™](../../format/itemformat-tm/README.md), or roll a `loot/` table once per offer at the run's `rarityPercent` and `difficulty` and take its first result. |
| `max-uses` | `-1` | `-1–1000`; `-1` is unlimited, and `0` counts as `1`. |
| `xp-reward` | `false` | Grants vanilla merchant XP orbs on confirmed trades. |
| `run-loot-only` | `true` | Requires both payment slots to carry current-run loot tags. |
| `weight` | `1` | Weighted draw weight (`1–10000`) for non-guaranteed offers. |
| `guaranteed` | `false` | When `rolls` is set, qualifying guaranteed offers are always stocked without consuming a roll. |
| `unique` | `true` | Removes the offer after drawing; `false` allows repeated draws (useful with `table` or ranged prices to generate variants). |
| `min-difficulty` / `max-difficulty` | `0` / `0` | `0–100`; `0` is unrestricted. A positive max must be at least min. |
| `min-depth` | `0` | `0–64`; zero-based `layout.floors` index (always `0` in non-layered dungeons). |

### Selection and settlement rules

1. Difficulty and depth filters are applied first.
2. If `rolls` is configured, all qualifying `guaranteed: true` offers are added first; then `rolls` is sampled and remaining offers are drawn by `weight` (removing `unique: true` entries after each draw).
3. Output items automatically receive the **current-run loot tag** so they can be carried out on a successful exit.
4. `on-room-trade` fires on each confirmed trade, not when merely opening the merchant window.

### Full example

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

---

## Mode B: Direct exchange (`material` + `amount` + `table`)

Atomically deducts `amount` (`1–2304`) of a Bukkit `material` tagged as current-run loot and awards items from `table`. If the player lacks the required material or inventory space, nothing is consumed and optional `else` runs.

| Field | Type | Required | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `material` | String | Yes | None | Bukkit item material to deduct (e.g. `GOLD_INGOT`, `EMERALD`). |
| `amount` | Integer | Yes | None | Quantity to deduct (`1–2304`). |
| `table` | String | Yes | None | Loot table ID used to grant the reward. |
| `then` | Abilities | Yes | None | Sub-abilities run after a successful exchange. |
| `else` | Abilities | No | Empty | Sub-abilities run when materials or inventory space are insufficient. |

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

---

## Related pages

* [Room flow, interaction, and combat abilities](room-abilities.md)
* [Loot entries and dynamic gear](../loot-and-keys/loot-tables.md)
* [Random room events](../room-events/room-events.md) and [Special rooms](../room-events/special-rooms.md)
