# 🎁战利品表与动态装备

战利品表存放在 `loot/<战利品表ID>.yml` 中。除[宝箱预设、次数与陷阱](chest-tiers-and-traps.md)介绍的 `preset`、`tier`、`chest`、`trap`、`include` 与 `vanilla-loot` 外，核心掉落内容定义在 `entries` 节中。

---

## 战利品条目配置（`entries.<条目ID>`）

单张战利品表最多定义 `64` 个具名条目；`entries`、`include` 与 `vanilla-loot` 三者至少配置其一。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `item` | ItemFormat™ | 是 | 无 | 掉落物品定义，支持全部 [ItemFormat™](../../format/itemformat-tm/README.md) 特性、ItemBridge 第三方插件物品与 SavedItem 保存物品（结果不可为空气 `AIR`） |
| `weight` | 整数 | 非必掉项必填 | 必掉项固定 `1` | 随机抽取权重，范围 `1 ~ 10000` |
| `amount` | 整数或 `'min~max'` | 否 | 读取 `item.amount` 或 `1` | 每次抽中时的堆叠数量或随机区间（范围 `1 ~ 64`，上限不得超过该物品材质的最大堆叠数） |
| `guaranteed` | 布尔 | 否 | `false` | 设为 `true` 时必定产出 `1` 次，不占用随机 `rolls` |
| `unique` | 布尔 | 否 | `false` | 设为 `true` 时，单次开箱/结算中该条目最多被随机抽中 `1` 次（抽中后从当次候选池移除，防止连出多件同名装备） |
| `min-difficulty` | 整数 | 否 | `0` | 最低副本难度要求（`0 ~ 100`，`0` 不限制） |
| `max-difficulty` | 整数 | 否 | `0` | 最高副本难度限制（`0 ~ 100`，`0` 不限制；非 `0` 时须 `>= min-difficulty`） |
| `min-depth` | 整数 | 否 | `0` | 最低楼层深度索引要求（`0 ~ 64`，按 `layout.floors` 声明顺序从 `0` 递增；单层地牢或结算/奖励抽取时深度为 `0`） |
| `durability` | 小数或 `'min~max'` | 否 | 满耐久 | 对可损耗物品设置剩余耐久比例或随机比例区间，范围 `0.01 ~ 1.0`（如 `'0.45~0.85'` 表示剩余 `45% ~ 85%`）。**不可与 `dynamic` 同时声明** |
| `dynamic` | 配置节 | 否 | 无 | 启用动态装备生成（按品质生成耐久、随机附魔、随机属性与 MythicChanger 改写）；**要求本表或所引用的 `preset` 已配置 `tier.quality-profile`** |
| `quality-weights` | 权重映射 | 否 | 继承宝箱品质权重 | 仅可用于配置了 `dynamic` 的条目，按品质 ID 逐项覆盖权重（`0 ~ 10000`，`0` 禁用该档；最终至少须有一档权重 `> 0`） |
| `key-id` | 字符串 | 否 | `null` | 将物品标记为指定 ID 的副本机关钥匙（匹配 `[a-z0-9_-]{1,64}`），自动附带本局专属不可带出标记，详见[钥匙机关与带出规则](keys-and-extraction.md) |
| `dungeon-only` | 布尔 | 否 | `false` | 设为 `true` 时标记为本局副本专属物品，离场结算时自动递归剥离 |

---

## EnchantmentSlots 战利品

宝箱、房间奖励和通关奖励都可以用现有的 ItemFormat™ 字段抽取扩槽物品、卸附魔物品或移槽物品：

```yaml
entries:
  expansion_scroll:
    weight: 4
    item:
      hook-plugin: EnchantmentSlots
      hook-item: 'extra-slot;;A'
```

`;;` 前面填类型：`extra-slot`（扩槽）、`deenchant`（卸附魔）或 `remove-slot`（移槽）。后面填 EnchantmentSlots 对应目录 `extra_slot_items/`、`deenchant_items/` 或 `remove_slot_items/` 内不带 `.yml` 的文件名，区分大小写。奖励保留 EnchantmentSlots 原本的物品识别数据；找不到指定物品时，按普通 ItemFormat™ 规则使用石头兜底。修改 EnchantmentSlots 的物品定义后，请执行 `/dungeon reload`。

