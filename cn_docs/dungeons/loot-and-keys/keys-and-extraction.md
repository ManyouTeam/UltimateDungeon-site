# 🔑钥匙机关与带出规则

通过战利品条目中的 `key-id` 与 `dungeon-only`，可以在地牢内实现“找钥匙开锁门”或“仅限本局使用的消耗品”，同时防止玩家把副本机关道具带回主世界或从外部伪造带入。

---

## 钥匙配置与门锁联动流程

### 1. 配置钥匙掉落

在 `loot/*.yml` 的战利品条目（或 `room_control` 的 `ITEM` 操作）中声明 `key-id`（匹配 `[a-z0-9_-]{1,64}`），推荐搭配 `guaranteed: true` 并通过地牢档案的 `room-bindings` 绑定到特定房间宝箱。

以下是内置包 `mossdeep` 的墓室钥匙示例（`pack/mossdeep/loot/mossdeep_crypt_key.yml`）：

```yaml
id: mossdeep_crypt_key
rolls: 2
entries:
  key:
    key-id: mossdeep-crypt
    guaranteed: true
    item:
      material: TRIPWIRE_HOOK
      name: '{lang:pack-text.mossdeep_crypt_key.key.name}'
      lore:
        - '{lang:pack-text.mossdeep_crypt_key.key.lore.1}'
      amount: 1
  torch:
    weight: 4
    amount: '4~8'
    item:
      material: TORCH
```

* 声明了 `key-id` 的物品会自动附带本局专属标记（等效于同时启用 `dungeon-only: true`），不可带出副本。
* 即使该条目同时启用了 `dynamic`（包括 MythicChanger 的 `change-item-pool` 改写），系统也会在生成完成后重新补写 `key-id` 与 `dungeon-only` 的 PDC 标记，确保改写不会抹掉钥匙签名。

### 2. 配置门锁消耗

在门锁房间的 `on-flow-interact` Power 中使用 [`room_key`](../powers/abilities.md) 能力，填写一致的材质 `key` 与 `key-id`。玩家手持钥匙右键门锁控制点时，系统会同时校验：

* 物品材质是否匹配；
* 钥匙 ID 是否一致；
* 本局战利品的 PDC（PersistentDataContainer）签名是否属于当前副本实例（外部伪造或上一局遗留的同名物品均无效）。

校验通过后消耗 `1` 枚钥匙并执行解锁分支。

### 3. 离场自动剥离

以下物品在玩家撤离、通关或失败结算离开副本时，都会被系统**自动递归剥离**（包括玩家背包、副手、装备栏以及潜影盒与收纳袋内部），不会污染主世界经济：

* 所有带有 `key-id` 的副本机关钥匙；
* 所有标记了 `dungeon-only: true` 的本局专属消耗品；
* `recover` / `scavenger` 目标生成的任务遗物和委托样本。

---

## 与地牢档案带出与撤离规则的联动

本页仅负责**物品自身的本局标记与剥离**；副本整体如何带入物品、如何撤离、失败时是否保留战利品以及通关奖励发放，均在地牢档案中配置：

* **入场携带、失败保留与通关结算**：参见[入场、经济与结算](../profiles/entry-and-economy.md)中的 `entry.carry`、`loot.keep-on-failure` 与 `loot.completion`。
* **撤离方式与传送门配置**：参见[房间池、规则与撤离](../profiles/pools-and-rules.md)中的 `extraction`（`ANYWHERE` / `AT_POINT` / `PORTAL`）与提前撤离规则。
* **封锁提前撤离词缀**：若本局抽中带有 `lock-early-exit: true` 的 [`run_rule`](../affixes/affix-effects.md#8-run_rule副本时间怪物等级与提前撤离规则) 词缀，队伍必须先完成主目标才能撤离。
