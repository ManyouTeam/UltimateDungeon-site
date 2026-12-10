# 📂目录结构与热重载

## 目录结构总览

UltimateDungeon 将文件按职责分为三块：插件根目录存放全局配置、语言、菜单、配装界面与已保存物品；`pack/` 和 `general_configs/` 存放地牢内容配置；`data/` 存放运行时事务与状态文件。

```text
plugins/UltimateDungeon/
├── config.yml                      # 全局配置（含虚空坠落、世界边界默认值）
├── loadout-menu.yml                # /dungeon loadout 限额带入菜单（缺失时自动生成）
├── languages/                      # 语言文件（en_US.yml / zh_CN.yml）
├── menus/                          # 物品栏菜单配置（*.yml）
├── items/                          # /dungeon saveitem 保存的物品（*.yml）
├── resourcepack/                   # 自动生成的小地图资源包 ZIP
├── data/                           # 背包事务、开本扣费凭证、实例清单与 .bundled-greyward 标记
├── pack/                           # 地牢内容包目录（支持文件夹或 .zip）
│   ├── mossdeep/                   # 内置内容包：苔井矿谷
│   │   ├── pack.yml                # 内容包清单（pack/ 下必需）
│   │   ├── block-geometry.json     # 可选：补充原版或自定义方块几何定义
│   │   ├── rooms/                  # 1. 房间模板（*.droom.json 及附带结构/部件文件）
│   │   ├── models/                 # 2. 3D 展示模型预设（*.model.yml）与 assets/ 源资产
│   │   │   └── assets/             #    模型源资产（.yml / .bbmodel / .bdengine 等）
│   │   ├── themes/                 # 3. 主题调色板（*.theme.yml）
│   │   ├── terrains/               # 4. 可复用背景地形预设（*.yml）
│   │   ├── objectives/             # 5. 地牢目标（*.yml）
│   │   ├── encounters/             # 6. 遭遇生成表（*.yml）
│   │   ├── entities/               # 7. 全局自定义怪物（*.yml）
│   │   ├── mob_qualities/          # 8. 怪物品质与深度/难度缩放（*.yml）
│   │   ├── loot_qualities/         # 9. 随机装备品质与词条（*.yml）
│   │   ├── chest_tiers/            # 10. 宝箱分级预设、开启次数与陷阱（*.yml）
│   │   ├── loot/                   # 11. 战利品表（*.yml）
│   │   ├── powers/                 # 12. 副本与房间 Power（*.yml）
│   │   ├── room_events/            # 13. 随机房间事件（*.yml）
│   │   ├── affixes/                # 14. 开局副本词缀（*.yml）
│   │   └── profiles/               # 15. 地牢档案总装配置（*.yml）
│   ├── greyward/                   # 内置内容包：灰垣旧城（目录结构同上）
│   └── custom_dungeon.zip          # ZIP 形式的内容包（根目录直接包含 pack.yml）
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

每次启动时，插件会自动补齐 `general_configs/` 下缺失的一级内容子目录，但不会写入示例配置，也不会覆盖已有文件。

---

## 15 类内容子目录与附加文件

所有内容子目录都会递归扫描多层子文件夹（按相对路径字典序稳定读取），且不会跟随符号链接。

| 序号 | 子目录 | 识别后缀 | ID 来源与格式 | 用途与参考页面 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `rooms/` | `.droom.json` | JSON 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 房间几何模板、连接器、POI、部件插槽、模型插槽与外部结构引用，见[房间模板概览](../rooms/README.md) |
| 2 | `models/` | `.model.yml` + `assets/` | 去掉 `.model.yml` 的文件名，内部写作 `<包ID>:<模型ID>` | 3D 展示模型预设与 `assets/` 源资产（**仅版本化 `pack/` 内容包支持**），见[3D 展示模型与动画](../display-models.md) |
| 3 | `themes/` | `.theme.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 材质槽位映射、采样噪点、溶洞表面噪声与走廊样式，见[主题调色板概览](../themes/README.md) |
| 4 | `terrains/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 可复用的程序化/原版/外部背景地形、群系与房间适配，见[背景地形配置](../profiles/terrain.md) |
| 5 | `objectives/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 经典目标、动态目标与 `custom` 自定义目标，见[地牢目标系统](../objectives/README.md) |
| 6 | `encounters/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 怪物波次、权重、保底首领与品质表引用，见[遭遇生成表](../entities-and-encounters/encounters.md) |
| 7 | `entities/` | `.yml` | YAML 顶层 `id`（**`[a-z0-9_-]{1,57}`**，不含 `:`） | 跨档案复用的全局自定义怪物，见[自定义怪物配置](../entities-and-encounters/entities.md) |
| 8 | `mob_qualities/` | `.yml` | YAML 顶层 `id`（**`[a-z0-9_-]{1,64}`**） | 精英/普通等怪物品质、深度与难度缩放公式，见[怪物品质与缩放](../entities-and-encounters/mob-qualities.md) |
| 9 | `loot_qualities/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 随机装备品质、耐久损耗、随机附魔与词条，见[战利品装备品质](../loot-and-keys/loot-qualities.md) |
| 10 | `chest_tiers/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 可复用的宝箱分级、开启次数、交互方式、陷阱与品质权重，见[宝箱分级与陷阱](../loot-and-keys/chest-tiers-and-traps.md) |
| 11 | `loot/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 宝箱、矿脉与通关结算战利品表，见[战利品表配置](../loot-and-keys/loot-tables.md) |
| 12 | `powers/` | `.yml` | **去掉 `.yml` 的文件名** | 词缀、档案全局、宝箱陷阱、房间事件与特殊房间引用的 Power，见[Power 系统概览](../powers/README.md) |
| 13 | `room_events/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 随机房间事件定义与匹配规则，见[随机房间事件](../room-events/room-events.md) |
| 14 | `affixes/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 开局词缀与数值/Power 效果，见[词缀系统](../affixes/README.md) |
| 15 | `profiles/` | `.yml` | YAML 顶层 `id`（`[a-z0-9_:-]{1,64}`） | 地牢档案总装配置，见[地牢档案配置](../profiles/README.md) |

