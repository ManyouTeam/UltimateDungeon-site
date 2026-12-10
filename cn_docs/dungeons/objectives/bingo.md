# 🃏宾果连线（`bingo`）

开局时系统根据本局难度与实际生成的地牢布局容量，从 `rules` 候选池中筛选出可完成的规则，按本局种子随机抽取 `size × size` 条组成宾果盘面。队伍完成横行、竖列（及可选两条对角线）达到 `lines` 条连线即达成目标。开局、每次进度变化及执行 `/dungeon status` 时都会向玩家渲染当前盘面。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`bingo` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `size` | 整数 / 动态配置 | 是 | `2 ~ 5` | 期望盘面边长（如 `3` 表示 `3×3` 共 9 格）；支持动态表达式 |
| `lines` | 整数 / 动态配置 | 是 | `1 ~ 2*size + (diagonals ? 2 : 0)` | 通关所需完成的连线数；支持动态表达式（加载与开局时均校验不超过当前 `size` 允许的最大连线数） |
| `diagonals` | 布尔 | 否 | `true` | 是否允许主副两条对角线计入连线 |
| `rules` | 映射节 | 是 | **`4 ~ 64` 条规则** | 宾果候选格子任务池（至少 4 条才能填满最小 `2×2` 盘面），完整语法见 [规则与可行性检查（`rules`）](rules.md) |

{% hint style="info" %}
**自适应缩盘与死局防护**：
开局扫描本局地图后，系统会过滤掉不满足难度或地图容量低于 `amount` 下限的规则；若剩余可用规则数不足 `size × size`，会自动缩小边长为 `floor(sqrt(可用规则数))` 并将 `lines` 压到新盘面允许的上限内。若最终连 `2×2`（4 条可用规则）都凑不齐，则会报错阻止开出死局。
{% endhint %}

---

## `messages` 可用键与占位符

`/dungeon status` 与每次进度更新时，系统按行把每个格子格式化为 `<前缀><规则显示名> <当前值>/<目标值>`，用 `cell-separator` 拼接后填入 `row` 模板发送给玩家：

| `messages` 键 | 必填 | 默认值 | 说明与可用占位符 |
| :--- | :--- | :--- | :--- |
| `row` | 否（建议必填，省略则不输出盘面行） | 无 | 每行盘面的消息模板；支持 `{row}`（该行拼接后的全部格子文本）、`{lang:...}` 及通用副本占位符 |
| `cell-done-prefix` | 否 | `&a✓ ` | 已完成格子的前缀样式 |
| `cell-pending-prefix` | 否 | `&7` | 未完成格子的前缀样式 |
| `cell-separator` | 否 | ` &8\| ` | 同一行相邻格子之间的分隔符 |

---

## 地图与条件要求

* `bingo` **不依赖** `"objective"` 房间标签，也不强制生成任何专用标记 POI。
* 唯一要求是：在每个合法难度下，本局地图配合 `rules.*.require` 与 `min-difficulty` / `max-difficulty` 至少能筛选出 **`4` 条**可达成规则（建议为 `3×3` 盘面准备 `12` 条以上覆盖不同玩法维度的候选规则）。
* 关于 `rules` 中“运行时触发计数层”与“开本前可行性检查层”的详细写法与字段校验，请务必参阅 [规则与可行性检查（`rules`）](rules.md)。

---

## 完整 YAML 示例

```yaml
id: mossdeep_delvers
type: bingo
name: '{lang:objectives.mossdeep_delvers.name}'
start-message: '&e完成任意 &f{dungeon_target} &e条宾果连线{dungeon_extract_hint}'
completion: extract
size:
  by-size:
    small: 2
    large: 3
  default: 3
lines: 1
diagonals: true
messages:
  row: '&8[&6宾果&8] {row}'
  cell-done-prefix: '&a✓ '
  cell-pending-prefix: '&7'
  cell-separator: ' &8| '
rules:
  trail:
    trigger: on-room-discovered
    name: '探索房间'
    amount: 3~5
    require:
      source: room
  pack:
    trigger: on-loot-open
    name: '开启常规宝箱'
    amount: 2~4
    require:
      source: chest
    conditions:
      ordinary:
        type: event_source
        regular: true
  watch:
    trigger: on-mob-kill
    name: '击杀常规守卫'
    amount:
      '<=2': 3~4
      '3': 4~6
      '>=4': 6~8
    require:
      source: encounter
    conditions:
      ordinary:
        type: event_source
        regular: true
  clear_rooms:
    trigger: on-room-clear
    name: '清空房间'
    amount: 2~3
    require:
      source: room
  drink_potion:
    trigger: on-item-consume
    name: '饮用药水'
    amount: 1~2
    conditions:
      item:
        type: item_type
        materials:
          - POTION
```
