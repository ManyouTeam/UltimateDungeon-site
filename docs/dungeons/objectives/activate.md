# 🕯️ Activate altars (`activate`)

Find and right-click altar blocks in objective rooms. Activate `target` altars to meet the objective. This is the only objective that defaults to `completion: instant`; you can set it to `extract` instead.

## Fields

See [Common top-level fields](README.md#common-top-level-fields) for `id`, `type`, `name`, `start-message`, `completion`, `messages`, and `powers`.

| Field | Type | Required | Default or range | Description |
| --- | --- | --- | --- | --- |
| `target` | Integer or selector | Yes | `1–16` | Number of altars; supports `by-difficulty`, `by-size`, and `by-party-size` |
| `poi-tag` | String | No | `null`; `[a-z0-9_:-]{1,64}` | Required altar tag, or any physical altar POI in the objective room if omitted |

Do not configure `stages` for `activate`.

## Messages

`activate` adds no custom line to `/dungeon status`. With `instances.poi-labels: true`, it can display two optional labels. Both support `{lang:...}` and run placeholders such as `{dungeon_progress}`, `{dungeon_target}`, and `{dungeon_objective}`.

* `poi-label`: Above an unactivated altar.
* `poi-done-label`: Above an activated altar.

## Map requirements

Include at least one non-start template tagged `"objective"`. Each tagged template must contain exactly one `altar` POI with a physical block (`poi.block() != null`), and the configured `poi-tag` if present. Neither the start room nor untagged rooms may contain a matching POI. The resolved `target` must be less than the total room count and within `layout.maximum-tags.objective`.

## YAML example

```yaml
id: greyward_seals
type: activate
name: '{lang:pack-text.greyward_seals.name}'
start-message: '&eFind and activate &f{dungeon_target} &eseal altars{dungeon_extract_hint}'
completion: extract
poi-tag: greyward_seal
target:
  by-size:
    small: 3
    large: 4
  default: 3
messages:
  poi-label: '&6✦ Right-click to activate the seal altar'
  poi-done-label: '&7✓ Seal activated'
```
