# ⌨️ Commands and permissions

All plugin commands start with `/dungeon`.

## Player commands

### `/dungeon menu [ID]`

Open an inventory menu. Omit the ID to open `menu.default-menu`. From the console, use `/dungeon menu <ID> <player>`.

* Permission: `ultimatedungeon.use` (granted to all players by default).

### `/dungeon loadout <profile>`

Open the profile's loadout menu outside a run, for example with `/dungeon loadout greyward`. This works only for profiles you can enter that use `limited_gear`. Select your items and click **Save Loadout**. Each party member saves their own loadout.

### `/dungeon start [profile] [difficulty] [seed] [theme] [--size=<sizeId>] [--objective=<objectiveId>]`

Start a dungeon run.

* Omit `profile` to use `instances.default-profile` from `config.yml`.
* You can set `difficulty` and `--size=<sizeId>`, for example `--size=small`, `--size=medium`, or `--size=large`.
* Use `--objective=<objectiveId>` to choose an objective from the profile's pool. Omit it to select a weighted random objective. Both options go after the positional arguments; either may appear first, and each is optional. Tab completion suggests options not yet specified for the current profile.
* A custom `seed` or `theme` requires `ultimatedungeon.template`.
* Permission: `ultimatedungeon.use`.

```text
/dungeon start mossdeep --size=large --objective=mossdeep_delvers
```

### `/dungeon party <invite <player> | accept | leave>`

* `/dungeon party invite <player>`: Invite an online player to your party.
* `/dungeon party accept`: Accept an invitation.
* `/dungeon party leave`: Leave the party. What happens when the leader leaves depends on the party's state.
* Permission: `ultimatedungeon.use`.

### `/dungeon chat [message | mute-global]`

