# ⚙️全局副本选项与外部联动

本页汇总地牢内容包作者在编写和部署副本时需要对接的**全局配置项**（`config.yml`）与**外部系统接入点**。通用插件安装与完整文件清单见[配置文件](../info/configuration-files.md)与[兼容性](../info/compatibility.md)。

---

## 1. `config.yml` 中的 `instances.*` 全局副本配置

`config.yml` 下的 `instances` 节控制副本实例的并发上限、世界建造速率、POI 标签、命令隔离，以及所有地牢档案共享的**虚空坠落**与**世界边界**默认值。

```yaml
instances:
  default-profile: mossdeep
  maximum-active: 2
  block-writes-per-tick: 1500
  poi-labels: true
  void-fall:
    enabled: true
    min-y: auto
    auto-offset: 8
    action: teleport_safe
    damage: 0.0
    lethal-damage: false
  world-border:
    enabled: true
    mode: auto
    padding: 16.0
    size: 256.0
    center: layout
    damage-amount: 0.2
    damage-buffer: 2.0
    warning-distance: 2
    warning-time: 5
    shrink:
      enabled: false
      trigger: last-seconds
      trigger-seconds: 120
      target-size: 32.0
      duration-seconds: 90
  blocked-commands:
    - clear
    - give
    - gamemode
    - enderchest
    - shop
    - trade
```

### 1.1 实例运行基础项

| 配置键 | 类型 | 默认值 | 有效范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `instances.default-profile` | 字符串 | `mossdeep` | 有效档案 ID | 玩家执行无参 `/dungeon start`（不指定档案名）时默认开启的地牢档案 ID。 |
| `instances.maximum-active` | 整数 | `2` | 重载校验 `>= 1`，运行时夹紧 `1 ~ 8` | 本节点允许同时运行的活跃副本上限（单机与跨服 Worker 节点均生效）。达到上限后新开本请求会被拒绝。 |
| `instances.block-writes-per-tick` | 整数 | `1500` | 重载校验 `>= 1`，运行时夹紧 `64 ~ 5000` | 每 tick 分配给所有正在建造中的副本世界的方块写入预算上限（多个并发建造的副本轮询共享该预算，并叠加每 tick `3 ms` 时间上限，避免卡顿）。 |
| `instances.poi-labels` | 布尔 | `true` | `true` / `false` | 副本内 POI 悬浮标签（`TextDisplay`，如宝箱、撤离点、事件控制点提示）的总开关。设为 `false` 时立即清除现有标签且不再生成。 |
| `instances.blocked-commands` | 字符串列表 | 见默认配置（23 项） | 命令标签（不含前导 `/`） | 玩家处于**副本隔离背包状态**或位于**插件管理的副本世界**内时禁止执行的命令列表。<br>• 写裸命令名（如 `give`）会同时拦截 `/give` 与带命名空间变体（如 `/minecraft:give`）。<br>• 写带命名空间的标签（如 `essentials:give`）则只拦截该精确命令。<br>• 被拦截时向玩家发送语言键 `run.command-restricted`。<br>• 拥有权限 `ultimatedungeon.command.bypass` 的玩家可绕过此限制。 |

### 1.2 全局默认与档案覆盖规则：`instances.void-fall.*` 与 `instances.world-border.*`

`instances.void-fall` 与 `instances.world-border` 会作为**全部地牢档案的全局默认值**加载。当某个地牢档案（`profiles/<档案ID>.yml`）在顶层声明 `void-fall:` 或 `world-border:` 时，采用**按字段局部覆盖（浅继承 + `shrink` 子节同样按字段继承）**：

* **未写出的字段**：自动继承 `config.yml` 中 `instances.void-fall.*` 或 `instances.world-border.*` 的当前值。
* **已写出的字段**：仅覆盖当前档案的对应参数，不影响其他档案。
* **严格字段校验**：`void-fall`、`world-border` 与 `world-border.shrink` 均启用白名单校验，拼错字段名或填写未知键会在启动或 `/dungeon reload` 时直接报错拒绝加载。

