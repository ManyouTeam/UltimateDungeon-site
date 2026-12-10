# 🖌️材质槽位、采样与噪点

每个槽位键名必须匹配 `@[a-z][a-z0-9_]*`（`@air` 为系统保留名，不可定义）。

---

## 1. 基础与契约字段

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `contract` | 字符串 | 是 | 无 | 必须与房间模板 `slotContracts` 要求的 `family` 完全一致（12 种家族见[房间模板规范](../rooms/README.md#2-槽位契约slotcontracts)） |
| `connectionGroup` | 字符串 | 否 | `null` | 连接组标识（如栅栏连接组 `"wooden_fence"`） |
| `minEmission` | 整数 | 否 | `0` | 槽位自声明最低亮度 `0 ~ 15`，每个候选方块的实际发光度不得低于 `max(主题minEmission, 房间minEmission)` |
| `choices` | 列表 | 是 | 至少 1 项 | 候选方块列表，每项包含原生方块状态 `block`（如 `minecraft:mossy_stone_brick_stairs[half=bottom]`）与正数权重 `weight` |

```yaml
palette:
  '@railing':
    contract: FENCE
    connectionGroup: wooden_fence
    choices:
      - block: 'minecraft:oak_fence[waterlogged=false]'
        weight: 1
```

### 走廊系统强制依赖的槽位

只要地牢会生成程序化走廊（绝大多数树状/多层/回环地牢都会生成），主题的 `palette` 中**必须**定义以下槽位，否则编译走廊时会直接报错：

| 槽位名 | 必需契约 | 附加要求 |
| :--- | :--- | :--- |
| `@floor` | `FULL_CUBE` | 首选方块必须满足 `supportsStanding: true`（作为走廊默认地板） |
| `@wall_primary` | `FULL_CUBE` | 作为走廊默认实心外壳 |
| `@stairs` | `STAIRS` | 当走廊存在楼层或房间高差（`changesElevation`）时**必填**，用于铺设阶梯踏步 |

{% hint style="warning" %}
**新版原版方块提示**：主题 `choices[].block` 中使用的每一个 `minecraft:...` 方块都会经过离线方块几何库校验（用于确认 `family`、`supportsStanding` 与 `lightEmission`）。如果你使用了 1.21 等较新版本的方块（如 `minecraft:tuff_bricks`、`minecraft:shroomlight`）并遇到 `Missing offline block geometry` 报错，请在内容包根目录的 `block-geometry.json` 中补充定义，详见[补充离线方块几何（`block-geometry.json`）](../rooms/structure-import-and-jigsaw.md#5-补充离线方块几何block-geometryjson)。
{% endhint %}

---

## 2. 空间纹理采样（`sampling`）

控制同一槽位存在多个候选方块时的空间分布方式：

| 子字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `mode` | 字符串 | 是 | 无 | `random`（逐格独立白噪声随机）或 `clustered`（三维网格团块聚类采样，适合青苔、矿脉、风化石砖斑块） |
| `cellSize` | 整数 | 否 | `4` | `clustered` 模式下的团块网格尺寸（`>= 1`） |
| `blend` | 小数 | 否 | `0.0` | `clustered` 模式下的边缘混色抖动比例（`0.0 ~ 1.0`，值越大团块边界越柔和破碎） |

**先用 `cellSize` 定斑块大小，再用 `blend` 打碎格子感。** 图中三种材质等权。`random` 逐格抽样；`clustered` 在 `cellSize: 2 / 4 / 8` 时形成越来越大的团块。每列从 `blend: 0.0` 增到 0.35、0.75，越来越多方块改用逐格采样；混色并不只发生在团块边缘。

![同一材质墙面，比较 random 与 clustered 的 cellSize 2、4、8 和 blend 0.0、0.35、0.75](../../.gitbook/assets/map-guide-06-palette-sampling.png)

---

## 3. 岩壁与顶底起伏噪点（`wall-noise` / `surface-noise`）

当槽位 `contract: ROCK_SURFACE` 时：
* `choices` 中的每一个候选方块在几何上都必须是 **`FULL_CUBE`** 完整实心方块；
* 可从以下两种三维平滑噪点规则中**二选一**（不可同时配置），将规整的洞穴外壳雕刻为自然凹凸岩面——未被保留的 `ROCK_SURFACE` 体素会自动退化为空气。

### 1) `wall-noise`（侧壁凹凸雕刻）
* `scale`（必填，整数 `2 ~ 64`）：三维插值噪声波长。
* `threshold`（必填，小数 `0.0 ~ 1.0`）：保留阈值（采样密度 `< threshold` 时保留岩石方块）。
* `amplitude`（可选，整数 `0 ~ 3`）：检查水平四向 `1 ~ amplitude` 格内是否存在实心背衬支撑，防止出现悬空碎石；省略时不检查背衬。

**`scale` 调纹理尺度，`threshold` 调保留多少，`amplitude` 调背衬找多远。** 同一块三格厚岩皮，`scale: 3` 的凹凸细碎，18 的连续面更大；固定 `scale: 8`，从阈值 0.30 到 0.75 会保留越来越多岩皮。三格厚的岩皮用 `amplitude: 1` 时，只有最靠近背衬的一层有资格保留。想跳过背衬检查要省略 `amplitude`，不能写 0。最下面两图只换背衬：`@wall_primary` 就算最终会变成石头，也不会通过此时的背衬检查。

![方块岩壁对比 scale 3/8/18、threshold 0.30/0.50/0.75、amplitude 1/2/3，以及实体和槽位背衬](../../.gitbook/assets/map-guide-07-wall-noise.png)

```yaml
'@cave_skin':
  contract: ROCK_SURFACE
  wall-noise:
    scale: 6
    threshold: 0.50
    amplitude: 3
  choices:
    - block: 'minecraft:stone'
      weight: 5
    - block: 'minecraft:tuff'
      weight: 4
```

### 2) `surface-noise`（钟乳石顶 / 起伏地面生长）
* `direction`（必填）：`"down"`（从顶板向下垂挂）或 `"up"`（从地面向上隆起）。
* `scale`（必填，整数 `2 ~ 64`）：三维插值噪声波长。
* `amplitude`（必填，整数 `0 ~ 3`）：最大垂挂或隆起格数深度。

**`direction: down` 从顶板垂下来，`up` 从地面长上去。** 同一剖面里将 `amplitude` 从 1 改到 2、3，会增加生长上限。右列只把 `scale` 从 4 加到 18，起伏变成较宽的连续区段。

![钟乳石和地面起伏横截面，比较 down/up、振幅 1/2/3 和尺度 4/18](../../.gitbook/assets/map-guide-08-surface-noise.png)

```yaml
'@cave_roof':
  contract: ROCK_SURFACE
  surface-noise:
    direction: down
    scale: 7
    amplitude: 3
  choices:
    - block: 'minecraft:tuff'
      weight: 5
    - block: 'minecraft:moss_block'
      weight: 1
```

{% hint style="danger" %}
**核心避坑：背衬方块必须是具体 `minecraft:` 方块，不能是 `@slot`！**

`wall-noise`（配置了 `amplitude` 时）与 `surface-noise` 在判定一个 `ROCK_SURFACE` 体素是否「贴靠在实心岩体上」时，检查条件是：**背衬格非空气且不以 `@` 开头**（即必须是具体的 `minecraft:` 实心方块，如 `minecraft:stone` 或 `minecraft:deepslate`）。

如果你在房间模板里把 `@cave_skin` / `@cave_roof` 铺在 `@wall_primary` 槽位内侧，背衬判定会全部失败，导致**整层洞穴岩面被削成空气**！正确做法是：房间外层用具体原版方块（如 `minecraft:stone`）打底，内侧再贴 `1 ~ amplitude` 格厚的 `@cave_skin` / `@cave_roof` / `@cave_floor`。
{% endhint %}
