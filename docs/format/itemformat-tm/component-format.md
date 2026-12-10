# 🧩 Component format

Set Paper data components under `component` in [ItemFormat](README.md). This requires **Paper 1.21.5 or later**. A component introduced in a newer Minecraft version needs the corresponding server version.

Keep `material` and `amount` at the root:

```yaml
material: DIAMOND_SWORD
amount: 1

component:
  name: '<aqua>Component sword'
  lore:
    - '<gray>Built with Paper components'
  glow: true
  damage: 25
  max-damage: 2048
```

Components are applied after the root options and win if both set the same property. `debuild-item-method` affects only how an item is saved to ItemFormat; it does not need to change to build from `component`.

Write numbers and Booleans as unquoted YAML values. Use lowercase namespaced registry IDs, such as `minecraft:sharpness` and `minecraft:attack_damage`. Use enum names such as `EPIC`, `EAT`, and `ADD_NUMBER` as shown.

## Server version support

| Minimum Paper | Components and options |
| --- | --- |
| 1.21.5 | Base components, including food, tools, equipment, consumables, damage resistance, and blocking |
| 1.21.6 | Attribute display modes; `equippable.can-be-sheared` and `equippable.shear-sound` |
| 1.21.11 | Attack range, damage type, kinetic weapon, minimum attack charge, piercing weapon, swing animation, and use effects |
| 26.1 | Damage resistance and blocking also accept individual damage-type lists |
| 26.2 | Sulfur cube contents |
| 26.3 | Attack/interact animations, waxed signs, cushion color, villager food, pottery patterns, mob visibility, and sign text |

An unregistered component has no effect on an older server. Choose the example for your server version; see [Testing Paper components](component-testing.md) for complete items and a checklist. The version in each heading is the minimum supported by the plugin adapter.

## Custom name — 1.21.5+

`component.name` sets the custom display name and supports MiniMessage.

```yaml
component:
  name: <aqua>Paper component name test
```

## Item name — 1.21.5+

`component.item-name` sets the item-name component independently of its custom display name.

```yaml
component:
  item-name: <gold>Paper component item name
```

## Lore — 1.21.5+

`component.lore` sets lore in list order and supports MiniMessage.

```yaml
component:
  lore:
    - <gray>First lore line
    - <green>Second lore line
```

## Custom model data — 1.21.5+

`component.custom-model-data` uses a separate list for each type. `float` entries must be numeric; `flag` values must be Boolean. Values should remain in order and appear once after a save and rebuild.

```yaml
component:
  custom-model-data:
    float:
      - 101.0
      - 202.5
    flag:
      - true
      - false
    string:
      - test-a
      - test-b
    color:
      - '#FF5555'
      - '#55FF55'
```

A resource pack defines how those values alter appearance; setting them does not create a model.

## Maximum stack size — 1.21.5+

`component.max-stack` accepts `1–99`. Use `1` for items with durability.

```yaml
component:
  max-stack: 16
```

## Damage — 1.21.5+

`component.damage` is the nonnegative integer amount of durability used, not durability remaining.

```yaml
component:
  damage: 37
```

## Maximum durability — 1.21.5+

`component.max-damage` is a positive integer. Use with `max-stack: 1`.

```yaml
component:
  max-damage: 2048
```

## Enchantment glint — 1.21.5+

`component.glow` overrides glint: true shows it, false hides it.

```yaml
component:
  glow: true
```

## Unbreakable — 1.21.5+

`component.unbreakable: true` prevents normal wear. Leave off when testing wear and breakage.

```yaml
component:
  unbreakable: true
```

## Rarity — 1.21.5+

`component.rarity` accepts `COMMON`, `UNCOMMON`, `RARE`, and `EPIC`.

```yaml
component:
  rarity: EPIC
```

## Repair cost — 1.21.5+

`component.repair-cost` sets the anvil's prior-work penalty as a nonnegative integer.

```yaml
component:
  repair-cost: 7
```

## Enchantable — 1.21.5+

`component.enchantable` sets enchantability as a nonnegative integer.

```yaml
component:
  enchantable: 20
```

## Break sound — 1.21.5+

`component.break-sound` is a namespaced sound key. Test with a damageable item without `unbreakable: true`.

```yaml
component:
  break-sound: minecraft:block.glass.break
```

## Enchantments — 1.21.5+

`component.enchants` maps enchantment registry IDs to active levels.

```yaml
component:
  enchants:
    sharpness: 5
    unbreaking: 3
```

## Stored enchantments — 1.21.5+

`component.stored-enchants` maps enchantment IDs to stored levels, as used by enchanted books.