#### `instances.void-fall.*`（虚空坠落保护）

| 配置键 | 类型 | 默认值 | 有效范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | `true` / `false` | 是否启用虚空坠落检测。 |
| `min-y` | 整数或 `auto` | `auto` | 任意整数 / `auto` | 触发保护的 Y 坐标阈值。设为 `auto` 时取本局所有房间预留体积的最低 Y 减去 `auto-offset`。 |
| `auto-offset` | 整数 | `8` | `>= 0` | 仅 `min-y: auto` 时生效，向下延伸的安全缓冲格数。 |
| `action` | 字符串 | `teleport_safe` | `kill` / `teleport_safe` / `teleport_spawn` | 触发时的处置方式：直接击杀、传回最近安全点，或传回副本出生点。 |
| `damage` | 小数 | `0.0` | `>= 0.0` | 传送成功后额外扣除的生命值（点）。 |
| `lethal-damage` | 布尔 | `false` | `true` / `false` | `damage` 扣血是否允许致死；`false` 时至少保留极少生命值。 |

#### `instances.world-border.*`（副本世界边界与缩圈）

全局默认节下包含基础边界参数（`enabled`、`mode`、`padding`、`size`、`center`、`damage-amount`、`damage-buffer`、`warning-distance`、`warning-time`）与缩圈子节（`shrink.enabled`、`shrink.trigger`、`shrink.trigger-seconds`、`shrink.target-size`、`shrink.duration-seconds`）。每个字段的取值范围、计算公式与典型玩法示例请直接参阅[世界边界与缩圈](profiles/world-border.md)。

---

## 2. `schematic-import.*` 外部结构导入规则

当房间模板（`.droom.json`）通过 `voxelAsset` 导入原版 `.nbt` 或 Sponge `.schem` 建筑时（详见[外部结构导入与 Jigsaw 拼图池](rooms/structure-import-and-jigsaw.md)），服务端按方块 ID 清理危险方块，并用独立白名单控制恢复哪些装饰 NBT。

### 方块拦截与放行

| 配置键 | 默认值 | 作用 |
| :--- | :--- | :--- |
| `schematic-import.extra-blocked-blocks` | `[]` | 在内置清单之外再拦截这些方块。不能填 `air`、`cave_air` 或 `void_air`。 |
| `schematic-import.allowed-blocked-blocks` | `[]` | 从内置清单中放行指定方块。 |

例如，保留机关用 TNT，同时清理幽匿尖啸体：

```yaml
schematic-import:
  extra-blocked-blocks: [minecraft:sculk_shrieker]
  allowed-blocked-blocks: [minecraft:tnt]
```

只接受不带 `[属性]` 的原版方块 ID。可省略 `minecraft:`，大小写不敏感。两张清单若包含同一 ID，加载报错；未设置时自动继承当前版本的内置清单。编辑后执行 `/dungeon reload`，成功后新规则用于房间加载和 `/dungeon template validate|preview`；失败则保留旧规则。两张清单不改变下面的 NBT 白名单。

### 装饰 NBT 白名单

```yaml
schematic-import:
  entity-whitelist:
    - minecraft:painting
    - minecraft:item_frame
    - minecraft:glow_item_frame
    - minecraft:armor_stand
    - minecraft:block_display
    - minecraft:item_display
    - minecraft:text_display
  block-entity-whitelist:
    - minecraft:player_head
    - minecraft:banner
    - minecraft:sign
    - minecraft:hanging_sign
```

