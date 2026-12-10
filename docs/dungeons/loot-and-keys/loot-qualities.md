# ✨ Gear quality profiles

Define dynamic gear tiers in `loot_qualities/<profileId>.yml`. A tier controls durability, the number and levels of enchantments, attribute multipliers, and MythicChanger appearance or lore. Reference it with `tier.quality-profile` in a table or preset. Entries without `dynamic` do not draw a quality.

## Required fields

`id` matches `[a-z0-9_-]{1,64}`. `order` lists 1–32 IDs, lowest first, with every `qualities` key exactly once. Item-level `min-quality` compares this order. `qualities` contains 1–32 definitions using the same ID pattern, with at least one positive default `weight`.

| Field | Default | Values |
| --- | --- | --- |
| `weight` | Required integer | `0–10000`. Zero needs a positive preset or entry override, as with bundled `legendary`. |
| `rare` | `false` | Apply the affix rarity multiplier. |
| `durability` | Unchanged | Ratio or inclusive range `0.0–1.0`, e.g. `'0.75~0.90'`. Used in `quality` mode. |
| `enchant-count` | `0` | Integer or range `0–32` drawn from `dynamic.enchants`. |
| `enchant-level-bonus` | `0` | Integer `-255–255` added per enchantment, clamped by `allow-unsafe`. |
| `attribute-multiplier` | `1.0` | `0.0–100.0`; e.g. `0.65` for `poor` or `1.5` for `legendary`. Multiplies pool values. |
| `change-item-chance` | `1.0` | `0.0–1.0`. An explicit chance requires a pool. |
| `change-item-pool.<id>` | Empty | 1–32 MythicChanger rules with `weight` (`1–10000`) and nonempty `changes`. |

There is no `name-prefix` field. Use MythicChanger `add-name-first` or `add-lore-last` for labels and colored lore. Without MythicChanger other gear generation still runs. Tier-level pools do not accept `min-quality`; that belongs to the entry's `dynamic.change-item-pool`.

## Weight precedence and rarity

Use the first weight specified for each tier: `entries.<id>.quality-weights` → table or preset `tier.quality-weights` → `qualities.<id>.weight`. At least one resolved weight must be positive. Mossdeep supply, exploration, reliquary, and boss chests roll roughly 10%, 25%, 85%, and 95% rare-or-better gear respectively. Only higher-tier presets enable `legendary`, whose default weight is zero.

The [rarity affix](../affixes/affix-effects.md#loot-quantity-and-rarity-loot_quality) gives `rareMultiplier = clamp(100 + rarityPercent, 0, 1000)`. Multiply rare weights by that value and non-rare weights by 100. If only common is non-rare and base weights are `60, 20, 4, 1`, then:

* At `0`, weights are `6000, 2000, 400, 100` (about 29.4% rare or better).
* At `+50`, weights are `6000, 3000, 600, 150` (about 38.5% rare or better).
* At `-100`, rare weights are zero. If no non-rare weight is positive, skip the entry.

## Bundled examples

### Greyward (`pack/greyward/loot_qualities/greyward_equipment.yml`)

```yaml
id: greyward_equipment
order:
  - poor
  - common
  - rare
  - epic
  - legendary
qualities:
  poor:
    weight: 30
    durability: '0.35~0.55'
    attribute-multiplier: 0.65
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.poor}'
  common:
    weight: 55
    durability: '0.55~0.75'
    enchant-count: 1
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.common}'
  rare:
    weight: 12
    rare: true
    durability: '0.75~0.90'
    enchant-count: '1~2'
    attribute-multiplier: 1.15
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.rare}'
  epic:
    weight: 3
    rare: true
    durability: '0.90~1.00'
    enchant-count: 2
    enchant-level-bonus: 1
    attribute-multiplier: 1.35
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.epic}'
  legendary:
    weight: 0
    rare: true
    durability: 1.0
    enchant-count: '2~3'
    enchant-level-bonus: 2
    attribute-multiplier: 1.5
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.legendary}'
```

### Mossdeep (`pack/mossdeep/loot_qualities/mossdeep_equipment.yml`)

```yaml
id: mossdeep_equipment
order:
  - poor
  - common
  - rare
  - epic
  - legendary
qualities:
  poor:
    weight: 30
    durability: '0.35~0.55'
    attribute-multiplier: 0.65
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.poor}'
  common:
    weight: 60
    durability: '0.55~0.75'
    enchant-count: 1
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.common}'
  rare:
    weight: 9
    rare: true
    durability: '0.75~0.90'
    enchant-count: '1~2'
    attribute-multiplier: 1.15
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.rare}'
  epic:
    weight: 1
    rare: true
    durability: '0.90~1.00'
    enchant-count: 2
    enchant-level-bonus: 1
    attribute-multiplier: 1.35
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.epic}'
  legendary:
    weight: 0
    rare: true
    durability: 1.0
    enchant-count: '2~3'
    enchant-level-bonus: 2
    attribute-multiplier: 1.5
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.legendary}'
```