{% hint style="info" %}
**默认怪物品质表兜底（`id: default`）**
遭遇表未显式指定 `quality-profile` 时，默认使用 `id: default` 的怪物品质表。如果所有内容包和 `general_configs/mob_qualities/` 中都没有定义 `id: default`，插件会自动读取 JAR 内置的默认品质表并计入内容版本摘要。若需自定义全局默认品质，在任意一处 `mob_qualities/` 中放一个 `id: default` 的 YAML 即可（全服只能存在一份）。
{% endhint %}

### 附加资源文件

* **`block-geometry.json`**：放在内容包根目录或 `general_configs/` 根目录，用于为房间模板与主题补充新版原版方块或自定义方块的几何碰撞描述，修改后会影响内容版本摘要。
* **房间附带资产**：放在 `rooms/` 下、由 `.droom.json` 通过相对路径引用的 `.dparts.json`（部件库）、`.nbt` / `.schem`（外部结构）和 `.jigsaw.json`（拼图池）。它们不会单独注册为房间，但会在解析模板时一并校验并计入房间资产版本。详见[原版结构导入与 Jigsaw 拼图池](../rooms/structure-import-and-jigsaw.md)。

---

## 加载顺序与 ID 唯一性

插件会同时收集两类内容来源：`general_configs/`（固定来源 ID 为 `general_configs`）以及 `pack/` 下所有 `enabled: true` 的内容包（来源 ID 取自 `pack.yml` 中的 `id`）。

* **稳定排序**：所有来源按来源 ID 字典序升序排列；每个来源内部再按文件的相对路径字典序升序扫描。
* **严格禁止重名**：每类内容各自维护唯一的 ID 注册表。只要不同文件（无论来自内容包还是 `general_configs/`）声明了相同的 ID，就会直接报错并中止加载：
  ```text
  Error: <当前来源路径>: Duplicate ID <id>, also defined in <先加载的来源路径>
  ```