```yaml
component:
  stored-enchants:
    sharpness: 4
    mending: 1
```

## Hide tooltip components — 1.21.5+

`component.hide-tooltip` lists vanilla component IDs to hide from the tooltip. This leaves their data and behavior intact.

```yaml
component:
  hide-tooltip:
    - minecraft:enchantments
    - minecraft:attribute_modifiers
```

## Attribute modifiers — 1.21.5+

`component.attributes` uses a namespaced `type` and modifier `name`. `slot` is a slot group such as `mainhand`, `offhand`, `hand`, `head`, `chest`, `legs`, `feet`, `armor`, or `any`. `operation` is `ADD_NUMBER`, `ADD_SCALAR`, or `MULTIPLY_SCALAR_1`.

```yaml
component:
  attributes:
    - type: minecraft:attack_damage
      name: ultimatedungeon:test_damage
      amount: 8.0
      operation: ADD_NUMBER
      slot: mainhand
    - type: minecraft:attack_speed
      name: ultimatedungeon:test_speed
      amount: -1.5
      operation: ADD_NUMBER
      slot: mainhand
```

### Attribute display — 1.21.6+

Each modifier accepts `display-mode: RESET`, `HIDDEN`, or `OVERRIDE`. `DEFAULT` aliases `RESET`; `TEXT` aliases `OVERRIDE`. Without a mode, the 1.21.6+ adapter hides the tooltip modifier. `OVERRIDE` requires `display-text`.

```yaml
component:
  attributes:
    - type: minecraft:attack_damage
      name: ultimatedungeon:custom_damage
      amount: 8.0
      operation: ADD_NUMBER
      slot: mainhand
      display-mode: OVERRIDE
      display-text: '<red>Custom attack bonus'
```

## Food — 1.21.5+

`component.food` sets nutrition, saturation, and whether players can eat at full hunger. Set animation, duration, and effects under `consumable`.

```yaml
component:
  food:
    nutrition: 6
    saturation: 0.6
    can-always-eat: true
```

<a id="consumables"></a>

## Consumables — 1.21.5+

`component.consumable` sets use animation, duration, sound, and effects. To test food with a full hunger bar, set `can-always-eat: true`.

```yaml
material: APPLE
amount: 1
name: '&bTest consumable'
component:
  food:
    nutrition: 2
    can-always-eat: true
  consumable:
    consume-seconds: 1.25
    animation: EAT
    sound: minecraft:entity.generic.eat
    effects:
      '1':
        type: apply-effect
        probability: 1.0
        effects:
          - minecraft:speed,200,0,false,true,false
      '2':
        type: play-sound
        sound: minecraft:entity.player.levelup
```

Each numbered entry in `consumable.effects` defines one `type`:

| Type | Settings |
| --- | --- |
| `apply-effect` | `probability` (`0.0–1.0`) and an `effects` list |
| `play-sound` | Namespaced `sound` key |
| `random-teleport` | `diameter`; also accepts legacy `chance` |
| `clear-effect` | Clears all status effects, no other settings |

Potion strings use `effect ID,duration in ticks,amplifier,ambient,particles,icon`. The amplifier is zero-based; the first three fields are required and omitted Boolean fields default to true. Order matters: put `clear-effect` before `apply-effect` if the new effect should remain.

```yaml
component:
  consumable:
    consume-seconds: 1.0
    animation: EAT
    effects:
      '1':
        type: clear-effect
      '2':
        type: apply-effect
        probability: 1.0
        effects:
          - 'minecraft:speed,200,0,false,true,false'
      '3':
        type: random-teleport
        diameter: 4.0
```

Each entry adds only its own type. Saving a consumable keeps the numbered structure.

## Use cooldown — 1.21.5+

`component.use-cooldown` accepts nonnegative `cooldown-seconds`, including decimals such as `1.5`. Items share the cooldown within a namespaced `cooldown-group`. Test on an item you can use, such as a `food`/`consumable` apple.

```yaml
component:
  use-cooldown:
    cooldown-seconds: 3
    cooldown-group: ultimatedungeon:component_test
```

## Item returned after use — 1.21.5+

Write **`component.use-reminder`** even though the vanilla name is `use_remainder`. Set it to a complete nested ItemFormat directly, without an `item:` wrapper. Material, amount, and nested components survive a save and rebuild.

```yaml
material: APPLE
amount: 1
name: '&bTest use-reminder'
component:
  food:
    nutrition: 1
    can-always-eat: true
  consumable:
    consume-seconds: 1.0
    animation: EAT
    sound: minecraft:entity.generic.eat
  use-reminder:
    material: GLASS_BOTTLE
    amount: 1
    component:
      name: <yellow>Bottle returned after use
```

