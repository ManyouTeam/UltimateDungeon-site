# 🔧按序修复设备（`repair`）

要求队伍严格按照 `stages` 声明的阶段顺序（第 1 阶段 → 第 2 阶段 → …）依次右键修复对应的祭坛控制点。若玩家提前点击尚未轮到的后续阶段控制点，交互会被拦截并发送语言键 `objective.repair-order`（附带 `{stage}` 提示当前应修复的阶段序号，从 `1` 开始）。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`repair` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `stages` | 字符串列表 | 是 | `1 ~ 16` 个不重复阶段 ID（每项匹配 `[a-z0-9_-]{1,64}`） | 按先后修复顺序排列的阶段标签列表；**仅 `repair` 允许声明 `stages`** |
| `target` | 整数 / 动态配置 | 否 | 默认等于 `stages` 长度；范围 `1 ~ stages.size()` | 填写时仅按顺序采用前 `target` 个阶段；支持动态表达式，解析结果不可超过 `stages` 长度 |

{% hint style="warning" %}
`repair` 使用 `stages` 匹配各阶段控制点，**禁止**同时声明 `poi-tag` 字段，否则加载报错。
{% endhint %}

---

## `messages` 可用键与占位符

`PoiDispatcher` 会根据每个控制点所属阶段（`stage`，1-based 显示给 `{stage}`）与当前已完成阶段数，自动切换 3 种悬浮标签：

| `messages` 键 | 必填 | 显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `poi-label` | 否 | **当前正轮到修复**的阶段控制点上方悬浮标签 | `{stage}`（当前控制点的阶段序号，从 `1` 开始）、`{lang:...}` 及通用副本占位符 |
| `poi-later-label` | 否 | **尚未轮到**的后续阶段控制点上方悬浮标签 | `{stage}`、`{lang:...}` 及通用副本占位符 |
| `poi-done-label` | 否 | **已完成修复**的阶段控制点上方悬浮标签 | `{stage}`、`{lang:...}` 及通用副本占位符 |

---

## 地图与 POI 要求

* 本局需要用到的前 `target` 个阶段中，**每一个阶段**都必须在档案的候选房间池中存在对应的非起点房间模板。
* 每个修复阶段房间模板必须满足：
  * 房间 `tags` 同时包含 `"objective"` 和**恰好 1 个**来自 `stages` 的阶段标签名；
  * 房间内必须**恰好包含 1 个** `type: altar` 且具备物理方块（`poi.block() != null`）的 POI，且该 POI 的 `tags` 也必须包含同一个阶段标签名；
  * 若某房间带有 `stages` 中的标签却没有匹配的物理 `altar` POI，或同时带有多个阶段标签，加载校验会直接报错。
* 生成的地图房间总数必须严格大于本局解析出的 `target`（`target < rooms`），且不超过 `layout.maximum-tags.objective`。

---

## 完整 YAML 示例

```yaml
id: mossdeep_pump_repair
type: repair
name: '{lang:objectives.mossdeep_pump_repair.name}'
start-message: '&e按顺序修复 &f{dungeon_target} &e处泵站阀门{dungeon_extract_hint}'
completion: extract
stages:
  - valve_intake
  - valve_filter
  - valve_main
  - valve_overdrive
target:
  by-difficulty:
    '<=2': 3
    '>=3': 4
messages:
  poi-label: '&a▶ 阶段 #{stage}：右键开启阀门'
  poi-later-label: '&c🔒 阶段 #{stage}：需先完成前置阀门'
  poi-done-label: '&7✓ 阶段 #{stage}：管路已连通'
```
