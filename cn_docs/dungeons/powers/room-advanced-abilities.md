# 🛠️房间高级控制能力（操作层详解）

本页将 4 个高自由度房间能力——**`room_players`**、**`room_world`**、**`room_objects`**、**`room_control`**——彻底拆解到每一个 `operation` / `kind` 操作层，列出所有专用参数、合法值、约束与示例。

{% hint style="info" %}
与 [20 种基础 `room_*` 能力](room-abilities.md) 相同，本页全部 4 种能力**仅可在 `on-flow-*` 触发器下使用**。`anchor` 省略时默认取当前交互控制点或事件主锚点 POI。
{% endhint %}

---

## `room_players`（玩家状态、生命、复活与结算）

通用允许字段：`operation`（必填）、`scope`（`PLAYER` / `ROOM` / `RUN`，默认 `PLAYER`）、`anchor`、`amount`（`-100 ~ 100`）、`mode`（`ADD` / `SET` / `MULTIPLY`，默认 `ADD`）、`lock`。

共包含 **7 个 `operation`**：

### 1. `CHECKPOINT`（设置复活检查点）

将目标玩家的副本检查点更新为 `anchor` 位置。执行前会校验目的地是否安全可站立（`isSafePowerDestination`），不安全时直接跳过。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | `PLAYER`、`ROOM` 或 `RUN` |
| `anchor` | 否 | 主锚点 | 检查点目标 POI ID |

```yaml
save_checkpoint:
  type: room_players
  operation: CHECKPOINT
  scope: RUN
  anchor: boss_entry
```

### 2. `LIVES`（修改剩余生命数）

按 `mode` 调整目标玩家的副本剩余生命数，最终结果自动裁剪在 `0 ~ 100`。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | `PLAYER`、`ROOM` 或 `RUN` |
| `mode` | 否 | `ADD` | `ADD`（增减）、`SET`（直接设为 `amount`）、`MULTIPLY`（乘以 `amount`） |
| `amount` | 否 | `1` | 运算整数（`-100 ~ 100`） |

```yaml
grant_extra_life:
  type: room_players
  operation: LIVES
  scope: ROOM
  mode: ADD
  amount: 1
```

### 3. `REVIVE`（复活倒地/旁观玩家）

拉起范围内处于倒地或旁观状态的队员（会触发 `on-player-revive` 与 `on-flow-player-revive`）。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | `PLAYER`、`ROOM` 或 `RUN`（通常设为 `ROOM` 或 `RUN` 以拉起倒地队友） |

```yaml
revive_party:
  type: room_players
  operation: REVIVE
  scope: RUN
```

### 4. `SPECTATE`（锁定旁观相机）

在玩家已处于旁观模式且满足旁观锁定条件时锁定其旁观视角。

| 字段 | 必填 | 默认值 | 严格约束 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | **强制要求 `scope: PLAYER`**（写 `ROOM` 或 `RUN` 会在校验时报错） |
| `lock` | 否 | 无 | 仅允许在 `operation: SPECTATE` 下配置，且**值只能为 `true`**（不可写 `lock: false` 解锁相机） |

```yaml
lock_spectator_cam:
  type: room_players
  operation: SPECTATE
  scope: PLAYER
  lock: true
```

### 5. `TELEPORT`（安全传送）

将范围内活跃玩家传送至 `anchor` 位置并更新其副本房间定位。传送前会校验 `isSafePowerDestination`，目的地不安全则跳过。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | `PLAYER`、`ROOM` 或 `RUN` |
| `anchor` | 否 | 主锚点 | 传送目标 POI ID |

```yaml
warp_arena:
  type: room_players
  operation: TELEPORT
  scope: ROOM
  anchor: arena_center
```

### 6. `LEAVE`（立即结算离场）

使范围内目标玩家立即以“单人结算离场”方式离开当前副本（`settleFromPower(run, player, false)`）。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | `PLAYER`、`ROOM` 或 `RUN` |