| 配置键 | 默认值 | 支持范围与匹配规则 | 未在白名单或不支持时的行为 |
| :--- | :--- | :--- | :--- |
| `schematic-import.entity-whitelist` | 上述 7 种装饰实体 | **仅允许内置安全实体集的子集**：`minecraft:painting`、`minecraft:item_frame`、`minecraft:glow_item_frame`、`minecraft:armor_stand`、`minecraft:block_display`、`minecraft:item_display`、`minecraft:text_display`。 | **静默跳过，不生成该实体**。即使把生物、TNT、矿车等其他实体写入白名单，也会因不在内置安全集内而被忽略。 |
| `schematic-import.block-entity-whitelist` | 上述 4 种家族 ID | 支持填写**家族 ID**（自动覆盖全部木种/颜色/墙面变体）或家族内的**具体方块 ID**：<br>• `minecraft:player_head`（含 `player_wall_head`）<br>• `minecraft:banner`（含所有 `*_banner`）<br>• `minecraft:sign`（含所有 `*_sign`）<br>• `minecraft:hanging_sign`（含所有 `*_hanging_sign`） | **静默跳过 NBT 装饰恢复**（原位置仍按普通方块状态放置，只是不恢复头颅皮肤、旗帜图案或告示牌文字）。已被 `markerBindings` / `poiRules` 接管的点位也会自动跳过装饰恢复。 |

{% hint style="info" %}
**导入装饰的安全清洗机制**：
* **实体**：仅保留白名单 NBT 字段（位置、朝向、展示内容、盔甲架姿势与装备等），`text_display` 文本会被扁平化为纯文本以拦截点击命令；生成后自动附加记分板标签 `ud_imported_decoration`，设为无敌、无重力、持久化；展示框设为固定且掉落率为 `0`；盔甲架锁定全部装备槽。
* **方块实体**：告示牌与悬挂式告示牌的正反面文本会被扁平化为纯文本，并强制标记 `is_waxed: 1`（防止玩家右键篡改）。
{% endhint %}

---

## 3. `hud.minimap.*` 副本二维小地图全字段参考

小地图支持三种显示预设（`preset`）：
* **`shader`**：Paper 26.3 + MC 26.3 客户端，屏幕右上角独立 2D 着色器小地图，不占用 BossBar（非 26.3 客户端或非 Paper 26.3 自动降级为 `unicode`）。
* **`resource_pack`**：Paper 1.20+，通过资源包位图字体嵌入 BossBar 标题的 2D 小地图（Spigot 自动降级为 `unicode`）。
* **`unicode`**：Paper / Spigot 通用，免资源包的纯文字单行罗盘或计分板字符网格。

部署步骤与图例说明见[副本二维小地图（HUD）](../features/minimap.md)，档案 BossBar 接入方式见[房间绑定、事件与 HUD](profiles/rooms-and-hud.md)。下表按**适用模式**逐项列出全部配置键：

### 3.1 模式、资源包与屏幕布局

| 配置键 | 类型 | 默认值 | 有效范围 | 适用模式 | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | `true` / `false` | 全部 | 小地图总开关。设为 `false` 时 `{dungeon_minimap}` 与着色器画面均不输出。 |
| `preset` | 字符串 | `shader`（缺节时回退 `unicode`） | `shader` / `resource_pack` / `unicode` | 全部 | 渲染模式预设。 |
| `unicode-full-mode` | 字符串 | `compass` | `compass` / `grid` | **仅 `unicode`** | 控制 `{dungeon_minimap}` 的输出形态：`compass` 为单行罗盘，`grid` 用 `row-separator` 拼接二维行。若配置了非空 `row-prefixes`，无论此处填什么都会按行拼接。`{dungeon_minimap_row_0..8}` 始终输出二维行。 |
| `auto-generate-pack` | 布尔 | `true` | `true` / `false` | `shader`、`resource_pack` | 启动/重载时自动在 `plugins/UltimateDungeon/resourcepack/` 生成对应预设的资源包 ZIP（`ultimatedungeon-shader-minimap-pack.zip` 或 `ultimatedungeon-minimap-pack.zip`）。 |
| `require-resource-pack` | 布尔 | `false`（缺键时 `resource_pack` 默认 `true`，`unicode` 默认 `false`） | `true` / `false` | `resource_pack`、`unicode` | 设为 `true` 时，仅在玩家客户端回报 `SUCCESSFULLY_LOADED` 资源包状态后才输出文本小地图。手动挂载资源包或代理提前下发时保持 `false`。`shader` 模式不读取此项（仅在旁观模式下隐藏）。 |
| `hidden-bar-color` | 字符串 | `green` | `pink` / `blue` / `red` / `green` / `yellow` / `purple` / `white` / `none` | **仅 `resource_pack`** | 生成资源包时将该颜色的 BossBar 底图与进度条设为全透明，便于小地图独占一条无血条底框的 BossBar。填 `none` 则保留所有颜色。修改后需重新执行 `/dungeon admin minimap-pack`。 |
| `position` | 字符串 | `top-right` | `top-right` / `top-left` / `top-center`（别名 `left`、`center`） | **仅 `resource_pack`** | 小地图在屏幕上方的对齐位置。`shader` 模式由着色器固定在屏幕右上角。 |
| `offset-x` | 整数 | `130` | `0 ~ 640`（GUI 像素） | **仅 `resource_pack`** | 当 `position` 为 `top-right` 或 `top-left` 时，小地图到屏幕中心的默认水平偏移。玩家可通过 `/dungeon minimap offset <0~640>` 单独覆盖并持久化。 |

