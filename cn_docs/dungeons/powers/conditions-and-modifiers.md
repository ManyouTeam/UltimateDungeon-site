# ✅选择器、条件与事件修改器

本页完整列出 Power 引擎中的 **实体/位置选择器**、全部 **20 种 Power 条件（`conditions`）** 与 **5 种事件数值修改器（`modifiers`）**。

---

## 实体角色与位置选择器

### 1. 实体角色选择器（`target` / `source` / `owner` / `state-target` / `direction-source` / `item-holder`）

所有涉及实体引用的条件与能力均使用以下 4 个角色选择器（不区分大小写）：

| 选择器 | 含义 |
| --- | --- |
| `PLAYER` | 当前事件关联的副本玩家 |
| `SOURCE` | 事件发起方（例如 `on-encounter-damage` 中的攻击者，或交互/常规事件的触发玩家） |
| `TARGET` | 事件受影响方（例如 `on-encounter-damage` 中的受击玩家，或 `nearby_entities` 当前遍历到的候选实体） |
| `SKILL` | 中间载体实体（例如投射物等技能载体；不存在时回退为空） |

### 2. 物品选择器（用于 `match_item`）

| 选择器 | 含义 |
| --- | --- |
| `CONTEXT` | 优先取事件附带的触发物品（如 `on-item-consume`、`on-item-damage`）；若事件无物品，则回退为持有者的主手 `MAIN_HAND` |
| `TRIGGER_ITEM` / `COUNTED_ITEM` | 仅取事件附带的触发物品；事件无物品时返回空 |
| `MAIN_HAND` / `OFF_HAND` | 持有者的主手 / 副手物品 |
| `HELMET` / `CHESTPLATE` / `LEGGINGS` / `BOOTS` | 持有者对应单个护甲槽位 |
| `ARMOR` | 持有者的全部 4 件护甲槽位 |
| `ALL_EQUIPMENT` | 持有者的主手、副手与 4 件护甲共 6 个装备槽位 |

### 3. 位置选择器（`location`）

支持定位的通用能力（`nearby_entities`、`particle`、`potion_cloud`、`sound`）统一遵循以下解析规则，支持**展开配置块**与**字符串简写**两种写法：

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `location.target`（或字符串 `location`） | 字符串 | `CONTEXT` | `CONTEXT`（优先取事件位置，无事件位置时回退 `PLAYER`）、`PLAYER`、`SOURCE`、`SKILL`、`TARGET`、`LOOK`（沿 `SOURCE` 视线前推 `distance` 格）、`ROOM`（**仅限 `on-flow-*`**，解析为房间 POI 坐标） |
| `location.anchor` | 字符串 | 当前交互点或主锚点 | **仅当 `location.target: ROOM` 且处于 `on-flow-*` 时可用**，指定当前房间模板中的 POI ID |
| `distance`（顶层或 `location.distance`） | 小数 | `1.0` | 仅 `LOOK` 生效，沿视线前推格数（`0 ~ 24`） |
| `offset`（顶层或 `location.offset`） | 映射 `{x, y, z}` | `0, 0, 0` | 坐标偏移量，各轴范围 `-24 ~ 24`；在展开的 `location:` 内也可直接简写为 `offset-x`、`offset-y`、`offset-z` |

```yaml
# 写法 1：展开 location 配置块（支持 offset 映射或 offset-x/y/z 简写）
location:
  target: ROOM
  anchor: altar_core
  offset-y: 1.2

# 写法 2：location 字符串简写 + 顶层 distance / offset
location: LOOK
distance: 2.5
offset:
  x: 0.0
  y: 0.5
  z: 0.0
```

{% hint style="warning" %}
在 `particle` 能力中，顶层的 `offset-x` / `offset-y` / `offset-z`（范围 `0 ~ 8`）表示**粒子扩散范围**，而非位置偏移！如需偏移粒子中心坐标，请使用顶层 `offset: {x, y, z}` 或展开 `location:` 内的 `offset-x/y/z`。
{% endhint %}

---

## 条件通用选项（`conditions`）

无论在触发器根部还是单个能力/修改器内部，`conditions.<条目ID>` 默认按逻辑 **AND（全部满足）** 判断，最多嵌套 **4 层**、每层最多 **16 条**。每条条件均支持以下 4 个通用字段：

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `type` | 字符串 | 必填 | 条件类型 ID（见下文 20 种） |
| `not` | 布尔 | `false` | 设为 `true` 时反转该条条件的真假结果 |
| `meet-message` | 字符串 | `""` | 条件通过时发送给关联玩家的消息 |
| `not-meet-message` | 字符串 | `""` | 条件未通过时发送给关联玩家的消息 |

---

## 全部 20 种 Power 条件参考

### 1. 逻辑与概率条件（3 种）

| `type` | 必填 / 可选字段 | 取值与行为说明 |
| --- | --- | --- |
| `any` | `conditions`（必填子条件节） | 逻辑 OR：子条件中满足任意 1 条即通过 |
| `not` | `conditions`（必填子条件节） | 逻辑 NOT：子条件未全部满足时通过 |
| `random` | `value`（小数 `0 ~ 1`，默认 `0`） | 按指定概率随机通过（如 `0.25` 表示 25% 概率） |

