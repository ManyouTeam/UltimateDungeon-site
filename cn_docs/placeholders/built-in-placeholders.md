# 🔧内置占位符

UltimateDungeon 在语言文件、Boss Bar、HUD 提示、房间事件文案以及菜单等位置内置了以下占位符，同时支持 **PlaceholderAPI**（当文本包含 `%...%` 且服务端启用了 PlaceholderAPI 时自动解析）。

---

## 副本运行全局占位符

以下占位符在玩家处于副本运行时（由主线程调度更新）可用：

| 占位符 | 说明 | 示例值 |
| --- | --- | --- |
| `{dungeon_profile}` | 当前地牢档案 ID | `mossdeep` |
| `{dungeon_theme}` | 当前地牢主题 ID | `mossdeep` |
| `{dungeon_state}` | 当前副本运行状态（小写） | `running` |
| `{dungeon_difficulty}` | 当前副本难度等级 | `2` |
| `{dungeon_affixes}` | 本局抽取的全部词缀显示名称（逗号分隔） | `幸运宝箱, 延长时限` |
| `{dungeon_objective_id}` | 当前目标配置 ID | `mossdeep_resonance` |
| `{dungeon_objective}` | 当前目标显示名称 | `共鸣精华` |
| `{dungeon_progress}` | 当前目标已完成进度 | `5` |
| `{dungeon_target}` | 当前目标总目标值 | `12` |
| `{dungeon_seconds}` | 剩余倒计时总秒数 | `330` |
| `{dungeon_time}` | 格式化后的剩余时间（`分:秒`） | `5:30` |
| `{dungeon_extract_hint}` | 当目标要求撤离（`completion: extract`）时自动拼接本地化撤离提示，否则为空 | ` 完成目标后前往撤离点` |
| `{dungeon_status}` | 通过房间 Power `room_control(operation: STATUS)` 写入的当前副本自定义状态文本 | `锻炉已激活` |
| `{dungeon_navigation}` | 指向最近未完成目标、撤离点或未探索洞穴的方向箭头、水平距离与高度差（开启 `navigation.compass-hud: true` 时自动显示，也可手动放入 BossBar/HUD） | `↗ 目标 26 米 （↓ 8 米）` |
| `{dungeon_minimap}` | 副本实时小地图（`resource_pack` 模式下输出 2D 位图字体序列；`unicode` 模式下按 `unicode-full-mode` 输出单行罗盘或网格；`shader` 模式下自动为空），详见[副本二维小地图](../features/minimap.md) | `[▲ N] N:■ E:▪ S:· W:? ◎▶NE` |
| `{dungeon_minimap_row_0}` ~ `{dungeon_minimap_row_8}` | 纯文本 2D 小地图的第 1 ~ 9 行（`0` 起始），适合嵌入侧边栏计分板插件 | `· · ■ ■ ·` |

---

## 房间与楼层占位符

| 占位符 | 说明 |
| --- | --- |
| `{dungeon_room}` | 玩家当前所在房间在档案 `room-names` 中配置的显示名称（位于走廊时显示 `hud.room-location-corridor`） |
| `{dungeon_room_id}` | 当前房间实例唯一 ID |
| `{dungeon_room_template}` | 当前房间模板 ID（位于走廊时为空） |
| `{dungeon_room_number}` | 当前房间编号（`1 ~ 总房间数`，位于走廊时为空） |
| `{dungeon_room_count}` | 本局地牢总房间数 |
| `{dungeon_room_task}` | 当前房间的任务提示（读取未完成的房间事件或特殊房间的 `task-title`，事件完成后或无任务时为空） |
| `{dungeon_floor}` | 当前楼层显示名称（来自 `layout.floors.<floor>.name`） |
| `{dungeon_floor_id}` | 当前楼层 ID（如 `upper`、`lower`、`forge`） |
| `{dungeon_floor_suffix}` | 带分隔符的楼层后缀（非空时自动格式化为 ` &7· &f<楼层名称>`） |
| `{dungeon_wave_remaining}` | 当前活跃波次剩余怪物数（无活跃波次时为 `0`） |
| `{dungeon_wave_size}` | 当前波次怪物总数（无活跃波次时为 `0`） |
| `{dungeon_wave_break_seconds}` | 波次间隔期间距离下一波开始的剩余秒数（非间隔期为 `0`） |
| `{dungeon_room_remaining}` | 当前房间全部遭遇组剩余怪物总数 |
| `{dungeon_room_total}` | 当前房间全部波次与遭遇组的怪物总数 |
| `{dungeon_room_kills}` | 当前房间事件或特殊房间已累计击杀数 |
| `{dungeon_room_kill_target}` | 当前房间事件或特殊房间配置的击杀目标数 |
| `{dungeon_room_progress}` | 当前房间事件或特殊房间已完成的机关/步骤数 |
| `{dungeon_room_steps}` | 当前房间事件或特殊房间配置的机关/总步骤数 |
| `{dungeon_room_seconds}` | 当前房间事件计时器剩余秒数（未启动时为 `0`） |
| `{dungeon_room_total_seconds}` | 当前房间事件计时器总时长（秒） |

> 上述全部房间与波次数值占位符（`{dungeon_wave_*}`、`{dungeon_room_*}`）同样可直接用于 [`boss_bar` 的 `progress` 数值表达式](../dungeons/profiles/rooms-and-hud.md#boss_bar-能力完整字段表)。

---

## 房间事件、目标与语言变量占位符

| 占位符 | 适用场景 | 说明 |
| --- | --- | --- |
| `{lang:<语言键>}` | 全局可用 | 引用当前玩家语言文件中 `override-lang.<语言键>` 下的文本，详见[高级语言管理](../features/advanced-language-managment.md) |
| `{var:<变量名>}` | 副本内 Power / HUD / 房间物体 | 读取通过 `state` 能力在 `scope: RUN` 下写入的数值变量（整数自动去小数点） |
| `{number:<数字>}` | 通用文本 | 去除数字末尾多余零（如 `1.50` → `1.5`） |
| `{seconds}` / `{step}` / `{progress}` / `{kills}` / `{target}` / `{missing}` | `room_message` 与控制点悬浮标签 | 分别表示房间事件剩余秒数、当前控制点序号、顺序步数、累计击杀、目标击杀或缺失前置房间标签 |
| `{remaining_seconds}` | `room_actions`（含 `title.sub-title` 等） | 读取当前 `room_timer` 截止前的剩余秒数（向上取整；未启动或已到期时为 `0`） |
| `{player}` / `{player_x}` / `{player_y}` / `{player_z}` / `{player_pitch}` / `{player_yaw}` / `{world}`（`{player_world}`） | 通用[动作格式](../format/action-format.md) | 触发玩家的名称、坐标、朝向与世界 |
| `{arg}` / `{arg_1}` / `{arg_2}`… | 菜单 `prompt` 动作 | 玩家聊天输入的整行文本与按空格拆分的第 N 个词 |
