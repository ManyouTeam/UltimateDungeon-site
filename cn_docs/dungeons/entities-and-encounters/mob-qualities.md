# ⭐怪物品质与难度缩放

怪物品质档案保存在 `mob_qualities/<品质档ID>.yml` 中，用于统一控制副本怪物如何随**房间深度**与**副本难度**成长，包括：

* 抽取怪物品质（如 `normal` 普通、`elite` 精英或自定义稀有度）；
* 计算基础生命值与攻击力的深度/难度成长倍率，以及各品质专属属性倍率；
* 计算用于动态装备池（`equipment.<槽位>.pool`）与 EnchantedMobs 自动 Power 抽取的怪物强度（`powerLevel`）；
* 控制击杀经验倍率（`exp-multiplier`）与动态掉落/装备的稀有度加成（`drop-quality-rarity-percent`）。

遭遇表通过 `quality-profile` 引用品质档；未指定时默认使用 `default`。

{% hint style="info" %}
**`id: default` 内置回退机制**：
如果所有已加载的内容包与全局配置目录中均未提供 `id: default` 的品质档案，插件会自动回退加载内置的 `general_configs/mob_qualities/default.yml`，不会报错。若想修改全服默认曲线，只需在配置目录或内容包中放置一个 `id: default` 的 `mob_qualities/default.yml` 即可覆盖。
{% endhint %}

---

## 顶层字段

| 字段 | 类型 | 必填 | 取值范围 / 说明 |
| :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 品质档案唯一 ID（匹配 `[a-z0-9_-]{1,64}`） |
| `scaling` | 映射节 | 是 | 深度与难度成长曲线参数（见下表） |
| `qualities` | 映射节 | 是 | `1 ~ 16` 个怪物品质定义（品质 ID 匹配 `[a-z0-9_-]{1,64}`）。校验要求：在起点（`weight`）与终点（`late-weight`）两端，**各自至少有 1 个品质的权重 `> 0`** |

---

## `scaling` 成长曲线字段

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `quality-depth-span` | 浮点数 | 是 | 无 | `0.1 ~ 32`：品质权重从 `weight` 过渡到 `late-weight` 所需的等效深度跨度 |
| `health-per-depth` | 浮点数 | 是 | 无 | `0.01 ~ 1`：每增加 `1.0` 房间深度，生命值成长倍率增加量 |
| `attack-per-depth` | 浮点数 | 是 | 无 | `0 ~ 1`：每增加 `1.0` 房间深度，攻击力成长倍率增加量 |
| `health-per-difficulty` | 浮点数 | 是 | 无 | `0 ~ 1`：每提升 `1` 档难度（从难度 2 起算），生命值成长倍率增加量 |
| `attack-per-difficulty` | 浮点数 | 是 | 无 | `0 ~ 1`：每提升 `1` 档难度，攻击力成长倍率增加量 |
| `power-per-depth` | 浮点数 | 否 | `8` | `0 ~ 100`：每增加 `1.0` 房间深度，怪物强度（`powerLevel`）增加量 |
| `power-per-difficulty` | 浮点数 | 否 | `2` | `0 ~ 100`：每提升 `1` 档难度，怪物强度（`powerLevel`）增加量 |

---

## `qualities.<品质ID>` 品质条目字段

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `weight` | 整数 | 是 | 无 | `0 ~ 10000`：浅层起点（`progress = 0`）时的抽取权重 |
| `late-weight` | 整数 | 否 | 等于 `weight` | `0 ~ 10000`：深层终点（`progress = 1`）时的抽取权重；省略时权重不随深度变化 |
| `name-prefix` | 字符串 | 否 | `""` | 附加在怪物头顶名称前的品质前缀（支持 `{lang:...}` 与颜色代码）；非空时会自动将实体设为常显名称（`CustomNameVisible = true`） |
| `glowing` | 布尔 | 否 | `false` | 设为 `true` 时给该品质怪物附加原版发光轮廓 |
| `attribute-multipliers.<属性ID>` | 浮点数 | 否 | 空 | `0.1 ~ 4`：乘算到对应 Bukkit `Attribute` 基础值上的倍率（例如 `max_health`、`attack_damage`、`movement_speed`，可省略 `minecraft:`） |
| `exp-multiplier` | 浮点数 | 否 | `1` | `0 ~ 4`：怪物击杀经验倍率 |
| `drop-quality-rarity-percent` | 整数 | 否 | `0` | `0 ~ 900`：传递给动态装备与动态掉落的物品稀有度加成百分比，提高[物品品质档案](../loot-and-keys/loot-qualities.md)中高稀有度品质的抽取权重 |
| `power-level-bonus` | 整数 | 否 | `0` | `0 ~ 100`：该品质额外提供的怪物强度（`powerLevel`）固定加值 |

---

## 深度与缩放计算公式

每只遭遇怪物在生成时，系统都会根据其所在房间、本局难度与确定性种子，按以下步骤计算品质与各项数值：

### 1. 房间深度（`depth`）

系统先计算地牢布局中每间房间到入口房间的最短连通步数 `distance`，并在每个楼层内统计最小步数 `first` 与最大步数 `last`，得出本层相对推进度：

$$\text{floorProgress} = \frac{\text{distance} - \text{first}}{\max(1,\ \text{last} - \text{first})} \in [0,\ 1]$$

* **单层地牢**（档案未配置 `layout.floors`）：

$$\text{depth} = \text{floorProgress} \in [0.0,\ 1.0]$$