### 7. `FINISH`（触发全队通关结算）

立即触发整局副本通关结算（`settleFromPower(run, context.player(), true)`），始终作用于整局（忽略 `scope`）。

```yaml
complete_dungeon:
  type: room_players
  operation: FINISH
```

---

## `room_world`（方块、移动平台、推箱、建造权限、叠模板与连接器）

`room_world` 的所有变更都由 `RoomMechanisms` 追踪管理，在 `operation: RESET` 或 `room_reset` 时自动恢复原状。

{% hint style="warning" %}
**世界写入安全边界（`RoomMechanisms` 底层约束）**：
* 单个房间累计最多记录 **8192 个**临时修改方块，超限时新写入会被拒绝。
* 仅允许修改当前房间边界内、已加载区块、世界高度合法、且不属于**容器/方块实体（`TileState`，如箱子、木桶、告示牌、熔炉）**、非空块 POI、关闭中的战斗屏障或连接器孔洞的坐标。
* 放置实体方块（`isSolid`）时，若目标格内有非乘坐状态的玩家，写入会被原子取消。
{% endhint %}

共包含 **8 个 `operation`**：

### 1. `SET`（批量放置方块）

以 `anchor` 为原点，将相对坐标（自动随当前房间旋转角度旋转）写入指定 `BlockData`。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `anchor` | 否 | 主锚点 | 原点 POI ID |
| `blocks.<项ID>.{x, y, z, data}` | 是 | 无 | `1 ~ 64` 格；`x/y/z` 相对偏移 `-32 ~ 32`；`data` 为合法原版 `BlockData` 字符串（默认 `'minecraft:air'`） |
| `physics` | 否 | `false` | 写入方块时是否触发原版方块物理更新 |

```yaml
build_bridge:
  type: room_world
  operation: SET
  anchor: bridge_start
  physics: false
  blocks:
    b1: { x: 0, y: 0, z: 1, data: 'minecraft:stone_bricks' }
    b2: { x: 0, y: 0, z: 2, data: 'minecraft:stone_bricks' }
```

### 2. `MOVE`（方块组步进平移 / 移动平台）

按步将一组非空气、非 `TileState` 方块沿指定方向平移；站在平台顶部的活跃非旁观玩家在前方有足够空间时会被**同步托载移动**。若任意一步目标格被阻挡、不可写或乘客无空间，移动立即停止。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `id` | 否 | 当前配置路径 | 移动任务 ID（同 ID 运行中不会重复启动） |
| `anchor` | 否 | 主锚点 | 原点 POI ID |
| `blocks.<项ID>.{x, y, z}` | 是 | 无 | `1 ~ 64` 格相对坐标（`-32 ~ 32`，自动随房间旋转；不需要写 `data`） |
| `direction` | 是 | 无 | 移动方向：`NORTH`、`SOUTH`、`EAST`、`WEST`、`UP`、`DOWN`（水平方向自动随房间旋转） |
| `steps` | 否 | `1` | 总步数（`1 ~ 32` 格） |
| `interval` | 否 | `4` | 每步间隔 tick 数（`1 ~ 100`） |

```yaml
lift_platform:
  type: room_world
  operation: MOVE
  id: elevator_1
  anchor: lift_origin
  direction: UP
  steps: 6
  interval: 5
  blocks:
    p1: { x: 0, y: 0, z: 0 }
    p2: { x: 1, y: 0, z: 0 }
```

### 3. `PUSH`（注册可推动谜题方块）

将 `anchor` 处的单个非 `TileState` 方块注册为可被玩家推动的谜题箱子（使用 `putIfAbsent`，同一 `id` 重复调用不会重置已推动后的坐标）。推动时沿推力方向最多滑行 `steps` 步，直到撞墙或停下；配合 `room_check.block` 可判定是否推至目标格。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `id` | 否 | 当前配置路径 | 可推方块唯一 ID |
| `anchor` | 否 | 主锚点 | 方块初始所在 POI ID |
| `steps` | 否 | `16` | 单次推动最大滑行格数（`1 ~ 32`） |
| `interval` | 否 | `2` | 每格滑行间隔 tick（`1 ~ 100`） |

