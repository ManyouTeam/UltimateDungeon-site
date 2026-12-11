# 🎰通关与房间奖励界面（FlipCard / SpinToWin）

除了常规物品战利品表（`loot.completion`）外，UltimateDungeon 支持对接 **FlipCard**（翻牌）与 **SpinToWin**（转盘/抽奖）插件，在玩家成功通关或首次完成指定房间事件后，于出本并恢复原背包后自动弹出额外的奖励界面。

---

## 引用格式

两个配置入口均使用相同的 `<提供器>:<界面ID>` 格式：

| 提供器 | 格式示例 | 说明 |
| :--- | :--- | :--- |
| **FlipCard** | `'flipcard:ruins_bonus'` | 对应 FlipCard 中配置的翻牌界面 ID |
| **SpinToWin** | `'spintowin:ruins_bonus'` 或 `'spintowin:wheels/ruins_bonus'` | 对应 SpinToWin 的界面 ID；**转盘界面需要安装 ArcMenu** |

{% hint style="tip" %}
**免费领奖配置建议**
抽取次数、扣费规则与奖品池仍由 FlipCard / SpinToWin 自身控制。如果希望地牢通关奖励免费领取，请在对应插件中专门配置一套免费界面供地牢引用。每次地牢奖励授予**一次打开界面的机会**，不限制该界面内部允许的抽取次数。
{% endhint %}

---

## 两种配置入口

### 1. 地牢通关奖励界面（`profiles/<id>.yml`）

在档案已有的 `loot` 节中添加 `completion-ui`。它是额外奖励，原有通关物品仍按 `loot.completion` 发放：

```yaml
loot:
  chest: ruins_chest
  completion: ruins_clear
  completion-ui: 'flipcard:ruins_bonus'
```

### 2. 房间完成奖励界面（`room_finish.reward-ui`）

在房间事件或特殊房间 Power 的 `room_finish` 中设置 `reward-ui`：

```yaml
complete_room:
  type: room_finish
  label: '&a✓ 机关已破解'
  unlock: true
  reward-ui: 'spintowin:wheels/ruins_bonus'
```

* 房间**首次完成**时，会为当时在场且活跃的队员各登记一次该界面的打开机会。
* 玩家仍需成功出本并完成原背包恢复后，才会弹出登记的奖励界面。

---

## 领取流程、Velocity 跨服与异常恢复

* **自动弹出与 `/dungeon rewards`**：玩家安全离开副本且原背包恢复后，插件会自动尝试打开一个排队中的奖励界面。若当时无法打开（例如正在其他界面中），或单局获得了多个奖励界面，剩余资格会安全保留在玩家记录中，在副本外执行 `/dungeon rewards` 即可逐个打开。
* **Velocity 跨服部署**：请将 FlipCard / SpinToWin 安装在 **Entry 入口服**。Worker 副本服只校验引用格式，并通过共享背包目录将已获得的界面资格写入玩家记录；玩家返回入口服后即可自动弹出或通过 `/dungeon rewards` 打开。
* **异常中断防重发保护**：如果打开界面瞬间服务端意外中断，资格仍保留在玩家背包记录（`data/inventories/<UUID>.yml`）的 `reward-uis` 中。为防止重复发奖，带有 `reward-uis-opening` 标记的条目不会自动重试；服主确认外部插件确实未发放奖励后，可在关服时仅清除该条目对应的 `reward-uis-opening` 标记以允许重新打开。
