# 📊看懂 YAML / 本 Wiki

本页帮助你快速看懂 YAML 配置的缩进层级，以及如何对照本 Wiki 编写 UltimateDungeon 的配置文件。

## 什么是 YAML？

**YAML**（Yet Another Markup Language）是一种常用于编写配置文件的数据格式，它通过**缩进**（空格）来区分父子层级关系。

{% hint style="warning" %}
YAML 中只能使用**空格**缩进，不能使用 `Tab` 键；同一层级的键必须保持相同的缩进空格数。非空映射和列表按层级展开，每行写一个字段或列表项。
{% endhint %}

## 看懂配置层级

以下面这段地牢档案 `profiles/example.yml` 为例：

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

1️⃣ **第 1 层**（顶层）有 `id`、`schema`、`entry`、`entities` 等根键，它们在最左侧顶格对齐，具体可用键名见[地牢档案配置](../dungeons/profiles/README.md)。

2️⃣ **第 2 层**，`entry` 之下缩进 2 个空格的 `party`、`conditions` 属于 `entry` 的**子键**；`entities` 之下的 `crypt_guard` 表示一个自定义怪物 ID。

3️⃣ **第 3 层**，`entry.conditions` 下的 `allowed_gamemode` 是具体的一条入场条件，其格式遵循[条件格式](condition-format.md)；`entities.crypt_guard` 下的 `type`、`max-health`、`drops` 属于该怪物的配置项，详见[自定义怪物与遭遇](../dungeons/entities-and-encounters/entities.md)。

4️⃣ **第 4 层**，`drops` 下以 `- ` 开头的每一项代表一个掉落物品，内部使用 [ItemFormat™](itemformat-tm/) 编写 `material`、`amount` 等字段。

只要按照“**根键 → 子配置段 → 具体条目**”的缩进层级来对照 Wiki 中各页面的说明，就能准确把选项写到正确的位置。
