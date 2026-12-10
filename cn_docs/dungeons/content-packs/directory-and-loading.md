# 📂目录结构与热重载

## 目录结构总览

全局配置、语言、菜单、带入界面与已保存物品位于插件根目录；地牢内容资产放在 `pack/<包名>/` 或 `general_configs/` 下，副本运行事务与标记文件放在 `data/`：

```text
plugins/UltimateDungeon/
├── config.yml                      # 全局配置（含 instances.void-fall / world-border 默认值）
├── loadout-menu.yml                # /dungeon loadout 限额带入 GUI 配置（缺失时自动释放）
├── languages/                      # 语言文件（en_US.yml / zh_CN.yml）
├── menus/                          # 物品栏菜单配置（*.yml）
├── items/                          # /dungeon saveitem 保存的物品（*.yml）
├── resourcepack/                   # 自动生成的小地图资源包 ZIP
├── data/                           # 背包事务、开本扣费凭证、实例清单与 .bundled-greyward 标记
├── pack/                           # 完整地牢内容包目录（支持文件夹或 .zip）
│   ├── mossdeep/                   # 内置内容包：苔井矿谷
│   │   ├── pack.yml                # 内容包清单（pack/ 下必需）
│   │   ├── block-geometry.json     # 可选：整包补充原版方块几何定义
│   │   ├── rooms/                  # 1. 房间模板（*.droom.json 及附带 .dparts.json/.nbt/.schem/.jigsaw.json）
│   │   ├── models/                 # 2. 3D 展示模型预设（*.model.yml）与 assets/ 资产目录
│   │   │   └── assets/             #    模型源资产（.yml / .bbmodel / .bdengine 等）
│   │   ├── themes/                 # 3. 主题调色板（*.theme.yml）
│   │   ├── terrains/               # 4. 可复用背景地形预设（*.yml）
│   │   ├── objectives/             # 5. 地牢目标（*.yml）
│   │   ├── encounters/             # 6. 遭遇生成表（*.yml）
│   │   ├── entities/               # 7. 全局自定义怪物（*.yml）
│   │   ├── mob_qualities/          # 8. 怪物品质与深度/难度缩放配置（*.yml）
│   │   ├── loot_qualities/         # 9. 随机装备品质与词条配置（*.yml）
│   │   ├── chest_tiers/            # 10. 宝箱分级预设、交互次数与陷阱（*.yml）
│   │   ├── loot/                   # 11. 战利品表（*.yml）
│   │   ├── powers/                 # 12. 副本与房间 Power（*.yml）
│   │   ├── room_events/            # 13. 随机房间事件池定义（*.yml）
│   │   ├── affixes/                # 14. 开局副本词缀（*.yml）
│   │   └── profiles/               # 15. 地牢档案总装配置（*.yml）
│   ├── greyward/                   # 内置内容包：灰垣旧城（目录结构同上）
│   └── custom_dungeon.zip          # 压缩包形式的内容包（根目录直接含 pack.yml）
└── general_configs/                # 散装地牢配置目录（无需 pack.yml，支持除 models/ 外的子目录）
    ├── rooms/
    ├── themes/
    ├── terrains/
    ├── objectives/
    ├── encounters/
    ├── entities/
    ├── mob_qualities/
    ├── loot_qualities/
    ├── chest_tiers/
    ├── loot/
    ├── powers/
    ├── room_events/
    ├── affixes/
    └── profiles/
```

插件启动时会补齐 `general_configs/` 下缺失的一级目录，不会写入示例配置或覆盖已有文件。

---

## 全部 15 类内容子目录读取规则

所有内容子目录均支持**多级子文件夹递归扫描**（按相对路径字典序稳定扫描），不跟随符号链接（`NOFOLLOW_LINKS`）：