### 2. 生命、状态、距离与实体/物品匹配（6 种）

| `type` | 专用字段、默认值与范围 | 行为说明 |
| --- | --- | --- |
| `health` | `target`（默认 `PLAYER`）、`mode`（`CURRENT` 或 `MAX`，默认 `CURRENT`）、`min` / `max` / `value`（`0 ~ 2048`）、`compare`（`>`/`>=`/`<`/`<=`/`=`/`!=`） | 检查实体当前生命值或最大生命值是否满足区间或比较式 |
| `health_percent` | `target`（默认 `SOURCE`）、`min`（`0 ~ 100`，默认 `0`）、`max`（`0 ~ 100`，默认 `100`）、`min-max-health` / `max-max-health`（`0 ~ 2048`） | 检查实体当前生命百分比，并可同时限制其最大生命上限区间 |
| `has_potion` | `target`（默认 `TARGET`）、`potions`（必填列表）、`require-min-effects`（`1 ~ 32`，默认 `1`） | 检查目标身上是否拥有至少 N 个匹配的药水效果；`potions` 支持具体药水 ID 或类别关键字 `ALL`、`BENEFICIAL`、`HARMFUL`、`NEUTRAL` |
| `distance` | `source`（默认 `SOURCE`）、`target`（默认 `TARGET`）、`min` / `max` / `value`（`0 ~ 2048`）、`compare` | 检查同一世界内两个实体之间的三维直线距离 |
| `match_entity` | `target`（默认 `TARGET`）、`match`（必填映射节） | 按 [实体匹配格式](../../format/match-format.md#实体规则) 校验目标实体 |
| `match_item` | `item`（字符串选择器或 `{selector, holder}` 映射，默认 `CONTEXT`）、`item-holder`（默认 `TARGET`）、`match`（必填映射节） | 按 [物品匹配格式](../../format/match-format.md#物品规则) 校验指定槽位或事件物品 |

### 3. 事件与副本状态条件（11 种）

| `type` | 专用字段、默认值与范围 | 行为说明 |
| --- | --- | --- |
| `damage_cause` | `cause`（单字符串）或 `causes`（列表） | 检查 `on-encounter-damage` 的 Bukkit `DamageCause` 枚举名（如 `ENTITY_ATTACK`、`PROJECTILE`、`FIRE`） |
| `state_value` | `key`（变量名）、`scope`（`POWER`/`RUN`/`PLAYER`/`PERSISTENT`）、`owner`（默认 `SOURCE`）、`state-target`（默认 `TARGET`）、`per-target`（布尔）、`min` / `max` / `value`（`-1000000 ~ 1000000`）、`compare` | 读取由 `state` 能力写入的数值变量并进行比较 |
| `pressure` | `min`（`0 ~ 3`，默认 `0`）、`max`（`0 ~ 3`，默认 `3`，且 `min <= max`）、`visited-rooms`（`0 ~ 10000`，默认 `0`） | 检查当前副本时间压力阶段（按已消耗时间 0 / 1 / 2 / 3 四等分）以及玩家已探索房间数下限 |
| `objective_progress` | `min`（`>= 0`，默认 `0`）、`max`（`>= 0`，默认目标上限）、`ready`（布尔）、`task`（自定义子任务 ID） | 检查副本目标进度区间或是否达标；配置 `task` 时仅检查该自定义子任务 |
| `run_floor` | `floor`（单个楼层 ID）或 `floors`（楼层 ID 列表） | 优先检查事件所在房间所属楼层，无事件房间时检查玩家当前所在楼层 |
| `event_source` | `id`（来源 ID）、`regular`（布尔；两者至少填一项） | `id` 匹配事件来源（宝箱/矿脉战利品表 ID、遭遇 ID、祭坛 POI ID 或房间事件定义 ID）；`regular: true` 可排除保留奖励点与 Power 额外召出的怪物 |
| `item_type` | `materials`（必填材质列表，如 `[POTION, GOLDEN_APPLE]`） | 匹配事件附带物品（如 `on-item-consume`、`on-item-damage`）的 Bukkit 材质，不检查玩家背包其他物品 |
| `encounter_kill` | `encounter`（遭遇 ID）、`mob-type`（命名空间实体类型，如 `minecraft:zombie`；两者至少填一项） | **仅对 `on-mob-kill` 匹配**；两项同时填写时均须满足 |
| `room_tag` | `tag`（必填字符串） | 检查事件所在房间（或玩家当前房间）是否带有指定房间标签 |
| `run_state` | `state`（副本运行状态枚举，如 `RUNNING`）、`status`（由 `room_control: STATUS` 写入的状态文本；两者至少填一项） | 检查副本当前运行状态或自定义状态文本 |
| `room_check` | `checks`（`1 ~ 8` 个检查项，前加 `!` 可取反）与/或 `block`（`{anchor, data}`） | **仅用于 `on-flow-*` 房间流**；同时满足 `block` 与全部 `checks` 时通过（全部 16 个关键字见下表） |

#### `room_check.checks` 全部 16 个检查关键字

| 检查关键字 | 为真条件 |
| --- | --- |
| `stage:<阶段名>` | 当前房间事件阶段等于 `<阶段名>`（`<阶段名>` 须匹配 `[a-z0-9_-]{1,32}`，例如 `stage:armed`、`!stage:complete`） |
| `occupied` | 当前房间内存在至少 1 名在线活跃玩家 |
| `empty-grace` | 房间当前无人，且距离最后一名玩家离开已超过 **4 秒** |
| `active-player` | 触发玩家为当前副本的活跃参与者（`ParticipantState.ACTIVE`） |
| `peaceful` | 当前副本世界难度为和平（`PEACEFUL`） |
| `ready` | 已到达 `room_timer(ready: true)` 设定的准备就绪时间点 |
| `expired` | 已超过 `room_timer(ready: false)` 设定的截止时间点 |
| `next-point` | 当前交互控制点恰好是顺序机关（`controls` / `shuffle`）中的下一个待交互点 |
| `first-step` | 顺序机关当前进度为 `0`（尚未完成任何步骤） |
| `sequence-complete` | 顺序机关当前进度已达到或超过全部控制点总数 |
| `own-encounter` | 本次 `on-flow-kill` 的击杀属于当前房间事件通过 `room_spawn` 生成的专属遭遇组 |
| `normal-encounter` | 本次 `on-flow-kill` 的击杀属于房间普通刷怪点（非追猎点、非事件专属刷怪） |
| `encounter-finished` | 当前房间事件生成的专属遭遇组已全部消灭 |
| `room-encounters-finished` | 当前房间内所有遭遇组均已全部消灭 |
| `kill-target` | 房间事件累计击杀数（`kills`）已达到配置的 `kill-target` |
| `visits` | 特殊房间配置的 `requires-visits` 前置探索标签已全部满足 |

`room_check.block` 示例（常用于推箱子谜题判定某非容器方块是否已推至目标锚点）：

```yaml
conditions:
  crate_placed:
    type: room_check
    checks:
      - 'stage:solving'
    block:
      anchor: goal_tile
      data: 'minecraft:emerald_block'
```

---

## 全部 5 种事件修改器（`modifiers`）

事件修改器用于在对应触发器结算最终数值前动态调整结果，按 YAML 顺序依次叠加应用。

### 修改器通用字段

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `type` | 字符串 | 必填 | 修改器类型 ID（必须与所在触发器严格匹配） |
| `operation` | 字符串 | `SET` | 运算方式：`SET`（覆盖）、`ADD`（相加）、`SUBTRACT`（相减）、`MULTIPLY`（相乘）、`DIVIDE`（相除，除数为 `0` 时保持原值）、`MIN`（取较小值）、`MAX`（取较大值） |
| `value` | 数值或公式 | 必填 | 常规数值范围 `-100 ~ 100`；**`damage` 额外支持数学公式字符串**（见 [数学计算格式](../../format/math-calculate-format.md)） |
| `conditions` | 条件节 | 空 | 仅条件全部满足时才应用本修改器 |
| `random` | 小数 | `1.0` | 应用概率（`0.0 ~ 1.0`） |
| `cooldown` | 小数 | `0.0` | 独立冷却秒数（`0 ~ 600`） |

### 5 种修改器与触发器对照表

| 修改器 `type` | 唯一允许的触发器 | 结果范围与专用变量 |
| --- | --- | --- |
| `damage` | `on-encounter-damage` | 修改最终伤害，结果裁剪为 `>= 0.0`。<br>字符串公式支持变量：`{original}`、`{level}`、`{source_health}`、`{source_max_health}`、`{source_missing_health_percent}` |
| `heal` | `on-regain-health` | 修改生命恢复量，结果裁剪为 `>= 0.0` |
| `food` | `on-food-level-change` | 修改变化后的饥饿值，结果裁剪在 `0 ~ 20` |
| `experience` | `on-experience-change` | 修改获得的经验点数，结果裁剪为 `>= 0` 整数 |
| `item_damage` | `on-item-damage` | 修改装备/工具本次消耗的耐久点数，结果裁剪为 `>= 0` 整数 |

```yaml
on-encounter-damage:
  modifiers:
    berserk_strike:
      type: damage
      operation: MULTIPLY
      value: '1 + floor({source_missing_health_percent} / 10) * 0.05'
      random: 1.0
      cooldown: 0
      conditions:
        low_hp:
          type: health_percent
          target: SOURCE
          max: 60
```

---

## 相关页面

* [Power 挂载、触发与执行顺序](README.md)
* [内置触发器完整索引（53 个）](triggers.md)
* [通用能力参考（25 种）](abilities.md)
* [房间流程、交互与战斗能力（22 种）](room-abilities.md)
* [房间高级控制能力（4 种操作层详解）](room-advanced-abilities.md)
