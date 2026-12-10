# ⚡自定义目标（`custom`）

当 9 种内置玩法无法覆盖你的设计（例如矿脉采集、特定楼层驻守、无伤防卫或复合多阶段机制）时，可使用 `type: custom` 搭配 `powers` 事件触发器、`advance_objective` 能力与 `objective_progress` 条件自由编写目标逻辑。

---

## 单计数模式 vs 多子任务模式

`custom` 目标必须填写 `powers` 节，并在 **`target`** 与 **`tasks`** 之间**严格二选一**（不可同时配置）：

| 模式 | 配置方式 | 校验范围与限制 | 动态表达式支持 | 完成判定 |
| :--- | :--- | :--- | :--- | :--- |
| **单计数模式** | 顶层 `target` | `1 ~ 100000` | **支持** `by-difficulty` / `by-size` / `by-party-size` 动态选择器 | `progress >= target` |
| **多子任务模式** | 顶层 `tasks.<任务ID>` | `1 ~ 32` 个命名任务（ID 匹配 `[a-z0-9_:-]{1,64}`）；每项 `target` 为 `1 ~ 100000`，且**所有子任务 `target` 总和必须 `<= 100000`** | **不支持**（`tasks.<ID>.target` 仅接受固定整数） | **每项子任务各自达到其 `target`**（总进度为各项得分之和） |

### 多子任务字段（`tasks.<任务ID>.*`）

每个子任务仅允许以下 2 个字段（出现其他字段会加载报错）：

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `name` | 字符串 | 否 | 默认使用任务 ID | 单行显示名（支持 `{lang:...}`），用于 `/dungeon status` 输出 |
| `target` | **固定整数** | 是 | `1 ~ 100000`（所有任务之和 `<= 100000`） | 该子任务需达成的目标值（不可填动态选择器） |

---

## `powers` 事件推进与 `advance_objective`

在 `custom` 目标的 `powers` 中（作用域为副本级，不可使用 `on-flow-*` 与 `on-chest-trap`），通过 `type: advance_objective` 能力修改目标计数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `mode` | 字符串 | 否 | `add` | 计数模式：`add`（累加，支持负数扣减）、`set`（直接设为 `amount`）、`reset`（归零） |
| `amount` | 整数 | 否 | `1` | 变更数值；结果会自动钳制在 `[0, target]` 区间内。**当 `mode: reset` 时禁止声明 `amount`** |
| `task` | 字符串 | 多任务模式下 `add`/`set` 必填 | 无 | 指定要改写的子任务 ID（须存在于 `tasks` 中）。多任务模式下 `mode: reset` 若省略 `task`，会**清零全部子任务** |

{% hint style="warning" %}
**防递归与事件通知规则**：
* 只有在计数实际发生变化时，才会触发进度通知、`on-objective-progress` 触发器与 BossBar 刷新。
* 在 `on-objective-progress` 触发器内调用带 `mode` / `amount` / `task` 的 `advance_objective` 会被安全忽略，避免无限递归。
* 若在 `advance_objective` 中省略全部参数（`mode`、`amount`、`task`、`rule` 均不填），则会尝试按传统交互方式提交玩家准星 `6` 格内指向的 POI 方块。
{% endhint %}

### 配合 `objective_progress` 条件判断进度

在 `conditions` 中可使用 `type: objective_progress` 判断当前目标或单个子任务的状态：

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `min` | 整数 | 否 | `0` | 进度下限（含） |
| `max` | 整数 | 否 | 当前目标上限 | 进度上限（含，须 `>= min`） |
| `ready` | 布尔 | 否 | 不判断 | 目标（或指定 `task`）是否已达成 |
| `task` | 字符串 | 否 | 判断总进度 | 指定要检查的子任务 ID |

---

## BossBar 联动（`progress: objective`）

可在 `powers.on-run-start` 中使用 `type: boss_bar` 并设置 `progress: objective`，将自定义 BossBar 的进度条比例自动绑定到 `objectiveProgress / objectiveTarget`；每当 `advance_objective` 改写进度时，系统都会立即刷新全队 BossBar 文本与进度条：

```yaml
powers:
  on-run-start:
    abilities:
      goal_bar:
        type: boss_bar
        id: custom-goal
        title: '{dungeon_objective} · {dungeon_progress}/{dungeon_target}'
        color: GREEN
        progress: objective
```

---

## `messages` 说明

`custom` 目标**不内置消费任何 `messages.*` 键**：

* **多子任务模式**：开局、进度更新与 `/dungeon status` 会直接按 `tasks` 顺序逐行输出 `<任务 name> <当前值>/<目标值>`。
* **单计数模式**：`/dungeon status` 仅输出系统默认的目标进度行，不额外输出 `messages` 模板。
* 如需发送自定义提示、标题、动作栏或进度条，直接在 `powers` 中配置 `message`、`title`、`actionbar` 或 `boss_bar` 等能力即可。

---

## 完整 YAML 示例

### 示例 1：多子任务（采矿 + 清怪 + 阵亡重置）

```yaml
id: mine_and_defend
type: custom
name: '深井采矿与防卫'
start-message: '&e开采 &f5 &e处矿脉并击杀 &f10 &e名守卫（任意队员死亡将重置进度）{dungeon_extract_hint}'
completion: extract
tasks:
  veins:
    name: '&b开采矿脉'
    target: 5
  kills:
    name: '&c击杀守卫'
    target: 10
powers:
  on-vein-harvest:
    abilities:
      add_vein:
        type: advance_objective
        task: veins
        amount: 1
  on-mob-kill:
    conditions:
      ordinary:
        type: event_source
        regular: true
    abilities:
      add_kill:
        type: advance_objective
        task: kills
        amount: 1
  on-player-death:
    abilities:
      reset_all:
        type: advance_objective
        mode: reset
```

### 示例 2：单计数（动态目标 + 楼层驻守 + BossBar 联动）

```yaml
id: hold_cavern
type: custom
name: '{lang:objectives.hold_cavern.name}'
start-message: '&a前往 cavern 层累计驻守 &f{dungeon_target} &a次心跳后撤离{dungeon_extract_hint}'
completion: extract
target:
  by-difficulty:
    '<=2': 20
    '>=3': 35
powers:
  on-run-start:
    abilities:
      progress-bar:
        type: boss_bar
        id: hold-cavern-bar
        title: '{dungeon_objective} · {dungeon_progress}/{dungeon_target}'
        color: GREEN
        progress: objective
  on-run-tick:
    conditions:
      in-cavern:
        type: run_floor
        floor: cavern
      not-done:
        type: objective_progress
        ready: false
    abilities:
      hold:
        type: advance_objective
        mode: add
        amount: 1
```
