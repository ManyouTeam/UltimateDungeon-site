# ⛰️背景地形配置（`terrain`）

副本世界默认是空旷的虚空；通过**背景地形系统**，你可以把地牢埋进全实心地下岩层、建在平坦铺石地表或起伏丘陵上、套用原版主世界/下界/末地生成，或接入第三方世界生成插件（如 Terra）。

可复用的地形预设放在 `pack/<包名>/terrains/*.yml` 或 `general_configs/terrains/*.yml` 中（独立资产顶层须包含 `id`，匹配 `[a-z0-9_:-]{1,64}`），也可以直接内联写在档案的 `terrain:` 下。

---

## 常见地形选型速查

| 想要的副本氛围 | 推荐配置方案 | 参考示例 |
| :--- | :--- | :--- |
| **全地下封闭岩层 / 矿井** | `type: procedural` + `height.clamp: [2047, 2047]` + `adaptation.mode: bury` | 下文 `mossdeep-rock.yml` |
| **地表铺石城镇 / 开放街区** | `type: procedural`（无 `height.layers`）+ `strata` 拼花表层 + `adaptation.mode: bury` + `preserve-surface-margins: true` | 下文 `greyward-paving.yml` |
| **起伏丘陵 / 溶洞岩浆湖** | `type: procedural` + `height.layers`（`fbm`/`ridge`）+ 可选 `fluid`/`ceiling` + `bury` 或 `beard_thin` | 下文 `magma_cavern` |
| **虚空浮岛 / 独立竞技场** | 省略 `terrain` 或 `type: void` + `adaptation.mode: none` | 默认虚空 |
| **原版或第三方地形世界** | `type: vanilla` 或 `type: external`（`generator: "Terra:OVERWORLD"`） | 见下表 |

---

## 档案引用与局部覆盖规则

在 `profiles/*.yml` 中，顶层 `terrain` 支持 4 种写法：

1. **省略 `terrain`**：默认使用虚空地形（`type: void`、`adaptation.mode: none`）。
2. **直接引用预设 ID**：
   ```yaml
   terrain: mossdeep-rock
   ```
3. **基于预设做局部覆盖**：使用 `preset` 指定预设 ID，其余映射按字段递归合并，列表（如 `strata`、`height.layers`）整组替换：
   ```yaml
   terrain:
     preset: mossy_hills
     level: 96
     adaptation:
       mode: bury
   ```
   {% hint style="warning" %}
   局部覆盖**禁止更改原预设的 `type`**（例如原预设为 `procedural`，覆盖里不可改成 `vanilla`），否则加载时报错 `terrain overrides cannot change the provider of preset`。
   {% endhint %}
4. **完全内联定义**：不写 `preset`，直接在档案的 `terrain:` 下写出 `type` 与完整字段。此时若省略 `level`，默认取档案的 `layout.start-y`（而独立 `terrains/*.yml` 预设省略 `level` 时默认 `80`）。

---

## 4 种地形提供者（`type`）

| `type` | 允许的顶层字段 | 离线采样 | 行为说明 |
| :--- | :--- | :--- | :--- |
| `void` | `type`、`level`、`biome`、`adaptation` | 是（空） | 不生成任何背景方块；**仅允许 `adaptation.mode: none`** |
| `procedural` | `type`、`level`、`biome`、`adaptation`、`height`、`strata`、`fluid`、`ceiling`、`bedrock-floor-y` | **是** | 按副本种子确定性采样 YAML 定义的高度、地层、流体、顶盖与基岩底板（`bedrock-floor-y` 范围 `-2048 ~ 2047`，将不高于该 Y 坐标的所有方块填充为基岩），支持全部房间适配模式与 Jigsaw `terrain_matching`（见[外部结构导入、Jigsaw 与离线几何](../rooms/structure-import-and-jigsaw.md)） |
| `vanilla` | `type`、`level`、`biome`、`environment`、`adaptation` | 否 | 使用原版世界生成；可选 `environment: NORMAL`（默认）/ `NETHER` / `THE_END` |
| `external` | `type`、`level`、`biome`、`environment`、`generator`、`biome-provider`、`adaptation` | 否 | 交给第三方世界生成插件；`generator` 必填（如 `"Terra:OVERWORLD"`），可选 `environment` 与 `biome-provider`（**不可同时设置 `biome` 与 `biome-provider`**） |

{% hint style="info" %}
附属插件可在 `onEnable()` 中调用 `TerrainManager.INSTANCE.register(provider)` 注册自定义 `type`（需在 `plugin.yml` 中声明依赖 `UltimateDungeon`）。所有地形字段均启用严格白名单校验，拼写错误会直接报错。
{% endhint %}

---

