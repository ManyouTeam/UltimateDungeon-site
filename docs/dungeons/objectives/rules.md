# 📜 Rules and feasibility checks (`rules`)

`bingo` needs **4–64** rules and `elixir` needs **1–64**. Both use `rules.<ruleId>` with IDs matching `[a-z0-9_:-]{1,64}`.

Rules have two independent layers. Runtime settings (`name`, `trigger`, `conditions`, `amount`, `distinct`, and the difficulty bounds) determine which events score and how. `require.*` only scans the generated map before play to check the resources available and measure capacity.

{% hint style="warning" %}
`require: { source: chest, table: mossdeep_vein }` checks the map for `mossdeep_vein` chests. Without runtime `conditions`, opening **any** chest can still score. Conversely, conditions without `require` do not check for layout resources; a generated objective may be impossible, and the rule contributes nothing to an elixir percentage's capacity. Omit `require` for open-ended actions such as drinking a potion or holding a position.
{% endhint %}

## Runtime scoring

Unlisted keys fail validation. In addition to `require`, a rule accepts:

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `name` | String | No | Rule ID | Single-line board or source name; supports `{lang:...}`. |
| `trigger` | String | Yes | Run-level trigger | Only active rules listen to events. |
| `conditions` | Mapping | No | None | All Power conditions must pass. |
| `amount` | Integer, range, or selector | Yes | `1–10000` | Bingo: total events required. Elixir: points earned per event. Supports inclusive `min~max`. |
| `distinct` | String | No | `null` | With `room` or `floor`, score this rule at most once per room instance or floor. |
| `min-difficulty` | Integer | No | `1`; at least `1` | Minimum difficulty for the candidate pool |
| `max-difficulty` | Integer | No | Unlimited; at least `min-difficulty` | Maximum candidate difficulty |

Use ordinary run triggers such as `on-room-discovered`, `on-loot-open`, `on-mob-kill`, `on-room-clear`, `on-floor-enter`, `on-vein-harvest`, `on-altar-interact`, `on-room-event-complete`, `on-item-consume`, and `on-run-tick`. See [Powers](../powers/README.md). Do not use `on-objective-progress`, `on-run-complete`, `on-run-fail`, `on-flow-*`, or `on-chest-trap`.

### Advance a rule from another Power

Use `advance_objective` from a room event or another mechanism:

```yaml
abilities:
  push_rule:
    type: advance_objective
    rule: my_rule_id
    amount: 1   # Optional positive integer >= 1; default 1
```

With `rule`, omit `task` and `mode`. Do not run it on `on-objective-progress`.

## Preflight capacity (`require`)

`ObjectiveLayoutScanner` reads this optional mapping once during startup. It accepts only these five keys:

| Field | Type | Required | Range or default | Description |
| --- | --- | --- | --- | --- |
| `source` | String | Yes | See table below | Resource type to count |
| `room-tag` | String | No | `null` or `[a-z0-9_:-]{1,64}` | Count resources in matching rooms. |
| `table` | String | No | `null` or `[a-z0-9_:-]{1,64}` | Resource ID; forbidden for `room` and `floor`. |
| `floor` | String | No | `null` or `[a-z0-9_:-]{1,64}` | Count only resources on the named floor. |
| `min` | Integer | No | Implicit `0`; explicit `1–10000` | Minimum capacity threshold |

| `source` | Resources | Default capacity per resource | `table` |
| --- | --- | --- | --- |
| `room` | Non-start rooms | `1` | Forbidden |
| `chest` | Ordinary physical `loot` POIs outside the start room, excluding those used by events, special rooms, or markers | Party size for personal chests; `1` for shared chests | Effective loot table ID |
| `encounter` | Ordinary `mob` POIs outside the start room; zero on Peaceful | Spawn count at the point × waves | Effective encounter table ID |
| `vein` | Ordinary physical `vein` POIs outside the start room | `1` | Effective loot table ID |
| `altar` | Ordinary physical `altar` POIs outside the start room, excluding `room_event_anchor` and `room_event_reward` | `1` | Altar POI ID |
| `room-event` | Random room events assigned to the run | `1` | Room event definition ID |
| `floor` | Nonempty floors | Count distinct floors | Forbidden |

### How capacity affects scoring targets

* Capacity counts distinct floors if `source: floor` or `distinct: floor`; distinct room instances if `distinct: room`; otherwise sum the default units.
* **Bingo without `min`:** Capacity must reach `amount.min`, and the drawn target is capped at `min(amount.max, map capacity)`.
* **Bingo with explicit `min`:** Capacity must reach `min`, but does not cap the target. Use `min: 1` when you only need the `forge` floor to exist, such as a 15-second hold or killing any mob on that floor.
* **Elixir:** A measured rule activates only if capacity reaches `min > 0 ? min : 1`. Its contribution to the run's measurable total is capacity × points per trigger.

## Examples

```yaml
rules:
  # 1. At runtime filter by table ID and regular source; at startup check the matching chest capacity.
  stash:
    name: 'Open vein chests'
    trigger: on-loot-open
    amount: 1~2
    conditions:
      ordinary:
        type: event_source
        regular: true
        id: mossdeep_vein
    require:
      source: chest
      table: mossdeep_vein

  # 2. Scale by difficulty; count ordinary kills on this floor and scan its encounter capacity.
  kill_in_forge:
    name: 'Kill guards on the forge floor'
    trigger: on-mob-kill
    min-difficulty: 2
    max-difficulty: 6
    amount:
      '<=2': 3~5
      '>=3 ;; <=4': 5~7
      '>=5': 8~10
    conditions:
      in_floor:
        type: run_floor
        floor: forge
      ordinary:
        type: event_source
        regular: true
    require:
      source: encounter
      floor: forge

  # 3. Require forge to exist without capping the 10-event hold at one floor.
  hold_forge:
    name: 'Hold the forge floor for 10 seconds'
    trigger: on-run-tick
    amount: 10
    conditions:
      in_floor:
        type: run_floor
        floor: forge
    require:
      source: floor
      floor: forge
      min: 1

  # 4. Count this rule once per floor (distinct: floor).
  reach_cavern:
    name: 'Reach the cavern floor'
    trigger: on-floor-enter
    amount: 1
    distinct: floor
    conditions:
      floor:
        type: run_floor
        floor: cavern
    require:
      source: floor
      floor: cavern
```
