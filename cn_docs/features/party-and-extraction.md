# 👥队伍、入场与撤离机制

## 队伍系统（Party）

玩家既可以单人开本，也可以通过 `/dungeon party` 组队挑战地牢：

* `/dungeon party invite <玩家>`：向指定在线玩家发送组队邀请。
* `/dungeon party accept`：接受收到的组队邀请。
* `/dungeon party leave`：离开当前队伍（若队长离开且队伍仍有成员，按队伍逻辑解散或移交）。

只有**队长**可以执行 `/dungeon start` 或点击菜单中的 `start-dungeon` 按钮开启副本。开本时会严格校验当前队伍人数是否处于档案 `entry.party.min` ~ `entry.party.max` 区间内。

## 副本与队伍聊天

副本与队伍聊天默认开启。副本进行期间，同局在线队员（包括倒地与留场旁观的队员）可使用本局的专属频道；开启 `allow-party-outside-run` 后，副本外的同队玩家也可使用队伍频道。在 Velocity 模式下，大厅队伍频道留在 Entry 入口服，副本频道留在该局所在的 Worker 副本服。

如果现有 `config.yml` 已将 `instances.chat.enabled` 设为 `false`，该服务器的全局设置仍为关闭。

### 命令与快捷前缀

* `/dungeon chat`（简写 `/dungeon c`）：在当前私密频道（副本/队伍）与公屏之间切换。
* `/dungeon chat <消息>` 或 `@消息`：不改变当前默认频道，直接发送一条副本或队伍消息。前缀仅在存在可用频道时生效；不确定当前状态时建议使用命令，避免误发公屏。
* `!消息`：处于私密频道时临时发送一条公屏消息（`isolated` 模式下普通玩家不可用）。
* `/dungeon chat mute-global`：在本局内切换是否屏蔽外部玩家的公屏消息（系统公告以及绕过服务端聊天事件直接广播的第三方消息不受影响）。

### 配置项与档案级覆写

全局默认值位于 `config.yml` 的 `instances.chat` 节；任意地牢档案也可在 `profiles/<id>.yml` 顶层添加 `chat:` 节按需覆写单项设置（重载后的档案配置从下一局生效）：

```yaml
chat:
  enabled: true
  mode: isolated
  hide-external-chat: true
```

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | 是否启用副本/队伍聊天系统 |
| `mode` | 字符串 | `toggle` | 频道模式：`toggle`（可自由切换，进本初始频道由 `auto-join` 决定）、`opt_in`（始终从公屏开始，手动切入）、`isolated`（副本内强制走本局频道） |
| `auto-join` | 布尔 | `true` | 仅在 `toggle` 模式下生效；设为 `true` 时进本自动切入副本频道，离场自动恢复公屏 |
| `hide-external-chat` | 布尔 | `false` | 副本内默认是否屏蔽外部玩家的公屏聊天 |
| `allow-party-outside-run` | 布尔 | `true` | 副本外已组队（至少 2 人）时是否允许使用队伍频道 |
| `dungeon-prefix` | 字符串 | `'@'` | 公屏状态下快捷发往副本/队伍频道的前缀；设为 `''` 禁用（不能含空白字符、不能以 `/` 开头，且不能与 `global-prefix` 重叠） |
| `global-prefix` | 字符串 | `'!'` | 私密频道下快捷发往公屏的前缀；设为 `''` 禁用（校验规则同上） |
| `format` | 字符串 | 见 `config.yml` | 副本内普通/倒地队员消息格式（**必须包含 `{message}`**） |
| `spectator-format` | 字符串 | 见 `config.yml` | 副本内旁观队员消息格式（**必须包含 `{message}`**） |
| `party-format` | 字符串 | 见 `config.yml` | 副本外队伍频道消息格式（**必须包含 `{message}`**） |
| `log-to-console` | 布尔 | `true` | 是否在控制台输出聊天审计日志；设为 `false` 关闭 UltimateDungeon 自身审计（服务端或第三方插件的命令日志仍可能记录 `/dungeon chat <消息>` 参数） |
| `cooldown-ms` | 整数 | `500` | 发言冷却毫秒数（`>= 0`，设为 `0` 关闭冷却） |

### 消息格式与占位符

`format`、`spectator-format` 与 `party-format` 支持以下占位符：

| 占位符 | 说明 |
| :--- | :--- |
| `{player}` | 发言玩家名 |
| `{message}` | 发言正文（单条上限 256 个字符，控制字符会被替换为空格） |
| `{room}` | 发言者当前所在房间显示名（来自档案 `room-names`，队伍频道为空） |
| `{floor}` | 发言者当前所在楼层名称（多层地牢生效，否则为空） |
| `{role}` | 玩家身份：`Leader`（队长）、`Member`（队员）或 `Spectator`（旁观者） |
| `{profile}` | 当前地牢档案 ID（队伍频道为 `party`） |
| `{run}` | 当前副本实例 ID（队伍频道为队长 UUID） |

* 只有拥有 `ultimatedungeon.chat.color` 权限的玩家才能在正文中使用 `&0`–`&f` 和 `&#RRGGBB` 颜色代码；玩家输入的正文不解析 MiniMessage 标签，防止格式注入。

### 权限、管理员旁听与开发者事件

