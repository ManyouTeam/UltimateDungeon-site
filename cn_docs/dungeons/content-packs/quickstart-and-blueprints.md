# 🚀快速上手与默认包架构蓝图

本页分为两部分：
1. **5 文件最小可运行内容包**：从零搭建一个可通过 `/dungeon reload` 全部校验并直接开本游玩的最小内容包。
2. **双内置内容包架构蓝图**：对比拆解内置的 **Mossdeep（苔井矿谷）** 与 **Greyward（灰垣旧城）**，帮助你按需求选择合适的配置路线。

---

## 第一部分：5 文件最小可运行内容包

在 `plugins/UltimateDungeon/pack/` 下新建文件夹 `my_crypt/`，放入以下 5 个核心文件：

```text
plugins/UltimateDungeon/pack/my_crypt/
├── pack.yml
├── rooms/
│   ├── my_crypt_start.droom.json
│   └── my_crypt_hall.droom.json
├── themes/
│   └── my_crypt.theme.yml
└── profiles/
    └── my_crypt.yml
```

{% hint style="info" %}
以下 5 文件示例复用了内置 `mossdeep` 包中的默认遭遇（`mossdeep_watch`）、战利品（`mossdeep_satchel` / `mossdeep_cache`）与击杀类目标（若你删掉了内置包，文末也附带了 3 个可直接粘贴的独立 `objectives/`、`encounters/`、`loot/` 最小文件）。
{% endhint %}

### 1. `pack.yml`

```yaml
id: my_crypt
version: '1.0.0'
schema: 1
enabled: true
```

### 2. `rooms/my_crypt_start.droom.json`（起点房）

一间 `11×7×11` 的石室，东侧开 1 扇 `3×3` 门洞，内含 1 个必填的 `start` 出生点：

```json
{
  "formatVersion": 1,
  "boundsConvention": "half_open",
  "id": "my_crypt_start",
  "size": [11, 7, 11],
  "tags": ["start"],
  "allowedRotations": [0, 90, 180, 270],
  "slotContracts": {
    "@wall": { "family": "FULL_CUBE" },
    "@floor": { "family": "FULL_CUBE" },
    "@light": { "family": "FULL_CUBE", "minEmission": 10 }
  },
  "primitives": [
    { "id": "floor", "type": "box", "min": [0, 0, 0], "max": [11, 1, 11], "slot": "@floor" },
    { "id": "roof",  "type": "box", "min": [0, 6, 0], "max": [11, 7, 11], "slot": "@wall" },
    { "id": "wall_n","type": "box", "min": [0, 1, 0], "max": [11, 6, 1],  "slot": "@wall" },
    { "id": "wall_s","type": "box", "min": [0, 1, 10],"max": [11, 6, 11], "slot": "@wall" },
    { "id": "wall_w","type": "box", "min": [0, 1, 1], "max": [1, 6, 10],  "slot": "@wall" },
    { "id": "wall_e","type": "box", "min": [10, 1, 1],"max": [11, 6, 10], "slot": "@wall" },
    { "id": "lamp",  "type": "box", "min": [5, 5, 5], "max": [6, 6, 6],   "slot": "@light" }
  ],
  "connectors": [
    {
      "id": "east_0",
      "facing": "EAST",
      "anchor": [10, 1, 5],
      "width": 3,
      "height": 3,
      "tag": "walk_3x3",
      "weight": 1,
      "aperture": { "min": [10, 1, 4], "max": [11, 4, 7] },
      "insideStand": [9, 1, 5],
      "sealSlot": "@wall"
    }
  ],
  "pois": [
    {
      "id": "spawn",
      "type": "start",
      "position": [5, 1, 5]
    }
  ]
}
```

### 3. `rooms/my_crypt_hall.droom.json`（普通战斗/宝箱房）

一间东西双向连通的 `11×7×11` 石厅，内置 1 个刷怪点（`mob`）与 1 个宝箱点（`loot`，使用 `CHEST` 契约槽位 `@chest`）：