| 序号 | 子目录 | 扫描后缀 | ID 来源与格式 | 用途与参考页面 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `rooms/` | `.droom.json` | JSON 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 房间几何模板、连接器、POI、部件插槽、模型插槽与外部结构引用，见[房间模板概览](../rooms/README.md) |
| 2 | `models/` | `.model.yml` + `assets/` | 去掉 `.model.yml` 的文件名，内部限定为 `<包ID>:<模型ID>` | 3D 展示模型预设与 `assets/` 下的源资产（**仅版本化 `pack/` 内容包支持**），见[3D 展示模型与动画](../display-models.md) |
| 3 | `themes/` | `.theme.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 材质槽位映射、采样噪点、溶洞表面噪声与走廊样式，见[主题调色板概览](../themes/README.md) |
| 4 | `terrains/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 可复用的程序化/原版/外部背景地形、群系与房间适配，见[背景地形配置](../profiles/terrain.md) |
| 5 | `objectives/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 经典目标、动态目标与 `custom` 自定义目标，见[地牢目标系统](../objectives/README.md) |
| 6 | `encounters/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 怪物波次、权重、保底首领与品质表引用，见[遭遇生成表](../entities-and-encounters/encounters.md) |
| 7 | `entities/` | `.yml` | YAML 顶层 `id`（**`[a-z0-9_-]{1,57}`**，不含 `:`） | 跨档案复用的全局自定义怪物定义，见[自定义怪物配置](../entities-and-encounters/entities.md) |
| 8 | `mob_qualities/` | `.yml` | YAML 顶层 `id`（**`[a-z0-9_-]{1,64}`**） | 精英/普通等怪物品质、深度与难度缩放公式；详见[怪物品质与缩放](../entities-and-encounters/mob-qualities.md) |
| 9 | `loot_qualities/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 随机装备品质、耐久损耗、随机附魔与词条，见[战利品装备品质](../loot-and-keys/loot-qualities.md) |
| 10 | `chest_tiers/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 可复用的宝箱分级、开启次数、交互方式、陷阱与品质权重，见[宝箱分级与陷阱](../loot-and-keys/chest-tiers-and-traps.md) |
| 11 | `loot/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 宝箱、矿脉与通关结算战利品表，见[战利品表配置](../loot-and-keys/loot-tables.md) |
| 12 | `powers/` | `.yml` | **去掉 `.yml` 的文件名** | 词缀、档案全局、宝箱陷阱、房间事件与特殊房间引用的 Power，见[Power 系统概览](../powers/README.md) |
| 13 | `room_events/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 随机房间事件定义与匹配规则，见[随机房间事件](../room-events/room-events.md) |
| 14 | `affixes/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 开局词缀与数值/Power 效果，见[词缀系统](../affixes/README.md) |
| 15 | `profiles/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 地牢档案总装配置，见[地牢档案配置](../profiles/README.md) |

{% hint style="info" %}
**内置默认怪物品质兜底（`general_configs/mob_qualities/default.yml`）**：
所有遭遇表在未显式指定 `quality-profile` 时都会使用 `id: default` 的怪物品质表。如果所有内容包与 `general_configs/mob_qualities/` 中都**没有**定义 `id: default`，插件会自动从 JAR 内置的默认配置读取默认品质表并计入 `revision`。若你想自定义全局默认怪物品质，可在 `general_configs/mob_qualities/` 或任意内容包的 `mob_qualities/` 中提供一个 `id: default` 的 YAML 文件（确保全服只有一个 `id: default`）。
{% endhint %}

### 包根目录附加文件

* **`block-geometry.json`**：位于内容包根目录或 `general_configs/` 根目录。用于为房间模板与主题调色板补充自定义或新版原版方块的几何碰撞/契约描述（`BlockGeometry`），修改后会计入内容摘要 `revision`。
* **房间附带资产**：放在 `rooms/` 下、由 `.droom.json` 相对路径引用的 `.dparts.json`（部件库）、`.nbt` / `.schem`（外部结构）与 `.jigsaw.json`（拼图池），不单独按后缀注册为房间，但会被 `.droom.json` 解析并计入 `assetRevision`。参见[原版结构导入与 Jigsaw 拼图池](../rooms/structure-import-and-jigsaw.md)。

---

## 来源排序、唯一性约束与校验流水线

### 1. 字典序来源加载与 `Duplicate ID` 禁止

1. `ContentSources.open()` 收集 `general_configs/`（来源 ID 固定为 `general_configs`，版本号为 `null`）以及 `pack/` 下所有 `enabled: true` 的内容包（来源 ID 为 `pack.yml` 中的 `id`）。
2. 所有来源按 **`Source::id` 字典序升序**排列；扫描某一子目录时，来源内部再按文件的**相对路径字典序**升序读取。
3. 每类资产维护独立的 `origins` 映射表。一旦出现与此前已加载条目相同的 ID，立即报错：
   ```text
   Error: <当前来源路径>: Duplicate ID <id>, also defined in <先加载的来源路径>
   ```
   **不存在“后加载覆盖先加载”的行为**。即使在 `general_configs/` 中放置同名 ID 文件，同样会触发 `Duplicate ID` 错误并阻止快照替换。

