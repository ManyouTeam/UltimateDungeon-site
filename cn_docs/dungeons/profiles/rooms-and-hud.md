# 🧩房间绑定、内联事件与 HUD

本页覆盖档案中的运行时演出与房间级定制：`start-actions`、`powers`、`events`、`boss_bar`、`hud` / `room-names` / `district-names`、`room-bindings`（含 `clear-display` 与 `combat-barriers`），以及 `room-events` / `special-rooms` 入口。

---

## 开局动作、全局 Power 与内联事件

* **`start-actions`**：每位队员传送进入副本时执行一次的通用[动作格式](../../format/action-format.md)。
* **`powers`（常驻挂载）**：填写来自 `powers/*.yml` 的 Power ID 列表（例如 `[mossdeep_ambient]`），整局副本期间常驻挂载并可在多个档案间复用。
* **`events`（档案级内联）**：直接在当前档案中内联编写副本级触发器与能力，结构与 `powers/*.yml` 的 `powers:` 节一致，适合仅服务于本档案的 BossBar 刷新与进房提示：
  * 支持可选控制项：`variables`（初始化变量）、`enabled`（布尔开关）、`limit.random`（触发概率 `0.0 ~ 1.0`）。
  * 支持全部副本级与玩家级触发器（如 `on-run-start`、`on-room-enter`、`on-room-first-enter`、`on-room-reenter`、`on-room-discovered`、`on-floor-enter`、`on-mob-kill`、`on-room-clear`、`on-vein-harvest`、`on-loot-open`、`on-loot-empty`、`on-loot-removed`、`on-extraction-start`、`on-extraction-interrupt`、`on-player-death`、`on-player-respawn`、`on-player-spectate`、`on-run-tick` 等），**不可使用房间专属的 `on-flow-*` 与宝箱陷阱专属的 `on-chest-trap`**。
  * 完整触发器列表见[触发器参考](../powers/triggers.md)，全部能力与 BossBar 用法见[能力参考](../powers/abilities.md)与[Power 系统概览](../powers/README.md)。

### 实战示例：双 BossBar（含小地图）+ 进房提示

以下写法与内置 `greyward.yml` / `mossdeep.yml` 一致：通过 `events.on-run-start` 创建主任务条与房间任务条，通过 `events.on-room-enter` 发送进房提示：

```yaml
start-actions:
  welcome:
    type: sound
    sound: minecraft:entity.ender_dragon.growl
    volume: 0.6
    pitch: 1.2

events:
  on-room-enter:
    abilities:
      room-name:
        type: send_message
        message: '{lang:dungeon-room-enter}'
  on-player-respawn:
    abilities:
      death-title:
        type: send_message
        message: '{lang:dungeon-death-title}'
  on-run-start:
    abilities:
      objective:
        type: boss_bar
        id: objective
        operation: SET
        title: '{lang:hud.bossbar}{dungeon_minimap}'
        corridor-title: '{lang:hud.bossbar-corridor}{dungeon_minimap}'
        color: YELLOW
        style: SOLID
        progress: time
      room:
        type: boss_bar
        id: room
        title: '{dungeon_room_task}'
        color: BLUE
        style: SOLID
        progress: room_task
```

### `boss_bar` 能力完整字段表

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | **是** | `[a-z0-9_-]{1,32}` | BossBar 通道唯一 ID（可同时展示多条独立 BossBar） |
| `operation` | 字符串 | 否 | `SET`（可选 `SET` / `REMOVE`） | `SET` 创建或更新该 BossBar；`REMOVE` 移除该 BossBar（设为 `REMOVE` 时**仅允许**保留 `id` 与 `operation` 字段） |
| `title` | 单行字符串 | `SET` **必填** | 非空单行 | BossBar 显示标题；支持 `{dungeon_minimap}` 嵌入内置小地图 HUD、支持 `{dungeon_room_task}`（无任务时自动隐藏该条） |
| `corridor-title` | 单行字符串 | 否 | 沿用 `title` | 玩家位于走廊时替换显示的标题（留空字符串可在走廊中隐藏该条） |
| `color` | 字符串 | 否 | `WHITE` | `PINK`、`BLUE`、`RED`、`GREEN`、`YELLOW`、`PURPLE`、`WHITE` |
| `style` | 字符串 | 否 | `SOLID` | `SOLID`、`SEGMENTED_6`、`SEGMENTED_10`、`SEGMENTED_12`、`SEGMENTED_20` |
| `progress` | 字符串 | 否 | `full` | 内置预设，或加引号的数值表达式。 |

