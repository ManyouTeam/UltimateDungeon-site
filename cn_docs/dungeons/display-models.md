# 🗿3D 展示模型与动画（DisplayMotion）

## 这是什么？有什么用？

在传统的 Minecraft 建筑中，所有装饰都只能按整格方块摆放，而且静止不动。**3D 展示模型系统**让地牢房间可以在指定位置自动生成精致的 3D 展示装饰与动态建筑——例如灰垣旧城（Greyward）广场中不断旋转的巨型风车、发光的紫水晶柱与精致石灯笼。

它的核心特点：

* **纯发包视觉模型，性能友好**：通过数据包向玩家客户端发送原版展示实体（Display Entity）画面，**不会生成真实碰撞实体，也不占用服务端生物 AI 性能**。
* **支持静态与动态模型**：既可以用简单的 YAML 文件拼出方块模型和旋转动画，也可以直接导入 Blockbench（`.bbmodel`）或 BD Engine（`.bdengine`）制作的复杂 3D 动画模型。
* **无缝降级保护**：如果你没有安装前置插件，或者运行在 Spigot 服务端上，插件会自动跳过模型生成，地牢的建筑、战斗与战利品玩法完全不受影响。

{% hint style="info" %}
展示模型只有视觉效果，**没有物理碰撞箱**（玩家和投射物可以穿过模型）。如果你希望某个模型占据实际空间不被穿模，建议在其底座下方放置实心方块或围栏。
{% endhint %}

---

## 运行前提与安装步骤

要启用 3D 展示模型，服务端需要同时满足以下条件：

1. **服务端核心**：必须使用 **Paper**（Spigot 服务端会自动跳过模型系统）。
2. **前置插件**：安装 **PacketEvents** 与 **DisplayMotion 0.5.0**。
3. **重启服务端**：安装好两个插件后重启服务器。UltimateDungeon 会自动检测 DisplayMotion。

---

## 全局配置：`config.yml` 的 `display-models` 节

```yaml
display-models:
  enabled: true
  random-parts-per-run: 512
  fixed-parts-per-run: 256
```

每个 3D 模型都是由若干个“部件（Part）”拼成的（例如一个简单石灯笼占 3 个部件，一座大型旋转风车可能占 180 多个部件）。为了防止一场副本里模型过多导致客户端掉帧，插件通过“部件预算”来限制每场副本最多能生成的展示部件总数：

| 字段 | 类型 | 默认值 | 有效范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | `true` / `false` | 展示模型总开关。改为 `false` 并执行 `/dungeon reload` 会立即清除当前副本中已生成的模型并关闭钩子。 |
| `random-parts-per-run` | 整数 | `512` | `0 ~ 4096` | 每场副本中，所有**随机装饰插槽**（`fixed: false`）共享的部件总预算。超出预算后，后续未触发的随机插槽会跳过生成。 |
| `fixed-parts-per-run` | 整数 | `256` | `0 ~ 4096` | 每场副本中，所有**固定重要插槽**（`fixed: true`，如地标风车）共享的部件总预算。设为 `0` 时也会跳过开局预加载。 |

{% hint style="tip" %}
除了每场副本的总预算外，**单个房间硬性上限为 `256` 个部件**，且单个模型文件本身最多只能包含 `256` 个部件。修改后执行 `/dungeon reload`。升级后若 `config.yml` 里尚无 `display-models` 节，旧的 `display-models.yml` 仍然生效。把旧值复制到新节后，插件只读取 `config.yml` 中这一节。
{% endhint %}

---

## 在内容包中制作与放置模型（完整 3 步流程）

所有展示模型都随内容包管理（支持文件夹形式和 `.zip` 压缩包形式的内容包，要求内容包在 `pack.yml` 中声明了 `version`）。目录结构如下：

```text
plugins/UltimateDungeon/pack/<你的内容包>/
├── pack.yml
├── models/
│   ├── lantern.model.yml            # 第 1 步：模型预设文件
│   ├── windmill.model.yml
│   └── assets/
│       ├── greyward-lantern.yml     # 第 2 步：模型资产文件（.yml / .bbmodel / .bdengine）
│       └── greyward-windmill.yml
└── rooms/
    └── my_plaza.droom.json          # 第 3 步：在房间模板的 modelSockets 中摆放模型
```

### 第 1 步：编写模型预设文件（`models/<模型ID>.model.yml`）

