# 📊 Reading YAML and this wiki

Use indentation to put UltimateDungeon settings at the level described in this reference.

## YAML basics

**YAML** (Yet Another Markup Language) is a data format commonly used for configuration. It uses **spaces** to express parent-child relationships.

{% hint style="warning" %}
Use spaces, never tabs, for indentation. Keys at the same level must be indented by the same number of spaces. Expand nonempty mappings and lists at their proper level, with one key or list item per line.
{% endhint %}

## Read a profile example

Consider `profiles/example.yml`:

```yaml
id: example
schema: 1
entry:
  party:
    min: 1
    max: 4
  conditions:
    allowed_gamemode:
      type: game_mode
      modes:
        - survival
        - adventure
entities:
  crypt_guard:
    type: zombie
    max-health: 60
    drops:
      - material: IRON_INGOT
        amount: 2
```

1. Root keys such as `id`, `schema`, `entry`, and `entities` sit at the left margin. See [Dungeon profiles](../dungeons/profiles/README.md) for supported keys.
2. Indent two spaces under `entry` for its children `party` and `conditions`. Under `entities`, `crypt_guard` is the ID of a custom mob.
3. Under `entry.conditions`, `allowed_gamemode` is an individual [entry condition](condition-format.md). Under `entities.crypt_guard`, `type`, `max-health`, and `drops` describe that [custom mob](../dungeons/entities-and-encounters/entities.md).
4. Every item that starts with `- ` under `drops` is a loot item. Its fields, such as `material` and `amount`, follow [ItemFormat™](itemformat-tm/).

Follow the path from the root key through its child sections to the setting you want to edit.
