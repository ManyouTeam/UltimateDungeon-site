# 📝 ItemFormat™

{% hint style="info" %}
Minecraft versions can change material, enchantment, and potion IDs. For example, in 1.21 the Sweeping Edge ID changed to `sweeping_edge`. Check the IDs before upgrading so loot tables, starter kits, and menus continue to work.
{% endhint %}

Hold an item and run `/dungeon generateitemformat` to write its ItemFormat to `plugins/UltimateDungeon/generated-item-format.yml`.

## Hook items

The built-in providers are listed below. [ItemBridge](../itembridge.md) supports additional plugins.

### Provider (`hook-plugin`)

Valid values: `EcoItems, EcoArmor, MMOItems, ItemsAdder, Oraxen, MythicMobs, eco, NeigeItems, ExecutableItems, Nexo, CraftEngine, EnchantmentSlots`.

```yaml
hook-plugin: MMOItems
```

### Item ID (`hook-item`)

* `EcoItems`, `Oraxen`, `MythicMobs`, and `Nexo`: the item ID.
* `ItemsAdder` and `eco`: `namespace:item-id`. The `eco` namespace is the plugin name, such as `talismans`. For a talisman use its ID. For EcoArmor use `set_<setID>_<slotID>`, `set_<setID>_<slotID>_advanced`, or `shard_<shardID>`. For Reforges use `stone_<reforgeID>`.
* `EcoArmor`: `armor-set-id;;slot`. Slots: `BOOTS`, `CHESTPLATE`, `ELYTRA`, `HELMET`, `LEGGINGS`.
* `MMOItems`: `type-id;;item-id`.

```yaml
hook-item: AXE;;TEST_AXE
```

* `CraftEngine`: `namespace;;item-id`.
* `EnchantmentSlots`: `extra-slot;;<id>`, `deenchant;;<id>`, or `remove-slot;;<id>`, where `<id>` is the case-sensitive filename without `.yml` from `extra_slot_items/`, `deenchant_items/`, or `remove_slot_items/`.

To obtain an unmodified custom item, set only `hook-plugin` and `hook-item`. For an unsupported provider, use its own item command. The vanilla options below can overwrite attributes of the provider's item.

## Material (`material`)

To use a saved item, set `material` to its saved ID, for example `superior_sword`. A blank or invalid value defaults to stone. This field is ignored when `hook-plugin` is set.

```yaml
material: APPLE
```

## Amount (`amount`)

Supports PlaceholderAPI and arithmetic, for example `%player_health% * 5`.

```yaml
amount: 5
```

## Components (Paper 1.21.5+)

`component` uses Paper's DataComponent API. Newer components may require a newer server; see the [component format](component-format.md). Keep `material` and `amount` at the root. Component values are applied after root options.

```yaml
material: DIAMOND_SWORD
amount: 1

component:
  name: '<aqua>Component sword'
  lore:
    - '<gray>Built with Paper components'
  custom-model-data:
    float:
      - 101.0
    flag:
      - true
  glow: true
  damage: 25
  max-damage: 2048
```

Set `debuild-item-method` to `LEGACY` or `COMPONENT` in `config.yml` to control what `/dungeon generateitemformat` and `/dungeon saveitem <ID> itemformat` write. With `COMPONENT` on Paper 1.21.5+, supported attributes are written under `component`. You do not need this setting to build an ItemFormat that already has that section. See [Testing Paper components](component-testing.md) for complete examples by version and round-trip checks.

## Display name (`name` / `display-name`)

Depending on your configuration, use the plugin's legacy color syntax (pre-1.9) or text components with [MiniMessage](https://docs.advntr.dev/minimessage/format.html), which requires Paper. The same text options apply to item names and lore.

```yaml
name: '&fA smart sword'
```

## Item name (1.20.5+)

Unlike the display name, the item name cannot be changed with an anvil.

```yaml
item-name: '&bRare Sword'
```

## Lore (`lore`)

Use `\n` for a line break.

```yaml
lore:
  - '&fLine 1'
  - '&fLine 2'
```

## Max stack size (`max-stack`, 1.20.5+)

```yaml
max-stack: 99
```

## Food (`food`, 1.20.5+)

Effect entries take a potion type ID, duration, level, ambient flag, particle flag, icon flag, and chance. `Ambient`, `Particles`, and `Icon` are Booleans; `Chance` is `0–1`. The optional `convert` ItemFormat is the item returned after eating (1.21+).

