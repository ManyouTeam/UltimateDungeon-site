# 🕯️激活祭坛（`activate`）

玩家探索地牢找到目标房间中的祭坛方块并右键激活，累计激活满 `target` 座祭坛即达成目标。这是唯一默认 `completion: instant` 的目标类型（也可显式改为 `extract`）。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `target` | 整数 / 动态配置 | 是 | `1 ~ 16` | 需要激活的祭坛总数；支持 `by-difficulty` / `by-size` / `by-party-size` 动态表达式 |
| `poi-tag` | 字符串 | 否 | `null`（匹配目标房内任意物理 `altar` POI）；正则 `[a-z0-9_:-]{1,64}` | 限定祭坛 POI 必须包含的标签名 |

> 注意：`activate` 禁止声明 `stages` 字段。

---

## `messages` 可用键与占位符

`activate` 不在 `/dungeon status` 输出额外自定义行，仅在目标祭坛上方渲染 POI 悬浮标签（需在 `config.yml` 开启 `instances.poi-labels: true`）：

| `messages` 键 | 必填 | 显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `poi-label` | 否 | 祭坛尚未激活时的悬浮标签 | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`、`{dungeon_objective}`） |
| `poi-done-label` | 否 | 祭坛已被激活后的悬浮标签 | `{lang:...}` 及通用副本占位符 |

---

## 地图与 POI 要求

* 档案中必须包含至少 1 个带 `"objective"` 标签的非起点房间模板（起点房不可含匹配的目标 POI）。
* 每间带 `"objective"` 标签的房间模板内，必须**恰好包含 1 个**同时满足以下条件的 POI：
  * `type` 为 `altar`；
  * 已配置物理方块（`poi.block() != null`）；
  * 若目标配置了 `poi-tag`，该 POI 的 `tags` 必须包含该标签。
* 不带 `"objective"` 标签的房间模板不能包含匹配上述条件的 POI。
* 生成的地图房间总数必须严格大于本局解析出的 `target`（`target < rooms`），且不超过 `layout.maximum-tags.objective`。

---

## 完整 YAML 示例

```yaml
id: greyward_seals
type: activate
name: '{lang:pack-text.greyward_seals.name}'
start-message: '&e寻找并激活 &f{dungeon_target} &e座封印祭坛{dungeon_extract_hint}'
completion: extract
poi-tag: greyward_seal
target:
  by-size:
    small: 3
    large: 4
  default: 3
messages:
  poi-label: '&6✦ 右键激活封印祭坛'
  poi-done-label: '&7✓ 封印已激活'
```
