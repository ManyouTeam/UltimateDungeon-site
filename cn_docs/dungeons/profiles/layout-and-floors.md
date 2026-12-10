# 🏗️布局、子地牢与多层结构

`layout` 决定房间池、规模、回环走廊、标签约束、嵌套子地牢、多层竖井/枢纽衔接以及 Jigsaw 拼图生成。背景地形与房间适配已独立至[背景地形配置](terrain.md)。

| 配置组合 | 生成方式 |
| :--- | :--- |
| 不写 `layout.floors` | 单层平面生成，可使用固定 `room-count` 或多规模 `sizes`，并可附加 `layout.sub-dungeon` 嵌套子地牢 |
| `layout.topology: jigsaw_stitch` | 原版风格 Jigsaw 拼图广度优先拼接（不写 `layout.floors`），详见[外部结构导入、Jigsaw 与离线几何](../rooms/structure-import-and-jigsaw.md) |
| `layout.topology: scattered_cave` | 三维空间随机散布房间，允许房间不连接或按概率部分相连（支持单层，也支持使用 `shaft` 衔接的多层），详见[离散洞穴与自由挖掘](scattered-caves.md) |
| 多层且第 2 层起均写 `connection.type: shaft` | 通用单竖井逐层延伸（如三层战塔）：每层从上一层的 1 个空门接入单条竖井 |
| 多层且第 2 层写 `connection.type: hub` | 双层联体开局：开局联合生成首层与第 2 层（起点房多门下竖井对准同一枢纽房），第 3 层起继续用 `shaft` |

常规内置布局无需填写 `layout.topology`。仅在使用原版拼图池时设为 `jigsaw_stitch`，使用三维离散洞穴时设为 `scattered_cave`（见[离散洞穴与自由挖掘](scattered-caves.md)），或填写附属插件通过 `TopologyManager` 注册的自定义多层生成器 ID（不可填内置保留名 `flat`、`roguelike_layered`、`layered_doomlike`、`jigsaw_stitch`、`scattered_cave`）。

---

## 单层固定规模 vs 多规模预设（`layout.sizes`）

* **固定规模写法**：不写 `layout.sizes`，直接配置 `layout.room-count`（`2 ~ 72`）、可选 `layout.radius`（`96 ~ 2048`）与档案顶层 `time-limit-seconds`（`5 ~ 3600`）。
* **多规模写法**（支持 `/dungeon start <profile> ... --size=small|medium|large`）：配置 `layout.default-size` 与 `layout.sizes.<规模ID>`。**配置 `layout.sizes` 后不可再写 `layout.room-count`、`layout.radius` 与顶层 `time-limit-seconds`**。

### 房间更多，还是允许摆得更远？

**想多放房间，调 `room-count`**（起点也算一间）；使用规模预设则调 `min-rooms` 与 `max-rooms`。**房间放不下才先试增大 `radius`**：它扩展可用的 X/Z 范围，不会拉伸房间模板，也不是阻止玩家出界的[世界边界](world-border.md)。

```yaml
layout:
  start-template: my_gate
  default-size: medium
  sizes:
    small:
      min-rooms: 10
      max-rooms: 13
      radius: 240
      time-limit-seconds: 600
    medium:
      min-rooms: 14
      max-rooms: 18
      radius: 320
      time-limit-seconds: 900
  rooms:
    - my_hall
    - my_crypt
    - my_geode
  room-weights:
    my_hall: 3
    my_crypt: 1
  prefer-distinct-rooms: true
  avoid-adjacent-repeats: true
  minimum-depth: 3
  maximum-corridor-rise: 2
  loops:
    minimum: 1
    maximum: 2
    chance: 0.75
    minimum-distance: 3
    maximum-length: 32
  required-tags:
    geode: 1
  maximum-tags:
    geode: 2
  minimum-tag-depths:
    geode: 2
  minimum-tag-distances:
    geode: 3
```

