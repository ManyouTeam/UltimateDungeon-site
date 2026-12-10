# 🔌 Menu configuration

Inventory menus live in `plugins/UltimateDungeon/menus/`, including subdirectories. The lowercase filename without `.yml` is the menu ID. IDs must be unique across all subdirectories. Bundled examples are `main.yml` and `mossdeep_modes.yml` (choose an objective for the Mossdeep profile).

## Loadout menu (`loadout-menu.yml`)

Open it with `/dungeon loadout <profile>`. Its file is `plugins/UltimateDungeon/loadout-menu.yml`, separate from ordinary menus.

**Restore Automatic Selection** immediately deletes the saved loadout for that profile. Use the compass or `/dungeon loadout <profile> reset`. **Clear Selection** clears only the draft. Saving the cleared draft means entering with an empty loadout. If the loadout exceeds a limit or becomes invalid, use the chat link to reopen the menu.

`layout` must have exactly six rows of nine slots and exactly 41 `@` markers. The default has armor and offhand at the top, inventory in the middle, and the hotbar at the bottom.

* `mirror-order` optionally maps the `@` markers from left to right, top to bottom. List each slot `0–40` once. Default order is `0–40`. The hotbar is `0–8`, main inventory `9–35`, boots through helmet `36–39`, and offhand `40`.
* `mirror-empty` optionally maps player slot numbers to placeholder items displayed when empty. These icons cannot be selected or brought into a dungeon.
* `buttons` defines a `display-item` for each button character. Include one action each for `status`, `clear`, `save`, and `close`. `fill` and `reset` are optional; icons with no `action` are decorative. `mirror-lore` describes selected, selectable, and ineligible items and their point costs.

Titles and buttons support `{profile}`. Buttons also support `{slots}`, `{max_slots}`, `{items}`, `{max_items}`, `{points}`, and `{max_points}`. For mirrored items, `{points}` is the cost of the selected quantity or the whole stack when nothing is selected. Optional `mirror-lore.amount` supports `{selected}` and `{available}`.

Left-click selects as much as the global and category limits allow. Left-click again to clear that slot. Right-click adds one; Shift+right-click removes one. Auto-fill can select part of a stack. Only saving updates the loadout; unselected quantities stay outside the dungeon.

## Open a menu

* `/dungeon menu` opens the configured `menu.default-menu`, which defaults to `main`.
* `/dungeon menu <menuID>` opens a particular menu and supports Tab completion.
* From the console, run `dungeon menu <menuID> <player>`.
* Permission: `ultimatedungeon.use`.

```yaml
# config.yml
menu:
  default-menu: main
```

## Complete menu example (`menus/main.yml`)

```yaml
title: '{lang:dungeon-menu.main-title}'
size: 27
layout:
  - '0-------0'
  - '0 V M R 0'
  - '0-------0'

conditions:
  world_check:
    type: world
    world: lobby
    not-meet-actions:
      deny:
        type: message
        message: '&cReturn to the lobby before opening the dungeon menu.'

open-actions:
  sound:
    open-once: true
    type: sound
    sound: minecraft:block.chest.open

buttons:
  0:
    display-item:
      material: BLACK_STAINED_GLASS_PANE
      name: ' '
  '-':
    display-item:
      material: GRAY_STAINED_GLASS_PANE
      name: ' '
  V:
    start-dungeon: mossdeep
    display-item:
      material: FLOWERING_AZALEA
      name: '{lang:dungeon-menu.mossdeep}'
      lore:
        - '{lang:dungeon-menu.start-lore}'
    prices:
      coins:
        economy-plugin: Vault
        amount: 500
        placeholder: '&6{amount} coins'
  M:
    display-item:
      material: COMPASS
      name: '{lang:dungeon-menu.modes}'
      lore:
        - '{lang:dungeon-menu.modes-lore}'
    actions:
      open:
        type: open_menu
        menu: mossdeep_modes
  R:
    display-item:
      material: CHEST
      name: '{lang:dungeon-menu.rewards}'
      lore:
        - '{lang:dungeon-menu.rewards-lore}'
    actions:
      close:
        type: close
      claim:
        type: player_command
        command: dungeon rewards
```

