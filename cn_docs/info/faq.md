# ❓常见问题

## 问：为什么玩家无法使用 `/dungeon start` 开启副本？

答：请检查以下几点：
1. 如果玩家在队伍中，只有**队长**才能开启副本，且队伍人数必须在档案 `entry.party.min` 与 `entry.party.max` 范围内。
2. 所有队员必须在线、满足档案 `entry.conditions`（例如默认 `mossdeep` 要求 `game_mode` 为生存或冒险模式），且**鼠标光标上不能拿着物品**。
3. 若档案配置了前置通关要求或入场费用，需确保队长满足对应条件。
4. 若提示名额已满，请检查 `config.yml` 中的 `instances.maximum-active` 是否已达上限。

## 问：为什么玩家在副本里无法执行 `/ec`、`/gamemode` 或 `/shop` 等指令？

答：为了防止玩家在副本隔离背包期间通过其他插件刷取或转移物品，`config.yml` 中的 `instances.blocked-commands` 默认屏蔽了这些指令。拥有 `ultimatedungeon.command.bypass` 权限的管理员可以绕过此限制。

## 问：为什么玩家必须返回入口发光方块才能撤离？

答：该地牢档案的 `extraction.method` 设置为 `at-point`（定点撤离）。玩家需要靠近撤离点 `extraction.radius` 格范围内，右键撤离点或输入 `/dungeon leave` 并保持不动 `channel-seconds` 秒完成撤离。若希望允许玩家在任意位置输入 `/dungeon leave` 撤离，可将 `extraction.method` 改为 `anywhere`。

## 问：修改了 `pack/` 或 `general_configs/` 后执行 `/dungeon reload` 失败怎么办？

答：`/dungeon reload` 会在后台对内容进行完整性校验（包括检查重复 ID、无效的 `pack.yml`、缺失的房间/主题/战利品引用等）。校验失败时，控制台会打印具体错误原因，同时**正在运行的服务器会安全保留上一次成功加载的内容**，不会直接炸服。根据控制台报错修复配置后再次重载即可。

## 问：为什么地牢里的钥匙或遗物无法带出副本？

答：任务钥匙（带 `key-id`）、目标系统生成的遗物与采集样本，以及设置了 `dungeon-only: true` 的物品，均带有副本专属 PDC 标记。结算撤离时会自动清理（包括收纳袋和潜影盒等容器内的该类物品），只有普通战利品与通关奖励才会随结算发放给玩家。

## 问：玩家断线或背包满了导致奖励没发完怎么办？

答：
* 玩家在 `entry.reconnect-grace-seconds` 宽限时间内重新登录，会自动回到原副本继续游戏（跨服模式下 Velocity 也会自动将其送回原副本服）。
* 结算时如果玩家背包空间不足，未发放的战利品以及排队中的 FlipCard / SpinToWin 奖励界面会暂存到待领取队列，玩家可在安全区执行 `/dungeon rewards` 领取或打开。
* 如果因为异常情况导致玩家仍处于未恢复的背包事务中，管理员可使用 `/dungeon admin recover <玩家名>` 手动恢复其原背包。
