# 🌐世界边界与缩圈（`world-border`）

每场 UltimateDungeon 副本都在独立的临时世界中运行。`world-border` 会在副本世界创建完成后自动套用原版世界边界，用于限制玩家活动范围，并支持按时间或主目标进度触发平滑缩圈（`shrink`）。

---

## 全局默认配置与档案局部覆盖

世界边界支持两层配置：

1. **全局默认配置**：写在 `plugins/UltimateDungeon/config.yml` 的 `instances.world-border` 下（详见[地牢全局配置与外部联动](../global-options.md)），对所有未单独配置的档案生效。
2. **档案级局部覆盖**：写在 `profiles/<档案ID>.yml` 顶层的 `world-border` 下。**只需写出需要修改的字段**，其余字段自动继承 `config.yml`。

```yaml
# 示例：仅在当前档案开启缩圈，其余参数继承 config.yml
world-border:
  center: extraction
  shrink:
    enabled: true
    trigger: last-seconds
    trigger-seconds: 120
    target-size: 24.0
    duration-seconds: 90
```

{% hint style="warning" %}
`world-border` 与 `world-border.shrink` 均启用严格字段校验：拼错字段名或填写未支持的键会直接导致加载失败。
{% endhint %}

---

## 完整配置字段表

### 1. 基础边界参数

| 字段 | 类型 | 默认值 | 有效范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `enabled` | 布尔 | `true` | `true` / `false` | 是否启用副本世界边界；设为 `false` 时不设置边界 |
| `mode` | 字符串 | `auto` | `auto` / `fixed` | • `auto`：自动测量本局全部房间、走廊与捷径的完整范围，外圈加上 `padding`<br>• `fixed`：直接使用固定边长 `size` |
| `padding` | 小数 | `16.0` | `0.0 ~ 10000.0` | 仅 `mode: auto` 生效：在整座地牢外缘额外留白格数，初始边长为 `(最大半宽 + padding) × 2` |
| `size` | 小数 | `256.0` | `1.0 ~ 59999968.0` | 仅 `mode: fixed` 生效：正方形边界初始总边长（格）；**必须包含玩家出生点**，否则开局报错中止 |
| `center` | 字符串 | `layout` | `layout` / `spawn` / `extraction` | • `layout`：整座地牢所有预留区域的几何中心<br>• `spawn`：起点房间的玩家出生点<br>• `extraction`：首个 `extraction` 撤离点（无撤离点时回退至 `spawn`） |
| `damage-amount` | 小数 | `0.2` | `0.0 ~ 1000.0` | 越出安全缓冲区后，每超出 1 格每秒受到的生命值伤害 |
| `damage-buffer` | 小数 | `2.0` | `0.0 ~ 10000.0` | 越过边界红线后，允许超出多少格仍不扣血的缓冲距离 |
| `warning-distance` | 整数 | `2` | `>= 0` | 距边界多少格以内开始屏幕泛红预警 |
| `warning-time` | 整数 | `5` | `>= 0` | 收缩中的边界预计多少秒内碰到玩家时提前预警 |

### 2. 缩圈参数（`world-border.shrink`）

默认关闭（`enabled: false`）。触发后在指定时间内平滑收缩至 `target-size`，并向副本内所有存活玩家发送语言文件中的 `run.world-border-shrink` 提示（支持 `{seconds}` 占位符）。

| 字段 | 类型 | 默认值 | 有效范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `shrink.enabled` | 布尔 | `false` | `true` / `false` | 是否开启缩圈 |
| `shrink.trigger` | 字符串 | `last-seconds` | `start` / `goal-ready` / `last-seconds` | • `start`：副本开局即开始缓慢收缩<br>• `goal-ready`：主目标达成瞬间开始收缩<br>• `last-seconds`：倒计时剩余秒数 `<= trigger-seconds` 时开始收缩 |
| `shrink.trigger-seconds` | 整数 | `120` | `>= 1` | 仅 `trigger: last-seconds` 生效：剩余多少秒时触发缩圈 |
| `shrink.target-size` | 小数 | `32.0` | `1.0 ~ 59999968.0` | 缩圈最终边长（格）；若大于等于初始边长则自动夹紧且不触发收缩 |
| `shrink.duration-seconds` | 整数 | `90` | `>= 1` | 从初始边长平滑收缩到 `target-size` 所需秒数 |

{% hint style="info" %}
每场副本最多触发一次缩圈。修改 `config.yml` 或档案中的 `world-border` 后执行 `/dungeon reload`，对后续新开的副本生效。如需同时配置坠落虚空时的保护动作，请参见[虚空坠落保护（`void-fall`）](entry-and-economy.md#虚空坠落保护void-fall)。
{% endhint %}

---

## 常见玩法配置示例

### 场景 1：常规地牢防出界（默认推荐）

```yaml
world-border:
  enabled: true
  mode: auto
  padding: 16.0
  center: layout
  damage-amount: 0.2
  damage-buffer: 2.0
  warning-distance: 2
  warning-time: 5
  shrink:
    enabled: false
```

### 场景 2：最后 2 分钟向撤离点收拢

```yaml
world-border:
  enabled: true
  mode: auto
  padding: 12.0
  center: extraction
  damage-amount: 1.0
  damage-buffer: 1.0
  warning-distance: 6
  warning-time: 10
  shrink:
    enabled: true
    trigger: last-seconds
    trigger-seconds: 120
    target-size: 28.0
    duration-seconds: 90
```

### 场景 3：主目标完成后极速缩圈逃生

```yaml
world-border:
  enabled: true
  mode: auto
  center: spawn
  damage-amount: 1.5
  shrink:
    enabled: true
    trigger: goal-ready
    target-size: 20.0
    duration-seconds: 60
```

### 场景 4：固定大小竞技场副本

```yaml
world-border:
  enabled: true
  mode: fixed
  size: 96.0
  center: spawn
```