```yaml
register_crate:
  type: room_world
  operation: PUSH
  id: emerald_crate
  anchor: crate_spawn
  steps: 1
  interval: 2
```

### 4. `ACCESS`（临时放行局部建造权限）

在受保护的副本世界中，以 `anchor` 为中心切比雪夫立方体半径 `radius` 内（`|dx|,|dy|,|dz| <= radius`）临时允许玩家执行指定操作；玩家修改的方块同样会被记录并在 `RESET` / `room_reset` 时恢复。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `id` | 否 | 当前配置路径 | 权限区域 ID |
| `anchor` | 否 | 主锚点 | 中心 POI ID |
| `radius` | 否 | `0` | 立方体半径（`0 ~ 12` 格） |
| `access` | 是 | 无 | 允许的操作列表，枚举值：`PLACE`（放置）、`BREAK`（破坏）、`BUCKET`（倒/舀桶） |

```yaml
allow_bridge_build:
  type: room_world
  operation: ACCESS
  id: chasm_zone
  anchor: chasm_center
  radius: 4
  access:
    - PLACE
    - BREAK
```

### 5. `TILE`（运行期叠放 `.droom.json` 建筑模板）

在运行期读取已加载的房间模板 ID，按当前楼层主题与房间旋转方向重新编译并叠放到 `anchor` 坐标。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `anchor` | 否 | 主锚点 | 模板放置原点 POI ID |
| `template` | 是 | 无 | 目标 `.droom.json` 模板 ID（模板体积 `x * y * z` 不得超过 **4096 格**） |
| `include-air` | 否 | `false` | `false` 仅覆写非空气方块；`true` 连同模板中的空气一并覆写 |
| `physics` | 否 | `false` | 写入时是否触发原版物理更新 |

```yaml
summon_shrine:
  type: room_world
  operation: TILE
  anchor: shrine_origin
  template: mini_altar_overlay
  include-air: false
```

### 6. `TOGGLE`（切换原版门或红石开关）

切换 `anchor` 处原版可开关方块（`Openable`，如木门/铁门/活板门/栅栏门，双格门会自动同步上下两半）或红石充能方块（`Powerable`，如拉杆/按钮）的状态，并启用物理更新。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `anchor` | 否 | 主锚点 | 目标门或开关所在的 POI ID |

### 7. `CONNECTOR`（动态开关房间连接器）

用铁栏杆动态封堵、打开或切换本房间的指定连接器通道。**与 `room_close_passage` 不同，`room_world: CONNECTOR` 不要求房间必须是叶子房**（`requireLeaf = false`），可在任意房间使用。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `connector` | 是 | 无 | 目标连接器 ID（匹配 `[a-z0-9_:-]{1,64}`） |
| `mode` | 否 | `TOGGLE` | `OPEN`（强制开启）、`CLOSE`（强制封堵）、`TOGGLE`（已封堵则开启，未封堵则封堵） |

```yaml
seal_north_gate:
  type: room_world
  operation: CONNECTOR
  connector: north
  mode: CLOSE
```

### 8. `RESET`（立即恢复本房全部临时变更）

无专用字段。立即撤销本房间通过 `room_world` / `room_objects` 产生的所有临时方块、移动任务、权限区域、可推方块、封堵连接器与场景对象。

---

## `room_objects`（房间生命周期展示对象与区块保活）

统一管理绑定到当前房间生命周期的对象（`room_reset` 或 `room_world: RESET` 时自动清理）。

通用必填与控制字段：
* `kind`（必填）：`HOLOGRAM`、`BOSS_BAR`、`CHUNKS`、`NPC`
* `id`（必填）：对象唯一 ID（匹配 `[a-z0-9_-]{1,32}`，按 `kind/id` 隔离）
* `operation`（默认 `SET`）：`SET`（创建或重建覆盖）、`REMOVE`（移除）、`TOGGLE`（已存在则移除，不存在则创建）

