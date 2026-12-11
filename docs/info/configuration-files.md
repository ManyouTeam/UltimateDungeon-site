# 🛠️ Configuration files

UltimateDungeon uses the following files and directories under `plugins/UltimateDungeon/`:

* `config.yml`: Global options, including language, item parsing, math, networking, instance limits and default void-fall and world-border behavior, structure import allowlists, the minimap HUD, blocked commands, and the default menu.
* `config.yml` → `display-models`: The global DisplayMotion switch and per-run model-part budgets. See [3D display models and animation](../dungeons/display-models.md).
* `languages/`: Language files, including `en_US.yml` and `zh_CN.yml` by default. Set the default in `config-files.language` and enable `per-player-language` as needed. See [Advanced language management](../features/advanced-language-managment.md).
* `pack/`: Dungeon content packs as directories or ZIP archives that contain `pack.yml`. See [Content packs](../dungeons/content-packs/README.md). On first startup, the plugin installs `pack/mossdeep/`.
* `general_configs/`: Standalone dungeon definitions. Shares the same registry as `pack/`. Use it for individual custom definitions. Startup creates any missing top-level content subdirectories without writing sample configs or overwriting existing files.
* `menus/`: Inventory menus. See [Menu configuration](../menus/menus.md).
* `items/`: Items saved with `/dungeon saveitem` and referenced by ID from ItemFormat.
* `previews/`: Layouts exported with `/dungeon template layout`.
* `generated-item-format.yml`: Item configuration exported with `/dungeon generateitemformat`.
* `resourcepack/`: Generated minimap resource packs.
* `data/`: Inventory transactions, settlements, instance manifests, audit logs, and other [persistent data](data.md).

## Full config.yml example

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
    # See 2D dungeon minimap (HUD) for overlay, fog, legend, and resource pack settings.
```

## Key settings

| Path | Default | Description |
| --- | --- | --- |
| `config-files.language` | `en_US` | Default language filename without `.yml` |
| `config-files.per-player-language` | `true` | Match each player's client locale to a file in `languages/` |
| `config-files.force-parse-mini-message` | `true` | Force text to be parsed as MiniMessage |
| `debuild-item-method` | `LEGACY` | Serialization for `/dungeon saveitem <id> itemformat` and `/dungeon generateitemformat`: `LEGACY` or Paper-only `COMPONENT` |
| `hook-item-method` | `DEFAULT` | Third-party item access: `DEFAULT` uses built-in hooks; `ITEMBRIDGE` uses [ItemBridge](../format/itembridge.md) |
| `math.enabled` | `true` | Enable the [math expression engine](../format/math-calculate-format.md) |
| `math.enable-function` | `true` | Enable functions such as `sum`, `max`, `min`, `avg`, `random`, and `piecewise` |
| `math.scale` | `2` | Decimal places in math results, rounded `HALF_UP` |
| `network.*` | `standalone` | [Velocity cross-server settings](../features/velocity-cross-server.md) |
| `instances.default-profile` | `mossdeep` | Profile used by `/dungeon start` when the profile ID is omitted |
| `instances.maximum-active` | `2` | Maximum simultaneous runs on one server |
| `instances.block-writes-per-tick` | `1500` | Block-write budget per tick during construction and cleanup |
| `instances.poi-labels` | `true` | Show floating `TextDisplay` labels above chests, altars, extraction points, and controls |
| `instances.chat` | Disabled (`enabled: false`) | Global defaults for [dungeon and party chat](../features/party-and-extraction.md#dungeon-and-party-chat); overridable per profile under `chat:` |
| `instances.void-fall` | Teleport to safety without damage | Default void-fall protection; [profiles can override individual settings](../dungeons/profiles/entry-and-economy.md#void-fall-protection-void-fall) |
| `instances.world-border` | Enclose the full layout without shrinking | Default [world border and shrinking-zone settings](../dungeons/profiles/world-border.md), overridable per profile |
| `instances.blocked-commands` | See the example above | Blocked command labels while a player's inventory is isolated. Omit `/`. A bare name also matches namespaced variants such as `plugin:ec`. |
| `menu.default-menu` | `main` | Menu opened by `/dungeon menu` with no arguments |
| `schematic-import.*` | Common decorative entities, signs, banners, and heads | Allowlist of entities and block entities restored from external `.nbt` or `.schem` structures. See [Structure imports and Jigsaw](../dungeons/rooms/structure-import-and-jigsaw.md). |
| `hud.minimap.*` | `shader` mode enabled | [Minimap](../features/minimap.md) and resource pack settings |

## 2D minimap

The live minimap supports Paper 26.3 shader mode (`shader`, the default), a Paper BossBar bitmap backed by a resource pack (`resource_pack`), and resource-pack-free text for Spigot (`unicode`). See [2D dungeon minimap](../features/minimap.md) for setup by mode, legend icons, resolving shader resource pack conflicts, and the full `hud.minimap` reference.
