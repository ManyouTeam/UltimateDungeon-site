# 🚪程序化走廊与地下水道

连接相邻房间门洞的程序化走廊支持四种表现形式：
1. **规整人工走廊**（`corridors.<straight|bend|stairs>`）
2. **自定义横截面走廊模块**（`corridor-modules`，可单独使用）
3. **自然起伏矿道走廊**（`corridor-modules` + `corridor-noise` + `decorations`）
4. **地下水道走廊**（在副本档案中通过 `waterway-junction-tag` 启用）

> 使用走廊前，请确保主题 `palette` 已定义必需的 `@floor`（`FULL_CUBE` 且 `supportsStanding: true`）、`@wall_primary`（`FULL_CUBE`），以及存在高差时的 `@stairs`（`STAIRS`）。

**先选走廊形态，再调灯。** 规整走廊用 `lighting` 决定光源在侧墙、顶部还是地面。`spacing: 3` 比 8 排得更密。模块改变通道轮廓，矿道再用噪点扭出岩壁，水道则保留固定河床和水深。

![规整走廊、ASCII 模块、自然矿道和水道的渲染；人工走廊比较三种灯位与间隔 3、8](../../.gitbook/assets/map-guide-09-corridor-styles.png)

---

## 1. `corridors.<straight|bend|stairs>`

为直道（`straight`）、转角（`bend`）与阶梯（`stairs`）三种走廊形态配置地砖镶嵌、墙裙装饰边与规律照明：

| 字段 | 类型 | 必填 | 槽位几何要求与说明 |
| :--- | :--- | :--- | :--- |
| `floor-inlay` | 字符串 | 是 | 走廊地面镶嵌槽位名（如 `'@floor'`）：必须是 **`FULL_CUBE` 且 `supportsStanding: true`** |
| `trim` | 字符串 | 是 | 墙裙/肋拱装饰边槽位名（如 `'@wall_accent'`）：必须是 **`FULL_CUBE`** |
| `light` | 字符串 | 是 | 照明方块槽位名（如 `'@light'`）：必须是 **`FULL_CUBE`、`supportsStanding: true` 且 `lightEmission > 0`** |
| `spacing` | 整数 | 是 | 装饰肋拱与照明灯具的间隔格数，范围 `2 ~ 16` |
| `lighting` | 字符串 | 是 | 灯具嵌入位置：`wall`（侧壁）、`ceiling`（顶棚）或 `floor`（地面） |
| `decorations` | 映射节 | 否 | **仅 `straight` 直道且同时配置了 `corridor-noise` 时可用**；省略时默认不放置装饰（`slots: {}`、`spacing: 2`、`limit: 0`、`chance: 0.0`），详见下表 |

#### `corridors.straight.decorations` 完整字段表

配置 `decorations` 节时，以下 4 个子键**均须填写**（且须同时启用 `corridor-noise` 与 `corridor-modules`）：

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `slots` | 映射节 | **是** | 仅允许键 `niche`（壁龛）、`beam`（顶梁）、`shoulder`（路肩），每个值必须映射到主题 `palette` 中的 **`FULL_CUBE`** 槽位 |
| `spacing` | 整数 | **是** | 相邻装饰的最小间隔格数，范围 `2 ~ 32` |
| `limit` | 整数 | **是** | 单条走廊允许放置的最大装饰总数，范围 `0 ~ 16` |
| `chance` | 小数 | **是** | 每个候选位置生成装饰的概率，范围 `0.0 ~ 1.0` |

```yaml
corridors:
  straight:
    floor-inlay: '@floor'
    trim: '@wall_accent'
    light: '@light'
    spacing: 5
    lighting: wall
    decorations:
      slots:
        niche: '@detail_niche'
        beam: '@detail_beam'
        shoulder: '@detail_shoulder'
      spacing: 3
      limit: 3
      chance: 0.68
  bend:
    floor-inlay: '@floor'
    trim: '@wall_accent'
    light: '@light'
    spacing: 5
    lighting: wall
  stairs:
    floor-inlay: '@floor'
    trim: '@wall_accent'
    light: '@light'
    spacing: 5
    lighting: wall
```

