# 📖开发指南

UltimateDungeon 为第三方开发者提供了主线程安全的公开 API（位于 `cn.superiormc.ultimatedungeon.api` 包下）以及可扩展的经济、物品、生物、词缀、目标与拓扑注册接口。

## 添加插件依赖

在你的 `plugin.yml` 中声明依赖：

```yaml
depend:
  - UltimateDungeon
```

---

## 注册 Action 或 Condition 时声明它的配置要求

自定义动作继承 `AbstractRunAction`，实现 `onDoAction(ObjectSingleAction, ObjectThingRun)`；自定义条件继承 `AbstractCheckCondition`，实现 `onCheckCondition(ObjectSingleCondition, ObjectThingRun)`。把配置中的 `type` 传给 `super(type)`，然后通过对应管理器的 `registerNewAction(id, handler)` 或 `registerNewCondition(id, handler)` 注册。

在构造器中用 `setRequiredArgs` 声明必填键。覆盖 `compile(node)` 时先调用 `super.compile(node)`，再用 `requireText` 校验非空文本，或用 `compileActions` / `compileConditions` 预编译嵌套节点。运行时从 `ObjectThingRun` 获取玩家和数量；把同一上下文传给子节点，保留 `{amount}` 与条件是否执行附带动作的设置。默认数量为 `1`，调用方显式提供的文本占位符仍优先。

## `DungeonHelper` 与 `RunView` API

`DungeonHelper` 提供了副本查询与控制入口，**所有方法必须在 Bukkit 服务器主线程上调用**（否则抛出 `IllegalStateException`）：

### 方法签名一览

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| `DungeonHelper.getRun(UUID member)` | `Optional<RunView>` | 查询玩家当前参与的副本只读视图 |
| `DungeonHelper.start(Player player, String profile)` | `void` | 以默认难度、规模与随机种子为玩家（及其队伍）开启指定地牢档案 |
| `DungeonHelper.extract(Player player)` | `void` | 为玩家发起一次撤离请求（等同于 `/dungeon leave`） |
| `DungeonHelper.adjustTime(UUID member, long deltaSeconds)` | `boolean` | 调整玩家所在运行中副本的剩余倒计时（`deltaSeconds` 范围 `-3600 ~ 3600` 且非 `0`），会触发可取消的 `DungeonTimeChangeEvent` |

### `RunView` 与 `RunOutcome` 数据结构

`RunView` 是一个不可变 Java Record，包含以下只读字段：
* `spec()`（`RunSpec`）：本局请求 ID、档案 ID、主题 ID、种子、难度、词缀 ID 列表、目标 ID、规模 ID、时间上限与内容摘要。
* `state()`（`RunState`）：当前副本生命周期状态。
* `remainingSeconds()`（`long`）：当前剩余倒计时秒数。
* `progress()`（`int`）：主线目标当前已完成进度。
* `target()`（`int`）：主线目标总需求值。

`RunOutcome` 枚举表示副本结束原因：`COMPLETE`（通关）、`BAIL`（提前撤离）、`FAIL`（超时或团灭失败）、`SYSTEM_ABORT`（管理员或系统强制中止）。

### 代码示例

```java
import cn.superiormc.ultimatedungeon.api.DungeonHelper;
import cn.superiormc.ultimatedungeon.api.RunView;

Optional<RunView> view = DungeonHelper.getRun(player.getUniqueId());
view.ifPresent(run -> {
    getLogger().info("当前地牢: " + run.spec().profileId()
            + ", 进度: " + run.progress() + "/" + run.target()
            + ", 剩余: " + run.remainingSeconds() + "s");
});

// 延长 30 秒副本时间
boolean adjusted = DungeonHelper.adjustTime(player.getUniqueId(), 30L);
```