### 1. `kind: HOLOGRAM`（`TextDisplay` 悬浮文字）

在 `anchor` 处生成朝向玩家的 `TextDisplay`（`Billboard.CENTER`，非持久化），并随房间 tick 持续刷新 `text` 中的 `{var:<key>}`。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `anchor` | 否 | 主锚点 | 悬浮字位置 POI ID |
| `text` | 否 | `""` | 显示文本，支持颜色代码与 `{var:<RUN变量名>}` |

### 2. `kind: BOSS_BAR`（房间专属进度条）

为指定作用域内的活跃玩家创建并持续刷新 BossBar；玩家离开作用域时自动移除。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `ROOM` | `PLAYER`、`ROOM` 或 `RUN` |
| `text` | 否 | `""` | 标题文本，支持 `{var:<RUN变量名>}` |
| `color` | 否 | `RED` | Bukkit `BarColor` 枚举 |
| `style` | 否 | `SOLID` | Bukkit `BarStyle` 枚举 |
| `progress` | 否 | `1.0` | 固定进度（`0 ~ 1`） |
| `progress-variable` | 否 | 无 | 指定 `RUN` 作用域状态变量名，动态读取其数值作为进度（优先于 `progress`） |

```yaml
show_forge_bar:
  type: room_objects
  kind: BOSS_BAR
  id: forge_heat
  operation: SET
  scope: ROOM
  text: '&6锻炉热量：{var:heat_pct}%'
  color: YELLOW
  style: SEGMENTED_10
  progress-variable: heat_ratio
```

### 3. `kind: CHUNKS`（区块强制常加载）

以 `anchor` 所在区块为中心，向四周扩展 `radius` 格区块范围注册强制加载票据，直到 `REMOVE` 或房间重置。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `anchor` | 否 | 主锚点 | 中心 POI ID |
| `radius` | 否 | `0` | 区块半径（`0 ~ 2`，`0` 为 1×1、`1` 为 3×3、`2` 为 5×5 个区块） |

### 4. `kind: NPC`（Citizens 临时房间 NPC）

通过 Citizens 插件在 `anchor` 生成并管理绑定到当前房间的临时 NPC，房间重置时自动销毁。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `anchor` | 否 | 主锚点 | NPC 生成位置 POI ID |
| `entity` | 否 | `PLAYER` | Bukkit `EntityType` 枚举名 |
| `text` | 否 | `""` | NPC 显示名称（支持 `{var:...}`） |

```yaml
spawn_guide_npc:
  type: room_objects
  kind: NPC
  id: dungeon_sage
  operation: SET
  anchor: sage_spot
  entity: VILLAGER
  text: '&e遗迹贤者'
```

---

## `room_control`（状态、难度、发物品、个人奖励与 MythicMobs）

通用允许字段：`operation`（必填）、`anchor`、`name`、`value`、`amount`（`1 ~ 64`）、`radius`（`1 ~ 32`）、`scope`（`PLAYER` / `ROOM` / `RUN`，默认 `PLAYER`）、`material`、`drop`、`table`、`title`、`caster-ticks`（`1 ~ 1200`）、`key-id`、`dungeon-only`。

共包含 **6 个 `operation`**：

### 1. `STATUS`（写入副本自定义状态文本）

将 `value` 写入 `run.powerStatus`，供 `{dungeon_status}` 占位符与 `run_state.status` 条件读取。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `value` | 否 | `""` | 目标状态字符串 |

### 2. `DIFFICULTY`（动态调整本局副本难度）

将本局当前难度设置为 `clamp(amount, 1, 档案 difficulty.max)`。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `amount` | 否 | `1` | 目标难度整数（`1 ~ 64`） |

### 3. `ITEM`（生成并派发带副本标记的物品）