## 通用字段

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `type` | 字符串 | **是** | `void` / `procedural` / `vanilla` / `external` 或已注册自定义 ID | 地形生成提供者 |
| `level` | 整数 | 否 | 独立预设默认 `80`；内联默认 `layout.start-y`；范围 **`-48 ~ 288`** | 基准高度 Y（`procedural` 的地表高度从 `level - 1` 起算） |
| `biome` | 字符串 | 否 | 原版默认 | 单一原版群系（须为 `minecraft:<群系名>`，如 `minecraft:taiga`）；**不可与 `external` 的 `biome-provider` 同时设置** |
| `environment` | 字符串 | 否 | `NORMAL`（`NORMAL` / `NETHER` / `THE_END`） | 仅 `vanilla` 与 `external` 可用，指定世界维度环境 |
| `generator` | 字符串 | `external` **必填** | 非空字符串 | 仅 `external` 可用，第三方插件生成器名称（如 `"Terra:OVERWORLD"`） |
| `biome-provider` | 字符串 | 否 | 无 | 仅 `external` 可用，第三方群系提供者名称 |

---

## 程序化地形详解（`type: procedural`）

### 1. 高度与噪声层（`height`）

高度从 `level - 1` 开始，按列表顺序叠加所有 `height.layers` 的采样值，最后由 `height.clamp` 夹紧并向下取整得到地表高度 `surfaceY`。

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `height.clamp` | 2 元整数列表 | 否 | `[-2048, 2047]`（升序，每项 `-2048 ~ 2047`） | 限制最终地表高度的 `[最小值, 最大值]`。若要生成全高度实心地下岩层，可直接设为 `[2047, 2047]` |
| `height.layers` | 对象列表 | 否 | 空（完全平坦，地表在 `level - 1`） | 依次叠加的高度变换层，支持以下 5 种 `type` |

#### 5 种 `height.layers` 类型及参数

| `type` | 允许字段 | 参数默认值与有效范围 | 效果说明 |
| :--- | :--- | :--- | :--- |
| `constant` | `type`、`value`（**必填**） | `value`: `-4096 ~ 4096` | 整体抬高或压低固定高度 |
| `sine` | `type`、`amplitude`、`frequency`、`direction` | `amplitude`: 默认 `1`（`-4096 ~ 4096`）<br>`frequency`: 默认 `0.015`（`0.000001 ~ 2`）<br>`direction`: 默认 `[1, 0]`（2 元数组，每项 `-2 ~ 2`，不可为 `[0, 0]`） | 沿指定水平向量 `[x, z]` 生成带随机相位的正弦波浪地形 |
| `simplex` | `type`、`amplitude`、`frequency` | `amplitude`: 默认 `1`（`-4096 ~ 4096`）<br>`frequency`: 默认 `0.015`（`0.000001 ~ 2`） | 单层 2D Simplex 平滑起伏 |
| `fbm` | `type`、`amplitude`、`frequency`、`octaves`、`lacunarity`、`gain` | `amplitude`: 默认 `1`（`-4096 ~ 4096`）<br>`frequency`: 默认 `0.015`（`0.000001 ~ 2`）<br>`octaves`: 默认 `3`（整数 `1 ~ 12`）<br>`lacunarity`: 默认 `2.0`（`1 ~ 4`）<br>`gain`: 默认 `0.5`（`0 ~ 1`） | 分形布朗运动（多层 Simplex 叠加），适合自然丘陵与山地 |
| `ridge` | 同 `fbm` | 同 `fbm` | 脊状分形噪声（`1 - |simplex|`），适合锐利山脊与峡谷 |

#### 先选地形骨架，再调细节

平地省略 `height.layers`；`constant` 只会整体抬高或压低，不会增加起伏。其余四种用相同种子、区域和观景角度比较：`sine` 形成一道道条带，`simplex` 有单一尺度的起伏，`fbm` 在大丘陵上叠加细节，`ridge` 更容易形成突出的山脊。

![同一区域渲染为平坦、sine、simplex、fbm、ridge 的五种方块地形](../../.gitbook/assets/map-guide-01-terrain-waves.png)

下图只改变每排标出的字段，剖面统一取 `Z = 0`，基准地表为 `Y = 63`：

* **想让同一片丘陵更高或更低**：调 `amplitude`（4 / 12 / 24）。
* **想改变丘陵间距**：调 `frequency`（0.006 / 0.020 / 0.060）；越大，同样距离内起伏越密。
* **想增加细节的尺度**：调 `octaves`（1 / 3 / 6）。如果增加了层数却看不出区别，再调 `gain`：0.3 让高频细节退居其次，0.8 会让它更明显。

![同一 fbm 样例的振幅、频率、层数、增益矩阵：游戏视角与同尺度高度剖面](../../.gitbook/assets/map-guide-02-terrain-noise.png)

