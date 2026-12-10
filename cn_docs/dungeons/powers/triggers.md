# 🎯内置触发器完整索引（53 个）

UltimateDungeon 共内置 **53 个触发器**（**52 个静态触发器** + **1 类动态跨房间信号触发器** `on-flow-signal-<名称>`）。

---

## 挂载位置与作用域禁令

不同配置位置允许使用的触发器范围由插件在加载时严格校验：

| 挂载简写 | 对应配置位置 | 作用域规则与禁令 |
| --- | --- | --- |
| **常规全局** | 独立 `powers/*.yml`（词缀/档案挂载）、档案 `events:`、目标 `powers:` | 可用全部 **32 个**常规触发器；**档案 `events:` 与目标 `powers:` 禁止使用 `on-chest-trap` 与 `on-flow-*`** |
| **目标规则** | Bingo / Elixir 目标 `rules.<ID>.trigger` | 可用 **29 个**常规触发器；**禁止** `on-objective-progress`、`on-run-complete`、`on-run-fail`、`on-chest-trap` 与 `on-flow-*` |
| **宝箱陷阱** | 宝箱梯级 `trap` / `chest_trap` 词缀引用的 `powers/*.yml` | 专用触发器 `on-chest-trap`（**不可**用于档案 `events:`、目标 `powers:`、目标规则） |
| **房间流** | `room_events/` 与 `special-rooms` 引用的 `powers/*.yml` | 专用 **20 个** `on-flow-*` 触发器（含 `on-flow-signal-<名称>`）；**不可**用于档案 `events:`、目标 `powers:`、目标规则；**只有 `on-flow-*` 下才允许使用 `room_*` 能力与 `location: ROOM`** |

{% hint style="info" %}
下表中的“上下文”列标明了引擎派发该触发器时是否提供 **`PLAYER`**（同时作为默认 `SOURCE`/`TARGET`，除 `on-encounter-damage` 外）与 **事件位置 `location`**（`location: CONTEXT` 优先读取事件位置，无事件位置时回退到 `PLAYER` 所在位置）。
{% endhint %}

---

## 副本生命周期（4 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 允许挂载位置与禁令 |
| --- | --- | --- | --- |
| `on-run-start` | 副本正式开始且玩家传送入场时，对每名入场玩家派发 | 有 `PLAYER`；无事件 `location`（`CONTEXT` 回退玩家位置） | 常规全局、目标规则 |
| `on-run-complete` | 副本通关结算时向已入场且进入 `FINALIZING` 状态的玩家派发 | 有 `PLAYER`；无事件 `location`（提供玩家当前所在房间） | 常规全局；**目标规则禁止** |
| `on-run-fail` | 副本失败结算时向已入场且进入 `FINALIZING` 状态的玩家派发；系统强制中止（`SYSTEM_ABORT`）不触发 | 有 `PLAYER`；无事件 `location`（提供玩家当前所在房间） | 常规全局；**目标规则禁止** |
| `on-run-tick` | 入场后每 20 个运行 tick 对每名活跃队员派发一次 | 有 `PLAYER`；有事件 `location`（玩家当前位置及所在房间） | 常规全局、目标规则 |

---

## 房间与探索（9 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 允许挂载位置与禁令 |
| --- | --- | --- | --- |
| `on-floor-enter` | 活跃队员初次进入楼层或从其他楼层切入时；同层走动不重复触发 | 有 `PLAYER`；有事件 `location`（目标位置与房间） | 常规全局、目标规则 |
| `on-room-enter` | 玩家每次踏入一间已就绪的副本房间时（首次与重复进入均触发） | 有 `PLAYER`；有事件 `location`（进入位置与房间） | 常规全局、目标规则 |
| `on-room-first-enter` | 房间首次有玩家踏入时派发（每间房间实例整局仅触发 1 次） | 有 `PLAYER`；有事件 `location`（进入位置与房间） | 常规全局、目标规则 |
| `on-room-reenter` | 玩家再次踏入此前已被访问过的房间时派发 | 有 `PLAYER`；有事件 `location`（进入位置与房间） | 常规全局、目标规则 |
| `on-room-discovered` | 队伍首次发现一间非起点房间时派发 | 有 `PLAYER`；有事件 `location`（发现位置与房间） | 常规全局、目标规则 |
| `on-room-clear` | 房间常规遭遇全部清完，或房间机关流程成功结束时派发（同一房间实例整局仅派发 1 次） | 有 `PLAYER`（触发者或同世界首位活跃队员）；有事件 `location`（清房位置与房间） | 常规全局、目标规则 |
| `on-room-event-complete` | 已分配的随机房间事件首次成功完成时派发（同时提供事件定义 ID 供 `event_source` 匹配） | 有 `PLAYER`（触发者或同世界首位活跃队员）；有事件 `location`（房间位置） | 常规全局、目标规则 |
| `on-altar-interact` | 玩家首次成功交互一处普通物理祭坛时派发（同时提供祭坛 POI ID 供 `event_source` 匹配） | 有 `PLAYER`；有事件 `location`（祭坛位置与房间） | 常规全局、目标规则 |
| `on-room-trade` | `room_trade` 经典直换完成，或在虚拟商人界面中实际确认成交时派发（仅打开商店不触发） | 有 `PLAYER`；有事件 `location`（交易房间锚点/位置） | 常规全局、目标规则 |

