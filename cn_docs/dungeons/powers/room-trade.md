# 🏪地牢虚拟商人（`room_trade`）

`room_trade` 用于在随机房间事件或特殊房间内提供交易玩法，**仅在 `on-flow-interact` 触发器且房间未处于 `complete` 阶段时生效**。它支持两种互斥模式（同一条能力中不可混用）：

1. **虚拟商人商店模式（`offers`）**：打开原版村民交易界面，支持双材料花费、固定物品或战利品表产出、单配方限购、经验奖励、本局战利品限制、常驻 + 加权随机抽选以及难度/楼层深度过滤。
2. **经典直换模式（`material` + `amount` + `table`）**：直接从触发玩家背包原子性扣除指定数量的本局战利品材料，并按战利品表发放回报。

---

## 模式 A：虚拟商人商店模式（`offers`）

### 顶层字段

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `offers` | 映射节 | 是 | 无 | 交易配方映射（`1 ~ 27` 项，每项为 `offers.<配方ID>`） |
| `title` | 字符串 | 否 | `""` | 交易界面标题（支持颜色代码与玩家占位符） |
| `per-player` | 布尔 | 否 | **`true`** | `true` 时每位玩家独立生成商店（使用本局种子 + 玩家 UUID 确定性随机）并独立保存限购次数；`false` 时全队共享同一商店库存与限购次数 |
| `rolls` | 整数或 `'min~max'` / `'min-max'` | 否 | 全部符合条件的配方 | 从非常驻配方池中随机抽取的条目数（`0 ~ 27`）。**省略 `rolls` 时，所有通过难度/深度过滤的配方全部上架，忽略 `guaranteed` / `weight` / `unique`** |
| `then` | 能力节 | 否 | 空 | 成功打开商店（至少生成 1 条有效配方）后执行的子能力 |
| `else` | 能力节 | 否 | 空 | 无法打开商店（如所有配方均被难度/深度过滤或掉落表无产出）时执行的子能力 |

### 单条配方 `offers.<配方ID>` 字段

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `cost` | 映射节 | 是 | 无 | 第一支付材料：`material`（非空气 Bukkit `Material`）+ `amount`（整数或 `'min~max'`/`'min-max'`，上限自动限制为该材质最大堆叠数） |
| `cost2` | 映射节 | 否 | 无 | 可选第二支付材料，格式与 `cost` 完全相同，用于构造双材料组合配方 |
| `item` | ItemFormat™ 映射节 | 与 `table` 二选一 | 无 | 直接使用[物品格式](../../format/itemformat-tm/README.md)构建交易结果物品 |
| `table` | 字符串 | 与 `item` 二选一 | 无 | 引用 `loot/` 中的战利品表 ID；生成商店时按本局 `rarityPercent` 与 `difficulty` 掷骰一次，取结果列表的第 1 件物品作为本条配方产出 |
| `max-uses` | 整数 | 否 | `-1` | 最大可交易次数（`-1 ~ 1000`；`-1` 为不限次；`0` 会被视作 `1` 次） |
| `xp-reward` | 布尔 | 否 | `false` | 交易成交时是否给予原版村民交易经验球 |
| `run-loot-only` | 布尔 | 否 | `true` | `true` 时，交易槽 1 与槽 2 放入的支付材料**均必须带有本局战利品标签**，否则禁止成交 |
| `weight` | 整数 | 否 | `1` | 非常驻池加权随机抽取权重（`1 ~ 10000`） |
| `guaranteed` | 布尔 | 否 | `false` | 设为 `true` 时（在配置了 `rolls` 的前提下）只要通过难度/深度过滤就**必定上架**，且**不消耗 `rolls` 次数** |
| `unique` | 布尔 | 否 | `true` | 设为 `true` 时，该配方在同一次商店抽选被抽中后会从候选池移除，避免重复出现；设为 `false` 允许同一配方被重复抽中多次（配合 `table` 或范围价格可生成多条变体） |
| `min-difficulty` | 整数 | 否 | `0` | 最低副本难度要求（`0 ~ 100`，`0` 表示不限制） |
| `max-difficulty` | 整数 | 否 | `0` | 最高副本难度要求（`0 ~ 100`，`0` 表示不限制；若 `> 0` 则必须满足 `min-difficulty <= max-difficulty`） |
| `min-depth` | 整数 | 否 | `0` | 最低楼层深度要求（`0 ~ 64`，按档案 `layout.floors` 定义顺序从 `0` 起算；非多层地牢恒为 `0`） |

