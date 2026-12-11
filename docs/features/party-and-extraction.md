# 👥 Parties, entry, and extraction

## Parties

Start a run alone or form a party with `/dungeon party`:

* `/dungeon party invite <player>`: Invite an online player.
* `/dungeon party accept`: Accept a party invitation.
* `/dungeon party leave`: Leave the party. If the leader leaves while others remain, the party is disbanded or transferred according to its state.

Only the **party leader** can start through `/dungeon start` or a menu's `start-dungeon` button. The party size must be within `entry.party.min` and `entry.party.max`.

> For private run chat, out-of-run party chat, quick prefixes, and ChatSpy, see [💬 Dungeon and party chat](../dungeons/dungeon-chat.md).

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
