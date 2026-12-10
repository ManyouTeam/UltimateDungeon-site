# 📍兴趣点、变体与零件库

本页覆盖房间内的功能锚点与动态内容组装：`pois`、`variationGroups`、`partLibraries` / `.dparts.json`、`partSockets` 与 `modelSockets` 入口。

如果你要导入外部 `.nbt` / `.schem` 建筑、使用 `poiRules` 自动接管箱子/刷怪笼、接入原版 Jigsaw 拼图池或补充 `block-geometry.json`，请前往下一页：[🏗️外部结构导入与 Jigsaw 拼图池](structure-import-and-jigsaw.md)。

---

## 1. 兴趣点（`pois`）

POI 定义房间内所有玩法锚点：出生点、宝箱、矿脉、刷怪点、交互祭坛/控制台、撤离点与纯空间定位点。

### 完整字段表

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 无 | 房间内唯一 POI ID（匹配 `[a-z0-9_:-]{1,64}`），供 `room-bindings.pois`、`special-rooms`、Power `anchor` 引用 |
| `type` | 字符串 | 是 | 无 | POI 功能类型，见下表 7 种标准类型 |
| `position` | `[X, Y, Z]` | 是 | 无 | POI 所在局部坐标（须在房间 `size` 内） |
| `facing` | 字符串 | 否 | `null` | 方块或实体朝向（`NORTH`/`SOUTH`/`EAST`/`WEST`/`UP`/`DOWN`，随房间旋转自动变换） |
| `blockSlot` | 字符串 | 否 | `null` | 放置在该点的 `@槽位`（须在 `slotContracts` 中声明且不可为 `AIR` 家族）。省略表示不自动放置方块 |
| `state` | 键值映射 | 否 | `{}` | 附加给 `blockSlot` 的方块状态属性（**必须先配置 `blockSlot`**，且不得与槽位契约的 `half`/`type` 冲突） |
| `interactionStand` | `[X, Y, Z]` | 否 | `null` | 玩家与该 POI 交互或寻路可达的站立点。解析器把 `accessPoint` 定义为：`interactionStand` 若存在则取它，否则取 `position`；当 POI 放了实心方块时，务必将 `interactionStand` 设在旁边的空气格 |
| `occupiedBox` | `{min, max}` | 否 | `null` | 多格大型装置的自定义保护包围盒（必须包含 `position` 且在 `reservedVolumes` 内），防止随机零件/模型覆盖 |
| `profile` | 字符串 | 否 | `null` | 预设战利品表或遭遇 ID。对 `loot` / `mob` POI，即使档案的 `room-bindings` 未显式列出该房间，也会自动按此处 `profile` 绑定（`room-bindings` 显式填写时可覆盖） |
| `tags` | 字符串数组 | 否 | `[]` | POI 标签集合，用于目标匹配、房间事件与特殊房间控制 |

### 7 种 POI 类型与校验规则

| `type` 值 | `blockSlot` 要求 | 用途、标签约定与校验规则 |
| :--- | :--- | :--- |
| `start` | 否 | 起点房间的玩家出生点（`start-template` 必须恰好有 `1` 个 `start` 点） |
| `extraction` | `at-point` 模式需要物理方块；`portal` 模式可省略 | 撤离点。定点模式右键或 `/dungeon leave` 撤离；传送门模式将锚点放在门内或紧贴门内的门框上 |
| `loot` | **必须使用 `CHEST` 家族槽位** | 战利品容器点（箱子、木桶、陷阱箱、潜影盒等）。用于随机房间事件奖励箱时加标签 `"room_event_reward"` |
| `vein` | 可选物理矿石槽位 | 可采集矿脉战利品点，可在 `room-bindings.pois` 绑定战利品表与刷新概率 |
| `mob` | 否 | 怪物遭遇刷新点（不要放在起点房用于遭遇）。可打标签供 `hunt` 目标或 `requires-clear` 引用 |
| `altar` | 祭坛/开关需物理方块；商人/物品控制点不设方块 | 通用交互与控制点：用于 `activate` / `repair` / `escort` 主目标、特殊房间 `controls`（含 `merchant-controls`、`item-controls`），以及随机房间事件锚点（需加标签 `"room_event_anchor"`） |
| `anchor` | 否 | 纯空间坐标锚点，供房间 Power（`location.anchor`、`room_world`、`room_objects`、`room_players` 等）定位使用 |

### 示例 1：全部 7 种 `pois` 写法

