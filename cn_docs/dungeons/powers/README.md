# ⚡Power 挂载、触发与执行顺序

UltimateDungeon 的 **Power 引擎**负责驱动词缀效果、档案全局事件（`events`）、目标脚本（`objectives`）、宝箱陷阱、随机房间事件（`room_events/`）与特殊房间机关（`special-rooms`）。

本专题共分为 **6 个参考页面**：

* **本页**：Power 挂载位置、顶层结构（`enabled` / `variables` / `limit.random`）、触发器内执行顺序、计数器（`count` / `count-every`）与能力级控制字段
* [内置触发器完整索引](triggers.md)：全部 **53 个内置触发器**（52 个静态触发器 + `on-flow-signal-<名称>`）的派发时机、上下文与挂载限制
* [选择器、条件与事件修改器](conditions-and-modifiers.md)：实体与位置选择器、**20 种** Power 条件与 **5 种**事件数值修改器
* [通用能力参考](abilities.md)：全部 **25 种**公开通用能力（流程控制、状态变量、实体/视听效果、副本控制）
* [房间流程、交互与战斗能力](room-abilities.md)：**22 种**基础 `room_*` 房间能力（含 `room_trade` 商人交易、`room_totem` 与 `room_archeology` 详解）
* [房间高级控制能力](room-advanced-abilities.md)：**4 种**高级 `room_*` 能力（`room_players`、`room_world`、`room_objects`、`room_control`）按操作层详解

要在禁建地牢中配置虚拟商人、图腾祭坛或考古发掘，请参阅独立专题：[地牢虚拟商人（`room_trade`）](room-trade.md)、[MythicTotem 祭坛示例](mythic-totem.md)与[CustomArcheology 考古发掘](custom-archeology.md)。

如需了解随机房间事件与特殊房间的完整挂载方式，请参阅 [房间事件与特殊房间总览](../room-events/README.md)。

---

## Power 挂载位置与文件结构

Power 既可以写成独立 YAML 文件，也可以内联在档案与目标配置中：

| 挂载位置 | 配置路径 | 允许使用的触发器 |
| --- | --- | --- |
| 独立 Power 文件 | `powers/<PowerID>.yml`（顶层必须且仅含 `powers:`） | 全部 53 个触发器（具体生效取决于挂载方：词缀/档案挂全局触发器；宝箱陷阱挂 `on-chest-trap`；房间事件/特殊房间挂 `on-flow-*`） |
| 地牢档案全局事件 | `profiles/<ID>.yml` → `events:` | 32 个副本/房间/玩家/战斗/资源触发器（**禁止** `on-chest-trap` 与 `on-flow-*`） |
| 自定义目标脚本 | `objectives/<ID>.yml` → `powers:` | 32 个副本/房间/玩家/战斗/资源触发器（**禁止** `on-chest-trap` 与 `on-flow-*`） |
| Bingo / Elixir 目标规则 | `objectives/<ID>.yml` → `rules.<ID>.trigger` | 29 个常规触发器（**禁止** `on-objective-progress`、`on-run-complete`、`on-run-fail`、`on-chest-trap` 与 `on-flow-*`） |
| 宝箱陷阱 | `chests` 梯级 `trap` 或 `chest_trap` 词缀引用 `powers/<ID>.yml` | `on-chest-trap` |
| 随机房间事件 / 特殊房间 | `room_events/` 或 `profiles` `special-rooms` 引用 `powers/<ID>.yml` | `on-flow-*`（含 `on-flow-signal-<名称>`）；**仅此作用域允许使用 `room_*` 能力与 `location: ROOM`** |

独立 Power 文件 `powers/<PowerID>.yml` 的基本结构如下（文件名去掉 `.yml` 即为 Power ID）：

```yaml
powers:
  enabled: true
  variables:
    bonus: '2 + {level} * 0.5'
    tier_damage:
      1: 4
      2: 6
      3: 9
  limit:
    random: 1.0
  on-encounter-damage:
    count: events
    count-every: 3
    conditions: {}
    modifiers: {}
    abilities: {}
```

### 顶层配置项

顶层 `powers:` 节下仅允许出现 `enabled`、`variables`、`limit` 以及合法的 `on-...` 触发器键：

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `enabled` | 布尔 | `true` | 总开关；设为 `false` 时跳过该 Power 的所有触发器 |
| `variables` | 映射节 | 空 | 声明可复用的常量、公式或等级映射，可在能力数值与消息中以 `{变量名}` 引用 |
| `limit.random` | 小数 | `1.0` | 整个 Power 的整体触发概率（`0.0 ~ 1.0`）；仅允许配置 `random` 一个子键 |
| `on-...` | 触发器节 | 空 | 触发器块，内部仅允许包含 `count`、`count-every`、`conditions`、`modifiers`、`abilities` |

### `variables` 变量与公式

`variables` 中的每个条目都会按当前 Power 等级 `{level}`（副本中为当前难度等级）动态解析：

* **支持公式与嵌套引用**：变量值可以是数字或数学表达式（如 `bonus: '2 + {level} * 0.5'`），也可以引用同 Power 内的其他变量（如 `total: '{bonus} * 2'`）。嵌套展开包含运算符或 `{level}` 的子变量时，引擎会自动加上括号避免优先级错误，并具备循环引用保护。
* **支持等级选择器映射**：如果变量值是一个按等级编号的映射节（如 `1: 4`、`2: 6`、`3: 9`），引擎会按当前 `{level}` 选用对应等级的值。
* **在文案与数值中使用**：在能力参数或 `send_message` 文本中写入 `{变量名}` 即可引用解析后的结果。

