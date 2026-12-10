# ⚔️追猎标记守卫（`hunt`）

队伍需要定位目标房间中被标记的刷怪点（`mob` POI），并清空该遭遇点生成的**全部波次**怪物；每肃清 1 处标记遭遇点即计入 `1` 点进度，累计肃清 `target` 处即达成目标。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`hunt` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `target` | 整数 / 动态配置 | 是 | `1 ~ 16` | 需要肃清的标记遭遇点总数；支持动态表达式 |
| `poi-tag` | 字符串 | **是** | 非空，正则 `[a-z0-9_:-]{1,64}` | 目标 `mob` POI 必须包含的标签名（**必填**，省略会加载报错） |

> 注意：`hunt` 禁止声明 `stages` 字段。

---

## `messages` 可用键与占位符

`hunt` 的 `mob` POI 不需要实体方块，但只要 `instances.poi-labels: true`，系统仍会在该目标点位上方渲染待击杀与已完成两种悬浮标签：

| `messages` 键 | 必填 | 显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `poi-label` | 否 | 追猎点尚未肃清时的上方悬浮标签 | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`） |
| `poi-done-label` | 否 | 追猎点全部波次已肃清后的上方悬浮标签 | `{lang:...}` 及通用副本占位符 |

---

## 地图与 POI 要求

* 档案中必须包含至少 1 个带 `"objective"` 标签的非起点房间模板（起点房不可含匹配的目标 POI）。
* 每间带 `"objective"` 标签的房间模板内，必须**恰好包含 1 个**同时满足以下条件的 POI：
  * `type` 为 `mob`（无需物理方块）；
  * POI 的 `tags` 包含目标配置的 `poi-tag`。
* 不带 `"objective"` 标签的房间模板不能包含匹配上述条件的 POI。
* 生成的地图房间总数必须严格大于本局解析出的 `target`（`target < rooms`），且不超过 `layout.maximum-tags.objective`。
* 请确保对应服务器世界**不是和平难度**（Peaceful），否则遭遇怪物无法正常生成。

---

## 完整 YAML 示例

```yaml
id: mossdeep_warden_hunt
type: hunt
name: '{lang:objectives.mossdeep_warden_hunt.name}'
start-message: '&c肃清 &f{dungeon_target} &c处被标记的督军驻点{dungeon_extract_hint}'
completion: extract
poi-tag: marked_warden
target:
  by-difficulty:
    '<=2': 2
    '>=3': 3
messages:
  poi-label: '&c⚔ 标记追猎点'
  poi-done-label: '&7✓ 追猎点已肃清'
```
