# ✨战利品品质档案

战利品品质档案存放在 `loot_qualities/<品质档案ID>.yml` 中，用于定义动态装备（配置了 `dynamic` 的战利品条目）在抽取时可能落入的品质档位，以及各档位对应的耐久区间、附魔条数、附魔等级偏移、属性倍率与 MythicChanger 外观/Lore 改写规则。

战利品表或宝箱预设通过 `tier.quality-profile: <品质档案ID>` 绑定一份品质档案；材料与普通消耗品不配置 `dynamic`，因此不会抽取品质。

---

## 顶层字段

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 品质档案唯一 ID（匹配 `[a-z0-9_-]{1,64}`） |
| `order` | 字符串列表 | 是 | 长度 `1 ~ 32`；必须**按从低到高的品质顺位**列出 `qualities` 中的每一个品质 ID，且与 `qualities` 的键集合严格一一对应（不能漏写、不能多写、不能重复）。此顺位用于 `dynamic.change-item-pool.<规则>.min-quality` 的门槛判定 |
| `qualities` | 映射节 | 是 | 包含 `1 ~ 32` 个品质档位定义（键名匹配 `[a-z0-9_-]{1,64}`），其中**至少有 1 个档位的默认 `weight > 0`** |

---

## 品质档位字段（`qualities.<品质ID>`）

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `weight` | 整数 | 是 | 无 | 该品质档的默认抽取权重，范围 `0 ~ 10000`；设为 `0` 表示默认不产出（仅当宝箱预设或条目通过 `quality-weights` 覆写为正数时才会产出，例如默认包中的 `legendary` 档） |
| `rare` | 布尔 | 否 | `false` | 标记该品质是否属于“稀有及以上档位”。设为 `true` 时会受到副本词缀 `loot_quality.rarity-percent` 的加权放大或削弱 |
| `durability` | 小数或 `'min~max'` | 否 | 不修改耐久 | 剩余耐久比例或随机区间，范围 `0.0 ~ 1.0`（如 `'0.75~0.90'`）。当条目的 `dynamic.durability-mode` 为默认的 `quality` 时生效 |
| `enchant-count` | 整数或 `'min~max'` | 否 | `0` | 从 `dynamic.enchants` 中抽取的附魔条数或区间，范围 `0 ~ 32` |
| `enchant-level-bonus` | 整数 | 否 | `0` | 附加到每条动态附魔基础等级上的偏移量，范围 `-255 ~ 255`（最终等级会按 `allow-unsafe` 规则钳制） |
| `attribute-multiplier` | 小数 | 否 | `1.0` | 乘算到 `dynamic.attributes.pool` 随机数值上的倍率，范围 `0.0 ~ 100.0`（例如 `poor` 档 `0.65`、`legendary` 档 `1.5`） |
| `change-item-chance` | 小数 | 否 | `1.0` | 触发本品质档 `change-item-pool` 的概率，范围 `0.0 ~ 1.0`；**配置此字段时必须同时配置 `change-item-pool`** |
| `change-item-pool.<规则ID>` | 映射节 | 否 | 空 | `1 ~ 32` 条 MythicChanger 改写规则，每条包含 `weight`（整数 `1 ~ 10000`）与非空的 `changes` 配置节 |

> **关于品质名称前缀与彩色 Lore**：`qualities.<品质ID>` 本身不包含单独的 `name-prefix` 字段；所有品质视觉标记（例如在 Lore 末尾追加彩色品质标签，或在物品名前追加 `[传说]` 前缀）均通过 **MythicChanger** 的 `change-item-pool.<规则ID>.changes` 实现（如 `add-lore-last`、`add-name-first`）。未安装 MythicChanger 时，耐久、附魔与属性仍会按品质正常生成。另外，品质档内部的 `change-item-pool` 已归属固定品质，不支持填写 `min-quality`（`min-quality` 仅用于条目的 `dynamic.change-item-pool`）。

---

## 权重覆盖优先级与稀有度词缀加成

### 1. 三级权重解析优先级

抽取动态装备品质时，每个品质档位的基础权重按以下优先级从高到低解析（高优先级覆盖低优先级，未声明的档位自动回退到上一级）：

```text
entries.<条目ID>.quality-weights  >  tier.quality-weights（战利品表或 chest_tiers 预设）  >  qualities.<品质ID>.weight（品质档案默认）
```

