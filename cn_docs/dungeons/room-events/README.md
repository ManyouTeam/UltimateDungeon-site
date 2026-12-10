# 🎲房间事件与特殊房间

UltimateDungeon 通过三层协作配置，实现无需硬编码的各类房间解谜、潜行陷阱、限时挑战、守门封锁、推箱子、多人站位机关与房间商店：

| 机制模块 | 配置位置 | 作用定位 | 典型用途 |
| --- | --- | --- | --- |
| **随机房间事件** | `room_events/<事件ID>.yml` + 档案 `room-events:` 池 | **可复用、按局随机抽取**的房间事件，自动匹配符合 `rooms` / `tags` 与 POI 标签的普通房间 | 恢复信标、潜行回响伏击、限时赏金、蒸汽喷发、上升气流、沙漏加时 |
| **特殊房间** | 档案 `profiles/<ID>.yml` 中的 `special-rooms:` | **绑定到固定房间模板**的专属机关房，支持村民商人、悬浮物品控制点、专属刷怪点与前置探索解锁 | 守望者圣殿、竞技场 Boss 战、音钟解谜、隐藏走私室、盐墓钥匙房、深井行商 |
| **房间流 Power** | `powers/<PowerID>.yml`（`on-flow-*` + 24 种 `room_*` 能力） | 驱动上述两种机制的**底层行为逻辑**，负责阶段切换、计时器、门洞封锁、刷怪、交易、粒子/音效与世界方块改造 | 监听进房、交互、噪音、击杀、计时与房间信号，执行完整状态机 |

---

## 三者如何协作

1. **房间模板（`.droom.json`）提供物理锚点**：在房间内放置 `altar`（控制点）、`loot`（奖励箱）、`mob`（刷怪点）等 POI，详见 [兴趣点、部件与模板标签](../rooms/pois-and-parts.md)。
   * 随机房间事件依赖 `room_event_anchor` / `room_event_reward` POI 标签自动绑定。
   * 特殊房间直接在档案 `special-rooms.<房间模板ID>` 中按 POI ID 精确指定 `controls`、`reward`、`spawns` 等。
2. **房间事件或特殊房间定义“配置参数”**：声明绑定的 `power`、控制点、奖励箱、遭遇表、默认时长、锁房聚集点与 BossBar 任务文案（`task-title` / `task-display`）。
3. **Power（`on-flow-*`）执行“动态逻辑”**：房间构建完成、玩家进入/交互/发出声音、怪物被击杀或房间计时到达时，触发对应的 `on-flow-*` 触发器并执行 `room_*` 房间能力。

---

## 本专题页面导航

* [随机房间事件（`room_events/`）](room-events.md)：完整的 22 个事件字段、档案 `room-events:` 抽取池规则、`lock-room` 锁房、BossBar 房间状态条与实战示例
* [特殊房间（`special-rooms`）](special-rooms.md)：固定特殊房间完整字段、村民商人（`merchant-controls`）、悬浮物品控制点（`item-controls`）、前置探索与全部校验约束
* [房间流能力参考（`room_*`）](../powers/room-abilities.md)：全部 24 种 `room_*` 房间能力详解
* [Power、触发器与计数机制](../powers/README.md)：全部 53 个内置触发器（含 20 种 `on-flow-*` 房间流触发器）与位置选择器
