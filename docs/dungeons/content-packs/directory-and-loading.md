# 📂 Directory structure and hot reload

## Directory layout

UltimateDungeon organizes its files into three areas: global settings, languages, menus, loadout UI, and saved items at the plugin root; dungeon content under `pack/` and `general_configs/`; and runtime transactions and state under `data/`.

```text
plugins/UltimateDungeon/
├── config.yml                      # Global settings, including void-fall and world-border defaults
├── loadout-menu.yml                # /dungeon loadout menu (generated if missing)
├── languages/                      # Language files (en_US.yml / zh_CN.yml)
├── menus/                          # Inventory menus (*.yml)
├── items/                          # Items saved by /dungeon saveitem (*.yml)
├── resourcepack/                   # Generated minimap resource pack ZIP
├── data/                           # Inventory and fee transactions, instance manifests, and the Greyward marker
├── pack/                           # Dungeon content packs (directories or .zip archives)
│   ├── mossdeep/                   # Bundled Mossdeep pack
│   │   ├── pack.yml                # Pack manifest (required under pack/)
│   │   ├── block-geometry.json     # Optional pack-wide block geometry definitions
│   │   ├── rooms/                  # 1. Room templates (*.droom.json) and companion structure/part files
│   │   ├── models/                 # 2. 3D display model presets (*.model.yml) and assets/
│   │   │   └── assets/             #    Source model assets (.yml, .bbmodel, .bdengine, etc.)
│   │   ├── themes/                 # 3. Theme palettes (*.theme.yml)
│   │   ├── terrains/               # 4. Reusable terrain presets (*.yml)
│   │   ├── objectives/             # 5. Objectives (*.yml)
│   │   ├── encounters/             # 6. Encounter tables (*.yml)
│   │   ├── entities/               # 7. Global custom mobs (*.yml)
│   │   ├── mob_qualities/          # 8. Mob qualities and depth/difficulty scaling (*.yml)
│   │   ├── loot_qualities/         # 9. Gear qualities and modifiers (*.yml)
│   │   ├── chest_tiers/            # 10. Chest presets, uses, and traps (*.yml)
│   │   ├── loot/                   # 11. Loot tables (*.yml)
│   │   ├── powers/                 # 12. Run and room Powers (*.yml)
│   │   ├── room_events/            # 13. Random room events (*.yml)
│   │   ├── affixes/                # 14. Run affixes (*.yml)
│   │   └── profiles/               # 15. Dungeon profiles (*.yml)
│   ├── greyward/                   # Bundled Greyward pack (same structure)
│   └── custom_dungeon.zip          # ZIP pack with pack.yml at the archive root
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

On startup, the plugin creates any missing top-level content directories under `general_configs/` without writing example configs or overwriting existing files.

---

## The 15 content directories and companion files

Every content directory scans nested subfolders recursively in lexical relative-path order and does not follow symbolic links.

| Directory | Recognized files | ID source and format | Purpose |
| --- | --- | --- | --- |
| `rooms/` | `.droom.json` | JSON `id` | [Room](../rooms/README.md) geometry, connectors, POIs, parts, model sockets, and external structures |
| `models/` | `.model.yml` + `assets/` | Filename without extension, scoped as `<packId>:<modelId>` | Versioned `pack/` packs only; [3D display models](../display-models.md) and source assets |
| `themes/` | `.theme.yml` | YAML `id` | [Theme palettes](../themes/README.md), noise, cave surfaces, and corridors |
| `terrains/` | `.yml` | YAML `id` | Reusable [background terrain](../profiles/terrain.md), biomes, and room adaptation |
| `objectives/` | `.yml` | YAML `id` | [Built-in, dynamic, and custom objectives](../objectives/README.md) |
| `encounters/` | `.yml` | YAML `id` | [Waves, spawn weights, guaranteed mobs, and quality references](../entities-and-encounters/encounters.md) |
| `entities/` | `.yml` | YAML `id`: `[a-z0-9_-]{1,57}` (no colons) | Global [custom mobs](../entities-and-encounters/entities.md) shared across profiles |
| `mob_qualities/` | `.yml` | YAML `id`: `[a-z0-9_-]{1,64}` | [Mob qualities and scaling](../entities-and-encounters/mob-qualities.md) |
| `loot_qualities/` | `.yml` | YAML `id` | [Gear qualities](../loot-and-keys/loot-qualities.md), durability, enchantments, and modifiers |
| `chest_tiers/` | `.yml` | YAML `id` | [Chest presets](../loot-and-keys/chest-tiers-and-traps.md), uses, interactions, traps, and quality weights |
| `loot/` | `.yml` | YAML `id` | [Chest, vein, and settlement loot](../loot-and-keys/loot-tables.md) |
| `powers/` | `.yml` | Filename without `.yml` | [Powers](../powers/README.md) for affixes, profiles, traps, events, and special rooms |
| `room_events/` | `.yml` | YAML `id` | [Random room events](../room-events/room-events.md) and match rules |
| `affixes/` | `.yml` | YAML `id` | [Run affixes](../affixes/README.md), numeric modifiers, and Powers |
| `profiles/` | `.yml` | YAML `id` | [Dungeon profiles](../profiles/README.md) |

Unless noted otherwise, top-level IDs match `[a-z0-9_:-]{1,64}`.

{% hint style="info" %}
**Default mob quality fallback (`id: default`)**
Encounters that omit `quality-profile` use `id: default`. If no pack or `general_configs/mob_qualities/` defines `id: default`, the plugin loads the bundled default table and includes it in the content revision. To customize the global default, place a single `id: default` YAML file in any source's `mob_qualities/` directory.
{% endhint %}

### Companion files

* **`block-geometry.json`:** Placed at a pack root or `general_configs/` root to supply collision and geometry rules for newer vanilla or custom blocks. Changes update the content revision.
* **Room companion assets:** `.dparts.json` (part libraries), `.nbt` / `.schem` (external structures), and `.jigsaw.json` (Jigsaw pools) referenced by relative path from `.droom.json` files under `rooms/`. They are not registered as standalone rooms, but are parsed with their templates and tracked in the room asset revision. See [Structure imports and Jigsaw](../rooms/structure-import-and-jigsaw.md).

---

## Load order and ID uniqueness

The plugin collects content from two source types: `general_configs/` (source ID `general_configs`) and every pack under `pack/` with `enabled: true` (source ID from `pack.yml`).

* **Deterministic ordering:** Sources are sorted in ascending lexical order by source ID, and files within each source are sorted by relative path.
* **No duplicate IDs:** Each content type maintains a single global registry. Defining the same ID twice—whether across packs or in `general_configs/`—aborts loading with an error:
  ```text
  Error: <current source path>: Duplicate ID <id>, also defined in <first source path>
  ```
* **No override behavior:** A later file never overrides an earlier definition. To modify bundled content, edit the pack directly or disable the bundled pack and supply your own definitions.

---

## Four-stage loading and cross-validation

On the first server tick or when `/dungeon reload` runs, all content is loaded and validated in four dependency-ordered stages:

1. **Geometry, 3D models, and themes**
   * Load `block-geometry.json` and versioned pack `models/` assets.
   * Parse `rooms/` templates: verify `modelSockets` references, run offline reachability checks (all connectors and POIs must be reachable from the entrance with two blocks of clearance), and verify external structure and part-library hashes.
   * Parse `themes/` palettes: check material slot contracts and validate all room and theme block state strings on the main thread.
2. **Qualities, chests, encounters, mobs, and loot**
   * Load `mob_qualities/` (falling back to the bundled default if absent), `loot_qualities/`, `chest_tiers/`, `encounters/`, `entities/`, and `loot/` on the main thread.
   * Validate mob and item hooks for third-party plugins (vanilla mobs, MythicMobs, EnchantedMobs, MythicRewards, etc.).
3. **Objectives, Powers, and room events**
   * Load `objectives/`, `powers/`, and `room_events/`.
   * Validate triggers, ability nesting limits (up to 3 levels, 8 children per level), condition nesting limits (up to 4 levels, 16 conditions per level), and locked-room completion/reset paths.
   * Cross-check `chest_tiers/` and `loot/` trap Power references (`trap.power` / `trap.powers`) and `include` subtables for missing or self references.
4. **Affixes, terrain, and profiles**
   * Load `affixes/` (checking referenced Powers) and `terrains/` (resolving presets at the default base height `80` on the main thread).
   * Load `profiles/` and run full profile validation:
     * Resolve profile-local `entities:` and `starter-kit:` with third-party hooks, and verify encounter mob references (local `entities:` take precedence over global `entities/`).
     * Check `affixes.pool`, `powers`, `special-rooms` lock sequences and anchors, and `room-events` anchors.
     * For every eligible objective, validate start and extraction POIs, candidate rooms across all allowed rotations (`0/90/180/270`) and the profile's theme pool, unobstructed combat barriers, Jigsaw terrain sampling, scavenger sources, repair stages, and satisfiable `required-tags`.
     * Check `entry.requires-completion` prerequisite chains for unknown profiles or cycles.

---

## Content revision and atomic reload

* **Deterministic revision:** Every loaded file contributes its source ID (versioned packs only), relative path, and raw bytes in deterministic order to a 64-character hexadecimal SHA-256 digest (`revision`). This digest drives deterministic seeds and lets Velocity clusters verify that all nodes run identical content.
* **Background loading with main-thread checks:** During `/dungeon reload`, disk I/O, JSON/YAML parsing, and room geometry compilation run asynchronously; only Bukkit block-state, item, and plugin-hook checks switch back to the main thread to avoid stalling the server.
* **Zero-error atomic swap:** The new content snapshot replaces the active one only when all four stages succeed with zero errors. If any syntax error, duplicate ID, or missing reference occurs, the console logs each error with its exact file path, the reload aborts, and both active and newly opened runs continue safely using the last valid snapshot.