* `ultimatedungeon.chat`：允许向副本或队伍频道发言（默认由 `ultimatedungeon.use` 继承）。
* `ultimatedungeon.chat.bypass`：允许在 `isolated` 强隔离副本内向公屏发言，并免疫外部公屏静音。
* `ultimatedungeon.admin.chatspy`：管理员可在所在服务器执行 `/dungeon admin chatspy` 实时开关副本聊天旁听。
* **开发者事件**：插件开发者可在主线程监听可取消的 [`DungeonChatEvent`](../develop/events.md)，以拦截投递（同时阻止旁听与审计）、修改正文或缩小收件人范围（额外加入的非本局玩家不会收到消息）。

---

## 入场校验与三种背包模式

当档案配置为 `limited_gear`（限额带入）模式时，玩家可以使用 `/dungeon loadout <档案ID>` 打开配装菜单，挑选背包、快捷栏、护甲栏与副手中允许带入的物品及数量并保存方案；未选中的物品会安全留在原背包中，离场后自动恢复。其中 `max-slots` 按实际占用格子数计数（主背包、护甲栏与副手共用额度），`max-items` 与 `max-points` 按件数与点数计数，收纳袋、潜影盒等容器类物品不可带入。

若玩家尚未保存配装方案，开本时会自动按档案 `entry.carry.rules` 扫描整个背包，符合限额即可直接入场；若已保存方案，但之后选中槽位的物品、数量、属性发生变化，或档案规则更新导致原方案不再合法，玩家需重新打开 `/dungeon loadout <档案ID>` 确认并保存后才可入场。

### 1. 准入校验清单

发起开本时，插件会依次检查以下条件（任一不通过即中止并提示）：
1. 队长拥有档案 `entry.permission` 权限，且满足 `entry.requires-completion` 前置通关要求。
2. 队伍所有成员均在线、没有其他活跃副本或未结背包事务，且**鼠标光标上没有抓取物品**。
3. 所有队员均通过档案 `entry.conditions` 检查（如 `game_mode` 要求生存或冒险模式）。
4. 当前服务端实例数未达到 `config.yml` 中的 `instances.maximum-active` 上限。
5. 若配置了 `open-prices`（或菜单按钮 `prices`），校验队长 Vault 余额与经验点数充足并记录 `data/run-fees/` 事务凭证。

### 2. 三种背包模式（`entry.inventory-mode`）

| 模式 | 行为说明 | 失败时装备处理（`lose-gear-on-failure`） |
| --- | --- | --- |
| `isolated`（默认） | 安全快照保存原背包至 `data/inventories/<UUID>.yml`，切换为档案 `starter-kit` 规定的起始装备（省略 `starter-kit` 则空背包入场） | 不可开启没收；离场/失败后始终无损恢复原背包 |
| `keep_gear` | 允许玩家携带当前全套背包与装备进入地牢 | 若设为 `true`，副本 `FAIL` 失败时没收带入装备；否则失败或撤离均保留 |
| `limited_gear` | 按 `entry.carry` 校验保存的选物方案；未保存方案时扫描背包与装备槽 | 若设为 `true`，失败时没收实际带入的物品；否则按 `entry.carry.consume-on-failure` 结算，默认只退还剩余的自带物品，并保留消耗与耐久变化 |

{% hint style="warning" %}
在副本运行期间，玩家无法执行 `config.yml` 中 `instances.blocked-commands` 列出的命令（拥有 `ultimatedungeon.command.bypass` 权限的管理员除外），且普通容器、合成栏与创造克隆操作均受保护，防止刷物。
{% endhint %}

---

## 撤离与结算流程

### 撤离模式（`extraction.method`）

* **`portal`（传送门撤离）**：走进撤离门方块内自动开始引导读条（持续 `extraction.channel-seconds` 秒），走出门外或受伤会中断读条；可配合 `points`、`max-uses-per-point`、`scope` 与 `activate-on-ready` 控制每扇门的使用次数与开启时机。
* **`at-point`（定点撤离，默认）**：玩家必须返回带有 `extraction` POI 的撤离点 `extraction.radius`（默认 `3` 格）范围内，右键撤离点方块或输入 `/dungeon leave`，并保持静止引导 `extraction.channel-seconds` 秒后完成撤离。
* **`anywhere`（随时撤离）**：玩家在副本任意安全位置输入 `/dungeon leave`（或通过 Power `request_extraction`）即可引导撤离。

若配置了 `extraction.conditions`，玩家发起撤离时还需满足额外条件；若本局抽中了带 `lock-early-exit: true` 的词缀（如 `locked`），则在主目标完成前禁止提前撤离（`BAIL`）。

### 断线重连、死亡与待领取奖励

* **断线重连**：运行期间掉线的玩家，只要在 `entry.reconnect-grace-seconds`（默认 120 秒）内重新登录，会自动传回原副本世界继续游戏并恢复 Boss Bar 与倒计时（跨服模式下 Velocity 会优先路由回原 Worker 服）。
* **队伍重生点与生命**：若房间 Power（`room_players`）设置了 `CHECKPOINT` 和额外 `LIVES`，阵亡时会消耗 1 次生命在检查点复活；队友也可通过 `REVIVE` 复活倒地玩家。
* **离场清理与领奖**：结算时自动剥离全部钥匙（`key-id`）、任务遗物/委托样本以及 `dungeon-only: true` 物品（含容器内嵌套物品），还原原背包后发放本局战利品与 `loot.completion` 通关奖励，并按配置自动打开一次已获得的 FlipCard / SpinToWin 奖励界面（`loot.completion-ui` / `room_finish.reward-ui`）。若背包空间不足或还有多个排队中的奖励界面，未发放的奖励会暂存至待领取队列，返回安全区后输入 `/dungeon rewards` 即可继续领取或打开。
