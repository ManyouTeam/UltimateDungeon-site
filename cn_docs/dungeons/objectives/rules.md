# 📜规则与可行性检查（`rules`）

`bingo`（需要 **`4 ~ 64`** 条规则）与 `elixir`（需要 **`1 ~ 64`** 条规则）共用 `rules.<规则ID>` 配置结构（规则 ID 须匹配 `[a-z0-9_:-]{1,64}`）。

编写规则时，**必须严格区分相互独立的两层**：

1. **运行时计数层**（`name`、`trigger`、`conditions`、`amount`、`distinct`、`min-difficulty`、`max-difficulty`）：决定**局内发生什么事件时给这条规则加分**、如何去重以及目标次数/单次分值。
2. **开本前可行性检查层**（`require.*`）：只在**开局生成地图后、正式开打前**扫描整张地图，验证该规则能否完成并计算地图资源容量上限（防止生成死局）；**它完全不参与局内事件触发与条件过滤**！

{% hint style="warning" %}
**切勿混淆两层！**
* 只写 `require`（例如 `require: { source: chest, table: mossdeep_vein }`）而**不写** `conditions`，结果是开局会检查地图上有没有 `mossdeep_vein` 宝箱，但局内开**任意**宝箱都会触发 `on-loot-open` 并加分！
* 反过来，只写 `conditions` 而**不写** `require`，则开局不会校验地图上是否存在足够资源，在随机布局下可能抽到永远无法完成的死局任务（且在 `elixir` 中无法计入百分比目标的基准容量）。
* 只有不依赖地图有限资源的开放行为（例如喝药水、驻守计时等），才适合省略 `require`。
{% endhint %}

---

## 第一层：运行时计数层

单条规则 `rules.<规则ID>` 仅允许以下顶层键（除 `require` 外均属于运行时计数与抽池过滤层；出现未列出的字段会在加载时报错）：

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `name` | 字符串 | 否 | 默认使用规则 ID | 单行规则显示名（支持 `{lang:...}`），用于宾果盘面与精华来源清单 |
| `trigger` | 字符串 | **是** | 副本级触发器（见下方禁用列表） | 监听的副本事件触发器；只有本局实际激活/上盘的规则才会监听 |
| `conditions` | 映射节 | 否 | 无 | 标准 Power 条件节，所有条件通过时才计入本次事件 |
| `amount` | 整数 / 区间 / 动态配置 | **是** | `1 ~ 10000`；支持 `min~max` 闭区间与动态表达式 | 在 `bingo` 中表示**完成该格子所需的累计次数**；在 `elixir` 中表示**单次触发获得的精华点数** |
| `distinct` | 字符串 | 否 | `null`（不限） | 可选 `room` 或 `floor`：限制同一条规则在**同一个房间实例**或**同一个楼层**最多只计分 1 次 |
| `min-difficulty` | 整数 | 否 | `1`（范围 `>= 1`） | 允许该规则进入本局候选池的最低难度 |
| `max-difficulty` | 整数 | 否 | 不限（范围 `>= min-difficulty`） | 允许该规则进入本局候选池的最高难度 |

### `trigger` 允许与禁止范围

* 允许使用所有常规副本级触发器（如 `on-room-discovered`、`on-loot-open`、`on-mob-kill`、`on-room-clear`、`on-floor-enter`、`on-vein-harvest`、`on-altar-interact`、`on-room-event-complete`、`on-item-consume`、`on-run-tick` 等，完整列表见 [Power、触发器与计数机制](../powers/README.md)）。
* **严禁使用**：
  * `on-objective-progress`、`on-run-complete`、`on-run-fail`；
  * 房间流程专属的 `on-flow-*` 与宝箱陷阱专属的 `on-chest-trap`。

### 第三方 Power 手动推进规则

如果某条规则需要由外部 Power（例如房间事件或特殊机制）主动推进，可在其他 Power 的能力中使用：

```yaml
abilities:
  push_rule:
    type: advance_objective
    rule: my_rule_id
    amount: 1   # 可选，正整数 >= 1，默认 1
```

> 使用 `rule` 参数时，不能同时声明 `task` 或 `mode`；且同样不可在 `on-objective-progress` 中触发。

---

## 第二层：开本前可行性检查层（`require`）

