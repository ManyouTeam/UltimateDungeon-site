# 🎁 Loot tables and dynamic gear

Store tables in `loot/<id>.yml`. See [chest presets](chest-tiers-and-traps.md) for `preset`, `tier`, `chest`, `trap`, `include`, and `vanilla-loot`. Up to 64 named items go under `entries`. Configure at least one of `entries`, `include`, or `vanilla-loot`.

| Field | Default or range | Description |
| --- | --- | --- |
| `item` | Required | Non-air [ItemFormat™](../../format/itemformat-tm/README.md); supports ItemBridge and saved items. |
| `weight` | Required for random, `1–10000` | Guaranteed entries use 1. |
| `amount` | `item.amount` or `1` | Integer or range `1–64`, not beyond the material stack limit. |
| `guaranteed` | `false` | Produce once without spending rolls. |
| `unique` | `false` | At most one random draw per opening or settlement. |
| `min-difficulty` and `max-difficulty` | `0` (unlimited); `0–100` | A nonzero max must be at least the minimum. |
| `min-depth` | `0`; `0–64` | Zero-based floor index; single floors and reward draws use zero. |
| `durability` | Full | Fraction or range `0.01–1.0`. Incompatible with `dynamic`. |
| `dynamic` | None | Needs `tier.quality-profile` on table or preset. |
| `quality-weights` | Chest defaults | Only with `dynamic`; tier weights `0–10000`, at least one positive after resolving. |
| `key-id` | `null` | Run-bound [key](keys-and-extraction.md), `[a-z0-9_-]{1,64}`. |
| `dungeon-only` | `false` | Recursively remove on exit. |

## EnchantmentSlots rewards

Use the normal ItemFormat™ fields in a chest, room reward, or completion table:

```yaml
entries:
  expansion_scroll:
    weight: 4
    item:
      hook-plugin: EnchantmentSlots
      hook-item: 'extra-slot;;A'
```

Use `extra-slot`, `deenchant`, or `remove-slot` before `;;`. After it, use the case-sensitive filename without `.yml` from EnchantmentSlots' `extra_slot_items/`, `deenchant_items/`, or `remove_slot_items/` respectively. UltimateDungeon uses the configured item and its EnchantmentSlots metadata. If the requested item cannot be found, the normal ItemFormat™ fallback is stone. Reload UltimateDungeon after changing the EnchantmentSlots item definitions.

## Dynamic item generation

Draw a tier from the [quality profile](loot-qualities.md). Apply durability, enchantments, attributes, quality-level MythicChanger changes, item-level changes, and finally reapply key and dungeon-only PDC markers.

### Durability

`dynamic.durability-mode` defaults to `quality`, using the tier's durability. With `entry`, a `dynamic.durability` fraction or range in `0.0–1.0` is required and only allowed in that mode. Use custom `max_damage` before material max; leave at least one point of durability.

### Enchantments

Choose a `dynamic.enchants.pool` of `1–32` unique namespaced or shorthand enchantment IDs (`minecraft:` implied), each with `weight` `1–10000` and `level` or range `1–255`. Alternatively use case-insensitive EnchantmentReform `rarity`: its enchantments are equally weighted and draw from their own `[startLevel, maxLevel]`. Rarity only accepts `allow-unsafe` alongside it, not `pool`. Reload after editing EnchantmentReform.

The tier sets `enchant-count` and `enchant-level-bonus`. Preserve existing enchantments and write new ones as stored enchantments on `ENCHANTED_BOOK`. Default `allow-unsafe: false` rejects incompatible or conflicting enchantments and clamps to vanilla bounds. `true` bypasses those checks, still skips duplicates, and clamps to `1–255`.

### Attributes

`dynamic.attributes.count` is required (integer or range `0–32`). Optional `decimals` is `0–8` and rounds `HALF_UP` after multiplying by the tier's `attribute-multiplier`. Omit it for no rounding. Modifiers use `ultimatedungeon:loot/<UUID>` and preserve vanilla defaults when the item has no custom modifiers. Draw each attribute type at most once. Define 1–32 named `pool` entries:

| Field | Required value |
| --- | --- |
| `weight` | Integer `1–10000`. |
| `type` | Bukkit attribute registry key. Short names are case-insensitive and imply `minecraft:`, e.g. `ATTACK_DAMAGE`, `attack_speed`, `max_health`, `armor`, `armor_toughness`, `movement_speed`. |
| `slot` | Case-insensitive `any`, `mainhand`, `offhand`, `hand`, `feet`, `legs`, `chest`, `head`, `armor`, or `body`. |
| `operation` | Case-insensitive `ADD_NUMBER`, `ADD_SCALAR` relative to base (`0.05` adds 5%), or `MULTIPLY_SCALAR_1` relative to the final value. |
| `amount` | Decimal or range within `-1000000000–1000000000`, multiplied by the quality multiplier. |

