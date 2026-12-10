# 🎒 Entry, inventories, and economy

## Admission and inventory modes (`entry`)

```yaml
entry:
  permission: ultimatedungeon.use
  requires-completion: ''
  reconnect-grace-seconds: 120
  inventory-mode: isolated
  lose-gear-on-failure: false
  party:
    min: 1
    max: 4
  conditions:
    allowed_gamemode:
      type: game_mode
      modes:
        - survival
        - adventure
```

| Field under `entry` | Default or requirement | Behavior |
| --- | --- | --- |
| `permission` | `ultimatedungeon.use`; `[a-z0-9_.-]{1,96}` | Permission the party leader needs |
| `party.max` | Required integer `1–4` | Maximum party size |
| `party.min` | Required integer `1–party.max` | Minimum party size |
| `reconnect-grace-seconds` | `120`; `0–300` | Seconds in which disconnected players can return to the original run |
| `requires-completion` | None | Leader must have completed this profile ID first; unknown and cyclic dependencies fail validation. |
| `conditions` | Empty | [Conditions](../../format/condition-format.md) applied to every party member. Any failure prevents entry. |
| `inventory-mode` | `isolated` | `isolated`, `keep_gear`, or `limited_gear` |
| `lose-gear-on-failure` | `false` | Confiscate gear on `FAIL`. Only valid as `true` in `keep_gear` and `limited_gear`. |
| `carry` | Required in `limited_gear`; forbidden otherwise | Carry limits and item rules |

* **`isolated`:** Snapshot and clear the original inventory, then give `starter-kit`. Use this for a fair roguelike or fixed starting gear. On exit, restore the original inventory and distribute eligible run loot.
* **`keep_gear`:** Enter with the full current inventory and equipment, with no starter kit. A riskier mode for a survival server. If confiscation is enabled, failure loses equipped gear and gear items in inventory or containers, but extraction and completion do not confiscate them.
* **`limited_gear`:** Carry only permitted items, with temporary starter gear that does not use the allowance. Unselected items stay in the original snapshot. Slots and item counts differ: a sword and eight bread in one stack use two slots and nine items. The combined hotbar, inventory, armor, and offhand have 41 slots. Bundles and container blocks including shulker boxes and decorated pots are ineligible; non-container items such as patterned shields still use match rules.

```yaml
entry:
  inventory-mode: limited_gear
  lose-gear-on-failure: false
  carry:
    max-slots: 4
    max-items: 64
    consume-on-failure: true
    max-points: 20
    categories:
      weapons:
        max-items: 1
        max-slots: 1
      supplies:
        max-items: 2
    exclude:
      blocked_weapon:
        match-item:
          material:
            - NETHERITE_SWORD
    rules:
      enchanted_sword:
        category: weapons
        points: 10
        match-item:
          material:
            - DIAMOND_SWORD
            - NETHERITE_SWORD
          has-enchants:
            - '*'
      potions:
        category: supplies
        points: 3
        match-item:
          material:
            - POTION
            - SPLASH_POTION
```

### Carry rules (`entry.carry`)

Only these seven top-level keys are accepted:

| Field | Default or range | Behavior |
| --- | --- | --- |
| `max-slots` | Unlimited; `0–41` | Occupied slots per player; zero forbids carrying anything. |
| `max-items` | Unlimited; `0–4096` | Total item count. Mossdeep and Greyward each use `9`. |
| `max-points` | Unlimited; `0–1000000` | Total points per player. |
| `consume-on-failure` | `true` | When confiscation is off, retain wear and consumption and return surviving brought items only. `false` restores the entry state. Confiscation takes priority when enabled. |
| `categories` | Up to 64 IDs matching `[a-z0-9_:-]{1,64}` | Each category must define `max-items` (`0–4096`), `max-slots` (`0–41`), or both; all rules in the category share its limits. |
| `exclude` | Up to 64 IDs matching `[a-z0-9_:-]{1,64}` | Each has only required `match-item`. Any match excludes the item. |
| `rules` | Required `1–64` IDs matching `[a-z0-9_:-]{1,64}` | Each has required `match-item` and integer `points` per item (`0–1000`), plus optional `category`. Use `{}` to match all eligible items. |

See [Item matching](../../format/match-format.md). Exclusions take priority. Then use the first allow rule in YAML order, even if its category is full. Both category and global limits apply. Use `/dungeon loadout <profile>` to save quantities; the menu uses `loadout-menu.yml`. If you bring 16 of 64 arrows and spend five, extraction or ordinary failure with consumption returns 59 total; confiscation leaves the 48 never brought, and a system abort restores all 64.

### Settlement by outcome

On `COMPLETE`, eligible players receive run loot and `loot.completion` and get a completion record. On `BAIL`, eligible players get run loot but no completion. Starter gear never carries out. On `SYSTEM_ABORT`, the original inventory is restored with no consumption or confiscation, and no run loot. On `FAIL`, no run loot or starter gear is kept.

