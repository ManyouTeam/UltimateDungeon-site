# 🗿 在禁建地牢里搭图腾

示例祭坛底格放铜块、上格放紫水晶块。摆成后，可以叫醒守卫，也可以开启机关。地牢的 `block-interaction.mode` 保持 `NONE`。如果玩家以冒险模式进入包含可用祭坛的副本，UD 会在该局临时切到生存模式，以允许原版放置操作；副本保护仍然生效，离场后恢复原模式。

1. 在服务器的 `plugins/` 中同时安装 UltimateDungeon 和提供 `ExternalTotemManager` 的 **MythicTotem 4.8.2** 构建。源码中 `core/lib/` 下的 JAR 仅用于编译。
2. 在房间的 `pois` 中标记两格**空气**，两格上下相邻，底格下方留一个实体方块作为祭坛底座。坐标是未旋转房间内的局部坐标，按实际模板替换：

   ```json
   [
     { "id": "totem_base", "type": "anchor", "position": [7, 2, 7] },
     { "id": "totem_top", "type": "anchor", "position": [7, 3, 7] }
   ]
   ```

3. 将 [刷 Boss 的 Power](../../../docs/examples/mythic-totem/ud/boss.yml) 或 [开门的 Power](../../../docs/examples/mythic-totem/ud/gate.yml) 复制到内容包的 `powers/`，改成唯一的文件名，并在该房间的 `special-rooms`（或对应的 `room_events`）用 `power` 引用它。Boss 版还需要给房间配置 `encounter` 和生成点；开门版把 `vault` 换成房间实际的连接器 ID。

`room_totem` 在 `on-flow-ready` 中注册每个槽位和所需材料，`signal` 则对应同一个 Power 内的 `on-flow-signal-<名称>`。激活时会确认所有槽位确实由玩家摆入并仍符合配置。每个图腾在同一局、同一个房间实例中只能激活一次。

**直接在 UD 写配方：** `totem:` 支持 MT 的二维 `mode`（`VERTICAL` / `HORIZONTAL`）+ `layout`，以及三维 `HORIZONTAL` 模式的 `layouts`（分层编号且尺寸一致，可选 `core-blocks`）与 `explains`，每边最多 8 格。结构和材料必须与 `slots` 对应。UD 会在房间就绪时通过 MythicTotem 的 `ExternalTotemManager` 按配方去重注册，在房间重置或副本结束时移除（MT 免费版与本地配置文件共享 3 个 3D 图腾槽位）；不需要在 MT 的目录里再建一份文件。价格、拆除、奖励和机关都不写在内联配方里，结果由房间信号处理。

三维 `layouts` 从最上层向下编号。配置了 `core-blocks` 时，用其中一个核心方块来完成图腾。

**引用已有配方：** 把内联段改为 `totem: dungeon_trial`，并在 MT 里加载同名的[独立配方](../../../docs/examples/mythic-totem/mt/dungeon_trial.yml)。引用时仍要求原版方块、仅 `BlockPlaceEvent`、无价格、动作和拆除；三维结构可继续用这种引用方式。

摆错材料会被拒绝，不消耗物品。激活前，玩家可以拆回**自己**摆进去的方块；背包满时物品掉在祭坛旁。不能拆底座、别人的方块或已经激活的图腾。退出或重置房间不需要用 MT 拆除图腾，临时方块由 UD 的房间机制负责清理。
