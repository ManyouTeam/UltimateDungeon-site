# 📦宝箱预设、次数与陷阱

## 宝箱预设（`chest_tiers/<预设ID>.yml`）

多个战利品表共享同一套宝箱分级、交互行为、陷阱池和装备品质权重时，可将通用配置抽离到 `chest_tiers/<预设ID>.yml`，并在 `loot/*.yml` 顶层通过 `preset: <预设ID>` 引用。

以下是内置包 `mossdeep` 的圣物匣预设示例（`pack/mossdeep/chest_tiers/mossdeep_reliquary_chest.yml`）：

```yaml
id: mossdeep_reliquary_chest
tier:
  id: epic
  bonus-rolls: 2
  quality-profile: mossdeep_equipment
  quality-weights:
    poor: 0
    common: 15
    rare: 45
    epic: 30
    legendary: 10
chest:
  per-player: true
  label: '{lang:pack-text.mossdeep_reliquary_chest.label}'
  open-actions:
    sound:
      type: sound
      sound: minecraft:block.enchantment_table.use
      volume: 0.9
      pitch: 1.2
  bonus-proc:
    chance: 0.20
    extra-rolls: 2
    actions:
      hint:
        type: action_bar
        message: '{lang:pack-text.mossdeep_reliquary_chest.bonus-message}'
trap:
  chance: 0.15
  powers:
    mossdeep_chest_snare: 2
    vault_affix_poison_trap: 2
```

### 继承与局部覆盖规则

`loot/*.yml` 声明 `preset: <预设ID>` 后，会继承预设的全部 `tier`、`chest` 与 `trap` 配置；本表显式声明的字段按以下规则覆盖（不写 `preset` 则完全使用内联配置）：

| 配置节 / 字段 | 覆盖行为与注意事项 |
| :--- | :--- |
| `tier.id`、`tier.bonus-rolls` | 仅覆盖显式声明的子字段，未声明的沿用预设。 |
| `tier.quality-profile` | **重要边界**：一旦在本表覆写了 `tier.quality-profile`，系统会将 `tier.quality-weights` **重置为新品质档案的默认权重**（不会保留预设里的 `quality-weights`）。若新档案需要自定义权重，必须在本表一并声明 `tier.quality-weights`。 |
| `tier.quality-weights`（未覆写 `quality-profile`） | 沿用预设的 `tier.quality-profile`，并以本表的 `tier.quality-weights` 替换预设权重映射（未列出的档位回退到品质档案默认权重）。 |
| `chest.per-player`、`break-to-loot`、`auto-pickup`、`remove-when-empty`、`label`、`open-actions` | 按字段逐项覆盖，未声明的继续沿用预设。 |
| `chest.bonus-proc` | **重要边界**：只要本表声明了 `chest.bonus-proc` 节，就会**整体替换**预设的整个 `bonus-proc` 配置块（必须重新提供 `chance` 和 `extra-rolls`；**若省略 `actions`，预设原有的 `bonus-proc.actions` 会被清空为 `null`**，不会继承）。 |
| `trap` | 只要本表声明了 `trap` 节，就会**整体替换**预设的 `trap.chance`、`trap.power` 与 `trap.powers`（须提供合法的 `trap.chance` 以及 `trap.power` 或 `trap.powers` 至少其一）。 |

---

## 宝箱最终抽取次数计算规则

开启房间宝箱时，系统按以下流程结算物品：

