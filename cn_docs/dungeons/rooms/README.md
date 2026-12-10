# 🧱房间模板规范（`.droom.json`）

UltimateDungeon 采用**几何结构模板**（`.droom.json`）与**主题调色板**（`.theme.yml`）解耦的设计：房间模板定义体素空间、抽象材质槽位（`@slot`）、拼接门洞（`connectors`）、兴趣点（`pois`）、随机零件与 3D 展示模型；主题调色板负责将 `@slot` 渲染为具体的 Minecraft 方块（见[主题调色板配置](../themes/README.md)）。

### 坐标系快速说明
* **局部坐标**：以房间最小角 `[0, 0, 0]` 为原点（`+X` 向东、`+Y` 向上、`+Z` 向南）。
* **半开区间（`half_open`）**：所有包围盒均包含 `min`、不包含 `max`。例如地板 `min: [0, 0, 0]`、`max: [11, 1, 11]` 覆盖 `X = 0..10`、`Y = 0`、`Z = 0..10`，站在地板上的玩家脚部坐标为 `Y = 1`。
* **通用 ID 规范**：房间模板 `id` 以及模板内大部分元素（图元、连接器、POI、变体组、楼层区、零件等）的 ID 必须匹配正则 `[a-z0-9_:-]{1,64}`；其中房间文件名 `<id>.droom.json` 建议仅使用 `[a-z0-9_-]{1,64}`（游戏内 `/dungeon template` 磁盘热读取按此格式匹配文件名）。

---

## Reference（顶层字段、尺寸上限与契约）

### 1. 顶层字段一览

房间模板保存在内容包的 `rooms/` 目录下（支持子目录），文件名为 `<房间ID>.droom.json`，须为严格格式 JSON（不允许重复键、不允许尾逗号，最大嵌套深度 `64`）：

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `formatVersion` | 整数 | 是 | 无 | 模板协议版本，固定为 `1` |
| `boundsConvention` | 字符串 | 否 | `"half_open"` | 包围盒坐标约定；仅支持 `"half_open"`（含 `min`、不含 `max`），省略时默认为 `"half_open"`，填写其他值会直接报错 |
| `id` | 字符串 | 是 | 无 | 房间唯一 ID，匹配 `[a-z0-9_:-]{1,64}`，须与文件名 `<id>.droom.json` 一致 |
| `size` | `[X, Y, Z]` | 是 | 无 | 房间外接包围盒尺寸（三个正整数），具体上限见下方**尺寸与体素限制** |
| `tags` | 字符串数组 | 否 | `[]` | 房间标签（如 `"start"`、`"objective"`、`"geode"`），用于目标、楼层池和连接器 `targetRoomTags` 筛选 |
| `allowedRotations` | 整数数组 | 否 | `[0, 90, 180, 270]` | 允许生成器旋转放置的角度子集（仅限 `0`、`90`、`180`、`270`，不可重复） |
| `reservedVolumes` | 包围盒数组 | 否 | `[0, 0, 0] ~ size` | L 形/不规则房间的实际碰撞占用盒列表（详见[几何图元与连接器](geometry-and-connectors.md)） |
| `slotContracts` | 对象 | 是 | 无 | 声明本房间用到的所有 `@槽位名` 及其几何/光照契约（纯原版方块房间可写 `{}`） |
| `primitives` | 数组 | 是 | 无 | 几何体素图元列表（纯依赖 `voxelAsset` 导入时可传 `[]`） |
| `connectors` | 数组 | 是 | 无 | 与走廊或相邻房间对接的门洞接口列表（独立测试房可传 `[]`） |
| `connectorOpenings` | 对象 | 否 | `{}` | 仅当某连接器实际被接通时才执行的开洞图元（见[几何图元与连接器](geometry-and-connectors.md)） |
| `pois` | 数组 | 是 | 无 | 兴趣点（出生点、刷怪点、宝箱、祭坛、矿脉、撤离点、锚点）列表 |
| `voxelAsset` | 对象 | 否 | `null` | 外部 `.nbt` 或 `.schem` 结构导入配置（见[外部结构导入与 Jigsaw 拼图池](structure-import-and-jigsaw.md)） |
| `variationGroups` | 数组 | 否 | `[]` | 房间内部结构随机变体组（见[兴趣点、变体与零件库](pois-and-parts.md)） |
| `partLibraries` / `partSockets` | 数组 | 否 | 省略 | 引用 `1 ~ 8` 个 `.dparts.json` 零件库并在 `1 ~ 12` 个插槽随机拼装，两者必须成对出现（见[兴趣点、变体与零件库](pois-and-parts.md)） |
| `modelSockets` | 数组 | 否 | `[]` | 3D 展示模型插槽列表，每房最多 `8` 个（见[3D 展示模型与动画](../display-models.md)） |
| `floorZones` | 数组 | 否 | `[]` | 多层错落房间的高低区域连通声明（`id`、`priority`、`min`、`max`、`connects`） |
| `validation` | 对象 | 否 | 见下方默认值 | 离线几何校验开关；**只要出现该字段，就必须填写 `"minimumClearance": 2`** |

