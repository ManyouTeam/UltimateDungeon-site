# 🎬动作格式

动作格式可用于地牢档案的 `start-actions`、怪物击杀的 `drop-actions`、战利品表的 `chest.open-actions` / `chest.bonus-proc.actions`、菜单的 `open-actions` / `close-actions`、菜单按钮的 `actions` / `fail-actions`，以及条件的 `meet-actions` / `not-meet-actions`。

{% hint style="info" %}
`actions` 下每个子键名可自由命名（如 `1`、`welcome`、`sound`），系统会严格按照 YAML 定义顺序依次执行。
{% endhint %}

---

## 通用修饰选项

| 选项 | 类型 | 默认值 | 适用位置 | 说明 |
| --- | --- | --- | --- | --- |
| `type` | 字符串 | 必填 | 全部 | 动作类型 ID（见下文分类） |
| `open-once` | 布尔 | `false` | 菜单 `open-actions` | 仅玩家首次打开菜单时触发，从其他菜单跳转或刷新时不重复触发 |
| `click-type` | 字符串 | 不限 | 菜单按钮 `actions` | 仅当点击方式匹配时执行（支持 `;;` 组合，如 `LEFT;;SHIFT_LEFT`） |
| `all-dungeon-players` | 布尔 | `false` | 怪物 `drop-actions` | 设为 `true` 时，对击杀时在线且处于同一副本实例世界的每位活跃队员各执行一次 |

## 内置动作占位符

在任意动作的字符串字段（消息、标题、命令、坐标等）中可使用：
* `{player}`：触发动作的玩家名称
* `{player_x}` / `{player_y}` / `{player_z}`：玩家当前坐标；`{player_pitch}` / `{player_yaw}`：俯仰角与朝向；`{world}` / `{player_world}`：当前世界
* `{arg}` / `{arg_1}` / `{arg_2}`…：在 `prompt` 动作的 `actions` / `cancel-actions` 中读取玩家聊天输入内容
* 副本内运行时同时支持所有[内置占位符](../placeholders/built-in-placeholders.md)、`{lang:...}` 与 PlaceholderAPI（`%...%`）

---

## 消息与视听效果动作

| `type` | 必填字段 | 可选字段与默认值 | 说明 |
| --- | --- | --- | --- |
| `message` | `message` | 无 | 向触发玩家发送聊天消息 |
| `announcement` | `message` | 无 | 向全服所有在线玩家广播消息 |
| `action_bar` | `message` | 无 | 向触发玩家发送动作栏提示 |
| `title` | `main-title`, `sub-title` | `fade-in: 0`, `stay: 0`, `fade-out: 0`（单位 tick） | 向玩家屏幕发送大标题与副标题 |
| `sound` | `sound` | `volume: 1.0`, `pitch: 1.0` | 播放音效；推荐小写资源键（如 `minecraft:entity.experience_orb.pickup`），也兼容 Bukkit 常量名；无效音效自动跳过并报错 |
| `particle` | `particle` | `count: 0`, `offset-x: 0`, `offset-y: 0`, `offset-z: 0`, `speed: 0` | 在玩家胸口高度（`y + 1`）生成粒子 |
| `effect` | `potion` | `duration: 0`（tick）, `level: 0`（等级索引，`0` 为 I 级）, `ambient: true`, `particles: true`, `icon: true` | 为玩家施加原版药水效果 |

```yaml
actions:
  notify:
    type: title
    main-title: '&a地牢已开启'
    sub-title: '&7祝你凯旋'
    fade-in: 10
    stay: 40
    fade-out: 10
  chime:
    type: sound
    sound: minecraft:entity.experience_orb.pickup
    volume: 1.0
    pitch: 1.2
```

---

## 命令、传送与跨服动作

| `type` | 必填字段 | 可选字段与默认值 | 说明 |
| --- | --- | --- | --- |
| `console_command` | `command` | 无 | 以控制台身份执行命令（无需前导 `/`） |
| `player_command` | `command` | 无 | 以玩家自身身份执行命令 |
| `op_command` | `command` | 无 | 临时赋予玩家 OP 身份执行命令（请谨慎使用） |
| `teleport` | `world`, `x`, `y`, `z` | `yaw`（默认保持当前）, `pitch`（默认保持当前） | 将玩家传送至指定世界与坐标 |
| `connect` | `server` | 无 | 通过 BungeeCord / Velocity 插件通道将玩家传送至指定子服 |

---

## 实体生成动作

| `type` | 必填字段 | 可选字段与默认值 | 说明 |
| --- | --- | --- | --- |
| `entity_spawn` | `entity` | `world`, `x`, `y`, `z`（省略 `world` 则取玩家当前位置；填写 `world` 时 `x/y/z` 必填） | 生成原版实体（Bukkit `EntityType`） |
| `mythicmobs_spawn` | `entity` | `level: 1`, `world`, `x`, `y`, `z` | 生成 MythicMobs 自定义生物 |

---

## 菜单交互与聊天输入动作

| `type` | 必填字段 | 可选字段与默认值 | 说明 |
| --- | --- | --- | --- |
| `open_menu` | `menu` | 无 | 为玩家打开 `menus/` 下指定 ID 的菜单 |
| `close` | 无 | 无 | 关闭玩家当前打开的菜单 |
| `back` | 无 | `menu`（历史菜单栈为空时的后备菜单 ID） | 返回上一级打开的菜单 |
| `update_gui` | 无 | 无 | 原地刷新当前菜单所有槽位的物品与显示条件 |
| `update_title` | 无 | 无 | 原地刷新当前菜单标题 |
| `prompt` | `prompt`（或 `description`）, `actions` | `cancel-actions`（取消时动作）, `reopen-on-submit`（默认 `false`）, `reopen-on-cancel`（默认 `true`） | 关闭菜单并在聊天栏等待玩家输入（60 秒超时，输入 `cancel` 取消）。提交后将 `{arg}`（整行）与 `{arg_1}`、`{arg_2}`…（按空格分词）注入 `actions` |

{% hint style="warning" %}
切勿将玩家自由输入的 `{arg}` 直接拼接到 `console_command` 或 `op_command` 中，以防命令注入漏洞。
{% endhint %}

---

## 流程控制动作

| `type` | 必填字段 | 可选字段 | 说明 |
| --- | --- | --- | --- |
| `delay` | `time`（`>= 0` tick）, `actions` | 无 | 延迟指定 tick（20 ticks = 1 秒）后异步执行 `actions` |
| `chance` | `rate`（`0 ~ 100`）, `actions` | 无 | 按百分比概率 `rate` 决定是否执行 `actions` |
| `any` | `actions` | `amount`（默认 `1`） | 从 `actions` 中随机抽取 `amount` 条不重复执行 |
| `conditional` | `conditions`, `actions` | 无（不满足分支可在 `conditions.not-meet-actions` 处理） | 检查通用[条件格式](condition-format.md)，全部满足时执行 `actions` |
