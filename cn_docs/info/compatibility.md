# 🔗兼容性

插件兼容性主要包括对**物品插件**、**经济插件**、**怪物与奖励插件**以及**跨服同步/占位符插件**的对接。UltimateDungeon 可以通过**直接兼容**或**间接兼容**两种方式支持不同生态插件。

## 直接兼容

### <mark style="color:red;">直接</mark>支持的物品插件

可在 [ItemFormat™](../format/itemformat-tm/) 中通过 `hook-plugin` 与 `hook-item` 直接引用：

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
* [EnchantmentSlots](../dungeons/loot-and-keys/loot-tables.md#enchantmentslots-战利品)

也可以使用 ItemBridge 作为自定义物品提供器，详见[ItemBridge](../format/itembridge.md)。

### <mark style="color:red;">直接</mark>支持的经济插件

开本价格只支持 Vault 默认币种和原版经验点。以下经济插件可用于通用经济操作或 [EconomyFormat™](../format/economyformat-tm.md) 中直接使用：

* Vault（需配合具体经济插件）
* PlayerPoints
* ExcellentEconomy
* UltraEconomy
* EcoBits
* PEconomy
* RedisEconomy
* RoyaleEconomy
* VotingPlugin

### <mark style="color:red;">直接</mark>支持的怪物、奖励与 NPC 插件

* **MythicMobs**：在 `entities/` 或档案 `entities` 中设置 `entity-plugin: MythicMobs` 生成自定义怪物；在房间 Power 的 `room_control` 中使用 `MYTHIC_SKILL` / `MYTHIC_SIGNAL` 调用技能与信号。
* **EnchantedMobs**：在怪物或 `room-bindings` 中配置 `power` 与 `power-level` 应用 EnchantedMobs 能力与等级。
* **MythicRewards**：使用支持外部规则绑定和结算的版本。在自定义怪物配置中设置 `mythicrewards`，按副本有效击杀和伤害排名发奖；副本世界不触发全局自动匹配。
* **Citizens**：在房间 Power 的 `room_objects` 中使用 `kind: NPC` 生成并管理房间 NPC。

### <mark style="color:red;">直接</mark>支持的跨服与扩展插件

* **HuskSync**：跨服副本模式下用于同步玩家背包状态与锁步确认。
* **NBTAPI**：扩展 [ItemFormat™](../format/itemformat-tm/) 与物品 NBT 读写。
* **MythicChanger**：扩展 [ItemFormat™](../format/itemformat-tm/) 中的 `change-item` 与自定义物品匹配 `match-item`。
* **EnchantmentReform**：战利品装备和附魔书可按 [EnchantmentReform 的附魔品质](../dungeons/loot-and-keys/loot-tables.md) 抽取附魔。
* **PlaceholderAPI**：在语言文本、菜单、HUD 等位置解析第三方占位符。
* **DisplayMotion 0.5.0（需搭配 PacketEvents，仅 Paper）**：为地牢房间中的 `modelSockets` 渲染发包 3D 展示模型与旋转/骨骼动画，支持 `.yml`、`.bbmodel` 与 `.bdengine` 资产，详见[3D 展示模型与动画](../dungeons/display-models.md)。
* **MythicTotem**：支持在禁建地牢中通过 `room_totem` 能力搭建图腾祭坛；既可通过 `ExternalTotemManager` 注册内联 2D/3D 图腾配方，也可引用 MythicTotem 本地加载的被动配方，详见[在禁建地牢里搭图腾](../dungeons/powers/mythic-totem.md)。
* **FlipCard / SpinToWin**：可配置[出本后的翻牌或转盘奖励](../dungeons/loot-and-keys/reward-menus.md)。
* **CustomArcheology**：使用 `room_archeology` 放置单次发掘点并随撤离带出战利品。地牢服需安装配套的 CustomArcheology 2.3.1 构建（支持考古方块实例 ID）及 PacketEvents，详见[CustomArcheology 考古发掘](../dungeons/powers/custom-archeology.md)。

## 间接兼容

* [保存物品](../features/saved-item-item-manager.md)：使用 `/dungeon saveitem` 保存手持物品后，可在任意 [ItemFormat™](../format/itemformat-tm/) 的 `material` 中填写保存的物品 ID。
* **动作系统**：在入场条件、地牢 `start-actions`、怪物 `drop-actions`、菜单按钮 `actions` 或房间 `room_actions` 中使用[动作格式](../format/action-format.md)，执行控制台命令或玩家命令与其他插件联动。
