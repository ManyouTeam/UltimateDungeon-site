# 🏗️外部结构导入与 Jigsaw 拼图池

当你已经在游戏内用结构方块（`.nbt`）或 WorldEdit / Axiom（Sponge `.schem` v2/v3）建好了复杂房间，或者想直接把原版/第三方数据包的 Jigsaw 建筑群接入 UltimateDungeon 时，可以在 `.droom.json` 中使用 `voxelAsset`。

UD 会读取建筑方块、方块实体与装饰实体 NBT，并通过 `materialMap`、`blockReplacements`、`markerBindings`、`poiRules`、`jigsawPools` 将它们无缝融入 UD 的主题换肤、独立战利品、遭遇战斗、房间锁与目标系统。

---

## 1. `voxelAsset` 完整 12 字段参考

所有结构文件都放在内容包的 `rooms/` 目录（或其子目录）下，压缩文件大小上限 **`16 MiB`**，单轴上限 **`256`** 格，总格数上限 **`8,388,608` 格**。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `format` | 字符串 | 是 | 无 | `"structure-nbt"`（原版 `.nbt`）或 `"schem"`（Sponge `.schem` v2/v3） |
| `path` | 字符串 | 是 | 无 | 相对当前 `.droom.json` 所在目录的文件路径（后缀须与 `format` 匹配，不可跳出目录） |
| `offset` | `[X, Y, Z]` | 否 | `[0, 0, 0]` | 导入结构放置到房间局部坐标时的整体平移偏移（偏移后的非空气方块必须全部落在 `reservedVolumes` 内） |
| `sourceDataVersion` | 整数 | 否 | 不校验 | 锁定结构头部的 `DataVersion`（若不匹配则拒绝加载） |
| `materialMap` | 字符串映射 | 否 | `{}` | 将源结构里的占位方块（支持 `minecraft:id` 或精确方块状态 `minecraft:id[...]`）映射为主题 `@槽位`（或 `@air`）。**所有映射键必须在源结构中实际出现**，且几何家族/站立属性/连接组与目标槽位契约兼容 |
| `blockReplacements` | 字符串映射 | 否 | `{}` | 在 `materialMap` 之前执行的固定原生方块替换表（目标必须是 `minecraft:...`）。**所有键必须在源结构调色板中存在** |
| `markerBindings` | 对象映射 | 否 | `{}` | 将结构中的 Data Marker（按 `marker名` 或精确坐标 `marker名@x,y,z`）转换为房间 POI；支持 `standOffset` 相对偏移，不可手动写 `position`；未填写 `id` 时默认生成 `nbt_<x>_<y>_<z>`。**所有声明的键必须至少匹配一次** |
| `poiRules` | 对象数组 | 否 | `[]` | 最多 `64` 条有序规则，按方块类型与 NBT 自动接管箱子、木桶、刷怪笼并生成 `loot` / `mob` POI，见第 2 节 |
| `jigsawPools` | 对象或字符串 | 否 | 无 | 接入原版数据包 `{ "dataRoot": "...", "roomIds": {...} }` 或独立 `.jigsaw.json` 拼图库文件，见第 3 节 |
| `jigsawSockets` | 对象映射 | 否 | `{}` | 按拼图 `name` 或 `name@x,y,z` 覆盖 Jigsaw 连接器的尺寸、偏移、封口、通行方式与标签，见第 3 节 |
| `blockGeometry` | 字符串 | 否 | 无 | 仅对当前房间生效的相对 `*.block-geometry.json` 文件路径（优先级高于内容包根目录的 `block-geometry.json`），见第 5 节 |
| `discardUnsupportedData` | 布尔 | 否 | `false` | 遇到未绑定的 `structure_block` / `jigsaw`、未知模组标记或格式转换损耗（`losses`）时是否允许丢弃继续加载；默认 `false` 会直接报错提醒 |

### 默认清理的方块

外部结构导入默认清理以下 9 种方块：

* `minecraft:spawner`、`minecraft:trial_spawner`
* `minecraft:command_block`、`minecraft:repeating_command_block`、`minecraft:chain_command_block`
* `minecraft:tnt`
* `minecraft:jigsaw`、`minecraft:structure_block`、`minecraft:structure_void`

生效清单中的普通方块在导入时会变成 `minecraft:air`，即使它们有 `materialMap` 映射也不会放置。`poiRules`、`markerBindings` 和 `jigsawPools` 仍优先接管标记；已接管的原始标记不会留在结构里。`poiRules.replaceBlock` 和拼图处理器输出若在同一份生效清单中，模板校验会报错。