### 商店抽取与结算规则

1. 先按 `min-difficulty`、`max-difficulty`、`min-depth` 过滤出全部合格配方。
2. 若配置了 `rolls`：先将所有合格的 `guaranteed: true` 配方加入货架，再按 `rolls` 范围掷出抽取次数，从剩余合格配方中按 `weight` 加权抽取（抽中 `unique: true` 项后移出池）。
3. 所有产出的结果物品都会自动打上**本局战利品标签**，可随成功撤离带出。
4. 仅打开商店不会触发 `on-room-trade`；每次玩家在商店中确认成交才会派发一次 `on-room-trade`。

### 完整实战示例

```yaml
deep_merchant:
  type: room_trade
  title: '&6深井行商 · 秘宝黑市'
  per-player: true
  rolls: '2~3'
  offers:
    # 1. 常驻补给：不占 rolls，允许用自带绿宝石支付，限购 3 次并给经验
    steady_apple:
      guaranteed: true
      cost:
        material: EMERALD
        amount: '3~5'
      item:
        material: GOLDEN_APPLE
        amount: 2
      max-uses: 3
      xp-reward: true
      run-loot-only: false

    # 2. 双材料高端兑换：仅在 2 层及更深处（min-depth: 1）、难度 2~10 出现
    reliquary_forge:
      weight: 3
      unique: true
      min-depth: 1
      min-difficulty: 2
      max-difficulty: 10
      cost:
        material: DIAMOND
        amount: '2~4'
      cost2:
        material: GOLD_INGOT
        amount: 6
      table: mossdeep_reliquary
      max-uses: 1
      run-loot-only: true

    # 3. 可重复抽选的神秘盲盒（unique: false，每次抽中都会重新掷 table 与随机价格）
    mystery_trinket:
      weight: 5
      unique: false
      cost:
        material: GOLD_INGOT
        amount: '4~8'
      table: mossdeep_common
      max-uses: 2
      run-loot-only: true

    # 4. 高难度专属兑换（仅难度 >= 5 出现）
    abyss_relic:
      weight: 2
      min-difficulty: 5
      cost:
        material: NETHERITE_SCRAP
        amount: 1
      cost2:
        material: EMERALD
        amount: '8~12'
      table: mossdeep_boss_loot
      max-uses: 1
      xp-reward: true
      run-loot-only: true
  then:
    greet:
      type: room_sound
      sound: minecraft:entity.villager.trade
  else:
    closed:
      type: room_message
      message: '&7行商今天没有适合你的货品。'
```

---

## 模式 B：经典直换模式（`material` + `amount` + `table`）

直接扣除背包中带有本局战利品标签的指定材料并发放战利品表物品。扣除与发奖为原子校验：材料不足或背包空位不足均会失败并走 `else`，不会吞掉玩家材料。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `material` | 字符串 | 是 | 无 | 需要支付的 Bukkit 物品材质（如 `GOLD_INGOT`、`EMERALD`） |
| `amount` | 整数 | 是 | 无 | 需要支付的数量（`1 ~ 2304`） |
| `table` | 字符串 | 是 | 无 | 交易成功后发放奖励所使用的战利品表 ID |
| `then` | 能力节 | 是 | 无 | 交易成功后执行的子能力 |
| `else` | 能力节 | 否 | 空 | 材料不足或背包空间不足时执行的子能力 |

```yaml
merchant_offer:
  type: room_trade
  material: GOLD_INGOT
  amount: 8
  table: mossdeep_reliquary
  then:
    thanks:
      type: room_message
      message: '&a交易成功！祝你在深井中好运。'
  else:
    poor:
      type: room_message
      message: '&c你需要 8 个本局获得的金锭，并保留足够背包空位！'
```

---

## 相关页面

* [房间流程、交互与战斗能力](room-abilities.md)
* [战利品表与动态装备](../loot-and-keys/loot-tables.md)
* [随机房间事件](../room-events/room-events.md)与[特殊房间](../room-events/special-rooms.md)
