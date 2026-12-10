# 💾 Saved items and the item manager

## Define an item

Create a **YAML** file under the plugin's `items` directory using [ItemFormat](../format/itemformat-tm/). The filename is the item ID.

After creating or editing the file, run `/dungeon reload`. Paper accepts nested `component` configuration. See [Component format](../format/itemformat-tm/component-format.md) and [Testing Paper components](../format/itemformat-tm/component-testing.md) for version-specific examples.

## Save a held item

Use `/dungeon saveitem <saveItemID> <saveItemMethod>`. The two methods are:

* **Bukkit:** On Spigot, the Bukkit API saves vanilla data and Bukkit persistent data, but not custom NBT from other plugins. On Paper, the Paper API preserves the full item data.
* **ItemFormat:** Converts the item to [ItemFormat](../format/itemformat-tm/) using `debuild-item-method` in `config.yml`. On Paper, `COMPONENT` writes supported properties under `component`. `LEGACY` uses the older output format.

Paper example saved with Bukkit:

```yaml
item: !!binary |-
  H4sIAAAAAAAA/21RzW4TMRCeJd0oWVB/1IIQXILEG/TGpSDxCKhXa2LPbkxsz8qepUlPPAonXoBn6nsw27TaViBZljzz/XmmAZjBy68oeE25eE4Ap3cLeOEdnEWfyGZs5ZPzGDm5GdSWhyQAMG+gsRx7TpSkNHA8gVtmRS7TINnLvSLUNTQFZcg4Fj7/Aqjg2GIyGG5wXwyhVJrj7SQScWeKoN2a4m9pNFw+9QicqdFqtRgj6QuOuoz7BRwJ7QQuvm18WenJhCHsV8lb+qCeHycFSnaDSaLGN13wevMPytk7qhp4819cmT2diVacT90YAhp4PTXsUISjSRhpSrcOAz2me/Vl1emMVuWGs1Pu+3+4kR0F43QrS5i3gVFKPRpd/dR7Ae8mwvdhS2vemT7gHteB4HzqsWzGnTp6th5hDjM4dRixI9NTNuvAdnvY0oWjFocgRvH6OVN6Inf1u22XUOchUHkY+vyeU+Bk0tXgiSo4s5wzWTEtZ+My96WqoT7o/Lm8VDr8BZMVpHJ0AgAA
```

Paper example saved as ItemFormat:

```yaml
material: DIAMOND
amount: 6
name: <blue>A good sword
lore:
  - <gray>This is really nice!
custom-model-data: 1
max-stack: 6
food:
  nutrition: 5
  saturation: 5.0
tool:
  damage-per-block: 5
  mining-speed: 1.3
  rules:
    - STONE, 1.4, true
song: minecraft:otherside
glow: true
enchants:
  mending: 1

```

## Reference a saved item

In [ItemFormat](../format/itemformat-tm/), put the saved item's ID in `material` instead of a vanilla item ID. The plugin reads the saved item rather than creating a fresh item of that material.

```yaml
display-item:
  material: superior_sword # If saved item id is 'superior_sword'
```

Loaded saved items remain in memory so they do not need to be reread from disk. Saving more items increases memory use.
