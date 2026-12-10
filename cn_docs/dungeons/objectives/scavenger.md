# 🎒分区寻物委托（`scavenger`）

开局时系统从 `entries` 委托池中按本局难度过滤并随机抽取最多 `draw` 种可在当前地图独立兑现的物资委托，利用二分图匹配为每种委托预留互不冲突的宝箱或刷怪点来源（并将剩余匹配该委托条件的同源点位一并绑定作为冗余来源）。本局总目标数 `target` 等于所有被抽中委托的 `amount` 之和：

* **`source: chest`**：打开（或破箱速掠）绑定宝箱时，系统将带有专属标记与材质的样本物品放入容器（优先第 `13` 格）；任意活跃队员将其收入背包后自动核销进度。
* **`source: kill`**：清空绑定 `mob` POI 的全部遭遇波次后自动核销 `1` 件该委托的进度（若世界为和平难度，则开局抽池时会自动跳过 `source: kill` 委托）。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`scavenger` 的 `completion` 默认值为 `extract`。

### 顶层专属字段

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `draw` | 整数 / 动态配置 | 是 | `1 ~ min(16, entries数量)` | 每局最多随机抽取的委托种类数；支持动态表达式 |
| `entries` | 映射节 | 是 | **`1 ~ 64` 条委托**（委托 ID 匹配 `[a-z0-9_:-]{1,64}`） | 候选委托池 |

### 委托条目字段（`entries.<委托ID>.*`）

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `name` | 字符串 | 是 | 非空字符串 | 委托样本的显示名称（支持 `{lang:...}`），同时用作宝箱样本物品名与状态栏 `{item}` |
| `hint` | 字符串 | 是 | 非空字符串 | 产出区域或来源提示文本（支持 `{lang:...}`），用于状态栏 `{hint}` |
| `material` | 字符串 | 是 | 有效非空气物品 `Material` | 样本物品使用的 Bukkit 材质名（如 `AMETHYST_SHARD`、`COPPER_INGOT`） |
| `amount` | 整数 / 区间 / 动态配置 | 是 | `1 ~ 16` | 该种委托需收集的件数；支持 `min~max` 闭区间与动态表达式（上限会自动受限于地图可用独立点位数） |
| `source` | 字符串 | 是 | `chest` 或 `kill` | 样本产出方式：`chest` 绑定 `loot` POI，`kill` 绑定 `mob` POI |
| `room-tag` | 字符串 | 否 | `null` | 限定样本产出点必须位于带有该标签的房间内 |
| `table` | 字符串 | 否 | `null` | 限定绑定表 ID：`source: chest` 时匹配最终生效的战利品表 ID；`source: kill` 时匹配最终生效的遭遇表 ID |
| `min-difficulty` | 整数 | 否 | `1`（范围 `>= 1`） | 允许该委托进入本局候选池的最低难度 |
| `max-difficulty` | 整数 | 否 | 不限（范围 `>= min-difficulty`） | 允许该委托进入本局候选池的最高难度 |

---

## `messages` 可用键与占位符

| `messages` 键 | 必填 | 用途与显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `line` | 否（强烈建议填写） | 开局、每次进度更新与 `/dungeon status` 时，逐条输出已抽中委托进度的模板 | `{item}`（委托样本名）、`{hint}`（来源提示）、`{found}`（已收集件数）、`{needed}`（需要件数）、`{lang:...}` 及通用副本占位符 |
| `cache-label` | 否 | 绑定了未收齐 `source: chest` 委托的宝箱上方悬浮标签（该委托收齐或该箱已计入后自动恢复普通箱标签） | `{item}`（委托样本名）、`{lang:...}` 及通用副本占位符 |

---

## 地图与 POI / 战利品表 / 遭遇表要求

* `scavenger` **不依赖** `"objective"` 房间标签，仅从非起点房间的常规可统计 POI（未被特殊房或房间事件占用）中匹配来源。
* 在每个合法难度下，`entries` 中必须至少有 1 条满足 `min-difficulty` / `max-difficulty` 的候选委托；且本局地图上至少要有 1 条委托能找到不低于其 `amount` 下限的独立 POI 点位，否则开局会报错。
* 若条目配置了 `room-tag` 或 `table`，请确保档案房间池中对应标签的房间与战利品表/遭遇表绑定能够稳定生成，且数量满足多条委托同时抽取时互不重叠的需求。

---

## 完整 YAML 示例

```yaml
id: mossdeep_commission
type: scavenger
name: '{lang:objectives.mossdeep_commission.name}'
start-message: '&e按委托清单收集全部 &f{dungeon_target} &e份地牢样本{dungeon_extract_hint}'
completion: extract
draw:
  by-size:
    small: 2
    large: 3
  default: 2
messages:
  line: '&7• {item} &f({found}/{needed}) &8— {hint}'
  cache-label: '&e✦ 委托样本箱：{item}'
entries:
  shard:
    name: '{lang:mossdeep.shard}'
    hint: '晶洞房间宝箱'
    material: AMETHYST_SHARD
    amount: 1~2
    source: chest
    room-tag: geode
    table: mossdeep_vein
  wheel:
    name: '{lang:mossdeep.wheel}'
    hint: '水磨坊宝箱'
    material: COPPER_INGOT
    amount: 1
    source: chest
    room-tag: mill
  badge:
    name: '{lang:mossdeep.badge}'
    hint: '矿井竖道守卫'
    material: IRON_NUGGET
    amount:
      '<=2': 1
      '>=3': 1~2
    source: kill
    room-tag: shaft
    min-difficulty: 2
```