```json
{
  "formatVersion": 1,
  "boundsConvention": "half_open",
  "id": "my_crypt_hall",
  "size": [11, 7, 11],
  "tags": ["hall"],
  "allowedRotations": [0, 90, 180, 270],
  "slotContracts": {
    "@wall": { "family": "FULL_CUBE" },
    "@floor": { "family": "FULL_CUBE" },
    "@light": { "family": "FULL_CUBE", "minEmission": 10 },
    "@chest": { "family": "CHEST" }
  },
  "primitives": [
    { "id": "floor", "type": "box", "min": [0, 0, 0], "max": [11, 1, 11], "slot": "@floor" },
    { "id": "roof",  "type": "box", "min": [0, 6, 0], "max": [11, 7, 11], "slot": "@wall" },
    { "id": "wall_n","type": "box", "min": [0, 1, 0], "max": [11, 6, 1],  "slot": "@wall" },
    { "id": "wall_s","type": "box", "min": [0, 1, 10],"max": [11, 6, 11], "slot": "@wall" },
    { "id": "wall_w","type": "box", "min": [0, 1, 1], "max": [1, 6, 10],  "slot": "@wall" },
    { "id": "wall_e","type": "box", "min": [10, 1, 1],"max": [11, 6, 10], "slot": "@wall" },
    { "id": "lamp",  "type": "box", "min": [5, 5, 5], "max": [6, 6, 6],   "slot": "@light" }
  ],
  "connectors": [
    {
      "id": "west_0",
      "facing": "WEST",
      "anchor": [0, 1, 5],
      "width": 3,
      "height": 3,
      "tag": "walk_3x3",
      "weight": 1,
      "aperture": { "min": [0, 1, 4], "max": [1, 4, 7] },
      "insideStand": [1, 1, 5],
      "sealSlot": "@wall"
    },
    {
      "id": "east_0",
      "facing": "EAST",
      "anchor": [10, 1, 5],
      "width": 3,
      "height": 3,
      "tag": "walk_3x3",
      "weight": 1,
      "aperture": { "min": [10, 1, 4], "max": [11, 4, 7] },
      "insideStand": [9, 1, 5],
      "sealSlot": "@wall"
    }
  ],
  "pois": [
    {
      "id": "guard_1",
      "type": "mob",
      "position": [5, 1, 5]
    },
    {
      "id": "chest_1",
      "type": "loot",
      "position": [5, 1, 2],
      "blockSlot": "@chest",
      "interactionStand": [5, 1, 3]
    }
  ]
}
```

### 4. `themes/my_crypt.theme.yml`（主题调色板）

必须覆盖所有房间 `slotContracts` 中用到的槽位：

```yaml
formatVersion: 1
id: my_crypt_stone
palette:
  '@wall':
    contract: FULL_CUBE
    choices:
      - block: 'minecraft:stone_bricks'
        weight: 6
      - block: 'minecraft:cracked_stone_bricks'
        weight: 2
      - block: 'minecraft:mossy_stone_bricks'
        weight: 2
  '@floor':
    contract: FULL_CUBE
    choices:
      - block: 'minecraft:deepslate_tiles'
        weight: 1
  '@light':
    contract: FULL_CUBE
    minEmission: 10
    choices:
      - block: 'minecraft:sea_lantern'
        weight: 1
  '@chest':
    contract: CHEST
    choices:
      - block: 'minecraft:chest[type=single,waterlogged=false]'
        weight: 1
```

### 5. `profiles/my_crypt.yml`（地牢档案）

包含所有必填顶层键；这里采用 `extraction.method: anywhere`（无需在起点房额外放置撤离方块），若想改为定点/传送门撤离，可在起点房添加 `extraction` POI：

```yaml
id: my_crypt
schema: 1

entry:
  party:
    min: 1
    max: 4

time-limit-seconds: 600

layout:
  start-template: my_crypt_start
  room-count: 6
  rooms:
    - my_crypt_hall

theme-pool:
  my_crypt_stone: 1

objective: mossdeep_delvers
encounter: mossdeep_watch

loot:
  chest: mossdeep_satchel
  completion: mossdeep_cache

extraction:
  method: anywhere
  channel-seconds: 3
```

保存后在游戏内执行 `/dungeon reload`，无报错后即可执行 `/dungeon start my_crypt` 体验！

{% hint style="tip" %}
**完全不依赖内置包的 3 个补充文件**：如果你移除了 `mossdeep`，只需在 `my_crypt/` 下额外创建：
* `objectives/my_crypt_kill.yml`：`id: my_crypt_kill`、`type: kill`、`target: 6`、`completion: extract`
* `encounters/my_crypt_mobs.yml`：`id: my_crypt_mobs`、`provider: vanilla`、`min-count: 2`、`max-count: 3`、`mobs: { ZOMBIE: 3, SKELETON: 2 }`
* `loot/my_crypt_loot.yml`：`id: my_crypt_loot`、`rolls: 2`、`entries: { bread: { weight: 1, item: { material: BREAD, amount: 4 } } }`

然后把 `profiles/my_crypt.yml` 中的 `objective`、`encounter`、`loot.chest`、`loot.completion` 分别指向这三个 ID 即可。
{% endhint %}

---

## 第二部分：双内置内容包架构蓝图对比

UltimateDungeon 内置了两套风格迥异的完整工业级内容包，几乎覆盖了插件的全部能力。新建地牢前，建议先看清两套蓝图的定位差异：