### 3.2 采样范围、战争迷雾与图层开关

| 配置键 | 类型 | 默认值 | 有效范围 | 适用模式 | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `radius` | 整数 | 2D 模式 `7`；`unicode` 模式 `3` | 2D（`shader` / `resource_pack`）：夹紧 `5 ~ 8`（`11×11` ~ `17×17` 格）；`unicode`：夹紧 `2 ~ 4`（`5×5` ~ `9×9` 格） | 全部（范围按模式区分） | 雷达半径（微格数）。 |
| `cell-blocks` | 整数 | `config.yml` 为 `5`（缺键时 2D 默认 `5`，`unicode` 默认 `12`） | 2D 模式夹紧 `2 ~ 8`；`unicode` 模式夹紧 `4 ~ 32` | 全部（范围按模式区分） | 每个地图微格采样的世界方块边长。默认 `radius: 7` + `cell-blocks: 5` 约覆盖 `75×75` 格。 |
| `y-range` | 整数 | `18` | 夹紧 `6 ~ 64` | 全部 | 当房间未声明显式楼层（`layout.floors`）时，用于隔离上下层房间的垂直 Y 窗口（`±y-range` 格）。 |
| `fog-of-war` | 布尔 | `true` | `true` / `false` | 全部 | 是否启用探索战争迷雾（仅显示起点房、已踏入房间及其直接相邻未探索房间轮廓）。 |
| `overlays.teammates` | 布尔 | `true` | `true` / `false` | **全部** | 是否在地图上标记同层存活队友位置。 |
| `overlays.chests` | 布尔 | `true` | `true` / `false` | **仅 `shader`、`resource_pack`** | 是否绘制未开启/仍有剩余物品的宝箱图标。 |
| `overlays.events` | 布尔 | `true` | `true` / `false` | **仅 `shader`、`resource_pack`** | 是否在未完成的房间事件中心绘制事件图标。 |
| `overlays.mobs` | 布尔 | `false` | `true` / `false` | **仅 `shader`、`resource_pack`** | 是否在仍有存活遭遇怪物的房间中心绘制怪物图标（默认关闭以防遮挡）。 |
| `overlays.merchants` | 布尔 | `true` | `true` / `false` | **仅 `shader`、`resource_pack`** | 是否绘制地牢商人图标。 |
| `overlays.veins` | 布尔 | `true` | `true` / `false` | **仅 `shader`、`resource_pack`** | 是否绘制尚未采集的矿脉图标。 |
| `overlays.fog-marks` | 布尔 | `false` | `true` / `false` | **仅 `shader`、`resource_pack`** | 是否在未探索相邻房间中心额外叠加 `?` 标记。 |

{% hint style="info" %}
撤离点（含激活/未激活状态与视野外边缘指向信标）、首领房骷髅图标、护送目标、深度门锁、战斗屏障与楼梯上下行图标在 2D 模式下始终绘制，不受 `overlays.*` 开关隐藏。
{% endhint %}