在内容包的 `models/` 目录下创建以 `.model.yml` 结尾的文件。**文件名去掉 `.model.yml` 后就是模型 ID**（例如 `windmill.model.yml` 的 ID 为 `windmill`，需匹配 `[a-z0-9_-]{1,64}`）。

在插件内部，模型会以 `<pack.yml 中的包ID>:<模型ID>` 作为唯一全称（如 `greyward:windmill`）。

预设文件**只允许包含以下 5 个字段**（写出未定义的字段会导致加载报错）：

| 字段 | 必填 | 类型 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `file` | **是** | 字符串 | 无 | 模型资产文件相对于 `models/` 目录的路径（使用 `/` 分隔，不能包含 `..`）。每段路径名必须匹配 `[A-Za-z0-9_][A-Za-z0-9_. -]{0,127}`，**不能以 `.` 或空格结尾**，且目标文件必须非空（`> 0` 字节）。支持 3 种后缀：内置方块模型 `.yml`、Blockbench `.bbmodel`、BD Engine `.bdengine`。 |
| `animation` | 否 | 字符串 | `""`（不播放） | 模型生成时自动播放的动画名称。必须与资产文件中定义的动画名完全一致，否则该预设会加载失败并跳过。 |
| `scale` | 否 | 小数 | `1` | `0.05 ~ 4`，模型的整体等比缩放倍率。 |
| `range` | 否 | 小数 | `48` | `1 ~ 2048`，玩家可见距离（单位：格，同时受客户端视距影响）。大型地标建筑（如风车）可以调大，例如 `1152`。 |
| `lod` | 否 | 小数 | `0`（关闭） | `0 ~ range`，细节层次（LOD）切换距离，不能大于 `range`。填 `0` 表示始终保持完整细节。 |

**预设文件示例：**

静态模型（`lantern.model.yml`）：

```yaml
file: assets/greyward-lantern.yml
```

带旋转动画和超远视距的大型地标模型（`windmill.model.yml`）：

```yaml
file: assets/greyward-windmill.yml
animation: spin
scale: 1
range: 1152
lod: 0
```

{% hint style="warning" %}
**文件大小限制（防止恶意或超大资源包拖慢重载）：**
* 单个 `.model.yml` 预设文件最大 **64 KiB**；
* 单个模型资产文件（`.yml` / `.bbmodel` / `.bdengine`）最大 **4 MiB**；
* 所有已加载内容包的模型资产总大小上限 **32 MiB**。
{% endhint %}

---

### 第 2 步：准备模型资产文件（`models/assets/`）

你有两种方式提供模型资产：

1. **导入外部 3D 模型工具作品**：直接把 Blockbench 导出的 `.bbmodel` 或 BD Engine 导出的 `.bdengine` 放进 `models/assets/`，在预设文件的 `file` 中指向它即可。如果需要播放复杂的骨骼/关键帧动画，推荐直接用这两种格式，然后在预设的 `animation` 中填动画名。
2. **编写轻量级内置方块模型（`.yml`）**：无需额外建模软件，直接用 YAML 组合原版方块、缩放尺寸与旋转动画。

#### 内置方块模型 `.yml` 语法说明

```yaml
parts:
  <部件名>:
    offset: [x, y, z]       # 必填：相对模型原点的偏移坐标（格）
    block: 'minecraft:...'  # 普通部件必填：原版方块状态（不可为空气）
    size: [sx, sy, sz]      # 普通部件必填：长宽高缩放尺寸（格）
    group: false            # 可选：设为 true 时作为纯旋转枢轴/父分组，不写 block 和 size
    parent: <父部件名>       # 可选：挂在前面已声明的某个部件/分组下，随其一起旋转
animations:                 # 可选：旋转动画表
  <动画名>:
    part: <部件或分组名>     # 必填：要旋转的部件或分组名称
    degrees: [rx, ry, rz]   # 必填：绕 X / Y / Z 轴旋转的角度（度）
    ticks: 220              # 必填：完成一次旋转所需的 tick 数（20 tick = 1 秒）
    loop: true              # 可选：是否循环播放，默认 true
```

**字段约束与避坑指南：**