### `layout` 通用字段表

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `start-template` | 字符串 | **是** | 房间模板 ID | 起点房间模板 ID（**不能同时放在 `layout.rooms` 中**；须含唯一 `start` 点） |
| `rooms` | 字符串列表 | **是** | `1 ~ 512` 个唯一 ID | 候选房间模板 ID 列表 |
| `room-weights` | 权重映射 | 否 | 等权 `1`（`1 ~ 10000`） | 调整 `layout.rooms` 中指定模板的抽取权重（不可包含 `layout.rooms` 之外的 ID） |
| `room-count` | 整数 | 非 `sizes` **必填** | `2 ~ 72` | 固定总房间数（与 `layout.sizes` 互斥） |
| `radius` | 整数 | 否 | `192` / `768`（`96 ~ 2048`） | 平面生成边界半径；最小房间数 `> 16` 时默认 `768`，否则 `192`（与 `layout.sizes` 互斥） |
| 顶层 `time-limit-seconds` | 整数 | 非 `sizes` **必填** | `5 ~ 3600`（秒） | 固定规模下的副本总时限（位于档案顶层，与 `layout.sizes` 互斥） |
| `sizes.<id>` | 映射节 | 否 | 键名 `[a-z0-9_-]{1,64}` | 须精确包含 4 个键：`min-rooms`（`2~72`）、`max-rooms`（`min~72`）、`radius`（`96~2048`）、`time-limit-seconds`（`5~3600`） |
| `default-size` | 字符串 | 配 `sizes` **必填** | `sizes` 中的键名 | 默认选用的规模 |
| `start-y` | 整数 | 否 | 默认 `80` | 起点房基准高度 Y：<br>• **单层与 `jigsaw_stitch`**：范围 **`-56 ~ 311`**<br>• **多层（`layout.floors`）**：范围 **`30 ~ 288`**，且扣除累计竖井落差后最底层基准 Y 不得低于 `-48` |
| `prefer-distinct-rooms` | 布尔 | 否 | `false` | 优先抽取尚未放置过的房间模板，减少重复感 |
| `avoid-adjacent-repeats` | 布尔 | 否 | `false` | 避免相邻两间房使用相同模板 |
| `minimum-depth` | 整数 | 否 | `0`（`0 ~ 最小房间数-1`） | 生成后至少有一间房，从起点沿最短路线也要经过这么多次房间连接 |
| `maximum-corridor-rise` | 整数 | 否 | `0`（`0 ~ 6` 格） | 相邻房间走廊允许的最大垂直高差 |
| `loops` | 映射节 | 否 | 禁用 | 回环走廊设置：<br>• `minimum`（`0 ~ maximum`）、`maximum`（`0 ~ 12`）<br>• `chance`（默认 `1.0`）<br>• `minimum-distance`（`2 ~ 最小房间数`）<br>• `maximum-length`（`0 ~ 64`；`0` 仅打开同层相邻的相容门洞，不铺设连廊） |
| `loops.connect-all-adjacent` | 布尔 | 否 | `false` | 要求 `maximum-length: 0`。开启后直接接通所有相对、对齐且相容的同层步行门洞（如 Greyward 街区）；仍遵守房间标签、受保护入口与深度/间距限制，不受 `maximum`、`chance` 或 `minimum-distance` 筛除 |
| `required-tags` | 权重映射 | 否 | 空 | 本局保底至少放置的房间标签数量（不得超过最小房间数或对应 `maximum-tags`） |
| `maximum-tags` | 权重映射 | 否 | 空 | 某标签房间在本局最多放置的数量上限 |
| `minimum-tag-depths` | 权重映射 | 否 | 空 | 带该标签房间距起点的最小拓扑深度（须小于最小房间数） |
| `minimum-tag-distances` | 权重映射 | 否 | 空 | 同标签房间之间的最小拓扑间隔（须小于最小房间数） |
| `district-tags` | 字符串列表 | 否 | `2 ~ 8` 个唯一标签 | 区域标签列表（每个标签须匹配 `[a-z0-9_:-]{1,64}`，且候选房或起点房中至少有一间带该标签） |
| `shortcut-progress` | 整数 | 否 | `0`（`0 ~ 16`） | 单层回环捷径解锁进度。**设为 `> 0` 时必须同时满足**：<br>1. 非多层、非 `jigsaw_stitch`；<br>2. 最小房间数 **`> 16`**；<br>3. `loops.minimum >= 1` **且 `loops.maximum-length >= 1`**（必须有真实连廊回环）；<br>4. 不超过目标房间的目标计数 `count` |
| `size` | 整数 | 否 | 默认 `7`（`0 ~ 20`） | **仅 `topology: jigsaw_stitch` 可用**：拼图主池最大扩展深度，达到后仅尝试 fallback 终结池 |
| `max_distance_from_center` | 整数 | 否 | 默认 `128`（`1 ~ 2048`） | **仅 `topology: jigsaw_stitch` 可用**：拼图扩展距起点中心的最大距离（格） |