* **不存在覆盖机制**：后加载的文件不会覆盖先加载的同名定义。若要修改内置内容包中的配置，请直接编辑对应包内文件，或禁用原包后使用自己的配置。

---

## 四阶段加载与交叉校验

服务端启动后的首个 Tick 或执行 `/dungeon reload` 时，插件会按依赖顺序分 4 个阶段加载并校验全部地牢内容：

1. **几何、3D 模型与主题**
   * 加载 `block-geometry.json` 与版本化内容包中的 `models/` 资产。
   * 解析 `rooms/` 模板：检查 `modelSockets` 引用的模型是否合法，执行离线连通性校验（所有连接器与 POI 必须从入口可达且满足 2 格净空），并校验外部结构与部件库哈希。
   * 解析 `themes/` 调色板：检查材质槽位契约，并在主线程校验房间与主题中出现的所有方块状态字符串。
2. **品质、宝箱、遭遇、怪物与战利品**
   * 在主线程依次加载 `mob_qualities/`（缺失 `default` 时回退内置配置）、`loot_qualities/`、`chest_tiers/`、`encounters/`、`entities/` 与 `loot/`。
   * 同步校验刷怪与物品相关的第三方插件钩子（如原版生物、MythicMobs、EnchantedMobs、MythicRewards 等）。
3. **目标、Power 与房间事件**
   * 加载 `objectives/`、`powers/` 和 `room_events/`。
   * 校验触发器合法性、能力嵌套上限（最多 3 层，单层最多 8 个子能力）、条件嵌套上限（最多 4 层，单层最多 16 个条件）以及锁房阶段是否能正常解锁。
   * 交叉检查 `chest_tiers/` 与 `loot/` 中引用的陷阱 Power（`trap.power` / `trap.powers`）及 `include` 子表是否存在且没有自引用。
4. **词缀、地形与地牢档案总装**
   * 加载 `affixes/`（校验所引用的 Power）与 `terrains/`（按默认基准高度 `80` 在主线程解析地形预设）。
   * 最后加载 `profiles/`，对每个档案做完整联动检查：
     * 解析档案局部 `entities:` 与 `starter-kit:` 及其第三方钩子，并核对遭遇中引用的怪物（局部 `entities:` 优先于全局 `entities/`）；
     * 检查 `affixes.pool`、`powers`、`special-rooms` 锁房闭环与锚点、`room-events` 锚点；
     * 针对目标池中的每个目标，校验起点房 `start`/`extraction` POI、候选房间在所有允许旋转角度（`0/90/180/270`）与主题池下的编译结果、战斗屏障无遮挡、Jigsaw 地形采样兼容性、拾荒来源、维修阶段匹配及 `required-tags` 可满足性；
     * 检查 `entry.requires-completion` 前置通关链，防止引用不存在的档案或出现循环依赖。

---

## 内容版本摘要（Revision）与原子热重载

* **确定性版本摘要**：每个成功加载的文件都会按固定顺序将来源 ID（仅版本化内容包）、相对路径与原始字节计入 `SHA-256` 摘要，生成 64 位十六进制版本号（`revision`）。它既用于保证同配置下的确定性随机种子，也用于 Velocity 跨服模式校验各节点内容是否一致。
* **后台加载，主线程校验**：执行 `/dungeon reload` 时，磁盘读取、JSON/YAML 解析与房间几何编译都在异步线程完成，仅在校验方块状态、物品与第三方插件钩子时切回主线程，尽量减少卡顿。
* **零错误原子切换**：只有全部 4 个阶段**没有任何错误**时，新内容才会一次性替换当前生效的配置快照。只要出现语法错误、ID 重复或引用缺失，控制台就会输出精确到文件路径的错误列表，本次重载中止，正在运行与新开启的副本继续安全使用上一次成功加载的内容。