* `parts` 必须包含 **1 ~ 256** 个部件，部件名需匹配 `[a-zA-Z0-9_-]{1,64}`。
* **`parent` 声明顺序要求**：如果部件 B 设置了 `parent: A`，那么 `A` **必须写在 `B` 的前面**，否则加载会报错。
* `offset` 三个坐标必须在 `[-64, 64]` 之间；`size` 三个尺寸必须大于 `0` 且 `<= 64`。
* `animations` 中的 `degrees` 每个轴必须在 `[-3600, 3600]` 之间；`ticks` 必须在 `1 ~ 6000` 之间。内置 YAML 资产仅支持单轴/多轴旋转动画，更复杂的位移动画请使用 `.bbmodel` 或 `.bdengine`。

#### 示例 1：静态石灯笼（`greyward-lantern.yml`）

由底座、木柱、菌光体灯头 3 个部件上下堆叠而成：

```yaml
parts:
  foot:
    offset: [0, 0.13, 0]
    block: minecraft:mossy_stone_bricks
    size: [0.68, 0.26, 0.68]
  post:
    offset: [0, 0.7, 0]
    block: minecraft:dark_oak_planks
    size: [0.22, 0.9, 0.22]
  lamp:
    offset: [0, 1.36, 0]
    block: minecraft:shroomlight
    size: [0.43, 0.43, 0.43]
```

#### 示例 2：带旋转风叶的枢轴动画（节选自 `greyward-windmill.yml`）

先声明一个 `group: true` 的空分组 `axle` 作为转轴中心，再把叶片用 `parent: axle` 挂在它下面，最后让 `axle` 绕 Z 轴每 220 tick（11 秒）转一圈 `-360°`：

```yaml
parts:
  tower_base:
    offset: [0, 4.0, 0]
    block: minecraft:stone_bricks
    size: [3.0, 8.0, 3.0]
  axle:
    offset: [0, 10.3, 2.77]
    group: true
  blade_up:
    parent: axle
    offset: [0, 2.5, 0]
    block: minecraft:oak_planks
    size: [0.8, 5.0, 0.2]
  blade_down:
    parent: axle
    offset: [0, -2.5, 0]
    block: minecraft:oak_planks
    size: [0.8, 5.0, 0.2]
animations:
  spin:
    part: axle
    degrees: [0, 0, -360]
    ticks: 220
    loop: true
```

---

### 第 3 步：在房间模板 `.droom.json` 中摆放插槽（`modelSockets`）

做好模型预设和资产后，打开对应的房间模板（`rooms/*.droom.json`），在顶层添加 `modelSockets` 数组，告诉插件“在房间的哪个坐标放什么模型”：

```json
"modelSockets": [
  {
    "id": "plaza_windmill",
    "preload": true,
    "origin": [23, 9, 23],
    "occupiedBox": { "min": [19, 9, 21], "max": [28, 24, 27] },
    "fixed": true,
    "pool": { "windmill": 1 }
  },
  {
    "id": "southeast_relic",
    "origin": [31, 4, 30],
    "occupiedBox": { "min": [31, 4, 30], "max": [32, 6, 31] },
    "chance": 0.6,
    "yaw": 90,
    "pool": { "amethyst": 2, "lantern": 3 }
  }
]
```

#### `modelSockets` 完整字段表

| 字段 | 必填 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | **是** | 字符串 | 无 | 房间内唯一的插槽 ID（匹配 `[a-z0-9_-]{1,64}`）。 |
| `origin` | **是** | `[x, y, z]` | 无 | 模型在房间局部坐标系中的生成锚点（实际生成在方块中心 `x + 0.5, y, z + 0.5`）。必须位于 `occupiedBox` 内，且 **`occupiedBox.min.y` 必须等于 `origin.y`**。 |
| `occupiedBox` | **是** | `{min, max}` | 无 | 半开区间 `[min, max)` 的空间占用盒，应包住模型本体及动画扫过的区域。最大允许尺寸：X `<= 12`、Y `<= 24`、Z `<= 12`，总体积 `<= 2048` 格。 |
| `yaw` | 否 | 数值 | `0` | 相对房间的额外水平旋转角度（度）。房间随机旋转时，插件会自动叠加房间朝向角度。 |
| `chance` | 否 | 小数 | `1` | `0.0 ~ 1.0` 之间的生成概率（按房间种子确定性随机，同一种子结果一致）。`fixed: true` 时必须为 `1`。 |
| `fixed` | 否 | 布尔 | `false` | 设为 `true` 表示**固定核心插槽**：强制 `chance` 为 `1` 且 `pool` 只能填 `1` 个模型；优先于随机插槽放置，并消耗 `fixed-parts-per-run` 预算。 |
| `preload` | 否 | 布尔 | `false` | **仅当 `fixed: true` 时允许设为 `true`**。开启后，该房间会在玩家进入副本前提前建造，并在就绪时预先刷出模型（适合远距离就能看到的广场巨型风车等地标）。 |
| `pool` | **是** | `{模型引用: 权重}` | 无 | 候选模型权重池（`1 ~ 64` 项，每项权重 `1 ~ 1000`）。写短名（如 `"lantern"`）默认引用本内容包的模型；需要跨包引用时写 `"<包ID>:<模型ID>"`（如 `"greyward:lantern"`）。 |

