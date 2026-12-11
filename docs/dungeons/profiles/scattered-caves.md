# ⛏️ Scattered caves and mining

Use `layout.topology: scattered_cave` to scatter dungeon rooms in 3D through solid rock instead of connecting them on a flat corridor grid. Pair it with `block-interaction` to let players dig their own tunnels and build freely. The two systems are independent—you can run scattered caves without mining, or enable digging and building in traditional corridor layouts.

{% hint style="tip" %}
**Ready-to-play example profile**
The repository includes [Deep Rock Expedition](../../examples/profiles/deep_rock_expedition.yml), which reuses rooms, loot, and an objective from the Greyward pack. Copy it to `plugins/UltimateDungeon/general_configs/profiles/`, run `/dungeon reload`, then preview with `/dungeon template layout deep_rock_expedition 42` or start a run with `/dungeon start deep_rock_expedition`.
{% endhint %}

---

## Place caves in rock

Set `layout.topology: scattered_cave` and tune the 3D bounds, room spacing, and optional connecting passages under `layout.scattered`:

```yaml
layout:
  topology: scattered_cave
  start-template: greyward_gate
  start-y: 64
  room-count: 10
  rooms:
    - greyward_barricade
    - greyward_chapel
    - greyward_cistern
  scattered:
    bounds:
      radius: 80
      min-y: 12
      max-y: 84
    spacing:
      min-wall-thickness: 8
      max-neighbor-distance: 32
    max-attempts: 256
    connection:
      chance: 0.30
      max-corridor-length: 18
    depth-gradient:
      enabled: true
    cave-shell-hint: true

terrain: subterranean_deepslate
```

### `layout.scattered` reference

| Field | Type | Range / Default | Description |
| :--- | :--- | :--- | :--- |
| `bounds.radius` | Integer | `8–2048` | Horizontal scatter radius in blocks centered on `(0, start-y, 0)`. |
| `bounds.min-y` / `max-y` | Integer | `-56–310` / `min-y+1–311` | Inclusive vertical range. The entire entry room placed at `(0, layout.start-y, 0)` must fit inside these bounds. |
| `spacing.min-wall-thickness` | Integer | `1–128` (default `8`) | Minimum rock thickness between room bounding boxes. |
| `spacing.max-neighbor-distance` | Integer | `min-wall-thickness–256` (default `32`) | Maximum 3D separation between a newly placed room and an existing room. |
| `max-attempts` | Integer | `1–2048` (default `256`) | Maximum placement attempts per room. |
| `connection.chance` | Decimal | `0.0–1.0` | Probability of attempting a random connecting passage. `0` creates no random passages; even at `1`, passages require compatible connectors and unobstructed space. |
| `connection.max-corridor-length` | Integer | `0–128` | Maximum length in blocks for random connecting corridors. |
| `depth-gradient.enabled` | Boolean | `false` | Favors deeper placement for rooms tagged `objective`, `boss`, `ore`, or `high_value`. |
| `cave-shell-hint` | Boolean | `false` | Sparsely mixes cracked deepslate bricks into the two-block rock shell around caves to hint that a room is nearby while digging. |

### Terrain and multi-floor notes

* **Bundled underground terrain:** `terrain: subterranean_deepslate` fills `Y=4–112` with rock and seals the top and bottom with bedrock. Adjust both the terrain and `block-interaction.y-bounds` if you change the vertical range.
* **Connectors:** Unused connectors are sealed automatically, and room templates used in scattered layouts do not need connectors at all.
* **Multiple floors and topology limits:** Explicit shafts and floor gates in `layout.floors` are preserved regardless of `connection.chance`. Scattered cave layouts do not support `hub` connections, nested `sub-dungeon` layouts, or graph-distance constraints.

---

## Set the rules for digging and building

Configure `block-interaction` at the top level of a profile to control breaking, placing, buckets, explosions, and block drops:

```yaml
block-interaction:
  mode: SANDBOX
  drop-policy: TEMP_ONLY
  y-bounds:
    min: 4
    max: 112
  allow-tile-entity-place: false
  allow-water-bucket: true
  allow-lava-bucket: false
  allow-explosions: true
  allow-gravity-blocks: true
  break-blacklist: [OBSIDIAN, REINFORCED_DEEPSLATE]
  place-blacklist: [TNT, RESPAWN_ANCHOR, END_CRYSTAL]
```

### Interaction modes (`mode`)

| Mode | Editable area | Notes |
| :--- | :--- | :--- |
| `NONE` (default) | No free editing | Retains only room mechanics, harvestable veins, and eligible loot chests. |
| `TERRAIN_ONLY` | Outside reserved room volumes | Lets players dig and build through the surrounding rock while keeping room structures intact. |
| `SANDBOX` | Surrounding rock + room interiors | Allows editing inside rooms too. **Use `SANDBOX` if players must dig through the walls of a sealed template to enter it.** |

