# 🛡️ Escort a scout (`escort`)

Right-click an objective beacon to summon an Allay scout and take its lead. Delivering it to any `extraction` POI adds `1` to the objective. Deliver `target` scouts to finish.

## Fields

See [Common top-level fields](README.md#common-top-level-fields). `completion` defaults to `extract`.

| Field | Type | Required | Range | Description |
| --- | --- | --- | --- | --- |
| `target` | Integer or selector | Yes | `1–16` | Number of scouts to escort |
| `poi-tag` | String | Yes | Nonempty; `[a-z0-9_:-]{1,64}` | Tag on the beacon's `altar` POI |

Do not configure `stages`.

## Escort mechanics

* The Allay spawns at the beacon's `accessPoint` and attaches to the interacting player, who sees `objective.escort-guide`. It cannot duplicate, pick up items, or despawn by distance. Its `messages.entity-name` stays visible and it appears on the minimap.
* The party can have only **one active scout**. Clicking another beacon or trying to take a scout held by an active teammate shows `objective.escort-busy`.
* If the lead breaks by distance or the handler becomes inactive, the scout stops following and stays where it is. Any active teammate within `6` blocks can right-click it to take the lead.
* Players cannot hurt the scout. Dungeon mobs within `6 × 3 × 6` blocks that lack a target can attack it.
* If the scout dies or becomes invalid, the escort state clears. Return to the original beacon to retry.
* Delivery succeeds when both the scout and its active handler are simultaneously within `4` blocks of an `extraction` POI. The scout is removed, the original beacon is marked complete, and progress increases by `1`.

## Messages

* `entity-name`: Required nonempty floating scout name; supports colors and `{lang:...}`.
* `poi-label`: Optional label above a beacon before its scout is delivered.
* `poi-done-label`: Optional label after delivery. Both beacon labels support `{lang:...}` and run placeholders such as `{dungeon_progress}` and `{dungeon_target}`.

## Map requirements

Include at least one non-start template tagged `"objective"`. Each objective template needs exactly one physical `altar` POI (`poi.block() != null`) that carries `poi-tag`. The start room may not contain a matching POI. The map also needs an `extraction` POI, typically in the start room or a planned portal room. The resolved `target` must be below the total room count and within `layout.maximum-tags.objective`.

## YAML example

```yaml
id: mossdeep_rescue
type: escort
name: '{lang:objectives.mossdeep_rescue.name}'
start-message: '&aFind &f{dungeon_target} &ascout beacons and escort the scouts to extraction{dungeon_extract_hint}'
completion: extract
poi-tag: scout_beacon
target: 1
messages:
  entity-name: '&bLost Glimmer Scout'
  poi-label: '&a✦ Right-click to summon and lead the scout'
  poi-done-label: '&7✓ Scout extracted safely'
```
