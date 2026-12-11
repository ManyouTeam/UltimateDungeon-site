# ⚙️房间流程、交互与战斗能力（22 种基础 `room_*`）

本页详细列出 **22 种基础 `room_*` 房间能力**，用于驱动 [随机房间事件](../room-events/room-events.md)（`room_events/`）与 [特殊房间](../room-events/special-rooms.md)（`special-rooms`）。

另外 4 种高级控制能力（`room_players`、`room_world`、`room_objects`、`room_control`）已拆分为操作层详解，请参阅 [房间高级控制能力](room-advanced-abilities.md)。

{% hint style="info" %}
**作用域限制**：所有 `room_*` 能力**仅可在 `on-flow-*` 触发器下使用**（在档案 `events:`、目标 `powers:` 或非 `on-flow-*` 触发器中使用会在加载时报错）。支持 `anchor` 字段的能力默认取当前交互控制点或事件主锚点 POI，也可显式指定房间模板中的任意 POI ID。
{% endhint %}

---

## 阶段、计时、进度与流程控制（8 种）

### 1. `room_stage`

切换房间事件当前阶段；阶段切换时会自动清理当前房间进行中的站位拼图缓存。若目标 `stage` 与房间配置的 `lock-room.stage` 匹配，立即锁定房间出口并保持锁房直到 `room_finish` 或 `room_reset`。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `stage` | 字符串 | 是 | 无 | 目标阶段名（匹配 `[a-z0-9_-]{1,32}`，可在 `room_check` 中用 `stage:<名>` 判断） |
| `label` | 字符串 | 否 | `null` | 覆盖控制点上方的当前悬浮标签文本 |

```yaml
arm:
  type: room_stage
  stage: armed
  label: '&e机关已就绪，请拉动释放杆'
```

### 2. `room_step`

使当前房间顺序机关进度 `progress` 加 `1`，并可选覆盖已完成步骤控制点的悬浮文案。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `label` | 字符串 | 否 | `null` | 已完成控制点显示的悬浮标签（如 `'&a✓ 节点已充能'`） |

```yaml
advance:
  type: room_step
  label: '&a✓ 节点已充能'
```

### 3. `room_count`

使当前房间事件击杀计数器 `kills` 加 `1`（通常配合 `on-flow-kill` 与 `room_check: kill-target` 使用）。无专用字段。

```yaml
count_kill:
  type: room_count
```

### 4. `room_timer`

设定房间事件的时间锚点：`ready: false`（默认）设定过期截止时间 `deadline`（供 `room_check: expired`、`room_actions` 的 `{remaining_seconds}` 与 `task-display` 的 `{seconds}` 读取）；`ready: true` 设定准备就绪时间 `readyAt`（供 `room_check: ready` 检查）。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `seconds` | 整数 | 否 | 读取事件 `seconds` / 特殊房间 `time-seconds` | 基础秒数（`1 ~ 600`） |
| `offset` | 整数 | 否 | `0` | 额外偏移秒数（`0 ~ 120`），总时长为 `seconds + offset` |
| `ready` | 布尔 | 否 | `false` | `false` 写入 `deadline`，`true` 写入 `readyAt` |

```yaml
start_countdown:
  type: room_timer
  seconds: 30
  offset: 5
  ready: false
```

### 5. `room_channel`

记录当前触发交互的玩家为房间引导者（`channeler`）并保存其坐标原点（`channelOrigin`），用于后续移动/中断判定。无专用字段。

```yaml
begin_channel:
  type: room_channel
```

### 6. `room_finish`

结算完成当前房间事件：将阶段置为 `complete`，按参数决定是否解锁奖励箱、解除锁房封锁与清理残留事件怪物。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `label` | 字符串 | 否 | `null` | 完成后控制点的新悬浮标签 |
| `unlock` | 布尔 | 否 | `false` | 设为 `true` 时解锁当前房间的 `reward` 奖励箱 |
| `keep-encounter` | 布尔 | 否 | `false` | `false` 时自动清理该事件未消灭的剩余怪物，设为 `true` 则保留 |
| `reward-ui` | 字符串 | 否 | 无 | `'flipcard:<ID>'` 或 `'spintowin:<ID>'`。房间首次完成时，为当时在场且活跃的队员登记一次开界面机会；成功出本并恢复背包后才打开，详见[通关与房间奖励界面](../loot-and-keys/reward-menus.md)。 |