生成指定材质与数量（不超过材质最大堆叠数）的物品，自动打上**本局战利品标签**；若配置了 `key-id` 或 `dungeon-only: true`，额外写入副本专用/钥匙标记。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `material` | 是 | 无 | 非空气物品 Bukkit `Material` |
| `amount` | 否 | `1` | 数量（`1 ~ 64`） |
| `drop` | 否 | `false` | `true` 在 `anchor` 原地自然掉落；`false` 发入 `scope` 内每位玩家背包（满袋余量掉落在 `anchor`） |
| `scope` | 否 | `PLAYER` | `drop: false` 时的发放范围（`PLAYER` / `ROOM` / `RUN`） |
| `anchor` | 否 | 主锚点 | 掉落位置或满袋溢出掉落位置 POI ID |
| `key-id` | 否 | `null` | 钥匙 ID（匹配 `[a-z0-9_-]{1,64}`，供 `room_key` 核验） |
| `dungeon-only` | 否 | `false` | 是否标记为地牢专用物品（禁止带出副本） |

```yaml
drop_crypt_key:
  type: room_control
  operation: ITEM
  material: TRIPWIRE_HOOK
  amount: 1
  key-id: mossdeep-crypt
  dungeon-only: true
  drop: false
  scope: PLAYER
```

### 4. `REWARD`（打开个人独立奖励容器）

为 `scope` 内每位玩家打开基于 `table` 生成的**独立个人奖励箱容器**（按 `<房间实例>/<配置路径>` 缓存，同一玩家重复打开保留已取走状态）。

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `scope` | 否 | `PLAYER` | `PLAYER`、`ROOM` 或 `RUN` |
| `table` | 否 | 档案 `loot.chest` | 战利品表 ID |
| `title` | 否 | `"Rewards"` | 奖励容器 GUI 标题 |

```yaml
open_personal_stash:
  type: room_control
  operation: REWARD
  scope: PLAYER
  table: mossdeep_reliquary
  title: '&5秘境藏宝匣'
```

### 5. `MYTHIC_SKILL`（在锚点释放 MythicMobs 技能）

需要安装并启用 **MythicMobs**。以当前 `SOURCE`（若无有效同世界施法者，则在 `anchor` 自动生成临时 `Marker` 并在 `caster-ticks` 后销毁）释放指定 MythicMobs 技能。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `name` | 是 | 无 | MythicMobs 技能名称 |
| `anchor` | 否 | 主锚点 | 技能释放目标点 POI ID |
| `amount` | 否 | `1` | 技能等级/威力参数（`1 ~ 64`） |
| `caster-ticks` | 否 | `200` | 临时 `Marker` 施法者存活 tick（`1 ~ 1200`，用于支撑带延迟的 Mythic 技能） |

### 6. `MYTHIC_SIGNAL`（向范围内 MythicMobs 广播信号）

需要安装并启用 **MythicMobs**。向 `anchor` 周围 `radius` 格内的 MythicMobs 实体发送自定义信号 `name`。

| 字段 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- |
| `name` | 是 | 无 | MythicMobs 信号名 |
| `anchor` | 否 | 主锚点 | 广播中心 POI ID |
| `radius` | 否 | `16` | 广播半径（`1 ~ 32` 格） |
| `caster-ticks` | 否 | `200` | 临时 `Marker` 施法者存活 tick（`1 ~ 1200`） |

```yaml
trigger_boss_phase2:
  type: room_control
  operation: MYTHIC_SIGNAL
  anchor: boss_center
  name: PHASE_TWO
  radius: 24
  caster-ticks: 100
```

---

## 相关页面

* [房间流程、交互与战斗能力（20 种基础 `room_*`）](room-abilities.md)
* [内置触发器完整索引（53 个）](triggers.md)
* [选择器、条件与事件修改器](conditions-and-modifiers.md)
* [通用能力参考（25 种）](abilities.md)
* [房间事件与特殊房间总览](../room-events/README.md)