---

### 2. 地层与调色板（`strata`）

`strata` 是 `type: procedural` 的**必填**非空列表，从地表 `surfaceY` 开始**自上而下**依次填充：

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `depth` | 整数 | **是** | **`-1` 或 `1 ~ 4096`**（不可为 `0`） | 当前地层厚度。`-1` 表示向下无限填充直到 `min-y` 或世界底部 |
| `min-y` | 整数 | 否 | 无下限（`-2048 ~ 2047`） | 当前地层最低可填充到的 Y 坐标；到达后截断，由下一条地层继续向下填充 |
| `block` | 字符串 | 与 `palette` 二选一 | 任意有效方块 | 单一方块填充（不可与 `palette` 或 `patch-size` 同时填写） |
| `palette` | 字符串列表 | 与 `block` 二选一 | 非空方块列表 | 多方块拼花调色板；通过**重复列出同一方块**表示更高权重 |
| `patch-size` | 整数 | 否 | 默认 `1`（`1 ~ 1024`） | **仅可与 `palette` 搭配**：按 `patch-size × patch-size` 格为单位做确定性哈希抽选方块，制造自然色块/石板纹理 |

**地层从上往下接续。** 在图中的 `Y = 63` 地表，`depth: 3` 先铺 63 至 61；石头层虽是 `depth: -1`，仍在 `min-y: 55` 截住；最后一层安山岩从 54 铺到世界底。下半图固定同一块 `48 × 48` 地表与调色板，只把 `patch-size` 从 1 改到 3、6，铺地就从碎点变成色块。相邻同材质色块可能连在一起。

![地层厚度、min-y 截断与下一层的接续；下方比较 patch-size 1、3、6 的铺地](../../.gitbook/assets/map-guide-03-terrain-strata.png)

{% hint style="danger" %}
**最后一层约束**：如果某条地层设置了 `depth: -1` 且**没有**设置 `min-y`，它就已经填满到世界最底部，因此**必须是 `strata`（或 `bed-strata`）列表的最后一条**，后面再写地层会报错 `An unlimited stratum must be last`。如果希望先用石头从顶部填到 `Y=0`、再用深板岩填到世界底部，请给石头层同时写 `depth: -1` 与 `min-y: 0`（参见下方 `mossdeep-rock.yml`）。
{% endhint %}

---

### 3. 流体（`fluid`）

在高于地表（`y > surfaceY`）且不超过 `fluid.level` 的空间内填充水或岩浆：

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `fluid.block` | 字符串 | **是** | **仅限 `minecraft:water` 或 `minecraft:lava`** | 流体方块类型，填其他方块会报错 |
| `fluid.level` | 整数 | **是** | `-2048 ~ 2047` | 液面高度（包含该 Y 层） |
| `fluid.bed-strata` | 地层列表 | 否 | 空 | 当 `surfaceY < fluid.level` 时，用来替换水底/岩浆底表层的地层（语法与 `strata` 完全一致；深度耗尽后继续使用外层 `strata`） |

---

### 4. 顶盖（`ceiling`）

在地下洞窟或下界风格副本中，可用于在上方铺设一层起伏的实心岩顶（所有满足 `y > surfaceY` 且 `y >= ceilingY` 的区域均填充 `ceiling.block`）：

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `ceiling.block` | 字符串 | **是** | 任意有效方块 | 顶盖方块材质 |
| `ceiling.offset-above-level` | 整数 | **是** | `0 ~ 4096` | 顶盖基准高度位于 `level + offset-above-level` |
| `ceiling.noise-amplitude` | 小数 | 否 | `0`（`0 ~ 2048`） | 顶盖高度起伏幅度（内部以固定频率 `0.025` 的 Simplex 噪声叠加到基准高度上） |

**水面和岩顶用两把不同的尺。** `fluid.level: 62` 是绝对 Y 坐标，不是水深；只有低于它的地表会积水，`bed-strata` 只替换那些水底的表层。岩顶用 `level: 64` 加 `offset-above-level: 22`，基准是 `Y = 86`。左右只改 `ceiling.noise-amplitude`：0 是平顶，6.5 让岩顶上下起伏，水面和水底不变。

![相同洞窟的水面、水底地层和岩顶，比较顶盖振幅 0 与 6.5](../../.gitbook/assets/map-guide-04-terrain-cavern.png)

```yaml
# 示例：带起伏岩顶与地下岩浆湖的洞穴地形
id: magma_cavern
type: procedural
level: 64
biome: minecraft:basalt_deltas
height:
  clamp: [48, 82]
  layers:
    - type: fbm
      amplitude: 10
      frequency: 0.02
      octaves: 3
strata:
  - block: minecraft:blackstone
    depth: 4
  - block: minecraft:deepslate
    depth: -1
fluid:
  level: 56
  block: minecraft:lava
  bed-strata:
    - block: minecraft:magma_block
      depth: 2
ceiling:
  block: minecraft:basalt
  offset-above-level: 36
  noise-amplitude: 6.5
adaptation:
  mode: bury
```

