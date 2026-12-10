# 🌐 World borders and shrinking zones (`world-border`)

Each run creates a temporary world. The plugin applies a vanilla border once the world is created and can smoothly shrink it based on time or objective progress.

## Global defaults and profile overrides

Set defaults under `instances.world-border` in `plugins/UltimateDungeon/config.yml`; see [Global options](../global-options.md). To override a profile, put only the changed keys under top-level `world-border` in `profiles/<profileId>.yml`. Other keys inherit the defaults.

```yaml
# Example: enable shrinking only for this profile and inherit other config.yml settings.
world-border:
  center: extraction
  shrink:
    enabled: true
    trigger: last-seconds
    trigger-seconds: 120
    target-size: 24.0
    duration-seconds: 90
```

Unknown keys under `world-border` or `world-border.shrink` fail validation.

## Border fields

| Field | Type | Default | Range and behavior |
| --- | --- | --- | --- |
| `enabled` | Boolean | `true` | `false` leaves the world border unchanged. |
| `mode` | String | `auto` | `auto` encloses rooms, corridors, and shortcuts plus padding. `fixed` uses `size`. |
| `padding` | Decimal | `16.0` | `0.0–10000.0` blocks; auto only. Initial side is `(maximum half-width + padding) × 2`. |
| `size` | Decimal | `256.0` | `1.0–59999968.0` blocks, fixed only. The square must contain the spawn point, or the run aborts. |
| `center` | String | `layout` | `layout`: center of all reserved volumes; `spawn`: start-room spawn; `extraction`: first extraction point, falling back to spawn. |
| `damage-amount` | Decimal | `0.2` | `0.0–1000.0` HP per second per block beyond the buffer. |
| `damage-buffer` | Decimal | `2.0` | `0.0–10000.0` blocks beyond the border before damage. |
| `warning-distance` | Integer | `2` | At least `0`; blocks from the border at which the red warning starts. |
| `warning-time` | Integer | `5` | At least `0`; seconds until the moving border reaches the player at which to warn. |

## Shrink fields (`world-border.shrink`)

Shrinking is disabled by default. On trigger, the border moves smoothly to `target-size` and sends every living player `run.world-border-shrink`, which supports `{seconds}`.

| Field | Type | Default | Range and behavior |
| --- | --- | --- | --- |
| `shrink.enabled` | Boolean | `false` | Enable shrinking. |
| `shrink.trigger` | String | `last-seconds` | `start`: at startup; `goal-ready`: on objective completion; `last-seconds`: when remaining time is at or below `trigger-seconds`. |
| `shrink.trigger-seconds` | Integer | `120` | At least `1`; only for `last-seconds`. |
| `shrink.target-size` | Decimal | `32.0` | `1.0–59999968.0` blocks. Values at or beyond the initial size are clamped and do not trigger a shrink. |
| `shrink.duration-seconds` | Integer | `90` | At least `1` second. |

A run shrinks at most once. Reload with `/dungeon reload` after changes; they apply to new runs. For falling out of a dungeon, see [Void-fall protection](entry-and-economy.md#void-fall-protection-void-fall).

## Examples

### Automatic boundary (recommended default)

```yaml
world-border:
  enabled: true
  mode: auto
  padding: 16.0
  center: layout
  damage-amount: 0.2
  damage-buffer: 2.0
  warning-distance: 2
  warning-time: 5
  shrink:
    enabled: false
```

### Close in on extraction in the final two minutes

```yaml
world-border:
  enabled: true
  mode: auto
  padding: 12.0
  center: extraction
  damage-amount: 1.0
  damage-buffer: 1.0
  warning-distance: 6
  warning-time: 10
  shrink:
    enabled: true
    trigger: last-seconds
    trigger-seconds: 120
    target-size: 28.0
    duration-seconds: 90
```

### Shrink quickly after the objective is complete

```yaml
world-border:
  enabled: true
  mode: auto
  center: spawn
  damage-amount: 1.5
  shrink:
    enabled: true
    trigger: goal-ready
    target-size: 20.0
    duration-seconds: 60
```

### Fixed-size arena

```yaml
world-border:
  enabled: true
  mode: fixed
  size: 96.0
  center: spawn
```