## 动态装备配置（`dynamic`）

当条目包含 `dynamic` 节时，抽中该条目后会先从 `tier.quality-profile` 中抽取一个品质档位（详见[战利品品质档案](loot-qualities.md)），再严格按以下顺序对模板物品进行动态加工：

1. **耐久度**：若 `durability-mode: entry` 则使用 `dynamic.durability`，否则使用所抽品质档的 `durability`。
2. **随机附魔**：从 `dynamic.enchants` 抽取附魔，条数由品质档的 `enchant-count` 决定，等级附加品质档的 `enchant-level-bonus`。
3. **随机属性**：从 `dynamic.attributes.pool` 抽取属性修饰器，条数由 `dynamic.attributes.count` 决定，数值乘以品质档的 `attribute-multiplier` 并按 `decimals` 四舍五入。
4. **MythicChanger 改写**（仅服务器加载了 MythicChanger 时执行）：先执行品质档的 `change-item-pool`，再执行条目 `dynamic.change-item-pool`（按 `min-quality` 过滤）。
5. **本局标记补写**：若条目带有 `key-id` 或 `dungeon-only: true`，在改写后重新补写 PDC 标记，防止改写丢失钥匙或不可带出状态。

### 1. 动态耐久（`dynamic.durability-mode` / `dynamic.durability`）

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `dynamic.durability-mode` | 字符串 | 否 | `quality` | `quality`（使用品质档定义的 `durability`）或 `entry`（使用本条目自定义的 `dynamic.durability`） |
| `dynamic.durability` | 小数或 `'min~max'` | `durability-mode: entry` 时必填 | 无 | 剩余耐久比例或随机区间，范围 `0.0 ~ 1.0`。**仅允许在 `durability-mode: entry` 时配置**；计算损耗时会优先读取物品的自定义 `max_damage`，否则读取原版材质最大耐久，且保证至少剩余 `1` 点耐久不会直接损坏 |

### 2. 动态附魔（`dynamic.enchants`）

`dynamic.enchants` 支持两种互斥的候选来源：**手写候选池（`pool`）** 或 **EnchantmentReform 品质池（`rarity`）**。

> **注意**：抽取的附魔条数与等级偏移由所抽品质档的 `enchant-count` 和 `enchant-level-bonus` 控制（在 `loot_qualities/*.yml` 中配置），而不在 `dynamic.enchants` 内配置。对 `ENCHANTED_BOOK`（附魔书），新附魔会写入存储附魔（`EnchantmentStorageMeta`），可在铁砧上正常使用；模板物品原有的附魔会被保留。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `dynamic.enchants.allow-unsafe` | 布尔 | 否 | `false` | 设为 `false` 时跳过不适用于当前物品或与已有附魔冲突的附魔，并将最终等级钳制在原版 `[startLevel, maxLevel]`；设为 `true` 时**绕过适用性与冲突检查**（仍会跳过已存在的同名附魔），并允许最终等级钳制在 `1 ~ 255` |
| `dynamic.enchants.pool.<附魔ID>` | 映射节 | 与 `rarity` 二选一 | 无 | `1 ~ 32` 个不重复的附魔候选项；键名支持无命名空间的原版键（如 `sharpness`、`sweeping_edge`，默认 `minecraft:`）或完整命名空间键 |
| `dynamic.enchants.pool.<附魔ID>.weight` | 整数 | 是 | 无 | 该附魔的抽取权重，范围 `1 ~ 10000` |
| `dynamic.enchants.pool.<附魔ID>.level` | 整数或 `'min~max'` | 是 | 无 | 基础附魔等级或区间，范围 `1 ~ 255`；最终等级为 `随机基础等级 + quality.enchant-level-bonus` 后按 `allow-unsafe` 规则钳制 |
| `dynamic.enchants.rarity` | 字符串 | 与 `pool` 二选一 | 无 | **EnchantmentReform 联动**：填写 EnchantmentReform 的附魔品质 ID（不区分大小写）。使用 `rarity` 时仅允许搭配 `allow-unsafe`，不可同时配置 `pool`；该品质下的所有附魔以等权（权重 `1`）参与抽取，基础等级取各附魔自身的 `[startLevel, maxLevel]`。修改 EnchantmentReform 配置后执行 `/dungeon reload` 刷新候选池 |