```yaml
food:
  eat-seconds: 0.25 # Removed in 1.21.2
  can-always-eat: true
  nutrition: 5
  saturation: 0.5
  convert: # Removed in 1.21.2
    material: BREAD
  effects: # Removed in 1.21.2
    - 'SPEED, 100, 1, true, true, false, 0.5'
```

## Tool (1.21+)

```yaml
tool:
  mining-speed: 1
  damage-per-block: 1
  rules:
    # Blocks, Speed, Drop after mine
    - 'stone, coal_ore, 1, true'
    # Support replace Blocks to Tag.
```

## Jukebox song (`song`, 1.21+)

```yaml
song: CAT
show-song: false
```

## Fire resistance (`fire-resistant`, 1.20.5+)

```yaml
fire-resistant: true
```

## Hide tooltip (`hide-tool-tip`, 1.20.5+)

```yaml
hide-tool-tip: true
```

## Unbreakable (`unbreakable`)

```yaml
unbreakable: true
```

## Rarity (`rarity`, 1.20.5+)

```yaml
rarity: COMMON
```

## Item flags (`flags`)

```yaml
flags:
  - HIDE_ENCHANTS
  - HIDE_ATTRIBUTES
  - HIDE_UNBREAKABLE
  - HIDE_DESTROYS
  - HIDE_PLACED_ON
  - HIDE_ADDITIONAL_TOOLTIP
  - HIDE_DYE
  - HIDE_ARMOR_TRIM
```

<a id="enchants"></a>

## Enchantments

Use `enchantment-id: level`. For enchanted books use `stored-enchants` instead of `enchants`. Custom enchantments work only if the other plugin registers them with the game. Use Minecraft IDs rather than Spigot IDs from 1.20.5 onward.

```yaml
enchants:
  MENDING: 1
```

## Glint (`glow`, 1.20.5+)

```yaml
glow: true
```

## Custom model data (`custom-model-data`)

```yaml
custom-model-data: 15
```

## Attributes (`attributes`)

1.20.5 changed the format. Update modifiers on items generated before that version. Each list entry is a modifier; `type` is the attribute ID. Entries apply in list order and can repeat the same attribute type.

```yaml
attributes:
  - type: MAX_HEALTH
    name: generic.attack_damage
    amount: 12
    operation: ADD_NUMBER # ADD_NUMBER, ADD_SCALAR, MULTIPLY_SCALAR_1
    slot: HAND
```

## Damageable items

### Damage (`damage`)

```yaml
damage: 5
```

### Maximum damage (1.20.5+)

Maximum damage is the item's maximum durability.

```yaml
max-damage: 1500
```

## Enchantment storage

