# 🧭副本二维小地图（HUD）

## 这是什么？有什么用？

地牢房间错综复杂、分支众多，新手很容易在里面迷路。UltimateDungeon 内置了**实时二维小地图雷达系统**，能够根据当前地牢的真实结构，以 10 Hz（每 0.1 秒）的频率平滑更新玩家周围的地图画面。

小地图不仅会画出房间轮廓、走廊、水道和墙壁，还会实时标注：
* 探索战争迷雾（已探索 / 已清空 / 未探索相邻房间）
* 宝箱、矿脉、商人、房间事件、战斗屏障与深度门锁
* 首领房、楼梯上下行、护送目标、队友位置
* 撤离点状态，以及撤离点在视野外时的**边缘指向信标**
* 玩家自己面向的 8 方向实时箭头
* 多层地牢自动按楼层隔离显示，不会把上下两层房间叠成一团

---

## 三种显示模式对比（该选哪一种？）

插件在 `config.yml` 的 `hud.minimap.preset` 中提供了 3 种渲染模式，服主只需按自己的服务端版本和需求选一种即可：

| 模式 (`preset`) | 适用服务端与客户端 | 画面效果 | 是否需要资源包 | 占用 BossBar 吗？ |
| :--- | :--- | :--- | :--- | :--- |
| **`shader`（默认推荐）** | **Paper + 同协议客户端**；内置资源包适配 26.3 和 26.4 | 屏幕**右上角独立 2D 高清像素小地图**，边长自动适配窗口短边的 30%，丝滑无抖动 | 需要（插件自动生成 ZIP） | **完全不占用** BossBar / ActionBar / 手持栏 |
| **`resource_pack`** | **Paper**（支持 1.20+ ~ 26.3，无需着色器） | 嵌入在 BossBar 标题里的 **2D 位图字体小地图**，支持 1 像素级平滑滚动和玩家自定义偏移 | 需要（插件自动生成 ZIP） | 占用或复用 1 条 BossBar（可与目标文字共用一行） |
| **`unicode`** | **Paper 与 Spigot 通用** | 纯文字单行罗盘 `[▲ N] N:■ E:▪ S:· W:? ◎▶NE`，或计分板多行字符网格 | **不需要** | 复用 1 条 BossBar，或放到侧边栏计分板 |

{% hint style="info" %}
**自动兼容降级机制**：
* Paper 服务端与客户端协议不一致，或着色器发包不可用时，会降级为 `unicode`。从 26.3 升到 26.4 后请换用新生成的资源包，旧 ZIP 不含 26.4 的文字着色器和后处理覆盖层。
* 如果服务端是 **Spigot**，无论填 `shader` 还是 `resource_pack`，都会自动降级为 `unicode` 模式。
{% endhint %}

---

## 新手快速配置指南（按模式分步操作）

### 方案 A：着色器小地图（`shader`）

1. 打开 `plugins/UltimateDungeon/config.yml`，确认以下几项（新版默认已开启）：
   ```yaml
   hud:
     minimap:
       enabled: true
       preset: shader
       auto-generate-pack: true
   ```
2. 启动或重载服务器（也可随时执行管理员命令 `/dungeon admin minimap-pack` 强制重新生成）。
3. 在服务端目录找到自动生成的资源包：
   `plugins/UltimateDungeon/resourcepack/ultimatedungeon-shader-minimap-pack.zip`
