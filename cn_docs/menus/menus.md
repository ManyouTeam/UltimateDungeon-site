# 🔌菜单系统配置

UltimateDungeon 的所有物品栏菜单保存在 `plugins/UltimateDungeon/menus/` 目录中（支持子目录递归加载）。**去掉 `.yml` 后缀并转为小写的文件名即为菜单 ID**（所有子目录内的菜单 ID 不可重复）。

默认安装包自带两个示例菜单：`main.yml`（主菜单）和 `mossdeep_modes.yml`（在同一个苔井矿谷档案中选择任务）。

---

## 副本选物菜单（`loadout-menu.yml`）

用 `/dungeon loadout <档案>` 打开。文件位于 `plugins/UltimateDungeon/loadout-menu.yml`，与普通菜单分开配置。

**恢复自动选择**会立即删除该档案的已保存方案。用菜单里的指南针，或运行 `/dungeon loadout <档案> reset`。**清空选择**只清空菜单中的草稿；清空后再点保存，表示以后用空方案入场。选物超限或已保存方案失效时，点聊天里的「打开选物菜单」即可重新调整。

`layout` 恰好 6 行、每行 9 格，保留恰好 41 个 `@`。默认菜单上方是护甲和副手，中间是主背包，底行是快捷栏。

* `mirror-order` 可选。按界面从左到右、从上到下列出每个 `@` 对应的玩家槽位，`0–40` 各一次。省略时沿用 `0–40` 的顺序。快捷栏是 `0–8`，主背包是 `9–35`，靴子至头盔是 `36–39`，副手是 `40`。
* `mirror-empty` 可选。用玩家槽位号作为键，填写空槽时显示的物品配置。占位图标不会被选中，也不会带入地牢。
* `buttons` 为每个按钮字符配置 `display-item`，并各放一个 `status`、`clear`、`save`、`close` 动作。`fill` 和 `reset` 可省略；不带 `action` 的图标只作装饰。`mirror-lore` 定义已选、可选、不可选和物品点数提示。

标题和按钮可使用 `{profile}`，按钮还可使用 `{slots}`、`{max_slots}`、`{items}`、`{max_items}`、`{points}`、`{max_points}`；镜像物品的 `{points}` 显示所选数量占用的点数；未选时显示整组点数。可选的 `mirror-lore.amount` 使用 `{selected}`（带入件数）与 `{available}`（当前整组件数）。

左键选入全局和分类额度内能带的数量，再次左键清除该格的选择；右键加 1，Shift＋右键减 1。自动填充也可选入部分堆叠。点击保存才更新方案，没选中的数量留在副本外。

## 打开菜单与全局入口

* **游戏内打开默认菜单**：`/dungeon menu`（打开 `config.yml` 中 `menu.default-menu` 指定的菜单，默认为 `main`）
* **游戏内打开指定菜单**：`/dungeon menu <menuID>`（支持 Tab 补全）
* **控制台为玩家打开菜单**：`dungeon menu <menuID> <player>`
* **所需权限**：`ultimatedungeon.use`

```yaml
# config.yml
menu:
  default-menu: main
```

---

## 完整菜单示例（`menus/main.yml`）

```yaml
title: '{lang:dungeon-menu.main-title}'
size: 27
layout:
  - '0-------0'
  - '0 V M R 0'
  - '0-------0'

conditions:
  world_check:
    type: world
    world: lobby
    not-meet-actions:
      deny:
        type: message
        message: '&c请先返回大厅后再打开地牢菜单。'

open-actions:
  sound:
    open-once: true
    type: sound
    sound: minecraft:block.chest.open

buttons:
  0:
    display-item:
      material: BLACK_STAINED_GLASS_PANE
      name: ' '
  '-':
    display-item:
      material: GRAY_STAINED_GLASS_PANE
      name: ' '
  V:
    start-dungeon: mossdeep
    display-item:
      material: FLOWERING_AZALEA
      name: '{lang:dungeon-menu.mossdeep}'
      lore:
        - '{lang:dungeon-menu.start-lore}'
    prices:
      coins:
        economy-plugin: Vault
        amount: 500
        placeholder: '&6{amount} 金币'
  M:
    display-item:
      material: COMPASS
      name: '{lang:dungeon-menu.modes}'
      lore:
        - '{lang:dungeon-menu.modes-lore}'
    actions:
      open:
        type: open_menu
        menu: mossdeep_modes
  R:
    display-item:
      material: CHEST
      name: '{lang:dungeon-menu.rewards}'
      lore:
        - '{lang:dungeon-menu.rewards-lore}'
    actions:
      close:
        type: close
      claim:
        type: player_command
        command: dungeon rewards
```

---

## 菜单根级选项

