# 📦 Chest presets, rolls, and traps

Define a reusable `chest_tiers/<presetId>.yml` with `tier`, `chest`, and `trap`. Reference it with top-level `preset` in a loot table.

```yaml
id: mossdeep_reliquary_chest
tier:
  id: epic
  bonus-rolls: 2
  quality-profile: mossdeep_equipment
  quality-weights:
    poor: 0
    common: 15
    rare: 45
    epic: 30
    legendary: 10
chest:
  per-player: true
  label: '{lang:pack-text.mossdeep_reliquary_chest.label}'
  open-actions:
    sound:
      type: sound
      sound: minecraft:block.enchantment_table.use
      volume: 0.9
      pitch: 1.2
  bonus-proc:
    chance: 0.20
    extra-rolls: 2
    actions:
      hint:
        type: action_bar
        message: '{lang:pack-text.mossdeep_reliquary_chest.bonus-message}'
trap:
  chance: 0.15
  powers:
    mossdeep_chest_snare: 2
    vault_affix_poison_trap: 2
```

## Inheritance

Without `preset`, use only inline settings. With it, `tier.id` and `tier.bonus-rolls` override per field. Replacing `tier.quality-profile` resets inherited `quality-weights` to the new profile defaults. With the same profile, local `quality-weights` replaces the inherited mapping and unlisted tiers use defaults. Chest fields `per-player`, `break-to-loot`, `auto-pickup`, `remove-when-empty`, `label`, and `open-actions` override individually. A defined `bonus-proc` replaces the entire inherited block: supply `chance` and `extra-rolls` again; omitted `actions` are cleared. A defined `trap` also replaces the whole block: provide `chance` and `power` or `powers`.

## Number of rolls

Guaranteed entries produce once without spending rolls if difficulty, depth, and quality checks pass. For random rolls:

```text
bonus = floorBonusRolls + extraChestRolls + floor((difficulty - 1) / 2) + tier.bonus-rolls + bonusProcExtraRolls
expected = clamp((rolls + bonus) * (1 + quantityPercent / 100.0), 0, 64)
```

Floor bonus is zero on a single floor. `extraChestRolls` sums affix bonuses. Difficulty 1–2 adds zero, 3–4 adds one, and so on. The chest proc adds bonus rolls only when triggered; it never triggers on veins. Take `floor(expected)`, plus one with probability equal to the fractional part. For 3.4, three rolls occur 60% of the time.

At difficulty 3 in the forge (two floor bonus rolls), with one affix roll and a reliquary tier bonus of two, `bonus = 6`. Base `rolls: 3` and `quantity-percent: +25%` give 11.25: 11 rolls 75% of the time and 12 rolls 25%. The 20% proc adds two rolls, giving 13.75: 13 rolls 25% and 14 rolls 75%. Guaranteed items remain separate.

Completion rewards, `give_run_loot`, `room_control: REWARD`, and `room_trade` use base rolls, guaranteed entries, and rarity, without chest bonuses or quantity scaling. Rarity changes ordinary non-`COMMON` entry weights by 0–1000%; dynamic entries only use it in the [quality draw](loot-qualities.md). Included tables inherit quantity, rarity, difficulty, and depth, but do not repeat the parent bonus. Skip previously visited IDs. Vanilla loot is appended last.

## Vanilla and data pack loot (vanilla-loot)

Set at least one of `entries`, `include`, or `vanilla-loot`. List entries have equal weight; mappings specify each table and weight.

```yaml
id: dungeon_vanilla_chest
chest:
  per-player: true
vanilla-loot:
  tables:
    - minecraft:chests/simple_dungeon
  rolls: 1
  luck-from-rarity: true
```

```yaml
vanilla-loot:
  tables:
    dungeon:
      table: 'minecraft:chests/simple_dungeon'
      weight: 70
    vault:
      table: 'my_pack:chests/vault'
      weight: 30
  rolls: 2
  luck: 1.0
  luck-from-rarity: true
```

| Field | Values |
| --- | --- |
| `tables` | Required, 1–64 unique registered namespaced IDs. Mapping entries need `table` and integer `weight` in `1–10000`. |
| `rolls` | 1–9, default 1. Generate a full chosen table per independent weighted draw without chest bonuses or quantity. |
| `luck` | Finite decimal default `0.0` for `LootContext`. |
| `luck-from-rarity` | Default `false`. If true, add `rarityPercent / 100.0`; +100% adds one luck. The target table controls its effect. |

Load data packs before `/dungeon reload`. Missing or duplicate IDs cause reload errors. Items are marked as run loot and generated separately for each player in personal chests.

## Chest interaction

| Field under `chest` | Default | Behavior |
| --- | --- | --- |
| `per-player` | `false` | Individual seeded 27-slot virtual inventories and label state; leave the physical container unchanged. |
| `break-to-loot` | `false` | Non-personal chests only; left-click an unopened chest to resolve loot, objective items, traps, actions, and progress. |
| `auto-pickup` | `false` | Send break loot to inventory first and drop overflow at the chest. |
| `remove-when-empty` | `false` | Non-personal chests only; remove a physical opened chest when closed empty, with smoke and splinter effects. |
| `label` | `null` | Unopened POI label and personal inventory title; falls back to profile `hud.chest`. |
| `open-actions` | `null` | [Actions](../../format/action-format.md) on first open or break. |
| `bonus-proc.chance` | `0.0` | `0.0–1.0`. |
| `bonus-proc.extra-rolls` | Required with proc | `1–9` additional rolls. |
| `bonus-proc.actions` | `null` | Actions on a successful proc. |

## Traps

The base `trap.chance` is `0.0–1.0`. Add all [chest trap affix](../affixes/affix-effects.md#chest-traps-chest_trap) chances; any `disable: true` disables all traps. On a trigger, prefer the weighted `trap.powers`, then `trap.power`, then the affix's fallback `power`. The selected Power needs `on-chest-trap`.