### 3.3 字符样式、房间标签映射与文本信标

| 配置键 | 类型 | 默认值 | 适用模式 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `frame-prefix` | 字符串 | `''` | **仅 `unicode`** | 拼接在完整输出最前端的前缀字符。 |
| `frame-suffix` | 字符串 | `''` | **仅 `unicode`** | 拼接在完整输出最末尾的后缀字符。 |
| `row-separator` | 字符串 | `' &8| '` | **仅 `unicode`** | `unicode-full-mode: grid` 且 `row-prefixes` 为空时，用于连接各行的分隔符。 |
| `row-prefixes` | 字符串列表 | `[]` | **仅 `unicode`** | 为每一行指定独立前缀（例如配合自定义字体的位移符）；非空时优先按行拼接且不再插入 `row-separator`。 |
| `tiles` | 键值映射 | `void` / `fog` / `corridor` / `room` / `cleared` / `boss` / `geode` / `extract` / `extract-inactive` / `teammate` | **仅 `unicode`** | 定义各类格子的显示字符与颜色代码；也可新增自定义键供 `tag-tiles` 引用。 |
| `tag-tiles` | 有序映射 | `arena: boss`、`warden_sanctum: boss`、`geode: geode` | **全部** | 将房间模板标签按声明顺序映射到图块键（优先级高于普通/已清空房间）。<br>• 在 **`shader` / `resource_pack`** 模式下，映射值为 `boss` 时渲染深红首领房 + 骷髅图标，映射值为 `geode` 时渲染暖金特殊房。<br>• 在 **`unicode`** 模式下，可映射到 `tiles` 中的任意键。 |
| `player-arrows` | 字符串列表（必须恰好 8 项） | `['&f▲','&f◥','&f▶','&f◢','&f▼','&f◣','&f◀','&f◤']` | **仅 `unicode`** | 玩家 8 方向（N、NE、E、SE、S、SW、W、NW）朝向箭头；长度不为 8 时回退默认。2D 模式固定使用内置 16 方向箭头贴图。 |
| `extraction-beacon` | 字符串 | `' &b◎▶{dir}'` | **仅 `unicode`** | 主目标已达成且最近撤离点在视野外（或罗盘模式下不在当前格）时追加的方向提示；`{dir}` 替换为 8 方向缩写（`N`/`NE` 等）。留空可隐藏。 |
| `extraction-beacon-inactive` | 字符串 | `' &7◎▶{dir}'` | **仅 `unicode`** | 主目标尚未达成但撤离点已暴露且在视野外时的方向提示，支持 `{dir}`。 |

---

## 4. 文本、格式与第三方插件联动接入点（地牢作者速查表）

### 4.1 `{lang:<键>}` 多语言文本接入

通用多语言配置与玩家独立语言机制见[高级语言管理](../features/advanced-language-managment.md)。

* **映射规则**：在地牢配置中写入 `{lang:my.key}`，运行时会自动读取当前玩家语言文件（`languages/<locale>.yml`）下的 `override-lang.my.key`。
* **可用位置**：
  * 档案：`hud.*`、`room-names.*`、`district-names.*`、`layout.floors.<floor>.name`、`open-prices.*.placeholder`、`room-bindings.*.clear-display.*`
  * 目标与词缀：`objectives/*.yml` 中的 `name`、`start-message`、`messages.*`、`scavenger` 条目名；`affixes/*.yml` 中的 `name`
  * 怪物品质：`mob-qualities/*.yml` 中的 `name-prefix`（按服务器默认语言解析）
  * 房间事件与 Power：`room-events/*.yml` / `special-rooms/*.yml` 的 `task-title` 与 `room_message`、`send_message`、`boss_bar`、`room_damage` 等能力文案
  * 物品与菜单：`ItemFormat™` 中的显示名/Lore、菜单标题与按钮文案、动作消息