4. **分发或启用资源包**：
   * **普通服务器 / 单机测试**：将该 ZIP 通过 `server.properties` 的 `resource-pack` 下发给玩家，或者让玩家放入本地客户端 `resourcepacks/` 文件夹并在游戏内“资源包”菜单手动启用。
   * **与其他修改着色器的插件/资源包共存**：着色器小地图会修改原版 `assets/minecraft/shaders/core/text.vsh` 与 `text.fsh`。若服务器同时使用了其他同样修改这两个文件的插件或资源包（如 CraftEngine、自定义字体/UI 着色器包等），直接同时挂载会导致互相覆盖，可按以下两种方式解决：
     * **方式一：手动合并着色器（保留 `shader` 高清小地图）**
       1. 解压 `plugins/UltimateDungeon/resourcepack/ultimatedungeon-shader-minimap-pack.zip`，将 `assets/ultimatedungeon/` 复制到另一方的资源包。26.4 下，用 `shader_26_4/assets/ultimatedungeon/post_effect/minimap.json` 替换基础版后处理文件；在实际加载的文字着色器里，用 `#ifdef AFFECTED_BY_FOG_AND_LIGHT` 同时包住下面示例中的 `#include` 和小地图调用。
       2. 打开对方资源包内实际生效的 `assets/minecraft/shaders/core/text.vsh`，在 `void main()` 之前添加头文件引入，并在 `void main()` 开头加入小地图入口拦截：
          ```glsl
          #include <ultimatedungeon:minimap_vertex.glsl>

          void main() {
          #if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
              if (udMinimapVertex()) {
                  return;
              }
          #endif
              // ...保留原有顶点着色器代码...
          }
          ```
       3. 打开对方资源包内实际生效的 `assets/minecraft/shaders/core/text.fsh`，以同样方式加入片段着色器入口拦截：
          ```glsl
          #include <ultimatedungeon:minimap_fragment.glsl>

          void main() {
          #if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
              if (udMinimapFragment()) {
                  return;
              }
          #endif
              // ...保留原有片段着色器代码...
          }
          ```
       4. 确认对方着色器未占用 `layout(location = 5)` 等相同插值变量后，重新打包并由服务器统一下发合并后的资源包即可（每次对方插件重新生成资源包后需重新合入上述片段）。
     * **方式二：改用免着色器模式（零冲突）**
       若不想维护着色器合并，可将 `hud.minimap.preset` 设为 `resource_pack`（仅使用字体贴图，不修改任何原版 `.vsh` / `.fsh` 着色器）或 `unicode`。
5. 进入副本即可在右上角看到小地图！无需改动任何 BossBar 配置（`{dungeon_minimap}` 在着色器模式下会自动输出为空）。

{% hint style="warning" %}
从旧的 `resource_pack` 模式切换到 `shader` 模式时，请停止向玩家下发旧的 `ultimatedungeon-minimap-pack.zip`，否则旧包里的透明 BossBar 贴图仍可能让对应颜色的 BossBar 进度条不可见。
{% endhint %}

---

### 方案 B：BossBar 资源包小地图（`resource_pack`，不使用着色器）

1. 打开 `plugins/UltimateDungeon/config.yml`，修改为：
   ```yaml
   hud:
     minimap:
       enabled: true
       preset: resource_pack
       auto-generate-pack: true
       hidden-bar-color: green
       require-resource-pack: false
       position: top-right
       offset-x: 130
   ```
2. 重启服务器或执行 `/dungeon admin minimap-pack`，生成：
   `plugins/UltimateDungeon/resourcepack/ultimatedungeon-minimap-pack.zip`
3. 通过服务器/代理下发该资源包，或把 ZIP 里的 `assets/ultimatedungeon/`（以及需要透明进度条时的 `assets/minecraft/textures/gui/sprites/boss_bar/`）合并进你现有的服务器资源包。
4. 在地牢档案的 BossBar 标题中加入 `{dungeon_minimap}` 占位符（内置的 `mossdeep.yml` 和 `greyward.yml` 已经默认写好了 `{lang:hud.bossbar}{dungeon_minimap}`）。
   * **共用一行模式（默认）**：直接把 `{dungeon_minimap}` 拼在主目标 BossBar 标题末尾，插件会自动测量文字宽度，把小地图钉在屏幕右/左上方固定偏移位置，不会随着标题文字变长而左右乱晃。
   * **独占一行隐藏进度条模式**：如果想让小地图单独占一条没有血条底框的 BossBar，可以新建一条颜色为 `GREEN`（对应 `hidden-bar-color: green`）、标题仅写 `{dungeon_minimap}` 的 BossBar。注意：该颜色的所有 BossBar（包括其他插件的）都会变成透明进度条；若不想隐藏任何颜色，把 `hidden-bar-color` 设为 `none` 后重新执行 `/dungeon admin minimap-pack`。
5. **玩家微调位置**：因为服务端无法获取每位玩家的显示器分辨率和 GUI 缩放，玩家可以在游戏内随时用以下命令微调小地图的水平位置（自动保存，重进服务器不丢失）：
   * `/dungeon minimap offset`：查看当前偏移值与服务器默认值
   * `/dungeon minimap offset <0~640>`：设置地图左边缘到屏幕中心的像素偏移（`top-right` 模式下调大往右移）
   * `/dungeon minimap offset reset`：恢复服务器默认偏移

---

### 方案 C：纯文字模式（`unicode`，Spigot 或免资源包）

无需分发任何资源包，在 `config.yml` 中设置 `preset: unicode` 即可：