## Tool — 1.21.5+

`component.tool` takes rules in the form `block ID[,additional block IDs],speed,correct-for-drops`. Block IDs are namespaced; the final field is `true`, `false`, or `null`.

```yaml
component:
  tool:
    damage-per-block: 1
    mining-speed: 4.0
    destroy-blocks-in-creative: true
    rules:
      - minecraft:stone,minecraft:deepslate,12.0,true
      - minecraft:dirt,6.0,false
```

## Equippable — 1.21.5+

`component.equippable`:

```yaml
material: LEATHER_CHESTPLATE
amount: 1
name: '&bTest equippable'
component:
  equippable:
    slot: CHEST
    equip-sound: minecraft:item.armor.equip_leather
    asset-id: minecraft:leather
    allowed-entities:
      - minecraft:player
    dispensable: true
    swappable: true
    damage-on-hurt: true
    equip-on-interact: false
```

### Shearing — 1.21.6+

These optional equippable fields require Paper 1.21.6+:

```yaml
component:
  equippable:
    slot: CHEST
    can-be-sheared: true
    shear-sound: minecraft:entity.sheep.shear
```

## Glider — 1.21.5+

Set `component.glider` to true to enable gliding. Test on a suitable wearable with `equippable.slot: CHEST`.

```yaml
component:
  glider: true
```

## Leather dye — 1.21.5+

`component.leather-color` accepts quoted hex (`'#55AAFF'`), an RGB string (`'85,170,255'`), or an RGB integer string.

```yaml
component:
  leather-color: '#55AAFF'
```

## Armor trim — 1.21.5+

`component.trim` requires namespaced registry IDs for material and pattern, both present on the server.

```yaml
component:
  trim:
    material: minecraft:diamond
    pattern: minecraft:sentry
```

## Damage resistance — 1.21.5+

In `component.damage-resistant`, a string is a damage-type tag without a leading `#`, such as `minecraft:is_fire`.

```yaml
component:
  damage-resistant: minecraft:is_fire
```

### Damage type list — 26.1+

A list contains individual damage type IDs. `minecraft:is_fire` is a tag; `minecraft:in_fire` is an individual type.

```yaml
component:
  damage-resistant:
    - minecraft:in_fire
    - minecraft:on_fire
```

## Attack blocking — 1.21.5+

`component.blocks-attacks` uses numeric `block-delay-seconds` and a separate namespaced `block-sound`. A string `bypassed-by` is a damage type tag without `#`.

```yaml
component:
  blocks-attacks:
    block-delay-seconds: 0.25
    disable-cooldown-scale: 1.0
    block-sound: minecraft:item.shield.block
    bypassed-by: minecraft:bypasses_shield
```

### Bypass damage type list — 26.1+

On Paper 26.1+, `bypassed-by` also accepts a list of individual damage type IDs.

```yaml
component:
  blocks-attacks:
    block-delay-seconds: 0.25
    bypassed-by:
      - minecraft:arrow
      - minecraft:trident
```

## Weapon — 1.21.5+

`component.weapon` controls durability cost per attack and how long the weapon disables an opponent's block.

```yaml
component:
  weapon:
    damage-per-attack: 2
    disable-blocking-seconds: 3.0
```

## Bundle contents — 1.21.5+

Each named or numbered `component.bundle-contents` entry is a complete ItemFormat with `material`, `amount`, and optional `component`. Nested item types, amounts, and component data should survive a save and rebuild.

```yaml
material: BUNDLE
amount: 1
name: '&bTest bundle-contents'
component:
  bundle-contents:
    '1':
      material: DIAMOND
      amount: 2
      component:
        name: <aqua>Diamond inside bundle
    '2':
      material: EMERALD
      amount: 3
```

## Charged projectiles — 1.21.5+

Each named or numbered `component.charged-projectiles` child is a projectile ItemFormat. Do not put a single `material` directly under `charged-projectiles`. The rebuilt crossbow should retain its configured projectiles.

```yaml
material: CROSSBOW
amount: 1
name: '&bTest charged-projectiles'
component:
  charged-projectiles:
    '1':
      material: ARROW
      amount: 1
```

## Banner patterns — 1.21.5+

`component.banner-patterns` uses `pattern registry ID: DYE_COLOR` entries in application order.

```yaml
component:
  banner-patterns:
    - 'minecraft:stripe_bottom: RED'
    - 'minecraft:cross: BLUE'
    - 'minecraft:border: BLACK'
```

