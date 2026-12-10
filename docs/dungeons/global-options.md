# ⚙️ Global instance options and integrations

These are the global settings and integration points used when authoring and deploying content packs. For plugin setup and the file inventory, see [Configuration files](../info/configuration-files.md) and [Compatibility](../info/compatibility.md).

## Instance defaults in `config.yml`

`instances` controls concurrency, construction rate, POI labels, command isolation, and the default void-fall and border settings for all profiles.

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

| Key | Default | Range and effect |
| --- | --- | --- |
| `instances.default-profile` | `mossdeep` | Valid profile ID; used by `/dungeon start` without a profile. |
| `instances.maximum-active` | `2` | Integer ≥1 on reload, clamped to `1–8` at runtime. Cap on simultaneous active runs per standalone or cross-server worker node; new runs are refused at the cap. |
| `instances.block-writes-per-tick` | `1500` | Integer ≥1 on reload, clamped to `64–5000` at runtime. All constructing worlds share it round-robin, with an additional 3 ms time cap per tick. |
| `instances.poi-labels` | `true` | Boolean; disables and immediately removes POI `TextDisplay` labels for chests, extraction, and controls. |
| `instances.blocked-commands` | See the 23 default entries | List of command labels without the leading slash. Applies in isolated inventory state or a plugin-managed world. A bare name such as `give` also blocks namespaced variants; `essentials:give` matches only that command. Shows `run.command-restricted`. Players with `ultimatedungeon.command.bypass` are exempt. |

A profile can override `void-fall` or `world-border` at its root. Overrides apply per field, including within `world-border.shrink`. Omitted fields inherit the global setting; explicit fields affect only that profile. Unknown or misspelled keys under any of these three sections fail startup or `/dungeon reload`.

### Void-fall protection

| Field under `instances.void-fall` | Default | Range and effect |
| --- | --- | --- |
| `enabled` | `true` | Boolean; turns on void detection. |
| `min-y` | `auto` | Integer threshold or `auto`: lowest Y of any reserved room volume minus `auto-offset`. |
| `auto-offset` | `8` | Nonnegative integer buffer in blocks, only used in auto mode. |
| `action` | `teleport_safe` | `kill`, `teleport_safe` (last safe point), or `teleport_spawn` (instance spawn). |
| `damage` | `0.0` | Nonnegative decimal health points dealt after a successful teleport. |
| `lethal-damage` | `false` | Boolean; if false, damage leaves the player with a small amount of health. |

### World border

Base fields: `enabled`, `mode`, `padding`, `size`, `center`, `damage-amount`, `damage-buffer`, `warning-distance`, and `warning-time`. Shrink fields: `enabled`, `trigger`, `trigger-seconds`, `target-size`, and `duration-seconds`. See [World borders and shrinking](profiles/world-border.md) for ranges, formulas, and scenarios.

## External structure import rules

When a room imports vanilla `.nbt` or Sponge `.schem` through `voxelAsset`, block filtering and NBT restoration are configured separately. See [Structure import and jigsaw pools](rooms/structure-import-and-jigsaw.md).

### Block filtering

| Key | Default | Effect |
| --- | --- | --- |
| `schematic-import.extra-blocked-blocks` | `[]` | Adds block IDs to the built-in list. Cannot contain `air`, `cave_air`, or `void_air`. |
| `schematic-import.allowed-blocked-blocks` | `[]` | Removes specific block IDs from the built-in list. |

To keep TNT for a mechanism while removing sculk shriekers:

```yaml
schematic-import:
  extra-blocked-blocks: [minecraft:sculk_shrieker]
  allowed-blocked-blocks: [minecraft:tnt]
```

Use vanilla block IDs without `[states]`. The `minecraft:` prefix is optional and matching is case-insensitive. An ID in both lists is a configuration error. When omitted, the settings inherit the current built-in list. A successful `/dungeon reload` applies the new rules to room loading and `/dungeon template validate|preview`; a failed reload keeps the previous rules. These lists do not change the NBT allowlists below.

### Decoration NBT allowlists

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

* `schematic-import.entity-whitelist` accepts only the seven built-in safe decoration IDs listed above: paintings, item frames, glow item frames, armor stands, and block, item, and text displays. Unlisted or unsupported entities (including mobs, TNT, and minecarts) are silently skipped.
* `schematic-import.block-entity-whitelist` accepts a specific block ID or one of four families: `minecraft:player_head` (also wall heads), `minecraft:banner`, `minecraft:sign`, or `minecraft:hanging_sign`, including each family's variants. Unlisted or unsupported blocks still place normally without restored skins, patterns, or sign text. Points taken over by `markerBindings` or `poiRules` also skip decoration restoration.