* `unicode-full-mode: compass`（默认）：在 BossBar 里显示紧凑的单行罗盘，例如 `[▲ N] N:■ E:▪ S:· W:? ◎▶NE`（依次表示你的朝向、东南西北四个方向的地形、以及撤离点方位）。
* `unicode-full-mode: grid`：把二维字符网格用 `row-separator` 拼成一行。
* **计分板/侧边栏专用占位符**：不管 `unicode-full-mode` 怎么设，`{dungeon_minimap_row_0}` 到 `{dungeon_minimap_row_8}` 都会输出独立的 2D 字符网格行，非常适合接入 TAB / AnimatedScoreboard 等侧边栏插件。

---

## 小地图图例说明（看懂地图上的每一种颜色和图标）

### 地形色块（2D 模式）

| 地形元素 | 视觉颜色与样式 | 含义 |
| :--- | :--- | :--- |
| **已探索房间** | 暖灰实心块 + 亮白边框 | 玩家已经踏入过、尚未完全清空的普通房间 |
| **已清空房间** | 深灰实心块 + 暗灰边框 | 房间内遭遇已清空 |
| **未探索相邻房间** | 半透明浅底 + 虚线边框 | 开启战争迷雾（`fog-of-war: true`）时，与已探索房间直接相连但尚未踏入的房间；更远的房间完全隐藏 |
| **普通走廊** | 较窄的灰褐色条带 | 连接房间的走廊（两端任意一间房探索后显现） |
| **水道走廊** | 蓝青色条带 | 含水道的走廊（如灰垣旧城下水道） |
| **首领房** | 深红底 + 亮红边框 | 带有 `tag-tiles` 映射到 `boss` 的标签（默认 `arena`、`warden_sanctum`）的房间 |
| **特殊 / 事件房** | 暖金底 + 金色边框 | 带有 `geode` 标签或分配了随机房间事件的房间 |
| **可撤离房间** | 青绿底 + 亮青边框 | 主目标达成（可通关撤离）且撤离点未耗尽时高亮显示 |

### 地图图标与标记

| 图标样式 | 含义 | 对应开关（`overlays.*`） |
| :--- | :--- | :--- |
| **正中央白色箭头** | 玩家本人位置与实时面向（8 个清晰方向） | 始终显示 |
| **边缘青色 / 灰色菱形** | **撤离点方向信标**：当最近的可用撤离点在雷达视野外时，贴在边框上指示方向（青色 = 目标已达成可通关，灰色 = 尚未就绪） | 始终显示 |
| **青色 / 灰色圆环** | 撤离点 / 撤离传送门（青色 = 已就绪，灰色 = 未就绪或次数已耗尽） | 始终显示 |
| **红色骷髅** | 首领房标记 | 始终显示 |
| **红色 `X` / 门口红杠** | 关闭中的战斗屏障、锁定中的事件房，或未满足清房数的**深度门锁** | 始终显示 |
| **白色阶梯（带上下三角）** | 楼梯、竖井或高度变化通道（三角朝上表示上行，朝下表示下行） | 始终显示 |
| **金色盾牌** | 护送目标实体当前位置 | 始终显示 |
| **浅绿色人物剪影** | 同楼层的存活队友 | `overlays.teammates`（默认 `true`） |
| **金色宝箱（闭合 / 敞开）** | 未开启的宝箱，或开启后里面仍有未拿完物品的宝箱（拿空后自动消失） | `overlays.chests`（默认 `true`） |
| **金色硬币徽章** | 副本商人 / 交易点 | `overlays.merchants`（默认 `true`） |
| **金色 `!` 感叹号** | 尚未完成的房间事件（完成后消失） | `overlays.events`（默认 `true`） |
| **紫色菱形水晶** | 尚未采集的资源矿脉（采完后消失） | `overlays.veins`（默认 `true`） |
| **红色圆点** | 仍有残余遭遇怪物的未清空房间中心 | `overlays.mobs`（默认 `false`） |
| **暖灰色 `?` 问号** | 未探索相邻房间的中心标记 | `overlays.fog-marks`（默认 `false`） |

{% hint style="tip" %}
**多层地牢自动分层**：当玩家身处配置了 `layout.floors` 的多层地牢时，小地图会自动只显示当前楼层的房间与图标；在无显式楼层的单层/高低差地牢中，则自动筛选玩家上下 `±y-range` 格（默认 `±18` 格）内的空间。