---

## 玩家状态（5 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 允许挂载位置与禁令 |
| --- | --- | --- | --- |
| `on-player-death` | 玩家在副本中死亡进入倒地状态后派发一次 | 有 `PLAYER`；有事件 `location`（死亡原地与房间） | 常规全局、目标规则 |
| `on-player-downed` | 玩家进入倒地（`DOWNED`）状态时派发（紧随 `on-player-death`，与 `on-flow-player-downed` 配套） | 有 `PLAYER`；有事件 `location`（倒地原地与房间） | 常规全局、目标规则 |
| `on-player-respawn` | 倒地玩家在副本检查点重新复活重生时派发 | 有 `PLAYER`；无事件 `location`（提供倒地房间） | 常规全局、目标规则 |
| `on-player-spectate` | 玩家耗尽生命次数或无可用检查点、转为旁观视角时派发 | 有 `PLAYER`；无事件 `location`（提供房间） | 常规全局、目标规则 |
| `on-player-revive` | 倒地或旁观玩家被机制（如 `room_players: REVIVE`）或队友拉起复活时派发 | 有 `PLAYER`；有事件 `location`（复活目的地与房间） | 常规全局、目标规则 |

---

## 目标与撤离（3 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 允许挂载位置与禁令 |
| --- | --- | --- | --- |
| `on-objective-progress` | 副本目标进度或达标状态实际发生变化时，向每名活跃队员派发 | 有 `PLAYER`；无事件 `location`（`CONTEXT` 回退玩家位置） | 常规全局；**目标规则禁止**；带进度参数的 `advance_objective` 在此触发器下自动跳过以防递归 |
| `on-extraction-start` | 玩家发起撤离读条或进入撤离点时派发 | 有 `PLAYER`；有事件 `location`（撤离发起位置与所在房间） | 常规全局、目标规则 |
| `on-extraction-interrupt` | 玩家正在进行的撤离读条被打断（移动、受击、取消等）时派发 | 有 `PLAYER`；有事件 `location`（撤离原点与所在房间） | 常规全局、目标规则 |

---

