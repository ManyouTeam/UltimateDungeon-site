# ❓ FAQ

## Why can't a player start a dungeon?

1. In a party, only the **leader** can start the run. The party size must fall within the profile's `entry.party.min` and `entry.party.max`.
2. All party members must be online, meet `entry.conditions`, and **have no item on their mouse cursor**. For example, the default `mossdeep` profile requires Survival or Adventure mode through `game_mode`.
3. If the profile requires a prior completion or an entry fee, check that the leader meets the requirement.
4. If there are no slots available, check whether `instances.maximum-active` in `config.yml` has been reached.

## Why can't players use commands such as /ec, /gamemode, or /shop in a dungeon?

`instances.blocked-commands` in `config.yml` blocks them by default to prevent item duplication or transfer through other plugins while dungeon inventories are isolated. Administrators with `ultimatedungeon.command.bypass` can bypass the restriction.

## Why do players have to return to the glowing block at the entrance to extract?

The profile uses `extraction.method: at-point`. Move within `extraction.radius` blocks, right-click the extraction point or enter `/dungeon leave`, then stand still for `channel-seconds` seconds. Use `extraction.method: anywhere` to allow `/dungeon leave` from anywhere.

## What if /dungeon reload fails after changes to pack/ or general_configs/?

Reload validates content in the background. It checks for duplicate IDs, invalid `pack.yml` files, and missing room, theme, or loot references. On failure, the console reports the specific problem, and the server **keeps the last successfully loaded content**. Fix the error and reload again.

## Why can't I take a dungeon key or relic out?

Quest keys with `key-id`, objective relics and samples, and items with `dungeon-only: true` carry a dungeon-specific PDC marker. Settlement removes them, including from containers such as bundles and shulker boxes. Only regular loot and completion rewards are issued to players.

## What if a player disconnects or receives only some rewards because their inventory was full?

* Rejoin within `entry.reconnect-grace-seconds` to return to the same run. In cross-server mode, Velocity also sends the player back to the same worker.
* Loot that did not fit at settlement, as well as queued FlipCard or SpinToWin reward menus, remain pending. Players can claim items or open queued reward menus in a safe area with `/dungeon rewards`.
* If an error leaves an unrestored inventory transaction, an administrator can restore the original inventory with `/dungeon admin recover <player>`.
