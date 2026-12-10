# 📜8 种词缀效果参考

注意：词缀效果的 `type` 统一使用**下划线命名**。多个词缀同时命中同一数值修正时按各自规则叠加。

---

## 1. `attribute`（实体属性修正）

为副本内刷出的所有怪物或入场玩家挂载原版 `AttributeModifier`（玩家离场时会自动清理所有 `ultimatedungeon:run_affix_*` 修饰器）。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `target` | 字符串 | 是 | `mob`（副本怪物）或 `player`（入场玩家） |
| `attribute` | 字符串 | 是 | Bukkit 注册表属性键，**支持省略 `minecraft:` 前缀**（自动默认命名空间为 `minecraft:`，例如 `max_health`、`attack_damage`、`movement_speed`、`scale` 与 `minecraft:max_health` 等效） |
| `operation` | 字符串 | 是 | `add`（固定加减 `ADD_NUMBER`）、`multiply`（按基础值比例增减 `ADD_SCALAR`，如 `0.2` 表示 `+20%`）、`set`（在挂载瞬间按 `value - instance.getValue()` 计算一次差值，并以 `ADD_NUMBER` 修饰器附加，使当时属性等于目标 `value`） |
| `value` | 数值 | 是 | 范围 `-1000.0 ~ 1000.0`（修改 `max_health` 后实体当前生命值会同步刷新为新的上限） |

> **关于 `operation: set` 的挂载时机**：`set` 并非持续锁死属性值，而是在实体挂载修饰器那一刻读取当前 `instance.getValue()` 计算一次性 `ADD_NUMBER` 差值。若后续玩家穿脱装备或获得其他属性修饰器，属性仍会在此基础上正常增减。

```yaml
# 参考 pack/mossdeep/affixes/frenzy.yml（狂乱：高伤脆皮怪）
effects:
  attribute1:
    type: attribute
    target: mob
    attribute: attack_damage
    operation: multiply
    value: 3.0
  attribute2:
    type: attribute
    target: mob
    attribute: movement_speed
    operation: multiply
    value: 0.1
  attribute3:
    type: attribute
    target: mob
    attribute: max_health
    operation: set
    value: 1
```

---

## 2. `mob_count`（遭遇刷怪数量增减）

调整所有启用缩放（`scale-count: true`）的遭遇点每波刷出的怪物数量。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `amount` | 非零整数 | 是 | 范围 `-8 ~ 8`（不可为 `0`）。最终单点每波刷怪数公式为 `clamp(基础count + 难度 - 1 + 词缀extraMobs, 1, 8)` |

```yaml
effects:
  crowded_halls:
    type: mob_count
    amount: 2
```

---

## 3. `chest_rolls`（宝箱抽取次数增减）

增减副本内普通宝箱的随机战利品抽取次数（注意类型名为复数 `chest_rolls`）。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `amount` | 非零整数 | 是 | 范围 `-16 ~ 16`（不可为 `0`），多个词缀累加计入 `extraChestRolls` |

```yaml
effects:
  bountiful_chests:
    type: chest_rolls
    amount: 2
```

---

## 4. `loot_quality`（战利品数量与稀有度百分比）

按百分比调整宝箱随机抽取次数倍率（数量）与高稀有度/低权重条目的偏向程度（稀有度）。两个字段至少须配置其中一个非零值。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `quantity-percent` | 非零整数 | 二选一或同时配置 | 范围 `-100 ~ 100`（如 `25` 表示宝箱抽取次数提高 25%） |
| `rarity-percent` | 非零整数 | 二选一或同时配置 | 范围 `-100 ~ 100`；调整普通条目中非普通原版稀有度物品的权重，动态条目则只调整 `rare: true` 的品质权重 |

```yaml
effects:
  gilded_vault:
    type: loot_quality
    quantity-percent: 20
    rarity-percent: 30
```

---

## 5. `chest_trap`（全局宝箱陷阱修正）

全局增加（或减少/禁用）开启宝箱时触发陷阱的概率，并可为本身未配置陷阱的战利品表提供后备陷阱 Power。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `chance` | 小数 | 条件必填 | `0.0` | 附加陷阱触发概率，范围 `-1.0 ~ 1.0`（未设 `disable: true` 时不可为 `0`），多个词缀的 `chance` 累加后再与战利品表自身的 `trap.chance` 相加 |
| `disable` | 布尔 | 否 | `false` | 设为 `true` 时彻底禁用本局所有宝箱陷阱（任意一个词缀设为 `true` 即生效） |
| `power` | 字符串 | 否 | `null` | 后备陷阱 Power ID（须存在于 `powers/` 中，当宝箱自身未定义陷阱 Power 时触发此 Power）。**多个词缀同时配置 `power` 时，后者会覆盖 `run.trapPower`，不会叠加成权重池** |

```yaml
effects:
  cursed_latches:
    type: chest_trap
    chance: 0.15
    power: vault_affix_poison_trap
```

---

## 6. `durability`（装备耐久损耗倍率）

调整玩家在副本内受到的装备与工具耐久度损耗百分比。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `percent` | 非零整数 | 是 | 范围 `-100 ~ 100`（例如 `50` 表示耐久损耗增加 50%，`-50` 表示耐久损耗降低 50%，`-100` 免除损耗） |

```yaml
effects:
  corrosive_air:
    type: durability
    percent: 40
```

---

## 7. `power`（挂载全局副本 Power）

在本局运行期间额外激活一个来自 `powers/<ID>.yml` 的全局副本 Power（例如攻击附带凋零、周期性冰冻、受伤反击、开箱回血等）。

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `power` | 字符串 | 是 | 已注册的 Power ID（来自 `powers/*.yml`） |

```yaml
effects:
  frostbite_aura:
    type: power
    power: freezing_affix
```

---

## 8. `run_rule`（副本时间、怪物等级与提前撤离规则）

修改本局的倒计时总时长、全局怪物等级或封锁未完成主目标前的提前撤离。三个字段至少须配置一项有效变更。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `seconds` | 非零整数 | 三选一或组合 | `0` | 增减副本初始限时秒数，范围 `-3600 ~ 3600`（正数延长时间，负数缩短时间） |
| `levels` | 非零整数 | 三选一或组合 | `0` | 增减本局怪物等级，范围 `-100 ~ 100` |
| `lock-early-exit` | 布尔 | 三选一或组合 | `false` | 设为 `true` 时封锁提前撤离（`BAIL`），队伍必须先达成主目标才能撤离 |

```yaml
effects:
  sealed_expedition:
    type: run_rule
    seconds: 120
    levels: 2
    lock-early-exit: true
```
