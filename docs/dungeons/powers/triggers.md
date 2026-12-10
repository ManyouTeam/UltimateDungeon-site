# 🎯 Built-in trigger index (53)

UltimateDungeon has **52 fixed triggers** and one dynamic trigger family, `on-flow-signal-<name>`.

## Attachment rules

The plugin enforces these scopes at load time:

| Scope | Attachment | Triggers |
| --- | --- | --- |
| Global | Affix/profile Powers, profile `events:`, objective `powers:` | All 32 regular triggers below. Neither profile `events:` nor objective `powers:` allows `on-chest-trap` or `on-flow-*`. |
| Objective rule | Bingo / Elixir `rules.<id>.trigger` | 29 regular triggers. Excludes `on-objective-progress`, `on-run-complete`, `on-run-fail`, `on-chest-trap`, and `on-flow-*`. |
| Chest trap | `powers/*.yml` referenced by a chest tier's `trap` or a `chest_trap` affix | `on-chest-trap` only. |
| Room flow | `powers/*.yml` referenced by `room_events/` or `special-rooms` | All 20 room-flow triggers below. Only this scope accepts `room_*` abilities and `location: ROOM`. |

In the tables, **Player** means an event `PLAYER` is supplied. Unless stated otherwise, it is also the default `SOURCE` and `TARGET`. **Position** means an explicit event location is supplied. Without one, `location: CONTEXT` falls back to the player position when available.

## Run lifecycle (4)

| Trigger | When fired | Context |
| --- | --- | --- |
| `on-run-start` | On entry teleport, once for each arriving player | Player; no explicit position |
| `on-run-complete` | Completion settlement for each entered, `FINALIZING` player | Player and current room; no explicit position; unavailable to objective rules |
| `on-run-fail` | Failure settlement for each entered, `FINALIZING` player; not for `SYSTEM_ABORT` | Player and current room; no explicit position; unavailable to objective rules |
| `on-run-tick` | Every 20 run ticks for each active entered member | Player, current position and room |

## Rooms and exploration (9)

| Trigger | When fired | Context |
| --- | --- | --- |
| `on-floor-enter` | First entry or crossing from a different floor; not on movement within the same floor | Player, destination and room |
| `on-room-enter` | Each entry to a ready room | Player, entry position and room |
| `on-room-first-enter` | First entry by any player, once per room instance | Player, entry position and room |
| `on-room-reenter` | Entry to a previously visited room | Player, entry position and room |
| `on-room-discovered` | Party first discovers a non-starting room | Player, discovery position and room |
| `on-room-clear` | Normal encounters cleared or room mechanism completes, once per room | Initiating or first active same-world player, clear position and room |
| `on-room-event-complete` | Assigned random room event first completes | Initiating or first active same-world player, room position, event definition ID for `event_source` |
| `on-altar-interact` | First successful interaction with an ordinary physical altar | Player, altar position and room, altar POI ID for `event_source` |
| `on-room-trade` | Direct `room_trade` succeeds or a virtual merchant transaction is confirmed; not on opening its interface | Player and trade-room anchor or location |

## Player state (5)

| Trigger | When fired | Context |
| --- | --- | --- |
| `on-player-death` | Once after death places a player in the downed state | Player, death position and room |
| `on-player-downed` | When entering `DOWNED`, immediately after `on-player-death`; paired with `on-flow-player-downed` | Player, downed position and room |
| `on-player-respawn` | Respawn at a dungeon checkpoint | Player and downed room; no explicit position |
| `on-player-spectate` | No remaining lives or no usable checkpoint, so the player starts spectating | Player and room; no explicit position |
| `on-player-revive` | A teammate or mechanic such as `room_players: REVIVE` revives a downed player or spectator | Player, revive destination and room |

## Objectives and extraction (3)

| Trigger | When fired | Context |
| --- | --- | --- |
| `on-objective-progress` | Actual change in progress or readiness, for each active player | Player; no explicit position; unavailable to objective rules. `advance_objective` with progress arguments skips this trigger to prevent recursion. |
| `on-extraction-start` | Player starts an extraction channel or enters an extraction point | Player, extraction start position and room |
| `on-extraction-interrupt` | Movement, damage, cancellation, or another interruption stops a channel | Player, extraction origin and room |

## Combat, loot, and resources (11)