---

## 触发器内执行顺序

当某个事件派发到已激活的 Power 时，引擎严格按以下 **6 个步骤**执行：

```text
事件派发
  │
  ├─ 1. 检查 powers.enabled（为 false 则跳过）
  ├─ 2. 检查触发器级 conditions（全部满足才继续；任一不满足则中止）
  ├─ 3. 结算 count / count-every（若配置了 count-every，累加计数；未达批次阈值则中止）
  ├─ 4. 判定 powers.limit.random（未命中整体概率则中止）
  ├─ 5. 按 YAML 书写顺序应用 modifiers（仅支持修改器的 5 个触发器可用）
  └─ 6. 按 YAML 书写顺序逐条执行 abilities（每条能力再独立检查自身门控）
```

{% hint style="info" %}
**注意计数与条件的先后关系**：触发器级 `conditions` 在 `count` / `count-every` **之前**检查。只有满足条件的事件才会累计入计数器；不满足条件的事件不会增加计数。
{% endhint %}

---

## 触发器计数与批次（`count` / `count-every`）

在任意触发器节下可配置 `count` 与 `count-every`，用于实现“每受击 N 次”、“每累计承受 20 点伤害”或“每获取 10 点经验”触发一次：

```yaml
on-encounter-damage:
  count: damage
  count-every: 20
  abilities:
    retaliate:
      type: sound
      sound: ENTITY_IRON_GOLEM_HURT
```

| 字段 | 类型 | 默认值 | 取值范围与限制 |
| --- | --- | --- | --- |
| `count` | 字符串 | `events` | 计量模式：<br>• `events`：按事件触发次数累加（每次 `+1`，所有触发器通用）<br>• `damage`：按事件原始伤害累加（**仅限 `on-encounter-damage`**）<br>• `experience`：按事件原始经验变化累加（**仅限 `on-experience-change`**） |
| `count-every` | 小数 | 无（配置 `count` 时必填） | 每次放行所需的累计阈值，范围 `0.000001 ~ 1000000` |

* 只写 `count-every` 不写 `count` 时，默认按 `count: events` 计量。
* 只写 `count` 不写 `count-every` 会在配置校验阶段报错。

---

## 能力级控制字段与检查顺序

在 `abilities.<能力ID>` 下，每一条能力（包括通用能力与嵌套子能力）都支持以下通用控制字段。执行单条能力前，引擎在 `AbstractAbility.shouldExecute` 中按**固定顺序**依次检查：

1. **`conditions`**：能力自身条件节（全部满足才继续）。
2. **`times`**（或 `limit.times`）：累计执行次数是否已达上限（已达上限则跳过）。
3. **当前冷却状态**：若该能力正处于 `cooldown` 冷却期内，触发 `cooldown-message`（如有）并跳过。
4. **`random`**（或 `limit.random`）：按独立概率抽签（未命中则跳过，**不会消耗冷却或次数**）。
5. **写入冷却与累加次数**：全部通过后才记录本次冷却时间并使 `times` 计数 `+1`，随后真正执行能力逻辑。

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `conditions` | 条件节 | 空 | 执行本能力前检查的 [Power 条件](conditions-and-modifiers.md) |
| `times`（或 `limit.times`） | 整数 | `0` | 最大执行次数（`0 ~ 2000`，`0` 表示不限次） |
| `cooldown`（或 `limit.cooldown`） | 小数 | `0.0` | 独立冷却秒数（`0 ~ 600`） |
| `random`（或 `limit.random`） | 小数 | `1.0` | 独立触发概率（`0.0 ~ 1.0`） |
| `cooldown-message` | 字符串 | 无 | 处于冷却期时发给关联玩家的提示文本；对同一玩家每 **1 秒**最多发送一次，支持 `{remaining}`（保留 1 位小数的剩余秒数）与 `{power_id}` |
| `rate` | 小数 | `1.0` | **仅作为 `any_of.abilities` 的直接子项时可用**：加权不放回随机抽取权重（`0 ~ 1000000`） |

{% hint style="warning" %}
**防循环与嵌套深度上限**：
* 单个能力树最多嵌套 **3 层**，同一层级最多包含 **8 个**子能力。
* 单个条件树最多嵌套 **4 层**，同一层级最多包含 **16 个**子条件。
* 同一触发键（以及房间流的 `<房间实例>/<PowerID>/<触发器>`）具备重入保护，防止递归触发死循环。
{% endhint %}

---

## 专题导航

* [内置触发器完整索引（53 个）](triggers.md)
* [选择器、条件与事件修改器](conditions-and-modifiers.md)
* [通用能力参考（25 种）](abilities.md)
* [房间流程、交互与战斗能力（22 种）](room-abilities.md)
* [房间高级控制能力（4 种操作层详解）](room-advanced-abilities.md)
* [地牢虚拟商人（`room_trade`）](room-trade.md)
* [MythicTotem 图腾祭坛（`room_totem`）](mythic-totem.md)
* [CustomArcheology 考古发掘（`room_archeology`）](custom-archeology.md)
* [房间事件与特殊房间总览](../room-events/README.md)
