# 👥 Parties, entry, and extraction

## Parties

Start a run alone or form a party with `/dungeon party`:

* `/dungeon party invite <player>`: Invite an online player.
* `/dungeon party accept`: Accept a party invitation.
* `/dungeon party leave`: Leave the party. If the leader leaves while others remain, the party is disbanded or transferred according to its state.

Only the **party leader** can start through `/dungeon start` or a menu's `start-dungeon` button. The party size must be within `entry.party.min` and `entry.party.max`.

## Dungeon and party chat

Enable the dedicated chat system by setting `instances.chat.enabled: true` in `config.yml`. During a run, all online members of that run—including downed and spectating players—can communicate in an isolated run channel. When `allow-party-outside-run` is enabled, grouped players outside a run can also use a private party channel. In Velocity mode, lobby party chat runs locally on the entry server and run chat runs locally on the assigned worker server, with no proxy forwarding required.

### Commands and quick prefixes

* `/dungeon chat` (short form `/dungeon c`): Switch between your active private channel (run or party) and public chat.
* `/dungeon chat <message>` or `@message`: Send one run or party message without changing your current channel. Prefixes apply only when a private channel is available; use the command if you are unsure so you do not send to public chat by mistake.
* `!message`: Send one public message while in a private channel (unavailable to ordinary players in `isolated` runs).
* `/dungeon chat mute-global`: Toggle hiding public chat from players outside your current run. System announcements and third-party broadcasts that bypass the server chat event are unaffected.

### Configuration and profile overrides

Global defaults live under `instances.chat` in `config.yml`. Individual profiles can override any key in a top-level `chat:` section in `profiles/<id>.yml` (reloaded profile settings apply to new runs):

```yaml
chat:
  enabled: true
  mode: isolated
  hide-external-chat: true
```

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enabled` | Boolean | `false` | Enables run and party chat. |
| `mode` | String | `toggle` | Channel mode: `toggle` (players can switch; initial channel uses `auto-join`), `opt_in` (always starts in public chat), or `isolated` (forces run chat inside the dungeon). |
| `auto-join` | Boolean | `true` | Used by `toggle` mode; automatically switches players into run chat on entry and restores public chat on exit. |
| `hide-external-chat` | Boolean | `false` | Whether public chat from outside the run is hidden by default while inside a dungeon. |
| `allow-party-outside-run` | Boolean | `true` | Allows party chat outside a run when at least two party members are online. |
| `dungeon-prefix` | String | `'@'` | Prefix to send one private message from public chat. Set to `''` to disable. Must not contain whitespace, start with `/`, or overlap with `global-prefix`. |
| `global-prefix` | String | `'!'` | Prefix to send one public message from a private channel. Set to `''` to disable. Same validation rules apply. |
| `format` | String | See `config.yml` | Message format for active and downed run members (**must include `{message}`**). |
| `spectator-format` | String | See `config.yml` | Message format for spectating run members (**must include `{message}`**). |
| `party-format` | String | See `config.yml` | Message format for party chat outside a run (**must include `{message}`**). |
| `log-to-console` | Boolean | `true` | Logs chat audit lines to the server console. Setting `false` disables UltimateDungeon's audit output (server or third-party command logs may still record `/dungeon chat <message>`). |
| `cooldown-ms` | Integer | `500` | Per-player send cooldown in milliseconds (`>= 0`; `0` disables the cooldown). |

### Formats and placeholders

`format`, `spectator-format`, and `party-format` support these placeholders:

| Placeholder | Description |
| :--- | :--- |
| `{player}` | Sender's username |
| `{message}` | Message body (up to 256 code points; control characters are replaced with spaces) |
| `{room}` | Sender's current room display name from `room-names` (empty in party chat) |
| `{floor}` | Sender's current floor display name in layered dungeons (empty otherwise) |
| `{role}` | `Leader`, `Member`, or `Spectator` |
| `{profile}` | Active profile ID (`party` in party chat) |
| `{run}` | Active run UUID (party leader UUID in party chat) |

* Only players with `ultimatedungeon.chat.color` can use `&0`–`&f` and `&#RRGGBB` color codes in their messages. MiniMessage tags in player message text are never parsed.

### Permissions, ChatSpy, and developer API