最终解析出的所有档位权重中，**至少必须有一个档位 `> 0`**，否则配置加载时会直接报错。

内置内容包正是利用 `chest_tiers/` 中的 `tier.quality-weights` 为不同定位的宝箱拉开品质梯度——例如在 `mossdeep` 中，补给箱的稀有及以上品质合计约 `10%`、探索秘藏箱约 `25%`、圣物匣约 `85%`、首领箱约 `95%`；且 `legendary` 在品质档案默认权重为 `0`，只在高阶宝箱预设中开放。

### 2. 词缀 `loot_quality.rarity-percent` 如何偏向高品质

当本局激活了 [`loot_quality`](../affixes/affix-effects.md#4-loot_quality战利品数量与稀有度百分比) 词缀并累计了 `rarityPercent` 时，系统会按以下公式重新计算各品质档的实际抽取权重：

```text
rareMultiplier = clamp(100 + rarityPercent, 0, 1000)

若该品质 rare: true  ──▶ 实际权重 = 基础权重 * rareMultiplier
若该品质 rare: false ──▶ 实际权重 = 基础权重 * 100
```

**举例说明**：假设当前宝箱的品质权重为 `common(rare: false) = 60`、`rare(rare: true) = 20`、`epic(rare: true) = 4`、`legendary(rare: true) = 1`：
* `rarityPercent = 0` 时：`common: 6000`、`rare: 2000`、`epic: 400`、`legendary: 100`（稀有及以上占比约 `29.4%`）。
* `rarityPercent = +50` 时：`rareMultiplier = 150`，变为 `common: 6000`、`rare: 3000`、`epic: 600`、`legendary: 150`（稀有及以上占比提升至约 `38.5%`）。
* `rarityPercent = -100` 时：`rareMultiplier = 0`，所有 `rare: true` 的档位实际权重归零，只可能抽到非稀有档位；若某条目在当前权重下**没有任何 `rare: false` 且 `weight > 0` 的档位**，系统会直接跳过该条目，不产出物品。

---

## 内置内容包完整示例

### 示例一：`pack/greyward/loot_qualities/greyward_equipment.yml`

```yaml
id: greyward_equipment
order:
  - poor
  - common
  - rare
  - epic
  - legendary
qualities:
  poor:
    weight: 30
    durability: '0.35~0.55'
    attribute-multiplier: 0.65
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.poor}'
  common:
    weight: 55
    durability: '0.55~0.75'
    enchant-count: 1
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.common}'
  rare:
    weight: 12
    rare: true
    durability: '0.75~0.90'
    enchant-count: '1~2'
    attribute-multiplier: 1.15
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.rare}'
  epic:
    weight: 3
    rare: true
    durability: '0.90~1.00'
    enchant-count: 2
    enchant-level-bonus: 1
    attribute-multiplier: 1.35
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.epic}'
  legendary:
    weight: 0
    rare: true
    durability: 1.0
    enchant-count: '2~3'
    enchant-level-bonus: 2
    attribute-multiplier: 1.5
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.legendary}'
```

### 示例二：`pack/mossdeep/loot_qualities/mossdeep_equipment.yml`

```yaml
id: mossdeep_equipment
order:
  - poor
  - common
  - rare
  - epic
  - legendary
qualities:
  poor:
    weight: 30
    durability: '0.35~0.55'
    attribute-multiplier: 0.65
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.poor}'
  common:
    weight: 60
    durability: '0.55~0.75'
    enchant-count: 1
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.common}'
  rare:
    weight: 9
    rare: true
    durability: '0.75~0.90'
    enchant-count: '1~2'
    attribute-multiplier: 1.15
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.rare}'
  epic:
    weight: 1
    rare: true
    durability: '0.90~1.00'
    enchant-count: 2
    enchant-level-bonus: 1
    attribute-multiplier: 1.35
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.epic}'
  legendary:
    weight: 0
    rare: true
    durability: 1.0
    enchant-count: '2~3'
    enchant-level-bonus: 2
    attribute-multiplier: 1.5
    change-item-pool:
      quality_lore:
        weight: 1
        changes:
          add-lore-last:
            - '{lang:pack-text.greyward_equipment.legendary}'
```
