# 🎒入场、背包与经济

## 入场规则与背包模式（`entry`）

`entry` 控制玩家队伍规模、入场权限、前置通关要求、断线重连宽限、入场条件以及核心的**背包隔离模式**。

```yaml
entry:
  permission: ultimatedungeon.use
  requires-completion: ''
  reconnect-grace-seconds: 120
  inventory-mode: isolated
  lose-gear-on-failure: false
  party:
    min: 1
    max: 4
  conditions:
    allowed_gamemode:
      type: game_mode
      modes:
        - survival
        - adventure
```

### `entry` 完整字段表

| 字段路径 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `entry.permission` | 字符串 | 否 | `ultimatedungeon.use` | 队长开启该地牢所需的权限节点（匹配 `[a-z0-9_.-]{1,96}`） |
| `entry.party.max` | 整数 | **是** | 无 | 队伍最大人数，范围 `1 ~ 4` |
| `entry.party.min` | 整数 | **是** | 无 | 队伍最小人数，范围 `1 ~ entry.party.max` |
| `entry.reconnect-grace-seconds` | 整数 | 否 | `120` | 队员掉线后允许自动重连回原副本的宽限秒数（`0 ~ 300`） |
| `entry.requires-completion` | 字符串 | 否 | 无 | 前置通关档案 ID；填写后，队长必须先通关过该档案才能开启本档案（加载时自动检测未知档案与循环依赖） |
| `entry.conditions` | 条件节 | 否 | 空 | 对**队伍中每一位成员**检查的[条件格式](../../format/condition-format.md)；任一队员不满足即拒绝开本 |
| `entry.inventory-mode` | 字符串 | 否 | `isolated` | 背包模式，可选 `isolated`、`keep_gear`、`limited_gear`（详见下文） |
| `entry.lose-gear-on-failure` | 布尔 | 否 | `false` | 副本以失败（`FAIL`）结束时是否没收玩家带入的装备；**仅 `keep_gear` 与 `limited_gear` 允许设为 `true`**，`isolated` 模式下禁止开启 |
| `entry.carry` | 映射节 | `limited_gear` **必填** | 无 | 限额带入规则；**仅允许在 `entry.inventory-mode: limited_gear` 时配置**，其他模式下填写 `entry.carry` 会直接报错 |

### 三种背包模式对比与选型

| 背包模式 | 典型玩法场景 | 是否发放 `starter-kit` | 是否允许 `lose-gear-on-failure: true` | 是否配置 `entry.carry` |
| :--- | :--- | :---: | :---: | :---: |
| **`isolated`**（默认） | 公平肉鸽 / 固定开局装备 | ✅ | ❌（禁止） | ❌（禁止） |
| **`keep_gear`** | 生存服自带毕业装刷本 / 高风险夺宝 | ❌ | ✅ | ❌（禁止） |
| **`limited_gear`** | 塔科夫式限额配装（自带精选补给 + 临时基础装） | ✅（不占限额） | ✅ | ✅（必填） |

1. **`isolated`（完全隔离模式，默认）**
   * 入场时安全快照保存玩家原背包并清空，随后发放档案 `starter-kit` 指定的起始装备。
   * 副本期间获得的普通战利品会暂存至副本战利品列表，结算或撤离时无损还原原背包并补发战利品。
2. **`keep_gear`（自带装备模式）**
   * 玩家直接携带自己当前的全部背包物品与穿戴装备进入副本。
   * 若设置了 `lose-gear-on-failure: true`，队伍超时或团灭失败（`FAIL`）时会没收穿戴栏及装备类物品；正常通关或主动撤离均保留。
3. **`limited_gear`（限额带入模式）**
   * 玩家可带入背包和装备槽中符合 `entry.carry.rules` 的物品，不匹配的物品留在原背包快照中。
   * `max-slots` 按实际占用的槽位计数，背包、快捷栏、护甲栏和副手共用一份额度（共 `41` 格）。同一槽的一整组算 1 格；例如一把剑和同一槽里的 8 个面包共占 2 格、合计 9 件。`max-items` 和 `max-points` 仍按件数计算，超出任一限额时拒绝入场。
   * 收纳袋和能存放其他物品的方块物品（如潜影盒、饰纹陶罐）不带入；带图案的盾牌等非容器物品仍按携带规则判断。

```yaml
entry:
  inventory-mode: limited_gear
  lose-gear-on-failure: false
  carry:
    max-slots: 4
    max-items: 64
    consume-on-failure: true
    max-points: 20
    categories:
      weapons:
        max-items: 1
        max-slots: 1
      supplies:
        max-items: 2
    exclude:
      blocked_weapon:
        match-item:
          material:
            - NETHERITE_SWORD
    rules:
      enchanted_sword:
        category: weapons
        points: 10
        match-item:
          material:
            - DIAMOND_SWORD
            - NETHERITE_SWORD
          has-enchants:
            - '*'
      potions:
        category: supplies
        points: 3
        match-item:
          material:
            - POTION
            - SPLASH_POTION
```