```yaml
complete_room:
  type: room_finish
  label: '&a✓ 机关已破解'
  unlock: true
  keep-encounter: false
```

### 7. `room_reset`

将当前房间机关重置回初始可重新触发状态，清空顺序进度与所有通过 `room_world` / `room_objects` 创建的临时方块与场景对象。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `label` | 字符串 | 否 | `null` | 重置后控制点显示的悬浮标签 |
| `unlock` | 布尔 | 否 | `false` | 是否解锁奖励箱 |
| `keep-encounter` | 布尔 | 否 | `false` | 是否保留已刷出的遭遇怪物 |

```yaml
reset_puzzle:
  type: room_reset
  label: '&e右键重新开始试炼'
  unlock: false
```

### 8. `room_notify`

发送命名信号，触发监听 `on-flow-signal-<signal>` 的房间 Power。内置环路保护：同一信号链中同一房间对同一信号仅执行一次，单链最多投递 256 个节点。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `signal` | 字符串 | 是 | 无 | 信号名称（匹配 `[a-z0-9_-]{1,32}`），接收端使用 `on-flow-signal-<signal>` |
| `scope` | 字符串 | 否 | `ROOM` | `ROOM`（仅当前房间接收）或 `RUN`（广播至本局所有已就绪且监听该信号的房间） |

```yaml
broadcast_arm:
  type: room_notify
  signal: furnace-arm
  scope: RUN
```

---

## 通行封锁、钥匙、交易、站位、图腾与考古（7 种）

### 9. `room_close_passage`