* **缺键回退顺序**：
  1. 查找玩家客户端语言文件（`per-player-language: true` 时）中的 `override-lang.<键>`；
  2. 查找插件内置同语言资源，再回退到服务器默认语言 / `en_US` 内置资源（找到内置键时会尝试自动补写回磁盘语言文件）；
  3. 若全部不存在：部分带回退参数的字段（如楼层名、POI 自定义标签）会回退为原始 ID/原文本；无回退参数时输出 `§cLanguage key not found: override-lang.<键>`。

### 4.2 地牢占位符与 PlaceholderAPI 接入

完整占位符清单见[内置占位符](../placeholders/built-in-placeholders.md)。

* **核心副本与小地图占位符**：
  * `{dungeon_minimap}`：写入档案 `events` 或 `powers` 的 `boss_bar` 标题（`title` / `corridor-title`）。`resource_pack` 模式输出 2D 位图字体（与普通标题同处一行时自动测量前导文本宽度并钉死在目标偏移）；`unicode` 模式按 `unicode-full-mode` 输出；`shader` 模式自动输出为空。
  * `{dungeon_minimap_row_0}` ~ `{dungeon_minimap_row_8}`：在 `unicode` 模式下输出纯文本 2D 网格行，适合侧边栏/计分板；在 `shader` 与 `resource_pack` 模式下输出为空。
  * 其余副本/房间/楼层占位符（`{dungeon_profile}`、`{dungeon_objective}`、`{dungeon_progress}`、`{dungeon_target}`、`{dungeon_time}`、`{dungeon_room}`、`{dungeon_room_task}`、`{dungeon_floor}`、`{dungeon_status}`、`{var:<变量>}` 等）可用于 `boss_bar`、房间事件文案、`send_message`、悬浮标签与 HUD 文本。
* **PlaceholderAPI（`%...%`）**：当服务端启用 PlaceholderAPI 时，菜单标题与按钮物品、条件 `type: placeholder`、动作文本、语言文本等支持玩家上下文的位置会自动解析 `%...%` 占位符；未安装 PlaceholderAPI 时原样保留字符串。

### 4.3 从菜单打开指定档案、目标、难度与规模

菜单完整语法见[菜单系统配置](../menus/menus.md)。地牢作者有两种方式在 `menus/*.yml` 中接入开本入口：

1. **专用开本按钮（推荐用于普通入口与指定任务）**：在按钮上配置 `start-dungeon`（必填档案 ID）、可选 `start-objective`（指定档案目标池中的某个任务 ID）与可选 `prices`（附加费用，自动与档案 `open-prices` 合并并在 Lore 末尾展示）。注意：`start-dungeon` **不可与 `actions` 共存**。
2. **自定义难度 / 规模 / 种子 / 主题入口**：当需要让玩家在菜单中直接选择特定**难度**或**规模**（`--size=<规模ID>`）时，改用按钮 `actions` 执行 `player_command` 调用开本命令：

```yaml
buttons:
  hard_large:
    display-item:
      material: NETHERITE_SWORD
      name: '&c困难 · 大型苔井矿谷'
    actions:
      close:
        type: close
      start:
        type: player_command
        command: 'dungeon start mossdeep 3 --size=large --objective=mossdeep_resonance'
```

> `/dungeon start [档案] [难度] [种子] [主题] [--size=<规模>] [--objective=<目标>]` 中，`种子` 与 `主题` 参数需要玩家拥有 `ultimatedungeon.template` 权限；仅指定 `档案`、`难度`、`--size=`、`--objective=` 只需基础权限 `ultimatedungeon.use`。

### 4.4 核心通用格式在地牢中的接入点

以下五种格式的详细语法请直接查阅 `format/` 目录原页，此处仅列出它们在**地牢配置中的调用位置、传入上下文与缺依赖表现**：

