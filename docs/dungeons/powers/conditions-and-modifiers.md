# ✅ Selectors, conditions, and event modifiers

This reference covers entity, item, and location selectors, all **20 conditions**, and all **5 event modifiers**.

## Selectors

Entity selector keys (`target`, `source`, `owner`, `state-target`, `direction-source`, and `item-holder`) are case-insensitive:

| Role | Meaning |
| --- | --- |
| `PLAYER` | Player associated with the dungeon event |
| `SOURCE` | Initiator, such as the attacker or triggering player |
| `TARGET` | Affected entity, such as the hit player or current `nearby_entities` candidate |
| `SKILL` | Intermediate entity, such as a projectile; empty if absent |

For `match_item`:

| Selector | Meaning |
| --- | --- |
| `CONTEXT` | Event item if present, otherwise holder's main hand |
| `TRIGGER_ITEM` / `COUNTED_ITEM` | Event item only; empty if absent |
| `MAIN_HAND` / `OFF_HAND` | Holder's main/off hand |
| `HELMET` / `CHESTPLATE` / `LEGGINGS` / `BOOTS` | One armor slot |
| `ARMOR` | All four armor slots |
| `ALL_EQUIPMENT` | Both hands and all four armor slots |

`nearby_entities`, `particle`, `potion_cloud`, and `sound` accept either a `location` string or a mapping:

| Field | Default | Rules |
| --- | --- | --- |
| `location.target` or `location` | `CONTEXT` | `CONTEXT` uses event location then player; also `PLAYER`, `SOURCE`, `SKILL`, `TARGET`, `LOOK` (ahead of source), and `ROOM` (room POI, only in `on-flow-*`). |
| `location.anchor` | Interacted point or primary anchor | POI ID, only for `ROOM` in a room flow. |
| `distance` or `location.distance` | `1.0` | `LOOK` only; `0–24` blocks along the view vector. |
| `offset` or `location.offset` | `{x: 0, y: 0, z: 0}` | Each axis `-24–24`; within the location map, `offset-x/y/z` also works. |

```yaml
# Form 1: location map with offset or offset-x/y/z
location:
  target: ROOM
  anchor: altar_core
  offset-y: 1.2

# Form 2: location string with top-level distance/offset
location: LOOK
distance: 2.5
offset:
  x: 0.0
  y: 0.5
  z: 0.0
```

At the top level of `particle`, `offset-x/y/z` controls particle spread, `0–8`, not the center. Move the center with an `offset` map or offsets inside `location`.

## Conditions

Named entries under `conditions` at trigger, ability, or modifier level are ANDed by default. Maximum depth: **4 levels**; maximum width: **16 entries per level**. Each entry requires `type`, accepts `not: true` to invert it (default false), and accepts `meet-message` / `not-meet-message` (both empty by default).

