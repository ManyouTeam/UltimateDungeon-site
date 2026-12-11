# ⛏️离散洞穴与自由挖掘

使用 `layout.topology: scattered_cave` 可以将地牢房间三维散布在实心岩层中，不再局限于平面走廊网格；配合 `block-interaction` 可以开放自由挖掘与建造，让玩家自己开凿通道探索地牢。两项功能完全解耦——你既可以搭建纯离散洞穴，也可以在传统走廊布局中开启自由挖掘。

{% hint style="tip" %}
**快速试用示例配置**
仓库提供了开箱即用的[深岩远征示例档案](../../../docs/examples/profiles/deep_rock_expedition.yml)（复用 Greyward 内容包的房间、目标与战利品）。将其放入 `plugins/UltimateDungeon/general_configs/profiles/` 后执行 `/dungeon reload`，即可用 `/dungeon template layout deep_rock_expedition 42` 预览分布，或直接用 `/dungeon start deep_rock_expedition` 开局体验。
{% endhint %}

---

## 把房间散布在岩层中

在档案的 `layout` 中将 `topology` 设为 `scattered_cave`，并通过 `layout.scattered` 控制洞穴的三维散布范围、间距与随机连廊：

```yaml
layout:
  topology: scattered_cave
  start-template: greyward_gate
  start-y: 64
  room-count: 10
  rooms:
    - greyward_barricade
    - greyward_chapel
    - greyward_cistern
  scattered:
    bounds:
      radius: 80
      min-y: 12
      max-y: 84
    spacing:
      min-wall-thickness: 8
      max-neighbor-distance: 32
    max-attempts: 256
    connection:
      chance: 0.30
      max-corridor-length: 18
    depth-gradient:
      enabled: true
    cave-shell-hint: true

terrain: subterranean_deepslate
```

### `layout.scattered` 参数参考

| 字段 | 类型 | 范围 / 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `bounds.radius` | 整数 | `8 ~ 2048` | 水平散布半径（格），以起点 `(0, start-y, 0)` 为中心 |
| `bounds.min-y` / `max-y` | 整数 | `-56 ~ 310` / `min-y+1 ~ 311` | 散布高度闭区间；起点房间完整体积必须能放进该范围内 |
| `spacing.min-wall-thickness` | 整数 | `1 ~ 128`（默认 `8`） | 任意两间房外包盒之间保留的最薄岩壁厚度 |
| `spacing.max-neighbor-distance` | 整数 | `min-wall-thickness ~ 256`（默认 `32`） | 新房间与已有房间之间的三维最近距离上限 |
| `max-attempts` | 整数 | `1 ~ 2048`（默认 `256`） | 放置每间房的最大采样尝试次数 |
| `connection.chance` | 小数 | `0.0 ~ 1.0` | 随机尝试打通走廊的概率。`0` 表示完全不生成随机走廊；即使设为 `1`，也仅在门洞兼容、距离合适且走廊不碰撞时才会连接 |
| `connection.max-corridor-length` | 整数 | `0 ~ 128` | 随机走廊的最大长度（格） |
| `depth-gradient.enabled` | 布尔 | 默认 `false` | 开启后，带 `objective`、`boss`、`ore`、`high_value` 标签的房间更倾向于生成在深处 |
| `cave-shell-hint` | 布尔 | 默认 `false` | 开启后，在洞穴外 2 格岩层内稀疏混入裂纹深板岩砖，给挖掘中的玩家提供临近房间的视觉提示 |

### 地形与多层注意事项

* **内置地下地形预设**：`terrain: subterranean_deepslate` 会用岩石填满 `Y=4 ~ 112` 并在上下两端以基岩封顶。修改洞穴高度范围时，请同步调整 `terrain` 与 `block-interaction.y-bounds`。
* **门洞处理**：未连接的门洞会自动封墙；离散洞穴使用的房间模板也可以不定义任何连接器门洞。
* **多层与拓扑限制**：多层配置（`layout.floors`）中显式声明的竖井与层间门会正常保留，不受 `connection.chance` 影响。离散洞穴不支持 `hub` 枢纽连接、嵌套子地牢（`sub-dungeon`）以及按走廊跳数计算的布局距离约束。

---

## 决定玩家能改哪些方块

通过档案顶层的 `block-interaction` 节控制副本内的挖掘、建造、流体桶、爆炸与掉落物规则：

```yaml
block-interaction:
  mode: SANDBOX
  drop-policy: TEMP_ONLY
  y-bounds:
    min: 4
    max: 112
  allow-tile-entity-place: false
  allow-water-bucket: true
  allow-lava-bucket: false
  allow-explosions: true
  allow-gravity-blocks: true
  break-blacklist: [OBSIDIAN, REINFORCED_DEEPSLATE]
  place-blacklist: [TNT, RESPAWN_ANCHOR, END_CRYSTAL]
```

### 交互模式（`mode`）

| 模式 | 允许范围 | 说明 |
| :--- | :--- | :--- |
| `NONE`（默认） | 禁止自由改块 | 仅保留房间机关交互、矿脉采集与符合条件的宝箱破坏 |
| `TERRAIN_ONLY` | 房间保留体积之外 | 仅允许挖掘/建造洞穴之间的背景岩层，保护房间本体结构 |
| `SANDBOX` | 背景岩层 + 房间内部 | 同时放开房间内部方块；**如果玩家必须挖穿封闭模板的墙壁才能进房，请使用此模式** |