### `entry.carry` 完整字段与校验约束

| `entry.carry` 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `max-slots` | 整数 | 否 | 不限（`0 ~ 41`） | 每人允许带入的非空槽位数；`0` 表示不能自带物品 |
| `max-items` | 整数 | 否 | 不限（`0 ~ 4096`） | 允许带入的最大物品总件数；苔井矿谷与灰垣旧城的内置档案均设为 `9` |
| `max-points` | 整数 | 否 | 不限（`0 ~ 1000000`） | 允许带入的最大物品总点数 |
| `consume-on-failure` | 布尔 | 否 | `true` | 仅当 `lose-gear-on-failure: false` 时生效：失败时同步带入物品的消耗与耐久，只退回身上剩余的自带物品，不退副本战利品。设为 `false` 时恢复入场状态；若启用 `lose-gear-on-failure: true`，则整批没收实际带入的部分 |
| `categories` | 映射节 | 否 | 最多 `64` 个分类 | 分类 ID 须匹配 `[a-z0-9_:-]{1,64}`；**每个分类必须至少填写 `max-items` 或 `max-slots` 之一**，不可为空节 |
| `categories.<分类ID>.max-items` | 整数 | 与 `max-slots` 至少填一 | 不限（`0 ~ 4096`） | 分类内的最大总件数；同一分类下的规则共享额度 |
| `categories.<分类ID>.max-slots` | 整数 | 与 `max-items` 至少填一 | 不限（`0 ~ 41`） | 分类内的最大占用槽位数；每个选中的堆叠算 1 格 |
| `exclude` | 映射节 | 否 | 最多 `64` 条 | 排除规则 ID 须匹配 `[a-z0-9_:-]{1,64}`；**每条排除规则只能包含 `match-item` 一个字段** |
| `exclude.<规则ID>.match-item` | 匹配节 | 每条排除规则必填 | 无 | [物品匹配格式](../../format/match-format.md)。命中任意排除规则的物品不能带入 |
| `rules` | 映射节 | **是** | **`1 ~ 64` 条** | 允许带入的规则列表，规则 ID 须匹配 `[a-z0-9_:-]{1,64}`，每条规则仅允许 `match-item`、`points`、`category` 三个字段 |
| `rules.<规则ID>.category` | 字符串 | 否 | 无 | 引用 `categories` 中已定义的分类 ID；未填写时只占用全局额度 |
| `rules.<规则ID>.points` | 整数 | **是** | `0 ~ 1000` | 命中该规则的**每件**物品计入的点数 |
| `rules.<规则ID>.match-item` | 匹配节 | **是** | 无 | [物品匹配格式](../../format/match-format.md)，`{}` 匹配所有可带入物品 |

{% hint style="warning" %}
**严格字段校验**：`entry.carry` 仅允许上述 7 个顶层键；`categories` 与 `exclude` 各最多 `64` 条，`rules` 必填且必须有 `1 ~ 64` 条；若 `entry.inventory-mode` 不是 `limited_gear`，配置文件中不得出现 `entry.carry`。
{% endhint %}

先检查所有排除规则，再按 YAML 顺序采用首个命中的允许规则。上例中的下界合金剑即使命中武器规则，也不会带入。命中的类别达到上限时不会改用下一条规则。分类上限和全局上限必须同时满足。

例如从 64 支箭里选 16 支带入，另外 48 支留在副本外。在副本内用掉 5 支后撤离，或按默认规则失败，都会拿回 59 支；启用整批没收时保留 48 支，系统中止时恢复 64 支。使用 `/dungeon loadout <档案>`（界面由插件根目录 `loadout-menu.yml` 控制）选择具体数量。

### 四种结局的背包与装备结算对照表

切勿混淆「失败」「提前撤离」「通关」与「系统中止」四种结局。下表列出三种 `entry.inventory-mode` 与 `lose-gear-on-failure`、`carry.consume-on-failure` 组合在四种结局下的精确结算行为：

