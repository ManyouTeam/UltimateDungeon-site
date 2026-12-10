# 🃏 Bingo lines (`bingo`)

At startup, eligible `rules` are filtered by the run difficulty and the capacity of the generated layout. The seed determines the `size × size` rules drawn for the board. Complete `lines` rows, columns, or optional diagonals to finish. The board renders at startup, on progress changes, and on `/dungeon status`.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `size` | Integer or selector | Yes | `2–5` | Board side length, e.g. `3` for nine cells |
| `lines` | Integer or selector | Yes | `1–2*size + (diagonals ? 2 : 0)` | Required lines; checked against current size at load time and startup |
| `diagonals` | Boolean | No | `true` | Count the two diagonals |
| `rules` | Mapping | Yes | `4–64` rules | Candidate cells; see [Rules and feasibility checks](rules.md) |

{% hint style="info" %}
Startup filters out rules that fail the difficulty condition or whose map capacity is below the minimum `amount`. If fewer than `size × size` remain, the side becomes `floor(sqrt(eligible rule count))` and `lines` is clamped to the smaller board's maximum. Fewer than four eligible rules prevents the run from starting.
{% endhint %}

## Messages

Each cell renders as `<prefix><rule name> <current>/<target>`. Cells are joined by `cell-separator` and the result is passed to `row`. All keys are optional.

| Key | Default | Description |
| --- | --- | --- |
| `row` | None | Row template; omit to suppress rows. Supports `{row}`, `{lang:...}`, and run placeholders. |
| `cell-done-prefix` | `&a✓ ` | Prefix for completed cells |
| `cell-pending-prefix` | `&7` | Prefix for pending cells |
| `cell-separator` | ` &8\| ` | Cell separator within each row |

## Map requirements

Bingo needs no `"objective"` rooms or special POIs. For every allowed difficulty, the map and `rules.*.require`, `min-difficulty`, and `max-difficulty` must leave at least four feasible rules. For a 3×3 board, prepare at least 12 rules with varied activities. See [Rules and feasibility checks](rules.md) for runtime counting and preflight validation.

## YAML example

```yaml
id: mossdeep_delvers
type: bingo
name: '{lang:objectives.mossdeep_delvers.name}'
start-message: '&eComplete any &f{dungeon_target} &ebingo lines{dungeon_extract_hint}'
completion: extract
size:
  by-size:
    small: 2
    large: 3
  default: 3
lines: 1
diagonals: true
messages:
  row: '&8[&6Bingo&8] {row}'
  cell-done-prefix: '&a✓ '
  cell-pending-prefix: '&7'
  cell-separator: ' &8| '
rules:
  trail:
    trigger: on-room-discovered
    name: 'Discover rooms'
    amount: 3~5
    require:
      source: room
  pack:
    trigger: on-loot-open
    name: 'Open regular chests'
    amount: 2~4
    require:
      source: chest
    conditions:
      ordinary:
        type: event_source
        regular: true
  watch:
    trigger: on-mob-kill
    name: 'Kill regular guards'
    amount:
      '<=2': 3~4
      '3': 4~6
      '>=4': 6~8
    require:
      source: encounter
    conditions:
      ordinary:
        type: event_source
        regular: true
  clear_rooms:
    trigger: on-room-clear
    name: 'Clear rooms'
    amount: 2~3
    require:
      source: room
  drink_potion:
    trigger: on-item-consume
    name: 'Drink potions'
    amount: 1~2
    conditions:
      item:
        type: item_type
        materials:
          - POTION
```
