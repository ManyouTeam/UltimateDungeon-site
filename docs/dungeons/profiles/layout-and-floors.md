# 🏗️ Layouts, sub-dungeons, and multiple floors

`layout` controls rooms, size, loops, tags, nested dungeons, floor connections, and Jigsaw. Configure [background terrain and adaptation](terrain.md) separately.

| Configuration | Generation |
| --- | --- |
| No `layout.floors` | Single floor with `room-count` or `sizes`, optionally `layout.sub-dungeon` |
| `layout.topology: jigsaw_stitch` | Breadth-first [vanilla Jigsaw](../rooms/structure-import-and-jigsaw.md), without `layout.floors` |
| `layout.topology: scattered_cave` | 3D scattered rooms with optional random corridors (single-floor or multi-floor with `shaft` connections), see [Scattered caves and mining](scattered-caves.md) |
| `connection.type: shaft` on each floor after the first | One unconnected door on the previous floor leads to a shaft down. |
| `connection.type: hub` on floor 2 | The first two floors generate together. Multiple shafts from the start room meet one hub. Use `shaft` from floor 3 onward. |

Ordinary layouts omit `layout.topology`. Set it for Jigsaw (`jigsaw_stitch`), [scattered caves](scattered-caves.md) (`scattered_cave`), or a custom multi-floor generator registered with `TopologyManager`. Custom IDs cannot use the reserved names `flat`, `roguelike_layered`, `layered_doomlike`, `jigsaw_stitch`, or `scattered_cave`.

## Fixed size and size presets (layout.sizes)

* **Fixed:** Set `layout.room-count` (`2–72`), optional `layout.radius` (`96–2048`), and top-level `time-limit-seconds` (`5–3600`).
* **Presets:** Set `layout.default-size` and `layout.sizes.<id>`. Use `/dungeon start <profile> ... --size=small|medium|large`. Do not set `layout.room-count`, `layout.radius`, or top-level `time-limit-seconds`.

### More rooms or more space to place them?

**For more rooms, change `room-count`** (the start counts) or the preset's `min-rooms` and `max-rooms`. **Try a larger `radius` when rooms cannot fit.** It expands the placement bounds, without enlarging templates or restricting players like the [world border](world-border.md).

```yaml
layout:
  start-template: my_gate
  default-size: medium
  sizes:
    small:
      min-rooms: 10
      max-rooms: 13
      radius: 240
      time-limit-seconds: 600
    medium:
      min-rooms: 14
      max-rooms: 18
      radius: 320
      time-limit-seconds: 900
  rooms:
    - my_hall
    - my_crypt
    - my_geode
  room-weights:
    my_hall: 3
    my_crypt: 1
  prefer-distinct-rooms: true
  avoid-adjacent-repeats: true
  minimum-depth: 3
  maximum-corridor-rise: 2
  loops:
    minimum: 1
    maximum: 2
    chance: 0.75
    minimum-distance: 3
    maximum-length: 32
  required-tags:
    geode: 1
  maximum-tags:
    geode: 2
  minimum-tag-depths:
    geode: 2
  minimum-tag-distances:
    geode: 3
```

### Common layout fields

