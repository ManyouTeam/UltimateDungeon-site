# 💰战利品、品质与钥匙

UltimateDungeon 的战利品体系由四层配置协同工作，所有内容均按模块拆分存放在内容包目录下：

```text
chest_tiers/<预设ID>.yml          ──▶ 宝箱分级、交互开关、暴击追加与陷阱池预设
        │ (preset 引用与局部覆盖)
        ▼
loot/<战利品表ID>.yml             ──▶ 战利品条目、抽取次数、子表组合(include)与原版表(vanilla-loot)
        │ (tier.quality-profile 引用)
        ▼
loot_qualities/<品质档案ID>.yml   ──▶ 动态装备品质档位、耐久/附魔/属性倍率与 MythicChanger 改写池
        │ (key-id / dungeon-only 标记)
        ▼
钥匙机关 & 撤离带出结算            ──▶ 门锁 PDC 校验、离场自动剥离、失败保留与通关结算
```

战利品表不仅可用于房间宝箱容器（支持原版箱子、木桶、陷阱箱、潜影盒等所有 `Container` 方块，须在房间模板中使用 `CHEST` 契约槽位），还可用于矿脉采集（`vein` POI）、通关结算奖励（`loot.completion`）、房间商店（`room_trade`）以及 Power 奖励（`give_run_loot` / `room_control: REWARD`）。

---

## 完整战利品表配置示例

```yaml
id: mossdeep_reliquary
preset: mossdeep_reliquary_chest
rolls: 3
include:
  - mossdeep_provisions
entries:
  torch_pack:
    guaranteed: true
    amount: '4~8'
    item:
      material: TORCH
  gold_ingot:
    weight: 6
    amount: '3~7'
    item:
      material: GOLD_INGOT
  crypt_helmet:
    weight: 2
    unique: true
    min-difficulty: 2
    min-depth: 1
    item:
      material: DIAMOND_HELMET
      name: '&5盐墓守望者头盔'
      enchants:
        protection: 3
        respiration: 2
    dynamic:
      enchants:
        pool:
          aqua_affinity:
            weight: 2
            level: 1
          unbreaking:
            weight: 3
            level: '1~2'
      attributes:
        count: 1
        decimals: 2
        pool:
          armor:
            weight: 4
            type: ARMOR
            slot: HEAD
            operation: ADD_NUMBER
            amount: '0.4~0.9'
```

---

## 顶层、分级、陷阱与子表组合字段速览

| 字段路径 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 无 | 战利品表唯一 ID（匹配 `[a-z0-9_:-]{1,64}`） |
| `preset` | 字符串 | 否 | 无 | 引用 `chest_tiers/<预设ID>.yml` 中的宝箱预设，自动继承其 `tier`、`chest` 与 `trap` 配置；本表显式声明的子字段按规则覆盖预设 |
| `rolls` | 整数 | 否 | 无 `include` 时 `1`，有 `include` 时 `0` | 基础随机抽取次数，范围 `0 ~ 9` |
| `tier.id` | 字符串 | 否 | `common` | 宝箱品质分级标识（匹配 `[a-z0-9_-]+`） |
| `tier.bonus-rolls` | 整数 | 否 | `0` | 该分级自带的额外抽取次数，范围 `0 ~ 9` |
| `tier.quality-profile` | 字符串 | 条目含 `dynamic` 时必填 | 无 | 引用 `loot_qualities/` 下的品质档案 ID |
| `tier.quality-weights` | 权重映射 | 否 | 继承品质档案默认权重 | 按品质 ID 覆盖权重（`0 ~ 10000`，`0` 禁用该档）；须先指定 `tier.quality-profile` |
| `include` | 字符串列表 | 否 | 空 | 递归引用的其他战利品表 ID 列表（内置防循环保护；与 `entries`、`vanilla-loot` 三者至少配置其一） |
| `vanilla-loot` | 配置节 | 否 | 无 | 引用原版或数据包战利品表，详见[宝箱预设、次数与陷阱](chest-tiers-and-traps.md#引用原版或数据包战利品表vanilla-loot) |
| `chest` | 配置节 | 否 | 全部关闭 | 多人独立战利品箱、破箱速掠、空箱消散、悬浮名、开箱动作与暴击追加抽取 |
| `trap.chance` | 小数 | 配置 `trap` 时必填 | `0.0` | 首次开启或破箱时触发陷阱的基础概率，范围 `0.0 ~ 1.0`（与词缀 `chest_trap.chance` 累加；若词缀设置了 `disable: true` 则不触发） |
| `trap.power` | 字符串 | 与 `powers` 二选一 | `null` | 固定触发的单个陷阱 Power ID（须在 `powers/` 中定义 `on-chest-trap` 触发器） |
| `trap.powers` | 权重映射 | 与 `power` 二选一 | 空 | 陷阱权重池（`PowerID: 权重`，每次触发陷阱时按权重随机挑一种机关；与 `trap.power` 同时配置时优先从 `trap.powers` 抽取） |

---

## 本组导航

* [📦宝箱预设、次数与陷阱](chest-tiers-and-traps.md)：`chest_tiers/` 预设继承与覆盖边界、最终抽取次数公式与上限、`vanilla-loot` 原版/数据包表引用与 `chest` 交互行为。
* [🎁战利品表与动态装备](loot-tables.md)：`entries` 完整字段、`dynamic` 动态耐久/附魔/属性/MythicChanger 改写池与 EnchantmentReform 附魔品质抽取。
* [✨战利品品质档案](loot-qualities.md)：`loot_qualities/` 品质档位定义、权重解析优先级、稀有度词缀加权算法与内置包完整示例。
* [🔑钥匙机关与带出规则](keys-and-extraction.md)：`key-id` 副本钥匙、门锁校验、离场剥离以及与地牢档案撤离/带出规则的联动。
* [🎰通关与房间奖励界面（FlipCard / SpinToWin）](reward-menus.md)：`loot.completion-ui` 与 `room_finish.reward-ui` 翻牌/转盘奖励界面的配置、跨服部署与异常恢复。
