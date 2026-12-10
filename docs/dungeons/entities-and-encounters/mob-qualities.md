# ⭐ Mob qualities and difficulty scaling

A profile in `mob_qualities/<id>.yml` controls quality draws (e.g. `normal` or `elite`), depth and difficulty scaling for health and damage, quality-specific multipliers, mob `powerLevel` used by equipment pools and EnchantedMobs, kill XP, and dynamic gear and drop rarity.

Encounters use `quality-profile`, defaulting to `default`. If no loaded pack or global configuration supplies `id: default`, the plugin loads the bundled `general_configs/mob_qualities/default.yml`. To replace the default curve, install your own `mob_qualities/default.yml` with `id: default`.

## Required fields

* `id`: Unique string matching `[a-z0-9_-]{1,64}`.
* `scaling`: Mapping of the following growth settings.
* `qualities`: Mapping of `1–16` qualities with IDs matching `[a-z0-9_-]{1,64}`. At least one quality's `weight` and one quality's `late-weight` must be positive.

## Scaling fields (decimals)

| Field | Default | Range and meaning |
| --- | --- | --- |
| `quality-depth-span` | Required | `0.1–32` depth units to reach `late-weight` |
| `health-per-depth` | Required | `0.01–1` health multiplier increase per depth |
| `attack-per-depth` | Required | `0–1` attack multiplier increase per depth |
| `health-per-difficulty` | Required | `0–1` health multiplier increase per difficulty step starting at 2 |
| `attack-per-difficulty` | Required | `0–1` attack multiplier increase per difficulty step |
| `power-per-depth` | `8` | `0–100` strength per depth |
| `power-per-difficulty` | `2` | `0–100` strength per difficulty step |

## Quality fields

| Field | Type | Default | Range and meaning |
| --- | --- | --- | --- |
| `weight` | Integer | Required | `0–10000` at `progress = 0` |
| `late-weight` | Integer | Same as `weight` | `0–10000` at `progress = 1` |
| `name-prefix` | String | `""` | Colors and `{lang:...}` supported. A nonempty prefix sets `CustomNameVisible = true`. |
| `glowing` | Boolean | `false` | Vanilla outline |
| `attribute-multipliers.<id>` | Decimal | Empty | `0.1–4` multiplier of the base Bukkit attribute, e.g. `max_health`, `attack_damage`, or `movement_speed`. Omitting `minecraft:` is allowed. |
| `exp-multiplier` | Decimal | `1` | `0–4` kill XP multiplier |
| `drop-quality-rarity-percent` | Integer | `0` | `0–900` rarity boost passed to the [gear quality](../loot-and-keys/loot-qualities.md) draw for dynamic gear and drops |
| `power-level-bonus` | Integer | `0` | `0–100` points added to `powerLevel` |

## Formulas

On spawn, use the mob's room and run difficulty with deterministic random sampling. `distance` is the shortest path from the entrance, and `first` and `last` are the minimum and maximum distances on that floor.

$$\text{floorProgress} = \frac{\text{distance} - \text{first}}{\max(1,\ \text{last} - \text{first})} \in [0,\ 1]$$

Without `layout.floors`:

$$\text{depth} = \text{floorProgress} \in [0.0,\ 1.0]$$

With `layout.floors`, index floors starting at zero:

$$\text{depth} = \text{floorIndex} + 0.8 \times \text{floorProgress}$$

For three floors, depths are `0.0–0.8`, `1.0–1.8`, and `2.0–2.8`. With `difficultySteps = max(0, difficulty - 1)`:

$$\text{progress} = \operatorname{clamp}\!\left(\frac{\text{depth} + 0.25 \times \text{difficultySteps}}{\text{quality-depth-span}},\ 0,\ 1\right)$$

$$\text{finalWeight} = \text{weight} + \text{progress} \times (\text{late-weight} - \text{weight})$$

An explicit encounter `quality-weights` override replaces this interpolation for that quality.

$$\text{healthGrowth} = 1 + \text{depth} \times \text{health-per-depth} + \text{difficultySteps} \times \text{health-per-difficulty}$$

$$\text{attackGrowth} = 1 + \text{depth} \times \text{attack-per-depth} + \text{difficultySteps} \times \text{attack-per-difficulty}$$

Multiply these by `attribute-multipliers.max_health` and `attribute-multipliers.attack_damage` respectively (default `1.0`). Other attribute multipliers apply directly to base values.

$$\text{powerLevel} = \left\lfloor \text{depth} \times \text{power-per-depth} + \text{difficultySteps} \times \text{power-per-difficulty} \right\rfloor + \text{power-level-bonus}$$

`powerLevel` determines slot equip chance, `min-power-level` and `max-power-level` filters, and the automatic EnchantedMobs budget when no manual power or level is set.

## Examples

### Bundled multi-floor default

`general_configs/mob_qualities/default.yml` fits mines such as Mossdeep spanning depth `0–3+`. It adds 8 strength and 14% base health per unit of depth.

```yaml
id: default
scaling:
  quality-depth-span: 4       # Reach late-weight at about 4 equivalent depth units
  health-per-depth: 0.14      # +14% max health per depth
  attack-per-depth: 0.08      # +8% attack per depth
  health-per-difficulty: 0.07 # +7% max health per difficulty step
  attack-per-difficulty: 0.04 # +4% attack per difficulty step
  power-per-depth: 8          # +8 strength per depth
  power-per-difficulty: 2     # +2 strength per difficulty step
qualities:
  normal:
    weight: 90                # 90% normal near the entrance
    late-weight: 55           # 55% at depth
    power-level-bonus: 8      # Normal starts at 8 strength
  elite:
    weight: 10                # 10% elite near the entrance
    late-weight: 45           # 45% at depth
    name-prefix: '{lang:mob-quality.elite} '
    glowing: true
    attribute-multipliers:
      max_health: 1.6         # 1.6× elite health
      attack_damage: 1.2      # 1.2× elite attack
    exp-multiplier: 1.25      # 1.25× XP
    drop-quality-rarity-percent: 50  # +50% dynamic drop and gear rarity
    power-level-bonus: 12     # Elite starts at 12 strength
```

### Single-floor gear progression

Greyward has no `layout.floors`, so `depth` stays within `0.0–1.0`. In `pack/greyward/mob_qualities/greyward_mobs.yml`, `power-per-depth: 32` lets deep elites reach `44+` strength and lets gear progress from chainmail to iron to diamond in one floor.

```yaml
id: greyward_mobs
scaling:
  quality-depth-span: 4
  health-per-depth: 0.14
  attack-per-depth: 0.08
  health-per-difficulty: 0.07
  attack-per-difficulty: 0.04
  power-per-depth: 32         # Single-floor depth is in [0, 1]; increase the slope to reach higher equipment tiers.
  power-per-difficulty: 2
qualities:
  normal:
    weight: 90
    late-weight: 55
    power-level-bonus: 8
  elite:
    weight: 10
    late-weight: 45
    name-prefix: '{lang:mob-quality.elite} '
    glowing: true
    attribute-multipliers:
      max_health: 1.6
      attack_damage: 1.2
    exp-multiplier: 1.25
    drop-quality-rarity-percent: 50
    power-level-bonus: 12
```