### 把路线拉长，还是给玩家多几条路？

**`minimum-depth` 约束的是最远房间的最短路径，不是方块距离，也不指定哪间是终点。** 下图的数字表示从起点最少要跨过几次房间连接。房间总数固定为 18，阈值设成 0、8、9 时，样例中最远房间分别为 6、8、9 步。设得太高，生成器可能找不到满足要求的布局。

**回环有两种做法。** 下排左图是没有回环的树状布局；中图以 `maximum-length: 32` 允许铺新连廊，橙色标出新增路线。想做 Greyward 式紧凑街区，用相邻房间模板，再设 `maximum-length: 0` 和 `connect-all-adjacent: true`；右图只打通相邻的相容门，不往空地铺走廊。图中 `S` 是起点。用[布局导出命令](../rooms/tools-and-mcp.md)对照自己的包时，固定种子、主题、规模和目标，再逐项修改。

![上排从浅分支到深路线；下排比较树状布局、新建走廊回环和只接通相邻门洞](../../.gitbook/assets/map-guide-13-layout-topology.png)

### 把指定房间分开放

下图配置了 2 间 `relic`（这次同时将 `maximum-tags.relic` 设为 2，结果恰好两间）。`minimum-tag-depths.relic: 4` 让两间都至少离起点 4 跳；`minimum-tag-distances.relic: 5` 让两间至少相隔 5 跳，图中实际是 6 跳。圆圈标出目标房，数字和路线以门的连通关系计算，不以直线距离计算。`district-tags` 让候选房倾向邻接同标签的房间，图中用青色市场、紫色矿区表示；它不划固定的地理边界。

![按房间标签着色的布局，显示两个 relic 房间距起点的深度和彼此之间的六跳路线](../../.gitbook/assets/map-guide-14-layout-tags.png)

### 让同一楼层出现阶梯

`maximum-corridor-rise` 是一条匹配的模块走廊可尝试的最大落差，单位是方块；0 不加落差，3 和 6 放开不同高度的阶梯。这不是每条走廊的固定坡度，也不控制层间竖井。下图取同种子下每组实际落差最大的连廊；主题需要匹配的 3×3 步行门、走廊模块和 `@stairs`。

![同层模块走廊最大允许落差为 0、3、6 时，展示实际阶梯与房间高度范围](../../.gitbook/assets/map-guide-15-layout-rise.png)

{% hint style="warning" %}
**`jigsaw_stitch` 与 `sub-dungeon` 严格区分**：
* **`layout.topology: jigsaw_stitch`** 使用原版 Jigsaw 拼图池广度优先拼接，仅额外支持 `layout.size` 与 `layout.max_distance_from_center`；**禁止**同时配置 `layout.floors`、`layout.loops`、`layout.shortcut-progress > 0`、`layout.maximum-corridor-rise > 0`、`layout.district-tags`、`layout.sub-dungeon`。
* **`layout.sub-dungeon`** 用于在常规单层图下方挂接地下支线网络（如 B1 下水道），**不可**与 `topology: jigsaw_stitch` 混用；未启用 `jigsaw_stitch` 时，也禁止填写 `layout.size` 与 `layout.max_distance_from_center`。
{% endhint %}

---

## 嵌套子地牢（`layout.sub-dungeon`）

`layout.sub-dungeon` 允许在单层主地图下方挂接一组独立的地下支线网络（例如 Greyward 地面废墟城镇下方的 **B1 汇流下水道**），无需使用全图多层 `layout.floors`。

