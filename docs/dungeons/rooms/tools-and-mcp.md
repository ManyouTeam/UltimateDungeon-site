# 🛠️ Authoring workflow, previews, and MCP

## Choose a room authoring method

| Method | Good fit | Trade-off |
| --- | --- | --- |
| Hand-written JSON `primitives` | Small regular rooms, start rooms, and procedural variations or part sockets | Small readable diffs, easy theme slots and MCP patches. Curved shapes and complex roofs are harder to author by hand. |
| Build in game and export `.nbt` or `.schem` | Detailed interiors, facades, natural caves, or imported data packs | Visual authoring, with `materialMap`, `poiRules`, and `markerBindings` for gameplay. Keep blocks within `reservedVolumes` and add offline geometry for unknown blocks. |
| Generate with scripts | Large packs of related streets or caves, as in Greyward and Mossdeep | Reuse helpers for doors, coordinates, and lighting and validate generated templates in batches. Requires maintaining the scripts. |

## Validate and preview (`/dungeon template`)

With `ultimatedungeon.template`, use these commands in game or at the console. Compilation is asynchronous.

```text
/dungeon template validate <roomId>
```

Validation rereads `<roomId>.droom.json` from disk without reload. It checks allowed rotations and variants, doors and POI accessibility, stair clearance, fixed block states, and any `voxelAsset` import losses.

```text
/dungeon template preview <roomId> <themeId> [seed] [floorY]
```

Preview rereads the room but uses the active theme snapshot. It prints the slice at `floorY` (default `1`) with the selected theme and seed (default `0`). `#` is solid, `+` a connector, and `@` a POI. Import losses are also shown.

```text
/dungeon template layout <profileId> <seed> [themeId] [--size=<sizeId>] [--objective=<objectiveId>]
```

Use the same content revision, profile, seed, theme, size, and objective to reproduce the room tree. Omitted themes and objectives are drawn by weight. The report in `plugins/UltimateDungeon/previews/` lists objectives, rooms, and POIs without simulating combat or settlement. If search exhausts, the console shows the closest layout, missing tags, and rejection counts for floor pools, depth, connectors, collisions, and other constraints.

## Test in game (`/dungeon roomdebug`)

After validation and `/dungeon reload`, use `ultimatedungeon.admin` in game:

| Command | Where | Effect |
| --- | --- | --- |
| `/dungeon roomdebug start <profileId> [args...]` | Anywhere | Start a test with `/dungeon start` arguments. |
| `/dungeon roomdebug` or `/dungeon roomdebug inspect` | Live or test | Report the ready room's IDs, mode, event or special-room stage, time, POI coordinates, and connector pairing and state. |
| `/dungeon roomdebug door <connectorId> <open\|close>` | Test only | Test the selected passage, `sealSlot`, and door events. |
| `/dungeon roomdebug reset` | Test only | Reset the current room's event for repeat testing. |
| `/dungeon roomdebug stop` | Test only | Abort and clean up. |

See [Commands and permissions](../../info/commands-and-permissions.md).

## MCP template authoring (`mcp-server`)

The standalone server supports MCP `2025-11-25` and older versions over stdio JSON-RPC 2.0. It can query rooms, render slices, validate geometry, and make atomic edits. Pass the target pack's `rooms` directory as the only argument. I/O stays inside it.

```bash
java -jar mcp-server.jar plugins/UltimateDungeon/pack/<pack>/rooms
```

Limits: template files at most 1,000,000 bytes, workspace at most 1,000 templates, depth at most 12 directories. Symlinks and `..` traversal are forbidden. Writes acquire `.template-write.lock` and use a SHA-256 `revision` for optimistic locking. The temporary file must pass template validation before atomic replacement.

| Tool | Input | Output or effect |
| --- | --- | --- |
| `template_query` | Optional `id` | List relative paths and revisions, or return size, slot contracts, variants, and full JSON. |
| `template_format` | None | Required and optional room fields, patchable collections, and settable top-level fields. |
| `template_validate` | Required `id`; rotation `0/90/180/270`, integer seed, variant map, optional `allRotations` | Offline geometry and connectivity result (`valid`, `issues`), or `results` across all allowed rotations when `allRotations: true`. |
| `template_render` | Required `id`; axis `x/y/z` (default `y`), layer (default 0), rotation, seed, variants | ASCII cross-section (marking `+` connectors and `@` POIs on all axes) for space and door alignment. |
| `template_patch` | Required `id`, `baseRevision`; optional `file` and whole `document` for creation, or 1–64 `changes` for editing | Create with `baseRevision: null` (optionally in a subdirectory via `file`); otherwise apply `add`, `replace`, `remove` on collections or `set`/`unset` on top-level fields. |
| `schematic_convert` | Required relative `input` `.schem` and `output` `.nbt`, optional `overwrite` | Convert Sponge schematic to local vanilla structure (set `overwrite: true` to replace existing) and return `size`, `dataVersion`, and `losses`. |

`template_patch` supports `add`/`replace`/`remove` on `primitives`, `connectors`, `pois`, `variationGroups`, `floorZones`, `modelSockets`, and `partSockets`, plus `set`/`unset` on `boundsConvention`, `allowedRotations`, `tags`, `size`, `reservedVolumes`, `slotContracts`, `validation`, `partLibraries`, `voxelAsset`, and `connectorOpenings`.
