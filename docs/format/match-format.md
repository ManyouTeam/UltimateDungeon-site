# Matching items and entities

Use match rules to restrict carried equipment, check a Power's triggering item or target, or narrow an ability's nearby targets.

| Use case | Where to configure it |
| --- | --- |
| Restrict carried equipment | Profile `entry.carry.rules.<ruleId>.match-item` with `limited_gear` inventory mode. |
| Check the triggering item or an equipment slot | Power `conditions.<conditionId>` with `type: match_item`; write the rule under `match`. |
| Check the source or target entity | Power condition `type: match_entity` with rules under `match`. |
| Filter nearby living targets | `nearby_entities.match-entity`. |

### Charge points per enchanted sword

This profile accepts enchanted diamond and netherite swords at two points per item. The first matching scoring rule wins. See [Inventory modes and carry limits](../dungeons/profiles/entry-and-economy.md).

```yaml
entry:
  inventory-mode: limited_gear
  carry:
    max-points: 10
    rules:
      enchanted-swords:
        points: 2
        match-item:
          material:
            - diamond_sword
            - netherite_sword
          has-enchants:
            - '*'
```

### Check the player's main hand

Require an iron sword whose name contains "Ancient". When `item` is omitted, `CONTEXT` checks the trigger item first and then the chosen holder's main hand. The default holder is `TARGET`. See [Power conditions and selectors](../dungeons/powers/conditions-and-modifiers.md).

```yaml
conditions:
  ancient-sword:
    type: match_item
    item: MAIN_HAND
    item-holder: PLAYER
    match:
      material:
        - iron_sword
      contains-name:
        - 'Ancient'
```

### Check one entity

Require a zombie or husk. `target` defaults to `TARGET`.

```yaml
conditions:
  undead-target:
    type: match_entity
    target: TARGET
    match:
      entity-types:
        - ZOMBIE
        - HUSK
```

### Apply an effect to nearby undead

Give Slowness for three seconds to zombies and husks within six blocks that currently have at least five hearts. See [Power abilities](../dungeons/powers/abilities.md).

```yaml
abilities:
  slow-undead:
    type: nearby_entities
    radius: 6
    match-entity:
      entity-types:
        - ZOMBIE
        - HUSK
      entity-health: 10
    abilities:
      slow:
        type: potion_effect
        target: TARGET
        potion: slowness
        duration: 60
```

## Combine rules

Rules at the same level are ANDed. For example, `material: [iron_sword, diamond_sword]` with `has-name: true` matches custom-named swords of either type. An empty mapping `{}` matches any candidate item or living entity.

| Form | Passes when |
| --- | --- |
| Fields directly in `any` | At least one field matches. |
| `"1"`, `"2"`, etc. inside `any` | At least one numbered group matches every field in that group. Begin numbering at `"1"`. |
| Fields inside `not` | Every field fails to match. |
| `none: true` | Never. |

Match zombies or skeletons with ranged weapons, excluding entities whose names contain "Training":

```yaml
any:
  "1":
    entity-types:
      - ZOMBIE
  "2":
    entity-types:
      - SKELETON
    ranged: true
not:
  entity-contains-name:
    - 'Training'
```

## Item rules