### `layout.sub-dungeon` 完整字段表

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `host-tag` | 字符串 | **是** | 标签 ID | 地面宿主房间的标签；起点房或 `layout.rooms` 中至少须有一个房间模板带有该标签 |
| `entry-room` | 字符串 | **是** | 房间模板 ID | 下沉入口房模板（例如楼梯井），**必须已列入 `layout.rooms`** |
| `entry-connector` | 字符串 | **是** | 连接器 ID | `entry-room` 中用于对接地面宿主房间的连接器 ID，**必须是水平连接器** |
| `rooms` | 字符串列表 | **是** | 非空模板列表 | 子地牢候选房间模板 ID 列表，**全部必须已列入 `layout.rooms`** |
| `room-count` | 整数 | **是** | `1 ~ 16` | 每条支线生成的子地牢房间数 |
| `min` | 3 元整数列表 | **是** | `[x, y, z]`，每项 `-256 ~ 256` | 子地牢相对包围盒最小角坐标 |
| `max` | 3 元整数列表 | **是** | `[x, y, z]`，每项 `-256 ~ 256` | 子地牢相对包围盒最大角坐标 |
| `branches` | 整数 | 否 | `1`（`1 ~ 3`） | 支线数量；`> 1` 时从不同的地面宿主房间分别接出入口，并在下层相互连通 |
| `waterway-junction-tag` | 字符串 | 否 | 空（不铺水道） | 指定唯一汇流厅标签，并在多条支线间的连廊自动铺设水道（详见[程序化走廊、模块与水道](../themes/corridors.md)）。**启用时，`sub-dungeon.rooms` 中必须同时包含至少 1 个带该标签的汇流厅模板和至少 1 个不带该标签的普通模板** |

### 实战示例：Greyward 城镇 B1 双支线汇流下水道

```yaml
layout:
  # ... 地面城镇 rooms 列表中需包含所有下水道模板 ...
  sub-dungeon:
    host-tag: sewer_access
    entry-room: greyward_sewer_stairs
    entry-connector: street
    rooms:
      - greyward_sewer_sluice
      - greyward_sewer_basin
      - greyward_sewer_walkway
      - greyward_sewer_confluence   # 带 sewer_junction 标签的汇流厅
    room-count: 7
    branches: 2
    waterway-junction-tag: sewer_junction
    min: [-69, 0, -69]
    max: [69, 33, 69]
```

---

## 多层布局（`layout.floors` 与 `layout.descent`）

`layout.floors` 按 YAML 书写顺序从上到下定义每一层（至少 2 层，楼层 ID 匹配 `[a-z0-9_:-]{1,64}`）。首层从 `layout.start-template` 开始，不写 `connection`；从第 2 层起，每层必须通过 `connection` 声明接入方式（`shaft` 或仅第 2 层可选的 `hub`）。

**按玩家的下楼方式选结构。** 左图的 `sub-dungeon` 从两个地面宿主接下水道，在汇流厅 `J` 一带连成一体；它不需要把整座地牢声明为多层。中间的 `shaft` 从上一层空门下到下一层入口，可以逐层延伸。右图的 `hub` 从起点 `S` 多门下到同一个枢纽 `H`；要一起配置 `landings` 和两层 `quotas`，并用 `minimum-stacked-rooms` 约束上下层叠放。

![三种立体拓扑示意：地面下双支线汇流、单竖井逐层下行、起点两条竖井通向同一枢纽](../../.gitbook/assets/map-guide-16-layout-architecture.png)

**多层布局前置要求**：
* 必须同时配置 `layout.sizes` 与 `layout.descent`；
* `layout.shortcut-progress` 必须省略或设为 `0`；
* `layout.start-y` 范围为 `30 ~ 288`，且扣除全部竖井落差后最底层基准 Y 不得低于 `-48`；
* 整局总房间数上限为 **`144`** 间（`最大规模 max-rooms × room-multiplier + 所有单竖井楼层的房间与竖井总数 <= 144`）；
* **模板全覆盖校验**：`layout.rooms` 中的每个模板都必须用于某层的 `rooms`、某层的 `connection`（入口、枢纽或竖井），或默认的 `layout.descent.staircase`。