房间任务条推荐搭配 `title: '{dungeon_room_task}'` 和 `progress: room_task`：战斗时显示当前波剩余比例，休息时显示下一波倒计时；生存、击杀或机关房则显示剩余时间、剩余击杀目标或已完成的机关步骤。也可固定使用 `wave_remaining`（当前波）或 `room_remaining`（全房间所有波次）。原有的 `time`、`objective`、`full`、`empty` 可继续使用。

```yaml
# 清怪时让进度条正向增长
progress: "1 - {dungeon_wave_remaining} / {dungeon_wave_size}"
# 或直接读取副本范围的 Power 变量
progress: "{var:boss_shield} / 100"
```

可用数值包括 `{dungeon_wave_remaining}`、`{dungeon_wave_size}`、`{dungeon_room_remaining}`、`{dungeon_room_total}`、`{dungeon_room_kills}`、`{dungeon_room_kill_target}`、`{dungeon_room_progress}`、`{dungeon_room_steps}`、`{dungeon_room_seconds}`、`{dungeon_room_total_seconds}` 和 `{dungeon_wave_break_seconds}`。表达式也支持副本范围的 Power 变量和返回数字的 PlaceholderAPI 占位符。结果限制在 0–1；除零、占位符无法解析或返回非数值时显示空条。

---

## HUD 悬浮标签、房间与区域名称（`hud` / `room-names` / `district-names`）

```yaml
hud:
  room-location-corridor: '{lang:hud.room-location-corridor}'
  chest: '{lang:hud.chest}'
  chest-opened: '{lang:hud.chest-opened}'
  extraction: '{lang:hud.extraction}'
  extraction-ready: '{lang:hud.extraction-ready}'

room-names:
  mossdeep_gate: '苔井入口大厅'
  mossdeep_salt_crypt: '盐墓密室'

district-names:
  mossdeep: '苔井矿谷'
```

| 键名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `hud.room-location-corridor` | 字符串 | 玩家位于走廊时 `{dungeon_room}` 占位符的返回值 |
| `hud.chest` | 字符串 | 未开启宝箱上方的默认 `TextDisplay` 悬浮标签 |
| `hud.chest-opened` | 字符串 | 已开启宝箱上方的默认 `TextDisplay` 悬浮标签 |
| `hud.extraction` | 字符串 | 主目标尚未达成时，撤离点上方的悬浮标签 |
| `hud.extraction-ready` | 字符串 | 主目标已达成可通关撤离时，撤离点上方的悬浮标签 |
| `room-names.<模板ID>` | 单行非空字符串 | 为房间模板指定友好名称（供 `{dungeon_room}` 读取） |
| `district-names.<区域标签>` | 单行非空字符串 | 为 `layout.district-tags` 中的区域标签指定友好名称（供 `cake` 目标方位线索读取） |

{% hint style="warning" %}
`hud:` 下**仅存在上述 5 个有效键**。如需实现进入房间、首次探索或发现房间时的文字/标题提示，请在上文 `events.on-room-enter`（或 `on-room-first-enter` / `on-room-discovered`）中使用 `send_message` 能力（详见[触发器参考](../powers/triggers.md)与[能力参考](../powers/abilities.md)）。
{% endhint %}

---

## 房间内容绑定（`room-bindings`）

`room-bindings.<房间模板ID>` 用于精细覆盖指定房间或房间内单个 POI 的刷怪、战利品、概率、清怪依赖、区域清怪进度提示、EnchantedMobs Power 与战斗屏障。

{% hint style="info" %}
**5 级覆盖优先级（从高到低）**：
1. **档案逐 POI 覆盖**：`room-bindings.<房间模板ID>.pois.<POI_ID>`
2. **模板 POI 自带的 `profile`**：房间模板 `.droom.json` 中该 POI 的 `profile` 字段
3. **房间级绑定**：`room-bindings.<房间模板ID>.encounter` / `.loot`
4. **楼层默认**：多层地牢中当前楼层的 `layout.floors.<楼层ID>.encounter` / `.loot`
5. **档案默认**：档案顶层的 `encounter` / `loot.chest`
{% endhint %}

