# 🏛️特殊房间（`special-rooms`）

在地牢档案（`profiles/<ID>.yml`）的 `special-rooms.<房间模板ID>` 节下，可以为特定固定房间模板绑定专属机关流、锁房 Boss 战、村民商人（`merchant-controls`）、悬浮物品交互点（`item-controls`）或前置探索解锁条件。

与 `room_events/` 的随机抽取不同，**特殊房间直接绑定到具体的房间模板 ID**——只要该模板被地牢布局选中生成，就一定会挂载这里定义的专属机制。

---

## 真实配置示例（来自内置 `mossdeep.yml`）

```yaml
special-rooms:
  # 示例 1：悬浮物品交互点 + 锁房多波 Boss 战
  mossdeep_arena:
    power: mossdeep_boss
    task-title: '{lang:room-task.arena}'
    task-display:
      wave-active: '{lang:room-task.arena-wave}'
      wave-break: '{lang:room-task.arena-break}'
    controls:
      - horn
    item-controls:
      horn: goat_horn
    spawns:
      - watch
    reward: store
    encounter: mossdeep_raiders
    label: '{lang:mossdeep.horn}'
    lock-room:
      stage: fighting
      gather-point: horn

  # 示例 2：村民商人控制点
  mossdeep_exchange:
    power: mossdeep_trade
    task-title: '{lang:room-task.trade}'
    controls:
      - counter
    merchant-controls:
      counter: minecraft:toolsmith
    label: '{lang:mossdeep.trade-counter}'

  # 示例 3：随机顺序多控制点解谜
  mossdeep_chimes:
    power: mossdeep_chimes
    task-title: '{lang:room-task.chimes}'
    task-display:
      stages:
        sequence: '{lang:room-task.chimes-sequence}'
    controls:
      - bass
      - tenor
      - alto
    reward: store
    shuffle: true
    label: '{lang:special-room.label-rune}'
    time-seconds: 35

  # 示例 4：前置房间探索解锁 + 提前预览状态
  mossdeep_smugglers:
    power: mossdeep_hideout
    task-title: '{lang:room-task.hideout}'
    reward: store
    requires-visits:
      - mill
    preview-ready: true
```

{% hint style="danger" %}
**`merchant-controls` 与 `item-controls` 的值必须严格小写！**
两者在加载时都会先通过 ID 正则 `[a-z0-9_:-]{1,64}` 校验：
* 正确写法：`counter: minecraft:toolsmith`（或 `toolsmith`）、`horn: goat_horn`
* **错误写法**：`counter: ARMORER`、`horn: GOLD_INGOT` —— 包含大写字母会直接报错 `Expected an ID at ...` 导致档案加载失败！
{% endhint %}

---

## `special-rooms.<房间模板ID>` 完整字段表（共 17 个有效字段）

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- | --- |
| `power` | 字符串 | 是 | 无 | 驱动该特殊房间的 Power ID（来自 `powers/*.yml`，使用 `on-flow-*` 与 `room_*` 能力） |
| `label` | 字符串 | 否 | `null` | 控制点上方初始悬浮标签文本（支持 `{lang:...}`） |
| `task-title` | 单行字符串 | 否 | `""` | 房间默认任务提示（不可含换行，供 `{dungeon_room_task}` 渲染，不影响控制点 `label`） |
| `task-display` | 映射节 | 否 | 空 | 按波次或阶段动态覆盖 `task-title`，详见下方「房间状态条」 |
| `controls` | 字符串列表 | 否 | 空 | 控制点 POI ID 列表；**填写时须为 `1 ~ 8` 个不重复 ID**，对应 POI 须为 `altar` 类型 |
| `merchant-controls` | 映射节 | 否 | 空 | `<controlID>: <小写职业ID>`（如 `counter: minecraft:toolsmith`），在无物理方块的 `altar` POI 上生成静止无敌村民商人，右键触发 `on-flow-interact` |
| `item-controls` | 映射节 | 否 | 空 | `<controlID>: <小写物品材质ID>`（如 `horn: goat_horn`），在无物理方块的 `altar` POI 上生成悬浮物品交互模型，右键触发 `on-flow-interact`（进入 `complete` 阶段后自动隐藏） |
| `reward` | 字符串 | 否 | `null` | 特殊房间奖励箱 POI ID（须为带物理方块且槽位族为 `CHEST` 的 `loot` POI） |
| `spawns` | 字符串列表 | 否 | 空 | 特殊房间专属刷怪点 POI ID 列表；**填写时须为 `1 ~ 8` 个不重复 `mob` POI ID** |
| `encounter` | 字符串 | 否 | `null` | 调用 `room_spawn` 时使用的遭遇表 ID |
| `time-seconds` | 整数 | 否 | `30` | 特殊房间默认计时秒数（`1 ~ 600`），供 `room_timer`、`room_effect` 与 `room_message` 的 `{seconds}` 读取 |
| `shuffle` | 布尔 | 否 | `false` | 使用多个 `controls` 顺序机关时，是否每局随机打乱顺序 |
| `kill-target` | 整数 | 否 | `0` | 击杀目标数（`0 ~ 64`） |
| `requires-visits` | 字符串列表 | 否 | 空 | 前置探索要求房间标签列表；**填写时须为 `1 ~ 8` 个不重复 ID** |
| `count-normal-kills` | 布尔 | 否 | `false` | 是否将本房间内普通 `mob` POI 的击杀也计入 `kill-target` |
| `preview-ready` | 布尔 | 否 | `false` | 是否在未正式激活前根据当前击杀数与 `requires-visits` 提前在奖励箱悬浮标签上显示已解锁状态 |
| `lock-room` | 映射节 | 否 | 空 | 锁房机制配置：`stage`、`gather-point`、可选 `gather-message` |