| 架构维度 | Mossdeep（苔井矿谷） | Greyward（灰垣旧城） |
| :--- | :--- | :--- |
| **核心题材** | 地下多层溶洞矿谷（5 层递进深度） | 开放式地面废墟城镇 + 嵌套 B1 下水道 |
| **背景地形（`terrains/`）** | `mossdeep-rock`：全高度实心岩石（`clamp: [2047, 2047]`）+ `stone`/`deepslate` 地层 + `adaptation.mode: bury` | `greyward-paving`：地表石板铺地（`level: 84`）+ `patch-size: 5` 拼花调色板 + `bury` + **`preserve-surface-margins: true`** |
| **布局拓扑（`layout`）** | **5 层（`layout.floors` + `layout.descent`）**：`canopy` → `cavern` 用 `connection.type: hub`，由两条竖井接入同一个枢纽；`forge` → `glacier` → `roots` 各用 `connection.type: shaft` 接到上一层 | **单层街区 + 嵌套子地牢（`layout.sub-dungeon`）**：地面开启 `loops.maximum-length: 0` 与 **`connect-all-adjacent: true`** 直接打通相邻街道；地下通过 `sub-dungeon`（`branches: 2` + `waterway-junction-tag`）接出 2 条汇流下水道 |
| **主题材质（`themes/`）** | 5 套楼层主题，大量使用 **`ROCK_SURFACE`** 契约 + `wall-noise` / `surface-noise` 雕刻自然洞壁与钟乳石 | 1 套城邦主题，侧重 `clustered` 聚类砖石、木梁、围栏与屋顶天际线 |
| **房间构建方式** | DSL 几何体 + 附带 `.nbt` 细节资产 + `partLibraries` 部件组合 | DSL 几何体 + 完整 3D 展示模型插槽（`models/` + `modelSockets`）+ `floorZones` 区域清怪进度（`clear-display`） |
| **目标体系（`objectives/`）** | 多目标池（`objective-pool`）：涵盖共鸣、击杀、寻路（`trail`）、寻物委托（`scavenger`）、宾果（`bingo`）、多阶段修复等 | 固定封印目标（`greyward_seals`），结合城镇地标（城堡、钟楼、监狱、大教堂、竞技场）探索 |
| **房间机制与事件** | 丰富的全局随机房间事件（`room_events/`：7 种事件）+ 多个 `special-rooms` 机关房 + `affixes` 词缀池 | 重点地标 `combat-barriers` 战斗屏障 + 分区 `clear-display` 推进（钟楼三层闯关）+ 竞技场锁房波次（`special-rooms`） |
| **怪物与战利品** | 跨楼层自定义怪物 + 矿脉采集（`on-vein-harvest`）+ 击杀掉铜币事件（`events.on-mob-kill`） | 独立 `mob_qualities/` 品质缩放 + 3 档 `chest_tiers/`（探索/补给/金库宝箱）+ `loot_qualities/` 装备品质 |
| **撤离与 HUD** | `portal` 传送门撤离（`points: 5`）+ 双 BossBar（含 `{dungeon_minimap}`）+ `on-room-enter` 进房提示 | `portal` 传送门撤离（`points: 5`、`scope: party`）+ 双 BossBar（含 `{dungeon_minimap}`） |

---

## 配置路线图（按阶段查文档）

建议按以下顺序逐步完善你的内容包：

1. **搭骨架**：先阅读[地牢档案配置](../profiles/README.md)、[入场、背包与经济](../profiles/entry-and-economy.md)与[背景地形配置](../profiles/terrain.md)，确定地牢是地下实心挖空还是地表开放城镇。
2. **定拓扑**：前往[布局、规模与多层结构](../profiles/layout-and-floors.md)与[世界边界与缩圈](../profiles/world-border.md)，设计单层、多层竖井、嵌套子地牢或 Jigsaw 拼图结构。
3. **造房间与主题**：参考[房间模板概览](../rooms/README.md)（几何、连接器、POI、部件库、外部结构导入与 MCP 工具）、[主题调色板](../themes/README.md)和[3D 展示模型](../display-models.md)。
4. **填玩法**：依次配置[地牢目标系统](../objectives/README.md)、[怪物与遭遇](../entities-and-encounters/README.md)、[战利品、宝箱与撤离](../loot-and-keys/README.md)、[词缀系统](../affixes/README.md)。
5. **加机关与演出**：最后用[房间绑定、事件与 HUD](../profiles/rooms-and-hud.md)、[随机事件与特殊房间](../room-events/README.md)和[Power 系统](../powers/README.md)打磨战斗屏障、锁房波次、BossBar 与音效粒子演出。
