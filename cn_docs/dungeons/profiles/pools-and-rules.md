# 🎲主题池、目标池与撤离规则

在档案中通过 `theme-pool`、`objective` / `objective-pool`、`encounter`、`loot`、`difficulty`、`affixes` 与 `extraction` 控制每局的主题、任务、难度成长与撤离方式：

```yaml
theme-pool:
  mossdeep: 1

objective-pool:
  mossdeep_resonance: 4
  mossdeep_delvers:
    weight: 2
    min-difficulty: 3
    sizes:
      - medium
      - large
  mossdeep_trail:
    weight: 1
    max-difficulty: 2

encounter: mossdeep_watch
loot:
  chest: mossdeep_satchel
  completion: mossdeep_cache

extraction:
  method: portal
  points: 5
  scope: party
  channel-seconds: 10

difficulty:
  default: 1
  max: 5

affixes:
  count: 1
  pool:
    lucky: 2
    extended: 2
    crowded: 1
    enraged: 1
```

---

## 主题池（`theme-pool`）

按权重抽取本局基础主题（多层档案中各楼层可在 `layout.floors.<楼层>.theme` 覆盖）。所选主题必须在所有候选房间及其允许旋转角度下通过编译校验。

---

## 目标与目标池（`objective` / `objective-pool`）

两者**二选一必填且互相排斥**：

* **`objective`**：可写单个目标 ID 字符串，或 `目标ID: 权重` 映射表。普通开本按权重抽取；通过 `/dungeon start <档案> --objective=<目标ID>` 可直接指定目标。
* **`objective-pool`**：支持按难度与规模筛选的进阶目标池，条目数为 **`1 ~ 32`** 个：
  * **整数简写**：直接写 `<目标ID>: <权重>`（整数 `1 ~ 10000`），等价于不限难度与规模。
  * **完整映射**：允许以下 4 个字段：

| `objective-pool.<目标ID>` 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `weight` | 整数 | 否 | `1`（`1 ~ 10000`） | 抽选权重 |
| `min-difficulty` | 整数 | 否 | 不限（`1 ~ 5`） | 仅当本局最终难度 `>= min-difficulty` 时才允许抽选 |
| `max-difficulty` | 整数 | 否 | 不限（`1 ~ 5`） | 仅当本局最终难度 `<= max-difficulty` 时才允许抽选 |
| `sizes` | 字符串列表 | 否 | 不限规模 | 非空无重复的规模列表；**列出的每个规模 ID 都必须已在 `layout.sizes` 中定义**（若档案未配置 `layout.sizes` 则不可填写此项） |

{% hint style="info" %}
`objective-pool` 会先根据**本局规模**以及**词缀调整后的最终难度**过滤候选列表，再按权重抽取；即使玩家通过 `--objective=` 显式指定目标，也同样必须通过该筛选条件。
{% endhint %}

---

## 默认遭遇与战利品表（`encounter` / `loot`）

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `encounter` | 字符串 | **是** | 档案默认遭遇生成表 ID（`encounters/*.yml`），作为 5 级绑定优先级链的最底层兜底 |
| `loot.chest` | 字符串 | **是** | 档案默认宝箱战利品表 ID（`loot/*.yml`），用于未在楼层、房间绑定或模板 POI 上单独指定的宝箱 |
| `loot.completion` | 字符串 | **是** | 队伍达成主目标并成功通关（`COMPLETE`）时发放给每位通关队员的结算战利品表 ID |