### 1. 房间级字段（`room-bindings.<模板ID>`）

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `encounter` | 字符串 | 覆盖该房间所有 `mob` POI 的默认遭遇表（**仅限非起点房且房间内含至少 1 个 `mob` POI**） |
| `loot` | 字符串 | 覆盖该房间所有 `loot` POI 的默认战利品表（要求房间内含至少 1 个 `loot` POI） |
| `power` / `power-level` | 列表或映射 / 等级 | 为该房间刷出的怪物附加 **EnchantedMobs Power**（详见下方语法） |
| `combat-barriers` | 映射节 | 在房间空通道内生成战斗屏障，清空指定 `mob` POI 后自动解除（详见下方） |
| `pois` | 映射节 | 按 POI ID 单独定制规则（详见下方按 POI 类型严格拆分说明） |

### 2. POI 级字段（`room-bindings.<模板ID>.pois.<POI_ID>`，按类型严格区分）

不同 POI 类型允许配置的字段严格受限，填写不支持的键或留空节都会在加载时报错：

* **`mob` POI（仅限非起点房）**
  * 允许字段：`encounter`、`chance`、`requires-clear`、`clear-display`。
  * `encounter`：覆盖该刷怪点使用的遭遇表 ID。
  * `chance`：`0 ~ 100` 整数，控制本局该点生成的概率（默认 `100`）。
  * `requires-clear`：前置清怪依赖列表，实现同房间内的分阶段/递增刷怪。
  * `clear-display`：将该刷怪点绑定到房间 `floorZones` 区域以展示清怪进度（见下文第 3 节）。
* **`loot` POI（宝箱）**
  * 允许字段：`loot`、`chance`、`requires-clear`。
  * `loot`：覆盖该宝箱使用的战利品表 ID。
  * `chance`：`0 ~ 100` 整数，控制本局该宝箱生成的概率（默认 `100`）。
  * `requires-clear`：前置清怪依赖列表；未清空列表中所有 `mob` POI 前，玩家无法开启该宝箱。
* **`vein` POI（矿脉）**
  * 允许字段：`loot`、`chance`。
  * `loot`：覆盖该矿脉采集掉落的战利品表 ID。
  * `chance`：`0 ~ 100` 整数，控制本局该矿脉生成的概率（默认 `100`）。
  * **严禁配置 `requires-clear`**（配置会直接触发加载报错）。

{% hint style="danger" %}
**`requires-clear` 四项硬性规则（适用于 `mob` POI、`loot` POI 与 `combat-barriers`）**：
1. **允许范围**：仅可写在 `mob` POI、`loot` POI 或 `combat-barriers` 上，**严禁写在 `vein` 矿脉上**。
2. **目标必须为同房 100% 必刷普通 `mob` POI**：列表非空，且每一项都必须是**同一非起点房间内**、`chance` 为 `100`（非概率）的普通 `mob` POI（不可引用 `chance < 100` 的概率点，也不可引用 `special-rooms` 的 `spawns` 点）。
3. **须清空全部波次**：只有当列表中**每一个** `mob` POI 的**所有波次**（all waves）都全部清空后，依赖它的下一波 `mob`、`loot` 宝箱或 `combat-barriers` 才会解锁。
4. **严禁循环依赖**：同房间内的 `requires-clear` 依赖图必须是有向无环图（DAG），不能自依赖或互相成环（否则加载时直接报错 `Circular requires-clear dependencies`）。
{% endhint %}

### 3. 区域清怪进度提示（`clear-display`）

可为 `mob` POI 绑定房间模板中的某个 `floorZones` 区域，玩家身处该区域战斗时在 HUD 显示当前区域的清怪进度，清空后提示解锁信息：

| `clear-display` 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `zone` | 字符串 | **是** | 房间 `.droom.json` 中定义的 `floorZones` ID，**该区域的包围盒必须包含当前 `mob` POI 的坐标**，且同房间内每个 `floorZone` 最多只能绑定 1 个 `clear-display` |
| `label` | 非空字符串 | **是** | 区域名称标签（支持 `{lang:...}`） |
| `progress` | 非空字符串 | **是** | 战斗进行中的进度文本模板（支持 `{lang:...}` 以及 `{stage}`、`{remaining}`、`{total}` 占位符） |
| `completed` | 非空字符串 | 否 | 该 `mob` POI 清空后显示的完成提示文本 |

### 4. 战斗屏障（`combat-barriers.<屏障ID>`）

在房间通道内放置临时方块屏障，待 `requires-clear` 列出的全部 `mob` POI 清空后自动移除：