#### 校验规则与运行时安全检查

为了防止模型挡住门洞、卡住宝箱或悬空穿墙，插件会在**加载时**和**运行时**做两层保护：

1. **重载/启动时的静态校验**：
   * 单个房间最多配置 **8** 个 `modelSockets`。
   * `occupiedBox` 必须完全位于房间的 `reservedVolumes` 预留空间内。
   * `occupiedBox` 不得与任何连接器门洞（`aperture`）、门内站位（`insideStand` 及其头顶格）、任何 POI 位置/交互站位/`occupiedBox` 重叠。
   * `pool` 中引用的所有模型预设必须存在，否则重载会报错拒绝生效。
2. **副本运行时的落地检查与边界行为**：
   * 玩家首次踏入已就绪的房间时触发普通插槽生成（按**`fixed` 固定插槽优先，再按 `id` 字典序升序**依次放置）；标了 `preload: true` 的固定插槽会在开局建房就绪后立即生成。
   * **多层楼层 `prebuild: false` 说明**：在分层地牢中，如果某个楼层配置了 `prebuild: false`（未提前建房），该楼层房间内插槽的 `preload: true` 会被忽略，改为玩家进入房间后再生成。
   * **同房重叠插槽静默跳过**：如果同一房间内多个 `modelSockets` 的 `occupiedBox` 彼此相交，先放置的插槽（`fixed` 优先、其次 `id` 字典序靠前）生效，**后处理的重叠插槽会被静默跳过**。
   * **地形高程偏移越界保护**：若启用了贴地地形投影导致插槽垂直偏移，且偏移后的 `occupiedBox` 超出了房间的 `reservedVolumes` 预留范围，该模型会被静默跳过。
   * **下方支撑检查**：`origin` 正下方一格（`y - 1`）必须是**实心方块**（`isSolid()`），否则跳过生成，避免模型凭空悬浮。
   * **空腔净空检查**：`occupiedBox` 内的所有世界方块必须全部为空（空气），避免与建筑方块重叠穿模。
   * **区块加载重试**：如果模型所在区块尚未加载完成，插件不会直接放弃，而是等玩家靠近区块加载后自动补刷。
   * **自动清理**：副本结束、中止或插件关闭时，插件会自动销毁该副本的所有展示模型句柄，不会残留任何发包实体。

---

## 常见问题排查

**Q1：配置了 `modelSockets` 且重载没报错，但进副本看不到模型？**
请依次排查：
1. 服务端是否为 **Paper**，且已安装 **PacketEvents** 与 **DisplayMotion 0.5.0**（检查启动日志确认两者已正常加载）。
2. 检查 `config.yml` 中 `display-models.enabled` 是否为 `true`，以及 `fixed-parts-per-run` / `random-parts-per-run` 预算是否足够。
3. 检查房间中 `origin` 正下方（`y - 1`）是不是实心方块（例如半砖、空气、水都不算支撑），以及 `occupiedBox` 范围内有没有放任何方块（哪怕是一根火把或草都会导致净空检查不通过而跳过）。
4. 确认 `chance` 不是较低概率刚好没随机到。

**Q2：为什么我的 `.model.yml` 报错提示未知字段或路径非法？**
* `.model.yml` 只允许出现 `file`、`animation`、`scale`、`range`、`lod` 这 5 个字段。
* `file` 必须位于 `models/` 目录内部，不能使用 `../` 跳出目录，也不能指向另一个 `.model.yml`。

**Q3：想在房间之间复用另一个内容包的模型怎么写？**
在 `modelSockets[].pool` 中使用 `<对方 pack.yml 中的 id>:<模型文件名去掉 .model.yml>` 即可，例如 `"greyward:amethyst": 2`。注意冒号前面是对方 `pack.yml` 里的 `id`，不是文件夹名或压缩包文件名。