| 格式与语法参考 | 地牢配置调用位置 | 传入上下文 | 缺依赖 / 异常表现 |
| :--- | :--- | :--- | :--- |
| **[ItemFormat™](../format/itemformat-tm/README.md)** | 战利品表 `items.*`、钥匙与任务物品、地牢商人商品、开局/选物菜单占位图标、普通菜单 `display-item`、怪物装备 | 菜单/商人/选物传入当前 `Player`；战利品表加载与箱子静态构建传入 `null` 玩家（动态随机词条与品质在开箱/掉落时按玩家处理）。 | `hook-plugin` 对应插件未加载时，控制台输出错误并返回 `null`（物品无法构建）；`change-item` 在未安装 MythicChanger 时静默跳过。 |
| **[ItemBridge](../format/itembridge.md)** | 全局开关 `config.yml` 中 `hook-item-method: 'ITEMBRIDGE'`，接管全部 `ItemFormat™` 中的 `hook-plugin` / `hook-item` 构建与物品 ID 反解析。 | 与 `ItemFormat™` 相同（`Player` 可为 `null`）。 | 若 ItemBridge 未命中，会自动回退到插件内置的 `itemHooks` 钩子表；仍未命中则报错返回 `null`。 |
| **[动作格式（Action）](../format/action-format.md)** | 档案 `start-actions`、宝箱品质 `open-actions` 与 `bonus-proc.actions`、自定义怪物 `drop-actions`、房间 Power `room_actions`（附带 `{remaining_seconds}`）、条件 `meet-actions`/`not-meet-actions`、菜单 `open-actions`/`close-actions`/`actions`/`fail-actions` | 传入触发动作的 `Player`（支持 `{player}`、坐标及嵌套占位符）。 | `mythicmobs_spawn` 在未安装 MythicMobs 时抛错；其他命令类动作依赖目标插件自身命令是否注册。 |
| **[条件格式（Condition）](../format/condition-format.md)** | 档案 `entry.conditions`（入场校验）、`extraction.conditions`（撤离校验）、菜单 `conditions`、按钮 `display-conditions` 与 `conditions`、动作 `conditional` | 传入接受检查的 `Player`；全部具名条目按逻辑 AND 评估，失败时触发 `not-meet-actions`。 | 均为内置条件类型；`placeholder` 条件若未安装 PAPI，仅解析内置占位符且 `%...%` 保持原文参与比较。 |
| **[EconomyFormat™](../format/economyformat-tm.md)** | 档案 `open-prices`（开本收费）、菜单开本按钮 `prices`（附加收费，与 `open-prices` 同类累加） | 传入发起开本/支付的 `Player`（跨服与失败退款使用 `OfflinePlayer`）。 | **开本收费仅支持 `Vault`（默认币种）与原版 `exp`**。未安装 Vault 或未接入经济插件时，余额检查恒为不通过（无法扣费开本），按钮 Lore 显示 `menu-button.entry-unavailable` 或扣费失败。 |

### 4.5 第三方插件联动接入与缺依赖行为速查

更多兼容插件清单见[兼容性](../info/compatibility.md)。