Only allowed decoration NBT fields are retained, such as position, rotation, display content, poses, and equipment. Text display and both sides of signs become plain text, stripping click commands. Imported entities carry `ud_imported_decoration` and are invulnerable, gravity-free, and persistent; frames are fixed with zero drop chance, armor-stand equipment slots are locked, and signs are forced to `is_waxed: 1`.

## Minimap settings: `hud.minimap`

See [2D dungeon minimap](../features/minimap.md) for setup and the legend, and [Room bindings, events, and HUD](profiles/rooms-and-hud.md) for BossBar integration. Presets are `shader` (Paper and client 26.3, standalone in the upper right), `resource_pack` (Paper 1.20+, bitmap font in a BossBar title), and `unicode` (Paper or Spigot, no pack). A non-26.3 setup falls back from shader to Unicode, and Spigot also falls back from bitmap mode.

| Key | Applies to | Default and behavior |
| --- | --- | --- |
| `enabled` | All | `true`. False disables both placeholder output and shader rendering. |
| `preset` | All | `shader` in the shipped config; `unicode` if the section is absent. |
| `unicode-full-mode` | Unicode | `compass` or `grid` (default `compass`). Nonempty `row-prefixes` forces row assembly. Row placeholders always output separate rows. |
| `auto-generate-pack` | 2D | `true`. Creates the appropriate ZIP in `plugins/UltimateDungeon/resourcepack/` on startup or reload. |
| `require-resource-pack` | Bitmap / Unicode | `false` in the shipped config. If the key is missing, bitmap defaults to `true` and Unicode to `false`. When true, waits for `SUCCESSFULLY_LOADED`. Leave false for manually installed or proxy-delivered packs. Shader ignores this field and hides its map in spectator mode. |
| `hidden-bar-color` | Bitmap | `green`. Makes the background and progress of that color transparent. Valid colors: `pink`, `blue`, `red`, `green`, `yellow`, `purple`, `white`, or `none`. Regenerate with `/dungeon admin minimap-pack` after changing. |
| `position` | Bitmap | `top-right`; also `top-left` (`left`) or `top-center` (`center`). Shader is always upper right. |
| `offset-x` | Bitmap | `130`, clamped to integer `0–640` GUI pixels; left/right alignment offset from center. Players can store their own offset. |
| `radius` | All | 2D: default `7`, clamped `5–8` (11×11 to 17×17 cells). Unicode: default `3`, clamped `2–4` (5×5 to 9×9). |
| `cell-blocks` | All | `5` in shipped config; if missing, `5` in 2D and `12` in Unicode. Width in world blocks, clamped to `2–8` in 2D or `4–32` in Unicode. Radius `7` with width `5` covers about 75×75 blocks. |
| `y-range` | All | `18`, clamped `6–64`; vertical window ± this many blocks if there are no explicit floors. |
| `fog-of-war` | All | `true`; shows start, visited rooms, and adjacent unexplored outlines. |
| `overlays.teammates` | All | `true`; marks living teammates on the same floor. |
| `overlays.chests` | 2D | `true`; marks unopened and nonempty chests. |
| `overlays.events` | 2D | `true`; marks unfinished events. |
| `overlays.mobs` | 2D | `false`; marks rooms with living encounter mobs. |
| `overlays.merchants` | 2D | `true`; marks merchants. |
| `overlays.veins` | 2D | `true`; marks unharvested veins. |
| `overlays.fog-marks` | 2D | `false`; adds `?` in adjacent unexplored rooms. |
| `frame-prefix` / `frame-suffix` | Unicode | Empty strings; wrap the complete text output. |
| `row-separator` | Unicode | `' &8\| '`; joins grid rows when `row-prefixes` is empty. |
| `row-prefixes` | Unicode | `[]`; custom per-row prefixes, such as font offset glyphs. A nonempty list takes precedence and suppresses the separator. |
| `tiles` | Unicode | Character and color map: `void`, `fog`, `corridor`, `room`, `cleared`, `boss`, `geode`, `extract`, `extract-inactive`, `teammate`. Custom keys can be referenced by `tag-tiles`. |
| `tag-tiles` | All | In order: `arena: boss`, `warden_sanctum: boss`, `geode: geode`. Wins over normal/cleared tiles. In 2D, `boss` gives a red room with skull and `geode` a gold room; Unicode can use any tile key. |
| `player-arrows` | Unicode | Exactly 8 strings in N, NE, E, SE, S, SW, W, NW order. Default `['&f▲','&f◥','&f▶','&f◢','&f▼','&f◣','&f◀','&f◤']`; another length reverts to default. 2D uses built-in 16-direction artwork. |
| `extraction-beacon` | Unicode | `' &b◎▶{dir}'`; objective-ready direction when the nearest exit is off-map, or outside the current compass cell. `{dir}` is an eight-direction abbreviation. Empty hides it. |
| `extraction-beacon-inactive` | Unicode | `' &7◎▶{dir}'`; shown for a revealed off-map exit before the objective is ready. |

