# ⛏️ Scattered caves and mining

Use `layout.topology: scattered_cave` to scatter rooms through rock. Enable `block-interaction` separately to let players dig their own routes. Traditional layouts can also enable block interaction.

The [Deep Rock Expedition profile](../../examples/profiles/deep_rock_expedition.yml) uses rooms, loot, and an objective from the Greyward pack. Copy it to `plugins/UltimateDungeon/general_configs/profiles/` and reload. Use `/dungeon template layout deep_rock_expedition 42` to preview a seed or `/dungeon start deep_rock_expedition` to play.

## Place caves in rock

- `layout.scattered.bounds` sets the horizontal radius and inclusive `min-y` / `max-y`. The entry room starts at `(0, layout.start-y, 0)` and must fit.
- `spacing.min-wall-thickness` defaults to 8 blocks between room bounding boxes; `spacing.max-neighbor-distance` defaults to 32 blocks of 3D separation from a previously placed room. `max-attempts` defaults to 256 attempts per room.
- `connection.chance: 0` produces no random passages. At `1`, a passage still needs compatible connectors and clear space within `connection.max-corridor-length`. Unused connectors are sealed; templates can have none.
- `depth-gradient.enabled` favors deeper placement for `objective`, `boss`, `ore`, and `high_value` rooms. `cave-shell-hint` mixes cracked deepslate bricks into the two-block rock shell outside a cave.
- Multiple floors use explicit shaft connections and preserve their gates, regardless of random corridor chance. Scattered layouts do not use hub connections, nested dungeons, or graph-distance constraints.

The bundled `subterranean_deepslate` terrain fills Y=4–112 with rock and caps that range with bedrock. Update the terrain and digging limits together if you change the height range.

## Set the rules for digging and building

`NONE` retains room mechanics, harvestable veins, and eligible loot chests only. `TERRAIN_ONLY` adds free interaction outside the reserved room volumes; `SANDBOX` includes rooms. System blocks, protected points of interest, locked gates, unready rooms plus one block, and positions outside the border or `y-bounds` are protected. `protect-poi` and `protect-unready-rooms` cannot be disabled.

Use `SANDBOX` if players must cut through the walls of a sealed template to reach its interior.

In `TERRAIN_ONLY` or `SANDBOX` runs, players who enter in Adventure mode switch to Survival for the run. Their original mode is restored on exit.

Nonempty break and place whitelists replace their respective blacklists for player actions; explosions still respect the break blacklist. Tile entities, explosive terrain damage, water buckets, and lava buckets are opt-in. `allow-buckets` sets the common default for both liquids. Gravity blocks are enabled by default.

`drop-policy` can suppress ordinary drops (`NONE`), limit them to `drop-whitelist` (`WHITELIST`), or use vanilla drops and mining XP (`VANILLA`). `TEMP_ONLY` lets players reuse drops in the dungeon and requires `isolated` or `limited_gear` inventory to prevent exporting crafted items. Veins and chests keep their configured rewards.

## Tune loading and exploration

- `layout.build-strategy.mode: PREBUILD_ALL` builds all rooms before players enter. `PROXIMITY_ON_DEMAND` builds the entry and direct neighbors first, then prioritizes pending rooms within `trigger-radius` in 3D (default: 36 blocks).
- `combat.lock-mode: OPEN_SWARM` lets players fight from their tunnels. `BOUNDARY_LOCK` limits movement and digging to the room during combat. `CORRIDOR_BARRIER` uses configured barriers in linked rooms.
- `navigation.minimap-undiscovered` can be `HIDDEN`, `SIGNAL`, or `OUTLINE`. Use `show-height-indicator` to distinguish caves above and below. `compass-hud` shows direction, horizontal distance, and height difference for the target.
- Set `navigation.sonar.trigger: SNEAK_SWAP` to send a pulse toward the nearest unvisited cave when players crouch and press swap hands. `cooldown-seconds` defaults to 10.
