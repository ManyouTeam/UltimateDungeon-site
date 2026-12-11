# 💰 Loot, qualities, and keys

`chest_tiers/<presetId>.yml` defines shared tiers, interactions, bonus procs, and traps. `loot/<tableId>.yml` defines loot entries, rolls, `include`, and `vanilla-loot`. `loot_qualities/<profileId>.yml` sets gear tiers, durability, enchantments, attributes, and MythicChanger changes. `key-id` and `dungeon-only` support lock checks and exit cleanup.

A table can supply chests, veins, completion rewards, `room_trade`, `give_run_loot`, and `room_control: REWARD`. Chest POIs accept vanilla `Container` blocks (including barrels, trapped chests, and shulker boxes) with a `CHEST` slot contract.

## Example

```yaml
id: mossdeep_reliquary
preset: mossdeep_reliquary_chest
rolls: 3
include:
  - mossdeep_provisions
entries:
  torch_pack:
    guaranteed: true
    amount: '4~8'
    item:
      material: TORCH
  gold_ingot:
    weight: 6
    amount: '3~7'
    item:
      material: GOLD_INGOT
  crypt_helmet:
    weight: 2
    unique: true
    min-difficulty: 2
    min-depth: 1
    item:
      material: DIAMOND_HELMET
      name: '&5Salt Crypt Watcher's Helm'
      enchants:
        protection: 3
        respiration: 2
    dynamic:
      enchants:
        pool:
          aqua_affinity:
            weight: 2
            level: 1
          unbreaking:
            weight: 3
            level: '1~2'
      attributes:
        count: 1
        decimals: 2
        pool:
          armor:
            weight: 4
            type: ARMOR
            slot: HEAD
            operation: ADD_NUMBER
            amount: '0.4~0.9'
```

## Table fields

| Field | Default or range | Description |
| --- | --- | --- |
| `id` | Required string; `[a-z0-9_:-]{1,64}` | Unique table ID |
| `preset` | None | Inherit `tier`, `chest`, and `trap` from `chest_tiers/<id>.yml` and override allowed fields. |
| `rolls` | `1` without `include`, `0` otherwise; `0–9` | Base random rolls |
| `tier.id` | `common` | Tier ID matching `[a-z0-9_-]+`. |
| `tier.bonus-rolls` | `0`; `0–9` | Additional tier rolls. |
| `tier.quality-profile` | Required for dynamic entries | ID under `loot_qualities/` |
| `tier.quality-weights` | Profile defaults | Override by tier ID (`0–10000`; `0` disables). Requires a quality profile. |
| `include` | Empty | Recursively draw other tables with cycle protection. At least one of `entries`, `include`, or `vanilla-loot` is required. |
| `vanilla-loot` | None | [Vanilla and data pack loot](chest-tiers-and-traps.md#vanilla-and-data-pack-loot-vanilla-loot). |
| `chest` | Options off | Personal containers, quick looting, removal, labels, actions, and bonus procs. |
| `trap.chance` | `0.0`; required with `trap` | `0.0–1.0` on opening or breaking. Add the affix chance; a disabling affix stops traps. |
| `trap.power` | `null` | Single trap Power with `on-chest-trap`. |
| `trap.powers` | Empty | Weighted pool; takes precedence over `trap.power`. |

See [chest presets](chest-tiers-and-traps.md), [loot entries and dynamic gear](loot-tables.md), [quality profiles](loot-qualities.md), [keys and carry-out](keys-and-extraction.md), and [completion and room reward menus](reward-menus.md).