---

## 房间地形适配（`adaptation`）

`adaptation` 决定房间与走廊在生成时如何与背景地形融合：

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `adaptation.mode` | 字符串 | 否 | `none`（可选 `none` / `bury` / `beard_thin`） | • `none`：不做地形适配（`void` 地形唯一允许的模式）<br>• `bury`：在房间预留体积内挖空多余的背景地形方块<br>• `beard_thin`：在房间下方自动补齐短地基（**要求地形支持离线采样**，`vanilla`/`external` 不可用） |
| `adaptation.foundation-block` | 字符串 | 否 | `minecraft:stone` | `beard_thin` 模式下向下补地基使用的方块，**必须是实心方块** |
| `adaptation.max-depth` | 整数 | 否 | `12`（`0 ~ 2048`） | `beard_thin` 向下补地基的最大深度 |
| `adaptation.min-y` | 整数 | 否 | `-56`（`-2048 ~ 2047`） | 地形适配向下延伸的最低 Y 坐标 |
| `adaptation.preserve-surface-margins` | 布尔 | 否 | `false` | **仅可与 `mode: bury` 且支持离线采样的地形搭配使用**。开启后，保留 DSL 房间外缘未编写任何方块或挖空操作的原始地表，使开放式城镇街道自然衔接；已编写的通道、室内空腔、完全埋在地下的房间和原理图不受影响 |

同一段坡地会遇到两种问题：高的一侧可能挡住房间，低的一侧可能悬空。下面是四种放置方式的**剖面示意**：`none` 不补地基（原理图内容未处理的背景可能穿进来）；`bury` 清理房间预留区域；`beard_thin` 从有支撑的房间地板向下补到地表，受 `max-depth` 限制；`bury + preserve-surface-margins` 仍清房内，但保留开放式 DSL 房间外缘未编写的原地表。

![坡地上的房间剖面：无地基、挖空、补最多 4 格地基、保留 DSL 房间外沿地表](../../.gitbook/assets/map-guide-05-terrain-adaptation.png)

---

## 内置默认包实战示例

### 示例 1：全实心地下岩层（`mossdeep/terrains/mossdeep-rock.yml`）

通过 `height.clamp: [2047, 2047]` 让整个世界高度填满岩石，`Y >= 0` 用石头、`Y < 0` 用深板岩；配合 `mode: bury`，房间与走廊直接从整块岩体中“雕”出空间：

```yaml
id: mossdeep-rock
type: procedural
level: 260
height:
  clamp:
    - 2047
    - 2047
strata:
  - block: minecraft:stone
    depth: -1
    min-y: 0
  - block: minecraft:deepslate
    depth: -1
adaptation:
  mode: bury
```

### 示例 2：地表铺石城镇（`greyward/terrains/greyward-paving.yml`）

不写 `height.layers` 保持 `Y = 83` 平坦地表，表层 1 格用 `patch-size: 5` 的石板拼花调色板，并开启 `preserve-surface-margins: true` 让街道与广场无缝过渡到背景铺地：

```yaml
id: greyward-paving
type: procedural
level: 84
strata:
  - depth: 1
    patch-size: 5
    palette:
      - minecraft:cobblestone
      - minecraft:stone
      - minecraft:stone
      - minecraft:andesite
      - minecraft:andesite
      - minecraft:andesite
      - minecraft:andesite
      - minecraft:andesite
  - block: minecraft:tuff
    depth: 3
  - block: minecraft:stone
    depth: -1
adaptation:
  mode: bury
  preserve-surface-margins: true
```

### 示例 3：离散洞穴基岩封顶/封底岩层（`general_configs/terrains/subterranean_deepslate.yml`）

专为[离散洞穴与自由挖掘](scattered-caves.md)提供的内置预设：用 `level: 113` + `ceiling.offset-above-level: 0` 在顶部铺基岩，用 `bedrock-floor-y: 3` 在底部铺基岩，中间 `Y = 4 ~ 112` 填满石头与深板岩/凝灰岩/安山岩斑块岩层：

```yaml
id: subterranean_deepslate
type: procedural
level: 113
bedrock-floor-y: 3
strata:
  - block: minecraft:stone
    depth: 20
  - palette:
      - minecraft:deepslate
      - minecraft:deepslate
      - minecraft:tuff
      - minecraft:andesite
    patch-size: 5
    depth: -1
ceiling:
  offset-above-level: 0
  block: minecraft:bedrock
adaptation:
  mode: bury
```
