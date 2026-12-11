# 📣事件

UltimateDungeon 在 `cn.superiormc.ultimatedungeon.api` 包下提供了 9 个 Bukkit 自定义事件。所有事件均继承自 `GameplayEvent`（可通过 `event.getRun()` 获取 `RunView` 只读快照）。

## 事件一览

| 事件类 | 是否可取消 | 独有 Getter 方法 | 触发时机 |
| --- | --- | --- | --- |
| `DungeonPreStartEvent` | ✅ `Cancellable` | 无 | 副本通过准入检查、即将正式启动前触发；取消可拦截本次开本 |
| `DungeonRunStartEvent` | ❌ | 无 | 副本构建就绪且玩家正式传送入场后触发 |
| `DungeonRoomEnterEvent` | ❌ | `getPlayerId()`、`getRoomId()`、`getTemplateId()`、`getWorldY()`、`isFirstVisit()` | 玩家进入地牢中的某个已就绪房间时触发；`isFirstVisit()` 指示是否为首次发现该房间 |
| `DungeonExtractEvent` | ❌ | `getPlayerId()`、`getOutcome()` | 玩家完成撤离离开副本时触发 |
| `DungeonRunCompleteEvent` | ❌ | 无 | 副本成功达成目标并通关时触发 |
| `DungeonRunFailEvent` | ❌ | `getOutcome()` | 副本因超时、全员阵亡或系统/管理员中止而失败时触发 |
| `DungeonSettlementEvent` | ❌ | `getPlayerId()`、`getSettlementId()`、`getOutcome()` | 每位玩家进入最终背包还原与奖励发放结算阶段时触发 |
| `DungeonTimeChangeEvent` | ✅ `Cancellable` | `getDeltaSeconds()`（`long`） | 通过 `DungeonHelper.adjustTime` 或 Power `adjust_run_time` 修改副本剩余时间时触发 |
| `DungeonChatEvent` | ✅ `Cancellable` | `getPlayer()`、`getMessage()`、`setMessage(String)`、`getRecipients()` | 玩家在副本频道发言时在主线程同步触发；取消会阻止投递、管理员旁听与控制台审计；可修改正文或缩小收件人集合（额外加入非本局玩家无效） |

## 监听示例

```java
import cn.superiormc.ultimatedungeon.api.DungeonRoomEnterEvent;
import cn.superiormc.ultimatedungeon.api.DungeonTimeChangeEvent;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;

public final class DungeonListener implements Listener {

    @EventHandler
    public void onRoomEnter(DungeonRoomEnterEvent event) {
        if (event.isFirstVisit()) {
            // 玩家首次发现新房间
        }
    }

    @EventHandler
    public void onTimeChange(DungeonTimeChangeEvent event) {
        if (event.getDeltaSeconds() < -60) {
            event.setCancelled(true); // 禁止单次扣除超过 60 秒
        }
    }
}
```