{% hint style="info" %}
**Game mode switching and mandatory protections**
* In `TERRAIN_ONLY` and `SANDBOX` runs, players who enter in Adventure mode automatically switch to Survival for the run and return to their original mode on exit.
* System blocks, protected POIs, locked gates, unready rooms plus a one-block buffer, and coordinates outside the world border or `y-bounds` remain protected. `protect-poi` and `protect-unready-rooms` are always enforced and cannot be disabled.
{% endhint %}

### Drop policies (`drop-policy`)

| Policy | Behavior |
| :--- | :--- |
| `NONE` (default) | Suppresses ordinary block item drops. |
| `WHITELIST` | Drops items only for block materials listed in `drop-whitelist`. |
| `VANILLA` | Keeps vanilla block drops and mining XP. |
| `TEMP_ONLY` | Marks drops for in-run use only. **Requires `isolated` or `limited_gear` inventory mode** to prevent exporting crafted materials. |

> Veins and chests always use their own configured reward tables regardless of `drop-policy`.

### Additional `block-interaction` fields

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `y-bounds.min` / `max` | Integer | Unbounded (`-2048–2047`) | Inclusive vertical range where block edits are permitted. |
| `break-whitelist` / `break-blacklist` | Material list | Empty | Controls breakable block materials. **A nonempty whitelist replaces the blacklist for player actions** (explosions still respect `break-blacklist`). |
| `place-whitelist` / `place-blacklist` | Material list | Empty | Controls placeable materials. A nonempty whitelist replaces the blacklist. |
| `drop-whitelist` | Material list | Empty | Block materials allowed to drop when `drop-policy: WHITELIST`. |
| `allow-tile-entity-place` | Boolean | `false` | Allows placing block entities (chests, furnaces, signs, etc.). |
| `allow-buckets` | Boolean | `false` | Shared default for both water and lava buckets. |
| `allow-water-bucket` / `allow-lava-bucket` | Boolean | Inherits `allow-buckets` | Individually controls water and lava bucket usage. |
| `allow-explosions` | Boolean | `false` | Allows explosive terrain damage (still respects `break-blacklist` and protected areas). |
| `allow-gravity-blocks` | Boolean | `true` | Allows gravity blocks such as sand and gravel to fall normally. |

---

## Tune loading and exploration

Scattered caves span larger 3D volumes without fixed corridors, so pair them with on-demand room building, open-tunnel combat, and cave navigation aids:

```yaml
layout:
  build-strategy:
    mode: PROXIMITY_ON_DEMAND
    trigger-radius: 36

combat:
  lock-mode: OPEN_SWARM

navigation:
  minimap-undiscovered: SIGNAL
  show-height-indicator: true
  compass-hud: true
  sonar:
    trigger: SNEAK_SWAP
    cooldown-seconds: 10
```

### 1. Room build strategy (`layout.build-strategy`)

Both strategies write blocks within the per-tick budget configured by `instances.block-writes-per-tick` in `config.yml`:

* **`PREBUILD_ALL`** (default for scattered caves): Builds every room before players enter, avoiding runtime construction delays.
* **`PROXIMITY_ON_DEMAND`**: Builds the entry room and direct neighbors first for faster startup, then prioritizes pending rooms once a player enters `trigger-radius` in 3D (`4–192`, default `36` blocks).

### 2. Combat lock mode (`combat.lock-mode`)

* **`CORRIDOR_BARRIER`** (default): Applies configured corridor barriers only in rooms connected by passages.
* **`OPEN_SWARM`**: Leaves room boundaries open so players can fight while retreating into their own tunnels.
* **`BOUNDARY_LOCK`**: Restricts leaving or digging outside the room boundary while an encounter is active.

### 3. Cave navigation and sonar (`navigation`)

| Field | Values / Range | Default | Description |
| :--- | :--- | :--- | :--- |
| `minimap-undiscovered` | `DEFAULT` / `HIDDEN` / `SIGNAL` / `OUTLINE` | `DEFAULT` | Controls undiscovered caves on the minimap: `HIDDEN` hides them, `SIGNAL` shows a center marker, and `OUTLINE` shows a rough silhouette. |
| `show-height-indicator` | Boolean | `false` | Marks whether undiscovered or target caves sit above or below the player. |
| `compass-hud` | Boolean | `false` | Displays direction, horizontal distance, and vertical offset toward the target. |
| `sonar.trigger` | `NONE` / `SNEAK_SWAP` | `NONE` | When set to `SNEAK_SWAP`, crouching and pressing swap hands (default `F`) sends a pulse toward the nearest unvisited cave. |
| `sonar.cooldown-seconds` | Integer (`1–3600`) | `10` | Cooldown between sonar pulses in seconds. |
