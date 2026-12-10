# 🚪 Procedural corridors and underground waterways

Connect room doors with built styles (`corridors.<straight|bend|stairs>`), ASCII modules (`corridor-modules`), natural mines (modules, noise, and decorations), or underwater waterways (profile `waterway-junction-tag`). The theme needs `@floor` (`FULL_CUBE` supporting standing), `@wall_primary` (`FULL_CUBE`), and `@stairs` (`STAIRS`) for height changes.

**Choose the corridor shape first, then place the lights.** Built corridors can light the walls, ceiling, or floor, with tighter spacing at 3 than at 8. Modules change the footprint, mine noise shapes the rock, and waterways reserve space for their bed and channel.

![Four rendered corridor styles, plus built corridors with three lamp positions and spacings of 3 and 8](../../.gitbook/assets/map-guide-09-corridor-styles.png)

## Built corridor styles

| Field | Required | Values |
| --- | --- | --- |
| `floor-inlay` | Yes | Slot such as `'@floor'`: `FULL_CUBE` supporting standing. |
| `trim` | Yes | Wall or arch trim such as `'@wall_accent'`: `FULL_CUBE`. |
| `light` | Yes | Light such as `'@light'`: `FULL_CUBE` supporting standing and `lightEmission > 0`. |
| `spacing` | Yes | Integer `2–16` blocks between trims and lights. |
| `lighting` | Yes | `wall`, `ceiling`, or `floor`. |
| `decorations` | No | Straight corridors only, requires `corridor-noise` and `corridor-modules`. Defaults to no decorations (`slots: {}`, `spacing: 2`, `limit: 0`, `chance: 0.0`). |

A configured `decorations` requires all four fields: `slots` (`niche`, `beam`, or `shoulder`, each a `FULL_CUBE` slot), `spacing` (`2–32` blocks), `limit` (`0–16` per corridor), and `chance` (`0.0–1.0` per candidate).

```yaml
corridors:
  straight:
    floor-inlay: '@floor'
    trim: '@wall_accent'
    light: '@light'
    spacing: 5
    lighting: wall
    decorations:
      slots:
        niche: '@detail_niche'
        beam: '@detail_beam'
        shoulder: '@detail_shoulder'
      spacing: 3
      limit: 3
      chance: 0.68
  bend:
    floor-inlay: '@floor'
    trim: '@wall_accent'
    light: '@light'
    spacing: 5
    lighting: wall
  stairs:
    floor-inlay: '@floor'
    trim: '@wall_accent'
    light: '@light'
    spacing: 5
    lighting: wall
```

## ASCII corridor modules

Define `corridors.straight` before `corridor-modules`. Modules work without noise, using the built corridor palette; add noise for natural rock. A theme supports up to `256` unique module IDs matching `[a-z0-9_]{1,48}`. Each module has `6–32` rows, one per block along the path, exactly seven characters per row. The first and last rows must be `'##...##'`.

| Character | Headroom | Meaning |
| --- | --- | --- |
| `.` | 3 blocks | Normal passage |
| `a` | 2 blocks | Lower ceiling, still walkable |
| `s` | None | Solid shoulder or trim. At least one lateral neighbor must be `.` or `a`. |
| `#` | None | Solid wall |

All walkable cells must be four-way connected to the entrance. Both connectors must be horizontal, centered on `anchor`, with a 3×3 opening and `traversal: "walk"`.

Read one row per block forward. The rendered cutaway uses the same module: `.` leaves three blocks of clearance, `a` puts rock in the third block, `s` leaves a solid shoulder against the passage, and `#` fills the wall.

![Seven-column module beside its compiled block cutaway showing standard and low clearance and the solid shoulder](../../.gitbook/assets/map-guide-10-corridor-ascii.png)

## Natural mine noise

| Field | Default or range | Description |
| --- | --- | --- |
| `scale` | Required integer `2–64` | Noise wavelength |
| `rock` | Required slot | All choices `FULL_CUBE` and supporting standing. |
| `wall` | `0` (`0–2`) | Maximum wall variation |
| `ceiling` | `0` (`0–2`) | Maximum ceiling variation |
| `floor` | `0` (`0–1`) | Maximum floor variation |
| `crown` | `0` (`0–ceiling`) | Raises the center of the ceiling without reducing guaranteed clearance. |
| `mouth-blend` | `0` (`0–6` blocks) | Smooth transition inward from each doorway. Short modules shorten the blend. |

**Choose the setting for the part you want to shape.** In Mossdeep's `drift` module, `wall: 0 / 1 / 2` increases side relief and `floor: 0 / 1` compares a level floor with local bumps. `ceiling` allows roof relief; `crown` makes the center higher relative to the shoulders. `mouth-blend: 3` softens the transition inward from each doorway; 0 removes that blend. Pale cells in the cross-sections are air.

![Mine cutaways and slices comparing wall, floor, ceiling and crown, and mouth blend 0 versus 3](../../.gitbook/assets/map-guide-11-corridor-relief.png)

```yaml
corridor-noise:
  scale: 6
  wall: 2
  ceiling: 2
  crown: 2
  mouth-blend: 3
  floor: 1
  rock: '@mine_rock'

corridor-modules:
  drift:
    - '##...##'
    - '##....#'
    - '##s..a#'
    - '##...a#'
    - '###..s#'
    - '##....#'
    - '##...##'
```

## Underground waterways

Greyward's B1 sub-dungeon connects branches through canals with stone banks, wading steps, and copper trim. Set `waterway-junction-tag` in the profile's [sub-dungeon layout](../profiles/layout-and-floors.md), not the theme. Requires level built-in corridors; cannot use modules or stairs. Reservation bounds extend three blocks down for the bed and two-block-deep water. The minimap uses a distinct water color.

Configure the appearance under `corridors.waterway` in the active `.theme.yml`. Omitted fields keep the Greyward defaults. Each material accepts a native block state or an `@slot` reference (the slot's first choice).

```yaml
corridors:
  waterway:
    bed: minecraft:stone_bricks
    bank-step: minecraft:stone_brick_slab
    light: '@light'
    step-spacing: 4
    light-spacing: 8
```

| Field | Default | Requirement |
| --- | --- | --- |
| `wall`, `bed` | `@wall_primary`, `minecraft:deepslate_bricks` | Full cubes; the bed must support standing. The bed also forms the end and corner bridges. |
| `bank-step`, `corbel` | `minecraft:deepslate_brick_slab`, `minecraft:waxed_weathered_cut_copper_slab` | Slabs. The bank step is a waterlogged bottom slab; the corbel is a dry top slab used when headroom is at least three. |
| `ceiling`, `trim`, `light` | `minecraft:deepslate_tiles`, `minecraft:waxed_weathered_cut_copper`, `minecraft:sea_lantern` | Full cubes; the light must emit light. |
| `step-spacing`, `light-spacing` | `5`, `6` | Integers from `2` to `16`. The final bank step and bend lighting are kept. |

The fluid stays source water. Changing the theme style doesn't change routing, depth, or reserved volumes.

**The three blocks reserved below the passage are one block of bed and two blocks for water.** Lit sections use `trim` and `corbel`; ordinary sections use the standard `ceiling`. The waterlogged bottom slabs on the banks do not change the depth of the central channel.

![Lit and ordinary waterway sections labeling the bed, bank step, corbel, ceiling, trim, light, and three-block reservation](../../.gitbook/assets/map-guide-12-waterway-section.png)