| Field | Default or range | Description |
| --- | --- | --- |
| `start-template` | Required template ID | Must have one `start` point and not appear in `layout.rooms`. |
| `rooms` | Required, `1–512` unique IDs | Candidate templates. |
| `room-weights` | `1` each; `1–10000` | Weights for IDs already in `layout.rooms`. |
| `room-count` | Required without sizes; `2–72` | Fixed number of rooms. |
| `radius` | `768` when minimum rooms exceed `16`, else `192`; `96–2048` | Generation radius for fixed size. |
| Top-level `time-limit-seconds` | Required without sizes; `5–3600` | Time in seconds. |
| `sizes.<id>` | ID `[a-z0-9_-]{1,64}` | Exactly `min-rooms` (`2–72`), `max-rooms` (minimum to `72`), `radius` (`96–2048`), and `time-limit-seconds` (`5–3600`). |
| `default-size` | Required with sizes | ID from `sizes`. |
| `start-y` | `80` | `-56–311` for one floor or Jigsaw; `30–288` for multiple floors, with the bottom floor remaining at or above `-48` after shaft drops. |
| `prefer-distinct-rooms` | `false` | Prefer unused templates. |
| `avoid-adjacent-repeats` | `false` | Avoid identical templates in adjoining rooms. |
| `minimum-depth` | `0`; `0–minimum room count minus 1` | At least one room must be this many connections from the start along its shortest route. |
| `maximum-corridor-rise` | `0`; `0–6` blocks | Maximum vertical difference between corridor ends. |
| `loops` | Disabled | `minimum` from `0` to `maximum`, `maximum` from `0–12`, `chance` default `1.0`, `minimum-distance` from `2` to minimum room count, `maximum-length` from `0–64`. At `0`, open compatible adjacent same-floor doors without carving corridors. |
| `loops.connect-all-adjacent` | `false` | Requires `maximum-length: 0`. Connect all aligned, compatible opposing walk doors on the same floor. Respect tags, protected entries, depth, and spacing rules; ignore `maximum`, `chance`, and `minimum-distance`. |
| `required-tags` | Empty | Minimum count per tag, no greater than the minimum room count or corresponding `maximum-tags`. |
| `maximum-tags` | Empty | Maximum count per tag. |
| `minimum-tag-depths` | Empty | Minimum graph depth per tag, below minimum room count. |
| `minimum-tag-distances` | Empty | Minimum graph distance between rooms of the same tag, below minimum room count. |
| `district-tags` | Optional, `2–8` unique tags | IDs match `[a-z0-9_:-]{1,64}`; each must appear on a candidate or start room. |
| `shortcut-progress` | `0`; `0–16` | At a positive value, requires a single non-Jigsaw floor, minimum room count above `16`, `loops.minimum >= 1` and `loops.maximum-length >= 1`, and no greater than the objective room count `count`. |
| `size` | `7`; `0–20` | Jigsaw only: maximum main-pool depth before using fallback pieces. |
| `max_distance_from_center` | `128`; `1–2048` | Jigsaw only: maximum distance in blocks from the start center. |

Jigsaw cannot be combined with `layout.floors`, `layout.loops`, positive `layout.shortcut-progress` or `layout.maximum-corridor-rise`, `layout.district-tags`, or `layout.sub-dungeon`. Its `size` and `max_distance_from_center` keys are invalid without Jigsaw.

### A longer route or more ways through?

**`minimum-depth` sets how far the farthest room must be along its shortest route.** It counts room connections, not blocks, and does not designate an end room. All three maps have 18 rooms. With thresholds of 0, 8, and 9, the farthest rooms are 6, 8, and 9 hops away. A high threshold can leave the generator without a valid layout.

**Loops can build corridors or open existing doors.** The bottom left is a tree without loops. The middle uses `maximum-length: 32` to add real corridors (orange). For a compact Greyward-style block, use adjoining rooms with `maximum-length: 0` and `connect-all-adjacent: true`; the right map opens compatible adjacent doors without building corridors. `S` marks the start. To compare a profile using the [layout export](../rooms/tools-and-mcp.md), fix the seed, theme, size, and objective before changing one setting.

![Top row: increasing minimum depth. Bottom row: tree, physical corridor loops, and adjacent-door links](../../.gitbook/assets/map-guide-13-layout-topology.png)

### Place tagged rooms deliberately

The example requires two `relic` rooms and also caps them at two. `minimum-tag-depths.relic: 4` keeps each at least four hops from the start; `minimum-tag-distances.relic: 5` separates the pair, which ends up six hops apart. Gold rings mark relic rooms. Count connections along the route, not blocks in a straight line. `district-tags` favors neighboring rooms with the same label (teal market, purple mine) without drawing district boundaries.

