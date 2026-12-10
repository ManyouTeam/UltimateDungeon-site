# 💎寻找失落遗物（`recover`）

系统在目标房间的宝箱中生成带有本局专属标记的遗物物品（固定材质为回响碎片 `ECHO_SHARD`，开箱时优先放入容器第 `13` 格居中位置，若第 13 格非空则顺延至第一个空格；若开启破箱速掠也会直接生成掉落）。任意活跃队员将遗物收入背包后，系统自动检测并计入回收进度。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`recover` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `target` | 整数 / 动态配置 | 是 | `1 ~ 16` | 需要找回的遗物总数；支持 `by-difficulty` / `by-size` / `by-party-size` 动态表达式 |
| `poi-tag` | 字符串 | 否 | `null`（匹配目标房内任意物理 `loot` POI）；正则 `[a-z0-9_:-]{1,64}` | 限定遗物宝箱 POI 必须包含的标签名 |

> 注意：`recover` 禁止声明 `stages` 字段。

---

## `messages` 可用键与占位符

| `messages` 键 | 必填 | 用途与显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `relic-name` | 否 | 遗物物品（`ECHO_SHARD`）的显示名称，省略时为空字符串 | `{lang:...}`、颜色代码 |
| `poi-label` | 否 | 遗物尚未回收时，目标宝箱上方的悬浮标签 | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`） |
| `poi-done-label` | 否 | 遗物已回收计入进度后，目标宝箱上方的悬浮标签 | `{lang:...}` 及通用副本占位符 |

---

## 地图与 POI 要求

* 档案中必须包含至少 1 个带 `"objective"` 标签的非起点房间模板（起点房不可含匹配的目标 POI）。
* 每间带 `"objective"` 标签的房间模板内，必须**恰好包含 1 个**同时满足以下条件的 POI：
  * `type` 为 `loot`；
  * 已配置物理宝箱方块（`poi.block() != null`）；
  * 若目标配置了 `poi-tag`，该 POI 的 `tags` 必须包含该标签。
* 不带 `"objective"` 标签的房间模板不能包含匹配上述条件的 POI。
* 生成的地图房间总数必须严格大于本局解析出的 `target`（`target < rooms`），且不超过 `layout.maximum-tags.objective`。

---

## 完整 YAML 示例

```yaml
id: mossdeep_relics
type: recover
name: '{lang:objectives.mossdeep_relics.name}'
start-message: '&b从目标遗物箱中取回 &f{dungeon_target} &b枚回响遗物{dungeon_extract_hint}'
completion: extract
poi-tag: archive_relic
target:
  by-difficulty:
    '<=2': 2
    '>=3': 3
messages:
  relic-name: '&b✦ 苔井回响核心'
  poi-label: '&b✦ 遗物封存箱'
  poi-done-label: '&7✓ 遗物已回收'
```
