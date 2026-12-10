# 🎂蛋糕寻踪（`cake`）

开局时系统在全图非起点房间的合格物理 POI 中随机抽取 `target` 个不同房间的点位，按顺序每次激活 **`1` 个**发光蛋糕（`CAKE` `ItemDisplay`）。玩家通过开局提示、进度更新或 `/dungeon status` 获取下一块蛋糕所在的区域名与水平直线距离，循迹找到并右键交互后，当前蛋糕消失并刷出下一块，累计寻获 `target` 块即达成目标。

---

## 配置字段

通用顶层字段（`id`、`type`、`name`、`start-message`、`completion`、`messages`、`powers`）见 [地牢目标系统总览](README.md#通用顶层配置字段)。`cake` 的 `completion` 默认值为 `extract`。

| 字段 | 类型 | 必填 | 默认值 / 校验范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `target` | 整数 / 动态配置 | 是 | `1 ~ 64` | 需要依次寻获的蛋糕总数；支持动态表达式 |
| `marker-tag` | 字符串 | 否 | `null`（从任意合格物理 `loot` / `altar` POI 抽取） | 限定候选蛋糕点位必须包含的 POI 标签名 |

---

## `messages` 可用键与占位符

| `messages` 键 | 必填 | 用途与显示时机 | 可用占位符 |
| :--- | :--- | :--- | :--- |
| `marker-label` | 否 | 当前已激活蛋糕上方的悬浮标签（找到后随蛋糕切换至下一个点位） | `{lang:...}` 及通用副本占位符（如 `{dungeon_progress}`、`{dungeon_target}`） |
| `trail` | 否（强烈建议填写） | 开局、每次找到蛋糕后及 `/dungeon status` 时发送的寻踪线索（当仍有未找到的蛋糕时发送） | `{area}`（目标蛋糕所在区域名）、`{distance}`（玩家到该蛋糕中心的四舍五入水平格数距离）、`{lang:...}` 及通用副本占位符 |

{% hint style="info" %}
**`{area}` 区域名称解析规则**：
系统会读取目标蛋糕所在房间的标签，取其中与档案 `layout.district-tags` 匹配的第一个标签（按字母序），再到档案 `district-names` 中查找显示名（支持 `{lang:...}`）；如果该房间没有匹配任何分区标签，则回退为本局主题 ID（并将下划线 `_` 替换为空格）。
{% endhint %}

---

## 地图与 POI 要求

* `cake` **不依赖** `"objective"` 房间标签。
* 系统在**每间非起点房间内最多只抽取 `1` 个**蛋糕候选点位，因此本局生成的地图中必须至少有 **`target` 间不同的非起点房间**各自包含至少 1 个合格的候选 POI：
  * `type` 为 `loot` 或 `altar`，且已配置物理方块（`poi.block() != null`）；
  * 未被起点房、特殊房（`spawns`/`controls`/`reward`）或房间事件（`control`/`reward`/`room_event_anchor`/`room_event_reward`）占用；
  * 若配置了 `marker-tag`，该 POI 的 `tags` 必须包含该标签。
* 若合格点位数量少于 `target`，开局时会直接报错。

---

## 完整 YAML 示例

```yaml
id: mossdeep_trail
type: cake
name: '{lang:objectives.mossdeep_trail.name}'
start-message: '&e循着线索依次找到 &f{dungeon_target} &e块秘境蛋糕（可随时输入 /dungeon status 查看距离）{dungeon_extract_hint}'
completion: extract
target:
  by-size:
    small: 2
    large: 4
  default: 3
messages:
  marker-label: '&d🎂 右键拾取秘境蛋糕'
  trail: '&7下一块蛋糕位于 &f{area} &7区域，水平距离约 &e{distance} &7格'
```