![Generated map marking two relic rooms, their depth from the start, and the six-hop path between them](../../.gitbook/assets/map-guide-14-layout-tags.png)

### Add stairs within one floor

`maximum-corridor-rise` caps the height difference a matching corridor module can try, in blocks. At 0 there is no rise; 3 and 6 allow successively taller stairs. The cards show the largest measured link in each run. This is a cap, not a fixed slope or a floor-to-floor drop. Use matching 3×3 walk connectors, corridor modules, and an `@stairs` slot.

![Within-floor corridors with rise limits 0, 3, and 6, showing the measured staircase and range of room heights](../../.gitbook/assets/map-guide-15-layout-rise.png)

## Nested sub-dungeons (layout.sub-dungeon)

Attach underground branches below a normal single-floor map, such as Greyward's B1 sewers.

| Field | Required | Values |
| --- | --- | --- |
| `host-tag` | Yes | Must occur on a start or candidate room template. |
| `entry-room` | Yes | Entry template from `layout.rooms`. |
| `entry-connector` | Yes | Horizontal connector on the entry template that meets the host. |
| `rooms` | Yes | Nonempty candidate pool, all from `layout.rooms`. |
| `room-count` | Yes | `1–16` rooms per branch. |
| `min` and `max` | Yes | Relative box corners `[x, y, z]`, each axis `-256–256`. |
| `branches` | No | `1` by default, `1–3`. More than one starts at different hosts and joins below. |
| `waterway-junction-tag` | No | Enables a [waterway](../themes/corridors.md) between branches through one tagged junction. The pool needs at least one tagged junction and one untagged room. |

```yaml
layout:
  # ... Include every sewer template in the surface rooms list. ...
  sub-dungeon:
    host-tag: sewer_access
    entry-room: greyward_sewer_stairs
    entry-connector: street
    rooms:
      - greyward_sewer_sluice
      - greyward_sewer_basin
      - greyward_sewer_walkway
      - greyward_sewer_confluence   # Junction hall tagged sewer_junction
    room-count: 7
    branches: 2
    waterway-junction-tag: sewer_junction
    min: [-69, 0, -69]
    max: [69, 33, 69]
```

## Multiple floors (layout.floors and layout.descent)

Specify at least two floors top to bottom with IDs matching `[a-z0-9_:-]{1,64}`. The first uses `layout.start-template` and no `connection`. Each later floor needs `connection`, with `hub` allowed only on floor 2.

**Choose how players go downstairs.** A `sub-dungeon` can connect two surface hosts to joined sewer branches around junction `J`, without making the whole map multi-floor. A `shaft` uses one available door to reach a separate landing on the next floor. A `hub` uses several shafts from start room `S` to one lower hub `H`; configure `landings`, both floors' `quotas`, and `minimum-stacked-rooms` as well as the connection type.

![Architecture diagrams for two joined sewer branches, one shaft per floor, and multiple shafts into a shared hub](../../.gitbook/assets/map-guide-16-layout-architecture.png)

Multi-floor profiles require `layout.sizes` and `layout.descent`. Omit `layout.shortcut-progress` or set it to `0`. Set `layout.start-y` in `30–288` and keep the final base at or above `-48` after all drops. The largest `max-rooms × room-multiplier` plus rooms and shafts for the single-shaft floors must not exceed `144`. Every `layout.rooms` template must be used by a floor's `rooms`, a connection, or `layout.descent.staircase`.

### Shaft-only example

The first floor gets the whole size budget times `room-multiplier`, with no `quotas`. Every floor after it uses its own `room-count`.