Short form: `/dungeon c`. Switch between run/party chat and public chat, send one private message, or toggle external public chat muting for the current run. See [Dungeon and party chat](../features/party-and-extraction.md#dungeon-and-party-chat).

* Permission: `ultimatedungeon.chat` (inherited from `ultimatedungeon.use`; in-game only).

### `/dungeon status`

View the current run's state, objective progress, time remaining, difficulty, and affixes. For Bingo, this includes board progress.

* Permission: `ultimatedungeon.use`.

### `/dungeon leave`

Leave or extract when permitted: anywhere in `anywhere` mode, or within the extraction point's radius in `at-point` mode.

* Permission: `ultimatedungeon.use`.

### `/dungeon rewards`

Claim dungeon rewards that were not delivered or were placed in the pending queue, and open queued FlipCard or SpinToWin reward menus outside a dungeon. Leave enough space in your inventory first when claiming item rewards.

* Permission: `ultimatedungeon.use`.

### `/dungeon minimap offset [0~640 | reset]`

View, adjust, or reset your horizontal minimap offset in game. This applies only to `resource_pack` mode. The `shader` minimap stays in the upper-right corner. Your setting is saved with your player data across server restarts. See [2D dungeon minimap](../features/minimap.md).

* `/dungeon minimap offset`: View your current offset and the server default.
* `/dungeon minimap offset <0~640>`: Set the pixel offset from the screen center to the map's left edge.
* `/dungeon minimap offset reset`: Clear your setting and use the server default.
* Permission: `ultimatedungeon.use`. In-game only.

## Administration and debugging

### `/dungeon reload`

Validate all packs (`pack/`) and standalone definitions (`general_configs/`) asynchronously. On success, hot-reload the plugin configuration and dungeon content, and update the content `revision`. Duplicate IDs, invalid packs, or missing references abort the reload; the last successfully loaded content stays active.

* Permission: `ultimatedungeon.reload` (included in `ultimatedungeon.admin`).

### `/dungeon admin <operation> [player] [seconds]`

Inspect or manage active runs and restore player inventories.

Operations without a player argument:

* `/dungeon admin list`: List all currently running instance IDs.
* `/dungeon admin cleanup`: Clean up orphaned or invalid instance resources.
* `/dungeon admin audit`: View recent audited administrator actions.
* `/dungeon admin minimap-pack`: Regenerate the minimap resource pack ZIP with the current `hud.minimap.preset` from `config.yml` and print its path.
* `/dungeon admin chatspy`: Toggle monitoring of run chat on this server. Requires `ultimatedungeon.admin.chatspy`.

Operations with an online player target. In game, omit `[player]` to target yourself. From the console, specify a player.

* `/dungeon admin status [player]`: Show detailed status for the player's run.
* `/dungeon admin locate [player]`: Show coordinates of all extraction points in the player's dungeon world.
* `/dungeon admin leave [player]`: Settle the target's run as an early extraction and send them out.
* `/dungeon admin abort [player]`: Force-abort the target's run.
* `/dungeon admin recover [player]`: Restore the player's original inventory if they are outside a run but still have a pending inventory transaction.
* `/dungeon admin endevent [player]`: End the room event in the target's current room without stopping the run.
* `/dungeon admin addtime [player] <seconds>`: Add time to the player's entire run.
* `/dungeon admin removetime [player] <seconds>`: Subtract time from the player's entire run.
* `/dungeon admin settime [player] <seconds>`: Set the player's run to exactly this much time remaining.

For example, `/dungeon admin addtime 60` adds a minute to your run. The target must be online and active or extracting in a dungeon on that server. Add and remove accept `1`–`3600` seconds; set accepts `0`–`3600`. Remaining time is capped at one hour. On success, teammates in the dungeon see the actual change and the new remaining time. Setting or reducing it to zero causes the run to time out.

Permission: `ultimatedungeon.admin`.

### `/dungeon template <subcommand>`

Validate and preview room templates or export a complete layout. These commands work in game and from the console.

* `/dungeon template validate <roomId>`: Validate the room's geometry and structure.
* `/dungeon template preview <roomId> <themeId> [seed] [floor]`: Show a text slice of the room with the chosen theme: `#` blocks, `+` doors, and `@` points of interest.
* `/dungeon template layout <profileId> <seed> [themeId] [--size=<sizeId>] [--objective=<objectiveId>]`: Export the layout and points of interest to `plugins/UltimateDungeon/previews/`. Choose an objective from the profile's pool or omit it for a weighted draw. The two options can appear in either order.
* Permission: `ultimatedungeon.template` (included in `ultimatedungeon.admin`).

### `/dungeon roomdebug`

Stand in a room and run `/dungeon roomdebug` (or `inspect`) to see placed POIs, connector coordinates and passability, and the current mechanism script, stage, and timer. Live instances are read-only.

For isolated tests, start a single-player instance with `/dungeon roomdebug start <profile> [difficulty] [seed] [theme] [--size=<id>] [--objective=<id>]`. The test charges no fee, restores entry inventory and XP when it ends, awards no carry-out loot, and records no completion.

* `/dungeon roomdebug door <connectorId> <open|close>`: Operate a connector in the current room. This cannot force open a disconnected or unbuilt door, or one locked by generation or progression.
* `/dungeon roomdebug reset`: Reset and reinitialize the room's mechanisms. This does not reset the main objective, ordinary encounters, or already opened chests.
* `/dungeon roomdebug stop`: Leave the test instance.

Requires `ultimatedungeon.admin`. Tests still run commands and external plugin actions configured in packs. Test packs that contain these actions on an isolated server.

### `/dungeon node`

Show the current cross-server node's status as JSON. Enable `network.node-status.enabled: true` in `config.yml` first.

* Permission: `ultimatedungeon.node` (defaults to `op` and is included in `ultimatedungeon.admin`).

## Item tools

### `/dungeon saveitem <saveItemID> [bukkit|itemformat]`

Save the item in your main hand to `plugins/UltimateDungeon/items/<saveItemID>.yml`. See [Saved items](../features/saved-item-item-manager.md).

* Permission: `ultimatedungeon.saveitem` (included in `ultimatedungeon.admin`).

### `/dungeon generateitemformat`

Convert the item in your main hand to **ItemFormat™** and write it to `plugins/UltimateDungeon/generated-item-format.yml`.

* Permission: `ultimatedungeon.generateitemformat` (included in `ultimatedungeon.admin`).

## Permission reference

| Permission | Default | Grants |
| --- | --- | --- |
| `ultimatedungeon.use` | `true` | Basic player commands and default entry permission |
| `ultimatedungeon.chat` | Inherited from `ultimatedungeon.use` | Send messages to a run or party channel |
| `ultimatedungeon.chat.bypass` | `false` | Use public chat in isolated runs and receive external public chat |
| `ultimatedungeon.chat.color` | `false` | Use formatting colors in dungeon and party chat |
| `ultimatedungeon.admin` | `op` | Administrator access, including all the administrative sub-permissions below |
| `ultimatedungeon.admin.chatspy` | Inherited from `ultimatedungeon.admin` | Monitor run chat on the current server |
| `ultimatedungeon.reload` | `false` | `/dungeon reload` |
| `ultimatedungeon.template` | `false` | `/dungeon template` and custom seeds and themes in `/dungeon start` |
| `ultimatedungeon.saveitem` | `false` | `/dungeon saveitem` |
| `ultimatedungeon.generateitemformat` | `false` | `/dungeon generateitemformat` |
| `ultimatedungeon.node` | `op` | `/dungeon node` |
| `ultimatedungeon.command.bypass` | `false` | Bypass `instances.blocked-commands` during a run |
| `ultimatedungeon.gamemode.bypass` | `false` | Change game mode while a dungeon inventory transaction is active |
