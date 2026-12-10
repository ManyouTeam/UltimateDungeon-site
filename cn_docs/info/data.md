# 📊数据存储

UltimateDungeon 采用原子文件写入（临时文件 + `fsync` + `ATOMIC_MOVE`）与异步 SQLite 数据库相结合的方式持久化关键状态，防止服务器崩溃或跨服切换时发生丢包、刷物或状态错乱。

## 存储目录与文件清单

下列路径以 `plugins/UltimateDungeon/` 为基准。运行状态统一写入 `data/`；新版不会读取、迁移或删除根目录里的旧运行数据。保存的物品、预览、ItemFormat 导出和小地图资源包仍在[插件根目录](configuration-files.md)。

| 路径 | 格式 | 存储内容与用途 |
| --- | --- | --- |
| `data/inventories/<UUID>.yml` | YAML（`schema: 1`） | 原背包快照、待恢复事务、未领取的溢出奖励、排队中的奖励界面（`reward-uis` / `reward-uis-opening`）和通关记录 |
| `data/inventories/loadouts/` | YAML | 玩家保存的限装携带方案 |
| `data/run-completions/<RunUUID>.yml` | YAML（`schema: 1`） | 通关档案 ID、物品编码标识及各队员待结算的奖励 |
| `data/run-fees/<FeeUUID>.yml` | YAML（`schema: 1`） | 入场费事务，记录付款人、费用类型、金额和退款状态 |
| `data/admin-audit.db` | SQLite | 管理员通过 `/dungeon admin` 执行的操作记录 |
| `data/instances/` | 实例清单 | 记录临时世界的位置，以便安全清理；世界仍由服务端存放在世界目录下 |
| `data/allocations/` | 分配日志 | 副本服的跨服分配事务；Velocity 也在自己的插件目录下使用 `data/allocations/` |
| `data/.bundled-greyward` | 标记文件 | 记录插件已处理内置灰垣旧城的初始安装 |

{% hint style="info" %}
`data/inventories/` 和 `data/run-completions/` 中的物品记录使用 `inventoryCodecId` 校验编码。在跨服部署中，入口服与所有副本服的 `debuild-item-method` 和服务端版本代际须保持一致。
{% endhint %}

## 跨服模式下的共享存储要求

在 Velocity 跨服副本模式下：
* 入口服和所有副本服的 `network.shared-inventory-directory` 必须指向同一个已存在、可写且支持原子重命名的绝对共享目录。玩家记录 `<UUID>.yml` 和 `loadouts/` 直接存于这个共享目录，不使用本地 `data/inventories/`。
* 持久化 Velocity 代理端与副本服各自的 `data/allocations/`，以便重启后按事务日志恢复玩家路由与原背包。
* 详细部署方法见[Velocity 跨服副本部署](../features/velocity-cross-server.md)。
