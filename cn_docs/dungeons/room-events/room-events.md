# 🎲随机房间事件（`room_events/`）

随机房间事件定义在数据包或插件目录的 `room_events/<事件ID>.yml` 中，并在地牢档案（`profiles/<ID>.yml`）的 `room-events:` 节中配置抽取池。每局地牢生成时，插件会按权重与保底类别，将事件分配到符合房间模板、标签与 POI 要求的普通房间中。

---

## 真实配置示例（来自内置 `mossdeep` 包）

### 示例 1：限定模板与锚点的信标事件（`orchard_spring.yml`）

```yaml
id: orchard_spring
task-title: '{lang:room-task.spring}'
category: signal
power: mossdeep_spring
rooms:
  - mossdeep_orchard
anchor: bell
label: '{lang:room-event.label-signal}'
seconds: 7
```

### 示例 2：按房间标签匹配并保留刷怪点的潜行事件（`sculk_echo.yml`）

```yaml
id: sculk_echo
task-title: '{lang:room-task.sculk}'
task-display:
  wave-active: '{lang:room-task.sculk-active}'
category: sculk
power: mossdeep_sculk_echo
tags:
  - sculk_trial
encounter: mossdeep_echo_swarm
reserve-spawns: true
```

### 示例 3：按阶段刷新 BossBar 的限时赏金事件（`guard_bounty.yml`）

```yaml
id: guard_bounty
task-title: '{lang:room-task.bounty}'
task-display:
  stages:
    hunting: '{lang:room-task.bounty-active}'
category: bounty
power: mossdeep_bounty
seconds: 25
kill-target: 2
weight: 2
```

{% hint style="warning" %}
**不要在 `room_events/*.yml` 中填写 `entry-message`！**
`RoomEventDefinition` 严格校验顶层字段名，不存在 `entry-message` 字段——写入会导致加载报错 `Unexpected room event field .entry-message`。

若需要在玩家首次进入事件房间时发送提示，请在事件绑定的 Power（`powers/*.yml`）中使用 `on-flow-first-enter` + `send_message` 实现（内置 `mossdeep_spring.yml` 写法如下）：
```yaml
powers:
  on-flow-first-enter:
    abilities:
      discovery:
        type: send_message
        message: '{lang:dungeon-room-discovery}{lang:entry-hints.mossdeep_spring}'
```
{% endhint %}

---

## `room_events/*.yml` 完整字段表（共 22 个有效字段）

所有 ID 字段均须匹配 `[a-z0-9_:-]{1,64}`；列表字段最多包含 **40** 个不重复 ID。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- | --- |
| `id` | 字符串 | 是 | 无 | 事件唯一 ID（`[a-z0-9_:-]{1,64}`） |
| `power` | 字符串 | 是 | 无 | 驱动该房间事件的 Power ID（来自 `powers/*.yml`，使用 `on-flow-*` 触发器与 `room_*` 能力） |
| `category` | 字符串 | 否 | 同 `power` | 事件分类标签，供档案 `room-events.required-types` 保底抽取 |
| `rooms` | 字符串列表 | 否 | 空（匹配全部普通房） | 限定仅匹配这些房间模板 ID（最多 40 项）；列表中不可包含特殊房间或不在档案 `layout.rooms` 中的模板 |
| `tags` | 字符串列表 | 否 | 空 | 限定房间模板必须同时包含这些标签（最多 40 项） |
| `anchor` | 字符串 | 否 | 首个 `controls` 或首个 `mob` POI | 主交互控制点 POI ID。若显式填写，目标 POI 必须为 `altar` 类型、带物理方块（`block != null`）且带有 `room_event_anchor` 标签 |
| `controls` | 字符串列表 | 否 | 空 | 多个控制点 POI ID 列表（最多 40 项）。列表中每个 POI 均须为 `altar` 类型、带物理方块且带有 `room_event_anchor` 标签 |
| `reward` | 字符串 | 否 | `null` | 房间事件解锁的奖励箱 POI ID（须为 `loot` 类型且带有 `room_event_reward` 标签） |
| `encounter` | 字符串 | 否 | `null` | 事件触发时调用 `room_spawn` 生成的遭遇表 ID（须为已注册遭遇表，且匹配房间须包含至少 1 个 `mob` POI） |
| `weight` | 整数 | 否 | `1` | 事件抽取权重（`1 ~ 1000`） |
| `seconds` | 整数 | 否 | `4` | 事件默认计时时长秒数（`1 ~ 600`），供 `room_timer`、`room_effect` 默认时长与 `room_message` 的 `{seconds}` 读取 |
| `radius` | 整数 | 否 | `5` | 事件默认作用半径（`2 ~ 12`），供 `room_damage` 默认半径与 `room_particle(radius-spread: true)` 读取 |
| `kill-target` | 整数 | 否 | `0` | 击杀目标数（`0 ~ 64`，供 `room_check: kill-target`、`task-display` 的 `{kill_target}` 与 `room_message` 的 `{target}` 读取） |
| `reserve-spawns` | 布尔 | 否 | `false` | 是否保留房间内 `mob` POI 专供本事件刷怪（避免普通刷怪与委托目标占用） |
| `shuffle` | 布尔 | 否 | `false` | 使用 `controls` 多点顺序机关时，是否每局随机打乱控制点激活顺序 |
| `requires-visits` | 字符串列表 | 否 | 空 | 触发或解锁前要求已访问过的房间标签列表（最多 40 项，供 `room_check: visits` 与 `{missing}` 使用） |
| `label` | 字符串 | 否 | `null` | 控制点上方初始悬浮标签文本（支持 `{lang:...}`） |
| `locked-label` | 字符串 | 否 | `special-room.label-locked` | 奖励箱未解锁时显示的悬浮标签语言键或文本 |
| `locked-message` | 字符串 | 否 | `special-room.locked` | 玩家点击未解锁奖励箱时发送的提示语言键或文本 |
| `task-title` | 单行字符串 | 否 | `""` | 房间默认任务提示（不可含换行，支持 `{lang:...}`）；供 `{dungeon_room_task}` 渲染，事件完成后自动隐藏 |
| `task-display` | 映射节 | 否 | 空 | 按遭遇波次或事件阶段动态覆盖 `task-title`，详见下方「房间状态条」 |
| `lock-room` | 映射节 | 否 | 空 | 锁房机制配置（`stage`、`gather-point`、可选 `gather-message`），详见下方「锁房机制」 |