* **多层地牢**（档案配置了 `layout.floors`，楼层索引 `floorIndex` 从 `0` 开始）：

$$\text{depth} = \text{floorIndex} + 0.8 \times \text{floorProgress}$$

例如 3 层地牢中，第 1 层深度在 `0.0 ~ 0.8`，第 2 层在 `1.0 ~ 1.8`，第 3 层在 `2.0 ~ 2.8`。

### 2. 品质权重插值（`progress`）

令难度步进 $\text{difficultySteps} = \max(0,\ \text{difficulty} - 1)$，则插值进度为：

$$\text{progress} = \operatorname{clamp}\!\left(\frac{\text{depth} + 0.25 \times \text{difficultySteps}}{\text{quality-depth-span}},\ 0,\ 1\right)$$

* 未被遭遇表 `quality-weights` 覆盖的品质，采用线性插值权重：

$$\text{finalWeight} = \text{weight} + \text{progress} \times (\text{late-weight} - \text{weight})$$

* 若遭遇表通过 `quality-weights` 覆盖了某个品质，则直接使用覆盖值，**不再对该品质执行线性插值**。

### 3. 生命值与攻击力成长

$$\text{healthGrowth} = 1 + \text{depth} \times \text{health-per-depth} + \text{difficultySteps} \times \text{health-per-difficulty}$$

$$\text{attackGrowth} = 1 + \text{depth} \times \text{attack-per-depth} + \text{difficultySteps} \times \text{attack-per-difficulty}$$

应用到实体属性时，成长倍率会与选中品质的 `attribute-multipliers` **相乘**：

* 最终生命倍率 = `healthGrowth × attribute-multipliers.max_health`（未配置则按 `1.0`）；
* 最终攻击倍率 = `attackGrowth × attribute-multipliers.attack_damage`（未配置则按 `1.0`）；
* `attribute-multipliers` 中的其他属性直接乘以实体基础属性值。

### 4. 怪物强度（`powerLevel`）

$$\text{powerLevel} = \left\lfloor \text{depth} \times \text{power-per-depth} + \text{difficultySteps} \times \text{power-per-difficulty} \right\rfloor + \text{power-level-bonus}$$

`powerLevel` 同时驱动两套机制：
1. **动态装备池**：决定 `equipment.<槽位>.pool` 的穿戴概率与 `min-power-level` / `max-power-level` 候选过滤；
2. **EnchantedMobs 自动配技**：当怪物未手写 `power` / `power-level` 时，作为自动抽取 Power 的等级预算。

---

## 实战示例

### 示例 1：默认多层通用档（`general_configs/mob_qualities/default.yml`）

适合类似 `mossdeep` 的多层地牢（深度跨越 `0 ~ 3+`），每层稳步增加 `8` 点强度预算与 `14%` 生命值：

```yaml
id: default
scaling:
  quality-depth-span: 4       # 约 4 个等效深度后达到 late-weight 比例
  health-per-depth: 0.14      # 每深度 +14% 最大生命
  attack-per-depth: 0.08      # 每深度 +8% 攻击力
  health-per-difficulty: 0.07 # 每升 1 档难度 +7% 最大生命
  attack-per-difficulty: 0.04 # 每升 1 档难度 +4% 攻击力
  power-per-depth: 8          # 每深度 +8 点强度预算
  power-per-difficulty: 2     # 每升 1 档难度 +2 点强度预算
qualities:
  normal:
    weight: 90                # 入口附近 90% 为普通怪
    late-weight: 55           # 深层降至 55%
    power-level-bonus: 8      # 普通怪基础强度起步 8
  elite:
    weight: 10                # 入口附近 10% 为精英怪
    late-weight: 45           # 深层升至 45%
    name-prefix: '{lang:mob-quality.elite} '
    glowing: true
    attribute-multipliers:
      max_health: 1.6         # 精英额外 ×1.6 生命
      attack_damage: 1.2      # 精英额外 ×1.2 攻击
    exp-multiplier: 1.25      # 经验 ×1.25
    drop-quality-rarity-percent: 50  # 动态掉落/装备稀有度 +50%
    power-level-bonus: 12     # 精英基础强度起步 12
```

### 示例 2：单层大跨度装备档（`pack/greyward/mob_qualities/greyward_mobs.yml`）

`greyward` 是单层城堡地图（无 `layout.floors`），因此房间深度 `depth` 固定落在 `0.0 ~ 1.0` 之间。为了在单层内平滑拉开链甲 → 铁甲 → 钻石甲的装备池跨度，`greyward_mobs` 将 `power-per-depth` 提高至 `32`，使单层深处精英怪的 `powerLevel` 能自然达到 `44+`：

```yaml
id: greyward_mobs
scaling:
  quality-depth-span: 4
  health-per-depth: 0.14
  attack-per-depth: 0.08
  health-per-difficulty: 0.07
  attack-per-difficulty: 0.04
  power-per-depth: 32         # 单层 depth ∈ [0, 1]，提高系数让单层内完整覆盖高阶装备池
  power-per-difficulty: 2
qualities:
  normal:
    weight: 90
    late-weight: 55
    power-level-bonus: 8
  elite:
    weight: 10
    late-weight: 45
    name-prefix: '{lang:mob-quality.elite} '
    glowing: true
    attribute-multipliers:
      max_health: 1.6
      attack_damage: 1.2
    exp-multiplier: 1.25
    drop-quality-rarity-percent: 50
    power-level-bonus: 12
```
