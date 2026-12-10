# 🧪 Testing Paper components

Run these tests on the target Paper version. A parsed configuration or successful plugin build does not establish in-game behavior. Check the item data, visible behavior, and save/rebuild cycle separately.

## Choose an example for your Paper version

Each example is a complete ItemFormat. Save the raw YAML as `plugins/UltimateDungeon/items/pct-all.yml`.

| Server | Example |
| --- | --- |
| Paper 1.21.5 | [1.21.5 component test](examples/paper-1.21.5-components.yml) |
| Paper 1.21.6 | [1.21.6 component test](examples/paper-1.21.6-components.yml) |
| Paper 1.21.11 | [1.21.11 component test](examples/paper-1.21.11-components.yml) |
| Paper 26.1 | [26.1 component test](examples/paper-26.1-components.yml) |
| Paper 26.2 | [26.2 component test](examples/paper-26.2-components.yml) |
| Paper 26.3 | [26.3 component test](examples/paper-26.3-components.yml) |

These examples group many supported components on one item for inspection. They intentionally leave out head profiles, nested bundles, projectiles, remainders, and some tooltip options so you can test those separately. The examples cover plugin-supported configuration, not every Minecraft component or possible value.

Install only the example for your server version, with the filename above. An older server skips unsupported keys in newer examples; that is not a passing test for those components. Reload, then put the item ID (`pct-all`, the filename without `.yml`) in a starter kit or a menu button:

```text
/dungeon reload
```

## Inspect the generated data

Hold the item in your main hand and run:

```text
/data get entity @s SelectedItem.components
```

You need permission to run the vanilla `data` command. Native component names use underscores; plugin YAML generally uses hyphens. For example, `custom-model-data` writes `minecraft:custom_model_data`.

Check actual component values. Some correctly written components have no visible effect on the example's `DIAMOND_SWORD`. Equipping, blocking, and eating also compete for the same use action, and `unbreakable: true` prevents normal durability loss. Test individual behaviors on separate, suitable items with only the component under test and its prerequisites.

## Save and rebuild

In `config.yml`, set:

```yaml
debuild-item-method: COMPONENT
```

Reload, hold the item, and run:

```text
/dungeon generateitemformat
```

This requires `ultimatedungeon.generateitemformat` and writes `plugins/UltimateDungeon/generated-item-format.yml`. Copy it before testing the next item; the command overwrites it each time.

Copy the generated file to `plugins/UltimateDungeon/items/pct-roundtrip.yml` and run:

```text
/dungeon reload
```

Hold the rebuilt item and inspect `SelectedItem.components` again. Compare values, counts, and behavior. YAML key order, explicitly written defaults, and generated player profile UUIDs can differ without changing the intended item.

To save directly to `items`:

```text
/dungeon saveitem pct-roundtrip itemformat
```

Saving requires `ultimatedungeon.saveitem`. The `itemformat` mode respects `debuild-item-method`. The `bukkit` mode uses separate item serialization and does not write components back as ItemFormat.

## What to check

| Test | Expected result |
| --- | --- |
| Custom model data | Every configured float, flag, string, and color appears once and stays in order after saving and rebuilding. |
| Consumable effects | Each numbered entry adds only its configured effect type. Duration, level, particle, and icon flags survive the round trip. |
| Suspicious stew | An `effect ID,duration` entry works without a third field. |
| Blocking | Saved `block-delay-seconds` remains numeric, independently of `block-sound`. |
| Damage resistance, Paper 26.1+ | Tag strings and lists of individual damage IDs each keep their original shape. |
| Attributes, Paper 1.21.6+ | Explicit `RESET`, `HIDDEN`, and `OVERRIDE` modes give the expected tooltips. |
| Weapon components, Paper 1.21.11+ | Check configured attack range, charge, kinetic/piercing weapons, and use-effect data. Test each behavior separately. |
| Animation compatibility, Paper 26.3 | `swing-animation` supplies both native animations. Explicit attack/interact settings override only their own side. |
| Signs, Paper 26.3 | Placed signs retain the configured front/back text, dye color, glow, and wax state. |

For consumable effects, use the complete [apple example](component-format.md#consumables) in survival mode. It should apply Speed I for 200 game ticks and play the level-up sound, without teleporting the player or removing effects unless those types are configured.

## Nested item regressions

Save each example as a separate `items/<ID>.yml`, reference it from dungeon configuration, and run the save/rebuild cycle on each item.

### Bundle contents

Save as `pct-bundle.yml`:

```yaml
material: BUNDLE
amount: 1

component:
  bundle-contents:
    '1':
      material: DIAMOND
      amount: 2
      component:
        name: '<aqua>Diamond inside bundle'
    '2':
      material: EMERALD
      amount: 3
```

Expect two diamonds and three emeralds. The diamonds should keep their custom name. Nested items must neither become stone nor lose their counts.

### Loaded crossbow

Save as `pct-projectile.yml`:

```yaml
material: CROSSBOW
amount: 1

component:
  charged-projectiles:
    '1':
      material: ARROW
      amount: 1
```

Expect one loaded arrow. The crossbow must still be loaded after rebuilding. Test firing separately from inspecting the saved data.

### Item returned after consumption

Save as `pct-remainder.yml`:

```yaml
material: APPLE
amount: 1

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
      name: '<yellow>Bottle returned after use'
```

Eating the apple in survival should return a custom-named glass bottle. A saved and rebuilt unused apple should return the same bottle. The saved `use-reminder` must contain the nested ItemFormat directly, without an extra `item:` wrapper.

## Resource packs and reports

Custom model data, item models, and tooltip styles need matching resource-pack assets to change their appearance. A missing asset does not show that writing the component failed. Use registry IDs that exist on the test server, including IDs supplied by its data packs.

For a report, include the exact Paper build, UltimateDungeon version, original and generated ItemFormat, component data, and any console exception. Say whether the issue occurred during building, use, saving, or rebuilding. Parsing YAML alone does not verify any of the six server versions.
