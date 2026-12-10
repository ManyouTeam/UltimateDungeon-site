# ⚔️ Encounter spawn tables

Store encounters in `encounters/<id>.yml`. Reference them from profile `encounter`, `layout.floors.<floor>.encounter`, `room-bindings`, `room_events`, `special-rooms`, and the `spawn_encounter` Power.

```yaml
# encounters/mossdeep_deep_watch.yml
id: mossdeep_deep_watch
provider: vanilla
quality-profile: default
count: 3
scale-count: true
waves: 2
interval-seconds: 8
level: 3
activation-radius: 18
spawn-radius: 2
player-clearance: 3
mobs:
  crypt_guard: 4
  'entity:furnace_warden': 2
  'minecraft:skeleton': 2
guaranteed-mobs:
  '1': 'entity:furnace_warden'
  '2': crypt_boss
```

## Fields

| Field | Type | Default | Values |
| --- | --- | --- | --- |
| `id` | String | Required | Unique ID matching `[a-z0-9_:-]{1,64}` |
| `provider` | String | `vanilla` | `vanilla` or `mythicmobs` for IDs that do not resolve as custom mobs. |
| `quality-profile` | String | `default` | [Mob quality profile](mob-qualities.md) from `mob_qualities/<ID>.yml` |
| `quality-weights` | Mapping | Interpolate profile weights | Quality ID to integer `0–10000`. Overrides disable depth interpolation for the listed qualities. Total weight must be positive at both ends. |
| `count` | Integer | Required | Base number per wave and point, `1–8`. |
| `scale-count` | Boolean | `true` | When enabled, use `clamp(count + difficulty - 1 + extraMobs, 1, 8)`. Otherwise spawn exactly `count`. |
| `mobs` | Weighted mapping | Required | `1–32` mob IDs with weights `1–10000`. |
| `waves` | Integer | `1` | `1–8` waves. |
| `guaranteed-mobs` | Mapping | Empty | A quoted wave number from `'1'` through `waves` maps to one guaranteed mob, e.g. a boss or elite. |
| `interval-seconds` | Integer | `8` | `1–300` seconds between waves. |
| `level` | Integer | `1` | Base MythicMobs or scaling level (`1–100`). Floor `mob-levels` and affix `levels` are added at runtime. |
| `activation-radius` | Integer | `0` | Blocks from a `mob` POI, `0–64`. `0` uses default room or proximity activation. |
| `spawn-radius` | Integer | `0` | Horizontal spread around the POI, `0–6` blocks. |
| `player-clearance` | Integer | `0` | Minimum spawn distance from players, `0–12` blocks. |

## Quality examples

### Multi-wave arena raid (`greyward_arena_raid.yml`)

Use `quality-profile: greyward_mobs` for single-floor scaling, two ordinary mobs per wave, and guaranteed elites and ravagers in specified waves.

```yaml
id: greyward_arena_raid
quality-profile: greyward_mobs
count: 2
scale-count: false
waves: 5
interval-seconds: 5
spawn-radius: 4
player-clearance: 4
mobs:
  'entity:greyward_crossbowman': 3
  'entity:greyward_vindicator': 2
guaranteed-mobs:
  '1': 'entity:greyward_crossbowman'
  '2': 'entity:greyward_illusioner'
  '3': witch
  '4': 'entity:greyward_bell_evoker'
  '5': 'entity:greyward_ravager'
```

### Elite-only royal guards

Override `normal` to `0` and `elite` to `100` in `greyward_royal_guard`. Both weights stop interpolating, so this encounter is always elite.

```yaml
id: greyward_royal_guard
quality-profile: greyward_mobs
quality-weights:
  normal: 0
  elite: 100
count: 2
scale-count: false
waves: 1
mobs:
  'entity:greyward_vindicator': 1
guaranteed-mobs:
  '1': 'entity:greyward_illusioner'
activation-radius: 10
spawn-radius: 4
player-clearance: 3
```

Every override ID must exist under the chosen quality profile's `qualities`. Unlisted qualities still interpolate from `weight` to `late-weight`. Both endpoint totals must stay above `0`.

## Resolve mob IDs

1. A bare custom ID such as `crypt_guard` checks the profile's local `entities` first.
2. An ID such as `entity:furnace_warden` resolves through global `entities/*.yml`, unless a profile-local mob of the same ID overrides it.
3. If a bare ID does not resolve as a custom mob, `provider: vanilla` spawns a vanilla hostile entity such as `minecraft:skeleton` or `minecraft:slime`. `provider: mythicmobs` looks up a MythicMobs internal ID.