---

## 2. 自定义走廊模块（`corridor-modules`）

`corridor-modules` 允许你用俯视 ASCII 网格绘制多达 **`256`** 套独特的直走廊平面轮廓（例如宽窄交替的巷道、带壁龛/路肩的通道、高低顶交错的隧道）。

{% hint style="info" %}
`corridor-modules` **不需要**依赖 `corridor-noise` 也能独立工作：只配 `corridors.straight` + `corridor-modules` 时，走廊会按你绘制的平面轮廓用人工走廊材质规整生成；再叠加上 `corridor-noise` 后，则会升级为带三维岩石起伏的自然矿道。
{% endhint %}

### 严格格式与校验规则
* **前提条件**：主题必须先定义 `corridors.straight`。
* **模块 ID**：匹配正则 `[a-z0-9_]{1,48}`，同一主题内不可重复，最多 `256` 个。
* **长度与宽度**：每个模块必须包含 **`6 ~ 32` 行**（每行代表走廊前进方向 1 格），且**每行必须恰好 7 个字符**，仅允许 `.`、`#`、`a`、`s` 四种符号。
* **首尾门洞对齐**：第一行和最后一行**必须完全等于 `'##...##'`**，以对齐两端房间的水平 `3 × 3` 门洞。
* **4 种字符含义**：

| 字符 | 净空高度 | 含义与校验规则 |
| :--- | :--- | :--- |
| `.` | **3 格** | 标准高度通行通道 |
| `a` | **2 格** | **2 格高矮顶通道**（玩家可正常步行通过，但天花板压低 1 格，营造低矮岩缝/拱洞感） |
| `s` | `0` 格 | 路肩/侧壁装饰凸台（不可通行）；**左右相邻至少一格必须是 `.` 或 `a` 通行格**，不能深埋在 `#` 里 |
| `#` | `0` 格 | 实心墙体/岩壁 |

* **连通性要求**：模块内所有的 `.` 和 `a` 必须从入口起 4 向连通（不能出现孤立空腔）。
* **适用接口**：仅匹配两端都是**水平、`3 × 3`、`traversal: "walk"`** 且围绕 `anchor` 居中的连接器。

左边每一行对应沿走廊前进一格。右边由同一模块编译：`.` 保留三格净空，`a` 的第三格是岩顶，`s` 留作贴着通道的实心路肩，`#` 则一直填实。

![左边七列 ASCII 网格，右边是同模块的方块剖切渲染，标出标准净空、矮顶和路肩](../../.gitbook/assets/map-guide-10-corridor-ascii.png)

---

## 3. 自然矿道起伏噪点（`corridor-noise`）

在已配置 `corridor-modules` 的基础上增加 `corridor-noise`，即可把模块走廊变成带拱顶、门洞渐变与岩石起伏的自然矿道：

| 字段 | 类型 | 必填 | 取值范围与说明 |
| :--- | :--- | :--- | :--- |
| `scale` | 整数 | 是 | 噪声波长尺度，范围 `2 ~ 64` |
| `rock` | 字符串 | 是 | 填充自然岩壁的槽位名（如 `'@mine_rock'`）；**所有候选方块必须都是 `FULL_CUBE` 且 `supportsStanding: true`** |
| `wall` | 整数 | 否（默认 `0`） | 侧壁最大起伏幅度，范围 `0 ~ 2` |
| `ceiling` | 整数 | 否（默认 `0`） | 顶板最大起伏幅度，范围 `0 ~ 2` |
| `floor` | 整数 | 否（默认 `0`） | 地面最大起伏幅度，范围 `0 ~ 1` |
| `crown` | 整数 | 否（默认 `0`） | 拱顶隆起强度，范围 `0 ~ ceiling`；值越大横截面越偏向中间抬高、两侧收低，且不会压缩模块本身保证的净空 |
| `mouth-blend` | 整数 | 否（默认 `0`） | 门洞向内平滑过渡长度，范围 `0 ~ 6` 格；两端紧贴房间处保留规整门洞断面，沿路逐渐增强起伏（短模块自动缩短过渡） |