```json
"pois": [
  { "id": "spawn", "type": "start", "position": [7, 1, 12] },
  {
    "id": "exit_pedestal",
    "type": "extraction",
    "position": [7, 1, 7],
    "blockSlot": "@control_exit",
    "interactionStand": [7, 1, 8]
  },
  {
    "id": "chest_north",
    "type": "loot",
    "position": [7, 1, 2],
    "facing": "SOUTH",
    "blockSlot": "@container",
    "interactionStand": [7, 1, 3],
    "profile": "mossdeep_chest",
    "tags": ["archive_relic"]
  },
  {
    "id": "ore_vein_1",
    "type": "vein",
    "position": [3, 2, 3],
    "blockSlot": "@ore_vein",
    "interactionStand": [4, 1, 3]
  },
  {
    "id": "guard_1",
    "type": "mob",
    "position": [7, 1, 7],
    "tags": ["marked_warden"]
  },
  {
    "id": "shrine_altar",
    "type": "altar",
    "position": [7, 1, 10],
    "blockSlot": "@control_resonator",
    "interactionStand": [7, 1, 9],
    "tags": ["ancient_shrine", "room_event_anchor"]
  },
  { "id": "center_anchor", "type": "anchor", "position": [7, 3, 7] }
]
```

{% hint style="info" %}
`blockSlot` 只能填已在 `slotContracts` 中声明的 `@槽位`（不能直接写 `minecraft:...`）。如果希望在 POI 处放一个固定原版方块（例如磁石或重生锚），先在 `primitives` 里用 `box` 放置该方块，或在 `slotContracts` + 主题中定义对应槽位并在 `blockSlot` 中引用它；同时把 `interactionStand` 设在旁边的空气站立格。
{% endhint %}

---

## 2. 变体组（`variationGroups`）

`variationGroups` 允许同一个房间模板在每次生成时，从多套局部图元方案中按种子确定性地随机抽取一套（例如房间中央随机生成喷泉、乱石堆或祭坛）。

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 房间内唯一变体组 ID（不可与 `partSockets` 的 `id` 重名） |
| `selection` | 字符串 | 是 | 固定为 `"exactly_one"`（每组恰好选中 1 项） |
| `default` | 字符串 | 是 | 默认选项 ID，必须存在于 `choices` 中 |
| `choices` | 数组 | 是 | 至少 1 项；每项包含 `id`、非负权重 `weight`、图元列表 `primitives`（可为空数组 `[]` 表示不放任何东西） |

主题文件 `.theme.yml` 可以通过 `variations.<组ID>.<选项ID>: <新权重>` 覆盖不同主题下的抽取偏好（详见[主题调色板配置](../themes/README.md)）。

```json
"variationGroups": [
  {
    "id": "center_feature",
    "selection": "exactly_one",
    "default": "fountain",
    "choices": [
      {
        "id": "fountain",
        "weight": 3.0,
        "primitives": [
          { "id": "basin", "type": "box", "min": [6, 1, 6], "max": [9, 2, 9], "slot": "@wall_primary" }
        ]
      },
      {
        "id": "rubble",
        "weight": 1.0,
        "primitives": [
          { "id": "rock", "type": "box", "min": [7, 1, 7], "max": [8, 3, 8], "slot": "@wall_primary" }
        ]
      }
    ]
  }
]
```

---

## 3. 零件库（`partLibraries` / `.dparts.json`）与零件插槽（`partSockets`）

如果你希望把常用的家具、掩体、货架、灯柱抽成可复用的模块化小组件，并在多个房间的多个点位随机摆放与旋转，请使用 `partLibraries` + `partSockets`。

### 顶层约束
* `partLibraries` 与 `partSockets` **必须同时出现**（或同时省略），且房间模板必须从磁盘文件加载。
* `partLibraries`：包含 **`1 ~ 8`** 个相对路径字符串（相对于当前 `.droom.json` 所在目录，后缀必须为 `.dparts.json`，不能跳出目录，不可重复引用同一文件）。
* `partSockets`：包含 **`1 ~ 12`** 个插槽定义。
* 所有引用的零件库合计最多 **`64`** 个零件，且零件 `id` 在合并后必须唯一；单个 `.dparts.json` 文件体积不得超过 **`1 MB`（`1,000,000` 字节）**。

### `.dparts.json` 零件库文件格式

