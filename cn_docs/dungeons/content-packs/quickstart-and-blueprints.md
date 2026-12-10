# 🚀快速上手与默认包架构蓝图

本页先带你用 **5 个文件**搭出一个能直接通过 `/dungeon reload` 校验并开本游玩的最小内容包，再对比拆解内置的 **Mossdeep（苔井矿谷）** 与 **Greyward（灰垣旧城）**，方便你在正式设计地牢前选定参考蓝图。

---

## 第一部分：5 文件最小可运行内容包

在 `plugins/UltimateDungeon/pack/` 下新建 `my_crypt/` 目录，依次放入下面 5 个文件：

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
为了让示例尽量精简，下面直接复用了内置 `mossdeep` 包中的目标（`mossdeep_delvers`）、遭遇（`mossdeep_watch`）和战利品表（`mossdeep_satchel` / `mossdeep_cache`）。如果你已经移除 `mossdeep`，可以参考文末的独立配置说明替换为自定义文件。
{% endhint %}

### 1. 内容包清单：`pack.yml`

声明内容包的唯一 ID、版本号与启用状态：

```yaml
id: my_crypt
version: '1.0.0'
schema: 1
enabled: true
```

### 2. 起点房：`rooms/my_crypt_start.droom.json`

一间 `11×7×11` 的石室，东侧开一扇 `3×3` 门洞，并在中央放置必填的 `start` 出生点：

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

### 3. 普通战斗与宝箱房：`rooms/my_crypt_hall.droom.json`

一间东西双向连通的 `11×7×11` 石厅，内置 1 个刷怪点（`mob`）和 1 个宝箱点（`loot`，使用 `CHEST` 槽位 `@chest`）：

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

### 4. 主题调色板：`themes/my_crypt.theme.yml`

为房间 `slotContracts` 中声明的全部材质槽位分配实际方块：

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

### 5. 地牢档案：`profiles/my_crypt.yml`

把房间、主题、目标、遭遇、战利品与撤离方式组装成可开局的档案。示例使用 `extraction.method: anywhere`（无需在起点房放置撤离方块）；如果改为定点或传送门撤离，记得在起点房补充 `extraction` POI。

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

保存后在游戏内执行 `/dungeon reload`，校验通过后运行 `/dungeon start my_crypt` 即可进入体验。

{% hint style="tip" %}
**完全不依赖内置包的做法**
如果你删除了 `mossdeep`，只需在 `my_crypt/` 中补建以下三类文件，再将 `profiles/my_crypt.yml` 里的 `objective`、`encounter`、`loot.chest` 与 `loot.completion` 指向对应 ID 即可：
* `objectives/`：任选一种[地牢目标](../objectives/README.md)（例如无需额外目标房的 `custom` 或 `scavenger` 目标）。
* `encounters/`：一份基础原版刷怪[遭遇生成表](../entities-and-encounters/encounters.md)。
* `loot/`：一份宝箱/通关共用的[战利品表](../loot-and-keys/loot-tables.md)。
{% endhint %}

---

## 第二部分：双内置内容包架构蓝图

UltimateDungeon 自带两套风格完全不同的完整内容包，几乎覆盖了插件的全部功能。动手设计自己的地牢前，可以先对比两者的路线差异：

| 设计维度 | Mossdeep（苔井矿谷） | Greyward（灰垣旧城） |
| :--- | :--- | :--- |
| **整体题材** | 5 层递进式地下溶洞矿谷 | 开放式地面废墟城镇 + B1 嵌套下水道 |
| **背景地形（`terrains/`）** | `mossdeep-rock`：全高度实心岩石（`clamp: [2047, 2047]`）配合 `stone` / `deepslate` 地层与 `adaptation.mode: bury` | `greyward-paving`：地表石板铺地（`level: 84`、`patch-size: 5` 拼花）配合 `bury` 与 `preserve-surface-margins: true` |
| **空间布局（`layout`）** | **5 层竖向探索**（`layout.floors` + `layout.descent`）：`canopy` → `cavern` 通过两条竖井接入同一 `hub` 枢纽；`forge` → `glacier` → `roots` 逐层通过 `shaft` 竖井下潜 | **地表街区 + 地下子地牢**（`layout.sub-dungeon`）：地面开启 `loops.maximum-length: 0` 与 `connect-all-adjacent: true` 打通相邻街道；地下通过 2 条汇流下水道分支衔接 |
| **主题风格（`themes/`）** | 5 套独立楼层主题，大量使用 `ROCK_SURFACE` 契约与 `wall-noise` / `surface-noise` 雕刻自然洞壁和钟乳石 | 1 套城邦主题，以 `clustered` 聚类砖石、木梁、围栏与屋顶天际线为主 |
| **房间构建** | 几何原语 + 附带 `.nbt` 细节结构 + `partLibraries` 部件组合 | 几何原语 + 3D 展示模型插槽（`models/` + `modelSockets`）+ `floorZones` 分区清怪进度（`clear-display`） |
| **目标玩法（`objectives/`）** | 多目标加权池（`objective-pool`）：涵盖共鸣、击杀、寻路（`trail`）、拾荒委托（`scavenger`）、宾果（`bingo`）与阶段修复 | 固定主线目标（`greyward_seals`），围绕城堡、钟楼、监狱、大教堂、竞技场等地标展开探索 |
| **机制与事件** | 7 种全局随机房间事件（`room_events/`）+ 多个 `special-rooms` 机关房 + `affixes` 词缀池 | 地标 `combat-barriers` 战斗屏障 + 钟楼三层分区推进（`clear-display`）+ 竞技场锁房波次（`special-rooms`） |
| **怪物与战利品** | 跨楼层自定义怪物 + 矿脉采集（`on-vein-harvest`）+ 击杀掉铜币（`events.on-mob-kill`） | 独立 `mob_qualities/` 品质缩放 + 3 档 `chest_tiers/`（探索 / 补给 / 金库）+ `loot_qualities/` 装备品质 |
| **撤离与 HUD** | `portal` 传送门撤离（5 个点位）+ 双 BossBar（含 `{dungeon_minimap}`）+ `on-room-enter` 进房提示 | `portal` 传送门撤离（5 个点位、`scope: party`）+ 双 BossBar（含 `{dungeon_minimap}`） |

---

## 推荐配置顺序

完善一个正式内容包时，建议按以下五个阶段逐步推进：

1. **搭骨架**：先阅读[地牢档案配置](../profiles/README.md)、[入场、背包与经济](../profiles/entry-and-economy.md)与[背景地形配置](../profiles/terrain.md)，确定地牢是地下实心挖空还是地表开放城镇。
2. **定拓扑**：前往[布局、规模与多层结构](../profiles/layout-and-floors.md)与[世界边界与缩圈](../profiles/world-border.md)，规划单层、多层竖井、嵌套子地牢或 Jigsaw 拼图结构。
3. **建房间与主题**：参考[房间模板概览](../rooms/README.md)（几何、连接器、POI、部件库、外部结构导入与 MCP 工具）、[主题调色板](../themes/README.md)和[3D 展示模型](../display-models.md)。
4. **填玩法**：依次补齐[地牢目标系统](../objectives/README.md)、[怪物与遭遇](../entities-and-encounters/README.md)、[战利品、宝箱与撤离](../loot-and-keys/README.md)以及[词缀系统](../affixes/README.md)。
5. **加机关与演出**：最后通过[房间绑定、事件与 HUD](../profiles/rooms-and-hud.md)、[随机事件与特殊房间](../room-events/README.md)和[Power 系统](../powers/README.md)打磨战斗屏障、锁房波次、BossBar 以及音效粒子效果。
