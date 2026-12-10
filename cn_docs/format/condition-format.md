# ⚖️条件格式

条件格式用于地牢档案的入场条件（`entry.conditions`）、撤离条件（`extraction.conditions`）、菜单打开条件（`conditions`）、菜单按钮的可见与点击条件（`display-conditions` / `conditions`），以及动作中的 `conditional` 分支。

---

## 通用修饰选项

同一 `conditions:` 映射下的所有具名条目默认使用**逻辑 AND（全部满足才通过）**。

| 选项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `type` | 字符串 | 必填 | 条件类型 ID（共 9 种内置类型） |
| `click-type` | 字符串 | 不限 | 仅用于菜单按钮点击条件：指定玩家使用特定点击方式时才检查此条件 |
| `meet-actions` | 动作节 | 空 | 该条条件判断为 `true` 时执行的[动作格式](action-format.md) |
| `not-meet-actions` | 动作节 | 空 | 该条条件判断为 `false` 时执行的[动作格式](action-format.md)（也可直接写在 `conditions:` 同级） |

```yaml
conditions:
  not-meet-actions:
    deny:
      type: message
      message: '&c你不满足进入该地牢的条件！'
  1:
    type: permission
    permission: 'dungeon.mossdeep.enter'
```

---

## 全部 9 种内置条件类型

| `type` | 必填字段 | 说明与示例 |
| --- | --- | --- |
| `permission` | `permission` | 检查玩家是否拥有指定权限节点 |
| `world` | `world` | 检查玩家当前所在世界名称是否精确匹配 |
| `biome` | `biome` | 检查玩家当前位置所处的生物群系名称 |
| `game_mode` | `modes`（非空字符串列表） | 检查玩家当前游戏模式（如 `[survival, adventure]`），支持 `survival`、`creative`、`adventure`、`spectator` |
| `menu` | `menu` | 检查玩家当前打开的插件菜单 ID |
| `menu_type` | `menu-type` | 检查当前菜单类型（当前所有通用菜单类型均为 `common`） |
| `placeholder` | `placeholder`, `rule`, `value` | 比较占位符/文本值与目标值（支持 PlaceholderAPI 与内置占位符），运算符见下表 |
| `any` | `conditions`（子条件节） | 逻辑 OR：子条件中只要满足**任意 1 条**即通过 |
| `not` | `conditions`（子条件节） | 逻辑 NOT：子条件组**不满足**时才视为通过 |

### `placeholder` 条件支持的 `rule` 运算符

| 运算符 | 比较方式 | 含义 |
| --- | --- | --- |
| `==` | 字符串精确相等 | 左侧文本完全等于 `value` |
| `!=` | 字符串不等 | 左侧文本不等于 `value` |
| `*=` | 字符串包含 | 左侧文本包含 `value` |
| `=*` | 被包含 | `value` 包含左侧文本 |
| `!*=` | 不包含 | 左侧文本不包含 `value` |
| `!=*` | 不被包含 | `value` 不包含左侧文本 |
| `>=` / `>` / `=` / `<` / `<=` | 精度数值比较（`BigDecimal`） | 将两侧解析为十进制数字进行大小比较（无法解析为数字时返回 `false`） |

```yaml
conditions:
  allowed_gamemode:
    type: game_mode
    modes:
      - survival
      - adventure
  min_level:
    type: placeholder
    placeholder: '%player_level%'
    rule: '>='
    value: '15'
  either_rank:
    type: any
    conditions:
      vip:
        type: permission
        permission: 'group.vip'
      mvp:
        type: permission
        permission: 'group.mvp'
```
