# 🧟自定义怪物配置

## 全局文件写法 vs 档案本地写法

* **全局怪物**保存在 `entities/<怪物ID>.yml` 中，顶层须包含 `id` 字段（怪物 ID 须匹配 `[a-z0-9_-]{1,57}`），可在任意遭遇表中通过 `'entity:<怪物ID>'` 引用：

```yaml
# entities/furnace_warden.yml
id: furnace_warden
type: minecraft:husk
max-health: '32~40'
display:
  name: '&6熔炉监守者'
  name-visible: true
```

* **档案本地怪物**定义在地牢档案 `profiles/<ID>.yml` 的 `entities.<怪物ID>` 下，键名即为怪物 ID，内部无需再写 `id`：
  > **优先级规则**：若档案本地 `entities:` 中定义了与全局 `entities/*.yml` **同名的怪物 ID**，本档案内**档案本地定义优先生效**，会覆盖全局同名定义。

```yaml
# profiles/mossdeep.yml
entities:
  crypt_guard:
    type: zombie
    max-health: '54~66'
    loot-quality-profile: mossdeep_equipment
    display:
      name: '&6盐墓守卫'
      name-visible: true
      glowing: false
    equipment:
      main-hand:
        material: IRON_SWORD
        dynamic:
          enchants:
            pool:
              sharpness:
                weight: 4
                level: '1~2'
      off-hand:
        material: SHIELD
        chance: 50
      helmet:
        material: IRON_HELMET
        chance: 40
    options:
      can-pickup-items: false
      silent: false
      collidable: true
      remove-when-far-away: false
    attributes:
      minecraft:movement_speed: '0.26~0.30'
      minecraft:attack_damage: '7.5~9.0'
      minecraft:knockback_resistance: 0.3
    power:
      - mossdeep_armor
    power-level: '12~20'
    drops:
      - material: IRON_INGOT
        amount: 2
      - material: IRON_SWORD
        chance: 15
        dynamic:
          durability-mode: entry
          durability: '0.45~0.85'
          enchants:
            pool:
              sharpness:
                weight: 4
                level: '1~2'
              unbreaking:
                weight: 2
                level: '1~2'
        quality-weights:
          common: 40
          rare: 60
      - material: EMERALD
        amount: 1
        chance: 25
    drop-exp: 10
    drop-actions:
      notify:
        type: message
        all-dungeon-players: true
        message: '&a盐墓守卫已被击溃！'
    mythicrewards: crypt_guard_rank
```

---

## 怪物完整字段参考表