| 模式与开关组合 | ① 失败（`FAIL`，超时/团灭） | ② 提前撤离（`BAIL`） | ③ 通关（`COMPLETE`） | ④ 系统中止（`SYSTEM_ABORT`，关服/崩溃/管理员强制中止） |
| :--- | :--- | :--- | :--- | :--- |
| **`isolated`**<br>（`lose-gear-on-failure` 禁止为 `true`） | 无损还原入场前原背包快照；本局战利品与 `starter-kit` 清空不保留 | 无损还原入场前原背包快照 + 带出本局战利品（`starter-kit` 不返还） | 无损还原原背包 + 带出本局战利品 + 发放 `loot.completion` 并记录通关 | 无损还原入场前原背包快照；不保留本局战利品 |
| **`keep_gear`**<br>`lose-gear-on-failure: false` | 无损还原入场前原背包快照（副本内消耗与耐久变动回滚）；不保留本局战利品 | 同步撤离时身上消耗与耐久 + 带出本局战利品 | 同步通关时身上消耗与耐久 + 带出本局战利品 + 发放 `loot.completion` 并记录通关 | 无损还原入场前原背包快照（不扣消耗）；不保留本局战利品 |
| **`keep_gear`**<br>`lose-gear-on-failure: true` | **没收全部穿戴栏（护甲/副手）及背包/容器内装备类物品**（武器、工具、护甲、盾牌、弓弩、鞘翅、图腾等），保留其余非装备物品；不保留本局战利品 | 同步撤离时身上消耗与耐久 + 带出本局战利品（**不没收**） | 同步通关时身上消耗与耐久 + 带出本局战利品 + 发放 `loot.completion` 并记录通关（**不没收**） | 无损还原入场前原背包快照（**不没收、不扣消耗**）；不保留本局战利品 |
| **`limited_gear`**<br>`lose-gear-on-failure: false`<br>`consume-on-failure: true`（默认） | 保留未带入副本的物品；**同步带入物品的消耗与耐久**，仅退回身上剩余的自带物品；不保留本局战利品与 `starter-kit` | 保留未带入物品 + 同步带入物品消耗与耐久 + 带出本局战利品（`starter-kit` 不返还） | 保留未带入物品 + 同步带入物品消耗与耐久 + 带出本局战利品 + 发放 `loot.completion` 并记录通关 | 无损还原入场前完整原背包快照（**不没收、不扣消耗**）；不保留本局战利品 |
| **`limited_gear`**<br>`lose-gear-on-failure: false`<br>`consume-on-failure: false` | 无损还原入场前完整原背包快照（带入物品的消耗与耐久全部回滚）；不保留本局战利品与 `starter-kit` | 保留未带入物品 + 同步带入物品消耗与耐久 + 带出本局战利品（`starter-kit` 不返还） | 保留未带入物品 + 同步带入物品消耗与耐久 + 带出本局战利品 + 发放 `loot.completion` 并记录通关 | 无损还原入场前完整原背包快照（**不没收、不扣消耗**）；不保留本局战利品 |
| **`limited_gear`**<br>`lose-gear-on-failure: true`<br>（覆盖 `consume-on-failure`） | **整批没收本次实际带入副本的物品及数量**（留在副本外的未带入物品完整保留）；不保留本局战利品与 `starter-kit` | 保留未带入物品 + 同步带入物品消耗与耐久 + 带出本局战利品（**不没收**） | 保留未带入物品 + 同步带入物品消耗与耐久 + 带出本局战利品 + 发放 `loot.completion` 并记录通关（**不没收**） | 无损还原入场前完整原背包快照（**不没收、不扣消耗**）；不保留本局战利品 |

{% hint style="info" %}
**溢出与退费补充**：
* 结算后若原背包空位不足以装下带出的副本战利品或通关奖励，超出部分会自动进入个人溢出仓库，玩家可使用 `/dungeon claim` 领取。
* 若副本在开局前因系统异常触发 `SYSTEM_ABORT`，系统还会自动按 `data/run-fees/` 事务凭证退还队长已支付的 `open-prices` 开本费用。
{% endhint %}

---

## 虚空坠落保护（`void-fall`）

普通副本默认把失足的玩家拉回上一个安全位置，不扣血。高难副本可以在档案顶层只改动作，其余字段继承 `config.yml` 的 `instances.void-fall`：

```yaml
void-fall:
  action: kill
```

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | 同时检查玩家高度和原版虚空伤害；只处理副本中存活的参与者，不影响创造或旁观模式 |
| `min-y` | 整数或 `auto` | `auto` | 玩家低于这个 Y 时触发。可填整数；`auto` 取整局所有房间保留体积的最低 Y，再减去 `auto-offset` |
| `auto-offset` | 整数 | `8` | 自动触发高度向下偏移的格数。固定 `min-y` 时不生效 |
| `action` | 字符串 | `teleport_safe` | `teleport_safe` 优先回上一个安全点，失效时依次找锁房集合点、检查点、出生点；`teleport_spawn` 直接回出生点（锁房期间优先回房内集合点）；`kill` 走原有死亡结算 |
| `damage` | 小数 | `0.0` | 成功传送后扣除的生命值，`2.0` 等于一颗心。仅用于传送模式 |
| `lethal-damage` | 布尔 | `false` | 默认扣血不会致死；设为 `true` 后可扣至 0 |