* `ultimatedungeon.chat`: Allows sending messages to run and party channels (inherited from `ultimatedungeon.use` by default).
* `ultimatedungeon.chat.bypass`: Permits public chat in `isolated` runs and exempts the player from external chat muting.
* `ultimatedungeon.admin.chatspy`: Allows administrators to toggle live run-chat monitoring on their current server with `/dungeon admin chatspy`.
* **Developer API:** Plugins can listen for the synchronous, cancellable [`DungeonChatEvent`](../develop/events.md) to cancel delivery (also stopping spy output and console logging), replace the message text, or narrow the recipient set (adding players from outside the run has no effect).

## Entry checks and inventory modes

When a profile uses `limited_gear`, players can run `/dungeon loadout <profile>` to open the loadout menu, choose which items and stack counts to bring from their inventory, hotbar, armor slots, and offhand, and save their selection. Unselected items remain safely in the original inventory and are restored on exit. `max-slots` counts occupied slots across the main inventory, armor, and offhand, while `max-items` and `max-points` count total items and points; bundles and container items such as shulker boxes cannot be brought.

Without a saved loadout, the plugin scans the player's inventory against `entry.carry.rules` and admits them if the limits are met. If a saved slot's item, count, or properties change, or updated profile rules invalidate the saved selection, the player must reopen `/dungeon loadout <profile>`, confirm, and save again before entering.

### Admission checks

When starting a run, the plugin checks each requirement in order and stops at the first failure:

1. The leader has `entry.permission` and meets the completion prerequisite in `entry.requires-completion`.
2. Every member is online, has no other active run or unsettled inventory transaction, and **is not holding an item on the cursor**.
3. All members meet `entry.conditions`, for example a `game_mode` requirement for Survival or Adventure.
4. The server has not reached `instances.maximum-active` in `config.yml`.
5. When `open-prices` or the menu button's `prices` is configured, the leader has enough Vault currency and experience points. A transaction receipt is recorded in `data/run-fees/`.

### Inventory modes (`entry.inventory-mode`)

| Mode | Entry behavior | Gear on failure (`lose-gear-on-failure`) |
| --- | --- | --- |
| `isolated` (default) | Save the original inventory to `data/inventories/<UUID>.yml` and equip `starter-kit`. Without a starter kit, enter with an empty inventory. | Confiscation is unavailable. The original inventory is always restored intact on exit or failure. |
| `keep_gear` | Bring the full current inventory and equipment. | If `true`, confiscate brought gear on `FAIL`. Otherwise, keep it on failure or extraction. |
| `limited_gear` | Validate the saved loadout against `entry.carry`. Without a saved loadout, scan inventory and equipment slots. | If `true`, confiscate what the player actually brought. Otherwise, use `entry.carry.consume-on-failure`. By default, return only remaining brought items and retain consumption and durability changes. |

{% hint style="warning" %}
During runs, players cannot use commands in `instances.blocked-commands` from `config.yml` unless they have `ultimatedungeon.command.bypass`. Ordinary containers, crafting slots, and Creative cloning are also protected against item duplication.
{% endhint %}

## Extraction and settlement

### Extraction modes (`extraction.method`)

* **`portal`:** Enter the portal block to start channeling automatically for `extraction.channel-seconds`. Leaving the portal or taking damage interrupts the channel; `points`, `max-uses-per-point`, `scope`, and `activate-on-ready` control portal quotas and activation.
* **`at-point` (default):** Move within `extraction.radius` of the `extraction` POI (default `3` blocks), right-click the extraction block or run `/dungeon leave`, and stay still for `extraction.channel-seconds`.
* **`anywhere`:** Channel extraction from any safe location in the dungeon with `/dungeon leave` or the `request_extraction` Power.

If defined, `extraction.conditions` must also pass. An affix with `lock-early-exit: true`, such as `locked`, prevents early extraction (`BAIL`) until the main objective is complete.

### Reconnecting, death, and unclaimed rewards

* **Reconnecting:** Rejoin within `entry.reconnect-grace-seconds` (default 120 seconds) to return to the same run and recover the boss bar and timer. Velocity prioritizes routing you back to the original worker.
* **Checkpoints and lives:** If `room_players` configured `CHECKPOINT` and extra `LIVES`, a death consumes one life and respawns the player at the checkpoint. Teammates can also use `REVIVE` on a downed player.
* **Cleanup and rewards:** Settlement removes keys (`key-id`), quest relics and samples, and `dungeon-only: true` items, even from nested containers. It restores the original inventory, delivers loot and `loot.completion` rewards, and opens one earned FlipCard or SpinToWin reward menu (`loot.completion-ui` / `room_finish.reward-ui`) if configured. Overflow items and additional queued reward menus remain pending; use `/dungeon rewards` from a safe area to claim or open them.