Extraction status and edge beacons, bosses, escort targets, depth locks, combat barriers, and stairs are always drawn in 2D.

## Text, menus, and formats

### Localized text

`{lang:my.key}` resolves to `override-lang.my.key` for the player. See [Advanced language management](../features/advanced-language-managment.md).

* Profiles: `hud.*`, `room-names.*`, `district-names.*`, `layout.floors.<floor>.name`, `open-prices.*.placeholder`, and `room-bindings.*.clear-display.*`.
* Objectives: `name`, `start-message`, `messages.*`, and `scavenger` entry names. Affixes: `name`.
* Mob qualities: `name-prefix` uses the server language.
* Room events and Powers: `task-title` and ability text such as `room_message`, `send_message`, `boss_bar`, and `room_damage`.
* Items and menus: ItemFormat name/lore, menu titles, button labels, and action messages.

With `per-player-language: true`, search the client's locale file first, then bundled resources for that locale, then server-default and `en_US` resources. A bundled result may be written back to the language file. If no key exists, fields with a fallback (including floor names and custom POI labels) use their original ID/text; otherwise the result is `§cLanguage key not found: override-lang.<key>`.

### Placeholders

* `{dungeon_minimap}` goes in `boss_bar` titles (`title` / `corridor-title`) under profile `events` or `powers`. Bitmap mode measures preceding text and pins the map in place; Unicode follows `unicode-full-mode`; shader returns empty.
* `{dungeon_minimap_row_0}` through `{dungeon_minimap_row_8}` are sidebar-friendly Unicode rows, empty in the two 2D presets.
* Other run placeholders, including `{dungeon_profile}`, `{dungeon_objective}`, `{dungeon_progress}`, `{dungeon_target}`, `{dungeon_time}`, `{dungeon_room}`, `{dungeon_room_task}`, `{dungeon_floor}`, `{dungeon_status}`, and `{var:<variable>}`, work in BossBars, event text, messages, labels, and HUD text. See [Built-in placeholders](../placeholders/built-in-placeholders.md).
* PlaceholderAPI resolves `%...%` in player-context text, including menu titles and items, placeholder conditions, actions, and language messages. Without it the text stays unchanged.

### Menu entry points

Use `start-dungeon` with an optional `start-objective` in the profile's objective pool, and optional `prices`, added to profile `open-prices` and appended to the button lore. Do not combine `start-dungeon` with `actions`. See [Menus](../menus/menus.md).

Use a `player_command` action to let players pick difficulty, size, seed, or theme:

```yaml
buttons:
  hard_large:
    display-item:
      material: NETHERITE_SWORD
      name: '&cHard · Large Mossdeep'
    actions:
      close:
        type: close
      start:
        type: player_command
        command: 'dungeon start mossdeep 3 --size=large --objective=mossdeep_resonance'
```

In `/dungeon start [profile] [difficulty] [seed] [theme] [--size=<size>] [--objective=<objective>]`, seed and theme require `ultimatedungeon.template`. Profile, difficulty, size, and objective require only `ultimatedungeon.use`.

### Shared formats