## 战斗、战利品与资源（11 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location` / 修改器） | 允许挂载位置与禁令 |
| --- | --- | --- | --- |
| `on-encounter-damage` | 副本遭遇怪物与玩家之间发生伤害事件时派发 | 有 `PLAYER`（受击玩家，同时为 `TARGET`）、`SOURCE` 为攻击实体（可能为怪物或玩家）；无事件 `location`；提供 `damageCause`；**支持 `damage` 修改器与 `count: damage`** | 常规全局、目标规则 |
| `on-mob-kill` | 副本跟踪的遭遇怪物被活跃队员击杀并记账后派发 | 有 `PLAYER`；有事件 `location`（击杀点与房间）；提供 `encounter`、`mob-type` 与 `regular` 标记 | 常规全局、目标规则 |
| `on-item-consume` | 活跃队员在副本内消耗物品（未取消）时派发 | 有 `PLAYER`；有事件 `location`（玩家位置与房间）；提供事件物品（供 `item_type` / `match_item`） | 常规全局、目标规则 |
| `on-loot-open` | 玩家开启副本宝箱容器或即时掉落宝箱时派发 | 有 `PLAYER`；有事件 `location`（宝箱/掉落位置与房间）；提供战利品表 ID 与 `regular` 标记 | 常规全局、目标规则 |
| `on-loot-empty` | 非独立（共享）宝箱容器内所有物品被取空且最后一名查看者关闭时派发 | 有 `PLAYER`；有事件 `location`（宝箱中心与房间） | 常规全局、目标规则 |
| `on-loot-removed` | 共享宝箱被取空并因 `remove-when-empty: true` 被移除方块后派发 | 有 `PLAYER`；有事件 `location`（宝箱中心与房间） | 常规全局、目标规则 |
| `on-vein-harvest` | 玩家成功采集副本矿脉后派发 | 有 `PLAYER`；有事件 `location`（矿脉中心与房间）；提供战利品表 ID 与 `regular` 标记 | 常规全局、目标规则 |
| `on-regain-health` | 玩家在副本内恢复生命值时派发 | 有 `PLAYER`；无事件 `location`；**支持 `heal` 修改器** | 常规全局、目标规则 |
| `on-food-level-change` | 玩家在副本内饥饿值变化时派发 | 有 `PLAYER`；无事件 `location`；**支持 `food` 修改器** | 常规全局、目标规则 |
| `on-experience-change` | 玩家在副本内获取经验值变化时派发 | 有 `PLAYER`；无事件 `location`；**支持 `experience` 修改器与 `count: experience`** | 常规全局、目标规则 |
| `on-item-damage` | 玩家在副本内装备或工具消耗耐久时派发 | 有 `PLAYER`；无事件 `location`；提供受损物品（供 `item_type` / `match_item`）；**支持 `item_damage` 修改器** | 常规全局、目标规则 |

---

## 宝箱陷阱专属（1 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 允许挂载位置与禁令 |
| --- | --- | --- | --- |
| `on-chest-trap` | 玩家开启带有 `trap` 或受 `chest_trap` 词缀影响的宝箱且命中陷阱概率时派发 | 有 `PLAYER`（开箱玩家）；无事件 `location`（`CONTEXT` 回退玩家位置） | **仅限宝箱陷阱引用的 `powers/*.yml`**；档案 `events:`、目标 `powers:`、目标规则**禁止** |

---

## 房间机关流 `on-flow-*`（20 个）

以下 **19 个静态触发器 + 1 类动态信号触发器** 仅用于挂载到 [随机房间事件](../room-events/room-events.md)（`room_events/`）或 [特殊房间](../room-events/special-rooms.md)（`special-rooms`）的独立 `powers/*.yml`。**档案 `events:`、目标 `powers:` 与目标规则一律禁止使用 `on-flow-*`。**

{% hint style="info" %}
在 `on-flow-*` 中，即使触发器本身没有事件 `location`，也可以使用 `location: { target: ROOM, anchor: <POI_ID> }` 或 `room_*` 能力的 `anchor` 字段定位到当前房间内的任意 POI。
{% endhint %}

### 核心机关流程（10 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 备注与约束 |
| --- | --- | --- | --- |
| `on-flow-ready` | 房间构建完成并初始化事件/机关时派发（每房间实例仅触发 1 次） | **无 `PLAYER`**；无事件 `location` | 适合执行 `room_world`（如 `PUSH`/`ACCESS`/`SET`）、`room_objects`、`room_totem` 与 `room_archeology` 初始化 |
| `on-flow-enter` | 玩家踏入该房间范围时派发（若此前被其他锁房事件延后，解封后补发） | 有 `PLAYER`；无事件 `location` | 若需只在首次踏入提示，优先用 `on-flow-first-enter` |
| `on-flow-first-enter` | 该房间首次有玩家踏入时派发（整局仅 1 次） | 有 `PLAYER`；有事件 `location`（玩家踏入位置） | 常用于发送首次进房提示或开场演出 |
| `on-flow-reenter` | 玩家再次进入此前已被访问过的该房间时派发 | 有 `PLAYER`；有事件 `location`（玩家踏入位置） | — |
| `on-flow-interact` | 玩家右键交互该房间注册的控制点（`controls` / 锚点 / 商人 / 悬浮物品）时派发 | 有 `PLAYER`；无事件 `location`（`room_*` 默认 `anchor` 为当前交互点） | **`room_key` 与 `room_trade` 仅在此触发器下生效** |
| `on-flow-noise` | 房间内活跃玩家产生游戏振动（脚步、落地、游泳、开箱、射箭等；**蹲行移动与蹲行落地忽略**）时派发 | 有 `PLAYER`；无事件 `location` | 常用于潜行试炼与警戒机关 |
| `on-flow-tick` | 房间事件激活期间周期性派发 | **可能有 `PLAYER`**（引导者或房内活跃玩家，房内无人时为 `null`）；无事件 `location` | **`room_presence` 仅在此触发器下生效**；常配合 `room_check: expired/ready` |
| `on-flow-kill` | 该房间内绑定或所属遭遇的怪物被击杀时派发 | **无 `PLAYER`**；无事件 `location`（提供击杀所属遭遇组供 `room_check` 判定） | 配合 `room_count`、`own-encounter` / `encounter-finished` 使用 |
| `on-flow-loot` | 房间内与机关关联的战利品点被开启或结算时派发 | 有 `PLAYER`；无事件 `location`（提供交互点 `point`） | — |
| `on-flow-interrupt` | 房间机关因引导中断、玩家离房或管理员 `/dungeon admin endevent` 被中断/重置时派发 | **可能有 `PLAYER`**（原引导者或离房玩家，可能为 `null`）；无事件 `location` | — |

