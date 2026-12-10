# ⚔️ Hunt marked guards (`hunt`)

Find marked `mob` POIs in objective rooms and defeat **all waves** at each point. Each cleared point adds `1` progress; clear `target` points to finish.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Range | Description |
| --- | --- | --- | --- | --- |
| `target` | Integer or selector | Yes | `1–16` | Marked encounters to clear |
| `poi-tag` | String | Yes | Nonempty; `[a-z0-9_:-]{1,64}` | Required tag on the marked `mob` POI |

Do not configure `stages`.

## Messages

The `mob` POI needs no physical block. If `instances.poi-labels: true`, optional `poi-label` appears before clearing the point, and `poi-done-label` appears after clearing all waves. Both support `{lang:...}` and run placeholders such as `{dungeon_progress}` and `{dungeon_target}`.

## Map requirements

Include at least one non-start template tagged `"objective"`. Each such room must contain exactly one `mob` POI carrying `poi-tag`; untagged rooms and the start room must contain no matches. The resolved `target` must be below the total room count and within `layout.maximum-tags.objective`. Do not use Peaceful difficulty in the server world, or encounter mobs cannot spawn correctly.

## YAML example

```yaml
id: mossdeep_warden_hunt
type: hunt
name: '{lang:objectives.mossdeep_warden_hunt.name}'
start-message: '&cClear &f{dungeon_target} &cmarked warden posts{dungeon_extract_hint}'
completion: extract
poi-tag: marked_warden
target:
  by-difficulty:
    '<=2': 2
    '>=3': 3
messages:
  poi-label: '&c⚔ Marked hunt location'
  poi-done-label: '&7✓ Hunt location cleared'
```