```json
{
  "formatVersion": 1,
  "parts": [
    {
      "id": "crate_stack",
      "size": [2, 2, 2],
      "primitives": [
        { "id": "base", "type": "box", "min": [0, 0, 0], "max": [2, 1, 2], "block": "minecraft:barrel[facing=up]" },
        { "id": "top", "type": "box", "min": [0, 1, 0], "max": [1, 2, 1], "block": "minecraft:oak_planks" }
      ]
    },
    {
      "id": "stone_pillar",
      "size": [1, 3, 1],
      "primitives": [
        { "id": "shaft", "type": "pillar", "min": [0, 0, 0], "max": [1, 3, 1], "slot": "@wall_primary" }
      ]
    }
  ]
}
```

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `formatVersion` | 整数 | 是 | 固定为 `1` |
| `parts` | 数组 | 是 | `1 ~ 64` 个零件对象 |
| `parts[].id` | 字符串 | 是 | 零件唯一 ID（`[a-z0-9_:-]{1,64}`） |
| `parts[].size` | `[X, Y, Z]` | 是 | 零件局部外接尺寸（三个正整数） |
| `parts[].primitives` | 数组 | 是 | 零件内部图元列表（与房间 `primitives` 语法完全相同；若引用 `@slot`，调用该零件的房间必须在 `slotContracts` 中声明该槽位） |

### `partSockets` 完整字段表

每个插槽对象**仅允许以下 4 个字段**：

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 插槽唯一 ID（在房间内唯一，且不可与 `variationGroups` 的 `id` 重名） |
| `origin` | `[X, Y, Z]` | 是 | 零件局部 `[0, 0, 0]` 放置到房间中的起始坐标（须在房间 `size` 内） |
| `default` | 字符串 | 是 | 默认选中的候选 `choices[].id` |
| `choices` | 数组 | 是 | **`1 ~ 12`** 个候选对象，且**至少包含 1 个非空候选**（不能所有候选都省略 `part`） |

#### `partSockets[].choices[]` 候选字段表

每个候选对象**仅允许以下 4 个字段**：

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 无 | 本插槽内唯一的选项 ID |
| `part` | 字符串 | 否 | `null`（空选项） | 引用 `partLibraries` 中定义的零件 ID。**省略 `part` 表示该选项为空（不摆放任何零件）** |
| `rotation` | 整数 | 否 | `0` | 零件绕 Y 轴旋转角度（`0`、`90`、`180`、`270`）。**注意：省略 `part` 的空选项严禁填写 `rotation`！** |
| `weight` | 数值 | 是 | 无 | 抽取权重（非负有限小数） |

### 示例 2：`partLibraries` + `partSockets`

```json
"partLibraries": ["mossdeep/furniture.dparts.json"],
"partSockets": [
  {
    "id": "corner_props",
    "origin": [2, 1, 2],
    "default": "crates_north",
    "choices": [
      { "id": "crates_north", "part": "crate_stack", "rotation": 0, "weight": 3.0 },
      { "id": "crates_east", "part": "crate_stack", "rotation": 90, "weight": 2.0 },
      { "id": "pillar", "part": "stone_pillar", "weight": 1.0 },
      { "id": "empty", "weight": 1.0 }
    ]
  }
]
```

{% hint style="tip" %}
**两项重要机制：**
1. **自动防碰撞校验**：解析器会对每个候选零件旋转后的占地盒 `[origin, origin + rotatedSize)` 执行检查，确保它完全位于 `reservedVolumes` 内，且**不会**与任何连接器（`aperture`、`insideStand`、`anchor` 站立区）、任何 POI（`accessPoint` 站立区、`occupiedBox` 或方块格）或房间内其他 `partSockets` 的任何候选占地重叠。
2. **主题权重覆盖**：解析器内部会把每个 `partSocket` 转换为一个同名的 `VariantGroup`。因此，你可以直接在主题文件 `.theme.yml` 的 `variations.<插槽ID>.<选项ID>` 中覆盖不同主题下该插槽各个零件（含空选项）的抽取权重！
{% endhint %}

---

## 4. 3D 展示模型插槽（`modelSockets`）

在房间模板顶层声明 `modelSockets`（每房最多 `8` 个），可在指定坐标摆放由 DisplayMotion 渲染的 3D 静态或动画展示模型（支持 `fixed` 固定地标、`preload` 开局预加载与 `pool` 权重随机池，房间旋转时位置与朝向自动变换）。

完整安装步骤、模型预设 `.model.yml` 编写、内置 `.yml` / Blockbench / BD Engine 资产格式、`modelSockets` 完整字段表与避坑指南，请见独立专页：
👉 **[🗿3D 展示模型与动画（DisplayMotion）](../display-models.md)**