> 遭遇与宝箱战利品表的完整 5 级覆盖优先级链（逐 POI → 模板 `profile` → 房间级绑定 → 楼层默认 → 档案默认）详见[房间绑定、内联事件与 HUD](rooms-and-hud.md#房间内容绑定room-bindings)；钥匙与 `dungeon-only` 物品的带出规则见[钥匙机关与带出规则](../loot-and-keys/keys-and-extraction.md)。

### 通关与房间奖励界面

在档案已有的 `loot` 节中添加 `completion-ui`，给成功通关的玩家额外一次领奖界面。原有物品奖励仍由 `loot.completion` 发放。

```yaml
loot:
  chest: ruins_chest
  completion: ruins_clear
  completion-ui: 'flipcard:ruins_bonus'
```

特殊房间可在 `room_finish` 中设置 `reward-ui`，写法与 `completion-ui` 相同，例如 SpinToWin 转盘 `'spintowin:wheels/ruins_bonus'`（转盘界面需 ArcMenu）。抽取次数、价格和奖品由对应插件控制；地牢奖励要免费时，请使用专门配置的免费界面。

玩家出本且原背包恢复后，插件尝试打开一个待领取的界面。使用 Velocity 时把翻牌、转盘插件装在入口服，Worker 会通过共享背包目录保留资格。没能弹出或还有其他待领取奖励时，在副本外运行 `/dungeon rewards`。一次奖励对应一次开界面机会，不限制界面内的抽取次数。

如果打开界面时服务端中断，资格仍在玩家背包记录的 `reward-uis` 中。为避免重复发奖，带有 `reward-uis-opening` 标记的条目不会自动重试；服主确认外部插件未发奖后，可在关服时仅清除该条对应的标记。

---

## 难度与词缀（`difficulty` & `affixes`）

### `difficulty`（难度等级与全系统缩放）

* `difficulty.max`：最高难度，范围 `1 ~ 5`（默认 `1`）。
* `difficulty.default`：默认难度，范围 `1 ~ max`（默认 `1`）。

每提升 `1` 级难度（记 `difficultySteps = difficulty - 1`），会对以下 5 个系统联动生效：

1. **遭遇刷怪数量**：支持缩放的遭遇点每波多刷 `1` 只怪物，公式为 `clamp(base + difficultySteps + extraMobs, 1, 8)`。
2. **怪物品质与属性缩放（`mob_qualities`）**：使用内置默认品质表（`default.yml`）时，每提高 `1` 级难度：
   * 怪物生命值倍率 **`+0.07`**（`health-per-difficulty: 0.07`）；
   * 怪物攻击力倍率 **`+0.04`**（`attack-per-difficulty: 0.04`）；
   * EnchantedMobs Power 预算 **`+2`**（`power-per-difficulty: 2`）；
   * 精英/稀有品质权重进度按 `clamp((depth + 0.25 * difficultySteps) / qualityDepthSpan, 0, 1)` 推进。
   * 如需自定义上述系数，可在 `mob_qualities/*.yml` 中调整，详见[怪物品质与缩放](../entities-and-encounters/mob-qualities.md)。
3. **宝箱额外抽取次数**：每提高 `2` 级难度额外增加 `1` 次随机抽取（`floor(difficultySteps / 2)`）。
4. **战利品与目标筛选**：驱动战利品条目和 `objective-pool` 中的 `min-difficulty` / `max-difficulty` 门控。
5. **房间伤害能力**：放大配置了 `scale-difficulty: true` 的 `room_damage` 能力伤害。

### `affixes`（开局词缀）

* `affixes.count`：每局不重复抽取的词缀数量（范围 `0 ~ affixes.pool 大小`，默认 `0`）。
* `affixes.pool`：候选词缀权重表（`词缀ID: 权重`），详见[词缀系统](../affixes/README.md)。

---

## 撤离规则（`extraction`）

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `extraction.method` | 字符串 | 否 | `at-point` | 撤离方式：<br>• `at-point`：在 `extraction` POI 附近 `radius` 格内右键交互方块或输入 `/dungeon leave`<br>• `anywhere`：副本内任意位置输入 `/dungeon leave`<br>• `portal`：走进撤离传送门方块触发撤离 |
| `extraction.channel-seconds` | 整数 | **是** | `0 ~ 30` | 引导读条秒数；`0` 表示即时撤离。普通撤离须原地等待，传送门撤离只需留在门内 |
| `extraction.radius` | 整数 | 否 | **`3`**（`1 ~ 64`） | `at-point` 模式下允许触发撤离的交互半径（格） |
| `extraction.conditions` | 条件节 | 否 | 空 | 可选附加撤离[条件格式](../../format/condition-format.md) |

### 使用 `portal` 传送门撤离

以下 4 个字段**仅允许在 `extraction.method: portal` 时配置**（其他模式下填写会直接报错）：

```yaml
extraction:
  method: portal
  points: 5
  max-uses-per-point: 1
  scope: individual
  activate-on-ready: true
  channel-seconds: 3
```

| `portal` 专属字段 | 类型 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- |
| `points` | 整数 | 未设置（`1 ~ 144`） | 指定每局在地图中规划生成的撤离房间数量（Greyward 和 Mossdeep 均设为 `5`）。**当设置了 `points`（`> 0`）时，起点房不再强制要求自带 `extraction` POI**；限次个人撤离需要更多撤离房时，系统会自动按队伍人数上调 |
| `max-uses-per-point` | 整数 | `0`（不限次） | 每扇门单独计数，每成功撤出 1 人扣 1 次；省略、`0` 或负数均表示不限次。次数用尽后清空门内方块，保留门框与“已耗尽”标记 |
| `scope` | 字符串 | 限次默认 `individual`<br>不限次默认 `party` | `individual` 仅结算进门玩家；`party` 在主目标达成后沿用全队撤离，但该门剩余次数必须足够让所有可通关队员各用一次（目标未达成时仍只结算提前撤离的个人） |
| `activate-on-ready` | 布尔 | `false` | 设为 `true` 且所选目标是 `completion: extract` 时，主目标达成前只有空门框；达成后自动点亮，进度回退未达标时再次关闭；已耗尽的门不会重新打开 |

#### 传送门布局与房间模板要点

* **方块结构**：门框可用任意方块，门内用 `minecraft:nether_portal[axis=x]` 或 `minecraft:nether_portal[axis=z]` 填充（玩家进门触发副本撤离，不会进入下界）。每片连成一体的门内方块只放 1 个 `extraction` POI；锚点可在门内或紧贴门内方块的门框上（在实心门框上时需配 `interactionStand`）。不同门的内部不可相连。
* **限次人数配额**：当 `scope: individual` 且 `max-uses-per-point > 0` 时，布局按实际入场人数要求至少 `max(points, ceil(人数 / max-uses-per-point))` 个不同的撤离房间（每间房只计 1 次，且须有 100% 必生的 `extraction` POI）。若房间池或尺寸无法满足配额，副本会在创建世界前取消并提示所需房间数。
* **读条与打断**：`channel-seconds > 0` 时在 ActionBar 显示倒计时；可在同一扇门的格子间小幅移动，但走出门外、受伤或房间事件锁定都会打断读条（触发 `on-extraction-interrupt`）。
* **小地图标记**：已探索区域的撤离点显示为灰色圆环，主目标达成后变为青色；次数耗尽后变回灰色且不再作为方向提示目标。

{% hint style="info" %}
**单人撤离成功后**：若队内还有可旁观的存活队友，玩家会自动进入旁观模式（触发 `on-player-spectate`），输入 `/dungeon leave` 可随时离场；无队友可旁观或本局结束时自动返回。旁观者不再计入存活队员，也不再消耗撤离次数。
{% endhint %}
