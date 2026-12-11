# 🗺️地牢档案与世界生成

地牢档案（Profile）保存在 `pack/<包名>/profiles/<档案ID>.yml` 或 `general_configs/profiles/<档案ID>.yml` 中，是一座地牢的总装配置。它把背景地形、房间模板、主题调色板、目标、怪物与遭遇、战利品、词缀、撤离规则、房间机关与 HUD 组装成一座完整可玩的地牢。

---

## 基础标识（`id` / `schema`）

每个地牢档案顶层必须声明全局唯一的 `id`（匹配 `[a-z0-9_:-]{1,64}`，供 `/dungeon start <档案ID>` 使用）与 `schema: 1`：

```yaml
id: mossdeep
schema: 1
```

---

## 常见地牢形态选型速查

在动手写档案前，先确定你想搭建哪种空间结构，再按需阅读对应章节：

| 目标地牢形态 | 核心配置组合 | 推荐参考页 |
| :--- | :--- | :--- |
| **单层固定规模副本** | `layout.room-count` + 顶层 `time-limit-seconds` | [布局、子地牢与多层结构](layout-and-floors.md) |
| **单层多规模副本** | `layout.sizes.*` + `layout.default-size`（禁用顶层 `time-limit-seconds`） | [布局、子地牢与多层结构](layout-and-floors.md#单层固定规模-vs-多规模预设layoutsizes) |
| **地表城镇 + 地下水道** | `terrain`（地表铺路 + `preserve-surface-margins`）+ `loops.connect-all-adjacent` + `layout.sub-dungeon` | [背景地形配置](terrain.md) + [嵌套子地牢](layout-and-floors.md#嵌套子地牢layoutsub-dungeon) |
| **普通多层战塔 / 逐层深渊** | `layout.sizes` + `layout.descent` + `layout.floors`（第 2 层起全部用 `connection.type: shaft`） | [多层布局](layout-and-floors.md#多层布局layoutfloors-与-layoutdescent) |
| **立体双层联体综合体** | `layout.floors` 第 2 层用 `connection.type: hub`（多竖井对准枢纽 + `quotas` + `minimum-stacked-rooms`），第 3 层起用 `shaft` | [多层布局](layout-and-floors.md#多层布局layoutfloors-与-layoutdescent) |
| **原版结构 Jigsaw 拼图** | `layout.topology: jigsaw_stitch` + `size` / `max_distance_from_center` | [外部结构导入、Jigsaw 与离线几何](../rooms/structure-import-and-jigsaw.md) |
| **离散洞穴与自由挖掘** | `layout.topology: scattered_cave` + `layout.scattered` + `block-interaction` | [离散洞穴与自由挖掘](scattered-caves.md) |

---

## 顶层配置键完整速查表

下表列出地牢档案支持的所有顶层键、必填性与对应页面：

| 顶层键 | 类型 | 必填 | 说明与参考页面 |
| :--- | :--- | :--- | :--- |
| `id` | 字符串 | **是** | 档案唯一标识（`[a-z0-9_:-]{1,64}`），全局不可重复 |
| `schema` | 整数 | **是** | 固定为 `1` |
| `entry` | 映射节 | **是** | 队伍人数（`party.min`/`max` 必填）、权限、前置通关、逐队员入场条件、断线重连宽限、背包隔离模式与限额带入（`carry`），见[入场、背包与经济](entry-and-economy.md) |
| `layout` | 映射节 | **是** | 起点房、候选房间池、规模（`sizes` 或 `room-count`）、标签与回环、嵌套子地牢（`sub-dungeon`）、多层结构（`floors` + `descent`）或 Jigsaw 拼图，见[布局、子地牢与多层结构](layout-and-floors.md) |
| `time-limit-seconds` | 整数 | 条件必填 | 单局时限（`5 ~ 3600` 秒）。**未配置 `layout.sizes` 时必填；配置 `layout.sizes` 后禁止填写** |
| `theme-pool` | 权重映射 | **是** | 基础主题权重池（至少 1 个已加载主题），见[主题池、目标池与撤离规则](pools-and-rules.md) |
| `objective` / `objective-pool` | 字符串或映射 | **二选一必填** | 固定目标、目标权重表，或带难度/规模筛选的目标池（两者互斥），见[主题池、目标池与撤离规则](pools-and-rules.md) |
| `encounter` | 字符串 | **是** | 档案默认遭遇生成表 ID（`encounters/*.yml`），可被楼层、`room-bindings` 或模板 POI `profile` 覆盖 |
| `loot` | 映射节 | **是** | 须同时包含 `loot.chest`（档案默认宝箱战利品表）与 `loot.completion`（通关结算奖励表） |
| `extraction` | 映射节 | **是** | 撤离方式（`method` 默认 `at-point`）、读条秒数（`channel-seconds` **必填**，`0~30`）、传送门参数与撤离条件，见[主题池、目标池与撤离规则](pools-and-rules.md) |
| `terrain` | 字符串或映射 | 否 | 背景地形预设 ID、局部覆盖或内联定义；省略时默认虚空，见[背景地形配置](terrain.md) |
| `block-interaction` | 映射节 | 否 | 自由挖掘、方块放置、掉落策略、流体桶与爆炸地形破坏规则（`NONE` / `TERRAIN_ONLY` / `SANDBOX`），见[离散洞穴与自由挖掘](scattered-caves.md#决定玩家能改哪些方块) |
| `combat` | 映射节 | 否 | 房间遭遇战锁闭方式（`combat.lock-mode`：`CORRIDOR_BARRIER` / `OPEN_SWARM` / `BOUNDARY_LOCK`），见[离散洞穴与自由挖掘](scattered-caves.md#调整加载战斗和导航) |
| `navigation` | 映射节 | 否 | 未探索洞穴小地图显示（`DEFAULT` / `HIDDEN` / `SIGNAL` / `OUTLINE`）、高度差指示（`show-height-indicator`）、罗盘导航栏（`compass-hud`）与声呐脉冲（`sonar`），见[离散洞穴与自由挖掘](scattered-caves.md#调整加载战斗和导航) |
| `world-border` | 映射节 | 否 | 局部覆盖 `config.yml` 的副本世界边界与缩圈参数，见[世界边界与缩圈](world-border.md) |
| `void-fall` | 映射节 | 否 | 局部覆盖 `config.yml` 的虚空坠落保护动作与高度阈值，见[入场、背包与经济](entry-and-economy.md#虚空坠落保护void-fall) |
| `chat` | 映射节 | 否 | 局部覆盖 `config.yml` 的 `instances.chat` 副本独立聊天配置，见[副本与队伍聊天](../../features/party-and-extraction.md#副本与队伍聊天) |
| `open-prices` | 映射节 | 否 | 向队长收取的开本金币/经验点费用，见[入场、背包与经济](entry-and-economy.md#开本费用open-prices) |
| `start-actions` | 动作节 | 否 | 每位队员传送入场时执行的通用[动作格式](../../format/action-format.md)，见[入场、背包与经济](entry-and-economy.md#start-actions入场动作) |
| `starter-kit` | 映射节 | 否 | `isolated` 与 `limited_gear` 发放的本局临时起始装备，见[入场、背包与经济](entry-and-economy.md#starter-kit起始装备) |
| `mob-drops` | 映射节 | 否 | 全局禁止原版怪物掉落与固定经验覆写，见[入场、背包与经济](entry-and-economy.md#mob-drops怪物全局掉落) |
| `entities` | 映射节 | 否 | **档案局部自定义怪物定义**（格式与全局 `entities/*.yml` 一致）。在本档案中被引用时，**优先使用此处定义并覆盖全局同名怪物**，详见[自定义怪物配置](../entities-and-encounters/entities.md) |
| `difficulty` | 映射节 | 否 | 默认难度与最高难度（`1 ~ 5`），见[主题池、目标池与撤离规则](pools-and-rules.md#难度与词缀difficulty--affixes) |
| `affixes` | 映射节 | 否 | 开局不重复抽取的词缀数量与权重池，见[词缀系统](../affixes/README.md) |
| `powers` | 字符串列表 | 否 | 本档案常驻挂载的全局 Power ID 列表（`powers/*.yml`），见[房间绑定、内联事件与 HUD](rooms-and-hud.md) |
| `events` | 映射节 | 否 | 档案级内联 Power 触发器（如 BossBar、进房提示、重连/旁观提示等），见[房间绑定、内联事件与 HUD](rooms-and-hud.md) |
| `room-bindings` | 映射节 | 否 | 按房间或单个 POI 覆盖遭遇、战利品、生成概率、清怪依赖、区域清怪提示、EnchantedMobs Power 与战斗屏障，见[房间绑定、内联事件与 HUD](rooms-and-hud.md) |
| `room-events` | 映射节 | 否 | 本局随机房间事件数量、必出类型与候选池，见[随机房间事件](../room-events/room-events.md) |
| `special-rooms` | 映射节 | 否 | 为指定房间模板绑定专属机关、锁房波次、商人与奖励，见[特殊房间配置](../room-events/special-rooms.md) |
| `hud` | 映射节 | 否 | 走廊位置名、宝箱与撤离点悬浮标签文本（共 5 个有效键），见[房间绑定、内联事件与 HUD](rooms-and-hud.md#hud-悬浮标签房间与区域名称hud--room-names--district-names) |
| `room-names` | 映射节 | 否 | 房间模板 ID → 单行友好显示名称（供 `{dungeon_room}` 使用） |
| `district-names` | 映射节 | 否 | 区域标签 → 单行友好显示名称（供 `cake` 目标线索与区域提示使用） |

---

## 本组导航

* [🎒入场、背包与经济](entry-and-economy.md)：`entry` 队伍限制、三种背包模式与 `carry` 限额规则、四种结局结算对照、`void-fall`、`open-prices`、`start-actions`、`starter-kit` 与 `mob-drops`。
* [⛰️背景地形配置（terrains）](terrain.md)：`terrain` 4 种地形提供者、程序化高度层、地层调色板、流体、顶盖（`ceiling`）与房间适配（`adaptation`）。
* [🏗️布局、子地牢与多层结构](layout-and-floors.md)：单层固定规模与 `layout.sizes`、标签与回环走廊、嵌套子地牢（`layout.sub-dungeon`）、多层竖井与枢纽（`layout.floors` + `layout.descent`）及 Jigsaw 拼图。
* [⛏️离散洞穴与自由挖掘](scattered-caves.md)：`scattered_cave` 三维散布拓扑、自由挖掘与建造规则（`block-interaction`）、预建与按距离动态构建（`build-strategy`）、战斗锁闭模式与洞穴导航/声呐。
* [🌐世界边界与缩圈](world-border.md)：`world-border` 自动/固定副本边界与定时/条件缩圈（`shrink`）。
* [🎲主题池、目标池与撤离规则](pools-and-rules.md)：`theme-pool`、`objective`/`objective-pool`、默认表（`encounter`/`loot`）、`difficulty`（含怪物品质缩放）、`affixes` 与 `extraction`（含 `portal` 传送门撤离）。
* [🧩房间绑定、内联事件与 HUD](rooms-and-hud.md)：`start-actions`、`powers`、`events`、`boss_bar`、`hud`/`room-names`/`district-names`、`room-bindings`（5 级优先级、`requires-clear`、`clear-display`、`combat-barriers`）、`room-events` 与 `special-rooms`。
