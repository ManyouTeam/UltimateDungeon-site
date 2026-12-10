# 📖 Development guide

UltimateDungeon exposes a public main-thread API in `cn.superiormc.ultimatedungeon.api`. Third-party plugins can also register economy, item, entity, affix, objective, and topology extensions.

## Declare the dependency

In your `plugin.yml`:

```yaml
depend:
  - UltimateDungeon
```

## Declare configuration requirements for actions and conditions

Extend `AbstractRunAction` and implement `onDoAction(ObjectSingleAction, ObjectThingRun)`, or extend `AbstractCheckCondition` and implement `onCheckCondition(ObjectSingleCondition, ObjectThingRun)`. Pass the configured type to `super(type)` and register the handler with the corresponding manager's `registerNewAction(id, handler)` or `registerNewCondition(id, handler)`.

Declare required keys with `setRequiredArgs` in the constructor. If you override `compile(node)`, call `super.compile(node)` first. Use `requireText` for nonempty text and `compileActions` or `compileConditions` to compile nested nodes at load time. At runtime, read the player and amount from `ObjectThingRun`. Pass the same context to children so they keep the amount and the setting that controls condition side effects. The amount defaults to `1`; a caller-supplied text placeholder still takes precedence.

## DungeonHelper and RunView

Call every `DungeonHelper` method on the **Bukkit server's main thread**, or it throws `IllegalStateException`.

| Method | Returns | Description |
| --- | --- | --- |
| `DungeonHelper.getRun(UUID member)` | `Optional<RunView>` | Read-only view of the player's current run |
| `DungeonHelper.start(Player player, String profile)` | `void` | Start the specified profile for the player and party, using the default difficulty and size and a random seed |
| `DungeonHelper.extract(Player player)` | `void` | Request extraction, as with `/dungeon leave` |
| `DungeonHelper.adjustTime(UUID member, long deltaSeconds)` | `boolean` | Adjust remaining time in the player's active run. `deltaSeconds` must be nonzero and between `-3600` and `3600`. Fires a cancellable `DungeonTimeChangeEvent`. |

### RunView and RunOutcome

`RunView` is an immutable Java record:

* `spec()` (`RunSpec`): Request ID, profile ID, theme ID, seed, difficulty, affix IDs, objective ID, size ID, time limit, and content revision.
* `state()` (`RunState`): Current lifecycle state.
* `remainingSeconds()` (`long`): Seconds left.
* `progress()` (`int`): Main objective progress.
* `target()` (`int`): Required objective total.

`RunOutcome` gives the reason the run ended: `COMPLETE` (completed), `BAIL` (early extraction), `FAIL` (timed out or party wipe), or `SYSTEM_ABORT` (aborted by an administrator or the system).

### Example

```java
import cn.superiormc.ultimatedungeon.api.DungeonHelper;
import cn.superiormc.ultimatedungeon.api.RunView;

Optional<RunView> view = DungeonHelper.getRun(player.getUniqueId());
view.ifPresent(run -> {
    getLogger().info("Current dungeon: " + run.spec().profileId()
            + ", Progress: " + run.progress() + "/" + run.target()
            + ", Time left: " + run.remainingSeconds() + "s");
});

// Extend the run by 30 seconds.
boolean adjusted = DungeonHelper.adjustTime(player.getUniqueId(), 30L);
```