### 3. 动态属性（`dynamic.attributes`）

为装备附加原版 `AttributeModifier`（修饰器键自动生成为 `ultimatedungeon:loot/<UUID>`）。若模板物品尚未自定义任何属性修饰器，系统会**自动保留其原版默认属性**（如铁剑的基础攻击力与攻速、护甲的基础护甲值），再叠加随机属性，不会覆盖掉装备白板属性。同一件物品上**每种属性 `type` 最多只会被抽中一次**。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `dynamic.attributes.count` | 整数或 `'min~max'` | 是 | 无 | 随机抽取的属性条数或区间，范围 `0 ~ 32` |
| `dynamic.attributes.decimals` | 整数 | 否 | 不舍入 | 小数保留位数，范围 `0 ~ 8`；配置后在乘以 `quality.attribute-multiplier` 之后按 `RoundingMode.HALF_UP`（四舍五入）截断 |
| `dynamic.attributes.pool.<属性项ID>` | 映射节 | 是 | 无 | `1 ~ 32` 个具名候选属性项（键名可自定义） |
| `dynamic.attributes.pool.<属性项ID>.weight` | 整数 | 是 | 无 | 抽取权重，范围 `1 ~ 10000` |
| `dynamic.attributes.pool.<属性项ID>.type` | 字符串 | 是 | 无 | Bukkit 属性注册表键，支持无命名空间且不区分大小写（如 `ATTACK_DAMAGE`、`attack_speed`、`max_health`、`armor`、`armor_toughness`、`movement_speed`，自动补全 `minecraft:`）或完整命名空间键 |
| `dynamic.attributes.pool.<属性项ID>.slot` | 字符串 | 是 | 无 | 生效装备槽位组（不区分大小写），合法取值：`any`、`mainhand`、`offhand`、`hand`、`feet`、`legs`、`chest`、`head`、`armor`、`body` |
| `dynamic.attributes.pool.<属性项ID>.operation` | 字符串 | 是 | 无 | 属性运算模式（不区分大小写），合法取值：`ADD_NUMBER`（固定加减）、`ADD_SCALAR`（按基础值百分比叠加，如 `0.05` = `+5%`）、`MULTIPLY_SCALAR_1`（按最终值百分比累乘） |
| `dynamic.attributes.pool.<属性项ID>.amount` | 小数或 `'min~max'` | 是 | 无 | 基础数值或随机区间，范围 `-1000000000 ~ 1000000000`；最终数值 = `随机基础值 * quality.attribute-multiplier` |

### 4. 动态物品改写池（`dynamic.change-item-pool` / `dynamic.change-item-chance`）

需服务器安装 **MythicChanger** 才能在运行时生效（未安装时静默跳过改写，但耐久、附魔与属性仍正常生成）。与品质档的 `change-item-pool` 不同，条目级的 `dynamic.change-item-pool` 支持通过 `min-quality` 限制**只有抽到指定品质及以上时**才允许触发特殊外观、词条或特效改写。

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `dynamic.change-item-chance` | 小数 | 否 | `1.0` | 触发改写池的概率，范围 `0.0 ~ 1.0`；**配置此字段时必须同时配置 `change-item-pool`** |
| `dynamic.change-item-pool.<规则ID>` | 映射节 | 否 | 空 | `1 ~ 32` 条具名改写规则；每次先按 `min-quality` 过滤出符合条件的候选规则，再按概率和权重随机选出 `1` 条执行 |
| `dynamic.change-item-pool.<规则ID>.weight` | 整数 | 是 | 无 | 规则抽取权重，范围 `1 ~ 10000` |
| `dynamic.change-item-pool.<规则ID>.min-quality` | 字符串 | 否 | 最低品质档 | 必须为当前 `tier.quality-profile` 的 `order` 中已存在的品质 ID；只有当物品抽中的品质在 `order` 中的顺位 `>= min-quality` 时，该规则才会进入候选池 |
| `dynamic.change-item-pool.<规则ID>.changes` | 配置节 | 是 | 无 | 非空的 MythicChanger `changes` 规则节（例如 `add-lore-last`、`add-name-first`、`set-custom-model-data` 等）；若改写结果非法（空气或异常堆叠数），系统会报错并安全回退至改写前的物品 |

