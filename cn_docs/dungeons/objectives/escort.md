# 🛡️护送斥候（`escort`）

玩家在目标房间右键信标控制点召唤一只悦灵（`Allay`）斥候并自动牵引栓绳，将其护送至任意撤离点（`extraction` POI）附近即可计入 `1` 次护送进度。累计成功送达 `target` 只斥候后达成目标。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`escort` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `target` | 整数 / 动态配置 | 是 | `1 ~ 16` | 需要成功护送至撤离点的斥候总数；支持动态表达式 |
| `poi-tag` | 字符串 | **是** | 非空，正则 `[a-z0-9_:-]{1,64}` | 召唤斥候的信标 `altar` POI 标签名（**必填**，省略会加载报错） |

> 注意：`escort` 禁止声明 `stages` 字段。

---

## 护送机制详解

* **信标召唤与显示**：右键目标信标后，斥候在 POI 的 `accessPoint` 位置生成（不可复制、不拾取物品、不因距离消失、头顶常显 `messages.entity-name`），并立即用栓绳牵引到交互玩家身上（向玩家发送语言键 `objective.escort-guide`）。护送期间，小地图会实时渲染斥候图标。
* **单次护送上限**：同一时间全队最多只能有 **`1` 只**活跃斥候。若当前已有斥候在场，点击任何信标或尝试抢夺另一名活跃队友牵引中的斥候，都会提示 `objective.escort-busy`。
* **断绳与重新牵引**：若栓绳因距离拉断或牵引者退出活跃状态，斥候会解除跟随记忆并停留在原地；任意活跃队友靠近斥候 **`6` 格**以内右键它即可重新牵引。
* **仇恨与友伤保护**：玩家无法伤害斥候（友伤事件会被取消）；但斥候周围 `6 × 3 × 6` 格内尚未锁定目标的副本怪物会主动转向攻击斥候。
* **死亡后重试**：若斥候被怪物击杀或实体失效，系统会自动清理当前护送状态，队伍可返回**原信标**重新召唤该斥候并再次护送。
* **送达判定**：当**斥候实体**与**当前牵引它的活跃玩家**同时进入任意 `extraction` 撤离点 **`4` 格**范围内时，判定护送成功：斥候被移除，原信标标记为已完成，目标进度 `+1`。

---

## `messages` 可用键与占位符

| `messages` 键 | 必填 | 用途与显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `entity-name` | **是** | 斥候悦灵头顶常显名称（**必填且不可为空**，否则加载报错） | `{lang:...}`、颜色代码 |
| `poi-label` | 否 | 信标尚未完成护送时的上方悬浮标签 | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`） |
| `poi-done-label` | 否 | 该信标的斥候已成功送达撤离点后的悬浮标签 | `{lang:...}` 及通用副本占位符 |

---

## 地图与 POI 要求

* 档案中必须包含至少 1 个带 `"objective"` 标签的非起点房间模板（起点房不可含匹配的目标 POI）。
* 每间带 `"objective"` 标签的房间模板内，必须**恰好包含 1 个**同时满足以下条件的 POI：
  * `type` 为 `altar`；
  * 已配置物理方块（`poi.block() != null`）；
  * POI 的 `tags` 包含目标配置的 `poi-tag`。
* 地图中必须存在可供送达判定的 `extraction` 撤离点 POI（通常位于起点房或规划的撤离传送门房）。
* 生成的地图房间总数必须严格大于本局解析出的 `target`（`target < rooms`），且不超过 `layout.maximum-tags.objective`。

---

## 完整 YAML 示例

```yaml
id: mossdeep_rescue
type: escort
name: '{lang:objectives.mossdeep_rescue.name}'
start-message: '&a找到 &f{dungeon_target} &a处斥候信标，并将其护送至撤离点{dungeon_extract_hint}'
completion: extract
poi-tag: scout_beacon
target: 1
messages:
  entity-name: '&b迷途微光斥候'
  poi-label: '&a✦ 右键呼唤斥候并牵引'
  poi-done-label: '&7✓ 斥候已安全撤离'
```
