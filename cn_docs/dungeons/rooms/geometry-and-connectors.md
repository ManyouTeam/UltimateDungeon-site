# 📐几何图元与连接器

本页覆盖房间几何构建的全部核心块：`primitives`、`connectors`（含 `openingSizes`）、`connectorOpenings`、`reservedVolumes` 与 `floorZones`。

---

## 1. 几何图元（`primitives`）

`primitives` 按数组顺序依次绘制，后面的图元会覆盖前面同一坐标的方块。所有图元 ID 在同一房间模板内（含 `variationGroups` 和 `connectorOpenings`）必须唯一，且包围盒不得超出房间 `size`。

`type` **仅支持以下 8 种取值**，请严格注意每种图元对 `slot` 与 `block` 的允许范围：

| `type` | 允许的材质字段 | 其余必填与可选字段 | 说明 |
| :--- | :--- | :--- | :--- |
| `box` | **`slot` 或 `block` 二选一** | `id`, `min`, `max` | 填充实心长方体 `[min, max)`；`block` 必须是 `minecraft:...` 原版方块状态 |
| `pillar` | **`slot` 或 `block` 二选一** | `id`, `min`, `max` | 填充实心柱体 `[min, max)`（生成行为与 `box` 一致，语义上标识立柱） |
| `bridge` | **`slot` 或 `block` 二选一** | `id`, `min`, `max` | 填充实心桥面 `[min, max)`（生成行为与 `box` 一致，语义上标识连桥） |
| `hollow_box` | **仅允许 `slot`**（不可写 `block`） | `id`, `min`, `max`, 可选 `thickness`（默认 `1`，须 `>= 1`） | 构建壁厚为 `thickness` 的空心壳体，内部写入空气 |
| `carve` | **不可写 `slot` 或 `block`** | `id`, `min`, `max` | 将 `[min, max)` 区域挖空为 `minecraft:air` |
| `arch` | **仅允许 `slot`**（不可写 `block`） | `id`, `min`, `max`, `opening`（`{min, max}`，须包含于外框内）, `axis`（`"X"` 或 `"Z"`） | 构建带门洞开孔的拱门隔断（`opening` 内部保留原状不覆写） |
| `stairs` | **仅允许 `slot`**（必须是 `STAIRS` 家族槽位） | `id`, `origin`, `direction`（`NORTH`/`SOUTH`/`EAST`/`WEST`）, `width`, `steps`, `rise`, `run`, 可选 `widthAxis`（须垂直于 `direction` 的 `"X"` 或 `"Z"`）、`fillBelow`（`{minY, slot}`，`slot` 须为 `@slot` 或 `@air`） | 沿水平方向逐级抬升生成楼梯；每级表面上方须保留 2 格净空，否则校验报 `BLOCKED_STAIR` |
| `ascii_layer` | **仅允许 `@slot`、`@air` 或 `"$skip"`**（不可写 `minecraft:...`） | `id`, `origin`（`[x,y,z]`）, `rows`（等宽字符串数组，沿 `+Z` 展开，每行沿 `+X`）, `legend`（单字符到目标值的映射） | 用 1 格高字符画快速绘制柱网、地面花纹或迷宫隔断 |