```yaml
layout:
  start-template: tower_gate
  start-y: 180
  default-size: normal
  sizes:
    normal:
      min-rooms: 8
      max-rooms: 10
      radius: 256
      time-limit-seconds: 900
  descent:
    staircase: tower_stair_shaft
    top-connector: upper
    bottom-connector: lower
    min-distance: 2
    min-separation: 24
    room-multiplier: 1
    initial-rooms-per-floor: 4
    complete-in-background: true
  floors:
    floor_1:
      name: 'Floor 1 · Outer Hall'
      loot: tower_loot_t1
      encounter: tower_mobs_t1
      rooms: [tower_hall, tower_armory]
    floor_2:
      name: 'Floor 2 · Gallery'
      theme: tower_mid_theme
      loot: tower_loot_t2
      encounter: tower_mobs_t2
      bonus-rolls: 1
      mob-levels: 2
      clears-to-descend: 3
      connection:
        type: shaft
        entry-template: tower_f2_entry
      room-count: 8
      rooms: [tower_gallery, tower_barracks]
    floor_3:
      name: 'Floor 3 · Abyssal Throne'
      theme: tower_deep_theme
      loot: tower_loot_t3
      encounter: tower_mobs_t3
      bonus-rolls: 2
      mob-levels: 5
      connection:
        type: shaft
        entry-template: tower_f3_entry
        min-distance: 3
      room-count: 6
      rooms: [tower_sanctum, tower_vault]
```

### Two connected floors and deeper shafts

A floor-2 `hub` joins multiple shafts from the starting room. The two floors share the size budget by `quotas`. Floor 3 and later use `shaft`.

```yaml
layout:
  start-template: mossdeep_gate
  start-y: 200
  default-size: small
  sizes:
    small:
      min-rooms: 14
      max-rooms: 16
      radius: 312
      time-limit-seconds: 1080
  descent:
    staircase: mossdeep_descent
    top-connector: upper
    bottom-connector: lower
    min-distance: 2
    min-separation: 30
    room-multiplier: 2
    initial-rooms-per-floor: 4
    complete-in-background: true
  floors:
    canopy:
      name: '{lang:hud.floor-upper}'
      loot: mossdeep_satchel
      encounter: mossdeep_watch
      quotas:
        small: { min: 13, max: 16 }
      rooms: [mossdeep_mill, mossdeep_orchard]
    cavern:
      name: '{lang:hud.floor-lower}'
      theme: mossdeep_deep
      loot: mossdeep_deep_cache
      encounter: mossdeep_deep_watch
      bonus-rolls: 1
      mob-levels: 2
      connection:
        type: hub
        junction: mossdeep_junction
        landings:
          east: east
          west: west
        minimum-stacked-rooms: 4
      quotas:
        small: { min: 15, max: 18 }
      rooms: [mossdeep_shaft, mossdeep_geode]
    forge:
      name: '{lang:hud.floor-forge}'
      theme: mossdeep_forge
      loot: mossdeep_deep_cache
      encounter: mossdeep_deep_watch
      bonus-rolls: 1
      mob-levels: 2
      connection:
        type: shaft
        entry-template: mossdeep_forge_entry
      room-count: 10
      rooms: [mossdeep_air_header, mossdeep_billet_press]
```

### Descent defaults

| Field | Default or range | Description |
| --- | --- | --- |
| `staircase` | Required non-start template from `layout.rooms` | No POIs. Exactly two same-facing horizontal connectors aligned in X/Z and `36–60` blocks apart vertically. |
| `top-connector`, `bottom-connector` | Required different IDs | Upper and lower shaft connectors. |
| `min-distance` | `2` (`0–30`) | Minimum graph distance from floor entry to down door. |
| `min-separation` | `28` (`0–256`) | Minimum horizontal Manhattan distance between the incoming and outgoing access points; not applicable to the first floor without an incoming one. |
| `room-multiplier` | Required `1` or `2` | Multiplies the size budget for the first floor or coupled first two floors. |
| `initial-rooms-per-floor` | Required, `1–144` | Number of ordinary rooms to place at startup on each prebuilt floor. |
| `complete-in-background` | Required boolean | Place the remaining rooms asynchronously if true. |