{% hint style="info" %}
**游戏模式自动切换与强制保护**
* 启用 `TERRAIN_ONLY` 或 `SANDBOX` 时，以冒险模式（`ADVENTURE`）入场的玩家会在本局自动切换为生存模式（`SURVIVAL`），离场后恢复原模式。
* 系统方块、受保护兴趣点（POI）、关闭的门、未构建完成的房间及其外围 1 格缓冲区、副本世界边界外以及 `y-bounds` 以外的坐标始终不可修改。`protect-poi` 与 `protect-unready-rooms` 强制为 `true`，不可关闭。
{% endhint %}

### 掉落策略（`drop-policy`）

| 策略 | 行为说明 |
| :--- | :--- |
| `NONE`（默认） | 破坏普通方块不产生掉落物 |
| `WHITELIST` | 仅 `drop-whitelist` 列表中的材质掉落物品 |
| `VANILLA` | 保留原版方块掉落与挖掘经验 |
| `TEMP_ONLY` | 掉落物仅限本局内临时使用，**必须搭配 `isolated` 或 `limited_gear` 背包模式**（防止通过合成将局内材料带出副本） |

> 矿脉与宝箱始终使用各自配置的奖励表，不受 `drop-policy` 影响。

### 其余配置项一览

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `y-bounds.min` / `max` | 整数 | 不限（`-2048 ~ 2047`） | 允许玩家破坏与放置方块的 Y 轴高度闭区间 |
| `break-whitelist` / `break-blacklist` | 材质列表 | 空 | 控制可破坏的方块材质；**白名单非空时优先生效并替代黑名单**（爆炸破坏仍会排除黑名单材质） |
| `place-whitelist` / `place-blacklist` | 材质列表 | 空 | 控制可放置的方块材质；白名单非空时优先生效 |
| `drop-whitelist` | 材质列表 | 空 | `drop-policy: WHITELIST` 时允许掉落的方块材质列表 |
| `allow-tile-entity-place` | 布尔 | `false` | 是否允许放置带方块实体的方块（箱子、熔炉、告示牌等） |
| `allow-buckets` | 布尔 | `false` | 同时设置水桶与岩浆桶的默认开关 |
| `allow-water-bucket` / `allow-lava-bucket` | 布尔 | 继承 `allow-buckets` | 分别控制水桶与岩浆桶使用权限 |
| `allow-explosions` | 布尔 | `false` | 是否允许爆炸破坏地形方块（受黑名单与保护区限制） |
| `allow-gravity-blocks` | 布尔 | `true` | 是否允许沙子、砂砾等重力方块正常下落 |

---

## 调整加载、战斗和导航

离散洞穴通常体积大且缺少固定路线，可以配合分帧按需构建、开放战斗模式以及洞穴导航工具提升流畅度与探索体验：

```yaml
layout:
  build-strategy:
    mode: PROXIMITY_ON_DEMAND
    trigger-radius: 36

combat:
  lock-mode: OPEN_SWARM

navigation:
  minimap-undiscovered: SIGNAL
  show-height-indicator: true
  compass-hud: true
  sonar:
    trigger: SNEAK_SWAP
    cooldown-seconds: 10
```

### 1. 分帧构建策略（`layout.build-strategy`）

两种策略都严格遵循 `config.yml` 中的 `instances.block-writes-per-tick` 预算分帧写入：

* **`PREBUILD_ALL`**（离散洞穴默认值）：全部房间构建完成后才传送玩家入场，进入后无动态加载延迟。
* **`PROXIMITY_ON_DEMAND`**：开局先构建起点房及直接相连的房间，大幅缩短入场等待时间；探索过程中按 `trigger-radius`（`4 ~ 192`，默认 `36` 格）检测玩家与待建房间的三维距离，靠近时自动优先构建。

### 2. 战斗锁闭模式（`combat.lock-mode`）

* **`CORRIDOR_BARRIER`**（默认）：仅在存在走廊连接的房间使用配置的通道屏障。
* **`OPEN_SWARM`**：不封锁房间边界，允许玩家边打边退入自己挖出的隧道作战。
* **`BOUNDARY_LOCK`**：遭遇战期间限制玩家离开房间边界或向边界外挖掘。

### 3. 洞穴导航与声呐（`navigation`）

| 字段 | 可选值 / 范围 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `minimap-undiscovered` | `DEFAULT` / `HIDDEN` / `SIGNAL` / `OUTLINE` | `DEFAULT` | 控制小地图上未探索洞穴的显示：`HIDDEN` 完全隐藏、`SIGNAL` 显示中心信号点、`OUTLINE` 显示大致轮廓 |
| `show-height-indicator` | 布尔 | `false` | 在小地图上标记目标洞穴位于玩家上方还是下方 |
| `compass-hud` | 布尔 | `false` | 在 HUD 中显示目标方向、水平距离与高度差 |
| `sonar.trigger` | `NONE` / `SNEAK_SWAP` | `NONE` | 设为 `SNEAK_SWAP` 时，玩家**潜行 + 按交换主副手键（默认 `F`）**可向最近的未探索洞穴发射探测脉冲 |
| `sonar.cooldown-seconds` | 整数（`1 ~ 3600`） | `10` | 声呐脉冲的冷却秒数 |