| 字段路径 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `entity-plugin` | 字符串 | 否 | `vanilla` | 实体提供器：`vanilla`（原版怪物）或 `MythicMobs`（需安装 MythicMobs） |
| `type` | 字符串 | 是 | 无 | `vanilla` 模式填可生成的原版敌对生物 ID（可省略 `minecraft:`），包括史莱姆和岩浆怪；`MythicMobs` 模式填 MythicMobs 内部怪物 ID |
| `max-health` | 数值或 `'min~max'` | 否 | 保持实体默认 | 快捷设置 `minecraft:max_health` 基础值（`1 ~ 1000000`），支持 `'min~max'` 随机区间（如 `'24~28'`），生成时将生命值回满；**不可与 `attributes.max_health` 重复声明** |
| `attributes.<属性ID>` | 数值或 `'min~max'` | 否 | 空 | 设置任意 Bukkit `Attribute` 基础值（如 `movement_speed`、`attack_damage`、`scale`、`armor`，可省略 `minecraft:`），范围 `-1000000 ~ 1000000`（`max_health` 下限为 `1`），均支持 `'min~max'` 随机区间，按该怪物的生成种子确定性抽取 |
| `display.name` | 字符串 | 否 | `null` | 实体头顶自定义名称（非空字符串，支持颜色代码与 `{lang:...}`） |
| `display.name-visible` | 布尔 | 否 | `null` | 是否远距离常显名称标签 |
| `display.glowing` | 布尔 | 否 | `null` | 是否附加发光轮廓效果 |
| `options.can-pickup-items` | 布尔 | 否 | `null` | 是否允许拾取地面掉落物 |
| `options.silent` | 布尔 | 否 | `null` | 是否静音原版生物音效 |
| `options.collidable` | 布尔 | 否 | `null` | 是否有实体挤压碰撞 |
| `options.remove-when-far-away` | 布尔 | 否 | `null` | 远离玩家时是否自然刷新消失（副本建议设为 `false`） |
| `loot-quality-profile` | 字符串 | 否 | `null` | 指定物品品质档案 ID（来自 `loot_qualities/<ID>.yml`）；当 `equipment` 或 `drops` 中任意条目配置了 `dynamic` 时**必填** |
| `equipment.<槽位>` | ItemFormat™ 或装备池 | 否 | 空 | 支持 `main-hand`、`off-hand`、`helmet`、`chestplate`、`leggings`、`boots`。固定装备支持 `chance`（`0 ~ 100`，默认 `100`）、`dynamic`、`quality-weights`；按强度配装时使用 `pool`（见下文）。插件穿戴的装备掉落率自动设为 `0`，不会作为原版掉落物爆出 |
| `drops` | ItemFormat™ 列表 | 否 | `null`（走原版/全局掉落） | 显式替换该怪物的死亡物品掉落（设为空列表 `[]` 表示必定不掉物品，优先级高于档案 `mob-drops.prevent-vanilla-drops`）。列表每项为 [ItemFormat™](../../format/itemformat-tm/README.md)，额外支持 `chance`（`0 ~ 100`，默认 `100`）、`dynamic` 与 `quality-weights`；掉落物自动标记为本局战利品 |
| `drop-exp` | 整数 | 否 | `null`（走档案 `mob-drops.drop-exp`） | `>= -1`：`-1` 保留默认死亡经验，`0` 不掉经验，正整数固定掉落指定经验值（结算时还会乘以怪物品质的 `exp-multiplier`） |
| `drop-actions` | 动作节 | 否 | `null` | 怪物被本局活跃玩家击杀时执行的[动作格式](../../format/action-format.md)。默认仅对击杀者执行；在单条动作上加 `all-dungeon-players: true` 则对同实例世界内所有在线活跃队友执行 |
| `power` | 列表或映射节 | 否 | 空 | 对接 **EnchantedMobs**：可填已注册 Power ID 列表，或内联编写 `powers` + `on-...` 触发器（与 `room-bindings` 的固定 Power 合并生效） |
| `power-level` | 整数或 `'min~max'` | 否 | 默认等级 | EnchantedMobs Power 等级或随机区间（若所在房间 `room-bindings` 也配置了 `power-level`，房间级设置优先） |
| `mythicrewards` | 字符串或映射节 | 否 | `null` | 对接 **MythicRewards**：填写规则文件名（不含 `.yml`），或直接内联 `general-actions` / `all-actions` / `pack-actions` 按伤害贡献排名发奖 |

---

## 动态装备与动态掉落（`dynamic` 与 `quality-weights`）

`drops` 中的任意掉落项，以及 `equipment.<槽位>` 的固定装备或 `pool` 内的候选装备，均可配置 **`dynamic:`** 和 **`quality-weights:`**，复用战利品系统的动态耐久、随机附魔、属性词条与品质抽取机制：

* **前置要求**：实体顶层必须配置有效的 `loot-quality-profile: <品质档ID>`，否则使用 `dynamic` 会在加载时报错。
* **`dynamic:`**：写法与战利品表完全一致，支持耐久模式（`durability-mode` / `durability`）、随机附魔池（`enchants.pool`）与品质属性词条，完整字段参阅[战利品表配置](../loot-and-keys/loot-tables.md)。
* **`quality-weights:`**：仅在同条目配置了 `dynamic` 时允许填写（单独写 `quality-weights` 会报错），用于覆写该条目从 `loot-quality-profile` 中抽取各物品品质的权重，完整规则参阅[物品品质档案](../loot-and-keys/loot-qualities.md)。
* **与怪物品质联动**：生成动态装备与结算动态掉落时，怪物自身品质的 `drop-quality-rarity-percent` 会自动作为稀有度加成传入物品品质抽取，提高高稀有度物品品质的命中概率。

---

## 按怪物强度穿戴装备（`equipment.<槽位>.pool`）