---

## 在地牢档案中启用 `room-events:` 抽取池

在 `profiles/<档案ID>.yml` 中通过 `room-events:` 配置抽取数量、保底分类与候选事件池（以内置 `mossdeep.yml` 为例）：

```yaml
room-events:
  minimum: 6
  maximum: 9
  required-types:
    ambush: 1
    signal: 1
    hazard: 1
    bounty: 1
    blessing: 1
    sculk: 1
  pool:
    - pit_watch
    - orchard_spring
    - vent_surge
    - guard_bounty
    - wind_draft
    - time_hourglass
    - sculk_echo
```

### `room-events:` 字段与校验规则

| 字段 | 类型 | 必填 | 默认值 | 说明与硬性约束 |
| --- | --- | --- | --- | --- |
| `minimum` | 整数 | 否 | `1` | 本局最少抽取的房间事件数量，范围 `1 ~ (最小房间数 - 1)` |
| `maximum` | 整数 | 否 | 同 `minimum` | 本局最多抽取的房间事件数量，范围 `minimum ~ (最小房间数 - 1)` |
| `required-types` | 映射节 | 否 | 空 | `<category>: <保底数量>`；每个分类数量须在 `1 ~ minimum` 之间，所有分类保底之和不可超过 `minimum`，且每个声明的分类都必须在 `pool` 中存在对应事件 |
| `pool` | 字符串列表 | 是 | 无 | 候选事件 ID 列表（`1 ~ 40` 个不重复 ID），每条事件都必须在档案的普通房间池（排除 `special-rooms`）中找到至少 1 个兼容房间模板 |

---

## 锁房机制（`lock-room`）

配置 `lock-room` 后，当房间 Power 通过 `room_stage` 将阶段切换为 `lock-room.stage` 时，房间会自动封锁所有连接器出口（并将未进入的队友聚集/引导），直到调用 `room_finish` 或 `room_reset` 解锁：

```yaml
lock-room:
  stage: fighting
  gather-point: resonator
  gather-message: '&e全员进入房间后将封锁出口！'
```

| 字段 | 类型 | 必填 | 校验约束 |
| --- | --- | --- | --- |
| `stage` | 字符串 | 是 | 匹配 `[a-z0-9_-]{1,32}`，且不可为 `idle` 或 `complete` |
| `gather-point` | 字符串 | 是 | 必须是房间内的**内部 POI ID**：该 POI 的 `accessPoint` 位于房间内部保留区，且**不能落在任何连接器门洞（`aperture`）内**（同时房间必须至少有 1 个连接器） |
| `gather-message` | 单行字符串 | 否 | 非空单行文本，长度 `<= 256`（不可包含换行符） |

---

## 房间状态条（`task-title` 与 `task-display`）

当档案在 `events.on-run-start` 中配置了包含 `{dungeon_room_task}` 的 `boss_bar`（如内置 `mossdeep.yml`），玩家进入该房间时顶部状态条会自动按当前状态刷新，事件进入 `complete` 阶段后自动隐藏。未匹配到覆盖项时回退显示 `task-title`。

```yaml
task-title: '&c竞技场 &8· &f准备迎战'
task-display:
  wave-active: '&c竞技场 &8· &f第 {wave}/{waves} 波 &8· &f剩余 {remaining} 只'
  wave-break: '&c竞技场 &8· &f第 {next_wave}/{waves} 波 &8· &e{next_wave_seconds} 秒后开始'
  stages:
    assembling: '&c竞技场 &8· &f正在集结队伍'
    hunting: '&e赏金目标 &8· &f{kills}/{kill_target} &8· &7剩余 {seconds} 秒'
```

* **优先级**：事件刷出的遭遇正在进行时，优先使用 `wave-active`（当前波战斗中）或 `wave-break`（波次间隔倒计时，自动读取遭遇表 `interval-seconds`）；否则按 `stages.<阶段名>` 匹配（阶段名匹配 `[a-z0-9_-]{1,32}` 且不可为 `complete`）。
* 所有文案均须为非空单行字符串，支持 `{lang:...}`。

### `task-display` 支持的动态占位符

| 占位符 | 含义 |
| --- | --- |
| `{wave}`、`{waves}`、`{remaining}` | 当前波次、总波次、当前波剩余敌人数 |
| `{next_wave}`、`{next_wave_seconds}` | 下一波次序号、距离下一波刷出的剩余秒数（用于 `wave-break`） |
| `{room_remaining}` | 全房间所有遭遇剩余敌人数 |
| `{seconds}` | **当前房间计时器（`room_timer`）的剩余秒数** |
| `{kills}`、`{kill_target}` | 当前已击杀数与 `kill-target` 目标数 |
| `{progress}`、`{steps}` | 顺序机关已完成步数与总步数 |

---

## 相关页面

* [特殊房间（`special-rooms`）](special-rooms.md)
* [房间流能力参考（`room_*`）](../powers/room-abilities.md)
* [档案事件池与规则](../profiles/pools-and-rules.md)
