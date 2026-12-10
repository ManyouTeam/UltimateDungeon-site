# 📂 Directory structure and hot reload

Global options, languages, menus, loadouts, and saved items live at the plugin root. Dungeon assets live in `pack/<pack>/` or `general_configs/`. Runtime transactions and markers live in `data/`.

```text
plugins/UltimateDungeon/
├── config.yml                      # Global settings, including void-fall and world-border defaults
├── loadout-menu.yml                # Loadout menu, generated if missing
├── languages/                      # Language files (en_US.yml / zh_CN.yml)
├── menus/                          # Inventory menus (*.yml)
├── items/                          # Items saved by /dungeon saveitem (*.yml)
├── resourcepack/                   # Generated minimap resource pack ZIP
├── data/                           # Inventory and fee transactions, instance manifests, and the Greyward marker
├── pack/                           # Content packs as directories or ZIPs
│   ├── mossdeep/                   # Bundled Mossdeep pack
│   │   ├── pack.yml                # Required pack manifest
│   │   ├── block-geometry.json     # Optional pack-wide vanilla block geometry
│   │   ├── rooms/                  # 1. Room templates and companion assets (*.droom.json, .dparts.json, .nbt, .schem, .jigsaw.json)
│   │   ├── models/                 # 2. 3D model presets (*.model.yml) and assets/
│   │   │   └── assets/             #    Source assets (.yml, .bbmodel, .bdengine, etc.)
│   │   ├── themes/                 # 3. Theme palettes (*.theme.yml)
│   │   ├── terrains/               # 4. Reusable terrain presets (*.yml)
│   │   ├── objectives/             # 5. Objectives (*.yml)
│   │   ├── encounters/             # 6. Encounter tables (*.yml)
│   │   ├── entities/               # 7. Global custom mobs (*.yml)
│   │   ├── mob_qualities/          # 8. Mob qualities and scaling (*.yml)
│   │   ├── loot_qualities/         # 9. Gear qualities and modifiers (*.yml)
│   │   ├── chest_tiers/            # 10. Chest tiers, uses, and traps (*.yml)
│   │   ├── loot/                   # 11. Loot tables (*.yml)
│   │   ├── powers/                 # 12. Run and room Powers (*.yml)
│   │   ├── room_events/            # 13. Random room events (*.yml)
│   │   ├── affixes/                # 14. Run affixes (*.yml)
│   │   └── profiles/               # 15. Dungeon profiles (*.yml)
│   ├── greyward/                   # Bundled Greyward pack (same structure)
│   └── custom_dungeon.zip          # ZIP pack with pack.yml at the root
└── general_configs/                # Standalone content (no manifest; models/ unsupported)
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

At startup, the plugin creates any missing standalone content directories without adding example configs or overwriting existing files.

## The 15 content directories

All content directories scan nested subdirectories recursively in lexical relative-path order, with `NOFOLLOW_LINKS`.

| Directory | Recognized files | ID | Purpose |
| --- | --- | --- | --- |
| `rooms/` | `.droom.json` | JSON `id` | [Room](../rooms/README.md) geometry, connectors, POIs, parts, models, and external structures |
| `models/` | `.model.yml` and `assets/` | Filename without extension, scoped as `<packId>:<modelId>` | Versioned packs only; [3D display models](../display-models.md) and source assets |
| `themes/` | `.theme.yml` | YAML `id` | [Theme palettes](../themes/README.md), noise, cave surfaces, and corridors |
| `terrains/` | `.yml` | YAML `id` | Reusable [background terrain](../profiles/terrain.md), biomes, and adaptation |
| `objectives/` | `.yml` | YAML `id` | [Built-in, dynamic, and custom objectives](../objectives/README.md) |
| `encounters/` | `.yml` | YAML `id` | [Waves, spawn weights, guaranteed mobs, and qualities](../entities-and-encounters/encounters.md) |
| `entities/` | `.yml` | YAML `id`: `[a-z0-9_-]{1,57}` | Global [custom mobs](../entities-and-encounters/entities.md); no colons |
| `mob_qualities/` | `.yml` | YAML `id`: `[a-z0-9_-]{1,64}` | [Mob qualities and scaling](../entities-and-encounters/mob-qualities.md) |
| `loot_qualities/` | `.yml` | YAML `id` | [Gear qualities](../loot-and-keys/loot-qualities.md), durability, enchantments, and modifiers |
| `chest_tiers/` | `.yml` | YAML `id` | [Chest presets](../loot-and-keys/chest-tiers-and-traps.md), uses, interactions, traps, and quality weights |
| `loot/` | `.yml` | YAML `id` | [Chest, vein, and settlement loot](../loot-and-keys/loot-tables.md) |
| `powers/` | `.yml` | Filename without `.yml` | [Powers](../powers/README.md) for affixes, profiles, traps, events, and special rooms |
| `room_events/` | `.yml` | YAML `id` | [Random room events](../room-events/room-events.md) and match rules |
| `affixes/` | `.yml` | YAML `id` | [Run affixes](../affixes/README.md), numeric modifiers, and Powers |
| `profiles/` | `.yml` | YAML `id` | [Dungeon profiles](../profiles/README.md) |

Unless stated otherwise, top-level IDs match `[a-z0-9_:-]{1,64}`. Encounters without `quality-profile` use `id: default`. If no source supplies it, the plugin loads the bundled default mob quality config and includes it in the `revision`. To replace it, define exactly one `id: default` under any source's `mob_qualities/`.

### Additional files

* A root `block-geometry.json` in a pack or `general_configs/` adds collision and contract information (`BlockGeometry`) for custom or newer vanilla blocks. It contributes to the `revision`.
* `.droom.json` room templates reference supporting `.dparts.json`, `.nbt`, `.schem`, and `.jigsaw.json` files by relative path under `rooms/`. These assets are not registered as separate rooms, but are parsed through the template and contribute to `assetRevision`. See [Structure imports and Jigsaw](../rooms/structure-import-and-jigsaw.md).

## Load order and validation

`ContentSources.open()` finds `general_configs/` (source ID `general_configs`, version `null`) and packs under `pack/` with `enabled: true` (ID from the manifest). Sort sources by `Source::id`, then sort files by relative path within each source. Each asset type keeps its own `origins` map. Duplicates are errors; a later definition is never used to override an earlier one.

```text
Error: <current source path>: Duplicate ID <id>, also defined in <first source path>
```

On the first tick or `/dungeon reload`, the plugin loads and validates four stages:

1. **Geometry, models, and themes.** Read geometry and versioned pack models. Validate each room's `modelSockets`, offline reachability of connectors and POIs from the entrance with two blocks of clearance, and external asset hashes. Validate theme material slot contracts and every room and theme block state with `Bukkit.createBlockData` on the main thread.
2. **Qualities, chests, encounters, mobs, and loot.** On the main thread load `mob_qualities/` (bundled default if absent), `loot_qualities/`, `chest_tiers/`, `encounters/` (provider hooks), `entities/` (vanilla, MythicMobs, EnchantedMobs, and MythicRewards hooks), and `loot/`.
3. **Objectives, Powers, and room events.** Load `objectives/`, `powers/`, and `room_events/` through the Power validator. Validate triggers, ability nesting (at most 3 levels and 8 children per level), condition nesting (at most 4 levels and 16 per level), and locked-room sequences. Then check `chest_tiers/` and `loot/` trap `power` and `powers` references and `include` subtables for missing or self references.
4. **Affixes, terrain, and profiles.** Check affix Power references and resolve terrain presets at the default height `80` on the main thread. For each profile, resolve local `entities:` and `starter-kit:` with third-party hooks; check the affix pool, Powers, special-room lock sequences and anchors, event anchors, and encounter mob references (local mobs take precedence). For each eligible objective, the profile validator checks start and extraction POIs, candidate rooms at all allowed rotations (`0/90/180/270`) for the chosen theme pool, unobstructed combat barriers, Jigsaw terrain sampling, scavenger sources, repair stages, and required tags. Completion prerequisite chains must not be cyclic or refer to an unknown profile.

## Revision and atomic reload

Each loaded file contributes its source ID (versioned packs only), relative path, and original bytes in deterministic order to a SHA-256 digest. The 64-character hexadecimal `ContentSnapshot.revision()` is used for deterministic seeds and Velocity compatibility.

On `/dungeon reload`, disk reads, JSON/YAML parsing, and geometry compilation run in the background. Bukkit operations such as block data, item, and hook validation go through `callSyncMethod`. The new snapshot replaces the active one only if all four stages succeed. Any syntax error, duplicate ID, or missing reference is logged with its file path; active and newly opened runs keep using the last successful snapshot.
