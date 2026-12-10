# 🎂 Follow the cake trail (`cake`)

At startup, choose `target` eligible physical POIs in different non-start rooms. One glowing `CAKE` `ItemDisplay` is active at a time. Startup, progress updates, and `/dungeon status` provide the next cake's district and horizontal distance. Right-click a cake to collect it and reveal the next. Find `target` cakes to finish.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `target` | Integer or selector | Yes | `1–64` | Number of cakes to find in sequence |
| `marker-tag` | String | No | `null` | Restrict candidate physical `loot` or `altar` POIs to this tag |

## Messages

* `marker-label`: Optional label over the active cake. Moves with the next cake. Supports `{lang:...}` and run placeholders such as `{dungeon_progress}` and `{dungeon_target}`.
* `trail`: Optional but recommended clue at startup, after each cake, and on `/dungeon status` while cakes remain. Supports `{area}`, `{distance}` (rounded horizontal distance in blocks to the cake's center), `{lang:...}`, and run placeholders.

For `{area}`, the plugin chooses the first room tag in alphabetical order that appears in `layout.district-tags`. Its display name comes from `district-names` and supports `{lang:...}`. If no district tag matches, use the run's theme ID with underscores replaced by spaces.

## Map requirements

No `"objective"` tag is needed. The draw takes at most one point per non-start room. At least `target` different non-start rooms must each have an eligible physical `loot` or `altar` POI (`poi.block() != null`), with `marker-tag` if configured. POIs used by special rooms (`spawns`, `controls`, `reward`) or events (`control`, `reward`, `room_event_anchor`, `room_event_reward`) are excluded. If too few rooms qualify, startup fails.

## YAML example

```yaml
id: mossdeep_trail
type: cake
name: '{lang:objectives.mossdeep_trail.name}'
start-message: '&eFollow the clues to find &f{dungeon_target} &ehidden cakes in order. Use /dungeon status to check the distance.{dungeon_extract_hint}'
completion: extract
target:
  by-size:
    small: 2
    large: 4
  default: 3
messages:
  marker-label: '&d🎂 Right-click to pick up the hidden cake'
  trail: '&7The next cake is in &f{area}&7, about &e{distance} &7blocks away horizontally'
```
