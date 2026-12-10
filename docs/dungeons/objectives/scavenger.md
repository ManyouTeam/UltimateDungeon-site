# 🎒 Scavenger contracts (`scavenger`)

At startup, filter `entries` by difficulty and draw up to `draw` contracts that can be fulfilled independently. Bipartite matching reserves nonoverlapping chest or mob POIs, then assigns additional matching points of the same source as backups. The run's `target` is the sum of selected `amount` values.

* **`source: chest`:** Opening or quick-looting a bound chest produces a marked sample of the configured material. The chest prefers slot `13`. Taking the sample into an active player inventory counts it.
* **`source: kill`:** Clearing all waves at a bound `mob` POI counts one sample. Peaceful worlds skip kill contracts when drawing the pool.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Range | Description |
| --- | --- | --- | --- | --- |
| `draw` | Integer or selector | Yes | `1–min(16, number of entries)` | Maximum contract types selected per run |
| `entries` | Mapping | Yes | `1–64`; IDs match `[a-z0-9_:-]{1,64}` | Contract pool |

### Entry fields (`entries.<contractId>.*`)

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `name` | String | Yes | Nonempty | Sample item name and `{item}` in status. Supports `{lang:...}`. |
| `hint` | String | Yes | Nonempty | Source or district clue for `{hint}`. Supports `{lang:...}`. |
| `material` | String | Yes | Valid, non-air Bukkit `Material` | Sample material, e.g. `AMETHYST_SHARD` or `COPPER_INGOT` |
| `amount` | Integer, range, or selector | Yes | `1–16` | Items required; accepts inclusive `min~max`. Capped by available independent points. |
| `source` | String | Yes | `chest` or `kill` | Bind a `loot` POI or `mob` POI, respectively. |
| `room-tag` | String | No | `null` | Limit sources to tagged rooms. |
| `table` | String | No | `null` | Effective loot table ID for a chest, or encounter table ID for a kill. |
| `min-difficulty` | Integer | No | `1`; at least `1` | Minimum eligible difficulty |
| `max-difficulty` | Integer | No | Unlimited; at least `min-difficulty` | Maximum eligible difficulty |

## Messages

* `line`: Optional but recommended per-contract line at startup, on progress, and on `/dungeon status`. Supports `{item}`, `{hint}`, `{found}`, `{needed}`, `{lang:...}`, and run placeholders.
* `cache-label`: Optional floating label above chests for unfinished `source: chest` contracts. The normal label returns once the contract is satisfied or the chest has been counted. Supports `{item}`, `{lang:...}`, and run placeholders.

## Map requirements

No `"objective"` tag is needed. Sources come from ordinary measurable POIs in non-start rooms that are not used by special rooms or events. For every allowed difficulty, at least one entry must pass the difficulty filters. The generated map must have a contract with enough independent sources for its minimum `amount`, or the run cannot start. For `room-tag` or `table` filters, make sure matching rooms and bindings generate reliably and there are enough distinct sources when multiple contracts are drawn.

## YAML example

```yaml
id: mossdeep_commission
type: scavenger
name: '{lang:objectives.mossdeep_commission.name}'
start-message: '&eCollect all &f{dungeon_target} &edungeon samples on the contract list{dungeon_extract_hint}'
completion: extract
draw:
  by-size:
    small: 2
    large: 3
  default: 2
messages:
  line: '&7• {item} &f({found}/{needed}) &8— {hint}'
  cache-label: '&e✦ Contract sample chest: {item}'
entries:
  shard:
    name: '{lang:mossdeep.shard}'
    hint: 'Geode room chest'
    material: AMETHYST_SHARD
    amount: 1~2
    source: chest
    room-tag: geode
    table: mossdeep_vein
  wheel:
    name: '{lang:mossdeep.wheel}'
    hint: 'Watermill chest'
    material: COPPER_INGOT
    amount: 1
    source: chest
    room-tag: mill
  badge:
    name: '{lang:mossdeep.badge}'
    hint: 'Mine shaft guards'
    material: IRON_NUGGET
    amount:
      '<=2': 1
      '>=3': 1~2
    source: kill
    room-tag: shaft
    min-difficulty: 2
```
