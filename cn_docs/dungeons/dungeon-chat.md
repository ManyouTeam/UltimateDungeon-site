# 💬副本与队伍聊天

UltimateDungeon 内置独立的副本与队伍聊天系统（**默认开启**；若已有 `config.yml` 将 `instances.chat.enabled` 设为 `false`，则保持关闭），可在不干扰主世界公屏、不与第三方聊天插件冲突的前提下，为同局队员和副本外小队提供私密沟通频道。

* **副本频道**：副本运行期间，同局在线队员（包括倒地与留场旁观的队员）均可在专属副本频道内收发消息，天然隔离其他副本实例与外部公屏。
* **队伍频道**：开启 `allow-party-outside-run` 后，副本外至少有 2 名在线成员的队伍也可使用队伍频道。
* **Velocity 跨服**：大厅队伍频道在 Entry 入口服本地运行，副本频道在托管该局的 Worker 副本服本地运行，无需代理转发。

---

## 命令与快捷前缀

| 用法 | 说明 |
| :--- | :--- |
| `/dungeon chat`（简写 `/dungeon c`） | 在当前私密频道（副本或队伍）与公屏之间切换 |
| `/dungeon chat <消息>` 或 `@消息` | 不改变当前默认频道，直接发送一条副本或队伍消息。前缀仅在存在可用频道时生效；不确定状态时建议使用命令，避免误发公屏 |
| `!消息` | 处于私密频道时临时发送一条公屏消息（`isolated` 强隔离模式下普通玩家不可用） |
| `/dungeon chat mute-global` | 在本局内切换是否屏蔽外部玩家的公屏消息（系统公告以及绕过服务端聊天事件直接广播的第三方消息不受影响） |
| `/dungeon admin chatspy` | 管理员开关所在服务器的副本聊天旁听（需 `ultimatedungeon.admin.chatspy`） |

---

## 全局配置与档案覆写

### 1. 全局默认配置（`config.yml`）

在 `config.yml` 的 `instances.chat` 节中配置全局默认行为（默认开启，设为 `false` 可全局关闭）：

```yaml
instances:
  chat:
    enabled: true
    # toggle | isolated | opt_in
    mode: toggle
    auto-join: true
    hide-external-chat: false
    allow-party-outside-run: true
    # 设为 '' 可禁用对应前缀
    dungeon-prefix: '@'
    global-prefix: '!'
    format: '&#98FB98[Dungeon] &7[{room}] &f{player}&7: &f{message}'
    spectator-format: '&#98FB98[Dungeon] &8[Spectator] &7{player}: &7{message}'
    party-format: '&#87CEFA[Party] &f{player}&7: &f{message}'
    log-to-console: true
    cooldown-ms: 500
```

### 2. 地牢档案局部覆写（`profiles/<id>.yml`）

任意地牢档案可在顶层添加 `chat:` 节按需覆写单项设置（例如仅为某个剧情副本开启强隔离并屏蔽公屏；重载后的档案配置从下一局生效）：

```yaml
chat:
  enabled: true
  mode: isolated
  hide-external-chat: true
```

### 3. 全字段参考

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | 是否启用副本/队伍聊天系统 |
| `mode` | 字符串 | `toggle` | 频道模式：<br>• `toggle`：可自由切换，进本初始频道由 `auto-join` 决定<br>• `opt_in`：始终从公屏开始，需手动切入或加前缀<br>• `isolated`：副本内强制走本局频道 |
| `auto-join` | 布尔 | `true` | 仅在 `toggle` 模式下生效；设为 `true` 时进本自动切入副本频道，离场自动恢复公屏 |
| `hide-external-chat` | 布尔 | `false` | 副本内默认是否屏蔽外部玩家的公屏聊天 |
| `allow-party-outside-run` | 布尔 | `true` | 副本外已组队（至少 2 名在线成员）时是否允许使用队伍频道 |
| `dungeon-prefix` | 字符串 | `'@'` | 公屏状态下快捷发往副本/队伍频道的前缀；设为 `''` 禁用（不能含空白字符、不能以 `/` 开头，且不能与 `global-prefix` 重叠） |
| `global-prefix` | 字符串 | `'!'` | 私密频道下快捷发往公屏的前缀；设为 `''` 禁用（校验规则同上） |
| `format` | 字符串 | 见上方示例 | 副本内普通/倒地队员消息格式（**必须包含 `{message}`**） |
| `spectator-format` | 字符串 | 见上方示例 | 副本内旁观队员消息格式（**必须包含 `{message}`**） |
| `party-format` | 字符串 | 见上方示例 | 副本外队伍频道消息格式（**必须包含 `{message}`**） |
| `log-to-console` | 布尔 | `true` | 是否在控制台输出聊天审计日志；设为 `false` 关闭 UltimateDungeon 自身审计（服务端或第三方插件的命令日志仍可能记录 `/dungeon chat <消息>` 参数） |
| `cooldown-ms` | 整数 | `500` | 发言冷却毫秒数（`>= 0`，设为 `0` 关闭冷却） |

---

## 消息格式与占位符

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

{% hint style="info" %}
**颜色与防注入规则**
只有拥有 `ultimatedungeon.chat.color` 权限的玩家才能在发言正文中使用 `&0`–`&f` 和 `&#RRGGBB` 颜色代码。玩家输入的正文**永远不会解析 MiniMessage 标签**，以防格式注入。
{% endhint %}

---

## 权限与开发者事件

| 权限节点 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `ultimatedungeon.chat` | 继承自 `ultimatedungeon.use` | 向副本或队伍频道发言及切换频道 |
| `ultimatedungeon.chat.bypass` | `false` | 允许在 `isolated` 强隔离副本内发公屏，并免疫外部公屏静音 |
| `ultimatedungeon.chat.color` | `false` | 允许在副本与队伍聊天正文中使用 `&0`–`&f` / `&#RRGGBB` 颜色 |
| `ultimatedungeon.admin.chatspy` | 继承自 `ultimatedungeon.admin` | 使用 `/dungeon admin chatspy` 旁听所在服务器的副本聊天 |

* **开发者事件**：插件开发者可在主线程监听可取消的 [`DungeonChatEvent`](../develop/events.md)。取消事件会同时阻止本次消息投递、管理员旁听与控制台审计；监听器也可以修改消息正文或缩小收件人集合（额外加入的非本局玩家不会收到消息）。
