# 🎯 Dungeon objectives

Files in `objectives/<objectiveId>.yml` define the run's main objective, point-of-interest (POI) matching, and completion conditions. A profile's `objective` can select one objective ID or draw from a weighted pool. Use `objective-pool` to filter candidates by difficulty and size.

## All 10 objective types

| `type` | What players do | Default `completion` | Requires an `"objective"` room | Reference |
| --- | --- | --- | --- | --- |
| `activate` | Right-click designated altar POIs | `instant` | Yes | [Activate altars](activate.md) |
| `recover` | Take relics from objective chests into their inventories | `extract` | Yes | [Recover relics](recover.md) |
| `repair` | Repair controls in `stages` order | `extract` | Yes | [Staged repairs](repair.md) |
| `escort` | Summon an Allay scout from a beacon and lead it to extraction | `extract` | Yes | [Escort a scout](escort.md) |
| `hunt` | Clear every encounter wave at marked spawn points | `extract` | Yes | [Hunt marked guards](hunt.md) |
| `bingo` | Complete lines on a randomly drawn board | `extract` | No | [Bingo](bingo.md) |
| `elixir` | Earn essence points by rules and submit them at a lodestone | `extract` | No | [Elixir](elixir.md) |
| `cake` | Follow distance and district clues to glowing cakes | `extract` | No | [Treasure trail](cake.md) |
| `scavenger` | Collect contract samples by opening chests or killing mobs | `extract` | No | [Scavenger contracts](scavenger.md) |
| `custom` | Write a single counter or several tasks with `powers` | `extract` | No | [Custom objectives](custom.md) |

See [Rules and feasibility checks](rules.md) for `bingo` and `elixir` rule syntax and validation.

## Common top-level fields

| Field | Type | Required | Default or validation | Description |
| --- | --- | --- | --- | --- |
| `id` | String | Yes | `[a-z0-9_:-]{1,64}` | Unique objective ID |
| `type` | String | Yes | One of the 10 types above | Objective behavior |
| `name` | String | Yes | Nonempty single line | Display name in the boss bar, HUD, and `/dungeon status`; supports `{lang:...}` |
| `start-message` | String | No | `""`; empty sends nothing | Intro sent to the party when the run starts; supports `{lang:...}` and run placeholders such as `{dungeon_target}`, `{dungeon_extract_hint}`, and `{dungeon_objective}` |
| `completion` | String | No | `instant` for `activate`, `extract` otherwise | `instant` settles the party's completion as soon as it meets the objective. `extract` makes successful extraction available after completion. |
| `messages` | Mapping | Depends on the type; `escort` requires `entity-name` | Empty | Interaction hints, POI labels, and `/dungeon status` templates. All values are strings; supports color codes, `{lang:...}`, and `{dungeon_*}`. |
| `powers` | Mapping | Required for `custom`, optional otherwise | None | [Run-level Power](../powers/README.md) active only in instances that select this objective |

{% hint style="info" %}
Objective Powers are run-scoped. They cannot use room-flow `on-flow-*` triggers or the chest-trap trigger `on-chest-trap`. All nine built-in types can use Power extensions, for example granting speed on `on-objective-progress`, without changing built-in gameplay or completion checks.
{% endhint %}

{% hint style="info" %}
The five POI objectives (`activate`, `recover`, `repair`, `escort`, `hunt`) use non-start room templates tagged `"objective"`. Each tagged room must contain exactly one matching POI; other rooms must contain none. The layout must have strictly more rooms than `target`. Where set, `target` cannot exceed `layout.maximum-tags.objective` or be lower than `layout.shortcut-progress`.
{% endhint %}

## Dynamic values (`ObjectiveSetting`)

* Dynamic selectors can use the run difficulty, profile size, and party size. They apply to `target` on `activate`, `recover`, `repair`, `escort`, `hunt`, `elixir`, `cake`, and single-counter `custom`; `size` and `lines` on `bingo`; and `draw` on `scavenger`. In a multi-task `custom` objective, `tasks.<ID>.target` accepts only fixed integers.
* `bingo` and `elixir` `rules.<ruleId>.amount` (`1–10000`) and `scavenger` `entries.<contractId>.amount` (`1–16`) support dynamic selectors and inclusive ranges such as `5~10`. The result is deterministic from the run seed, content revision, and rule or entry ID.
* Use optional `min-difficulty` (default `1`, at least `1`) and `max-difficulty` (unlimited by default, at least the minimum) on the same rules or entries to filter the candidate pool before drawing.

### Difficulty shorthand and combined conditions

When you only need difficulty, omit `by-difficulty` and put comparisons directly under the field. The first matching branch wins. Use `>=`, `<=`, `==`, `=`, `>`, or `<` followed by a nonnegative integer, or use a bare integer for an exact match. Join conditions with `;;` to require all of them: `'>=2 ;; <=4'` includes difficulties 2 through 4. An optional sibling `default` handles unmatched values.

```yaml
amount:
  '<=2': 3~5
  '>=3 ;; <=4': 5~7
  '>=5': 8~10
  default: 4
```

### Nested selectors

| Key | Matches | Branch syntax |
| --- | --- | --- |
| `by-difficulty` | Integer run difficulty | Comparisons and `;;`, for example `'<=2'` or `'>=3 ;; <=4'` |
| `by-size` | Size ID from `layout.sizes`; otherwise `fixed` | `[a-z0-9_-]{1,64}` |
| `by-party-size` | Number of players in the run | Comparisons and `;;` |
| `default` | No branch at this level matched | Sibling of the selector, with another selector or a leaf value |

Use only one selector at each level, plus optional `default`. Nest selectors rather than putting them side by side. The maximum nesting depth is **6**. Loading fails if any valid difficulty, size, and party-size combination has no matching branch or fallback.

```yaml
target:
  by-size:
    small: 3
    large:
      by-party-size:
        '<=2': 4
        '>=3 ;; <=4': 5
        '>=5': 6
  default: 4
```

### Percentage targets (`elixir` only)

Only `elixir.target` accepts a percentage (`(?:[1-9]|[1-9][0-9]|100)%`, or `1%` to `100%`). Use it as a fixed value or a selector leaf.

```yaml
target:
  by-difficulty:
    '<=2': '50%'
    '>=3': '70%'
```

The target is rounded up from the combined essence capacity of all eligible rules with `require` in the current layout: `ceil(capacity * percent / 100)`. The current difficulty must have at least one eligible rule with `require`.
