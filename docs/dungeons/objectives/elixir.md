# 🧪 Collect essence (`elixir`)

Earn essence points from events configured in `rules`. At startup, a glowing `LODESTONE` `ItemDisplay` appears above one selected physical POI. After earning `target` points, right-click the lodestone to submit them and complete the objective.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `target` | Integer, percentage, or selector | Yes | `1–100000` or `1%–100%` | Points required. A percentage rounds up from the run's total measurable essence capacity. |
| `marker-tag` | String | No | `null` | Restrict the submission marker to physical `loot` or `altar` POIs with this tag; omit to use any eligible one. |
| `rules` | Mapping | Yes | `1–64` rules | [Essence sources](rules.md). `amount` is the points earned per event. |

A percentage target requires at least one eligible `require` rule at the current difficulty. If all active sources use `require`, a fixed target above the measured map capacity is lowered to that capacity. If any active source is open-ended (no `require`), the fixed target is unchanged. Points alone do not finish the objective: right-click the lodestone to set `submitted = true`.

## Messages

Elixir does not send a status message on every points change. All keys are optional and support `{lang:...}` and run placeholders.

| Key | When it appears | Extra context |
| --- | --- | --- |
| `marker-label` | Above the lodestone before submission | Use `{dungeon_progress}` and `{dungeon_target}` for progress. |
| `insufficient` | A player clicks the lodestone without enough points | Use the same progress placeholders. |
| `submitted` | A player submits the required points | — |
| `source` | Once for each active source at startup or on `/dungeon status` | `{source}` name and `{amount}` points per event |
| `location` | At startup or on `/dungeon status` before submission | `{x}`, `{y}`, `{z}` integer marker coordinates |

## Map requirements

No `"objective"` tag is needed. At least one non-start room must have a physical `loot` or `altar` POI (`poi.block() != null`), with `marker-tag` if configured. POIs occupied by the start room, special rooms (`spawns`, `controls`, `reward`), or events (`control`, `reward`, `room_event_anchor`, `room_event_reward`) are ineligible. The chosen marker is removed from the capacity scan. The plugin favors candidates that reduce capacity least, and the measurable essence total must still exceed zero.

## YAML example

```yaml
id: mossdeep_resonance
type: elixir
name: '{lang:objectives.mossdeep_resonance.name}'
start-message: '&dCollect &f{dungeon_target} &dresonant essence and submit it at the lodestone{dungeon_extract_hint}'
completion: extract
target:
  by-difficulty:
    '<=2': '55%'
    '>=3': '70%'
messages:
  marker-label: '&d✦ Resonance Lodestone (right-click to submit essence)'
  insufficient: '&cYou need {dungeon_target} essence. You have {dungeon_progress}.'
  submitted: '&a✦ Essence submitted. Head to extraction.'
  source: '&7• {source}: &f+{amount}'
  location: '&7Resonance lodestone: &f{x}, {y}, {z}'
rules:
  explore:
    trigger: on-room-discovered
    name: 'Discover new rooms'
    amount: 1
    require:
      source: room
  loot:
    trigger: on-loot-open
    name: 'Open regular chests'
    amount: 2
    require:
      source: chest
    conditions:
      ordinary:
        type: event_source
        regular: true
  kill:
    trigger: on-mob-kill
    name: 'Kill regular guards'
    amount: 1
    require:
      source: encounter
    conditions:
      ordinary:
        type: event_source
        regular: true
```
