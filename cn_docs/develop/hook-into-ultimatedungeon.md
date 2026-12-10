# 🔌对接 UltimateDungeon

第三方插件可以通过以下扩展点向 UltimateDungeon 注册自定义经济、物品、怪物生成、词缀效果、副本目标、Power 能力/条件与拓扑生成器。

## 1. 经济插件对接（`AbstractEconomyHook`）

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
        // 扣除玩家对应货币
    }

    @Override
    public void giveEconomy(Player player, double value, String currencyID) {
        // 给予玩家对应货币
    }
}

// 在 onEnable 中注册：
HookManager.hookManager.registerNewEconomyHook("YourPluginName", new YourEconomyHook());
```

## 2. 物品插件对接（`AbstractItemHook`）

继承 `AbstractItemHook` 并调用 `HookManager.hookManager.registerNewItemHook("YourPluginName", new YourItemHook())` 即可在 `ItemFormat™` 的 `hook-plugin` / `hook-item` 中直接调用；或直接通过 [ItemBridge](../format/itembridge.md) 进行免代码对接。

## 3. 扩展地牢玩法模块

在插件启用后，还可以通过对应单例管理器注册自定义扩展：

| 扩展点 | 注册方法 | 说明 |
| --- | --- | --- |
| 自定义动作 | `ActionManager.actionManager.registerNewAction(id, handler)` | 扩展通用[动作格式](../format/action-format.md) |
| 自定义条件 | `ConditionManager.conditionManager.registerNewCondition(id, handler)` | 扩展通用[条件格式](../format/condition-format.md) |
| 自定义 Power 能力 | `AbilityManager.abilityManager.register(type, factory)` | 扩展 Power `abilities`（不可使用 `room_` 前缀） |
| 自定义房间能力 | `RoomPowerManager.roomPowers.register(power)` | 扩展 `on-flow-*` 房间能力（须匹配 `room_[a-z0-9_]+`） |
| 自定义 Power 条件 | `PowerConditionsManager.powerConditions.register(condition)` | 扩展 Power `conditions` |
| 自定义词缀效果 | `AffixManager.affixManager.register(id, factory)` | 扩展词缀 `effects`（ID 须用下划线 `_`） |
| 自定义地牢目标 | `ObjectiveManager.objectiveManager.register(type, reader)` | 注册全新地牢目标类型与解析器 |
| 自定义拓扑生成器 | `TopologyManager.INSTANCE.register(topology)` | 注册继承 `AbstractDungeonTopology` 的生成器，再在多层档案的 `layout.topology` 填入注册 ID |
