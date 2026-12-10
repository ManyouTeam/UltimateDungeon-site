# 📣 Events

UltimateDungeon provides eight custom Bukkit events in `cn.superiormc.ultimatedungeon.api`. They all extend `GameplayEvent`. Use `event.getRun()` to get a read-only `RunView` snapshot.

| Event class | Cancellable | Event-specific getters | When it fires |
| --- | --- | --- | --- |
| `DungeonPreStartEvent` | ✅ `Cancellable` | None | After admission checks, just before startup. Cancel it to prevent the run from starting. |
| `DungeonRunStartEvent` | ❌ | None | Once the dungeon is ready and players have been teleported in |
| `DungeonRoomEnterEvent` | ❌ | `getPlayerId()`, `getRoomId()`, `getTemplateId()`, `getWorldY()`, `isFirstVisit()` | When a player enters a ready room. `isFirstVisit()` indicates whether this is its first discovery. |
| `DungeonExtractEvent` | ❌ | `getPlayerId()`, `getOutcome()` | When a player finishes extracting |
| `DungeonRunCompleteEvent` | ❌ | None | When the run successfully completes its objective |
| `DungeonRunFailEvent` | ❌ | `getOutcome()` | On timeout, a party wipe, or a system or administrator abort |
| `DungeonSettlementEvent` | ❌ | `getPlayerId()`, `getSettlementId()`, `getOutcome()` | As each player's final inventory restoration and reward delivery starts |
| `DungeonTimeChangeEvent` | ✅ `Cancellable` | `getDeltaSeconds()` (`long`) | When `DungeonHelper.adjustTime` or the `adjust_run_time` Power changes the time remaining |

## Listener example

```java
import cn.superiormc.ultimatedungeon.api.DungeonRoomEnterEvent;
import cn.superiormc.ultimatedungeon.api.DungeonTimeChangeEvent;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;

public final class DungeonListener implements Listener {

    @EventHandler
    public void onRoomEnter(DungeonRoomEnterEvent event) {
        if (event.isFirstVisit()) {
            // The player discovers the room for the first time.
        }
    }

    @EventHandler
    public void onTimeChange(DungeonTimeChangeEvent event) {
        if (event.getDeltaSeconds() < -60) {
            event.setCancelled(true); // Disallow removing more than 60 seconds at once.
        }
    }
}
```
