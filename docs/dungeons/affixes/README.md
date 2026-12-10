# 🌀 Affixes

Define affixes in `affixes/<affixId>.yml`. Each run can draw positive or negative modifiers for the environment, stats, loot, traps, or extraction.

## Enable affixes in a profile

In `profiles/<profileId>.yml`, set `affixes.count` and the weighted `affixes.pool`. Draws are weighted without replacement, so one affix cannot appear twice in a run.

```yaml
affixes:
  count: 2
  pool:
    lucky: 2
    extended: 2
    crowded: 1
    trapped: 1
    locked: 1
```

`count` defaults to `0` and cannot exceed the pool size. `pool` maps IDs to weights from `1–10000`, with at most `32` entries. Players can see the selected names through `{dungeon_affixes}` or `/dungeon status`.

## Affix files

```yaml
id: brutal_expedition
name: '{lang:affix.brutal_expedition}'
effects:
  tough_mobs:
    type: attribute
    target: mob
    attribute: minecraft:max_health
    operation: multiply
    value: 0.25
  more_loot:
    type: loot_quality
    quantity-percent: 20
    rarity-percent: 15
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | String | Yes | Unique ID matching `[a-z0-9_:-]{1,64}`. |
| `name` | String | No | Display name supporting colors and `{lang:...}`; falls back to `id`. |
| `effects` | Mapping | Yes | `1–32` named entries, which may mix effect types. |

See [Eight affix effects](affix-effects.md) for `attribute`, `mob_count`, `chest_rolls`, `loot_quality`, `chest_trap`, `durability`, `power`, and `run_rule`.