## Potion contents — 1.21.5+

`component.potion.base-effect` is a `PotionType` enum. Custom effects use `effect ID,duration in ticks,amplifier,ambient,particles,icon` with a namespaced effect ID and zero-based amplifier.

```yaml
component:
  potion:
    base-effect: SWIFTNESS
    color: '#55FFFF'
    name: component_test
    effects:
      - minecraft:strength,600,1,false,true,true
      - minecraft:regeneration,200,0,false,true,false
```

## Potion duration multiplier — 1.21.5+

`component.potion-duration-scale` multiplies potion effect duration. Test with an item carrying potion contents.

```yaml
component:
  potion-duration-scale: 2.0
```

## Suspicious stew effects — 1.21.5+

Each `component.suspicious-stew-effects` entry needs only `effect ID,duration in ticks`. Extra fields in older entries are read but do not affect the stew.

```yaml
component:
  suspicious-stew-effects:
    - minecraft:night_vision,200
    - minecraft:saturation,20
```

## Fireworks — 1.21.5+

Use `component.firework`. The field is `trail`, not `trial`. Flight `duration` belongs beside the numbered effects and accepts `0–255`.

```yaml
component:
  firework:
    duration: 2
    '1':
      type: STAR
      flicker: true
      trail: true
      colors:
        base:
          - '#FF5555'
          - '#55FF55'
        fade:
          - '#5555FF'
```

## Axolotl variant — 1.21.5+

`component.axolotl-variant` takes an enum such as `BLUE` or `LUCY`. Test on `AXOLOTL_BUCKET`.

```yaml
component:
  axolotl-variant: BLUE
```

## Tropical fish base color — 1.21.5+

`component.tropical-fish-base-color` sets body color. Test on `TROPICAL_FISH_BUCKET`.

```yaml
component:
  tropical-fish-base-color: ORANGE
```

## Tropical fish pattern color — 1.21.5+

`component.tropical-fish-pattern-color` sets pattern color. Test on `TROPICAL_FISH_BUCKET`.

```yaml
component:
  tropical-fish-pattern-color: BLUE
```

## Tropical fish pattern — 1.21.5+

`component.tropical-fish-pattern` takes a pattern enum such as `KOB`.

```yaml
component:
  tropical-fish-pattern: KOB
```

## Head profile — 1.21.5+

In this format `component.skull` (or `skull-meta`) is a Base64 texture property, not a player-name lookup. The client must be able to load that texture. Test on `PLAYER_HEAD`.

```yaml
component:
  skull: eyJ0ZXh0dXJlcyI6eyJTS0lOIjp7InVybCI6Imh0dHA6Ly90ZXh0dXJlcy5taW5lY3JhZnQubmV0L3RleHR1cmUvN2YzZmVkMTZmZDU1MTkwOWZhNWUyOWNkZDY5N2VlMzQ2ZTYzMzkwYjM4M2E0MzAwYTY2MmE4MGI2NGQ5ZWIxNyJ9fX0=
```

## Musical instrument — 1.21.5+

`component.music` is a namespaced registered instrument ID. Test on `GOAT_HORN`.

```yaml
component:
  music: minecraft:ponder_goat_horn
```

## Jukebox playable — 1.21.5+

`component.song` is a namespaced registered song ID. Test by placing the item in a jukebox.

```yaml
component:
  song: minecraft:cat
```

## Ominous bottle amplifier — 1.21.5+

`component.ominous-bottle-amplifier` accepts `0–4`. Test on `OMINOUS_BOTTLE`.

```yaml
component:
  ominous-bottle-amplifier: 2
```

## Item model — 1.21.5+

`component.item-model` is a namespaced key. A custom model needs matching resource-pack assets; the key alone does not create it.

```yaml
component:
  item-model: minecraft:diamond_sword
```

## Tooltip style — 1.21.5+

Use `component.tooltip-style`, not `tootip-style`. A custom style needs matching resource-pack assets.

```yaml
component:
  tooltip-style: minecraft:component_test
```

## Attack range — 1.21.11+

The key is **`component.attack-range-key`**. Reach values are `0–64`, `hitbox-margin` is `0–1`, and `mob-factor` is `0–2`.

```yaml
component:
  attack-range-key:
    min-reach: 0.0
    max-reach: 4.0
    min-creative-reach: 0.0
    max-creative-reach: 5.0
    hitbox-margin: 0.3
    mob-factor: 1.0
```

## Damage type — 1.21.11+

`component.damage-type` sets a single registered type, not a tag.

```yaml
component:
  damage-type: minecraft:player_attack
```