### 两种多层写法示例

#### 写法 A：通用单竖井多层（如三层战塔，零 `hub` 负担）

第 2 层与第 3 层全部使用 `connection.type: shaft`：首层独享 `sizes × room-multiplier` 预算（无需写 `quotas`），后续每层直接用 `room-count` 控制房量。

```yaml
layout:
  start-template: tower_gate
  start-y: 180
  default-size: normal
  sizes:
    normal:
      min-rooms: 8
      max-rooms: 10
      radius: 256
      time-limit-seconds: 900
  descent:
    staircase: tower_stair_shaft
    top-connector: upper
    bottom-connector: lower
    min-distance: 2
    min-separation: 24
    room-multiplier: 1
    initial-rooms-per-floor: 4
    complete-in-background: true
  floors:
    floor_1:
      name: '一层·外殿'
      loot: tower_loot_t1
      encounter: tower_mobs_t1
      rooms: [tower_hall, tower_armory]
    floor_2:
      name: '二层·回廊'
      theme: tower_mid_theme
      loot: tower_loot_t2
      encounter: tower_mobs_t2
      bonus-rolls: 1
      mob-levels: 2
      clears-to-descend: 3
      connection:
        type: shaft
        entry-template: tower_f2_entry
      room-count: 8
      rooms: [tower_gallery, tower_barracks]
    floor_3:
      name: '三层·深渊王座'
      theme: tower_deep_theme
      loot: tower_loot_t3
      encounter: tower_mobs_t3
      bonus-rolls: 2
      mob-levels: 5
      connection:
        type: shaft
        entry-template: tower_f3_entry
        min-distance: 3
      room-count: 6
      rooms: [tower_sanctum, tower_vault]
```

#### 写法 B：首层 + 枢纽层双层联体（Mossdeep 范式）

第 2 层使用 `connection.type: hub`，开局时首层起点房的多个门同时下放竖井对准第 2 层枢纽房，两层共享 `sizes × room-multiplier` 预算并通过 `quotas` 分配，第 3 层起继续用 `shaft`。

```yaml
layout:
  start-template: mossdeep_gate
  start-y: 200
  default-size: small
  sizes:
    small:
      min-rooms: 14
      max-rooms: 16
      radius: 312
      time-limit-seconds: 1080
  descent:
    staircase: mossdeep_descent
    top-connector: upper
    bottom-connector: lower
    min-distance: 2
    min-separation: 30
    room-multiplier: 2
    initial-rooms-per-floor: 4
    complete-in-background: true
  floors:
    canopy:
      name: '{lang:hud.floor-upper}'
      loot: mossdeep_satchel
      encounter: mossdeep_watch
      quotas:
        small: { min: 13, max: 16 }
      rooms: [mossdeep_mill, mossdeep_orchard]
    cavern:
      name: '{lang:hud.floor-lower}'
      theme: mossdeep_deep
      loot: mossdeep_deep_cache
      encounter: mossdeep_deep_watch
      bonus-rolls: 1
      mob-levels: 2
      connection:
        type: hub
        junction: mossdeep_junction
        landings:
          east: east
          west: west
        minimum-stacked-rooms: 4
      quotas:
        small: { min: 15, max: 18 }
      rooms: [mossdeep_shaft, mossdeep_geode]
    forge:
      name: '{lang:hud.floor-forge}'
      theme: mossdeep_forge
      loot: mossdeep_deep_cache
      encounter: mossdeep_deep_watch
      bonus-rolls: 1
      mob-levels: 2
      connection:
        type: shaft
        entry-template: mossdeep_forge_entry
      room-count: 10
      rooms: [mossdeep_air_header, mossdeep_billet_press]
```

---

