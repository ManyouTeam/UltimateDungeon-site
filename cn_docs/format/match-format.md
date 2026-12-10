# 物品与实体匹配格式

匹配规则用来筛选可带入地牢的装备、检查 Power 触发时的物品或目标，以及缩小附近实体能力的作用范围。

## 配置位置

| 你想做什么 | 配置位置 |
| --- | --- |
| 限制玩家能带进地牢的装备 | 地牢档案的 `entry.carry.rules.<规则 ID>.match-item`。档案需要使用 `limited_gear` 背包模式。 |
| 检查触发物品或某个装备槽 | Power 的 `conditions.<条件 ID>`，设置 `type: match_item`，规则写在 `match` 下。 |
| 检查触发来源或目标实体 | Power 的 `conditions.<条件 ID>`，设置 `type: match_entity`，规则写在 `match` 下。 |
| 筛选附近可受能力影响的实体 | `nearby_entities` 能力的 `match-entity`。该筛选作用于候选活体。 |

### 让附魔剑按件计分

下面的地牢档案片段允许带入已附魔的钻石剑和下界合金剑。每件计 2 点，有多条计分规则时使用第一条命中的规则。 [背包模式与带入上限](../dungeons/profiles/entry-and-economy.md)

```yaml
entry:
  inventory-mode: limited_gear
  carry:
    max-points: 10
    rules:
      enchanted-swords:
        points: 2
        match-item:
          material:
            - diamond_sword
            - netherite_sword
          has-enchants:
            - '*'
```

### 检查玩家主手

这段 Power 条件要求玩家主手拿着名称包含“古代”的铁剑。省略 `item` 时，默认使用 `CONTEXT`，优先检查触发物品，随后用指定持有者的主手作为后备。持有者默认是 `TARGET`。 [Power 条件与选择器](../dungeons/powers/conditions-and-modifiers.md)

```yaml
conditions:
  ancient-sword:
    type: match_item
    item: MAIN_HAND
    item-holder: PLAYER
    match:
      material:
        - iron_sword
      contains-name:
        - '古代'
```

### 检查单个实体

这段 Power 条件检查目标是否为僵尸或尸壳。`target` 默认为 `TARGET`。

```yaml
conditions:
  undead-target:
    type: match_entity
    target: TARGET
    match:
      entity-types:
        - ZOMBIE
        - HUSK
```

### 对附近的亡灵施加效果

这段配置给半径 6 格内、当前至少有 5 颗心的僵尸和尸壳施加 3 秒缓慢。 [Power 能力参考](../dungeons/powers/abilities.md)

```yaml
abilities:
  slow-undead:
    type: nearby_entities
    radius: 6
    match-entity:
      entity-types:
        - ZOMBIE
        - HUSK
      entity-health: 10
    abilities:
      slow:
        type: potion_effect
        target: TARGET
        potion: slowness
        duration: 60
```

## 组合多条规则

同一层的规则必须全部满足。例如，在 `material` 列表中分别写 `iron_sword` 和 `diamond_sword`，再设置 `has-name: true`，就只匹配带自定义名称的铁剑或钻石剑。空匹配节 `{}` 可用于匹配任意候选物品或活体。

| 写法 | 通过条件 |
| --- | --- |
| `any` 内直接写多个字段 | 其中任一规则成立。 |
| `any` 内以 `"1"`、`"2"` 等为子节 | 至少一组成立，每组内的规则必须全部满足。数字分组从 `"1"` 开始。 |
| `not` 内写一个或多个字段 | 其中每条规则都必须不成立。 |
| `none: true` | 当前匹配组始终失败。 |

把下面的片段放进实体匹配节，即可匹配僵尸或主手持远程武器的骷髅，并排除名称包含“训练”的实体。

```yaml
any:
  "1":
    entity-types:
      - ZOMBIE
  "2":
    entity-types:
      - SKELETON
    ranged: true
not:
  entity-contains-name:
    - '训练'
```

## 物品规则