| 选项 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `title` | 字符串 | 否 | `UltimateDungeon` | 菜单标题，支持[颜色代码](../features/color-code.md)、`{lang:...}` 与 PlaceholderAPI |
| `layout` | 字符串列表 | 是 | 无 | `1 ~ 6` 行布局字符串，**每行必须恰好代表 9 个槽位** |
| `size` | 整数 | 否 | `layout` 行数 × 9 | 物品栏总格数；若显式填写，必须为 9 的倍数、不小于 `layout` 所需格数且不超过 `54` |
| `buttons` | 映射节 | 是 | 无 | 按钮定义表（键名须与 `layout` 中使用的按钮 ID 对应） |
| `conditions` | 条件节 | 否 | 空 | 打开该菜单前检查的条件，使用[条件格式](../format/condition-format.md)；不满足时拒绝打开并触发 `not-meet-actions` |
| `open-actions` | 动作节 | 否 | 空 | 成功打开菜单时执行的[动作格式](../format/action-format.md)（支持 `open-once: true`） |
| `close-actions` | 动作节 | 否 | 空 | 关闭菜单时在下一 tick 执行的[动作格式](../format/action-format.md) |

---

## 布局语法（`layout`）

`layout` 每行按顺序映射 9 个物品栏槽位：

* **空格 `' '`**：空槽位，不放置任何按钮。
* **单字符按钮 ID**：如 `0`、`-`、`V`、`M`、`R`，直接匹配 `buttons` 下的同名键。
* **多字符按钮 ID**：使用反引号 `` ` `` 包裹超过 1 个字符的按钮 ID，例如 `` `mossdeep` ``（整段反引号内容只占 1 个槽位）。
* **条件候选回退（`||`）**：在反引号内用 `||` 分隔多个候选按钮 ID，例如 `` `vip_enter||V` ``。渲染该槽位时，系统从左到右检查每个按钮的 `display-conditions`，显示**第一个满足条件的按钮**；若全不满足则该槽位留空。

---

## 按钮配置与展示物品（`buttons`）

### 按钮完整选项表

| 选项 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `display-item` | ItemFormat™ | 是 | 按钮展示物品，直接使用 [ItemFormat™](../format/itemformat-tm/README.md) 编写 |
| `display-name-key` | 字符串 | 否 | 指定语言键路径，自动覆盖 `display-item` 的物品显示名称 |
| `display-conditions` | 条件节 | 否 | 按钮可见性条件（[条件格式](../format/condition-format.md)），不满足时不渲染该按钮（在双竖线回退槽位中会继续尝试下一个候选按钮） |
| `conditions` | 条件节 | 否 | 玩家左键点击该按钮时检查的条件 |
| `actions` | 动作节 | 否 | 满足 `conditions` 时执行的[动作格式](../format/action-format.md)（**不可与 `start-dungeon` 共存**） |
| `fail-actions` | 动作节 | 否 | 不满足 `conditions` 时执行的[动作格式](../format/action-format.md) |
| `start-dungeon` | 字符串 | 否 | 专用开本入口，填写地牢档案 ID（匹配 `[a-z0-9_:-]{1,64}`）。点击通过 `conditions` 后自动关闭菜单并开启该地牢 |
| `start-objective` | 字符串 | 否 | 仅能与 `start-dungeon` 一起使用，从该档案的目标池指定本局任务；省略时按权重抽取 |
| `prices` | 价格节 | 否 | **仅在配置 `start-dungeon` 时可用**，为该按钮附加额外开本费用（与档案 `open-prices` 同类项自动累加） |

### 地牢开本按钮（`start-dungeon` 与 `prices`）

* 配置 `start-dungeon` 后，插件会自动读取对应地牢档案的 `open-prices` 并与按钮自身的 `prices` 合并，使用语言键 `menu-button.entry-price` 将费用提示行追加到按钮 Lore 末尾；若档案不存在、目标不在池中或价格无效，则追加 `menu-button.entry-unavailable`。
* `prices` 仅支持以下两种费用项（`amount` 须为 `(0, 1000000000]` 正数）：
  * **Vault 金币**：`economy-plugin: Vault`（可选 `economy-type: default`）、`amount`、可选 `placeholder`（默认 `{amount}`）。
  * **原版经验点**：省略 `economy-plugin`，设置 `economy-type: exp`、正整数 `amount` 与可选 `placeholder`。

---

## 多级菜单、刷新与交互保护机制

* **菜单栈与返回**：通过 `type: open_menu` 跳转子菜单时，系统会为玩家记录最多 **32 层**历史菜单栈；在子菜单返回按钮中使用 `type: back`（可配置 `menu: main` 作为历史栈为空时的后备菜单）即可逐级返回。
* **原地动态刷新**：使用 `type: update_gui` 会原地重新评估所有槽位的 `display-conditions` 与 `display-item`；使用 `type: update_title` 仅刷新菜单标题。
* **交互安全保护**：
  * 菜单打开期间，所有箱子界面点击与拖拽事件都会被拦截取消，防止拿取或放入物品；按钮仅响应**左键点击**。
  * 点击后会在下一 tick 二次校验玩家在线状态与当前菜单/按钮一致性再执行逻辑。
  * 执行 `/dungeon reload` 或插件卸载时，自动关闭所有玩家当前打开的菜单并清空历史栈。