## Kinetic weapon — 1.21.11+

`component.kinetic-weapon` controls contact cooldown, delay, movement, damage multiplier, sounds, and conditions. Conditional durations are in game ticks. Test apart from components that alter the same interaction.

```yaml
component:
  kinetic-weapon:
    contact-cooldown-ticks: 10
    delay-ticks: 2
    forward-movement: 0.3
    damage-multiplier: 1.5
    sound: minecraft:entity.player.attack.sweep
    hit-sound: minecraft:entity.player.attack.knockback
    damage-conditions:
      max-duration-ticks: 20
      min-speed: 0.15
      min-relative-speed: 0.1
    knockback-conditions:
      max-duration-ticks: 30
      min-speed: 0.12
      min-relative-speed: 0.08
    dismount-conditions:
      max-duration-ticks: 15
      min-speed: 0.2
      min-relative-speed: 0.1
```

## Minimum attack charge — 1.21.11+

`component.minimum-attack-charge` accepts `0–1`.

```yaml
component:
  minimum-attack-charge: 0.65
```

## Piercing weapon — 1.21.11+

`component.piercing-weapon` controls knockback, dismounting, and sounds.

```yaml
component:
  piercing-weapon:
    deals-knockback: true
    dismounts: true
    sound: minecraft:entity.player.attack.sweep
    hit-sound: minecraft:entity.player.attack.strong
```

## Swing animation — 1.21.11+

`component.swing-animation` supplies the swing component on Paper 1.21.11–26.2. On 26.3+ it supplies both attack and interact animations, unless an explicit `attack-animation` or `interact-animation` overrides that side.

```yaml
component:
  swing-animation:
    type: NONE
    duration: 7
```

## Use effects — 1.21.11+

`component.use-effects` controls sprinting, interaction vibration, and movement speed while using the item. `speed-multiplier` is `0–1`. Test with a timed item, such as an apple with `food` and `consumable`.

```yaml
component:
  use-effects:
    can-sprint: true
    interact-vibrations: false
    speed-multiplier: 0.4
```

## Sulfur cube contents — 26.2+

`component.sulfur-cube-content` is a complete nested ItemFormat.

```yaml
component:
  sulfur-cube-content:
    material: DIAMOND
    amount: 1
```

## Attack animation — 26.3+

`component.attack-animation` overrides `swing-animation` on attack only.

```yaml
component:
  attack-animation:
    type: NONE
    duration: 9
```

## Interact animation — 26.3+

`component.interact-animation` overrides `swing-animation` on interaction only.

```yaml
component:
  interact-animation:
    type: NONE
    duration: 5
```

## Sign front text — 26.3+

`component.sign-text-front` sets up to four lines, dye, and `glowing`. Test by placing an `OAK_SIGN` item.

```yaml
component:
  sign-text-front:
    lines:
      - Front line 1
      - Front line 2
      - Front line 3
      - Front line 4
    color: RED
    glowing: true
```

## Sign back text — 26.3+

`component.sign-text-back` sets the same fields on the back. Test by placing an `OAK_SIGN` item.

```yaml
component:
  sign-text-back:
    lines:
      - Back line 1
      - Back line 2
      - Back line 3
      - Back line 4
    color: BLUE
    glowing: true
```

## Waxed — 26.3+

Set `component.waxed` to true to wax a sign item. After placing it, check that it cannot be edited.

```yaml
component:
  waxed: true
```

## Cushion color — 26.3+

`component.cushion-color` uses a dye color enum such as `RED`. Check with the appropriate material and interaction.

```yaml
component:
  cushion-color: RED
```

## Villager food — 26.3+

`component.villager-food` sets villager food value. Test the appropriate villager interaction with a suitable material.

```yaml
component:
  villager-food: 4
```

## Provides pottery pattern — 26.3+

`component.provides-pottery-pattern` sets a namespaced decorated-pot pattern ID registered on the server.

```yaml
component:
  provides-pottery-pattern: minecraft:angler
```

## Mob visibility — 26.3+

`component.mob-visibility` applies a visibility multiplier to listed entity types. `visibility` is `0–10` and the entity IDs must exist in the server registry.

```yaml
component:
  mob-visibility:
    entities:
      - minecraft:zombie
      - minecraft:skeleton
    visibility: 0.5
```

## Save and test

Set `debuild-item-method: COMPONENT` in `config.yml` and reload to save supported item properties under `component`. This does not change how Minecraft stores items.

See [Testing Paper components](component-testing.md) for installation, how to grant test items, round-trip verification, and full versioned examples.
