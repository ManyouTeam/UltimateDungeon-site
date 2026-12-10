# 🔧 Repair controls in order (`repair`)

Right-click altar controls in the order listed in `stages`. Interacting with a later control does not advance progress. The message `objective.repair-order` uses `{stage}` to show the correct stage, starting at `1`.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `stages` | String list | Yes | `1–16` unique IDs matching `[a-z0-9_-]{1,64}` | Ordered stage tags. Only `repair` accepts `stages`. |
| `target` | Integer or selector | No | Defaults to the number of stages; `1–stages.size()` | Use only the first `target` stages. A selector must resolve within the stage count. |

Do not combine `stages` with `poi-tag`; the configuration will fail to load.

## Messages

`PoiDispatcher` chooses a label from the control's stage and the current progress. All three keys are optional and support the control's 1-based `{stage}`, `{lang:...}`, and run placeholders.

* `poi-label`: The stage to repair now.
* `poi-later-label`: A stage not yet available.
* `poi-done-label`: A repaired stage.

## Map requirements

Every one of the first `target` stages needs a non-start room template in the candidate pool. A stage room must have `"objective"` and exactly one tag from `stages`; its only matching physical `altar` POI (`poi.block() != null`) must carry that same stage tag. A room with a stage tag but no matching altar, or with multiple stage tags, fails validation. The resolved `target` must be below the total room count and within `layout.maximum-tags.objective`.

## YAML example

```yaml
id: mossdeep_pump_repair
type: repair
name: '{lang:objectives.mossdeep_pump_repair.name}'
start-message: '&eRepair &f{dungeon_target} &epump-station valves in order{dungeon_extract_hint}'
completion: extract
stages:
  - valve_intake
  - valve_filter
  - valve_main
  - valve_overdrive
target:
  by-difficulty:
    '<=2': 3
    '>=3': 4
messages:
  poi-label: '&a▶ Stage #{stage}: Right-click to open the valve'
  poi-later-label: '&c🔒 Stage #{stage}: Open the earlier valves first'
  poi-done-label: '&7✓ Stage #{stage}: Pipe connected'
```