---

## 完整动态装备配置示例

### 示例一：全功能动态武器（附魔 + 属性 + 条件改写池 + 品质权重覆盖）

```yaml
id: abyss_armory_chest
preset: mossdeep_reliquary_chest
rolls: 2
entries:
  abyssal_greatsword:
    weight: 3
    unique: true
    min-difficulty: 2
    min-depth: 1
    quality-weights:
      poor: 0
      common: 10
      rare: 45
      epic: 30
      legendary: 15
    item:
      material: DIAMOND_SWORD
      name: '&b深渊重刃'
      enchants:
        sharpness: 3
    dynamic:
      durability-mode: entry
      durability: '0.65~1.0'
      enchants:
        allow-unsafe: true
        pool:
          sweeping_edge:
            weight: 4
            level: '2~3'
          fire_aspect:
            weight: 2
            level: '1~2'
          smite:
            weight: 3
            level: '3~5'
      attributes:
        count: '1~2'
        decimals: 2
        pool:
          attack_damage:
            weight: 5
            type: ATTACK_DAMAGE
            slot: mainhand
            operation: ADD_NUMBER
            amount: '0.8~1.6'
          attack_speed:
            weight: 3
            type: ATTACK_SPEED
            slot: mainhand
            operation: ADD_SCALAR
            amount: '0.05~0.12'
          knockback_resist:
            weight: 2
            type: KNOCKBACK_RESISTANCE
            slot: mainhand
            operation: ADD_NUMBER
            amount: '0.05~0.15'
      change-item-chance: 0.75
      change-item-pool:
        epic_glow:
          weight: 5
          min-quality: epic
          changes:
            add-lore-last:
              - '&d✦ 深渊锻造：散发微弱的幽匿微光'
        legendary_title:
          weight: 2
          min-quality: legendary
          changes:
            add-name-first: '&6[传世] '
            add-lore-last:
              - '&6★ 极品词缀：深渊领主亲手淬火的孤品'
```

### 示例二：EnchantmentReform 附魔品质书

```yaml
entries:
  rare_book:
    weight: 5
    item:
      material: ENCHANTED_BOOK
    dynamic:
      enchants:
        rarity: rare
        allow-unsafe: false
```

### 示例三：内置包真实装备池片段（`pack/mossdeep/loot/mossdeep_pool_gear.yml`）

```yaml
id: mossdeep_pool_gear
preset: mossdeep_explore_chest
rolls: 1
entries:
  delver_sword:
    weight: 4
    unique: true
    item:
      material: IRON_SWORD
      name: '{lang:pack-text.mossdeep_pool_gear.delver-sword.name}'
      enchants:
        sharpness: 2
        unbreaking: 1
    dynamic:
      enchants:
        pool:
          sweeping_edge:
            weight: 4
            level: '1~2'
          looting:
            weight: 2
            level: 1
      attributes:
        count: 1
        decimals: 2
        pool:
          attack_damage:
            weight: 4
            type: ATTACK_DAMAGE
            slot: MAINHAND
            operation: ADD_NUMBER
            amount: '0.4~0.9'
          attack_speed:
            weight: 3
            type: ATTACK_SPEED
            slot: MAINHAND
            operation: ADD_NUMBER
            amount: '0.05~0.12'
  tunnel_boots:
    weight: 3
    unique: true
    item:
      material: IRON_BOOTS
      name: '{lang:pack-text.mossdeep_pool_gear.tunnel-boots.name}'
      enchants:
        feather_falling: 2
        depth_strider: 1
    dynamic:
      enchants:
        pool:
          protection:
            weight: 3
            level: '1~2'
          unbreaking:
            weight: 3
            level: '1~2'
      attributes:
        count: 1
        decimals: 2
        pool:
          movement_speed:
            weight: 4
            type: MOVEMENT_SPEED
            slot: FEET
            operation: ADD_SCALAR
            amount: '0.03~0.08'
          armor:
            weight: 3
            type: ARMOR
            slot: FEET
            operation: ADD_NUMBER
            amount: '0.3~0.7'
```