### 1. 下行默认值（`layout.descent`）

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `staircase` | 字符串 | **是** | `layout.rooms` 中非起点模板 | 默认竖井模板 ID（不可含任何 POI，只能有 2 个同朝向、X/Z 对齐的水平连接器，上下落差须为 **`36 ~ 60` 格**） |
| `top-connector` | 字符串 | **是** | 连接器 ID | 竖井高端连接器 ID |
| `bottom-connector` | 字符串 | **是** | 连接器 ID | 竖井低端连接器 ID（不可与 `top-connector` 相同） |
| `min-distance` | 整数 | 否 | `2`（`0 ~ 30`） | 下行门距本层入口的最小图距离 |
| `min-separation` | 整数 | 否 | `28`（`0 ~ 256`） | 下行门距本层上行口的最小水平曼哈顿距离（无上行口的首层不受限） |
| `room-multiplier` | 整数 | **是** | **`1` 或 `2`** | 放大 `layout.sizes` 中的房间数，再分配给首层（或首层 + 枢纽层） |
| `initial-rooms-per-floor` | 整数 | **是** | `1 ~ 144` | 每个参与预建的楼层在开局前先放置的普通房间数 |
| `complete-in-background` | 布尔 | **是** | `true` / `false` | 设为 `true` 时在后台异步继续放置剩余房间 |

---

### 2. 楼层字段与逐层覆写矩阵（`layout.floors.<楼层ID>`）

#### 通用楼层字段（所有层可用）

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `rooms` | 字符串列表 | **是** | 非空唯一列表 | 本层普通房间模板池（须全部在 `layout.rooms` 中，且不能复用竖井、入口或枢纽模板） |
| `loot` | 字符串 | **是** | 战利品表 ID | 本层默认宝箱战利品表 |
| `encounter` | 字符串 | **是** | 遭遇表 ID | 本层默认怪物遭遇表 |
| `theme` | 字符串 | 否 | 继承本局主题 | 本层覆盖主题 ID；**非首层显式指定的 `theme` 不可与其他楼层重复** |
| `name` | 字符串 | 否 | 楼层 ID | 楼层友好显示名称（支持 `{lang:...}`） |
| `bonus-rolls` | 整数 | 否 | `0`（`0 ~ 9`） | 本层宝箱额外战利品抽取次数加成 |
| `mob-levels` | 整数 | 否 | `0`（`0 ~ 25`） | 本层怪物额外等级加成（传递给支持等级的刷怪钩子） |
| `max-active-mobs` | 整数 | 否 | `48`（`1 ~ 48`） | 本层同时存在的最大活跃怪物数上限 |
| `max-active-encounters` | 整数 | 否 | `48`（`1 ~ 48`） | 本层同时激活的最大遭遇点数上限 |
| `prebuild` | 布尔 | 否 | 首层与枢纽层默认 `true`<br>单竖井层默认 `false` | 是否在开局阶段预建该层初始房间 |

#### 层间连接（`connection`）

| `connection.type` | 字段 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `shaft` | `entry-template` | **是** | 本层入口房，须在 `layout.rooms` 中，但不能同时放在本层 `rooms` 中，也不能复用竖井或枢纽模板 |
| `shaft` | `staircase`、`top-connector`、`bottom-connector` | 否 | 逐层覆盖 `layout.descent` 的竖井模板和上下连接器 |
| `shaft` | `min-distance`、`min-separation` | 否 | 逐层覆盖 `layout.descent` 的下行门最小图距离（`0 ~ 30`）与最小水平间距（`0 ~ 256`） |
| `hub`（**仅第 2 层**） | `junction` | **是** | 枢纽房，须在 `layout.rooms` 中，不能复用作普通房、入口房或竖井 |
| `hub`（**仅第 2 层**） | `landings` | **是** | 至少 2 组「起点房水平连接器 ID → 枢纽房水平连接器 ID」映射；两房都要另留至少 1 个连接器供本层扩展 |
| `hub`（**仅第 2 层**） | `minimum-stacked-rooms` | **是** | 首层与第 2 层各自至少与对方在水平投影上重叠的普通房间数（`1 ~ 72`）。竖井模板和连接器使用 `layout.descent` 的设置 |

#### 房间预算、清怪门与单竖井层布局覆盖