| Field | Value |
| --- | --- |
| `material` | List of case-insensitive vanilla short IDs, e.g. `[iron_sword, diamond_sword]`. |
| `material-tag` | List of Minecraft item or block tags, e.g. `['minecraft:swords']`. Any match passes. |
| `items` | Identification IDs. Use lowercase materials for vanilla or the short ID returned by an item plugin. `use-tier-identify: true` prioritizes quality or tier IDs where supported. |
| `has-name`, `has-lore` | `true` requires the custom name or lore; `false` requires its absence. |
| `contains-name`, `contains-lore` | Case-sensitive substrings such as `['Ancient', 'Relic']` after colors are stripped. Lore is checked line by line. |
| `has-enchants`, `has-stored-enchants` | List such as `[sharpness, mending]`; any match passes. `['*']` matches any enchantment. The second field checks enchantments stored on books. |
| `contains-enchants` | `sharpness: 2` means above level 2. A list containing 2 and 4 matches exactly those levels. When several enchantments are configured, use the first recognizable one. Books are checked against stored levels. |
| `contains-enchants-amount` | `2` means at least two different enchantments. `[2, 4]` means exactly two or four. Books count stored enchantments. |
| `enchantable` | Passes if any listed enchantment can be applied. |
| `rarity` | Item metadata rarity such as `RARE`. `NONE` matches items without explicit rarity metadata. |
| `has-apply`, `contains-apply` | `has-apply` takes a boolean for MythicChanger's applied marker. `contains-apply` takes a list of registered applied item IDs. |

### Compare ItemFormat fields

`item-format` compares exported fields one by one and always ignores `amount`. Normally it checks only configured fields. `item-format-settings.require-same-key` also requires identical keys. `ignore-key` takes field paths; ignoring a section also ignores its children. See [ItemFormat](itemformat-tm/README.md).

```yaml
item-format:
  material: IRON_SWORD
item-format-settings:
  require-same-key: false
  ignore-key:
    - damage
```

### Match NBT

Requires NBTAPI. Each rule field takes a list; any matching entry passes. Separate paths, operators, and values with `;;`.

| Field | Example | Meaning |
| --- | --- | --- |
| `contains-nbt` | `'dungeon;;quality'` | A `quality` key exists under `dungeon`. |
| `nbt-string` | `'dungeon;;quality;;rare'` | The value is the string `rare`. |
| `nbt-byte` | `'dungeon;;bound;;==;;1'` | The byte equals 1. |
| `nbt-int` | `'dungeon;;tier;;>=;;3'` | The integer is at least 3. |
| `nbt-double` | `'dungeon;;multiplier;;>;;1.5'` | The double is greater than 1.5. |

Numeric rules accept `==`, `>`, `>=`, `<`, and `<=`.

### Act on a failed match

Put `not-match-actions` alongside item match fields such as `material`. The actions may run once for each failed candidate. An enabled MythicChanger supplies its action handler; otherwise UltimateDungeon uses its shared actions.

```yaml
has-enchants:
  - '*'
not-match-actions:
  hint:
    type: message
    message: 'This item needs at least one enchantment.'
```

## Entity rules

| Field | Value |
| --- | --- |
| `entity-types` | Case-insensitive Bukkit type IDs such as `[ZOMBIE, HUSK]`. |
| `entity-contains-name` | Case-sensitive name substrings after stripping colors. |
| `entity-health` | Inclusive minimum current HP; `10` equals five hearts. |
| `entity-tag` | Type tags such as `['minecraft:undead']`. Use `monster: true` for Bukkit's monster category alone. |
| `monster`, `animal` | Booleans for Bukkit monster and animal categories. |
| `ranged` | Boolean for a bow, crossbow, or trident in the main hand. On Paper the entity must also implement the ranged attack interface. |
| `mythicmobs` | Case-insensitive internal MythicMobs IDs. Requires MythicMobs. |
| `entity-powers` | EnchantedMobs Power IDs; any match by default. Use `mode: all` and both `fire` and `freeze` in `powers` to require both. |
| `entity-powers-amount` | Number of powers: exact `2`, list `[2, 4]`, range `"2~4"`, or comparison `">=2"`. |

### Match entity persistent data

Under `entity-pdc`, use namespaced keys. One key-value match suffices. String matching is case-insensitive and searches substrings; `*` works as a wildcard. Numbers support exact matches, inclusive ranges, and comparisons. For bytes, `true` tests nonzero and `false` tests zero.

```yaml
entity-pdc:
  'myplugin:role': 'crypt_*'
  'myplugin:rank': '>=3'
  'myplugin:elite': true
```