| Format | Call sites and context | If a dependency is absent |
| --- | --- | --- |
| [ItemFormat™](../format/itemformat-tm/README.md) | Loot `items.*`, keys, objectives, merchants, menu placeholders and `display-item`, and mob equipment. Menus, merchants, and selection screens supply a `Player`; loot loading and static chest construction use `null`. Dynamic rolls and quality use the player on opening or dropping. | An unavailable `hook-plugin` logs an error and returns `null`. `change-item` is skipped without MythicChanger. |
| [ItemBridge](../format/itembridge.md) | `hook-item-method: 'ITEMBRIDGE'` delegates item construction and reverse ID lookup for `hook-plugin`/`hook-item`; player may be `null`. | Falls back to built-in `itemHooks` on a miss; then errors and returns `null` if still unresolved. |
| [Actions](../format/action-format.md) | `start-actions`, chest quality `open-actions` and `bonus-proc.actions`, custom-mob `drop-actions`, `room_actions` (adds `{remaining_seconds}`), condition actions, and menu open/close/button/fail actions. Uses the acting `Player`, coordinates, and nested placeholders. | `mythicmobs_spawn` errors without MythicMobs. Commands depend on the target plugin registering them. |
| [Conditions](../format/condition-format.md) | Profile entry/extraction, menu and button visibility/use, and `conditional` actions. Named checks are ANDed for the tested player; failures run `not-meet-actions`. | Built-in types; without PAPI, built-in placeholders resolve and literal `%...%` participates unchanged in comparisons. |
| [EconomyFormat™](../format/economyformat-tm.md) | Profile `open-prices` and additive button `prices`; paying `Player`, or `OfflinePlayer` for cross-server and failure refunds. | Entry fees support only Vault and vanilla `exp`. Without a Vault economy, the balance check fails; the button shows `menu-button.entry-unavailable` or payment fails. |

## Third-party integrations

| Plugin | Configuration | If unavailable |
| --- | --- | --- |
| MythicMobs | `entity-plugin: MythicMobs` in `entities/*.yml` or profile `entities`; `room_control` MYTHIC_SKILL/MYTHIC_SIGNAL; `mythicmobs_spawn`; `mythicmobs` entity match; MythicMobs item hook | Explicit validation/runtime error such as `Unavailable mob provider mythicmobs` or `Room Mythic control requires MythicMobs`; no vanilla mob substitution. |
| EnchantedMobs | Custom mob `power`/`power-level`; `room-bindings.<room>.enchanted-mobs` | Explicit Power declarations fail validation with `Configured Powers require EnchantedMobs on this server`. Automatic levels without an explicit Power are skipped. |
| MythicRewards | Custom mob `mythicrewards` | Configured reward rules fail with `Configured reward rules require MythicRewards on this server`. |
| MythicChanger | ItemFormat `change-item`, loot/quality `change-item-pool`, matching `contains-apply`/`has-apply` and `match-item` actions | Skips changes, keeping original items. |
| EnchantmentReform | Dynamic loot `enchants.rarity` | Loading fails with `Configured loot enchantment rarity requires EnchantmentReform on this server`. |
| DisplayMotion + PacketEvents | Room `modelSockets`, pack `models/`, global `config.yml` → `display-models` | Visuals are skipped without the dependencies or on Spigot; play proceeds. See [Display models](display-models.md). |
| Citizens | `room_objects` with `kind: NPC` | NPC creation fails at runtime with `Room NPC requires Citizens`. |
| MythicTotem | `room_totem` under `on-flow-ready` (inline 2D/3D recipes or passive named recipes) | Validation fails when a room Power uses `room_totem` without MythicTotem or a matching passive recipe. |
| CustomArcheology + PacketEvents | `room_archeology` under `on-flow-ready` | Validation fails on standalone/worker servers when CustomArcheology (with `ArcheologyExcavateEvent`) is absent or the referenced block respawns. |
| FlipCard / SpinToWin | Profile `loot.completion-ui` and `room_finish.reward-ui` (`flipcard:<id>` / `spintowin:<id>`) | Validation fails on standalone/entry servers if the provider or UI ID is missing (workers validate syntax only and save earned rewards via the shared directory). If unavailable when claiming, the reward stays queued. |
| Vault and other economy plugins | Opening prices use Vault or vanilla `exp` only. Generic hooks support Vault, PlayerPoints, CoinsEngine, ExcellentEconomy, UltraEconomy, EcoBits, PEconomy, RedisEconomy, RoyaleEconomy, and VotingPlugin. | Without Vault or an economy provider the server still starts, but balance/payment calls return `0`/`false` and Vault-priced runs are refused. |
| Custom item plugins | `hook-plugin`/`hook-item`, optionally via ItemBridge; ItemsAdder, Oraxen, Nexo, CraftEngine, MMOItems, EcoItems, EcoArmor, NeigeItems, ExecutableItems, eco, EnchantmentSlots | Logs a hook error at runtime and returns `null`. |
| PlaceholderAPI | Text with `%...%` and `type: placeholder` conditions | Leaves unknown placeholder expressions literal. |