| 字段 | 怎么写 |
| --- | --- |
| `material` | 原版材质短 ID 列表，如 `[iron_sword, diamond_sword]`，忽略大小写。 |
| `material-tag` | Minecraft 物品或方块标签列表，如 `['minecraft:swords']`。任一标签命中即可。 |
| `items` | 识别 ID 列表。原版物品使用小写材质 ID，自定义物品使用物品插件返回的简短 ID。`use-tier-identify: true` 可让支持的物品插件优先返回品质或等级 ID。 |
| `has-name`、`has-lore` | 填 `true` 要求存在自定义名称或描述，填 `false` 要求缺少对应内容。 |
| `contains-name`、`contains-lore` | 文本列表，如 `['古代', '遗物']`。移除颜色码后按大小写敏感的子串比较。描述按行检查。 |
| `has-enchants`、`has-stored-enchants` | 附魔 ID 列表，如 `[sharpness, mending]`，命中任一项即可。`['*']` 匹配任意附魔。后者检查附魔书储存的附魔。 |
| `contains-enchants` | 单个附魔用 `sharpness: 2` 表示等级大于 2，或把 `sharpness` 写成包含 2 和 4 的列表，表示只匹配这两个等级。配置多项时，以第一个可识别的附魔为准。附魔书读取储存的等级。 |
| `contains-enchants-amount` | `2` 表示至少有两种附魔，`[2, 4]` 表示恰好有两种或四种。附魔书统计储存的附魔。 |
| `enchantable` | 附魔 ID 列表，物品可附上其中任一附魔即通过。 |
| `rarity` | 物品元数据中的稀有度，如 `RARE`。`NONE` 匹配缺少显式稀有度元数据的物品。 |
| `has-apply`、`contains-apply` | `has-apply` 接受布尔值，检查 MythicChanger 应用标记。`contains-apply` 接受 ID 列表，匹配 MythicChanger 已登记的应用物品。 |

### 按 ItemFormat 比对

`item-format` 使用物品导出的字段逐项比较，默认检查配置中列出的字段，始终忽略 `amount`。启用 `item-format-settings.require-same-key` 后，双方的键也必须一致。`ignore-key` 支持字段路径，忽略一个节时也会忽略其子字段。 [ItemFormat 字段参考](itemformat-tm/README.md)

```yaml
item-format:
  material: IRON_SWORD
item-format-settings:
  require-same-key: false
  ignore-key:
    - damage
```

### 按 NBT 比对

启用 NBTAPI 后可用以下规则。每个字段接受列表，其中任一条目命中即可。`;;` 用来分隔路径、运算符和值。

| 字段 | 条目示例 | 含义 |
| --- | --- | --- |
| `contains-nbt` | `'dungeon;;quality'` | 存在 `dungeon` 下的 `quality`。 |
| `nbt-string` | `'dungeon;;quality;;rare'` | 该字符串键的值为 `rare`。 |
| `nbt-byte` | `'dungeon;;bound;;==;;1'` | 该字节键等于 1。 |
| `nbt-int` | `'dungeon;;tier;;>=;;3'` | 该整数键至少为 3。 |
| `nbt-double` | `'dungeon;;multiplier;;>;;1.5'` | 该双精度键大于 1.5。 |

三种数字规则支持 `==`、`>`、`>=`、`<` 和 `<=`。

### 匹配失败时执行动作

将 `not-match-actions` 放在物品匹配节里，与 `material` 等字段同级。每个候选物品的匹配失败都可能执行一次。安装并启用 MythicChanger 时使用它的动作处理器，其余情况下使用 UltimateDungeon 的共享动作。

```yaml
has-enchants:
  - '*'
not-match-actions:
  hint:
    type: message
    message: '这件装备需要至少一种附魔。'
```

## 实体规则

| 字段 | 怎么写 |
| --- | --- |
| `entity-types` | Bukkit 实体类型列表，如 `[ZOMBIE, HUSK]`，忽略大小写。 |
| `entity-contains-name` | 名称子串列表，移除颜色码后按大小写敏感方式查找。 |
| `entity-health` | 当前生命值下限，含边界。例如 `10` 表示至少 5 颗心。 |
| `entity-tag` | 实体类型标签列表，如 `['minecraft:undead']`。如需筛选 Bukkit 判定为怪物的实体，可单独用 `monster: true`。 |
| `monster`、`animal` | 布尔值，分别检查 Bukkit 的怪物和动物类别。 |
| `ranged` | 布尔值，检查主手是否持有弓、弩或三叉戟。Paper 还要求实体实现远程攻击接口。 |
| `mythicmobs` | MythicMobs 怪物内部 ID 列表，忽略大小写。启用 MythicMobs 时生效。 |
| `entity-powers` | EnchantedMobs Power ID 列表，默认任一命中即可。将 `mode` 设为 `all`，并在 `powers` 列表中分别写 `fire` 和 `freeze`，即可要求两者都存在。 |
| `entity-powers-amount` | EnchantedMobs Power 数量。可用精确值 `2`、列表 `[2, 4]`、闭区间 `"2~4"`，或比较表达式 `">=2"`。 |

### 按实体持久数据比对

`entity-pdc` 以带命名空间的 PDC 键为字段。一个键值对匹配即可通过。字符串按大小写不敏感的方式检查子串，也可用 `*` 做通配。数字支持精确值、闭区间和大小比较。字节类型可用 `true` 检查非零，用 `false` 检查零。

```yaml
entity-pdc:
  'myplugin:role': 'crypt_*'
  'myplugin:rank': '>=3'
  'myplugin:elite': true
```
