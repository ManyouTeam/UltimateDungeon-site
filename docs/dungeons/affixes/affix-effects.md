# 📜 Eight affix effects

Affix effect IDs use underscores. Modifiers from several affixes stack according to the effect's rules.

## Attribute modifiers (`attribute`)

Apply a vanilla `AttributeModifier` to each spawned dungeon mob or entering player. Leaving players have all `ultimatedungeon:run_affix_*` modifiers removed.

| Field | Type | Description (all required) |
| --- | --- | --- |
| `target` | String | `mob` or `player` |
| `attribute` | String | Bukkit registry key. `minecraft:` can be omitted, for example `max_health`, `attack_damage`, `movement_speed`, or `scale`. |
| `operation` | String | `add` uses `ADD_NUMBER`. `multiply` uses `ADD_SCALAR` relative to the base, e.g. `0.2` for +20%. `set` computes `value - instance.getValue()` on attachment and applies that difference as `ADD_NUMBER`. |
| `value` | Number | `-1000.0–1000.0`. Changing `max_health` refreshes current health to the new maximum. |

`set` adjusts the current value once. Later equipment or other modifiers still change the attribute normally.

```yaml
# From pack/mossdeep/affixes/frenzy.yml (high-damage, low-health mobs).
effects:
  attribute1:
    type: attribute
    target: mob
    attribute: attack_damage
    operation: multiply
    value: 3.0
  attribute2:
    type: attribute
    target: mob
    attribute: movement_speed
    operation: multiply
    value: 0.1
  attribute3:
    type: attribute
    target: mob
    attribute: max_health
    operation: set
    value: 1
```

## Encounter size (`mob_count`)

Set required nonzero integer `amount` in `-8–8`. Only encounters with `scale-count: true` are affected. Mobs per point and wave use `clamp(baseCount + difficulty - 1 + extraMobs, 1, 8)`.

```yaml
effects:
  crowded_halls:
    type: mob_count
    amount: 2
```

## Chest rolls (`chest_rolls`)

Required nonzero integer `amount` in `-16–16` changes ordinary chest random rolls. Multiple affixes accumulate in `extraChestRolls`. The type ID is plural.

```yaml
effects:
  bountiful_chests:
    type: chest_rolls
    amount: 2
```

## Loot quantity and rarity (`loot_quality`)

Set at least one nonzero integer in `-100–100`. `quantity-percent` scales random rolls, e.g. `25` adds 25%. `rarity-percent` changes the weight of items with non-common vanilla rarity in ordinary entries, and only `rare: true` quality weights in dynamic entries.

```yaml
effects:
  gilded_vault:
    type: loot_quality
    quantity-percent: 20
    rarity-percent: 30
```

## Chest traps (`chest_trap`)

| Field | Type | Default | Behavior |
| --- | --- | --- | --- |
| `chance` | Decimal | `0.0` | Add `-1.0–1.0` to trap probability. Must be nonzero unless `disable: true`. Sum affix chances, then add the table's `trap.chance`. |
| `disable` | Boolean | `false` | If any affix sets it, disable all chest traps for the run. |
| `power` | String | `null` | Existing Power from `powers/`, used only if the chest has no own trap Power. Later affixes overwrite `run.trapPower` rather than forming a pool. |

```yaml
effects:
  cursed_latches:
    type: chest_trap
    chance: 0.15
    power: vault_affix_poison_trap
```

## Gear wear (`durability`)

Set required nonzero integer `percent` in `-100–100`. `50` raises durability loss by 50%, `-50` reduces it by 50%, and `-100` prevents loss.

```yaml
effects:
  corrosive_air:
    type: durability
    percent: 40
```

## Run-wide Power (`power`)

Set required `power` to a registered `powers/*.yml` ID. It runs for this instance, e.g. to apply Wither on attacks, freeze periodically, retaliate on damage, or heal on opening a chest.

```yaml
effects:
  frostbite_aura:
    type: power
    power: freezing_affix
```

## Run rules (`run_rule`)

Set at least one effective change:

| Field | Type | Default | Behavior |
| --- | --- | --- | --- |
| `seconds` | Nonzero integer | `0` | Add `-3600–3600` seconds to the initial timer. |
| `levels` | Nonzero integer | `0` | Change mob levels by `-100–100`. |
| `lock-early-exit` | Boolean | `false` | Block early extraction (`BAIL`) before the main objective is ready. |

```yaml
effects:
  sealed_expedition:
    type: run_rule
    seconds: 120
    levels: 2
    lock-early-exit: true
```