| Mode | `FAIL` | `BAIL` and `COMPLETE` |
| --- | --- | --- |
| `isolated` | Restore original inventory intact. | Restore original inventory intact and grant eligible loot. |
| `keep_gear`, confiscation off | Restore original inventory including wear and consumed items. | Retain current consumption and wear, and grant eligible loot. |
| `keep_gear`, confiscation on | Confiscate all worn items and equipment from inventory and containers (weapons, tools, armor, shields, bows, crossbows, elytra, totems, etc.). Preserve the other original items. | Retain current wear and consumption; do not confiscate. |
| `limited_gear`, no confiscation, consumption on | Keep unbrought items; return surviving carried items with current wear and consumption. | Keep unbrought items, apply consumption and wear to the rest, and grant eligible loot. |
| `limited_gear`, no confiscation, consumption off | Restore full entry inventory. | Same as the preceding row. |
| `limited_gear`, confiscation on | Confiscate the actual carried items and quantities; preserve all unbrought items. | Same as other limited-gear rows; no confiscation. |

If the restored inventory cannot hold all rewards, the excess is queued for the player. Before-start system aborts refund `open-prices` to the leader using `data/run-fees/` receipts.

## Void-fall protection (void-fall)

The default returns fallen players to safety without damage. Override only needed fields from `instances.void-fall` in `config.yml`.

```yaml
void-fall:
  action: kill
```

| Field | Default | Behavior |
| --- | --- | --- |
| `enabled` | `true` | Check Y and vanilla void damage for living participants only, excluding Creative and spectators. |
| `min-y` | `auto` | Trigger below a fixed integer Y or the lowest reserved Y minus `auto-offset`. |
| `auto-offset` | `8` | Offset in blocks, relevant only with automatic Y. |
| `action` | `teleport_safe` | Last safe spot, then locked-room gather point, checkpoint, or spawn. `teleport_spawn` goes directly to spawn, preferring the gather point in a locked room. `kill` uses normal death settlement. |
| `damage` | `0.0` | HP on successful teleport only; `2.0` is one heart. |
| `lethal-damage` | `false` | If true, damage can reduce health to zero. |

Teleportation never takes a player out of a locked room. When no safe place exists or teleportation fails, use the run's death rules. Reload for future runs. Customize `run.void-rescue` in the language file.

## Opening prices (open-prices)

Charge the **leader** with top-level `open-prices`. Omit it for no charge. [Menu button prices](../../menus/menus.md#dungeon-start-buttons-start-dungeon-and-prices) add to profile fees.

```yaml
open-prices:
  coins:
    economy-plugin: Vault
    amount: 150
    placeholder: '&6{amount} coins'
  experience:
    economy-type: exp
    amount: 25
    placeholder: '&a{amount} XP'
```

Vault fees require `economy-plugin: Vault`, case-insensitive, with optional `economy-type: default`. XP fees omit `economy-plugin` and require `economy-type: exp`, charging points rather than levels. `amount` is positive and at most `1000000000`; currency accepts up to 12 decimal places, XP must be an integer, and fees of the same type add up. Optional `placeholder` is 1–512 characters, defaults to `{amount}`, and substitutes the actual fee. The receipt in `data/run-fees/` enables automatic refunds on pre-start `SYSTEM_ABORT`.

## Entry actions and equipment

### Entry actions (`start-actions`)

Run [actions](../../format/action-format.md) once per member on teleport into the starting room. For more examples see [Room bindings and HUD](rooms-and-hud.md).

```yaml
start-actions:
  welcome_sound:
    type: sound
    sound: minecraft:entity.ender_dragon.growl
    volume: 0.6
    pitch: 1.2
```

### Starter kit (`starter-kit`)

Used by `isolated` and admin tests, which otherwise start empty. In `limited_gear`, insert the selected items first, then issue the free starter kit. If the requested slot is occupied, use a vacant inventory slot; skip it if there is no space. Never overwrite carried gear. The kit is not returned on exit, completion, or failure.

Each slot uses [ItemFormat™](../../format/itemformat-tm/README.md).

```yaml
starter-kit:
  main-hand:
    material: IRON_SWORD
  off-hand:
    material: SHIELD
  helmet:
    material: CHAINMAIL_HELMET
  chestplate:
    material: IRON_CHESTPLATE
  slot_1:
    material: BREAD
    amount: 12
  slot_9:
    material: TORCH
    amount: 16
```

Equipment slots are `main-hand`, `off-hand`, `helmet`, `chestplate`, `leggings`, and `boots`. Inventory slots are `slot_1` to `slot_35`. The first eight are relative to the selected hotbar slot, `(heldSlot + index) % 9`. `slot_9` through `slot_35` use the corresponding inventory slot directly.

### Global mob drops (`mob-drops`)

```yaml
mob-drops:
  prevent-vanilla-drops: false
  drop-exp: -1
```

`prevent-vanilla-drops` defaults to `false`. If true, block vanilla drops from mobs that do not define their own `drops`. `drop-exp` defaults to `-1`, keeping vanilla event XP. `0` drops none; a positive amount sets fixed XP. An individual mob's `drop-exp` takes precedence.
