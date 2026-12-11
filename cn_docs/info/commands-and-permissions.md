# ⌨️命令与权限

所有插件命令均以 `/dungeon` 作为主命令。

## 玩家常用命令

### `/dungeon menu [ID]`

打开指定的物品栏菜单。省略 ID 时打开 `menu.default-menu`；控制台用 `/dungeon menu <ID> <玩家>`。

* 所需权限：`ultimatedungeon.use`（默认所有玩家拥有）。

### `/dungeon loadout <profile>`

在副本外打开指定档案的选物菜单。例如 `/dungeon loadout greyward`。仅支持允许你进入且使用 `limited_gear` 的档案。选好后点击「保存方案」；队伍成员各自保存。

### `/dungeon start [profile] [difficulty] [seed] [theme] [--size=<sizeId>] [--objective=<objectiveId>]`

开启一场地牢副本。

* 不指定 `profile` 时，使用 `config.yml` 中的 `instances.default-profile`。
* 可选指定难度 `difficulty`、地牢规模 `--size=<sizeId>`（如 `--size=small`、`--size=medium`、`--size=large`）。
* 用 `--objective=<objectiveId>` 从当前档案的目标池中指定本局任务；省略时按权重抽取。两个选项都放在位置参数之后，可以单独使用或交换顺序。Tab 会补全当前档案尚未指定的选项。
* 指定自定义 `seed` 与 `theme` 需要额外权限：`ultimatedungeon.template`。
* 所需权限：`ultimatedungeon.use`。

```text
/dungeon start mossdeep --size=large --objective=mossdeep_delvers
```

### `/dungeon party <invite <player> | accept | leave>`

管理地牢小队：

* `/dungeon party invite <player>`：邀请指定在线玩家加入你的队伍。
* `/dungeon party accept`：接受收到的组队邀请。
* `/dungeon party leave`：离开当前队伍（队长离开或解散队伍视队伍状态而定）。
* 所需权限：`ultimatedungeon.use`。

### `/dungeon chat [消息 | mute-global]`

