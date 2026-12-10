# 💎 Recover lost relics (`recover`)

An objective chest contains a run-bound relic made from an `ECHO_SHARD`. When opened, the chest puts it in center slot `13` if empty, or in the first empty slot. Chest-breaking quick looting drops the relic directly. Taking it into any active party member's inventory automatically advances progress.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `target` | Integer or selector | Yes | `1–16` | Relics to recover; supports `by-difficulty`, `by-size`, and `by-party-size` |
| `poi-tag` | String | No | `null`; `[a-z0-9_:-]{1,64}` | Required chest tag. Omit to match any physical `loot` POI in an objective room. |

Do not configure `stages`.

## Messages

* `relic-name`: Optional display name for the `ECHO_SHARD`. Defaults to the empty string. Supports colors and `{lang:...}`.
* `poi-label`: Optional hovering label before recovery.
* `poi-done-label`: Optional hovering label after the relic is counted. Both labels support `{lang:...}` and run placeholders including `{dungeon_progress}` and `{dungeon_target}`.

## Map requirements

Include at least one non-start template tagged `"objective"`. Each such template needs exactly one `loot` POI with a physical chest block (`poi.block() != null`) and the configured `poi-tag`, if present. The start room and untagged rooms must contain no matching POI. The resolved `target` must be below the total room count and within `layout.maximum-tags.objective`.

## YAML example

```yaml
id: mossdeep_relics
type: recover
name: '{lang:objectives.mossdeep_relics.name}'
start-message: '&bRecover &f{dungeon_target} &becho relics from the objective chests{dungeon_extract_hint}'
completion: extract
poi-tag: archive_relic
target:
  by-difficulty:
    '<=2': 2
    '>=3': 3
messages:
  relic-name: '&b✦ Mossdeep Echo Core'
  poi-label: '&b✦ Relic Chest'
  poi-done-label: '&7✓ Relic recovered'
```
