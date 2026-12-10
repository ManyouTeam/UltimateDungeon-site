# 🔌 Integrating with UltimateDungeon

Third-party plugins can register economy and item hooks, custom mob spawning, affix effects, dungeon objectives, Power abilities and conditions, and topology generators.

## Economy hook (`AbstractEconomyHook`)

```java
package your.package;

import cn.superiormc.ultimatedungeon.hooks.economy.AbstractEconomyHook;
import cn.superiormc.ultimatedungeon.managers.HookManager;
import org.bukkit.entity.Player;

public class YourEconomyHook extends AbstractEconomyHook {

    public YourEconomyHook() {
        super("YourPluginName");
    }

    @Override
    public double getEconomy(Player player, String currencyID) {
        return 0;
    }

    @Override
    public void takeEconomy(Player player, double value, String currencyID) {
        // Deduct the given amount of this currency from the player.
    }

    @Override
    public void giveEconomy(Player player, double value, String currencyID) {
        // Give the player the specified amount of this currency.
    }
}

// Register in onEnable:
HookManager.hookManager.registerNewEconomyHook("YourPluginName", new YourEconomyHook());
```

## Item hook (`AbstractItemHook`)

Extend `AbstractItemHook` and call `HookManager.hookManager.registerNewItemHook("YourPluginName", new YourItemHook())`. Your items are then available through ItemFormat™'s `hook-plugin` and `hook-item`. For a no-code integration, use [ItemBridge](../format/itembridge.md).

## Gameplay extensions

After enabling the plugin, register extensions with the appropriate manager:

| Extension | Registration | Description |
| --- | --- | --- |
| Custom action | `ActionManager.actionManager.registerNewAction(id, handler)` | Extend the [action format](../format/action-format.md). |
| Custom condition | `ConditionManager.conditionManager.registerNewCondition(id, handler)` | Extend the [condition format](../format/condition-format.md). |
| Power ability | `AbilityManager.abilityManager.register(type, factory)` | Extend Power `abilities`. Do not use the `room_` prefix. |
| Room ability | `RoomPowerManager.roomPowers.register(power)` | Extend `on-flow-*` room abilities. IDs must match `room_[a-z0-9_]+`. |
| Power condition | `PowerConditionsManager.powerConditions.register(condition)` | Extend Power `conditions`. |
| Affix effect | `AffixManager.affixManager.register(id, factory)` | Extend affix `effects`. Use underscores (`_`) in IDs. |
| Dungeon objective | `ObjectiveManager.objectiveManager.register(type, reader)` | Register an objective type and reader. |
| Topology generator | `TopologyManager.INSTANCE.register(topology)` | Register a generator that extends `AbstractDungeonTopology`, then put its registered ID in the multi-floor profile's `layout.topology`. |