{% hint style="warning" %}
**常见报错提醒：**
* 只有 `box`、`bridge`、`pillar` 支持直接写 `"block": "minecraft:..."`，且 `block` 与 `slot` 互斥（不能同时写，也不能都省略）。
* `hollow_box`、`arch`、`stairs` 只能填 `"slot": "@..."`（或 `@air`），直接写 `block` 会解析失败。
* `ascii_layer.legend` 的值只能是已声明的 `@slot`、`"@air"` 或 `"$skip"`，不能写 `minecraft:...`。
* 所有 `minecraft:...` 固定方块都会经过离线方块几何库查询；若使用了较新原版方块报 `Missing offline block geometry`，请在内容包根目录 `block-geometry.json` 中补充定义（见[外部结构导入与 Jigsaw 拼图池](structure-import-and-jigsaw.md#5-补充离线方块几何block-geometryjson)）。
{% endhint %}

### 示例 1：综合使用 6 种图元

```json
"primitives": [
  {
    "id": "outer_shell",
    "type": "hollow_box",
    "min": [0, 0, 0],
    "max": [15, 8, 15],
    "slot": "@wall_primary",
    "thickness": 1
  },
  {
    "id": "floor_pad",
    "type": "box",
    "min": [1, 0, 1],
    "max": [14, 1, 14],
    "slot": "@floor"
  },
  {
    "id": "skylight_hole",
    "type": "carve",
    "min": [6, 7, 6],
    "max": [9, 8, 9]
  },
  {
    "id": "center_arch",
    "type": "arch",
    "min": [2, 1, 7],
    "max": [13, 6, 8],
    "slot": "@wall_primary",
    "axis": "X",
    "opening": { "min": [6, 1, 7], "max": [9, 4, 8] }
  },
  {
    "id": "altar_steps",
    "type": "stairs",
    "origin": [6, 1, 10],
    "direction": "NORTH",
    "width": 3,
    "steps": 3,
    "rise": 1,
    "run": 1,
    "slot": "@stairs",
    "fillBelow": { "minY": 1, "slot": "@wall_primary" }
  },
  {
    "id": "pillar_grid",
    "type": "ascii_layer",
    "origin": [2, 1, 2],
    "rows": [
      "P...P",
      ".....",
      "..L..",
      ".....",
      "P...P"
    ],
    "legend": {
      "P": "@wall_primary",
      "L": "@light",
      ".": "$skip"
    }
  }
]
```

---

## 2. 连接器（`connectors`）

连接器描述房间对外拼接走廊或其他房间的门洞。房间模板里声明的每个连接器都会参与连通性校验。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 无 | 房间内唯一 ID（`[a-z0-9_:-]{1,64}`，如 `north`、`upper`） |
| `facing` | 字符串 | 是 | 无 | 朝向房间外部的法向：`NORTH`、`SOUTH`、`EAST`、`WEST`、`UP`、`DOWN` |
| `anchor` | `[X, Y, Z]` | 是 | 无 | 门洞底部中心锚点坐标，**必须位于 `aperture` 内** |
| `aperture` | `{min, max}` | 是 | 无 | 门洞净空包围盒，具体维度规则见下文 |
| `width` / `height` | 整数 | 是 | 无 | 门洞宽与高（`width >= 1`；水平门洞 `height >= 2`，垂直门洞 `height >= 1`；常规步行走廊为 `3 × 3`） |
| `tag` | 字符串 | 是 | 无 | 非空接口规格标签（两端 `tag` 必须完全一致才能对接，如 `"walk_3x3"`） |
| `insideStand` | `[X, Y, Z]` | 是 | 无 | 门洞内侧玩家落脚校验点（脚下需有支撑且上方 2 格净空） |
| `sealSlot` | 字符串 | 是 | 无 | 未被选用连通时用于封堵门洞的 `@槽位`（不可为 `@air`），同时也是 `room_close_passage` 封门材质 |
| `weight` | 数值 | 否 | `1.0` | 生成树扩展时选用该门洞的相对权重（须 `>= 0`） |
| `traversal` | 字符串 | 否 | `"walk"` | 通行方式，仅支持 `"walk"`、`"stairs"`、`"ladder"`、`"lift"`；两端 `traversal` 必须一致；**`UP`/`DOWN` 不可使用 `"walk"`** |
| `targetRoomTags` | 字符串数组 | 否 | `[]` | 最多 `16` 个房间标签（每个匹配 `[a-z0-9_:-]{1,64}`）。非空时采用 **OR 匹配**：目标房间只要带有其中**任意一个**标签即可对接 |
| `openingSizes` | 对象数组 | 否 | `[]` | 可变门洞候选尺寸列表（`{ "width": ..., "height": ... }`），规则见下文 |

### 水平与垂直 `aperture` 的精确约束
* **水平连接器（`NORTH`/`SOUTH`/`EAST`/`WEST`）**：
  * 沿 `facing` 方向的厚度（进深）必须恰好为 **`1`**；
  * 横向宽度必须等于 `width`，纵向高度必须等于 `height`（且 `>= 2`）；
  * `anchor.y` 必须等于 `aperture.min.y`（锚点位于门洞最底行）；
  * 校验器会同时检查 `insideStand` 与 `anchor` 两者都可站立。
* **垂直连接器（`UP`/`DOWN`）**：
  * `aperture` 必须占据单一水平面，即 `aperture.max.y - aperture.min.y == 1`；
  * `traversal` 不可为 `"walk"`（通常用 `"ladder"` 或 `"lift"`）。

### 可变门洞尺寸（`openingSizes`）

未填写 `openingSizes` 时，接口按固定 `width × height` 拼接。水平非 Jigsaw 的 `walk` 接口可以额外声明多个候选尺寸：

```json
{
  "id": "north_0",
  "anchor": [11, 4, 0],
  "facing": "NORTH",
  "aperture": { "min": [9, 4, 0], "max": [14, 8, 1] },
  "width": 5,
  "height": 4,
  "tag": "walk_3x3",
  "insideStand": [11, 4, 2],
  "sealSlot": "@wall_primary",
  "openingSizes": [
    { "width": 3, "height": 3 },
    { "width": 4, "height": 3 },
    { "width": 5, "height": 4 }
  ]
}
```

**`openingSizes` 校验与协商规则：**
* 仅限水平（`NORTH`/`SOUTH`/`EAST`/`WEST`）、`traversal: "walk"`、非 Jigsaw 的连接器。
* 最大尺寸限制：`width <= 12`、`height <= 12`；候选列表最多 **`16`** 项且不可重复。
* 候选列表**必须包含**最大门洞尺寸本身（即 `{ "width": width, "height": height }`）；其余候选须满足 `1 <= w <= width`、`2 <= h <= height`，且能在 `aperture` 范围内围绕 `anchor` 居中放置。
* 房间几何必须保证**最大门洞**整条门槛及其紧邻室内踏面都有完整支撑和 2 格净空（否则校验报 `UNSAFE_VARIABLE_DOOR`）。
* 拼接时两端从共有尺寸中按种子随机选择；缩小门洞后多出的边缘由 `sealSlot` 封堵，锚点与站位不变。固定截面的自定义走廊模块（`corridor-modules`）仍保留原有门洞尺寸。

---

## 3. 动态开洞（`connectorOpenings`）

如果房间的外墙（尤其是洞穴类房间或 `.nbt` 结构）在默认状态下是完整封闭的岩壁，你希望**只有当该侧连接器实际被接通时才挖开门洞**、未接通时保留原生态外墙而不被 `sealSlot` 替换，就可以使用 `connectorOpenings.<连接器ID>`。

{% hint style="danger" %}
**`connectorOpenings` 的 4 条严格约束（缺一不可）：**
1. **基底墙面必须是具体 `minecraft:` `FULL_CUBE`**：在执行 `connectorOpenings` 之前，该连接器 `aperture` 内的每一个体素都必须是**具体的 `minecraft:` 完整实心方块**（例如 `minecraft:stone`），**不能是 `@wall_primary` 等抽象槽位，也不能是空气**（否则编译报错 `Base room needs a solid rock face at <connectorId>`）。
2. **仅允许 `box` 与 `carve` 图元**：`connectorOpenings.<id>` 数组内只能写 `type: "box"` 或 `type: "carve"`。
3. **空间隔离要求**：开洞图元必须完全位于 `reservedVolumes` 内，且**不得**与房间内任何其他连接器的 `aperture`、`insideStand`（及其上方 1 格），或任何 POI 的 `position`、`accessPoint`（及其上方 1 格）、`occupiedBox` 重叠。
4. **必须完全挖通整个 `aperture`**：开洞图元列表必须覆盖并挖空（写入空气）该连接器 `aperture` 内的每一个体素。
{% endhint %}

### 示例 2：普通北门 + 带 `connectorOpenings` 的动态开洞南门

假设 `15 × 8 × 15` 房间，地板在 `Y = 0`，南墙 `Z = 14` 用具体实心方块 `minecraft:stone` 封实（而不是 `@wall_primary`），并配置 `connectorOpenings.south`：

```json
"primitives": [
  {
    "id": "outer_shell",
    "type": "hollow_box",
    "min": [0, 0, 0],
    "max": [15, 8, 15],
    "slot": "@wall_primary",
    "thickness": 1
  },
  {
    "id": "floor_pad",
    "type": "box",
    "min": [1, 0, 1],
    "max": [14, 1, 14],
    "slot": "@floor"
  },
  {
    "id": "north_door_carve",
    "type": "carve",
    "min": [6, 1, 0],
    "max": [9, 4, 1]
  },
  {
    "id": "south_rock_face",
    "type": "box",
    "min": [6, 1, 14],
    "max": [9, 4, 15],
    "block": "minecraft:stone"
  }
],
"connectors": [
  {
    "id": "north",
    "facing": "NORTH",
    "anchor": [7, 1, 0],
    "width": 3,
    "height": 3,
    "tag": "walk_3x3",
    "weight": 1.0,
    "aperture": { "min": [6, 1, 0], "max": [9, 4, 1] },
    "insideStand": [7, 1, 1],
    "sealSlot": "@wall_primary"
  },
  {
    "id": "south",
    "facing": "SOUTH",
    "anchor": [7, 1, 14],
    "width": 3,
    "height": 3,
    "tag": "walk_3x3",
    "weight": 1.0,
    "aperture": { "min": [6, 1, 14], "max": [9, 4, 15] },
    "insideStand": [7, 1, 13],
    "sealSlot": "@wall_primary"
  }
],
"connectorOpenings": {
  "south": [
    {
      "id": "south_gate_carve",
      "type": "carve",
      "min": [6, 1, 14],
      "max": [9, 4, 15]
    }
  ]
},
"validation": {
  "minimumClearance": 2,
  "allowStepJumps": false
}
```

**说明**：
* `north` 门洞在 `primitives` 中已提前挖空；若未连通，生成器用 `sealSlot`（`@wall_primary`）封堵。
* `south` 门洞基底由 `south_rock_face` 填入具体实心方块 `minecraft:stone`；仅当 `south` 实际连通时，才执行 `connectorOpenings.south` 中的 `south_gate_carve` 把 `3 × 3` 门洞挖通；未连通时保留 `minecraft:stone` 原貌。

---

## 4. 不规则占用盒（`reservedVolumes`）与多层区域（`floorZones`）

### `reservedVolumes`
* 默认情况下，房间占用的碰撞空间是整个外接盒 `[0, 0, 0] ~ size`。
* 对于 L 形、T 形、阶梯形或带庭院凹槽的大型房间，可以用 `reservedVolumes` 列出多个 `{ "min": [...], "max": [...] }` 子包围盒，把空白拐角让给其他房间或走廊使用，大幅提高布局紧凑度与生成成功率。
* 所有非空气结构方块、POI `occupiedBox`、`partSockets` 零件占地、`modelSockets` 占用盒以及 `connectorOpenings` 图元都必须完全落在 `reservedVolumes` 之内。

### `floorZones`
* 用于多层错落房间（如回廊、高台、上下层大厅）声明楼层分区与逻辑连通关系，帮助离线校验与运行时楼层归属判定。
* 每个区域包含：`id`（房间内唯一）、`priority`（整数优先级）、`min`、`max`（包围盒须在 `size` 内）、`connects`（目标区域 ID 数组，不可指向自身且必须全部存在）。
* **相同 `priority` 的两个 `floorZones` 不得在空间上重叠**；若两区需要局部嵌套，请给内层区域更高的 `priority`。