---

## 全部校验约束（加载期强校验）

为避免生成出无法完成或实体悬空错位的地牢，`SpecialRoomDefinition` 在加载档案时会执行以下严格校验，违反任意一条都会阻止档案加载：

1. **房间模板归属**：
   * `<房间模板ID>` 必须存在于档案 `layout.rooms` 列表中，且**不能是 `layout.start-template`（起点房间）**。
   * 特殊房间不会参与普通随机房间事件（`room-events.pool`）的抽取。
2. **列表数量上限**：
   * `controls`、`spawns`、`requires-visits` 一旦配置，各自都必须包含 **`1 ~ 8` 个不重复 ID**（不能留空列表 `[]`，也不能超过 8 个）。
3. **奖励箱 POI（`reward`）约束**：
   * 必须是 `type: "loot"`、**带有物理方块（`block != null`）**，且该方块槽位契约的 `family` 必须为 **`CHEST`**（普通无方块战利品点或非箱子类槽位会报错）。
4. **控制点 POI（`controls` / `merchant-controls` / `item-controls`）约束**：
   * `merchant-controls` 和 `item-controls` 中声明的所有 `<controlID>` 都必须先在 `controls` 列表中注册。
   * `merchant-controls` 与 `item-controls` **不可共享同一个 `controlID`**。
   * 普通 `controls` POI 必须是 `altar` 类型且**带有物理方块（`block != null`）**。
   * **`merchant-controls` POI** 必须是 `altar` 类型、**无物理方块（`block == null`）**，且 **`position` 必须等于 `accessPoint`**（保证村民正好站在可交互格上）；职业 ID 必须为小写且能在 `Registry.VILLAGER_PROFESSION` 中解析。
   * **`item-controls` POI** 必须是 `altar` 类型、**无物理方块（`block == null`）**；物品材质必须为小写且为非空气的合法物品（`material.isItem() && !material.isAir()`）。
5. **刷怪点与击杀目标约束**：
   * 若配置了 `encounter`，则 `spawns` 不可为空，且 `kill-target` 不能超过 `encounter.count * encounter.waves * spawns.size()`。
   * 若开启 `count-normal-kills: true` 且 `kill-target > 0`，房间内必须存在普通 `mob` POI，且该房间保底必刷的普通遭遇总怪数（排除目标点、随机事件点及概率 `< 100` 的点）必须 `>= kill-target`。
6. **禁止与主目标、随机事件及 `room-bindings` 冲突**：
   * `reward`、`controls`、`spawns` 引用的任何 POI 都**不能**同时命中地牢主目标（`objective`）。
   * 上述 POI 都**不能**带有 `room_event_anchor` 或 `room_event_reward` 标签。
   * 上述 POI 在 `room-bindings` 中的生成概率 `chance` 必须为 `100`（不可配置 `< 100` 的概率）。
   * `spawns` 中的 POI **不能**在 `room-bindings.pois.<id>.encounter` 中配置普通遭遇覆写。
7. **前置探索标签（`requires-visits`）**：
   * 列表中的每个房间标签都必须在档案 `layout.rooms` 的**其他房间模板**（排除当前特殊房间自身）中至少出现一次。
8. **锁房聚集点（`lock-room.gather-point`）**：
   * 必须是房间内部保留区内的有效 POI，且其 `accessPoint` 不能落在任何连接器门洞（`aperture`）范围内；房间必须至少拥有 1 个连接器。

---

## 锁房机制与房间状态条

特殊房间的 `lock-room` 与 `task-title` / `task-display` 遵循与随机房间事件完全一致的格式和优先级：

* **`lock-room`**：包含 `stage`（`[a-z0-9_-]{1,32}` 且非 `idle`/`complete`）、`gather-point`（内部 POI ID）与可选单行 `gather-message`（`<= 256` 字符）。当 Power 执行 `room_stage` 切换到 `lock-room.stage` 时自动封锁出口，直到 `room_finish` 或 `room_reset` 解锁。
* **`task-display`**：支持 `wave-active`、`wave-break` 与 `stages.<阶段名>`（阶段名非 `complete`），在档案 BossBar 渲染 `{dungeon_room_task}` 时自动刷新。
* **可用占位符**：`{wave}`、`{waves}`、`{remaining}`、`{next_wave}`、`{next_wave_seconds}`、`{room_remaining}`、`{seconds}`（**当前房间计时器剩余秒数**）、`{kills}`、`{kill_target}`、`{progress}`、`{steps}`。

---

## 相关页面

* [随机房间事件（`room_events/`）](room-events.md)
* [房间流能力参考（`room_*`）](../powers/room-abilities.md)
* [兴趣点、部件与模板标签](../rooms/pois-and-parts.md)
