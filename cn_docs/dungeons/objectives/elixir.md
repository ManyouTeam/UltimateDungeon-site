# 🧪精华收集（`elixir`）

队伍通过完成 `rules` 中声明的各类事件行为积攒精华点数；同时开局会在地图中随机选定 `1` 处物理 POI，在其上方生成发光的磁石（`LODESTONE` `ItemDisplay`）作为提交点。蓄满 `target` 点精华后，队伍必须前往该提交点右键交互完成注入，才算真正达成目标。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`elixir` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `target` | 整数 / 百分比 / 动态配置 | 是 | 固定整数 `1 ~ 100000`，或百分比 `1% ~ 100%` | 需收集的精华总点数；支持动态表达式，百分比以本局可统计来源的总精华容量为基数向上取整 |
| `marker-tag` | 字符串 | 否 | `null`（从任意合格物理 `loot` / `altar` POI 抽取） | 限定提交点只能从带有该标签的物理 POI 中抽取 |
| `rules` | 映射节 | 是 | **`1 ~ 64` 条规则** | 精华获取规则池，完整语法见 [规则与可行性检查（`rules`）](rules.md)；此处 `amount` 表示单次触发获得的精华点数 |

{% hint style="warning" %}
**点数上限与百分比规则**：
* 使用百分比目标（如 `target: '65%'`）时，当前难度下**至少必须有 1 条带 `require` 的有效规则**，否则校验报错。
* 当所有激活规则都声明了 `require` 时，固定数值 `target` 若高于本局地图实际可统计总容量，会被自动压低到可统计总容量；若存在不带 `require` 的开放来源规则，则固定 `target` 保持原值不变。
* 仅靠积攒满点数不会自动通关，必须右键发光磁石提交（`submitted = true`）后目标才进入就绪状态。
{% endhint %}

---

## `messages` 可用键与占位符

`elixir` 在每次点数变化时不会刷屏输出状态，仅在开局、右键提交点与 `/dungeon status` 时使用以下键：

| `messages` 键 | 必填 | 用途与显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `marker-label` | 否 | 发光磁石提交点上方的悬浮标签（提交完成后自动消失） | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`） |
| `insufficient` | 否 | 精华尚未集满时右键提交点的提示消息 | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`） |
| `submitted` | 否 | 精华集满后右键提交成功时的提示消息 | `{lang:...}` 及通用副本占位符 |
| `source` | 否 | `/dungeon status`（及开局）逐条列举当前激活获取途径的模板 | `{source}`（规则显示名）、`{amount}`（单次触发获得点数）、`{lang:...}` 及通用副本占位符 |
| `location` | 否 | `/dungeon status`（及开局，未提交前）提示磁石提交点坐标的模板 | `{x}`、`{y}`、`{z}`（提交点方块整数坐标）、`{lang:...}` 及通用副本占位符 |

---

## 地图与 POI 要求

* `elixir` **不依赖** `"objective"` 房间标签。
* 地图中必须至少有 **`1` 间非起点房间**包含至少 1 个合格的提交点候选 POI：
  * `type` 为 `loot` 或 `altar`，且已配置物理方块（`poi.block() != null`）；
  * 未被起点房、特殊房（`spawns`/`controls`/`reward`）或房间事件（`control`/`reward`/`room_event_anchor`/`room_event_reward`）占用；
  * 若配置了 `marker-tag`，该 POI 的 `tags` 必须包含该标签。
* 选作提交点的那个 POI 会从 `rules` 的地图容量统计中扣除（且系统会优先挑选对规则容量影响最小的候选点位），同时本局可统计精华总量必须 `> 0`。

---

## 完整 YAML 示例

```yaml
id: mossdeep_resonance
type: elixir
name: '{lang:objectives.mossdeep_resonance.name}'
start-message: '&d收集 &f{dungeon_target} &d点共鸣精华并注入共鸣磁石{dungeon_extract_hint}'
completion: extract
target:
  by-difficulty:
    '<=2': '55%'
    '>=3': '70%'
messages:
  marker-label: '&d✦ 共鸣磁石（右键注入精华）'
  insufficient: '&c精华尚不足 {dungeon_target} 点（当前 {dungeon_progress}）！'
  submitted: '&a✦ 精华注入完成！可以前往撤离点。'
  source: '&7• {source}：&f+{amount}'
  location: '&7共鸣磁石坐标：&f{x}, {y}, {z}'
rules:
  explore:
    trigger: on-room-discovered
    name: '发现新房间'
    amount: 1
    require:
      source: room
  loot:
    trigger: on-loot-open
    name: '开启常规宝箱'
    amount: 2
    require:
      source: chest
    conditions:
      ordinary:
        type: event_source
        regular: true
  kill:
    trigger: on-mob-kill
    name: '击杀常规守卫'
    amount: 1
    require:
      source: encounter
    conditions:
      ordinary:
        type: event_source
        regular: true
```
