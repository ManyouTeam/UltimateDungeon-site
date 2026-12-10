# 🎲 Room events and special rooms

Build room puzzles, stealth traps, timed challenges, blocked exits, pushable crates, multiplayer switches, and shops through three layers:

| Layer | Configuration | Use |
| --- | --- | --- |
| Random event | `room_events/<id>.yml` plus profile `room-events` pool | Draw reusable events per run and match ordinary rooms by template, tags, and POIs. Examples: restoration beacons, stealth ambushes, bounties, steam jets, updrafts, and extra time. |
| Special room | Profile `special-rooms` | Bind a mechanism to a fixed template. Examples: shrines, arena bosses, chimes, hideouts, key rooms, and traveling merchants. |
| Room-flow Power | `powers/<id>.yml`; `on-flow-*` and 24 `room_*` abilities | Run state transitions, timers, locked connectors, spawns, trades, particles, sounds, and block changes in response to entry, interactions, noise, kills, timers, and signals. |

[Room templates](../rooms/pois-and-parts.md) supply physical `altar` controls, `loot` rewards, and `mob` spawn POIs. Random events match `room_event_anchor` and `room_event_reward` tags. Special rooms name `controls`, `reward`, and `spawns` explicitly. The event or special-room definition supplies the Power ID, encounter, default time, gather point, and boss bar text (`task-title` and `task-display`). The Power carries out the behavior when a room is ready or receives events.

* [Random room events](room-events.md): All 22 fields, profile pool rules, locks, task bars, and examples.
* [Special rooms](special-rooms.md): Fixed rooms, merchants, floating items, visit prerequisites, and validation.
* [Room abilities](../powers/room-abilities.md): The 24 `room_*` abilities.
* [Powers and triggers](../powers/README.md): All 53 built-in triggers, including 20 room-flow triggers, and location selectors.