给某个槽位配置 `pool`，即可让高强度怪物更常穿戴装备，并从更高档的候选池里抽取。下例取材自 `greyward_vindicator` 与 `mossdeep_salt_crypt_guard`，保留固定或阶梯武器，同时让护甲按强度与品质分档：

```yaml
loot-quality-profile: greyward_equipment
equipment:
  off-hand:
    material: SHIELD
    chance: 40
  helmet:
    base-chance: 25
    chance-per-power-level: 2
    pool:
      - material: CHAINMAIL_HELMET
        max-power-level: 23
        weight: 5
        dynamic:
          enchants:
            pool:
              protection:
                weight: 4
                level: '1~2'
              unbreaking:
                weight: 2
                level: 1
      - material: IRON_HELMET
        min-power-level: 20
        max-power-level: 35
        weight: 5
        dynamic:
          enchants:
            pool:
              protection:
                weight: 4
                level: '2~3'
      - material: DIAMOND_HELMET
        min-power-level: 32
        qualities:
          - elite
        weight: 2
        dynamic:
          enchants:
            pool:
              protection:
                weight: 5
                level: '2~3'
              unbreaking:
                weight: 2
                level: 2
```

### 装备池校验与抽取规则

* **槽位级字段**（仅在配置 `pool` 时生效）：
  * `chance` 或 `base-chance`：`0 ~ 100`，默认 `100`（两者等价，**不可同时填写**）。
  * `chance-per-power-level`：`0 ~ 100`，默认 `0`（仅限装备池槽位；固定装备槽位禁止填写 `base-chance` 或 `chance-per-power-level`）。
  * 最终穿戴概率为 `clamp(base-chance + 怪物强度 × chance-per-power-level, 0, 100)`。这里的“怪物强度（`powerLevel`）”来自[怪物品质与难度缩放](mob-qualities.md)计算的深度、难度与品质加成，与单独配置的 EnchantedMobs `power-level` 无关。
* **候选池条目（`pool` 列表）约束**：
  * 每个槽位的 `pool` 须包含 **`1 ~ 32`** 项。
  * **每项必填 `material`**（非空材质名），并支持标准 ItemFormat™ 字段以及可选的 `dynamic` / `quality-weights`。
  * **严禁在 `pool` 子项内部填写** `chance`、`base-chance`、`chance-per-power-level` 或嵌套 `pool`（这些字段仅属于外层槽位）。
  * 过滤与权重字段：
    * `min-power-level`：整数 `>= 0`，默认 `0`（含端点）。
    * `max-power-level`：整数 `>= min-power-level`，默认不限（含端点）。
    * `qualities`：不重复的怪物品质 ID 列表（匹配 `[a-z0-9_-]{1,64}`），省略或留空列表表示不限品质。
    * `weight`：整数 `1 ~ 10000`，默认 `1`，在所有符合条件的候选中按权重抽取。
* **未命中时的差异**：
  * 配置了 `pool` 的槽位在概率未命中或无符合条件的候选时，**会显式清空该槽位**（不会保留原版生物自带装备）。
  * 未使用 `pool` 的固定装备槽位在 `chance` 未命中时，保留实体原有装备。

---

## 第三方插件联动说明

* **EnchantedMobs**：
  * 未配置 `power` 或 `power-level` 的怪物会按[怪物品质档](mob-qualities.md)计算出的 `powerLevel` 自动抽取 Power。默认普通怪从 `8` 点等级预算起步，精锐从 `12` 点起步；每 `1` 点深度增加 `8` 点，每升 `1` 档难度增加 `2` 点（可通过品质档的 `power-level-bonus` 与 `scaling.power-per-depth` / `scaling.power-per-difficulty` 调整）。
  * 怪物或房间手写的 `power`、`power-level` 优先，自动抽取不会再叠加。
  * 安装两边支持外部接管的版本后，副本怪物的基础属性、品质和名称由 UltimateDungeon 决定；EnchantedMobs 的全局生成器不扫描副本世界。`set_attribute` 不会改写副本敌人的基础属性。
* **MythicRewards**：
  * 副本世界不参与 MythicRewards 的全局规则匹配。只有配置了 `mythicrewards` 的怪物，才会在 UltimateDungeon 确认真正计入本局的击杀后结算一次；中止或清怪不发奖。伤害累计到本次击杀结算，不受规则的 `time-out-ticks` 影响。