### MythicChanger

Without MythicChanger only the rewrites are skipped. `dynamic.change-item-chance` defaults to `1.0` (`0.0–1.0`). An explicit chance requires a pool of 1–32 rules. Each uses integer `weight` (`1–10000`), optional `min-quality` from the tier order (defaults to lowest), and nonempty `changes` such as `add-lore-last`, `add-name-first`, or `set-custom-model-data`. Filter by quality, then choose one by chance and weight. If the rewrite returns air or an invalid stack, log the error and keep the previous item.

## Complete examples

### Dynamic weapon with attribute and quality overrides

```yaml
id: abyss_armory_chest
preset: mossdeep_reliquary_chest
rolls: 2
entries:
  abyssal_greatsword:
    weight: 3
    unique: true
    min-difficulty: 2
    min-depth: 1
    quality-weights:
      poor: 0
      common: 10
      rare: 45
      epic: 30
      legendary: 15
    item:
      material: DIAMOND_SWORD
      name: '&bAbyssal Greatsword'
      enchants:
        sharpness: 3
    dynamic:
      durability-mode: entry
      durability: '0.65~1.0'
      enchants:
        allow-unsafe: true
        pool:
          sweeping_edge:
            weight: 4
            level: '2~3'
          fire_aspect:
            weight: 2
            level: '1~2'
          smite:
            weight: 3
            level: '3~5'
      attributes:
        count: '1~2'
        decimals: 2
        pool:
          attack_damage:
            weight: 5
            type: ATTACK_DAMAGE
            slot: mainhand
            operation: ADD_NUMBER
            amount: '0.8~1.6'
          attack_speed:
            weight: 3
            type: ATTACK_SPEED
            slot: mainhand
            operation: ADD_SCALAR
            amount: '0.05~0.12'
          knockback_resist:
            weight: 2
            type: KNOCKBACK_RESISTANCE
            slot: mainhand
            operation: ADD_NUMBER
            amount: '0.05~0.15'
      change-item-chance: 0.75
      change-item-pool:
        epic_glow:
          weight: 5
          min-quality: epic
          changes:
            add-lore-last:
              - '&d✦ Abyss-forged: Emits a faint sculk glow'
        legendary_title:
          weight: 2
          min-quality: legendary
          changes:
            add-name-first: '&6[Heirloom] '
            add-lore-last:
              - '&6★ Exceptional: A unique blade quenched by the Abyssal Lord'
```

### EnchantmentReform rarity book

```yaml
entries:
  rare_book:
    weight: 5
    item:
      material: ENCHANTED_BOOK
    dynamic:
      enchants:
        rarity: rare
        allow-unsafe: false
```

### Mossdeep equipment pool (`pack/mossdeep/loot/mossdeep_pool_gear.yml`)

```yaml
id: mossdeep_pool_gear
preset: mossdeep_explore_chest
rolls: 1
entries:
  delver_sword:
    weight: 4
    unique: true
    item:
      material: IRON_SWORD
      name: '{lang:pack-text.mossdeep_pool_gear.delver-sword.name}'
      enchants:
        sharpness: 2
        unbreaking: 1
    dynamic:
      enchants:
        pool:
          sweeping_edge:
            weight: 4
            level: '1~2'
          looting:
            weight: 2
            level: 1
      attributes:
        count: 1
        decimals: 2
        pool:
          attack_damage:
            weight: 4
            type: ATTACK_DAMAGE
            slot: MAINHAND
            operation: ADD_NUMBER
            amount: '0.4~0.9'
          attack_speed:
            weight: 3
            type: ATTACK_SPEED
            slot: MAINHAND
            operation: ADD_NUMBER
            amount: '0.05~0.12'
  tunnel_boots:
    weight: 3
    unique: true
    item:
      material: IRON_BOOTS
      name: '{lang:pack-text.mossdeep_pool_gear.tunnel-boots.name}'
      enchants:
        feather_falling: 2
        depth_strider: 1
    dynamic:
      enchants:
        pool:
          protection:
            weight: 3
            level: '1~2'
          unbreaking:
            weight: 3
            level: '1~2'
      attributes:
        count: 1
        decimals: 2
        pool:
          movement_speed:
            weight: 4
            type: MOVEMENT_SPEED
            slot: FEET
            operation: ADD_SCALAR
            amount: '0.03~0.08'
          armor:
            weight: 3
            type: ARMOR
            slot: FEET
            operation: ADD_NUMBER
            amount: '0.3~0.7'
```