在[离散洞穴档案](../dungeons/profiles/scattered-caves.md#调整加载战斗和导航)中，还可通过档案级 `navigation.minimap-undiscovered`（`DEFAULT` / `HIDDEN` / `SIGNAL` / `OUTLINE`）控制未探索洞穴的显示方式，并开启 `navigation.show-height-indicator: true` 标记位于玩家上方或下方的洞穴。
{% endhint %}

---

## `config.yml` 中 `hud.minimap` 完整配置参考

```yaml
hud:
  minimap:
    enabled: true
    preset: shader
    unicode-full-mode: compass
    auto-generate-pack: true
    hidden-bar-color: green
    require-resource-pack: false
    position: top-right
    offset-x: 130
    radius: 7
    cell-blocks: 5
    y-range: 18
    fog-of-war: true
    overlays:
      chests: true
      events: true
      mobs: false
      merchants: true
      veins: true
      fog-marks: false
      teammates: true
    frame-prefix: ''
    frame-suffix: ''
    row-separator: ' &8| '
    row-prefixes: []
    tiles:
      void: '&8·'
      fog: '&8?'
      corridor: '&7▪'
      room: '&b■'
      cleared: '&a■'
      boss: '&c☠'
      geode: '&d◆'
      extract: '&3◎'
      extract-inactive: '&7◎'
      teammate: '&e●'
    tag-tiles:
      arena: boss
      warden_sanctum: boss
      geode: geode
    player-arrows:
      - '&f▲'
      - '&f◥'
      - '&f▶'
      - '&f◢'
      - '&f▼'
      - '&f◣'
      - '&f◀'
      - '&f◤'
    extraction-beacon: ' &b◎▶{dir}'
    extraction-beacon-inactive: ' &7◎▶{dir}'
```

### 关键参数取值范围表

| 配置键 | 默认值 | 有效范围 / 说明 |
| :--- | :--- | :--- |
| `enabled` | `true` | 小地图总开关 |
| `preset` | `shader` | `shader`（Paper 屏幕小地图）、`resource_pack`（Paper BossBar 位图）或 `unicode`（通用纯文本） |
| `unicode-full-mode` | `compass` | `unicode` 模式下 `{dungeon_minimap}` 的渲染形态：`compass`（单行罗盘）或 `grid`（字符网格） |
| `auto-generate-pack` | `true` | 启动时自动在 `resourcepack/` 下生成对应模式的资源包 ZIP（版本一致时跳过重复生成） |
| `hidden-bar-color` | `green` | 仅 `resource_pack` 模式：将指定颜色的 BossBar 进度条贴图变为透明；可选 `pink`/`blue`/`red`/`green`/`yellow`/`purple`/`white`/`none` |
| `require-resource-pack` | `false` | 仅文字类模式：设为 `true` 时，直到玩家客户端回报成功加载服务器资源包后才显示小地图。手动安装或代理端发包时请保持 `false` |
| `position` | `top-right` | 仅 `resource_pack` 模式：`top-right`、`top-left`（别名 `left`）或 `top-center`（别名 `center`） |
| `offset-x` | `130` | 仅 `resource_pack` 模式：`0 ~ 640` GUI 像素默认水平偏移（玩家可用 `/dungeon minimap offset` 覆盖） |
| `radius` | `7` | 雷达采样半径（格数）：2D 模式限制 `5 ~ 8`（`7` 表示 15×15 格）；`unicode` 模式限制 `2 ~ 4`（默认 `3`） |
| `cell-blocks` | `5` | 每小格代表多少世界方块：2D 模式限制 `2 ~ 8`（默认 `5` 配半径 `7` = 75×75 格视野）；`unicode` 模式限制 `4 ~ 32`（默认 `12`） |
| `y-range` | `18` | `6 ~ 64`，无显式楼层标签时的垂直显示窗口（`±y-range` 格） |
| `fog-of-war` | `true` | 是否开启探索战争迷雾（关闭后开局直接显示全图已建房间） |
| `tag-tiles` | 见上表 | 将房间模板的 `tags` 映射到特定地图样式（按顺序匹配；映射到 `boss` 或 `geode` 在 2D 模式下也会高亮对应地形与图标） |
| `overlays.*` | 见上表 | 分别控制宝箱、事件、残余怪物、商人、矿脉、迷雾问号、队友 7 类图标是否显示 |

---

## 相关命令与权限

| 命令 | 权限 | 说明 |
| :--- | :--- | :--- |
| `/dungeon minimap offset [0~640\|reset]` | `ultimatedungeon.use` | 查看、调整或重置当前玩家的 `resource_pack` 小地图水平偏移（着色器模式固定右上角，无需调节） |
| `/dungeon admin minimap-pack` | `ultimatedungeon.admin` | 立即按当前 `hud.minimap.preset` 重新生成小地图资源包 ZIP |