| Trigger | When fired | Context |
| --- | --- | --- |
| `on-encounter-damage` | Encounter mob and player are involved in a damage event | Hit player is `PLAYER`/`TARGET`; attacker (mob or player) is `SOURCE`. No explicit position. Supplies `damageCause`; supports `damage` modifier and `count: damage`. |
| `on-mob-kill` | Active player kills a tracked encounter mob and the kill is accounted for | Player, kill position and room, `encounter`, `mob-type`, `regular` |
| `on-item-consume` | Uncanceled item consumption by an active player | Player, position and room, event item for `item_type`/`match_item` |
| `on-loot-open` | Dungeon chest or instant-drop chest is opened | Player, chest/drop position and room, table ID and `regular` |
| `on-loot-empty` | Shared chest empties and its last viewer closes it | Player, chest center and room |
| `on-loot-removed` | Empty shared chest is removed with `remove-when-empty: true` | Player, chest center and room |
| `on-vein-harvest` | Successfully harvest a vein | Player, vein center and room, table ID and `regular` |
| `on-regain-health` | Player regains health in the run | Player; no position; `heal` modifier |
| `on-food-level-change` | Food level changes in the run | Player; no position; `food` modifier |
| `on-experience-change` | Player gains XP in the run | Player; no position; `experience` modifier and `count: experience` |
| `on-item-damage` | Player equipment or tool takes durability damage | Player and affected item; no position; `item_damage` modifier |

Except for the three objective-rule exclusions noted above, regular triggers are available both globally and in objective rules.

## Chest traps (1)

`on-chest-trap` fires when an opening hits the trap probability on a chest with `trap` or a `chest_trap` affix. It supplies the opener as `PLAYER` and no explicit position. Attach only through a chest trap's standalone Power.

## Room flows (20)

Attach these 19 fixed triggers and one dynamic family through [random room events](../room-events/room-events.md) or [special rooms](../room-events/special-rooms.md). Even without an explicit position, use `location: { target: ROOM, anchor: <POI_ID> }` or a room ability's `anchor` to use a room POI.

### Core flows (10)

| Trigger | When fired | Context and constraints |
| --- | --- | --- |
| `on-flow-ready` | Room construction finishes and the mechanic initializes, once per room | No player or position. Useful for initializing `room_world` (`PUSH`, `ACCESS`, `SET`), `room_objects`, `room_totem`, or `room_archeology`. |
| `on-flow-enter` | Player enters the room bounds; deferred when another mechanic locks it, replayed when unlocked | Player; no position. Use first-enter for one-time prompts. |
| `on-flow-first-enter` | First player enters this room, once per run | Player and entry position. Useful for greeting or introduction. |
| `on-flow-reenter` | Player returns to this previously visited room | Player and entry position |
| `on-flow-interact` | Right-click on a registered control, anchor, merchant, or floating item | Player; no position; room ability anchor defaults to the interaction point. Only here may `room_key` and `room_trade` execute. |
| `on-flow-noise` | Active player creates a game vibration, such as steps, landing, swimming, opening a chest, or shooting | Player; no position. Ignores sneaking motion and sneaking landings. |
| `on-flow-tick` | Periodic update while the room event is active | Guide or active player in room, otherwise null; no position. Only this trigger supports `room_presence`. Pairs with `room_check` for `expired`/`ready`. |
| `on-flow-kill` | A mob from an encounter attached to or owned by this room is killed | No player or position. Supplies encounter group for `room_check`; useful with `room_count`, `own-encounter`, `encounter-finished`. |
| `on-flow-loot` | Loot point tied to this mechanic is opened or settled | Player and `point`; no position |
| `on-flow-interrupt` | Channel interruption, departure, or `/dungeon admin endevent` interrupts or resets the mechanic | Guide or departing player when available; no position |

### Loot, player state, and settlement (9)

| Trigger | When fired | Context and constraints |
| --- | --- | --- |
| `on-flow-loot-empty` | Shared chest in this room is emptied and closed | Player, chest center, chest POI ID |
| `on-flow-loot-removed` | Shared chest in this room is removed when empty with `remove-when-empty` | Player, chest center, chest POI ID |
| `on-flow-vein-harvest` | Player harvests a vein in the room | Player, vein center, vein POI ID |
| `on-flow-player-downed` | Player becomes downed here | Player and downed location; supports `room_actions(scope: PLAYER)` |
| `on-flow-player-spectate` | Player starts spectating in this room | Player; no position; supports `room_actions(scope: PLAYER)` and `room_players(SPECTATE)` |
| `on-flow-player-revive` | Player is revived here | Player and destination; supports `room_actions(scope: PLAYER)` |
| `on-flow-extraction-interrupt` | Player's extraction channel in this room is interrupted | Player and extraction origin |
| `on-flow-run-complete` | Success settles for a `FINALIZING` player in this room | Player; no position; supports `room_actions(scope: PLAYER)` |
| `on-flow-run-fail` | Failure settles for a `FINALIZING` player in this room | Player; no position; supports `room_actions(scope: PLAYER)` |

### Dynamic cross-room signals (1 family)

`on-flow-signal-<name>` receives a signal sent by `room_notify` from this or another room in the run. Name must match `[a-z0-9_-]{1,32}`. Passes through the sender's active player if valid; otherwise null. No explicit position. Within one chain, a room handles the same signal at most once; the chain delivers at most 256 nodes.

See [Power execution](README.md), [conditions and modifiers](conditions-and-modifiers.md), [general abilities](abilities.md), [room abilities](room-abilities.md), and [advanced room abilities](room-advanced-abilities.md).