**按你想改变的位置选参数。** 同一个 Mossdeep `drift` 模块中，`wall: 0 / 1 / 2` 逐步放开侧壁起伏，`floor: 0 / 1` 对比平整地面和局部隆起。先用 `ceiling` 给顶板留起伏，再用 `crown` 抬高中央相对两肩的轮廓。`mouth-blend: 3` 把变化从门洞向里渐进展开；0 没有这段过渡。图中的浅色切片表示空气，标记的是实际编译结果。

![同一矿道比较侧壁、地面、顶板与拱顶，以及门洞过渡 0、3 的切角与剖面](../../.gitbook/assets/map-guide-11-corridor-relief.png)

### 完整自然矿道示例（符合 `6 ~ 32` 行要求）

```yaml
corridor-noise:
  scale: 6
  wall: 2
  ceiling: 2
  crown: 2
  mouth-blend: 3
  floor: 1
  rock: '@mine_rock'

corridor-modules:
  drift:
    - '##...##'
    - '##....#'
    - '##s..a#'
    - '##...a#'
    - '###..s#'
    - '##....#'
    - '##...##'
```

---

## 4. 地下水道走廊（`waterway-junction-tag`）

在内置内容包 `greyward`（灰垣旧城）的地下 B1 层中，嵌套子地牢使用了特殊的**地下水道走廊**——玩家沿石砖堤岸与涉水踏步穿行于带水渠和铜制挑檐的暗渠之间。

### 启用方式与几何约束
* 地下水道不是在 `.theme.yml` 中开启的，而是在副本档案 `.yml` 的嵌套子地牢配置中指定 `waterway-junction-tag`（详见[布局、楼层与拓扑](../profiles/layout-and-floors.md)）。
* 仅支持**水平无高差**的内置走廊（不可与 `corridor-modules` 或阶梯高差走廊混用）。
* 碰撞预留盒会在通道底部额外向下多占 `3` 格深度（用于铺设河床与 2 格深水渠）。
* 小地图系统会自动将水道走廊渲染为专属的水域配色，与普通走廊区分。

### 在主题中配置水道样式

在实际使用的 `.theme.yml` 中写 `corridors.waterway`。未填的项目保持 Greyward 原样；材质可填原版方块状态，也可引用 `@槽位`（取该槽位的第一个候选方块）。

```yaml
corridors:
  waterway:
    bed: minecraft:stone_bricks
    bank-step: minecraft:stone_brick_slab
    light: '@light'
    step-spacing: 4
    light-spacing: 8
```

| 字段 | 默认值 | 要求 |
| --- | --- | --- |
| `wall`、`bed` | `@wall_primary`、`minecraft:deepslate_bricks` | 完整方块；河床必须可站立，也用于两端和转角桥面。 |
| `bank-step`、`corbel` | `minecraft:deepslate_brick_slab`、`minecraft:waxed_weathered_cut_copper_slab` | 台阶类半砖。涉水踏步固定为含水下半砖；挑檐固定为干燥上半砖，仅在净高至少三格时使用。 |
| `ceiling`、`trim`、`light` | `minecraft:deepslate_tiles`、`minecraft:waxed_weathered_cut_copper`、`minecraft:sea_lantern` | 完整方块；顶灯必须发光。 |
| `step-spacing`、`light-spacing` | `5`、`6` | `2`–`16` 的整数；末端踏步和转角照明保留。 |

水渠保留原版水源方块。主题样式不改变连接路线、水深或预留空间。

**向下预留 3 格，是 1 格河床加 2 格水槽。** 同一条水道上，挂灯的位置会用 `trim` 和 `corbel`，普通断面用 `ceiling` 封顶。两侧 `bank-step` 是含水下半砖，不会改变中央水槽深度。

![地下水道的挂灯断面和普通断面，标出河床、涉水踏步、挑檐、顶盖、装饰和照明](../../.gitbook/assets/map-guide-12-waterway-section.png)