### 房间内战利品、矿脉、玩家状态与结算联动（9 个）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 备注与约束 |
| --- | --- | --- | --- |
| `on-flow-loot-empty` | 该房间内的共享宝箱容器被取空并关闭时派发 | 有 `PLAYER`；有事件 `location`（宝箱中心，附带宝箱 POI ID） | — |
| `on-flow-loot-removed` | 该房间内的共享宝箱因取空并开启 `remove-when-empty` 被移除方块后派发 | 有 `PLAYER`；有事件 `location`（宝箱中心，附带宝箱 POI ID） | — |
| `on-flow-vein-harvest` | 该房间内的矿脉被玩家成功采集后派发 | 有 `PLAYER`；有事件 `location`（矿脉中心，附带矿脉 POI ID） | — |
| `on-flow-player-downed` | 玩家在该房间内进入倒地状态时派发 | 有 `PLAYER`；有事件 `location`（倒地原地） | `room_actions(scope: PLAYER)` 可正常送达 |
| `on-flow-player-spectate` | 玩家在该房间内转为旁观视角时派发 | 有 `PLAYER`；无事件 `location` | `room_actions(scope: PLAYER)` 与 `room_players(SPECTATE)` 可用 |
| `on-flow-player-revive` | 玩家在该房间内被复活时派发 | 有 `PLAYER`；有事件 `location`（复活目的地） | `room_actions(scope: PLAYER)` 可正常送达 |
| `on-flow-extraction-interrupt` | 玩家在该房间内的撤离读条被打断时派发 | 有 `PLAYER`；有事件 `location`（撤离原点） | — |
| `on-flow-run-complete` | 副本通关结算时向处于该房间的 `FINALIZING` 玩家派发 | 有 `PLAYER`；无事件 `location` | `room_actions(scope: PLAYER)` 在此触发器下仍可正常送达 |
| `on-flow-run-fail` | 副本失败结算时向处于该房间的 `FINALIZING` 玩家派发 | 有 `PLAYER`；无事件 `location` | `room_actions(scope: PLAYER)` 在此触发器下仍可正常送达 |

### 跨房间动态信号（1 类）

| 触发器键 | 何时派发 | 上下文（`PLAYER` / `location`） | 备注与约束 |
| --- | --- | --- | --- |
| `on-flow-signal-<名称>` | 收到同房间或本局其他房间通过 `room_notify` 发送的命名信号时派发 | **可能有 `PLAYER`**（若发送方有有效活跃玩家则透传，否则为 `null`）；无事件 `location` | `<名称>` 须匹配 `[a-z0-9_-]{1,32}`；内置环路保护：单条信号链内同一房间对同一信号仅执行 1 次，单链最多投递 256 个节点 |

---

## 相关页面

* [Power 挂载、触发与执行顺序](README.md)
* [选择器、条件与事件修改器](conditions-and-modifiers.md)
* [通用能力参考](abilities.md)
* [房间流程、交互与战斗能力](room-abilities.md)
* [房间高级控制能力](room-advanced-abilities.md)