临时封堵当前**叶子房间**的指定连接器门洞（用铁栏杆封住孔洞）。仅当房间符合叶子房条件且门洞此前未被封堵、孔洞内无实体阻挡时才会成功封堵并执行 `then`；否则执行 `else`。（若需要在非叶子房任意切换连接器开关，请使用 [room_world: CONNECTOR](room-advanced-abilities.md#7-connector动态开关房间连接器)。）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `connector` | 字符串 | 是 | 无 | 目标连接器 ID（匹配 `[a-z0-9_:-]{1,64}`） |
| `then` | 能力节 | 是 | 无 | 成功封堵门洞后执行的子能力 |
| `else` | 能力节 | 否 | 空 | 不可封堵时执行的子能力 |

```yaml
seal_exit:
  type: room_close_passage
  connector: north
  then:
    warn:
      type: room_message
      message: '&c北侧通道已被封锁！'
      room: true
```

### 10. `room_open_passage`

立即解除当前房间所有通过 `room_close_passage` 或 `room_key` 封堵的连接器门洞。无专用字段。

```yaml
unseal_exit:
  type: room_open_passage
```

### 11. `room_key`

**仅在 `on-flow-interact` 中生效**：校验玩家主手是否持有匹配的副本钥匙（检查材质、`key-id` 及本局 PDC 标记），未消耗过钥匙时扣除 1 枚钥匙并执行 `then`；校验失败或已解锁时执行 `else`。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `key` | 字符串 | 是 | 无 | 钥匙物品 Bukkit `Material`（如 `TRIPWIRE_HOOK`） |
| `key-id` | 字符串 | 否 | `null` | 匹配的钥匙 ID（匹配 `[a-z0-9_-]{1,64}`，须与战利品表或 `room_control: ITEM` 的 `key-id` 一致） |
| `run-loot` | 布尔 | 否 | `true` | 是否强制校验物品必须来自本局战利品（防自带同名物品绕过） |
| `connector` | 字符串 | 否 | `null` | 关联连接器 ID；若指定，消耗钥匙前需确认该连接器可闭锁 |
| `then` | 能力节 | 是 | 无 | 验匙并消耗成功后执行的子能力 |
| `else` | 能力节 | 否 | 空 | 验匙失败时执行的子能力 |

```yaml
unlock_crypt:
  type: room_key
  key: TRIPWIRE_HOOK
  key-id: mossdeep-crypt
  run-loot: true
  then:
    finish:
      type: room_finish
      unlock: true
  else:
    deny:
      type: room_message
      message: '&c需要盐墓钥匙才能开启这道门锁！'
```

---

### 12. `room_trade`

**仅在 `on-flow-interact`（且房间未处于 `complete` 阶段）中生效**。支持两种互斥模式：
* **虚拟商人商店模式（`offers`）**：打开原版村民交易界面，支持双材料花费、固定物品或战利品表产出、单配方限购、经验奖励、本局战利品限制、`rolls` 随机抽选以及难度/楼层深度过滤。
* **经典直换模式（`material` + `amount` + `table`）**：直接从触发玩家背包原子性扣除指定数量的本局战利品材料并发放战利品表回报。

完整字段参考、抽取规则与实战示例请参阅 [地牢虚拟商人（`room_trade`）](room-trade.md)。

---

### 13. `room_presence`

**仅在 `on-flow-tick` 中生效**：实时检测房间内多个指定 POI 站位点是否同时被指定数量的在线存活（非旁观）玩家占满，并连续维持 `seconds` 秒后触发 `then`（所有区域人数之和须在 `1 ~ 4` 之间）。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `zones` | 映射节 | 是 | 无 | `<POI_ID>: <所需人数(1~4)>`，总需求人数 `1 ~ 4` |
| `seconds` | 整数 | 是 | 无 | 所有区域同时满足人数需持续保持的秒数（`1 ~ 600`） |
| `radius` | 小数 | 否 | `1.0` | 每个站位 POI 中心的判定半径（`0.25 ~ 4.0` 格） |
| `then` | 能力节 | 是 | 无 | 站位读秒完成后执行的子能力 |

```yaml
coop_plates:
  type: room_presence
  zones:
    plate_left: 1
    plate_right: 1
  radius: 1.25
  seconds: 3
  then:
    open:
      type: room_finish
      unlock: true
```

### 14. `room_totem`

仅限 `on-flow-ready`。在禁建地牢房间内注册一座 MythicTotem 图腾祭坛；当所有 `slots` 方块均按配方摆好并匹配通过时，触发同 Power 内的 `on-flow-signal-<signal>`（每局每个房间实例仅可激活一次）。需安装 **MythicTotem**。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `totem` | 映射节或字符串 | 是 | 无 | 写映射节时内联配置 `mode`、`layout`（或三维 `layouts` 与可选 `core-blocks`）与 `explains`，由 UD 通过 `ExternalTotemManager` 注册；写字符串时引用 MythicTotem 本地加载的被动原版 `BlockPlaceEvent` 配方 ID |
| `signal` | 字符串 | 是 | 无 | 激活后派发的信号名，对应同 Power 内的 `on-flow-signal-<signal>` |
| `slots` | 映射节 | 是 | 无 | `1 ~ 64` 个互不重复的非实体 `anchor` POI ID 到实心、非下落的原版方块材质的映射，需与 `totem` 结构一致 |

完整示例与方块保护规则请参阅 [在禁建地牢里搭图腾](mythic-totem.md)。

### 15. `room_archeology`

仅限 `on-flow-ready`。在位于空格的非实体 `anchor` POI 处放置一个已禁用重生的 **CustomArcheology** 考古方块，支持破坏/爆炸保护与单次发掘带出。需安装配套 **CustomArcheology 2.3.1** 构建及 **PacketEvents**。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `anchor` | 字符串 | 是 | 无 | 位于空格的非实体 `anchor` POI ID |
| `block` | 字符串 | 是 | 无 | CustomArcheology 中已禁用重生的考古方块 ID |

完整配置步骤、跨服部署与保护规则请参阅 [CustomArcheology 考古发掘（`room_archeology`）](custom-archeology.md)。

---

## 战斗、伤害、药水、提示与动作（7 种）

### 16. `room_spawn`

按当前房间事件或特殊房间配置的 `encounter` 与 `spawns` 刷怪点生成波次怪物（若当前已生成过未结束的遭遇则跳过）。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `seed` | 字符串 | 否 | `"room-flow"` | 特殊房间刷怪使用的随机种子盐 |
| `count-uncredited-deaths` | 布尔 | 否 | `false` | 开启后，地形或机关造成的非玩家击杀死亡也计入清波；实体因卸载/钻地等消失仍会补刷。不触发 `on-flow-kill`，也不发放击杀奖励 |

```yaml
spawn_wave:
  type: room_spawn
  seed: forge-trial
  count-uncredited-deaths: true
```

### 17. `room_damage`

对指定锚点半径范围内的所有在场活跃玩家造成伤害，并按是否命中分别发送消息。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `amount` | 小数 | 否 | `0` | 基础伤害值（`0 ~ 100`） |
| `radius` | 小数 | 否 | 读取事件 `radius` | 伤害判定半径（`1 ~ 32` 格） |
| `scale-difficulty` | 布尔 | 否 | `false` | 设为 `true` 时最终伤害额外 `+ 当前副本难度` |
| `anchor` | 字符串 | 否 | 主锚点 | 伤害中心 POI ID |
| `hit-message` / `miss-message` | 字符串 | 否 | `null` | 命中玩家 / 未命中玩家各自收到的提示（支持 `{lang:...}`） |

### 18. `room_effect`

为房间内所有当前在场活跃玩家施加原版药水效果。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `effect` | 字符串 | 是 | 无 | 原版药水 `NamespacedKey`（如 `minecraft:speed`、`minecraft:weakness`） |
| `seconds` | 整数 | 否 | 读取事件 `seconds` | 持续秒数（`1 ~ 600`） |
| `amplifier` | 整数 | 否 | `0` | 药水等级索引（`0 ~ 10`，`0` 为 I 级） |

### 19. `room_message`

向触发玩家或全房在场玩家发送状态提示消息，`message` 与 `key` 必须且只能配置其中一项。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `message` | 字符串 | 二选一 | 无 | 直接发送的文本（支持颜色代码与 `{lang:...}`） |
| `key` | 字符串 | 二选一 | 无 | 语言文件中的系统键名 |
| `room` | 布尔 | 否 | `false` | `false` 仅发给触发玩家；`true` 广播给房间内所有在场活跃玩家 |
| `sequence` | 布尔 | 否 | `false` | `true` 时 `{target}` 取顺序控制点总数，否则取 `kill-target` |

可用占位符：
* `{seconds}`：**房间事件/特殊房间配置的总时长秒数**（非剩余倒计时；剩余倒计时请用 `room_actions` 的 `{remaining_seconds}`）。
* `{step}`：当前交互控制点序号（1 起）。
* `{progress}`：顺序机关已完成步数。
* `{kills}`：当前累计击杀数。
* `{target}`：目标数（受 `sequence` 控制）。
* `{missing}`：缺失的前置探索房间标签列表。

### 20. `room_sound` & 21. `room_particle`

在房间指定锚点播放音效或生成无额外数据的粒子：

| 类型 | 必填字段 | 可选字段与默认值 |
| --- | --- | --- |
| `room_sound` | `sound`（命名空间音效键，如 `minecraft:block.bell.use`） | `volume: 1.0`（`0 ~ 5`）、`pitch: 1.0`（`0 ~ 2`）、`anchor` |
| `room_particle` | `particle`（无额外数据的 Bukkit `Particle` 枚举）、`count`（`1 ~ 100`） | `x` / `y` / `z` / `speed`（`0 ~ 12`，默认 `0`）、`radius-spread`（布尔，开启时扩散取事件半径一半）、`anchor` |

### 22. `room_actions`

对指定作用域内的玩家批量执行通用 [动作格式](../../format/action-format.md)（仅允许 9 种安全动作：`message`、`action_bar`、`title`、`sound`、`particle`、`effect`、`player_command`、`console_command`、`op_command`）。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `scope` | 字符串 | 否 | `PLAYER` | `PLAYER`（触发者）、`ROOM`（房间内活跃玩家）、`RUN`（全副本活跃玩家） |
| `countdown` | 字符串 | 否 | 无 | 倒计时节流 ID（匹配 `[a-z0-9_-]{1,32}`）；同一房间内相同 ID 对每位玩家每个剩余秒数仅执行一次，剩余秒数为 `0` 时跳过 |
| `actions` | 动作节 | 是 | 无 | `1 ~ 8` 条动作条目 |

* **动态剩余秒数（`{remaining_seconds}`）**：可用于所有动作文本（含 `title.sub-title`），读取 `room_timer` 截止前的剩余秒数（向上取整；未启动或已到期为 `0`）。
* **生命周期送达例外**：在 `on-flow-player-*` 与 `on-flow-run-*` 触发器下，若 `scope: PLAYER`，即使玩家处于倒地/旁观或副本已进入结算，动作仍会正常送达给触发玩家。

---

## 下一步：高级控制能力

如需对玩家检查点/生命/复活/旁观/传送、世界方块/移动平台/推箱/权限/叠模板/连接器、全息字/BossBar/常加载区块/NPC 以及状态/难度/发物品/个人奖励箱/MythicMobs 技能进行精细控制，请继续阅读：

* [房间高级控制能力（`room_players` / `room_world` / `room_objects` / `room_control` 操作层详解）](room-advanced-abilities.md)
* [随机房间事件（`room_events/`）](../room-events/room-events.md)
* [特殊房间（`special-rooms`）](../room-events/special-rooms.md)