`require` 是 `rules.<规则ID>` 下的可选映射节，**仅在开局准备阶段由 `ObjectiveLayoutScanner` 执行一次**。仅允许以下 5 个字段：

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `source` | 字符串 | **是** | `room`、`chest`、`encounter`、`vein`、`altar`、`room-event`、`floor` | 声明要统计的地图资源类型 |
| `room-tag` | 字符串 | 否 | `null`（正匹配 `[a-z0-9_:-]{1,64}`） | 仅统计带有该房间标签的房间内资源 |
| `table` | 字符串 | 否 | `null`（正匹配 `[a-z0-9_:-]{1,64}`） | 限定具体资源 ID（含义见下表）；**当 `source` 为 `room` 或 `floor` 时禁止声明 `table`** |
| `floor` | 字符串 | 否 | `null`（正匹配 `[a-z0-9_:-]{1,64}`） | 仅统计位于指定楼层 ID 内的资源 |
| `min` | 整数 | 否 | 省略时视为 `0`；填写时范围 `1 ~ 10000` | 手动指定最低地图容量门槛（见下方与 `amount` 的联动说明） |

### `require.source` 统计单位与 `table` 含义

| `require.source` | 开局扫描的地图资源范围 | 单个资源的默认容量单位 | `require.table` 的含义 |
| :--- | :--- | :--- | :--- |
| `room` | 所有非起点房间 | `1` / 间 | **禁止填写** |
| `chest` | 非起点房内常规物理 `loot` POI（未被特殊房/事件/标记占用） | 个人箱按队伍人数计，共享箱计 `1` | 最终绑定的战利品表 ID |
| `encounter` | 非起点房内常规 `mob` POI（和平难度下统计为 `0`） | `单点刷怪数 × 波次数` | 最终绑定的遭遇表 ID |
| `vein` | 非起点房内常规物理 `vein` POI | `1` / 处 | 最终绑定的战利品表 ID |
| `altar` | 非起点房内常规物理 `altar` POI（不含 `room_event_anchor` / `room_event_reward`） | `1` / 座 | 祭坛 POI 的 `id` |
| `room-event` | 本局已分配的随机房间事件 | `1` / 个 | 房间事件定义 ID |
| `floor` | 本局包含的所有非空楼层 | 按不同楼层去重计数 | **禁止填写** |

### `distinct` 与 `require.min` 如何影响容量判定

1. **`distinct` 对容量计算的影响**：
   * 若 `require.source` 为 `floor` 或规则配置了 `distinct: floor`，地图容量按匹配的**不同楼层数**去重计算；
   * 若规则配置了 `distinct: room`，地图容量按匹配的**不同房间实例数**去重计算；
   * 否则按上表的默认容量单位求和。
2. **`bingo` 中 `require.min` 的两种用法**：
   * **省略 `min`（默认 `0`）**：地图实际容量既是**准入门槛**（容量必须 `>= amount.min`），也是**抽样上限**（抽取的 `amount` 会被压到 `min(amount.max, 地图容量)` 以内）。
   * **显式填写 `min`（例如 `min: 1`）**：仅作为**存在性/门槛检查**（只要地图容量 `>= min` 即可入池），**不再**用地图容量去限制 `amount` 的上限——非常适合“在 `forge` 层驻守 `15` 秒”或“在某层击杀任意怪物”这类只要求楼层存在的规则。
3. **`elixir` 中的容量结算**：
   * 带 `require` 的规则要求 `地图容量 >= (min > 0 ? min : 1)` 才能激活，并向本局可统计总精华容量贡献 `地图容量 × 单次 amount` 点。

---

## 真实完整示例

下面展示 4 条典型规则，清晰体现两层如何配合使用：

```yaml
rules:
  # 1. 指定战利品表宝箱：运行时 conditions 过滤表 ID + regular，开局 require 校验同类宝箱容量
  stash:
    name: '开启晶脉宝箱'
    trigger: on-loot-open
    amount: 1~2
    conditions:
      ordinary:
        type: event_source
        regular: true
        id: mossdeep_vein
    require:
      source: chest
      table: mossdeep_vein

  # 2. 跨难度分档 + 楼层限定击杀：运行时限定楼层与常规怪，开局校验该楼层常规遭遇容量
  kill_in_forge:
    name: '在熔炉层击杀守卫'
    trigger: on-mob-kill
    min-difficulty: 2
    max-difficulty: 6
    amount:
      '<=2': 3~5
      '>=3 ;; <=4': 5~7
      '>=5': 8~10
    conditions:
      in_floor:
        type: run_floor
        floor: forge
      ordinary:
        type: event_source
        regular: true
    require:
      source: encounter
      floor: forge

  # 3. 楼层存在门槛（min: 1）：只要求本局存在 forge 层，不用楼层数压低 10 次驻守计数
  hold_forge:
    name: '在熔炉层驻守 10 秒'
    trigger: on-run-tick
    amount: 10
    conditions:
      in_floor:
        type: run_floor
        floor: forge
    require:
      source: floor
      floor: forge
      min: 1

  # 4. 每层只计一次的去重规则（distinct: floor）
  reach_cavern:
    name: '抵达洞窟层'
    trigger: on-floor-enter
    amount: 1
    distinct: floor
    conditions:
      floor:
        type: run_floor
        floor: cavern
    require:
      source: floor
      floor: cavern
```