1. **必掉项（`guaranteed: true`）**：不消耗抽取次数，只要满足当前副本难度（`min-difficulty` / `max-difficulty`）、楼层深度（`min-depth`）以及动态品质可抽取条件即必定产出。
2. **随机抽取总次数**：
   先汇总附加抽数 `bonus`：
   ```text
   bonus = floorBonusRolls + extraChestRolls + floor((difficulty - 1) / 2) + tier.bonus-rolls + bonusProcExtraRolls
   ```
   * `floorBonusRolls`：多层地牢中当前所在楼层配置的 `bonus-rolls`（单层地牢为 `0`）；
   * `extraChestRolls`：本局所有 [`chest_rolls`](../affixes/affix-effects.md#3-chest_rolls宝箱抽取次数增减) 词缀的累加值；
   * `(difficulty - 1) / 2`：难度加成（整数除法，难度 `1~2` 为 `0`，难度 `3~4` 为 `+1`，以此类推）；
   * `tier.bonus-rolls`：宝箱分级（或预设）自带的额外抽取次数；
   * `bonusProcExtraRolls`：本次开箱触发 `chest.bonus-proc` 暴击时追加的 `extra-rolls`（矿脉 `vein` 不触发 `bonus-proc`）。

   再乘以词缀 [`loot_quality.quantity-percent`](../affixes/affix-effects.md#4-loot_quality战利品数量与稀有度百分比) 倍率，并钳制在 `[0, 64]` 区间内：
   ```text
   expected = clamp((rolls + bonus) * (1 + quantityPercent / 100.0), 0, 64)
   ```
   **小数部分按概率取整**：设 `rollCount = floor(expected)`，若存在小数部分 `frac = expected - rollCount`，则有 `frac` 的概率再 `+1` 次（例如 `expected = 3.4` 时，有 `60%` 概率抽 `3` 次、`40%` 概率抽 `4` 次）。

   #### 完整叠加计算示例

   假设玩家正在挑战**难度 3**的多层地牢，来到**锻炉层（`bonus-rolls: 2`）**，本局抽中了两条词缀：`chest_rolls: +1` 与 `loot_quality.quantity-percent: +25%`。玩家打开一个基础 `rolls: 3`、引用了 `mossdeep_reliquary_chest` 预设（`tier.bonus-rolls: 2`）的圣物匣：

   1. **计算难度加成**：`floor((3 - 1) / 2) = +1`。
   2. **汇总附加抽数 `bonus`**：
      * 未触发 `bonus-proc` 暴击时：`bonus = 2 (楼层) + 1 (chest_rolls 词缀) + 1 (难度) + 2 (宝箱预设 tier.bonus-rolls) + 0 = 6`。
      * 基础 + 附加 = `3 + 6 = 9` 次。
   3. **乘以数量百分比词缀并钳制到 `[0, 64]`**：
      * `expected = clamp(9 * (1 + 25 / 100.0), 0, 64) = 9 * 1.25 = 11.25`。
   4. **小数部分概率取整**：
      * `floor(11.25) = 11`，小数部分 `0.25` → 本次开箱有 **`75%` 概率执行 `11` 次**随机抽取、**`25%` 概率执行 `12` 次**随机抽取（此外 `guaranteed: true` 的必掉项独立发放，不占这 11~12 次额度）。
   5. *（若本次开箱同时触发了该预设 `20%` 概率的 `bonus-proc` 暴击，`extra-rolls: 2` 会先计入第 2 步：`bonus = 8`，`expected = (3 + 8) * 1.25 = 13.75`，即 `25%` 概率抽 `13` 次、`75%` 概率抽 `14` 次。）*

   > **注意**：通关结算（`loot.completion`）、Power 奖励（`give_run_loot` / `room_control: REWARD`）与商店交易（`room_trade`）调用的是奖励抽取模式，不叠加 `bonus` 与 `quantity-percent`（仅使用表自身的 `rolls`、`guaranteed` 与 `rarity-percent`）。

3. **稀有度加权偏移**：
   * 对**普通条目**（未配置 `dynamic`）：词缀 `loot_quality.rarity-percent` 仅调整原版物品稀有度（`ItemMeta.getRarity()`）不为 `COMMON` 的条目权重，倍率钳制在 `0% ~ 1000%`。
   * 对**动态条目**（配置了 `dynamic`）：抽取条目本身不受 `rarity-percent` 影响，抽中后再由 `rarity-percent` 放大品质档案中标记为 `rare: true` 的高品质权重，详见[战利品品质档案](loot-qualities.md)。
4. **子表递归合并（`include`）**：对每个被引用的子表递归执行抽取并合并产物（子表不会重复叠加主表的 `bonus`，但会继承 `quantity-percent`、`rarity-percent`、难度与深度；已访问过的表 ID 自动跳过，防止循环引用）。
5. **原版/数据包战利品表合并（`vanilla-loot`）**：若配置了 `vanilla-loot`，在末尾追加其生成的物品。

---

## 引用原版或数据包战利品表（`vanilla-loot`）

在 `loot/*.yml` 中加上 `vanilla-loot`，即可调用服务器已加载的 Minecraft 原版或数据包战利品表。可单独使用，也可与 `entries`、`include` 混用（三者至少填一种）：

```yaml
id: dungeon_vanilla_chest
chest:
  per-player: true
vanilla-loot:
  tables:
    - minecraft:chests/simple_dungeon
  rolls: 1
  luck-from-rarity: true
```

列表写法中的每张表等权（权重 `1`）抽取。需要指定权重时，将 `tables` 改为映射格式；数据包战利品表使用对应的命名空间：

```yaml
vanilla-loot:
  tables:
    dungeon:
      table: 'minecraft:chests/simple_dungeon'
      weight: 70
    vault:
      table: 'my_pack:chests/vault'
      weight: 30
  rolls: 2
  luck: 1.0
  luck-from-rarity: true
```

| 字段路径 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `vanilla-loot.tables` | 字符串列表或权重映射 | 是 | 无 | `1 ~ 64` 张**不重复**的已注册原版/数据包战利品表（校验 `NamespacedKey` 去重）；映射格式下每项须包含 `table`（表 ID）与 `weight`（整数 `1 ~ 10000`） |
| `vanilla-loot.rolls` | 整数 | 否 | `1` | 范围 `1 ~ 9`；每次独立按权重挑一张表并完整生成一次，不受宝箱 `bonus-rolls` 和 `quantity-percent` 影响 |
| `vanilla-loot.luck` | 小数 | 否 | `0.0` | 传递给 Minecraft `LootContext` 的基础幸运值（任意有限实数） |
| `vanilla-loot.luck-from-rarity` | 布尔 | 否 | `false` | 设为 `true` 时，最终幸运值为 `luck + rarityPercent / 100.0`（即稀有度词缀每 `+100%` 增加 `1` 点幸运），实际效果由目标战利品表的原版条件/质量决定 |

> **提示**：数据包需先由服务器加载，再执行 `/dungeon reload`；若找不到表 ID 或存在重复表 ID，重载时会直接报错。原版表产物会与其他副本战利品一起打上本局战利品标记、装箱分配，`per-player: true` 下同样按玩家独立生成。

---

## 宝箱交互行为配置（`chest`）

`chest` 节下的开关均为通用配置驱动，可自由组合出多人独立战利品箱、速刷破箱掉落、空箱自动消散与暴击爆箱等体验：

| 字段路径 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `chest.per-player` | 布尔 | `false` | **多人独立战利品**：设为 `true` 时不修改世界物理容器，每位队员打开该宝箱 POI 时都会基于各自种子生成并打开独立的 27 格个人虚拟容器，战利品互不抢夺，POI 悬浮标签也按玩家各自开启状态独立更新 |
| `chest.break-to-loot` | 布尔 | `false` | **破箱速掠**（仅 `per-player: false` 时生效）：允许玩家直接左键破坏尚未开启的宝箱方块，立即结算战利品、目标遗物/样本、宝箱陷阱、`open-actions` 与任务开箱计数 |
| `chest.auto-pickup` | 布尔 | `false` | 配合 `break-to-loot: true` 使用：破箱产出的物品优先直接塞入玩家背包，背包满溢出的部分再自然掉落到方块位置 |
| `chest.remove-when-empty` | 布尔 | `false` | **空箱消散**（仅 `per-player: false` 时生效）：玩家关闭已开启的物理容器时，若容器内部已完全取空，自动将方块清除为空气并播放烟雾粒子与木箱碎裂音效 |
| `chest.label` | 字符串 | `null` | 自定义该宝箱未开启时的 POI 悬浮名称（在 `per-player: true` 下同时作为个人虚拟容器标题），未设置时回退使用地牢档案的 `hud.chest` |
| `chest.open-actions` | 动作节 | `null` | 玩家首次打开宝箱（或破箱速掠）时执行的通用[动作格式](../../format/action-format.md) |
| `chest.bonus-proc.chance` | 小数 | `0.0` | 暴击追加抽取触发概率，范围 `0.0 ~ 1.0` |
| `chest.bonus-proc.extra-rolls` | 整数 | 配置 `bonus-proc` 时必填 | 触发暴击时额外追加的随机抽取次数，范围 `1 ~ 9` |
| `chest.bonus-proc.actions` | 动作节 | `null` | 触发暴击追加抽取时额外执行的[动作格式](../../format/action-format.md) |

---

## 宝箱陷阱配置（`trap`）

* `trap.chance`（`0.0 ~ 1.0`）与本局所有 [`chest_trap`](../affixes/affix-effects.md#5-chest_trap全局宝箱陷阱修正) 词缀的 `chance` 累加得到最终触发概率；若任意词缀设置了 `disable: true`，则本局所有宝箱陷阱一律不触发。
* 触发陷阱时，优先从 `trap.powers`（`PowerID: 权重` 映射）中按权重抽取一个 Power；若未配置 `trap.powers`，则使用 `trap.power`；若宝箱自身未配置陷阱 Power，则回退使用 `chest_trap` 词缀提供的后备 `power`。
* 被触发的 Power 须在 `powers/` 中包含 `on-chest-trap` 触发器，详见[能力系统](../powers/README.md)。
