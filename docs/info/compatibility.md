# 🔗 Compatibility

UltimateDungeon integrates with item, economy, mob, reward, cross-server synchronization, and placeholder plugins. Integrations can be direct or indirect.

## Direct integrations

### Item plugins

Reference items directly with `hook-plugin` and `hook-item` in [ItemFormat™](../format/itemformat-tm/):

* ItemsAdder
* Oraxen
* MMOItems
* EcoItems
* EcoArmor
* MythicMobs
* eco
* NeigeItems
* ExecutableItems
* Nexo
* CraftEngine
* [EnchantmentSlots](../dungeons/loot-and-keys/loot-tables.md#enchantmentslots-rewards)

You can also use [ItemBridge](../format/itembridge.md) as a custom item provider.

### Economy plugins

Run-opening prices support only the default Vault currency and vanilla experience points. Use the following plugins for general economy operations or directly through [EconomyFormat™](../format/economyformat-tm.md):

* Vault (with an economy plugin)
* PlayerPoints
* ExcellentEconomy
* UltraEconomy
* EcoBits
* PEconomy
* RedisEconomy
* RoyaleEconomy
* VotingPlugin

### Mobs, rewards, and NPCs

* **MythicMobs:** Set `entity-plugin: MythicMobs` in `entities/` or in a profile's `entities` section to spawn custom mobs. In the `room_control` ability, use `MYTHIC_SKILL` or `MYTHIC_SIGNAL` to invoke skills or signals.
* **EnchantedMobs:** Set `power` and `power-level` on mobs or under `room-bindings` to apply EnchantedMobs abilities and levels.
* **MythicRewards:** Use a version that supports external rule binding and settlement. Configure `mythicrewards` on a custom mob to reward eligible kills and damage rankings. Dungeon worlds do not trigger global automatic rule matching.
* **Citizens:** Use `kind: NPC` in the `room_objects` ability to spawn and manage room NPCs.

### Cross-server and other extensions

* **HuskSync:** Synchronizes player inventories and confirms synchronization steps in cross-server mode.
* **NBTAPI:** Extends [ItemFormat™](../format/itemformat-tm/) with item NBT reading and writing.
* **MythicChanger:** Extends [ItemFormat™](../format/itemformat-tm/) with `change-item` and custom item matching through `match-item`.
* **EnchantmentReform:** Loot equipment and enchanted books can roll [enchantments by EnchantmentReform quality](../dungeons/loot-and-keys/loot-tables.md).
* **PlaceholderAPI:** Resolves third-party placeholders in language text, menus, the HUD, and other text.
* **DisplayMotion 0.5.0 (Paper only, requires PacketEvents):** Renders packet-based 3D display models and rotation or skeletal animations at dungeon room `modelSockets`. Supports `.yml`, `.bbmodel`, and `.bdengine` assets. See [3D display models and animation](../dungeons/display-models.md).
* **MythicTotem:** Enables the `room_totem` ability inside protected dungeons. Supports inline 2D/3D recipes registered via `ExternalTotemManager` as well as passive named MythicTotem recipes. See [Build a totem in a protected dungeon](../dungeons/powers/mythic-totem.md).
* **FlipCard and SpinToWin:** Open [reward menus after a dungeon exit](../dungeons/loot-and-keys/reward-menus.md).
* **CustomArcheology:** `room_archeology` places single-use excavation points whose loot can be carried out. Install the matching CustomArcheology 2.3.1 build with excavation instance IDs and its PacketEvents dependency on the dungeon server. See [CustomArcheology excavation](../dungeons/powers/custom-archeology.md).

## Indirect integrations

* [Saved items](../features/saved-item-item-manager.md): Save a held item with `/dungeon saveitem`, then use its saved ID in the `material` field of any [ItemFormat™](../format/itemformat-tm/) definition.
* **Actions:** Run console or player commands for other plugins with the [action format](../format/action-format.md) in entry conditions, dungeon `start-actions`, mob `drop-actions`, menu button `actions`, or room `room_actions`.