#### 尺寸与体素限制

| 模板类型 | 单轴上限 | 总格数上限（`X × Y × Z`） | 文件体积上限 |
| :--- | :--- | :--- | :--- |
| 纯图元模板（未配置 `voxelAsset`） | `X <= 96`、`Y <= 80`、`Z <= 96` | `<= 490,000` 格 | MCP 写入单模板 `<= 1 MB` |
| 含 `voxelAsset` 的结构导入模板 | 结构文件单轴 `<= 256` | `<= 8,388,608` 格（8 Mi 格） | 单个 `.nbt` / `.schem` 压缩文件 `<= 16 MiB` |

---

### 2. 槽位契约（`slotContracts`）

**`@槽位名` 不是写死的枚举，可以完全自由命名**（格式须匹配 `@[a-z][a-z0-9_]*`，且不能使用系统保留名 `@air`）。唯一的约束是：**房间 `slotContracts` 里声明了哪些 `@xxx`，所套用主题文件（`.theme.yml`）的 `palette:` 下就必须定义同名的 `@xxx`**，且 `family` 与契约条件完全兼容。

如果想直接复用内置主题（如 `mossdeep`、`greyward`），可参考以下常见约定槽位名：

| 常见槽位名 | 常用 `family` | 典型用途 |
| :--- | :--- | :--- |
| `@wall_primary` | `FULL_CUBE` | 主墙体、未连通门洞封堵（`sealSlot`）以及走廊外壳（走廊强制依赖） |
| `@wall_accent` | `FULL_CUBE` | 墙裙、门框、装饰线条 |
| `@floor` | `FULL_CUBE` | 房间地面与走廊地面（通常配 `supportsStanding: true`，走廊强制依赖） |
| `@stairs` | `STAIRS` | 楼梯/斜坡图元与有高差的走廊台阶 |
| `@railing` | `FENCE` | 栏杆、护栏 |
| `@light` | `FULL_CUBE` | 照明光源方块（通常配 `minEmission: 10`） |
| `@container` | `CHEST` | 战利品宝箱 POI（通常配 `type: "single"`） |
| `@cave_skin` / `@cave_roof` / `@cave_floor` | `ROCK_SURFACE` | 自然洞穴侧壁、顶板、地面（配合主题噪点雕刻） |
| `@mine_rock` | `FULL_CUBE` | 自然矿道走廊填充岩石 |

#### 单个槽位契约字段

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `family` | 字符串 | 是 | 无 | 仅支持下方 12 种几何家族 |
| `supportsStanding` | 布尔 | 否 | `FULL_CUBE`/`STAIRS`/`AXIS` 默认 `true`，其余 `false` | 该槽位方块是否必须能够支撑玩家与怪物站立 |
| `minEmission` | 整数 | 否 | `0` | 最低方块发光等级要求（`0 ~ 15`），用于确保 `@light` 等槽位提供照明 |
| `connectionGroup` | 字符串 | 否 | `null` | 栅栏/墙/玻璃板连接组约束（如 `"wooden_fence"`），不可为空白字符串 |
| `half` | 字符串 | 否 | `null` | 台阶/楼梯默认上下半格属性（`"bottom"` 或 `"top"`），不可为空白字符串 |
| `type` | 字符串 | 否 | `null` | 容器或台阶默认类型属性（如箱子 `"single"` 防止合并；台阶 `"bottom"`/`"top"`/`"double"`） |