| 第三方插件 | 地牢配置接入位置 | 缺依赖时的实际表现（报错 vs 静默降级） |
| :--- | :--- | :--- |
| **MythicMobs** | • `entities/*.yml` / 档案 `entities`：`entity-plugin: MythicMobs`<br>• 房间 Power `room_control`：`operation: MYTHIC_SKILL` / `MYTHIC_SIGNAL`<br>• 动作：`type: mythicmobs_spawn`<br>• 实体匹配规则 `mythicmobs` / `ItemFormat™` `hook-plugin: MythicMobs` | **显式报错**：内容加载校验或运行时调用会抛出异常（`Unavailable mob provider mythicmobs` / `Room Mythic control requires MythicMobs`），不会静默替换成原版怪。 |
| **EnchantedMobs** | • 自定义怪物 `power` / `power-level`<br>• 档案 `room-bindings.<房间>.enchanted-mobs` | **显式配置时报错；仅自动等级时静默跳过**：<br>• 只要在怪物或 `room-bindings` 中显式声明了 EnchantedMobs Power，内容加载校验阶段即抛出异常（`Configured Powers require EnchantedMobs on this server`）。<br>• 仅触发自动等级且未显式配置 Power 时，未安装插件则静默跳过。 |
| **MythicRewards** | • 自定义怪物 `mythicrewards` 奖励规则绑定 | **显式报错**：配置了奖励规则但服务端未启用 MythicRewards 时，抛出 `Configured reward rules require MythicRewards on this server`。 |
| **MythicChanger** | • `ItemFormat™` 中的 `change-item`<br>• 战利品动态规格 / 战利品品质中的 `change-item-pool`<br>• 物品匹配规则 `contains-apply` / `has-apply` 与 `match-item` 动作 | **静默降级**：未安装 MythicChanger 时跳过物品变换（保留原物品），不阻塞加载或开本。 |
| **EnchantmentReform** | • 战利品动态附魔配置中的 `enchants.rarity`（按附魔品质池抽取） | **显式报错**：加载战利品表时若发现配置了 `rarity` 且未启用 EnchantmentReform，直接抛出 `Configured loot enchantment rarity requires EnchantmentReform on this server`。 |
| **DisplayMotion + PacketEvents** | • 房间 `.droom.json` 的 `modelSockets` 与内容包 `models/` 资产<br>• 全局预算文件 `config.yml` 的 `display-models` 节（详见[3D 展示模型与动画](display-models.md)） | **静默降级**：仅在 Paper 且启用 DisplayMotion（需搭配 PacketEvents）时生效；在 Spigot 或未安装前置时自动跳过全部 3D 模型生成，地牢玩法不受影响。 |
| **Citizens** | • 房间 Power `room_objects` 中的 `kind: NPC` | **显式报错**：运行时尝试生成房间 NPC 若未启用 Citizens，抛出 `Room NPC requires Citizens`。 |
| **MythicTotem** | • 房间 Power `room_totem`（`on-flow-ready` 内联 2D/3D 配方或本地被动配方） | **显式报错**：未启用 MythicTotem 或找不到指定被动配方时，内容加载校验阶段报错。 |
| **CustomArcheology + PacketEvents** | • 房间 Power `room_archeology`（`on-flow-ready` 放置单次考古方块） | **显式报错**：在单服或副本服上，未安装带 `ArcheologyExcavateEvent` 的 CustomArcheology 构建或目标方块未禁用重生时，内容加载校验阶段报错。 |
| **FlipCard / SpinToWin** | • 档案 `loot.completion-ui` 与房间能力 `room_finish.reward-ui`（`flipcard:<ID>` / `spintowin:<ID>`） | **单服/入口服显式报错；领取时保留队列**：单服或入口服校验提供器与界面 ID，不存在则加载失败（副本服仅校验格式并通过共享目录保存奖励）；领奖时若无法打开界面，奖励保留在队列中待后续用 `/dungeon rewards` 打开。 |
| **Vault / PlayerPoints / CoinsEngine 等经济插件** | • 开本费用 `open-prices` / 按钮 `prices`（**仅支持 `Vault` 与原版 `exp`**）<br>• 通用经济钩子（支持 Vault、PlayerPoints、CoinsEngine、ExcellentEconomy、UltraEconomy、EcoBits、PEconomy、RedisEconomy、RoyaleEconomy、VotingPlugin） | **不报错加载，运行时余额/扣费返回 `0` 或 `false`**：配置了 Vault 收费但未装 Vault/经济后端时，扣费校验失败并拒绝开本；不会导致插件启动崩溃。 |
| **自定义物品插件**（ItemsAdder / Oraxen / Nexo / CraftEngine / MMOItems / EcoItems / EcoArmor / NeigeItems / ExecutableItems / eco / EnchantmentSlots） | • `ItemFormat™` 中的 `hook-plugin` + `hook-item`（或通过 `hook-item-method: ITEMBRIDGE` 统一代理） | **运行时报错提示**：对应物品插件未加载时，控制台记录钩子错误并返回 `null`，无法生成该自定义物品。 |
| **PlaceholderAPI** | • 任意文本字段中的 `%...%`、条件 `type: placeholder` | **静默降级**：未安装时跳过 PAPI 解析，`%...%` 保留原文。 |