| 字段 | 类型 | 必填 | 校验规则 |
| :--- | :--- | :--- | :--- |
| `min` | 3 元整数 `[x, y, z]` | **是** | 房间局部坐标最小角（**包含**） |
| `max` | 3 元整数 `[x, y, z]` | **是** | 房间局部坐标最大角（**不包含**，采用半开区间 `[min, max)`） |
| `block` | 字符串 | **是** | 原版方块状态（如 `minecraft:iron_block`、`minecraft:waxed_cut_copper`），**必须是不可交互的完整方块**（`FULL_CUBE` 且 `!isInteractable()`） |
| `requires-clear` | 字符串列表 | **是** | 同房间内非起点房的 100% 必刷普通 `mob` POI ID 列表 |

* **空间与体积限制**：每个屏障必须完全位于房间 `reservedVolumes` 内部、避开所有连接器（`aperture` 与 `insideStand`）和 POI（`position`、`accessPoint`、`occupiedBox`）、**同房间内多个屏障不可互相重叠**、屏障覆盖格在房间编译后必须全是空气，且**单房间所有屏障总方块数之和不得超过 `64` 格**。

### 5. EnchantedMobs `power` 与 `power-level` 写法

支持两种写法（用于 `room-bindings.<模板ID>`）：

1. **列表简写**：
   ```yaml
   power:
     - mossdeep_armor
   power-level: '12~18'   # 支持固定整数 12、区间字符串 '12~18' 或 { min: 12, max: 18 }（min >= 1）
   ```
2. **映射节（支持内联 EnchantedMobs 触发器）**：
   ```yaml
   power:
     powers:
       - mossdeep_armor
     power-level:
       min: 12
       max: 18
     hide-name: true
     on-damage:
       # 标准 EnchantedMobs 触发器配置（同时允许 enabled / hide-name / placeholder / limit）
   ```
   （注意：不能同时在 `room-bindings.<room>.power-level` 与 `room-bindings.<room>.power.power-level` 重复填写 `power-level`。）

### 实战示例：Greyward 钟楼三层闯关（`combat-barriers` + `clear-display` + `requires-clear`）

```yaml
room-bindings:
  greyward_bell_tower:
    combat-barriers:
      gallery_gate:
        min: [9, 10, 3]
        max: [10, 13, 8]
        block: minecraft:waxed_cut_copper
        requires-clear:
          - gate_guard
      bell_chamber_gate:
        min: [12, 20, 15]
        max: [13, 23, 18]
        block: minecraft:waxed_cut_copper
        requires-clear:
          - gallery_crossbows
    pois:
      gate_guard:
        encounter: greyward_tower_guard
        clear-display:
          zone: gatehall
          label: '{lang:greyward-tower.gatehall}'
          progress: '{lang:clear-display.progress}'
          completed: '{lang:greyward-tower.gallery-open}'
      gallery_crossbows:
        encounter: greyward_tower_crossbows
        requires-clear:
          - gate_guard
        clear-display:
          zone: gallery
          label: '{lang:greyward-tower.gallery}'
          progress: '{lang:clear-display.progress}'
          completed: '{lang:greyward-tower.bell-chamber-open}'
      bell_guard:
        encounter: greyward_tower_wardens
        requires-clear:
          - gallery_crossbows
        clear-display:
          zone: bell_chamber
          label: '{lang:greyward-tower.bell-chamber}'
          progress: '{lang:clear-display.progress}'
          completed: '{lang:greyward-tower.vault-open}'
      bell_vault:
        loot: greyward_bell_vault
        requires-clear:
          - bell_guard
```

---

## 随机房间事件（`room-events`）与特殊房间（`special-rooms`）

### 1. `room-events`（从全局 `room_events/` 抽取随机事件）

在档案中声明本局普通房间抽取的随机事件数量、必出类型与候选池：

```yaml
room-events:
  minimum: 2
  maximum: 4
  required-types:
    - ambush
  pool:
    guard_bounty: 3
    orchard_spring: 2
    sculk_echo: 2
```

完整字段与事件定义规范见[随机房间事件](../room-events/room-events.md)。

### 2. `special-rooms`（为指定房间模板绑定专属机关与锁房波次）

```yaml
special-rooms:
  greyward_arena:
    power: greyward_arena_raid
    task-title: '{lang:greyward-arena.task}'
    spawns:
      - western_entry
      - northern_entry
      - eastern_entry
    encounter: greyward_arena_raid
    reward: champion_cache
    lock-room:
      stage: assembling
      gather-point: ring_center
      gather-message: '{lang:greyward-arena.sealed}'
```

完整字段（含 `controls`、`merchant-controls`、`item-controls`、`task-display`、`requires-visits` 等）见[特殊房间配置](../room-events/special-rooms.md)与[房间专属能力](../powers/room-abilities.md)。
