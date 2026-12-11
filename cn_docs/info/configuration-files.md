# 🛠️配置文件

插件会在 `plugins/UltimateDungeon/` 下使用以下配置文件和目录：

* `config.yml`：插件全局配置，包括语言、物品解析模式、数学计算、网络模式、副本实例限制（含虚空坠落与世界边界默认规则）、结构导入白名单、小地图 HUD、禁用命令列表与默认菜单 ID。
* `config.yml` 的 `display-models` 节：DisplayMotion 总开关和每局部件预算，见[3D 展示模型与动画](../dungeons/display-models.md)。
* `languages/`：语言文件目录（默认包含 `en_US.yml` 与 `zh_CN.yml`）。在 `config.yml` 中通过 `config-files.language` 设置默认语言，并支持 `per-player-language`。关于个人语言与高级消息格式，见[高级语言管理](../features/advanced-language-managment.md)。
* `pack/`：地牢内容包目录。每个内容包可以是包含 `pack.yml` 的文件夹或 `.zip` 压缩包，详见[内容包与目录结构](../dungeons/content-packs/README.md)。首次启动时会自动安装默认包 `pack/mossdeep/`。
* `general_configs/`：散放地牢配置目录。与 `pack/` 共用同一份内容注册表，适合存放自定义或覆写的散装地牢配置。插件启动时会自动补齐缺失的一级内容子目录，不会写入示例配置或覆盖已有文件。
* `menus/`：物品栏菜单文件目录，详见[菜单系统配置](../menus/menus.md)。
* `items/`：通过 `/dungeon saveitem` 保存的物品，可在 ItemFormat 中按 ID 引用。
* `previews/`：通过 `/dungeon template layout` 导出的地牢布局。
* `generated-item-format.yml`：通过 `/dungeon generateitemformat` 导出的物品配置。
* `resourcepack/`：插件生成的小地图资源包。
* `data/`：背包事务、结算、实例清单、审计等运行数据，详见[数据存储](data.md)。

## 完整 `config.yml` 内容

```yaml
config-files:
  language: en_US
  per-player-language: true
  force-parse-mini-message: true

# Support value: COMPONENT or LEGACY
# COMPONENT mode requires Paper.
debuild-item-method: 'LEGACY'

# Support value: DEFAULT or ITEMBRIDGE
hook-item-method: 'DEFAULT'

math:
  enabled: true
  enable-function: true
  scale: 2

# Optional worker status endpoint. Binds to loopback and uses ULTIMATEDUNGEON_NODE_TOKEN.
# Restart the server after changing these settings.
network:
  # standalone, entry, or worker
  mode: standalone
  sync-provider: husksync
  proxy-url: 'http://127.0.0.1:8763'
  shared-inventory-directory: ''
  node-status:
    enabled: false
    id: worker
    port: 8764

instances:
  default-profile: mossdeep
  maximum-active: 2
  block-writes-per-tick: 1500
  poi-labels: true
  chat:
    enabled: false
    # toggle | isolated | opt_in
    mode: toggle
    auto-join: true
    hide-external-chat: false
    allow-party-outside-run: true
    # Set a prefix to '' to disable it.
    dungeon-prefix: '@'
    global-prefix: '!'
    format: '&#98FB98[Dungeon] &7[{room}] &f{player}&7: &f{message}'
    spectator-format: '&#98FB98[Dungeon] &8[Spectator] &7{player}: &7{message}'
    party-format: '&#87CEFA[Party] &f{player}&7: &f{message}'
    log-to-console: true
    cooldown-ms: 500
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
  # Command labels, without the leading slash. A bare label also matches namespaced variants.
  blocked-commands:
    - clear
    - give
    - item
    - gamemode
    - gm
    - gmc
    - gms
    - gma
    - gmsp
    - execute
    - function
    - sudo
    - enderchest
    - echest
    - ec
    - kit
    - kits
    - sell
    - sellall
    - shop
    - ushop
    - ultimateshop
    - trade

menu:
  default-menu: main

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

hud:
  minimap:
    enabled: true
    preset: shader
    # 其余详细参数（覆盖层、迷雾、图例与资源包设置）见独立页面「副本二维小地图（HUD）」
```