用 [`schematic-import` 全局选项](../global-options.md#2-schematic-import-外部结构导入规则)追加拦截或放行个别默认项。例如，机关可放行 TNT，但通常应保留对拼图块、结构方块及结构空位等施工标记的清理。放行只影响方块状态，不恢复额外的实体或方块实体 NBT；未绑定标记的 NBT 仍受 `discardUnsupportedData` 控制。离线房间工具继续使用内置清单。

### 装饰实体与方块实体白名单

服务器通过 `config.yml` 中的 `schematic-import.entity-whitelist` 与 `block-entity-whitelist` 控制恢复哪些装饰（例如画、盔甲架、展示框、告示牌）。告示牌保留文字但自动移除点击交互命令；装饰实体受防破坏与装备槽保护，并在副本结束时随临时世界一同销毁。

---

## 2. 用 `poiRules` 自动接管宝箱与刷怪笼

`poiRules` 按数组顺序匹配结构中的所有方块，**第一条匹配的规则生效**；手动写在 `pois` 里的点以及 `markerBindings` 优先级高于 `poiRules`。

### 规则结构与约束（最多 64 条）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `match.blocks` | 字符串数组 | 是 | 无 | 至少 1 个原生方块 ID（不含方块状态属性，如 `"minecraft:chest"`） |
| `match.hasNbt` | 字符串数组 | 否 | `[]` | 要求该位置方块实体 NBT 必须存在的所有点分路径（如 `"LootTable"`、`"SpawnData.entity.id"`） |
| `replaceBlock` | 字符串 | 否 | `"minecraft:air"` | 接管后写入原坐标的原生安全方块。**当 `poi.blockSlot` 非空时，`replaceBlock` 只能为空气（省略即可），否则报错** |
| `poi.idPrefix` | 字符串 | 是 | 无 | POI ID 前缀（匹配 `[a-z0-9_:-]{1,64}`），最终生成 ID 为 `<idPrefix>_<x>_<y>_<z>`（坐标取自源结构，房间旋转后 ID 保持不变） |
| `poi.type` | 字符串 | 是 | 无 | 仅支持 `"loot"` 或 `"mob"` |
| `poi.blockSlot` | 字符串 | `loot` 必填 | `null` | 放置在该点的 `@槽位`（`loot` 必须指定 `CHEST` 家族槽位；填了 `state` 也必须指定 `blockSlot`） |
| `poi.state` | 键值映射 | 否 | `{}` | 附加给 `blockSlot` 的方块状态属性 |
| `poi.facing` | 字符串 | 否 | `null` | 显式指定朝向（优先级高于 `inheritFacing`） |
| `poi.inheritFacing` | 布尔 | 否 | 同 `standByFacing` | 是否继承源方块的 `facing` 属性（当 `blockSlot` 非空且得到水平朝向时，会自动补入 `facing` 状态） |
| `poi.standByFacing` | 布尔 | 否 | `false` | 设为 `true` 时将交互站位设在朝向前方 1 格；**要求必须解析出水平朝向**（朝上的木桶需改设水平 `facing` 或用 `standOffset`），且与 `standOffset` 互斥 |
| `poi.standOffset` | `[dx, dy, dz]` | 否 | `null` | 交互站位相对偏移，与 `standByFacing` 二选一 |
| `poi.profile` | 字符串 | 否 | `null` | 预设 UD 战利品表或遭遇 ID，**支持 `{nbt.<路径>}` 占位符** |
| `poi.tags` | 字符串数组 | 否 | `[]` | 附加标签列表，**支持 `{nbt.<路径>}` 占位符** |

{% hint style="info" %}
**`{nbt.<路径>}` 占位符规则**：在 `poi.tags` 和 `poi.profile` 中均可用 `{nbt.LootTable}`、`{nbt.SpawnData.entity.id}` 等写法提取源方块实体的字符串或数字 NBT。如果该路径在匹配到的方块上不存在或为空白字符串，加载会直接报错——因此使用占位符时，务必把对应路径同时写进 `match.hasNbt`。
{% endhint %}

### 示例：`poiRules` 接管原版宝箱与刷怪笼

```json
"voxelAsset": {
  "format": "structure-nbt",
  "path": "wda/keep/hall.nbt",
  "poiRules": [
    {
      "match": {
        "blocks": ["minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest"],
        "hasNbt": ["LootTable"]
      },
      "poi": {
        "idPrefix": "hall_loot",
        "type": "loot",
        "blockSlot": "@container",
        "profile": "keep_treasure",
        "standByFacing": true,
        "tags": ["{nbt.LootTable}"]
      }
    },
    {
      "match": {
        "blocks": ["minecraft:spawner"],
        "hasNbt": ["SpawnData.entity.id"]
      },
      "replaceBlock": "minecraft:air",
      "poi": {
        "idPrefix": "hall_mob",
        "type": "mob",
        "profile": "keep_guard",
        "tags": ["{nbt.SpawnData.entity.id}"]
      }
    }
  ]
}
```

{% hint style="tip" %}
如果想沿用原版战利品表掉落并同时保留 UD 的独立开箱机制，只需在对应的 UD 战利品表（如 `keep_treasure`）中配置 `vanilla-loot.tables` 即可；使用 `SpawnData.id` 字段的刷怪笼可再加一条规则匹配该路径。
{% endhint %}

---

## 3. 拼图池（`jigsawPools`）与接口覆盖（`jigsawSockets`）

UD 支持两种 `jigsawPools` 配置格式，可直接将原版数据包中的 Jigsaw 结构群拼成副本：

### 格式 A：原版数据包对象（推荐）

将数据包的 `data` 目录复制到 `rooms/` 下的子目录（如 `rooms/wda/data`），在 `voxelAsset.jigsawPools` 中传入对象：

```json
"jigsawPools": {
  "dataRoot": "wda/data",
  "roomIds": {
    "wda:keep/hall": "keep_hall",
    "wda:keep/stair": "keep_stair",
    "wda:keep/terminator": "keep_terminator"
  }
}
```

UD 会顺着结构中所有 `minecraft:jigsaw` 方块的 `pool` 与各级 `fallback`，自动读取 `data/<命名空间>/worldgen/template_pool/<路径>.json` 以及其中引用的 `worldgen/processor_list/<路径>.json`。

### 格式 B：独立 `.jigsaw.json` 拼图库格式

也可在 `voxelAsset.jigsawPools` 传入相对 `.jigsaw.json` 路径（如 `"keep/pools.jigsaw.json"`），文件格式为：

```json
{
  "formatVersion": 1,
  "roomIds": {
    "demo:hall": "demo_hall"
  },
  "pools": [
    {
      "name": "demo:corridors",
      "fallback": "minecraft:empty",
      "elements": [
        {
          "weight": 10,
          "element": {
            "element_type": "minecraft:single_pool_element",
            "location": "demo:hall",
            "projection": "rigid",
            "processors": "minecraft:empty"
          }
        }
      ]
    }
  ]
}
```

### 拼图池支持范围与硬性限制

| 项目 | 限制与支持范围 |
| :--- | :--- |
| 文件体积 | 单个 `.jigsaw.json` 或数据包内单个 `template_pool` / `processor_list` JSON 文件 `<= 256 KiB`（`262,144` 字节） |
| 数量上限 | 最多 **`128`** 个拼图池、每池最多 **`128`** 个元素、`roomIds` 最多 **`512`** 条映射 |
| `fallback` 链 | 最多 **`8`** 层深度，不允许循环引用 |
| 元素权重 | `weight` 为 `1 ~ 10000` 的整数 |
| 支持的 `element_type` | `minecraft:single_pool_element`、`minecraft:legacy_single_pool_element`、`minecraft:empty_pool_element`（其他类型加载时报错） |
| 支持的 `projection` | `rigid`、`terrain_matching`（`terrain_matching` 仅用于无 POI 末端碎片，逐列贴地） |

### `jigsawSockets` 完整 7 字段参考

结构中的每个 `minecraft:jigsaw` 方块都会自动生成一个 ID 为 `jigsaw_<x>_<y>_<z>` 的连接器。你可以在 `voxelAsset.jigsawSockets` 中按拼图的 `name` 或精确坐标 `name@x,y,z` 覆盖以下 **7 个字段**：

| 字段 | 类型 | 默认值（原版数据包 / 独立 `.jigsaw.json`） | 说明 |
| :--- | :--- | :--- | :--- |
| `width` | 整数 | `1` / `3` | 门洞宽度（`1 ~ 256`） |
| `height` | 整数 | 水平 `2`、垂直 `1` / `3` | 门洞高度（水平 `2 ~ 256`，垂直 `1 ~ 256`） |
| `sealSlot` | 字符串 | `"@wall_primary"` | 未接通时封堵门洞的 `@槽位` |
| `apertureOffset` | `[dx, dy, dz]` | `[0, 0, 0]` | 当拼图方块不在实际门洞位置（例如埋在地板或门框里）时，用此偏移把门洞移到实际通行位置；`name@x,y,z` 仍按原拼图块坐标写 |
| `insideStandOffset` | `[dx, dy, dz]` | 沿 `facing` 反方向 1 格 | 门洞内侧站立点相对偏移（以应用 `apertureOffset` 后的锚点为基准） |
| `traversal` | 字符串 | 水平 `"walk"` / 垂直 `"ladder"` | 通行方式（`"walk"`、`"stairs"`、`"ladder"`、`"lift"`） |
| `tag` | 字符串 | `"<traversal>_<width>x<height>"` | 接口匹配标签（两端必须一致） |

{% hint style="tip" %}
多个拼图方块通过 `apertureOffset` 指向同一门洞时，UD 会按种子顺序尝试并最多接通其中一个，未选中的接口不会把已接通的门洞堵死。
{% endhint %}

### 副本档案接入示例（`jigsaw_stitch`）

在副本档案 `.yml` 中启用 `topology: jigsaw_stitch` 并配置深度与背景地形（完整参数见[布局、楼层与拓扑](../profiles/layout-and-floors.md)与[背景地形生成](../profiles/terrain.md)）：

```yaml
layout:
  topology: jigsaw_stitch
  room-count: 24
  start-y: 80
  size: 6
  max_distance_from_center: 160
terrain:
  type: procedural
  level: 79
  adaptation:
    mode: beard_thin
```

---

## 4. 结构处理器支持范围（`StructureProcessorList`）

使用原版数据包 `jigsawPools.dataRoot` 时，UD 支持内联或具名 `processor_list`（单个列表最多 **`64`** 个处理器；每个 `minecraft:rule` 最多 **`128`** 条规则）：

下面的列表项会在每个子结构中最多把两处木板替换成战利品箱：

```json
{
  "processor_type": "minecraft:capped",
  "limit": 2,
  "delegate": {
    "processor_type": "minecraft:rule",
    "rules": [{
      "input_predicate": {"predicate_type": "minecraft:tag_match", "tag": "#minecraft:planks"},
      "location_predicate": {"predicate_type": "minecraft:always_true"},
      "output_state": {"Name": "minecraft:chest"},
      "block_entity_modifier": {"type": "minecraft:append_loot", "loot_table": "minecraft:chests/simple_dungeon"}
    }]
  }
}
```

| 处理器 | 用法 |
| --- | --- |
| `minecraft:capped` | 在普通处理完成后运行 `delegate`，每块结构最多应用 `limit` 次有效修改。可用非负整数或 `minecraft:uniform` 等原版整数提供器。 |
| `minecraft:protected_blocks` | 跳过覆盖 `value` 所匹配地形的写入。可填方块 ID、ID 列表或标签。 |
| `minecraft:gravity` | 放置高度为高度图的首个空闲 Y 加上源方块 Y 和 `offset`（默认 `0`）。`heightmap` 默认为 `WORLD_SURFACE_WG`。需要可离线采样的非虚空地形，并留足垂直预留空间。 |
| `minecraft:block_age`、`minecraft:blackstone_replace` | 按 `mossiness` 风化石材及其变体，或将兼容方块换成黑石系列。 |
| `minecraft:lava_submerged_block` | 当目标处采样到熔岩，而待放置方块在 UD 离线几何中不是完整碰撞方块时，保留熔岩。 |
| `minecraft:jigsaw_replacement` | 使用未绑定拼图标记的 `final_state`；`structure_void` 表示不写入。已绑定为 UD 连接器或 POI 的标记优先处理。 |
| `minecraft:nop`、`minecraft:block_ignore`、`minecraft:block_rot`、`minecraft:rule` | 继续支持原有的忽略、随机移除和条件替换。 |

- **方块标签：** `input_predicate` 和 `location_predicate` 都支持 `minecraft:tag_match`，`tag` 可写 `#minecraft:planks` 或 `minecraft:planks`。插件内置 Minecraft 26.3 的方块标签，并读取数据包的 `data/<命名空间>/tags/block/<路径>.json`。支持嵌套引用和 `replace: true`；修改被引用的本地标签会刷新内容版本。
- **战利品：** `append_loot` 为输出方块（如箱子、可疑沙砾）设置服务端已注册的战利品表与确定性种子。`passthrough` 和 `clear` 控制导入数据的保留；`append_static` 仅接受 `LootTable` 和可选的 `LootTableSeed`。原始方块实体 NBT 仍按原规则过滤，输出仍受结构导入拦截清单约束。
- **其他谓词：** 方块匹配支持 `always_true`、`block_match`、`random_block_match`、`blockstate_match`、`random_blockstate_match`。位置匹配另支持 `linear_pos` 和 `axis_aligned_linear_pos`（`min_chance`、`max_chance`、`min_dist`、`max_dist`、`axis`）。

---

## 5. 补充离线方块几何（`block-geometry.json`）

UD 的离线几何校验器与主题校验器不依赖服务端运行环境，而是通过内置的 `block-geometry-defaults.json` 查询每个 `minecraft:` 方块的形状、站立支撑、发光度与连接组。

如果你在房间固定方块、主题调色板或外部 `.nbt`/`.schem` 中使用了较新版本（例如 Minecraft 1.21）或内置表尚未收录的原版方块（如 `minecraft:tuff_bricks`、`minecraft:cherry_leaves`、`minecraft:hay_block`、`minecraft:shroomlight`），加载或 `/dungeon template validate` 时会报错：

```text
Missing offline block geometry for minecraft:tuff_bricks; define it in block-geometry.json
```

### 放置位置与优先级
1. **内容包全局（推荐）**：在内容包根目录（与 `pack.yml` 同级，或 `general_configs/` 下）创建 `block-geometry.json`，整包所有房间自动共享。
2. **单资产覆盖**：在 `voxelAsset.blockGeometry` 中指定相对 `*.block-geometry.json` 文件，仅对该房间生效并覆盖包根目录同名条目。

### 文件限制与字段规范
* 单个文件最大 **`128 KiB`（`131,072` 字节）**，最多 **`512`** 条方块定义。
* 插件内置的 `block-geometry-defaults.json` 采用 `presets`（具名几何预设）+ `rules`（`blocks` 或正则 `pattern` + `shape` + 可选方块状态条件 `when`）的规则表结构；内容包或单资产覆盖文件（`block-geometry.json` / `*.block-geometry.json`）则直接以**不带状态属性的原版方块 ID**（如 `"minecraft:tuff_bricks"`）为顶层键，映射到以下 7 个几何字段：

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `family` | 字符串 | 是 | 无 | 支持全部 12 种 `slotContracts` 家族，**额外增加 `"FENCE_GATE"` 与 `"OTHER"`**（草、花、树叶、漏斗、紫水晶芽等非完整装饰块用 `"OTHER"`） |
| `supportsStanding` | 布尔 | 否 | `FULL_CUBE` 为 `true`，其余 `false` | 玩家/怪物能否安全站在该方块顶面 |
| `lightEmission` | 整数 | 否 | `0` | 发光等级 `0 ~ 15`（用于 `@light` 槽位 `minEmission` 校验） |
| `sturdyFaces` | 字符串数组 | 否 | `FULL_CUBE` 为全部 6 面，其余空 | 6 个方向的子集：`NORTH`、`SOUTH`、`EAST`、`WEST`、`UP`、`DOWN`（区分大小写不敏感，可写小写） |
| `wallArmCover` | 字符串数组 | 否 | `FULL_CUBE` 为全部 4 水平向，其余空 | 仅限 4 个水平方向：`NORTH`、`SOUTH`、`EAST`、`WEST`（控制相邻墙体/栅栏侧臂是否自动连接） |
| `wallPostCover` | 布尔 | 否 | `FULL_CUBE` 为 `true`，其余 `false` | 位于墙体上方时是否遮盖墙柱中心 |
| `connectionGroup` | 字符串 | 否 | `null` | 连接组名称（非空字符串，如 `"wooden_fence"`） |

### 示例（摘自默认内容包 `greyward` 与 `mossdeep`）

```json
{
  "minecraft:tuff_bricks": { "family": "FULL_CUBE" },
  "minecraft:hay_block": { "family": "FULL_CUBE" },
  "minecraft:shroomlight": { "family": "FULL_CUBE", "lightEmission": 15 },
  "minecraft:cherry_leaves": { "family": "OTHER" },
  "minecraft:medium_amethyst_bud": { "family": "OTHER" },
  "minecraft:redstone_wall_torch": { "family": "OTHER", "lightEmission": 7 }
}
```

修改 `block-geometry.json` 后执行 `/dungeon reload` 并新开副本即可生效。
