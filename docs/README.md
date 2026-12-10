# 🎉 Welcome to UltimateDungeon

## Support

* Before requesting help on Discord, read and follow the rules in the rules channel. Support is not available to users who do not accept them. Violations may incur penalties up to a permanent ban.
* Everyone who uses the plugin must follow the terms in the JAR's **LICENSE** file. We do not provide support to users who violate those terms.
* For help or to ask how to get UltimateDungeon, [join our Discord server](https://discord.gg/rzajeybhbw).

## What the plugin does

**UltimateDungeon** generates instanced dungeons on Paper and Spigot. Run it on a single server (`standalone`) or deploy a cross-server dungeon cluster with Velocity and an inventory synchronization provider.

* **Procedural layouts.** Define ordered floors (`layout.floors`), floor quotas (`small` / `medium` / `large`), minimum and maximum room-tag counts (`required-tags` / `maximum-tags`), theme palettes (`themes`), and corridor loops (`loops`).
* **Objectives.** Activate altars (`activate`), recover relics (`recover`), make repairs in sequence (`repair`), escort scouts (`escort`), hunt guards (`hunt`), complete bingo lines (`bingo`), collect essence (`elixir`), follow treasure clues (`cake`), or hunt for items across districts (`scavenger`).
* **Content packs and standalone configuration.** Put complete packs in `pack/` as directories or ZIPs and individual definitions in `general_configs/`. Use `/dungeon reload` to validate and reload in the background. If validation fails, the last successfully loaded content stays active.
* **Entry and extraction.** Form a party with `/dungeon party`. Set permissions, prerequisite completions, and entry fees in currency, XP, or items. Limit carried items (`carry-limit`), provide a starter kit (`starter-kit`), isolate inventories, and use fixed-point (`at-point`) or anywhere (`anywhere`) extraction.
* **Affixes and random room events.** Roll different modifiers on each run to change mob stats, spawn counts, durability costs, chest quality, or extraction rules. Trigger ambushes, mechanisms, blessings, and sculk echoes inside rooms.
* **Custom mobs, encounters, and loot.** Use vanilla entities or MythicMobs, configure EnchantedMobs powers and levels, award prizes by damage rank through MythicRewards, and mark loot as `dungeon-only` or bind it to keys with `key-id`.
* **Room Powers and ordered mechanisms.** Use `on-flow-*` triggers, including vibration listening with `on-flow-noise` and cross-room signals with `on-flow-signal-*`. Chain actions with `sequence`, check state with `room_check`, and control rooms with `room_actions`, `room_players`, `room_world`, `room_objects`, and `room_control`.
* **Shared formats and integrations.** Use ItemFormat™, EconomyFormat™, actions, conditions, and math expressions with many item and economy plugins, PlaceholderAPI, and Citizens.
* **Authoring tools.** Validate and preview templates with `/dungeon template`, or use `mcp-server` to build dungeon room templates.

See the [table of contents](SUMMARY.md) for the full reference.
