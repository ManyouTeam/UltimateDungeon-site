# 🔑 Keys and carry-out rules

Use `key-id` for locks and `dungeon-only` for items usable only in the current run. Both prevent carrying these items into the main world or importing forged keys.

## Drop and use a key

Set `key-id` matching `[a-z0-9_-]{1,64}` in a loot entry or a `room_control` `ITEM` operation. Use `guaranteed: true` and a profile `room-bindings` entry to place it in a specific chest. Mossdeep's crypt key:

```yaml
id: mossdeep_crypt_key
rolls: 2
entries:
  key:
    key-id: mossdeep-crypt
    guaranteed: true
    item:
      material: TRIPWIRE_HOOK
      name: '{lang:pack-text.mossdeep_crypt_key.key.name}'
      lore:
        - '{lang:pack-text.mossdeep_crypt_key.key.lore.1}'
      amount: 1
  torch:
    weight: 4
    amount: '4~8'
    item:
      material: TORCH
```

Keys are automatically `dungeon-only`. Dynamic generation, including MythicChanger `change-item-pool`, reapplies the key and run-only PDC markers after rewriting the item.

On the lock's `on-flow-interact` Power use [`room_key`](../powers/room-abilities.md) with the matching `key` material and `key-id`. A player holds the key and right-clicks the control. Material, key ID, and the current instance's PersistentDataContainer signature must match. Forged and previous-run keys fail. A valid interaction consumes one key and runs the unlock actions.

## Cleanup on exit

Extraction, completion, and failure remove all `key-id` keys, `dungeon-only: true` items, and `recover` relics or `scavenger` samples from inventory, offhand, armor, shulker boxes, and bundles.

The profile defines [entry and settlement](../profiles/entry-and-economy.md) through `entry.carry`, `loot.keep-on-failure`, and `loot.completion`, and [extraction](../profiles/pools-and-rules.md) through `extraction` (`ANYWHERE`, `AT_POINT`, or `PORTAL`). A [`run_rule`](../affixes/affix-effects.md#run-rules-run_rule) with `lock-early-exit: true` blocks early extraction.
