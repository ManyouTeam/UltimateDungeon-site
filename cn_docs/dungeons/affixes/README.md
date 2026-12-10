# 🌀词缀系统

词缀（Affixes）保存在 `affixes/<词缀ID>.yml` 中，用于在每次开启副本时按权重随机抽取正负面环境修正、属性倍率、战利品增益、陷阱附加或撤离限制。

---

## 在地牢档案中启用词缀

在 `profiles/<档案ID>.yml` 的 `affixes` 节配置每局抽取数量与候选权重池（采用**不放回加权随机抽取**，同一局不会重复抽到同一个词缀）：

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

* `count`：每局抽取的词缀个数，范围 `0 ~ pool 条目数`（默认 `0`）。
* `pool`：`词缀ID: 权重`（最多 `32` 项，每项权重 `1 ~ 10000`）。
* 玩家可通过内置占位符 `{dungeon_affixes}` 或 `/dungeon status` 查看本局生效的全部词缀名称。

---

## 词缀文件基本结构

每个词缀文件必须声明 `id` 与包含 `1 ~ 32` 个具名效果条目的 `effects` 映射节：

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

| 顶层字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 无 | 词缀唯一 ID（匹配 `[a-z0-9_:-]{1,64}`） |
| `name` | 字符串 | 否 | 回退为 `id` | 显示名称，支持颜色代码与 `{lang:...}` |
| `effects` | 映射节 | 是 | 无 | `1 ~ 32` 个自定义键名的效果条目，同一词缀可组合多种不同类型的效果 |

---

## 本组导航

* [📜8 种词缀效果参考](affix-effects.md)：查看 `attribute`、`mob_count`、`chest_rolls`、`loot_quality`、`chest_trap`、`durability`、`power` 与 `run_rule` 的完整字段和示例。