### 2. 分阶段加载与交叉校验顺序

服务器启动第一 Tick 或执行 `/dungeon reload` 时，插件按以下 4 个阶段依次加载并校验全部资源：

1. **几何、3D 模型与主题材质校验**
   * 加载各来源根目录的 `block-geometry.json` 与版本化内容包的 `models/*.model.yml` + `models/assets/`。
   * 解析 `rooms/*.droom.json`：校验 `modelSockets` 引用的模型存在且合法，运行离线几何连通性校验（要求所有连接器与 POI 从入口可达、满足 2 格净空，且检查外部结构/部件库哈希）。
   * 解析 `themes/*.theme.yml`：校验所有材质槽位几何契约，并在**主线程**通过 `Bukkit.createBlockData` 验证房间与主题中出现的所有方块状态字符串。
2. **怪物品质、宝箱分级、遭遇、怪物与战利品加载**
   * 在主线程加载 `mob_qualities/`（缺失 `default` 时回退读取 JAR 内置 `default.yml`）、`loot_qualities/`、`chest_tiers/`、`encounters/`（校验刷怪提供者钩子）、`entities/`（校验原版生物、MythicMobs、EnchantedMobs、MythicRewards 钩子）和 `loot/`。
3. **目标、Power 与房间事件校验**
   * 构造 Power 校验器，依次加载 `objectives/`、`powers/` 和 `room_events/`。
   * 校验 `powers/` 与 `room_events/` 的触发器合法性、能力嵌套深度（最多 3 层，单层最多 8 个子能力）、条件嵌套深度（最多 4 层，单层最多 16 个条件）以及锁房阶段闭环。
   * 回头交叉校验 `chest_tiers/` 与 `loot/` 中引用的 `trap.power`、`trap.powers` 与 `include` 子表是否存在且未自引用。
4. **词缀、地形与地牢档案总装校验**
   * 先加载 `affixes/`（校验引用的 Power）与 `terrains/`（在主线程解析默认基准高度 `80` 下的地形预设）。
   * 最后加载 `profiles/`，对每个档案执行全量校验：
     * 解析档案局部 `entities:` 与 `starter-kit:` 并校验第三方钩子；
     * 校验 `affixes.pool`、`powers`、`special-rooms` 锁房闭环与锚点、`room-events` 锚点、以及所有遭遇中引用的怪物实体（支持档案局部 `entities:` 优先于全局 `entities/`）；
     * 对目标池中的每一个目标，校验起点房 `start`/`extraction` POI、所有候选房间在全部允许旋转角度（`0/90/180/270`）与所选主题池下的编译结果及 `combat-barriers` 无遮挡、`jigsaw_stitch` 地形采样兼容性、`scavenger` 寻物来源、`repair` 阶段匹配、`required-tags` 可满足性；
     * 校验 `entry.requires-completion` 前置通关链是否存在未知档案或循环依赖。

---

## 内容摘要（Revision）与 `/dungeon reload` 原子热重载

* **摘要追踪**：每当某个文件成功加载，其来源 ID（仅版本化包）、相对路径与原始字节都会按确定顺序喂入 `SHA-256` 摘要；最终 64 位十六进制字符串存入 `ContentSnapshot.revision()`，用于确定性随机种子与 Velocity 跨服版本对齐。
* **异步加载 + 主线程校验**：执行 `/dungeon reload` 时，插件在后台异步线程读取磁盘、解析 JSON/YAML 并执行几何编译，仅在需要调用服务端方块/物品/第三方插件校验时切回主线程，避免卡服。
* **零错误原子切换**：只有在全部 4 个阶段**零错误**时，新构建的 `ContentSnapshot` 才会原子替换内存中的当前快照；若存在任意语法错误、ID 冲突或引用缺失，控制台会逐条输出精确到文件路径的错误信息，同时正在运行及新开启的副本会安全保留上一次成功加载的快照。