#### 12 种 `family` 取值含义

| `family` 值 | 对应方块类别与用途 |
| :--- | :--- |
| `FULL_CUBE` | 完整实心方块（石砖、木板、凝灰岩砖、海晶灯等墙体/地面/光源方块） |
| `STAIRS` | 楼梯方块（配合 `half` 控制正倒置；`stairs` 图元强制要求此家族） |
| `SLAB` | 台阶/半砖（配合 `half` 与 `type`） |
| `FENCE` | 栅栏类方块（如橡木栅栏，配合 `connectionGroup` 校验连接） |
| `WALL` | 墙体类方块（如圆石墙，配合 `connectionGroup` 校验连接） |
| `PANE` | 玻璃板、铁栏杆等薄片连接方块（配合 `connectionGroup`） |
| `CHEST` | 容器方块（箱子、木桶、陷阱箱、潜影盒等；`loot` POI 必须使用此类） |
| `CAMPFIRE` | 营火类方块（营火、灵魂营火） |
| `AXIS` | 带轴向属性的方块（原木、玄武岩、锁链、下界传送门等） |
| `FLUID` | 流体方块（水、岩浆） |
| `AIR` | 空气/虚空占位（不可用于 POI `blockSlot`） |
| `ROCK_SURFACE` | 可雕刻洞穴岩面（配合主题 `wall-noise` / `surface-noise` 生成凹凸起伏） |