### Common floor fields

| Field | Default or range | Description |
| --- | --- | --- |
| `rooms` | Required nonempty unique list | Ordinary rooms drawn from `layout.rooms`; exclude shafts, entry templates, and hubs. |
| `loot`, `encounter` | Required IDs | Floor's default chest and encounter tables. |
| `theme` | Run theme | Override for the floor. An explicitly set non-first-floor theme cannot repeat on other floors. |
| `name` | Floor ID | Display name; supports `{lang:...}`. |
| `bonus-rolls` | `0` (`0–9`) | Extra chest rolls. |
| `mob-levels` | `0` (`0–25`) | Extra levels for supporting spawn hooks. |
| `max-active-mobs`, `max-active-encounters` | `48` each (`1–48`) | Simultaneous caps on this floor. |
| `prebuild` | `true` on first and hub floors; otherwise `false` | Build initial rooms before play. |

### Connections (`connection`)

| Type | Field | Behavior |
| --- | --- | --- |
| `shaft` | `entry-template` | Required from `layout.rooms`. Exclude it from this floor's ordinary pool; do not reuse a shaft or hub. |
| `shaft` | `staircase`, `top-connector`, `bottom-connector` | Optional overrides of descent defaults. |
| `shaft` | `min-distance`, `min-separation` | Optional overrides (`0–30` and `0–256`). |
| `hub` (floor 2 only) | `junction` | Required hub from `layout.rooms`; cannot serve as an ordinary room, entry, or shaft. |
| `hub` (floor 2 only) | `landings` | Required map of at least two start-room horizontal connector IDs to hub connector IDs. Each room needs at least one additional connector for expansion. |
| `hub` (floor 2 only) | `minimum-stacked-rooms` | Required, `1–72` ordinary rooms on each floor overlapping the other in horizontal projection; shafts use `layout.descent`. |

### Room budgets, gates, and overrides

* With a hub, both first floors need `quotas.<size>.min` and `max`. Their minimum sum must be at most `min-rooms × multiplier` and maximum sum at least `max-rooms × multiplier`. The first floor minimum is at least `minimum-stacked-rooms + 1 + shaft count`; the hub minimum is at least `minimum-stacked-rooms + 1`. Each floor cap is `144`. The shared budget includes hub shafts.
* A shaft floor requires `room-count` (`2–64`), including its entrance but not its one incoming shaft. The first and hub floors do not use this field.
* Any intermediate floor may set `clears-to-descend` (`0–64`, default `0`), and `clear-tags` to count only matching rooms. First and last floors cannot use them.
* Shaft floors may override `maximum-corridor-rise` (`0–6`, default `0`), `required-tags`, and `loops`. Loop bounds are `0–max(0, room-count - 2)`, with `minimum-distance` at `2–room-count` and `maximum-length` at `1–64`. Zero-length loops and `connect-all-adjacent` are not supported there. First and hub floors share top-level settings.
* Keep `room-weights`, `maximum-tags`, `minimum-tag-depths`, `minimum-tag-distances`, `district-tags`, `prefer-distinct-rooms`, `avoid-adjacent-repeats`, and `minimum-depth` at top level.

{% hint style="info" %}
Reproducing a generated layout requires the same `seed` and content `revision`. Pack changes alter the revision, so the old seed can generate a different map.
{% endhint %}

## Jigsaw depth and distance limits

**Jigsaw `size` limits pool depth; `max_distance_from_center` limits where pieces fit.** At distance 32, the example fits only three main-pool pieces no matter whether size is 3 or 7. At distance 96, the chain reaches its configured depth and fits the orange fallback. The teal band is an X-axis slice of the three-dimensional limit.

![Jigsaw results for size 3 and 7 with max_distance_from_center 32 and 96](../../.gitbook/assets/map-guide-17-jigsaw-limits.png)
