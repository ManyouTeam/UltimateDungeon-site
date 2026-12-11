# ⚡ Power attachment, triggers, and execution order

The Power engine drives affixes, global profile events (`events`), objectives (`objectives`), chest traps, random room events (`room_events/`), and special-room mechanics (`special-rooms`).

This page covers attachment, top-level fields, execution, batching, and per-ability gates. See the [53 built-in triggers](triggers.md), [selectors, 20 conditions, and 5 modifiers](conditions-and-modifiers.md), [25 general-purpose abilities](abilities.md), [22 room flow, interaction, and combat abilities](room-abilities.md), and [4 advanced room control abilities](room-advanced-abilities.md). For full mounting examples, see [room events and special rooms](../room-events/README.md).

## Attachment and file structure

For standalone room-mechanic guides, see [Dungeon virtual merchants (`room_trade`)](room-trade.md), [MythicTotem altars (`room_totem`)](mythic-totem.md), and [CustomArcheology excavation (`room_archeology`)](custom-archeology.md).

| Attachment | Configuration path | Allowed triggers |
| --- | --- | --- |
| Standalone Power | `powers/<PowerID>.yml`; only `powers:` at the root | All 53, subject to where it is attached: affixes and profiles use global triggers, chest traps use `on-chest-trap`, and room events and special rooms use `on-flow-*`. |
| Global profile events | `profiles/<ID>.yml` → `events:` | 32 run, room, player, combat, and resource triggers; no `on-chest-trap` or `on-flow-*`. |
| Custom objective scripts | `objectives/<ID>.yml` → `powers:` | The same 32 global triggers. |
| Bingo / Elixir rules | `objectives/<ID>.yml` → `rules.<ID>.trigger` | 29 global triggers. Excludes `on-objective-progress`, `on-run-complete`, `on-run-fail`, `on-chest-trap`, and `on-flow-*`. |
| Chest trap | `powers/<ID>.yml` referenced by a `chests` tier's `trap` or by a `chest_trap` affix | `on-chest-trap`. |
| Random room event / special room | `powers/<ID>.yml` referenced from `room_events/` or a profile's `special-rooms` | `on-flow-*`, including `on-flow-signal-<name>`. This is the only scope for `room_*` abilities and `location: ROOM`. |

The filename without `.yml` is the Power ID:

```yaml
powers:
  enabled: true
  variables:
    bonus: '2 + {level} * 0.5'
    tier_damage:
      1: 4
      2: 6
      3: 9
  limit:
    random: 1.0
  on-encounter-damage:
    count: events
    count-every: 3
    conditions: {}
    modifiers: {}
    abilities: {}
```

### Top-level fields

Under `powers:`, only these keys are allowed:

| Field | Type | Default | Behavior |
| --- | --- | --- | --- |
| `enabled` | Boolean | `true` | Set to `false` to skip every trigger in the Power. |
| `variables` | Map | Empty | Reusable constants, formulas, and level maps, referenced as `{variable}` in ability values and messages. |
| `limit.random` | Decimal | `1.0` | Overall probability, `0.0–1.0`. No other keys are accepted under `limit`. |
| `on-...` | Trigger section | Empty | Accepts only `count`, `count-every`, `conditions`, `modifiers`, and `abilities`. |

Variable values resolve at the current `{level}`, which is the difficulty level in a dungeon. They may hold numbers, expressions such as `bonus: '2 + {level} * 0.5'`, or references to sibling variables such as `total: '{bonus} * 2'`. Nested expressions with operators or `{level}` are parenthesized, and cycles are guarded. Maps keyed by level, such as `1: 4`, `2: 6`, and `3: 9`, resolve to the matching level. Use `{variable}` in ability parameters or `send_message` text.

## Execution order

When an event fires for an active Power, the engine runs 6 steps:

1. Skip if `powers.enabled` is false.
2. Check all trigger-level `conditions`. A failed check stops here.
3. Apply `count` / `count-every`. A batch that has not reached its threshold stops here.
4. Roll `powers.limit.random`. A failed roll stops here.
5. Apply `modifiers` in YAML order on the five triggers that support them.
6. Run `abilities` in YAML order, applying each ability's own gates.

Only events that pass trigger-level conditions are counted.

## Trigger counters and batching (`count` / `count-every`)

Use these fields to fire every N hits, every 20 points of incoming damage, or every 10 points of earned XP:

```yaml
on-encounter-damage:
  count: damage
  count-every: 20
  abilities:
    retaliate:
      type: sound
      sound: ENTITY_IRON_GOLEM_HURT
```

| Field | Default | Rules |
| --- | --- | --- |
| `count` | `events` | `events` counts each event as +1; `damage` counts original damage and is restricted to `on-encounter-damage`; `experience` counts the original XP change and is restricted to `on-experience-change`. |
| `count-every` | None | Decimal threshold `0.000001–1000000`. Required when `count` is present, but may be supplied alone to count events. |

## Ability gates and their order

Every ability under `abilities.<ability-id>`, including nested children, uses the following order in `AbstractAbility.shouldExecute`:

1. Check all ability-level `conditions`.
2. Skip if `times` (or `limit.times`) has reached its cap.
3. Skip if still on cooldown, sending `cooldown-message` if configured.
4. Roll `random` (or `limit.random`). A missed roll consumes neither a use nor cooldown.
5. Record the cooldown and increment `times`, then execute the ability.

| Field | Default | Rules |
| --- | --- | --- |
| `conditions` | Empty | [Power conditions](conditions-and-modifiers.md) checked before execution. |
| `times` / `limit.times` | `0` | Integer `0–2000`; zero is unlimited. |
| `cooldown` / `limit.cooldown` | `0.0` | Independent cooldown of `0–600` seconds. |
| `random` / `limit.random` | `1.0` | Independent probability of `0.0–1.0`. |
| `cooldown-message` | None | Text sent to the associated player at most once per second per player. Supports `{remaining}` (seconds to one decimal place) and `{power_id}`. |
| `rate` | `1.0` | Weight `0–1000000`, used only for direct children of `any_of.abilities`, which samples without replacement. |

{% hint style="warning" %}
Ability trees are limited to **3 levels** and **8 children** at a level; condition trees to **4 levels** and **16 children** at a level. The engine guards against re-entering the same trigger key, or the same room instance/Power ID/trigger combination for room flows.
{% endhint %}
