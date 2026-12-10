# 🎯地牢目标系统

地牢目标文件位于 `objectives/<目标ID>.yml`，决定本局副本的主线玩法、地图兴趣点（POI）匹配逻辑与通关条件。在地牢档案的 `objective` 中可指定单个目标 ID 或按权重随机抽取多个候选目标；如需按难度与规模筛选候选池，可配置档案的 `objective-pool`。

---

## 全部 10 种目标总览

| 类型（`type`） | 玩法定位 | 默认 `completion` | 依赖固定 `"objective"` 房 | 详情文档 |
| :--- | :--- | :--- | :--- | :--- |
| `activate` | 右键激活指定祭坛 POI | `instant` | 是 | [激活祭坛（activate）](activate.md) |
| `recover` | 从目标宝箱取出遗物并收入背包 | `extract` | 是 | [寻找失落遗物（recover）](recover.md) |
| `repair` | 按 `stages` 声明顺序依次修复控制点 | `extract` | 是 | [按序修复设备（repair）](repair.md) |
| `escort` | 从信标召唤悦灵斥候并牵引护送至撤离点 | `extract` | 是 | [护送斥候（escort）](escort.md) |
| `hunt` | 清空标记刷怪点的全部遭遇波次 | `extract` | 是 | [追猎标记守卫（hunt）](hunt.md) |
| `bingo` | 开局抽题组成宾果盘面，完成指定条数连线 | `extract` | 否 | [宾果连线（bingo）](bingo.md) |
| `elixir` | 按规则积攒精华点数，前往磁石点提交 | `extract` | 否 | [精华收集（elixir）](elixir.md) |
| `cake` | 按距离与区域线索依次寻获发光蛋糕 | `extract` | 否 | [蛋糕寻踪（cake）](cake.md) |
| `scavenger` | 按委托清单开箱或击杀收集专属样本 | `extract` | 否 | [分区寻物委托（scavenger）](scavenger.md) |
| `custom` | 通过 `powers` 自由编写单计数或多任务目标 | `extract` | 否 | [自定义目标（custom）](custom.md) |

> 使用 `bingo` 或 `elixir` 时，其 `rules` 节的完整规则与开局可行性校验语法请专页查阅：[规则与可行性检查（`rules`）](rules.md)。

---

## 通用顶层配置字段

所有 10 种目标均支持以下顶层字段：

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 正则 `[a-z0-9_:-]{1,64}` | 目标唯一 ID |
| `type` | 字符串 | 是 | 见上表 10 种类型 | 目标玩法类型 |
| `name` | 字符串 | 是 | 非空单行字符串 | 目标显示名（支持 `{lang:...}`），用于 BossBar、HUD 与 `/dungeon status` |
| `start-message` | 字符串 | 否 | `""`（空时不发送） | 开局向全队发送的玩法说明；支持 `{lang:...}` 及全部副本占位符（常用 `{dungeon_target}`、`{dungeon_extract_hint}`、`{dungeon_objective}`） |
| `completion` | 字符串 | 否 | `activate` 默认 `instant`，其余类型默认 `extract` | 通关结算时机：`instant` 表示目标达成瞬间直接触发全队通关结算；`extract` 表示达成后解锁撤离通关资格 |
| `messages` | 映射节 | 视类型而定（`escort` 必填 `entity-name`） | 空映射 | 目标专属的交互提示、POI 悬浮标签与 `/dungeon status` 模板；所有值必须为字符串，支持颜色代码、`{lang:...}` 及 `{dungeon_*}` 副本占位符 |
| `powers` | 映射节 | `custom` 必填，其余类型选填 | 无 | 仅在选中本目标的副本实例中生效的副本级 Power，写法见 [Power、触发器与计数机制](../powers/README.md) |

{% hint style="info" %}
**副本级 `powers` 的作用域限制**：
目标内的 `powers` 属于副本级（run-scoped），**不能**使用房间流程专属的 `on-flow-*` 与宝箱陷阱专属的 `on-chest-trap`。不仅 `custom` 可用，9 种内置目标也可以附加 `powers`（例如在 `on-objective-progress` 时给队友加速或刷出额外效果），内置玩法与通关判定照常运行。
{% endhint %}

{% hint style="info" %}
**5 类经典 POI 型目标（`activate`、`recover`、`repair`、`escort`、`hunt`）通用地图约束**：
* 依赖带有 `"objective"` 房间标签的非起点房间模板（起点房不可作为目标房）。
* 每间带 `"objective"` 标签的房间内必须**恰好包含 1 个**匹配该目标规则的 POI；不带 `"objective"` 标签的房间不能包含匹配该目标的 POI。
* 档案实际生成的房间总数必须**严格大于**解析出的 `target`（即 `target < rooms`），且不超过 `layout.maximum-tags.objective`（如已配置），同时不能小于 `layout.shortcut-progress`。
{% endhint %}

