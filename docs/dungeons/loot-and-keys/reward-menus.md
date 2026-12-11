# 🎰 Completion and room reward menus (FlipCard / SpinToWin)

Alongside standard item loot tables (`loot.completion`), UltimateDungeon integrates with **FlipCard** and **SpinToWin** to open bonus reward menus after a player completes a dungeon or clears a room event and exits with their original inventory restored.

---

## Reference format

Both configuration entry points use `<provider>:<uiId>`:

| Provider | Example | Notes |
| :--- | :--- | :--- |
| **FlipCard** | `'flipcard:ruins_bonus'` | Matches a FlipCard UI ID. |
| **SpinToWin** | `'spintowin:ruins_bonus'` or `'spintowin:wheels/ruins_bonus'` | Matches a SpinToWin UI ID; **wheel UIs require ArcMenu**. |

{% hint style="tip" %}
**Use a dedicated free UI for free rewards**
Prices, draw counts, and prize pools remain controlled by FlipCard or SpinToWin. If dungeon rewards should be free, configure a dedicated free UI in the provider plugin. Each dungeon award grants **one menu opening**, not a limit on draws inside that menu.
{% endhint %}

---

## Configuration entry points

### 1. Dungeon completion menu (`profiles/<id>.yml`)

Add `completion-ui` to the profile's existing `loot` section. It is an extra award; `loot.completion` still delivers item rewards:

```yaml
loot:
  chest: ruins_chest
  completion: ruins_clear
  completion-ui: 'flipcard:ruins_bonus'
```

### 2. Room completion menu (`room_finish.reward-ui`)

Add `reward-ui` to `room_finish` in a room-event or special-room Power:

```yaml
complete_room:
  type: room_finish
  label: '&a✓ Mechanism solved'
  unlock: true
  reward-ui: 'spintowin:wheels/ruins_bonus'
```

* When the room is **first completed**, each active player present in that room earns one opening of the configured menu.
* Earned menus open only after the player exits and their original inventory is restored.

---

## Claiming, Velocity clusters, and crash recovery

* **Automatic opening and `/dungeon rewards`:** After a player exits and their original inventory is restored, UltimateDungeon opens one queued reward menu. If a menu cannot open right away or multiple rewards are queued, the rest stay saved; run `/dungeon rewards` outside the dungeon to open them.
* **Velocity clusters:** Install FlipCard and SpinToWin on the **entry server**. Workers validate reference syntax only and persist earned rewards through `shared-inventory-directory`; once the player returns to the entry server, menus open automatically or via `/dungeon rewards`.
* **Crash protection:** If the server stops while opening a menu, the award remains under `reward-uis` in `data/inventories/<UUID>.yml`. Entries marked under `reward-uis-opening` are not retried automatically to avoid duplicate grants. After confirming the provider did not grant a reward, stop the server and clear only that entry's `reward-uis-opening` marker to allow another attempt.