简写 `/dungeon c`。在副本/队伍频道与公屏间切换、发送单条私密消息，或切换本局的外部公屏静音。详见[副本与队伍聊天](../features/party-and-extraction.md#副本与队伍聊天)。

* 所需权限：`ultimatedungeon.chat`（默认继承自 `ultimatedungeon.use`；仅限游戏内执行）。

### `/dungeon status`

查看当前正在进行的地牢状态、目标进度、剩余时间、难度与词缀信息（Bingo 模式下可查看盘面进度）。

* 所需权限：`ultimatedungeon.use`。

### `/dungeon leave`

在允许撤离时离开/撤离当前地牢副本（例如在 `anywhere` 模式下随时撤离，或在 `at-point` 模式下进入撤离点半径范围内执行）。

* 所需权限：`ultimatedungeon.use`。

### `/dungeon rewards`

在副本外领取此前未发放或暂存的副本待领取奖励，以及打开排队中的 FlipCard / SpinToWin 奖励界面。领取物品奖励前请在背包留出足够空位。

* 所需权限：`ultimatedungeon.use`。

### `/dungeon minimap offset [0~640 | reset]`

在游戏内查看、微调或重置当前玩家的小地图水平偏移（仅适用于 `resource_pack` 模式；`shader` 着色器小地图固定在右上角，无需调节）。配置保存在玩家数据中，重启服务器不丢失。详见[副本二维小地图（HUD）](../features/minimap.md)。

* `/dungeon minimap offset`：查看当前偏移值与服务器默认偏移。
* `/dungeon minimap offset <0~640>`：设置地图左边缘到屏幕中心的像素偏移量。
* `/dungeon minimap offset reset`：清除个人设置，恢复使用服务器默认值。
* 所需权限：`ultimatedungeon.use`（仅限游戏内执行）。

---

## 管理与调试命令

### `/dungeon reload`

在后台异步校验所有内容包（`pack/`）与散配置（`general_configs/`），校验通过后热重载插件配置与地牢内容，并更新内容版本号（`revision`）。若存在重复 ID、无效包或缺失引用，本次重载将失败并保留上一次成功加载的内容。

* 所需权限：`ultimatedungeon.reload`（包含于 `ultimatedungeon.admin`）。

### `/dungeon admin <操作> [玩家] [秒数]`

管理员用于查看、干预运行中的副本与恢复玩家背包。

* 无需指定目标玩家的操作：
  * `/dungeon admin list`：列出当前正在运行的所有副本 ID。
  * `/dungeon admin cleanup`：清理残留/异常的副本资源。
  * `/dungeon admin audit`：查看最近的管理员操作审计记录。
  * `/dungeon admin minimap-pack`：立即按当前 `config.yml` 中的 `hud.minimap.preset` 重新生成小地图资源包 ZIP 并输出文件路径。
  * `/dungeon admin chatspy`：开关本服副本聊天旁听，需要 `ultimatedungeon.admin.chatspy`。
* 以在线玩家为目标的操作：游戏内可省略 `[玩家]`，默认自己；控制台必须指定玩家。
  * `/dungeon admin status [玩家]`：查看该玩家所在副本的详细运行状态。
  * `/dungeon admin locate [玩家]`：查看该玩家所在副本世界的所有撤离点坐标。
  * `/dungeon admin leave [玩家]`：将目标玩家按提前撤离结算并送出副本。
  * `/dungeon admin abort [玩家]`：强制中止目标玩家所在的副本。
  * `/dungeon admin recover [玩家]`：当玩家未在副本中但仍有待恢复的背包事务时，恢复其原始背包。
  * `/dungeon admin endevent [玩家]`：强制结束目标玩家当前房间正在进行的房间事件，副本继续。
  * `/dungeon admin addtime [玩家] <秒数>`：给玩家所在的整局副本加时。
  * `/dungeon admin removetime [玩家] <秒数>`：扣除玩家所在的整局副本的剩余时间。
  * `/dungeon admin settime [玩家] <秒数>`：把玩家所在的整局副本的剩余时间设为指定秒数。
* 所需权限：`ultimatedungeon.admin`。

例如，`/dungeon admin addtime 60` 给自己所在的整局副本加一分钟。时间指令的目标须在线，且仍在本服副本中活动或正在撤离。加减时间接受 `1`–`3600` 秒，设置接受 `0`–`3600` 秒。剩余时间最多 1 小时。操作成功后，副本内的队员会看到实际增减秒数和当前剩余时间。设为或扣至 0 时，本局会按超时结算。

### `/dungeon template <子命令>`

用于校验、预览房间模板以及导出地牢整体布局（支持游戏内和控制台执行）。

* `/dungeon template validate <roomId>`：对指定房间模板执行几何与结构校验。
* `/dungeon template preview <roomId> <themeId> [seed] [floor]`：在文本中预览指定房间结合主题后的切片平面图（`#` 方块、`+` 门洞、`@` 兴趣点）。
* `/dungeon template layout <profileId> <seed> [themeId] [--size=<sizeId>] [--objective=<objectiveId>]`：导出地牢布局与兴趣点到 `plugins/UltimateDungeon/previews/`。指定目标时必须来自当前档案的目标池；省略则按权重抽取。两个选项顺序不限。
* 所需权限：`ultimatedungeon.template`（包含于 `ultimatedungeon.admin`）。

### `/dungeon roomdebug`

管理员站在房间内执行 `/dungeon roomdebug`（或 `inspect`），可查看本局实际放置的 POI、连接器的坐标和通行状态，以及机关脚本、阶段和计时剩余秒数。正式实例只能查看。

需要单测时，在独立服务器上用 `/dungeon roomdebug start <profile> [difficulty] [seed] [theme] [--size=<id>] [--objective=<id>]` 开启单人测试实例。测试不收开本费，结束后恢复入场背包和经验，不带出战利品、不记通关。

* `/dungeon roomdebug door <connectorId> <open|close>`：操作脚下房间的连接器。未连通、未建成或仍被生成／进度规则锁住的门不会被强行打开。
* `/dungeon roomdebug reset`：重置脚下房间的机关并重新执行初始化。不重置主目标、普通遭遇或已经开过的宝箱。
* `/dungeon roomdebug stop`：退出测试实例。

需要 `ultimatedungeon.admin`。测试实例仍会执行内容包配置的命令和外部插件动作；含这些动作的内容包请在隔离的测试服验证。

### `/dungeon node`

查看当前节点的跨服副本状态 JSON（需在 `config.yml` 中开启 `network.node-status.enabled: true`）。

* 所需权限：`ultimatedungeon.node`（默认 `op`，包含于 `ultimatedungeon.admin`）。

---

## 物品工具命令

### `/dungeon saveitem <saveItemID> [bukkit|itemformat]`

保存主手持有的物品到 `plugins/UltimateDungeon/items/<saveItemID>.yml`，详见[保存物品](../features/saved-item-item-manager.md)。

* 所需权限：`ultimatedungeon.saveitem`（包含于 `ultimatedungeon.admin`）。

### `/dungeon generateitemformat`

将主手持有的物品解析为 **ItemFormat™** 配置，并输出到 `plugins/UltimateDungeon/generated-item-format.yml`。

* 所需权限：`ultimatedungeon.generateitemformat`（包含于 `ultimatedungeon.admin`）。

---

## 其他权限列表

| 权限节点 | 默认值 | 说明 |
| --- | --- | --- |
| `ultimatedungeon.use` | `true` | 允许使用基础玩家指令与默认进入权限 |
| `ultimatedungeon.chat` | 继承自 `ultimatedungeon.use` | 向副本或队伍频道发言 |
| `ultimatedungeon.chat.bypass` | `false` | 在强隔离副本中使用公屏，并接收外部公屏 |
| `ultimatedungeon.chat.color` | `false` | 在副本或队伍聊天正文中使用颜色 |
| `ultimatedungeon.admin` | `op` | 管理员总权限，包含以下全部管理子权限 |
| `ultimatedungeon.admin.chatspy` | 继承自 `ultimatedungeon.admin` | 旁听当前服务器的副本聊天 |
| `ultimatedungeon.reload` | `false` | 允许执行 `/dungeon reload` |
| `ultimatedungeon.template` | `false` | 允许使用 `/dungeon template` 并在 `/dungeon start` 中指定种子和主题 |
| `ultimatedungeon.saveitem` | `false` | 允许执行 `/dungeon saveitem` |
| `ultimatedungeon.generateitemformat` | `false` | 允许执行 `/dungeon generateitemformat` |
| `ultimatedungeon.node` | `op` | 允许执行 `/dungeon node` |
| `ultimatedungeon.command.bypass` | `false` | 在副本期间绕过 `instances.blocked-commands` 命令黑名单限制 |
| `ultimatedungeon.gamemode.bypass` | `false` | 允许玩家在副本背包事务期间切换游戏模式 |
