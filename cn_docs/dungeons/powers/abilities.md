# 🧩Power 通用能力参考（25 种）

本页完整列出插件公开注册的全部 **25 种通用能力**。它们可用于独立 `powers/*.yml`、档案 `events:`、目标 `powers:` 以及房间流 `on-flow-*`（24 种房间流专属 `room_*` 能力请参阅 [房间流程、交互与战斗能力](room-abilities.md) 与 [房间高级控制能力](room-advanced-abilities.md)）。

---

## 能力通用字段

以下字段对全部 25 种通用能力均生效（检查顺序详见 [Power 挂载、触发与执行顺序](README.md#能力级控制字段与检查顺序)）：

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `type` | 字符串 | 必填 | 能力类型 ID |
| `conditions` | 条件节 | 空 | 执行前校验的 [Power 条件](conditions-and-modifiers.md) |
| `times`（或 `limit.times`） | 整数 | `0` | 最大执行次数（`0 ~ 2000`，`0` 为无限） |
| `cooldown`（或 `limit.cooldown`） | 小数 | `0.0` | 独立冷却秒数（`0 ~ 600`） |
| `random`（或 `limit.random`） | 小数 | `1.0` | 触发概率（`0.0 ~ 1.0`） |
| `cooldown-message` | 字符串 | 无 | 处于冷却期时提示玩家的文本（每 1 秒节流一次，支持 `{remaining}` 与 `{power_id}`） |
| `rate` | 小数 | `1.0` | **仅作为 `any_of.abilities` 直接子项时可用**：加权随机抽取权重（`0 ~ 1000000`） |

{% hint style="warning" %}
**关于内部辅助能力 `set_passage`**：
`set_passage` 是插件底层用于控制铁栏杆门洞开关的内部辅助能力，**并未在公开能力表中注册**。在 YAML 中直接写 `type: set_passage` 会触发 `Unknown ability set_passage` 校验错误。如需在房间机关中封堵或开启通道，请改用 `room_close_passage`、`room_open_passage` 或 `room_world`（`operation: CONNECTOR`）。
{% endhint %}

---

## 流程控制与状态能力（8 种）

### 1. `conditional`（条件分支）

遍历 `cases` 中所有分支，执行**所有**满足条件的分支（非互斥）；若所有分支均未命中，则执行可选的 `else-abilities`。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `cases.<分支ID>.conditions` | 条件节 | 是 | 该分支的进入条件（最多 8 个分支） |
| `cases.<分支ID>.abilities` | 能力节 | 是 | 分支命中后执行的子能力 |
| `else-abilities` | 能力节 | 否 | 没有任何分支命中时执行的兜底子能力 |

### 2. `any_of`（加权随机抽取）

从 `abilities` 子项中按各自 `rate` 权重**不放回**随机抽取 `amount` 个执行。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- | --- |
| `amount` | 整数 | 否 | `1` | 抽取执行的子能力数量（`0 ~ 8`） |
| `abilities` | 能力节 | 是 | 无 | 候选子能力节，每个直接子项可配置 `rate`（`0 ~ 1000000`，默认 `1.0`） |

### 3. `delay`（延迟执行）

延迟指定 tick 后执行子能力（副本结束、房间重置或玩家离开时自动取消）。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| --- | --- | --- | --- |
| `ticks` 或 `delay` | 整数 | 二选一 | 延迟时长（`1 ~ 1200` tick） |
| `abilities` | 能力节 | 是 | 到点后执行的子能力 |

### 4. `repeat`（定时重复执行）

立即执行一次，随后每隔 `interval` tick 重复执行，直到总时长 `duration` 耗尽（总次数须满足 `duration / interval <= 32`；房间重置或离场后自动停止）。

| 字段 | 类型 | 必填 | 取值范围与说明 |
| --- | --- | --- | --- |
| `duration` 或 `duration-ticks` | 整数 | 否（默认 `0`） | 持续总时长（`0 ~ 1200` tick） |
| `interval` 或 `period` | 整数 | 否（默认 `20`） | 每次执行间隔（`1 ~ 1200` tick） |
| `abilities` | 能力节 | 是 | 每次轮询执行的子能力 |

### 5. `sequence`（顺序步进执行）

每次触发按序推进并执行下一个步骤；`room_reset` 后从第 1 步重新开始。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `steps.<步骤ID>.abilities` | 能力节 | 是 | 无 | 按 YAML 顺序排列的步骤（`1 ~ 8` 步） |
| `loop` | 布尔 | 否 | `true` | `true` 时执行完最后一步后回到第 1 步；`false` 时执行完最后一步后停止 |

### 6. `limit`（分组限流容器）

本身无额外逻辑，用于将外层的 `conditions` / `times` / `cooldown` / `random` 统一包裹在一组子能力上。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `abilities` | 能力节 | 是 | 受同一套外层限制控制的子能力 |

### 7. `nearby_entities`（范围实体遍历）

以解析位置为中心，按距离从近到远筛选同房间范围内的实体，逐个将其设为 `TARGET` 执行 `abilities`；若至少命中 1 个实体，最后执行一次 `after-abilities` 并提供 `{target_count}`。

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` / `location` / `distance` / `offset` | 选择器 | `CONTEXT` | 中心定位（见 [位置选择器](conditions-and-modifiers.md#3-位置选择器location)） |
| `radius` / `radius-x` / `radius-y` / `radius-z` | 小数 | `5.0` | 搜索半径（`0 ~ 32` 格） |
| `max-targets` | 整数 | `0` | 最大命中目标数（`0 ~ 128`，`0` 表示不限） |
| `include-source` / `exclude-target` | 布尔 | `false` / `false` | 是否包含 `SOURCE` / 是否排除原 `TARGET` |
| `include-living` / `include-items` / `include-non-living` / `include-armor-stands` | 布尔 | `true` / `false` / `false` / `false` | 按实体大类过滤 |
| `direction-source` / `max-angle` | 选择器 / 小数 | `SOURCE` / 不限 | 扇形视角过滤（`max-angle` 范围 `0 ~ 180` 度） |
| `match-entity` | 映射节 | 空 | 按 [实体匹配格式](../../format/match-format.md#实体规则) 过滤生物 |
| `abilities` / `after-abilities` | 能力节 | `abilities` 必填 | 单目标子能力 / 遍历结束回调（提供 `{target_count}`） |

### 8. `state`（数值状态变量）

在 `POWER`、`RUN`、`PLAYER` 或 `PERSISTENT` 作用域中读写数值变量，并可在达到阈值时触发回调。

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `scope` | 字符串 | `POWER` | `POWER`（当前 Power）、`RUN`（本局全局，文案可用 `{var:<key>}` 引用）、`PLAYER`（本局该玩家）、`PERSISTENT`（玩家 PDC 跨局持久化） |
| `key` | 字符串 | `default` | 状态键名（非 `POWER` 作用域须匹配 `[a-z0-9_-]{1,48}`） |
| `owner` / `state-target` / `per-target` | 选择器 / 布尔 | `SOURCE` / `TARGET` / `false` | `POWER` 作用域下用于区分归属者与是否按目标隔离 |
| `operation` | 字符串 | `ADD` | `ADD`、`SUBTRACT`、`SET`、`CLEAR` |
| `amount` | 小数 | `1.0` | 运算数值（`-1000000 ~ 1000000`） |
| `maximum` | 小数 | 不限 | 封顶上限（`0 ~ 1000000`） |
| `duration` | 小数 | `0.0` | 自动过期秒数（`0 ~ 3600`；`PERSISTENT` 不可设非零过期时间） |
| `trigger-at` | 正数 | 不触发 | 达到或超过该阈值（`0.000001 ~ 1000000`）时触发回调 |
| `consume-trigger-value` | 布尔 | `false` | 达标后是否扣除 `trigger-at` 并保留余数 |
| `clear-on-trigger` | 布尔 | `true` | 未开启 `consume-trigger-value` 时，达标后是否清空状态 |
| `trigger-abilities` / `on-increase` / `on-decrease` / `on-unchanged` | 能力节 | 无 | 达到阈值回调及按数值变化方向执行的子能力 |

---

## 实体与效果能力（8 种）

### 9. `fire`（点燃）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `TARGET` | 目标实体 |
| `fire-ticks` | 整数 | `60` | 燃烧时长（`0 ~ 1200` tick） |
| `accumulate` | 布尔 | `false` | **注意反转语义**：`false` 时在原有燃烧 tick 上**累加**，`true` 时直接**覆盖** |

### 10. `freeze`（冰冻）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `TARGET` | 目标实体 |
| `freeze-ticks` | 整数 | `60` | 细雪冰冻时长（`0 ~ 1200` tick） |
| `accumulate` | 布尔 | `false` | **与 `fire` 相同的反转语义**：`false` 时累加，`true` 时覆盖 |

### 11. `set_health`（设置生命值）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `SOURCE` | 目标生物 |
| `amount` | 数值或公式 | `10` | 目标生命值（`0 ~ 2048`；支持公式变量 `health`、`max-health`、`damage`、`original`） |

### 12. `set_absorption`（设置伤害吸收）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `SOURCE` | 目标生物 |
| `amount` | 数值或公式 | `10` | 伤害吸收黄心值（`0 ~ 2048`；支持公式变量 `health`、`max-health`） |

### 13. `set_velocity`（速度与击退）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `TARGET` | 目标实体 |
| `operation` | 字符串 | `SET` | `SET`（覆盖）、`ADD`（叠加）、`SCALE`（按 `multiplier` 缩放当前速度）、`MULTIPLY`（逐分量相乘） |
| `direction` | 字符串 | `VECTOR` | `VECTOR`（使用 `x/y/z`）、`LOOK`、`LOOK_HORIZONTAL`、`RANDOM_HORIZONTAL_SIDE`、`RANDOM_SIDE`、`SOURCE_TO_TARGET`、`TARGET_TO_SOURCE`、`UP` |
| `x` / `y` / `z` / `strength` / `vertical` / `multiplier` | 小数 | `0` / `1` / `0` / `1` | 矢量分量与力度（均限制在 `-4 ~ 4`） |
| `preserve-vertical` / `minimum-vertical` | 布尔 / 小数 | `false` / 不限 | 保留目标原有竖直速度（至少取 `minimum-vertical`）后再叠加 `vertical` |
| `minimum-x/y/z` / `maximum-x/y/z` | 小数 | 不限 | 最终速度各轴裁剪上下限（`-4 ~ 4`） |
| `reset-fall-distance` | 布尔 | `false` | 设为 `true` 时重置目标摔落距离，避免落地摔伤 |

### 14. `potion_effect`（施加药水效果）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `TARGET` | 目标生物 |
| `potion` | 字符串 | `slowness` | 药水效果 ID |
| `duration` | 整数 | `60` | 持续时长（`1 ~ 6000` tick） |
| `amplifier` | 整数 | `0` | 效果等级索引（`0 ~ 5`，`0` 为 I 级） |
| `ambient` / `particles` / `icon` | 布尔 | `false` / `true` / `true` | 环境光效、粒子与 HUD 图标显示 |
| `accumulate` | 布尔 | `false` | 是否累加持续时间 |
| `infinite-duration-threshold` | 整数 | `999999` | 超过该阈值视为无限时长（`0 ~ 1000000`） |

### 15. `remove_potion_effect`（驱散药水效果）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` | 选择器 | `TARGET` | 目标生物 |
| `potion` 或 `potions` | 字符串 / 列表 | 必填 | 最多 32 项；支持具体药水 ID 或类别关键字 `ALL`、`BENEFICIAL`、`HARMFUL`、`NEUTRAL` |
| `max-effects` | 整数 | `-1` | 单次最多移除数量（`-1 ~ 32`，`-1` 表示不限） |

### 16. `potion_cloud`（临时药水云）

在解析位置生成仅影响同房间活跃玩家的临时药水云，房间重置时自动清理。

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` / `location` / `distance` / `offset` | 选择器 | `CONTEXT` | 生成位置 |
| `radius` | 小数 | `3.0` | 药水云半径（`0.5 ~ 32` 格） |
| `duration` | 整数 | `100` | 药水云存在时间（`1 ~ 1200` tick） |
| `potion` | 字符串 | `poison` | 药水效果 ID |
| `potion-duration` | 整数 | `60` | 命中施加的药水时长（`1 ~ 6000` tick） |
| `potion-amplifier` | 整数 | `0` | 命中施加的药水等级（`0 ~ 5`） |
| `accumulate` | 布尔 | `false` | 多次命中是否累加效果时长 |

---

## 视听表现能力（4 种）

### 17. `particle`（粒子效果）

在解析位置生成粒子（不支持 `VIBRATION` 绝对坐标粒子）。

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` / `location` / `distance` / `offset` | 选择器 | `CONTEXT` | 生成中心位置 |
| `particle` | 字符串 | 必填 | Bukkit `Particle` 枚举名 |
| `count` | 整数 | `1` | 粒子数量（`0 ~ 100`） |
| `offset-x` / `offset-y` / `offset-z` | 小数 | `0` | 粒子扩散范围（`0 ~ 8`） |
| `extra` | 小数 | `0` | 粒子速度/附加参数（`0 ~ 8`） |
| `block` / `item` | 字符串 | 无 | 方块/物品类粒子使用的材质名 |
| `color` / `from` / `to` / `size` | 字符串 / 小数 | 无 | 红石/渐变粒子颜色（`R,G,B`）与大小（`0.01 ~ 4`） |
| `value` / `delay` / `duration` | 小数 / 整数 | 无 | 特殊粒子附加数据（`value`: `0 ~ 8`，`delay` / `duration`: `0 ~ 60`） |

### 18. `sound`（播放音效）

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `target` / `location` / `distance` / `offset` | 选择器 | `CONTEXT` | 播放位置 |
| `sound` | 字符串 | 必填 | Bukkit `Sound` 枚举名 |
| `volume` | 小数 | `1.0` | 音量（`0 ~ 4`） |
| `pitch` | 小数 | `1.0` | 音调（`0 ~ 2`） |

### 19. `send_message`（发送消息）

向关联玩家发送单条或多条消息，自动替换 `{player}`、`{level}`、Power 变量、`{lang:...}` 与 `{var:...}`。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `message` | 字符串 | 二选一 | 单条消息文本 |
| `messages` | 字符串列表 | 二选一 | 多条消息列表 |

### 20. `boss_bar`（副本顶部 HUD BossBar）

为触发事件的活跃玩家创建、更新或移除副本顶部 HUD BossBar。

| 字段 | 类型 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `id` | 字符串 | 必填 | BossBar 唯一 ID（匹配 `[a-z0-9_-]{1,32}`） |
| `operation` | 字符串 | `SET` | `SET`（创建/更新）或 `REMOVE`（移除；`REMOVE` 时仅允许 `id` 与 `operation`） |
| `title` | 字符串 | `SET` 时必填 | 单行标题文本（不可换行） |
| `corridor-title` | 字符串 | 无 | 玩家处于走廊时自动切换显示的单行标题 |
| `color` | 字符串 | `WHITE` | Bukkit `BarColor` 枚举 |
| `style` | 字符串 | `SOLID` | Bukkit `BarStyle` 枚举 |
| `progress` | 字符串 | `full` | 支持[内置预设和数值表达式](../profiles/rooms-and-hud.md)，例如 `room_task` 或 `"{var:boss_shield} / 100"`。 |

---

## 副本控制能力（5 种）

### 21. `adjust_run_time`（增减本局剩余时间）

| 字段 | 类型 | 必填 | 取值范围与说明 |
| --- | --- | --- | --- |
| `seconds` | 整数 | 是 | 增减秒数（`-3600 ~ 3600`，正数加时、负数扣时；会触发可取消的 `DungeonTimeChangeEvent`） |

### 22. `advance_objective`（推进副本目标）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `rule` | 字符串 | 否 | 推进本局已抽中的 Bingo 格或已启用的 Elixir 规则（配合正整数 `amount`，默认 `1`） |
| `mode` | 字符串 | 否 | 改写自定义目标进度：`add`、`set` 或 `reset` |
| `amount` | 整数 | 否 | 进度增量或设定值 |
| `task` | 字符串 | 多子任务时必填（`reset` 除外） | 目标中的自定义子任务 ID |

* 无任何参数时，提交玩家准星 6 格内的目标方块。
* **防递归保护**：当配置了进度参数（`mode` / `amount` / `task` / `rule`）时，在 `on-objective-progress` 触发器下（含保留该触发上下文的 `delay` / 嵌套子能力）会自动跳过执行。

### 23. `give_run_loot`（发放本局战利品）

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `table` | 字符串 | 档案 `loot.chest` | 战利品表 ID（须匹配 `[a-z0-9_-]+` 且存在） |
| `drop` | 布尔 | `false` | `false` 发入玩家背包；`true` 掉落在事件发生处（无事件位置时掉在玩家脚下） |

### 24. `spawn_encounter`（立即刷新遭遇怪物）

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `encounter` | 字符串 | 档案 `encounter` | 遭遇表 ID（须匹配 `[a-z0-9_-]+` 且存在），在玩家附近立即刷出一波怪物 |

### 25. `request_extraction`（发起撤离请求）

无专用字段。为触发玩家发起一次撤离请求（等同于执行 `/dungeon leave`）。

---

## 相关页面

* [房间流程、交互与战斗能力（22 种基础 `room_*`）](room-abilities.md)
* [房间高级控制能力（4 种高级 `room_*` 操作层详解）](room-advanced-abilities.md)
* [选择器、条件与事件修改器](conditions-and-modifiers.md)
* [内置触发器完整索引（53 个）](triggers.md)