Use this for items that store enchantments without being enchanted themselves, such as [`Material.ENCHANTED_BOOK`](https://hub.spigotmc.org/javadocs/spigot/org/bukkit/Material.html#ENCHANTED_BOOK).

### Stored enchantments (`stored-enchants`)

Use the same syntax as [enchantments](#enchants).

```yaml
stored-enchants:
  MENDING: 1
```

## Banner

### Patterns (`pattern`)

Patterns apply in list order; types can repeat.

```yaml
patterns:
  - 'RHOMBUS: CYAN'
  - 'BORDER: LIGHT_GRAY'
  - 'BORDER: BLACK'
```

## Potion

For potions or items with custom potion effects.

### Base effect (1.20.5+)

```yaml
base-effect: 'WATER'
```

### Base effect (before 1.20.5)

Enter the potion type ID, extended flag, and upgraded flag. `Extended` and `Upgraded` are Booleans.

```yaml
base-effect: 'WATER, true, false'
```

### Custom effects (`effects`)

Entries take the potion type ID, duration, level, ambient flag, particle flag, and icon flag. The last three fields are Booleans.

```yaml
effects:
  - 'SPEED, 100, 1, true, true, false'
```

### Color

Use red, green, and blue values or one integer, for example `0xff0000`.

```yaml
color: '5'
```

## Armor

### Armor trim (`trim`, 1.20+)

The section takes two keys:

```yaml
trim:
  material: IRON
  pattern: TIDE
```

## Leather armor

### Color

Use RGB values or one integer, such as `0xff0000`.

```yaml
color: '0xff0000'
```

## Axolotl bucket (1.17+)

### Color

Valid values: `LUCY, WILD, GOLD, CYAN, BLUE`.

```yaml
color: LUCY
```

## Tropical fish bucket (1.14+)

### Color

Valid values: `WHITE, ORANGE, MAGENTA, LIGHT_BLUE, YELLOW, LIME, PINK, GRAY, LIGHT_GRAY, CYAN, PURPLE, BLUE, BROWN, GREEN, RED, BLACK`.

```yaml
color: WHITE
```

### Pattern color (`pattern-color`)

Uses the same values as `color`.

```yaml
pattern-color: WHITE
```

### Pattern (`pattern`)

Valid values: `KOB, SUNSTREAK, SNOOPER, DASHER, BRINELY, SPOTTY, FLOPPER, STRIPEY, GLITTER, BLOCKFISH, BETTY, CLAYFISH`.

```yaml
pattern: KOB
```

## Player head (`skull`)

Use Base64 (1.19+) or a player name. Player names work on all versions, require online-mode authentication, and can use PlaceholderAPI.

```yaml
skull: eyJ0ZXh0dXJlcyI6eyJTS0lOIjp7InVybCI6Imh0dHA6Ly90ZXh0dXJlcy5taW5lY3JhZnQubmV0L3RleHR1cmUvN2YzZmVkMTZmZDU1MTkwOWZhNWUyOWNkZDY5N2VlMzQ2ZTYzMzkwYjM4M2E0MzAwYTY2MmE4MGI2NGQ5ZWIxNyJ9fX0=
```

## Firework rocket

### Flight duration (`power`)

```yaml
power: 1
```

### Firework effects (`firework`)

The section takes several options. Valid `type` values: `BALL, BALL_LARGE, STAR, BURST, CREEPER`.

```yaml
firework:
  1:
    flicker: true
    trail: true
    colors:
      base:
        - 5
      fade:
        - 666666
    type: BALL
```

## Firework star

### Firework effects (`firework`)

Valid `type` values: `BALL, BALL_LARGE, STAR, BURST, CREEPER`.

```yaml
firework:
  flicker: true
  trail: true
  colors:
    base:
      - 5
    fade:
      - 666666
  type: BALL
```

## Suspicious stew (1.14+)

### Effects

Enter the potion type ID, duration, level, ambient flag, particle flag, and icon flag.

```yaml
effects:
  - 'SPEED, 100, 1, true, true, false'
```

## Bundle (1.17+) or shulker box

### Contents (`contents`)

Use `slot-id: ItemFormat`.

```yaml
contents:
  1:
    material: STONE
  2:
    material: APPLE
    amount: 5
```

## Brushable blocks (1.20+)

### Hidden item (`content`)

This is the loot hidden in the block. To create custom brushable blocks, see [CustomArcheology](https://www.spigotmc.org/resources/customarcheology-become-an-archaeologist-in-the-game-old-chunk-support-1-20.114142/).

```yaml
content:
  material: APPLE
```

## Spawner

Only `spawner` is required to set its mob. The other keys are optional.

```yaml
spawner: ZOMBIE
min-delay: 200
max-delay: 800
max-entities: 6
player-range: 16
spawn-range: 30
```

## Ominous bottle (1.20.5+)

### Effect level (`power`)

```yaml
power: 3
```

## Musical instrument (1.18+)

### Tune (`music`)

```yaml
music: PONDER_GOAT_HORN # Music
```

## Repairable (`repairable`)

```yaml
repair-cost: 15
```

## Enchantable (`enchantable`, 1.21.2+)

```yaml
enchantable: 15
```

## Gliding (`glider`, 1.21.2+)

```yaml
glider: true
```

## Item model (`item-model`, 1.21.2+)

```yaml
item-model: 'mycustom:itemmodel'
```

## Tooltip style (`tooltip-style`, 1.21.2+)

```yaml
tooltip-style: 'mycustom:tooltip'
```

## Use cooldown (`use-cooldown`, 1.21.2+)

```yaml
use-cooldown:
  cooldown-group: 'minecraft:custom_weapon'
  cooldown-seconds: 1.5
```

## Equippable (1.21.2+)

```yaml
equippable:
  entities:
    - 'zombie' # Entity Type ID
    - 'skeletons' # Entity Type Tag
  dispensable: true
  swappable: true
  damage-on-hurt: true
  camera-overlay: misc/pumpkinblur
  sound: ambient.basalt_deltas.mood
  model: mycustomarmor
  slot: head
```

## Damage resistance (`damage-resistant`)

```yaml
damage-resistant: is_fall # Damage Type Tag
```

## Integrations

See [Compatibility](../../info/compatibility.md) for extra ItemFormat options that let MythicChanger, AdvancedEnchantments, and NBTAPI participate in item generation.