---

## 动态数值表达式（`ObjectiveSetting`）

以下目标字段除了可以填写固定数值外，还支持按**本局难度**、**档案规模**与**队伍人数**动态解析：

* **支持动态选择器的目标值字段**：`activate`、`recover`、`repair`、`escort`、`hunt`、`elixir`、`cake` 的 `target`；`custom` 单计数模式的 `target`；`bingo` 的 `size` 与 `lines`；`scavenger` 的 `draw`。
  * 注意：`custom` 多子任务模式的 `tasks.<ID>.target` **仅接受固定整数**，不支持动态选择器。
* **支持闭区间 `min~max` 与动态选择器的规则/条目数值**：`bingo` 与 `elixir` 的 `rules.<规则ID>.amount`（`1 ~ 10000`），以及 `scavenger` 的 `entries.<委托ID>.amount`（`1 ~ 16`）。区间形式如 `5~10`（两端闭区间，由本局种子、内容版本与规则/条目 ID 确定性抽取）。
* **难度门槛过滤**：`bingo` / `elixir` 的 `rules.<规则ID>` 与 `scavenger` 的 `entries.<委托ID>` 支持可选字段 `min-difficulty`（默认 `1`，须 `>= 1`）与 `max-difficulty`（默认不限，须 `>= min-difficulty`），用于在开局抽池前过滤不适用的条目。

### 1. 简写按难度分档与复合区间（`;;`）

如果只需要按本局难度分档，可以直接在字段下写比较表达式（省略外层 `by-difficulty:`），系统按书写顺序匹配第一个命中的条件：

* **单条件**：`>=`、`<=`、`==`、`=`、`>`、`<` 后接非负整数，或直接写纯数字表示精确匹配（如 `'<=2'`、`'3'`、`'>=4'`）。
* **复合区间（`;;`）**：用 `;;` 连接多个条件表示“同时满足（逻辑与）”，例如 `'>=2 ;; <=4'` 表示难度 `2 ~ 4`（含端点）。
* **兜底分支**：同级可写可选的 `default`，在前面的条件都未命中时使用。

```yaml
amount:
  '<=2': 3~5
  '>=3 ;; <=4': 5~7
  '>=5': 8~10
  default: 4
```

### 2. 多维嵌套：`by-difficulty` / `by-size` / `by-party-size`

需要组合多个维度时，显式使用维度键逐层嵌套：

| 维度键 | 匹配依据 | 分支键语法 |
| :--- | :--- | :--- |
| `by-difficulty` | 本局难度整数 | 比较表达式与 `;;` 复合区间（如 `'<=2'`、`'>=3 ;; <=4'`） |
| `by-size` | 档案 `layout.sizes` 的规模 ID；未配置 `layout.sizes` 时固定匹配 `fixed` | 匹配 `[a-z0-9_-]{1,64}` 的规模名 |
| `by-party-size` | 本局队伍人数 | 比较表达式与 `;;` 复合区间 |
| `default` | 当前层级所有分支均未命中时的兜底值（可嵌套下一维或直接填叶节点值） | 与维度键同级 |

* **同级唯一维度**：同一映射层级只能出现**一个**维度键（不可在同级并列 `by-difficulty` 与 `by-size`，必须嵌套），同级只允许额外搭配 `default`。
* **嵌套深度上限**：最多嵌套 **`6` 层**，超过 6 层会在配置加载时报错。
* **必须可解析**：如果在某合法的 `(难度, 规模, 队伍人数)` 组合下既未命中分支又缺少 `default`，加载校验时会直接报错。

```yaml
target:
  by-size:
    small: 3
    large:
      by-party-size:
        '<=2': 4
        '>=3 ;; <=4': 5
        '>=5': 6
  default: 4
```

### 3. 百分比目标（仅 `elixir`）

只有 `elixir` 的 `target` 支持百分比字符串（正则 `(?:[1-9]|[1-9][0-9]|100)%`，即 `1%` ~ `100%`），可写在固定值或动态选择器的叶节点中：

```yaml
target:
  by-difficulty:
    '<=2': '50%'
    '>=3': '70%'
```

百分比以本局地图中所有带 `require` 的有效规则可产出的总精华容量为基数**向上取整**（`ceil(capacity * percent / 100)`）；因此使用百分比时，当前难度下至少要有一条带 `require` 的有效规则。