| 字段 / 规则 | 适用楼层 | 详细约束 |
| :--- | :--- | :--- |
| `quotas.<size>.min` / `max` | 仅当第 2 层为 `hub` 时，首层与第 2 层**必填** | 两层共享 `sizes × room-multiplier`（含枢纽竖井）：两层 `min` 之和 `<= min-rooms × multiplier`，两层 `max` 之和 `>= max-rooms × multiplier`；首层 `min >= minimum-stacked-rooms + 1 + 竖井数`，枢纽层 `min >= minimum-stacked-rooms + 1`，单层上限 `144` |
| `room-count` | 每个 `connection.type: shaft` 的楼层**必填** | 范围 `2 ~ 64`（含本层入口房，连接用的 1 个竖井另计） |
| `clears-to-descend` / `clear-tags` | **任意中间层**（非首层且非末层）可选 | `clears-to-descend`（`0 ~ 64`，默认 `0`）：清空本层指定数量房间遭遇后解锁通往下一层的下行门；`clear-tags` 限定只计入带指定标签的房间。首层与末层禁止配置 |
| `maximum-corridor-rise` | 单竖井层（`shaft`）可选 | 范围 `0 ~ 6`（默认 `0`），覆盖本层走廊最大垂直高差 |
| `required-tags` | 单竖井层（`shaft`）可选 | 覆盖本层保底放置的房间标签数量 |
| `loops` | 单竖井层（`shaft`）可选 | `minimum`/`maximum` 范围为 `0 ~ max(0, room-count - 2)`；`minimum-distance` 为 `2 ~ room-count`；**`maximum-length` 为 `1 ~ 64`（禁止 `0`，不支持 `connect-all-adjacent`）** |

#### 各楼层角色允许字段一览表

| 字段分类 | 首层（第 2 层为 `shaft`） | 首层（第 2 层为 `hub`） | 第 2 层（`hub`） | 任意 `shaft` 层（含第 2 层 `shaft`） |
| :--- | :---: | :---: | :---: | :---: |
| 通用 10 项（`rooms`/`loot`/`encounter`/`theme`/`name`/`bonus-rolls`/`mob-levels`/`max-active-*`/`prebuild`） | ✅ | ✅ | ✅ | ✅ |
| `connection` | ❌ | ❌ | ✅（`hub`） | ✅（`shaft` + 可覆写竖井 5 项） |
| `quotas.<size>.min/max` | ❌ | ✅（必填） | ✅（必填） | ❌ |
| `room-count` | ❌ | ❌ | ❌ | ✅（必填，`2~64`） |
| `clears-to-descend` / `clear-tags` | ❌ | ❌ | ✅（非末层时） | ✅（非末层时） |
| `loops` / `required-tags` / `maximum-corridor-rise` | 沿用顶层 `layout` | 沿用顶层 `layout` | 沿用顶层 `layout` | ✅（本层独立覆写） |

> 仅限顶层 `layout` 全局配置、不可在楼层内覆写的字段：`room-weights`、`maximum-tags`、`minimum-tag-depths`、`minimum-tag-distances`、`district-tags`、`prefer-distinct-rooms`、`avoid-adjacent-repeats`、`minimum-depth`。

{% hint style="info" %}
**地图复现说明**：复现同一张生成地图需要相同的随机种子（`seed`）和内容修订号（预览中的 `revision`）。修改内容包资产后，`revision` 会变化，沿用原种子可能生成不同布局。
{% endhint %}

## Jigsaw 的扩展深度与距离边界

**Jigsaw 的 `size` 是主池扩展深度，`max_distance_from_center` 是空间边界。** 下图让同一套拼图各跑 `size: 3 / 7` 与距离 32 / 96。边界为 32 时，两种深度都只拼了 3 段；扩大到 96 后，主池才分别拼到 3 和 7 段，并有空间放下橙色终结件。图中绿色带只显示实际三维距离边界在 X 轴方向的切片。

![Jigsaw 以 size 3、7 和 max_distance_from_center 32、96 生成；窄边界限制扩展，宽边界可放终结件](../../.gitbook/assets/map-guide-17-jigsaw-limits.png)