{% hint style="danger" %}
**`ROCK_SURFACE` 的两项硬性约束（极易踩坑）：**
1. **契约字段限制**：当 `family` 为 `"ROCK_SURFACE"` 时，**严禁**设置 `supportsStanding: true`、`minEmission`（非 `0`）、`connectionGroup`、`half` 或 `type`——触发任意一项都会在加载时直接报错（原因：岩面可能被噪点雕空为空气，不能承诺支撑、光照或连接）。
2. **必须贴靠具体 `minecraft:` 实心背衬**：在主题启用 `wall-noise`（且配置了 `amplitude`）或 `surface-noise` 时，系统会在紧邻方向检查是否存在**非空气且不以 `@` 开头的具体 `minecraft:` 实心背衬方块**。如果你把 `@cave_skin` 贴在 `@wall_primary` 槽位后面，而不是贴在 `minecraft:stone` 等具体方块后面，噪点雕刻会判定无背衬并把整层 `@cave_skin` 全部削成空气！详见[材质槽位、采样与噪点](../themes/palette-and-noise.md#3-岩壁与顶底起伏噪点wall-noise--surface-noise)。
{% endhint %}

---

### 3. 几何校验配置（`validation`）

`validation` 用于控制加载期与 `/dungeon template validate` 的离线几何与连通性校验。如果省略整个 `validation` 对象，插件会使用下表默认值；**一旦在 JSON 中写了 `"validation": { ... }`，就必须同时包含 `"minimumClearance": 2`**，否则解析器会直接报错。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `minimumClearance` | 整数 | 出现 `validation` 时**必填** | `2` | 玩家通行最小头部净空，格式版本 1 固定必须填 `2` |
| `requireAllConnectorsConnected` | 布尔 | 否 | `true` | 是否要求房间内所有连接器彼此在内部可达 |
| `requireAllVariations` | 布尔 | 否 | `true` | 是否穷举校验所有 `variationGroups` 组合（注：房间包含 `partSockets` 时始终穷举校验） |
| `includePoiOccupancy` | 布尔 | 否 | `true` | 寻路校验时是否将带方块或 `occupiedBox` 的 POI 视为实心障碍 |
| `allowStepJumps` | 布尔 | 否 | `false` | 设为 `true` 时，允许离线寻路把「无楼梯的单格高度差」视为可跳跃通过（适合自然洞穴起伏地面或跳台房） |

```json
"validation": {
  "minimumClearance": 2,
  "allowStepJumps": true
}
```

---

## Example（完整模板示例）

### 示例 1：完整最小起点房（带传送门撤离）

不依赖主题槽位，直接用原版方块即可运行，包含地板、`nether_portal` 门框、出生点与撤离点：

```json
{
  "formatVersion": 1,
  "boundsConvention": "half_open",
  "id": "portal_entry",
  "size": [9, 6, 9],
  "tags": ["start"],
  "allowedRotations": [0, 90, 180, 270],
  "slotContracts": {},
  "primitives": [
    { "id": "floor", "type": "box", "min": [0, 0, 0], "max": [9, 1, 9], "block": "minecraft:polished_deepslate" },
    { "id": "portal_left", "type": "box", "min": [2, 1, 4], "max": [3, 4, 5], "block": "minecraft:chiseled_deepslate" },
    { "id": "portal_right", "type": "box", "min": [6, 1, 4], "max": [7, 4, 5], "block": "minecraft:chiseled_deepslate" },
    { "id": "portal_lintel", "type": "box", "min": [2, 4, 4], "max": [7, 5, 5], "block": "minecraft:deepslate_tiles" },
    { "id": "portal_surface", "type": "box", "min": [3, 1, 4], "max": [6, 4, 5], "block": "minecraft:nether_portal[axis=x]" }
  ],
  "connectors": [],
  "pois": [
    { "id": "spawn", "type": "start", "position": [4, 1, 7] },
    { "id": "return_gate", "type": "extraction", "position": [4, 1, 4] }
  ]
}
```

**逐项说明：**
* `slotContracts: {}`：本例全用原版固定方块，不需要主题抽象槽位，所以留空对象。
* `primitives`：按顺序绘制 `Y = 0` 地板、左右门柱、门楣与中间 `3×3` 的 `nether_portal[axis=x]`。
* `connectors: []`：独立单房示例未接走廊；正式参与生成的房间至少应配置 `1` 个连接器。
* `pois`：`spawn`（`type: start`）设定出生点 `[4, 1, 7]`；`return_gate`（`type: extraction`）放在传送门方块内作为撤离锚点。

### 示例 2：`slotContracts`、`reservedVolumes`、`floorZones` 与 `validation`

```json
{
  "slotContracts": {
    "@wall_primary": { "family": "FULL_CUBE" },
    "@floor": { "family": "FULL_CUBE", "supportsStanding": true },
    "@light": { "family": "FULL_CUBE", "minEmission": 10 },
    "@railing": { "family": "FENCE", "connectionGroup": "wooden_fence" },
    "@container": { "family": "CHEST", "type": "single" },
    "@cave_skin": { "family": "ROCK_SURFACE" }
  },
  "reservedVolumes": [
    { "min": [10, 0, 0], "max": [21, 19, 41] },
    { "min": [0, 0, 4], "max": [10, 14, 24] }
  ],
  "floorZones": [
    {
      "id": "ground",
      "priority": 0,
      "min": [0, 1, 0],
      "max": [31, 6, 41],
      "connects": ["upper_deck"]
    },
    {
      "id": "upper_deck",
      "priority": 1,
      "min": [10, 6, 0],
      "max": [21, 14, 20],
      "connects": ["ground"]
    }
  ],
  "validation": {
    "minimumClearance": 2,
    "allowStepJumps": true
  }
}
```

---

## 本组导航

* [📐几何图元与连接器](geometry-and-connectors.md)：8 种 `primitives` 精确字段限制、`connectors`、`openingSizes`、`connectorOpenings`、`reservedVolumes` 与 `floorZones`。
* [📍兴趣点、变体与零件库](pois-and-parts.md)：7 种 `pois`、`variationGroups`、`partLibraries` / `.dparts.json`、`partSockets` 与 `modelSockets` 入口。
* [🏗️外部结构导入与 Jigsaw 拼图池](structure-import-and-jigsaw.md)：`voxelAsset` 完整 12 字段、`poiRules`、`jigsawPools` / `jigsawSockets`、结构处理器与 `block-geometry.json`。
* [🛠️创作工作流、预览命令与 MCP 工具](tools-and-mcp.md)：建模路线选择、`/dungeon template`、`/dungeon roomdebug` 联调闭环与内置 `mcp-server`。