## Menu-level fields

| Field | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `title` | String | No | `UltimateDungeon` | Supports [color codes](../features/color-code.md), `{lang:...}`, and PlaceholderAPI. |
| `layout` | String list | Yes | None | `1–6` rows, each describing exactly nine slots. |
| `size` | Integer | No | Rows × 9 | If set, use a multiple of nine large enough for the layout and no greater than `54`. |
| `buttons` | Mapping | Yes | None | Keys match button IDs used in `layout`. |
| `conditions` | Conditions | No | Empty | [Checks](../format/condition-format.md) before opening. If they fail, deny opening and run `not-meet-actions`. |
| `open-actions` | Actions | No | Empty | [Actions](../format/action-format.md) on successful open; supports `open-once: true`. |
| `close-actions` | Actions | No | Empty | [Actions](../format/action-format.md) executed on the next tick after closing. |

## Layout syntax (`layout`)

* A space (`' '`) leaves an empty slot.
* A one-character ID such as `0`, `-`, `V`, `M`, or `R` matches a key in `buttons`.
* Wrap longer button IDs in backticks, for example `` `mossdeep` ``. The whole token takes one slot.
* For a conditional fallback, separate candidates with `||` inside the backticks, for example `` `vip_enter||V` ``. The first candidate whose `display-conditions` pass is rendered. If none qualify, the slot is empty.

## Buttons (`buttons`)

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `display-item` | ItemFormat™ | Yes | [Item](../format/itemformat-tm/README.md) displayed by the button. |
| `display-name-key` | String | No | Language key that overrides the item's name. |
| `display-conditions` | Conditions | No | [Visibility checks](../format/condition-format.md). In a fallback slot, move to the next candidate on failure. |
| `conditions` | Conditions | No | Checks on left-click. |
| `actions` | Actions | No | [Actions](../format/action-format.md) when the checks pass. Mutually exclusive with `start-dungeon`. |
| `fail-actions` | Actions | No | [Actions](../format/action-format.md) on a failed check. |
| `start-dungeon` | String | No | Profile ID matching `[a-z0-9_:-]{1,64}`. Closes the menu and starts the dungeon when checks pass. |
| `start-objective` | String | No | With `start-dungeon`, choose an objective from the profile pool. Omit for a weighted draw. |
| `prices` | Prices | No | Requires `start-dungeon`. Adds a fee to the matching types in the profile's `open-prices`. |

### Dungeon start buttons (start-dungeon and prices)

The plugin appends the combined fee to button lore with `menu-button.entry-price`. If the profile is missing, the objective is not in the pool, or the price is invalid, it uses `menu-button.entry-unavailable`.

Only two price types are allowed. `amount` must be in `(0, 1000000000]`:

* **Vault currency:** `economy-plugin: Vault`, optional `economy-type: default`, `amount`, and optional `placeholder` (default `{amount}`).
* **Vanilla XP:** Omit `economy-plugin`. Set `economy-type: exp`, a positive integer `amount`, and an optional `placeholder`.

## Navigation, refresh, and click protection

* `type: open_menu` records up to **32 levels** of menu history. Use `type: back` to go back one level; optional `menu: main` provides a fallback when the stack is empty.
* `type: update_gui` reevaluates all slot items and `display-conditions` without reopening the menu. `type: update_title` refreshes only the title.
* Chest-view clicks and drags are cancelled while a menu is open so players cannot move items into or out of it. Buttons respond only to left-click.
* On the next tick the plugin checks that the player is still online and the menu and button still match before executing the click.
* `/dungeon reload` and plugin unload close active menus and clear history.