锁房期间不会把玩家传到锁房外。没有安全落点或内部传送失败时，按副本原有死亡规则处理。修改配置后执行 `/dungeon reload`，新开的副本生效。救援提示可在语言文件中修改 `run.void-rescue`。

---

## 开本费用（`open-prices`）

在顶层配置 `open-prices`，每次开本时向**队长**收取对应费用（省略整段即为免费）。如果玩家从额外配置了 `prices` 的[菜单开本按钮](../../menus/menus.md#地牢开本按钮start-dungeon-与-prices)开启该地牢，两处的金币与经验点费用会自动合并相加。

```yaml
open-prices:
  coins:
    economy-plugin: Vault
    amount: 150
    placeholder: '&6{amount} 金币'
  experience:
    economy-type: exp
    amount: 25
    placeholder: '&a{amount} 经验点'
```

* 金币项：必须填写 `economy-plugin: Vault`（可选 `economy-type: default`），`amount` 为正数（`<= 1000000000`）。
* 经验项：**不可**填写 `economy-plugin`，必须填写 `economy-type: exp`（按**经验点数**而非等级扣除），`amount` 必须为正整数。
* 扣费后会生成 `data/run-fees/` 事务凭证；若副本在开局前因系统异常中止（`SYSTEM_ABORT`），系统会自动将费用退还给队长。

### `open-prices.<费用ID>` 完整字段表

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `economy-plugin` | 字符串 | 金币项必填；经验项**禁填** | 仅支持 `Vault`（忽略大小写） | 指定经济插件；收取经验点数时必须省略该字段 |
| `economy-type` | 字符串 | 经验项必填；金币项可选 | 金币项默认/可选 `default`；经验项填 `exp` | 区分金币扣费与经验点数扣费 |
| `amount` | 数字 | **是** | `> 0` 且 `<= 1000000000` | 扣除数量；金币项最多支持 `12` 位小数，经验项须为正整数（多项同类型费用会自动累加） |
| `placeholder` | 字符串 | 否 | `'{amount}'`（`1 ~ 512` 字符） | 费用提示文案模板，可用 `{amount}` 替换为实际扣费金额 |

---

## 入场动作、起始装备与怪物全局掉落（`start-actions` / `starter-kit` / `mob-drops`）

### `start-actions`（入场动作）

在档案顶层配置 `start-actions`，每位队员被传送进入副本起始房间时都会立即执行这套通用[动作格式](../../format/action-format.md)（例如播放入场音效、发送欢迎提示或赋予短时缓冲效果；完整示例见[房间绑定、事件与 HUD](rooms-and-hud.md#开局动作全局-power-与内联事件)）。

```yaml
start-actions:
  welcome_sound:
    type: sound
    sound: minecraft:entity.ender_dragon.growl
    volume: 0.6
    pitch: 1.2
```

### `starter-kit`（起始装备）

`isolated` 隔离模式和管理员测试副本使用这套装备；省略时空手入场。`limited_gear` 先装入玩家选带的物品，再额外发放起始装备，不占玩家的携带额度。指定位置被占用时，装备会放进背包空格；背包也满时，跳过放不下的装备，不覆盖或替换任何自带物品。起始装备仅本局可用，撤离、通关或失败时均不返还。

每个槽位使用标准 [ItemFormat™](../../format/itemformat-tm/README.md)：

```yaml
starter-kit:
  main-hand:
    material: IRON_SWORD
  off-hand:
    material: SHIELD
  helmet:
    material: CHAINMAIL_HELMET
  chestplate:
    material: IRON_CHESTPLATE
  slot_1:
    material: BREAD
    amount: 12
  slot_9:
    material: TORCH
    amount: 16
```

* **装备槽键名**：`main-hand`、`off-hand`、`helmet`、`chestplate`、`leggings`、`boots`。
* **背包槽键名**：`slot_1` 至 `slot_35`：
  * `slot_1` ~ `slot_8` 会相对于玩家当前手持快捷栏槽位偏移放置（`(当前手持槽 + 序号) % 9`），确保主手剑始终在手持位、补给品紧随其后。
  * `slot_9` ~ `slot_35` 直接放入主背包对应索引格。

### `mob-drops`（怪物全局掉落）

```yaml
mob-drops:
  prevent-vanilla-drops: false
  drop-exp: -1
```

* `prevent-vanilla-drops`（默认 `false`）：设为 `true` 时，禁止副本内未在怪物自身配置 `drops` 的怪物产生原版掉落物。
* `drop-exp`（默认 `-1`）：`-1` 沿用事件默认经验；`0` 不掉落经验；正整数则固定覆盖掉落经验值（若单个自定义怪物配置了 `drop-exp`，以怪物自身的为准）。