| Type | Fields | Test |
| --- | --- | --- |
| `any` | Required `conditions` | At least one child passes. |
| `not` | Required `conditions` | Children are not all true. |
| `random` | `value`, `0–1`, default `0` | Probability of passing; `0.25` means 25%. |
| `health` | `target` default `PLAYER`; `mode` `CURRENT` (default) or `MAX`; `min`/`max`/`value` `0–2048`; `compare` `>`, `>=`, `<`, `<=`, `=`, `!=` | Current or maximum health in a range or comparison. |
| `health_percent` | `target` default `SOURCE`; `min`/`max` `0–100`, default `0`/`100`; `min-max-health`/`max-max-health` `0–2048` | Current health percent, optionally constrained by maximum health. |
| `has_potion` | `target` default `TARGET`, required `potions`, `require-min-effects` `1–32` (default `1`) | At least N matching potion effects. Accepts IDs and `ALL`, `BENEFICIAL`, `HARMFUL`, `NEUTRAL`. |
| `distance` | `source` default `SOURCE`; `target` default `TARGET`; `min`/`max`/`value` `0–2048`; `compare` | Straight-line 3D distance in the same world. |
| `match_entity` | `target` default `TARGET`; required `match` map | [Entity rules](../../format/match-format.md#entity-rules). |
| `match_item` | `item` string or `{selector, holder}`, default `CONTEXT`; `item-holder` default `TARGET`; required `match` map | [Item rules](../../format/match-format.md#item-rules) for the chosen slot or event item. |
| `damage_cause` | `cause` or `causes` list | Bukkit `DamageCause` for `on-encounter-damage`, e.g. `ENTITY_ATTACK`, `PROJECTILE`, `FIRE`. |
| `state_value` | `key`, `scope` (`POWER`/`RUN`/`PLAYER`/`PERSISTENT`), `owner` default `SOURCE`, `state-target` default `TARGET`, Boolean `per-target`, `min`/`max`/`value` `-1000000–1000000`, `compare` | Compare a number written by `state`. |
| `pressure` | `min`/`max` `0–3` (default `0`/`3`, min ≤ max), `visited-rooms` `0–10000` (default `0`) | Elapsed-time quartile and minimum explored-room count. |
| `objective_progress` | `min` default `0`, `max` default objective target (both ≥0); Boolean `ready`; `task` | Progress range or readiness; checks just that custom task if specified. |
| `run_floor` | `floor` or `floors` list | Event room's floor, or the player's current floor when no event room exists. |
| `event_source` | `id` and/or Boolean `regular` | Matches loot table, encounter, altar POI, or room-event ID. `regular: true` excludes reserved rewards and extra Power summons. |
| `item_type` | Required `materials` list | Bukkit material of the event item, not arbitrary inventory contents. |
| `encounter_kill` | `encounter` and/or namespaced `mob-type` | Only `on-mob-kill`; both must match if supplied. |
| `room_tag` | Required `tag` | The event room, or player's current room, has the tag. |
| `run_state` | `state` enum and/or `status` | Run state such as `RUNNING` or custom status from `room_control: STATUS`. |
| `room_check` | `checks` (`1–8`, each invertible with `!`) and/or `block` (`{anchor, data}`) | Only `on-flow-*`; all supplied checks and block match must pass. |

### Room check keywords

| Check | True when |
| --- | --- |
| `stage:<name>` | Current event stage matches. Name: `[a-z0-9_-]{1,32}`; e.g. `stage:armed` or `!stage:complete`. |
| `occupied` | At least one online active player is in the room. |
| `empty-grace` | Room empty for more than 4 seconds. |
| `active-player` | Triggering player is `ParticipantState.ACTIVE`. |
| `peaceful` | Instance world is `PEACEFUL`. |
| `ready` | Ready time from `room_timer(ready: true)` has arrived. |
| `expired` | Deadline from `room_timer(ready: false)` has passed. |
| `next-point` | Current interaction is the next `controls`/`shuffle` point. |
| `first-step` | Current sequence progress is zero. |
| `sequence-complete` | Progress has reached the number of control points. |
| `own-encounter` | This `on-flow-kill` belongs to the event's own `room_spawn` encounter. |
| `normal-encounter` | Kill belongs to a regular room spawn, not a hunt or event spawn. |
| `encounter-finished` | The event's dedicated encounter groups are defeated. |
| `room-encounters-finished` | All encounter groups in this room are defeated. |
| `kill-target` | `kills` has reached the configured `kill-target`. |
| `visits` | All special-room `requires-visits` tags are satisfied. |

For a push-block puzzle, check that a non-container block has reached the anchor:

```yaml
conditions:
  crate_placed:
    type: room_check
    checks:
      - 'stage:solving'
    block:
      anchor: goal_tile
      data: 'minecraft:emerald_block'
```

## Event modifiers

Modifiers update the result before the event settles, in YAML order. Each requires `type` and `value` (normally `-100–100`). `operation` defaults to `SET`; also supports `ADD`, `SUBTRACT`, `MULTIPLY`, `DIVIDE` (zero divisor leaves the value unchanged), `MIN`, and `MAX`. Optional `conditions` must all pass; `random` defaults to `1.0` (`0–1`), and `cooldown` to `0.0` seconds (`0–600`).

| Type | Allowed trigger | Result |
| --- | --- | --- |
| `damage` | `on-encounter-damage` | Final damage ≥0; also accepts a [formula](../../format/math-calculate-format.md) with `{original}`, `{level}`, `{source_health}`, `{source_max_health}`, or `{source_missing_health_percent}`. |
| `heal` | `on-regain-health` | Health restored ≥0. |
| `food` | `on-food-level-change` | Resulting food level `0–20`. |
| `experience` | `on-experience-change` | Nonnegative integer XP gained. |
| `item_damage` | `on-item-damage` | Nonnegative integer durability loss on this use. |

```yaml
on-encounter-damage:
  modifiers:
    berserk_strike:
      type: damage
      operation: MULTIPLY
      value: '1 + floor({source_missing_health_percent} / 10) * 0.05'
      random: 1.0
      cooldown: 0
      conditions:
        low_hp:
          type: health_percent
          target: SOURCE
          max: 60
```

See [Power execution order](README.md), [triggers](triggers.md), [general abilities](abilities.md), [room abilities](room-abilities.md), and [advanced room abilities](room-advanced-abilities.md).
