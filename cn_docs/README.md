# 🎉欢迎

## 相关链接

### 获取支持

* 所有用户都必须遵守插件使用条款。条款位于 JAR 文件内的 **LICENSE** 文件中。对于违反使用条款的用户，我们不提供帮助。
* 加入 QQ 交流群 **1137231902**，交流玩法、咨询插件获取方式或寻求帮助。

## 插件介绍

* **UltimateDungeon** 是一款面向 Paper 和 Spigot 的程序化地牢副本插件，支持单服独立运行（`standalone`）以及基于 Velocity 与跨服背包同步插件的副本集群部署。
* 支持 **程序化地牢生成**，可按顺序配置多个楼层（`layout.floors`）、楼层配额（`small` / `medium` / `large`）、必需与最大房间标签（`required-tags` / `maximum-tags`）、主题调色板（`themes`）和回环走廊（`loops`）。
* 拥有丰富的 **地牢目标系统**：支持激活祭坛（`activate`）、寻找遗物（`recover`）、按序修复（`repair`）、护送斥候（`escort`）、追猎守卫（`hunt`）、宾果连线（`bingo`）、精华收集（`elixir`）、蛋糕寻踪（`cake`）和分区寻物委托（`scavenger`）。
* 支持 **内容包与散配置双来源**：完整地牢包放入 `pack/`（支持目录或 `.zip`），散放配置放入 `general_configs/`，支持 `/dungeon reload` 后台异步校验与热重载，校验失败时自动保留上一次成功加载的内容。
* 内置 **入场与撤离系统**：支持组队（`/dungeon party`）、权限与前置通关要求、入场费用（金币、经验、物品等）、带入物品上限（`carry-limit`）、起始装备（`starter-kit`）与背包隔离保护，以及定点撤离（`at-point`）和随时撤离（`anywhere`）。
* 内置 **词缀（Affixes）与随机房间事件（Room Events）**：每次开本可抽取不同词缀影响怪物属性、数量、耐久消耗、宝箱品质或撤离规则，并在房间内触发伏击、机关、祝福、幽匿回响等随机事件。
* 内置 **自定义怪物、遭遇与战利品系统**：支持原版实体与 MythicMobs、EnchantedMobs 的 Power 与等级配置、MythicRewards 伤害排名发奖，以及带 `dungeon-only` 与钥匙绑定（`key-id`）的战利品表。
* 内置 **房间 Power 与顺序机关系统**：支持 `on-flow-*` 触发器（含振动监听 `on-flow-noise` 与跨房间信号 `on-flow-signal-*`）、`sequence` 顺序执行、`room_check` 状态判断以及 `room_actions`、`room_players`、`room_world`、`room_objects`、`room_control` 等通用房间操作。
* 内置通用 **ItemFormat™**、**EconomyFormat™**、**动作格式**、**条件格式** 与 **数学计算格式**，兼容众多物品插件、经济插件、PlaceholderAPI 与 Citizens。
* 内置 **模板校验与预览工具**（`/dungeon template`），并配套 `mcp-server` 辅助创作地牢房间模板。
* 还有更多其他功能……