## 关键配置项详解

| 配置路径 | 默认值 | 说明 |
| --- | --- | --- |
| `config-files.language` | `en_US` | 全局默认语言文件名（不含 `.yml`） |
| `config-files.per-player-language` | `true` | 是否按玩家客户端语言自动匹配 `languages/` 下对应的语言文件 |
| `config-files.force-parse-mini-message` | `true` | 是否强制使用 MiniMessage 解析文本格式 |
| `debuild-item-method` | `LEGACY` | `/dungeon saveitem <id> itemformat` 与 `/dungeon generateitemformat` 导出物品时的序列化模式（`LEGACY` 或 Paper 专属 `COMPONENT`） |
| `hook-item-method` | `DEFAULT` | 第三方物品挂钩方式：`DEFAULT`（内置挂钩）或 `ITEMBRIDGE`（见[ItemBridge](../format/itembridge.md)） |
| `math.enabled` | `true` | 是否启用[数学计算格式](../format/math-calculate-format.md)表达式引擎 |
| `math.enable-function` | `true` | 是否启用 `sum`、`max`、`min`、`avg`、`random`、`piecewise` 等数学函数 |
| `math.scale` | `2` | 数学计算结果的 `HALF_UP` 小数保留位数 |
| `network.*` | `standalone` | 跨服集群配置，详见[Velocity 跨服副本部署](../features/velocity-cross-server.md) |
| `instances.default-profile` | `mossdeep` | 玩家直接执行 `/dungeon start`（省略档案 ID）时使用的默认地牢档案 |
| `instances.maximum-active` | `2` | 单台服务端允许同时运行的最大副本实例数量 |
| `instances.block-writes-per-tick` | `1500` | 地牢生成与清理时每 tick 写入的最大方块数预算，用于平滑分帧放置建筑 |
| `instances.poi-labels` | `true` | 是否显示宝箱、祭坛、撤离点与机关控制点上方的 `TextDisplay` 悬浮标签 |
| `instances.chat` | 默认关闭（`enabled: false`） | [副本与队伍聊天](../features/party-and-extraction.md#副本与队伍聊天)全局默认设置，可在地牢档案顶层 `chat:` 逐项覆盖 |
| `instances.void-fall` | 默认传回安全点，不扣血 | 虚空坠落保护的全局设置；[副本档案可逐项覆盖](../dungeons/profiles/entry-and-economy.md#虚空坠落保护void-fall) |
| `instances.world-border` | 自动包围整局地牢，不缩圈 | 副本世界边界与缩圈的全局默认设置；[副本档案可逐项覆盖](../dungeons/profiles/world-border.md) |
| `instances.blocked-commands` | 见上表 | 玩家在副本隔离背包期间禁止执行的命令标签列表（不带 `/`；写裸命令名也会同时拦截带插件命名空间前缀的变体如 `plugin:ec`） |
| `menu.default-menu` | `main` | 执行 `/dungeon menu`（不带参数）时打开的默认菜单 ID |
| `schematic-import.*` | 常见装饰实体与告示牌/旗帜/头颅 | 导入 `.nbt`/`.schem` 外部结构时允许恢复的装饰实体与方块实体白名单，详见[外部结构导入、Jigsaw 与离线几何](../dungeons/rooms/structure-import-and-jigsaw.md) |
| `hud.minimap.*` | `shader` 模式开启 | 副本二维小地图与资源包生成配置，详见[副本二维小地图（HUD）](../features/minimap.md) |

## 二维小地图

插件内置实时二维小地图系统，支持 **Paper 26.3 着色器小地图（默认 `shader`）**、**Paper BossBar 资源包位图（`resource_pack`）** 以及 **Spigot/免资源包纯文本模式（`unicode`）**。

完整的分模式配置教程、图例图标说明、着色器资源包冲突合并方法与全部 `hud.minimap` 参数参考，请查看独立页面：[🧭副本二维小地图（HUD）](../features/minimap.md)。
