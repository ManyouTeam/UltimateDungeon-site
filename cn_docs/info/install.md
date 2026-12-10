# ⚙️安装

## 单服安装步骤（Standalone）

* 将 `UltimateDungeon-*.jar` 放入服务器的 `plugins` 文件夹。
* 关闭服务器后重新启动。<mark style="color:red;">插件必须随服务器启动加载，不得通过其他插件热加载</mark>。
* 更新插件时，务必移除旧版本 JAR。
* 首次启动会在空白安装中释放两个内置包：苔井矿谷（`pack/mossdeep/`）和灰垣旧城（`pack/greyward/`）。旧服首次更新到含旧城的版本时也会补齐未安装的旧城包。无需另装 ZIP；`/dungeon start` 仍开矿谷，`/dungeon start greyward` 开旧城。
* 如果服务器从**较新的游戏版本**降级到**较旧版本**，务必删除插件配置目录中的 `items` 文件夹，避免物品反序列化异常。
* 默认配置用于帮助理解配置结构，请根据实际需求修改或创建自己的地牢内容包。

## 跨服安装步骤（Velocity）

* 如需将副本分配到独立的 Paper 副本服，请同时将 `UltimateDungeon-Velocity-*.jar` 放入 Velocity 代理的 `plugins/` 目录，并按照[Velocity 跨服副本部署](../features/velocity-cross-server.md)配置各节点与跨服背包同步插件。
