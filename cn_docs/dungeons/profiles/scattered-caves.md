# ⛏️离散洞穴与自由挖掘

用 `layout.topology: scattered_cave` 把房间散布在岩层里。再按需要开启 `block-interaction`，让玩家自己挖通道。两项功能可以独立使用，传统布局也可以开启自由挖掘。

[深岩远征配置](../../../docs/examples/profiles/deep_rock_expedition.yml)复用 Greyward 内容包的房间、目标和战利品。将 YAML 放入 `plugins/UltimateDungeon/general_configs/profiles/`，重载后用 `/dungeon template layout deep_rock_expedition 42` 预览，或用 `/dungeon start deep_rock_expedition` 开局。

## 把房间散布在岩层中

- `layout.scattered.bounds` 设置水平半径和包含端点的 `min-y`、`max-y`。起点房间放在 `(0, layout.start-y, 0)`，整个房间必须放得进范围内。
- `spacing.min-wall-thickness` 默认 8 格，限定房间外包盒之间的最薄岩壁。`spacing.max-neighbor-distance` 默认 32 格，限定新房间与已放房间的三维最近距离。`max-attempts` 默认每间房尝试 256 次。
- `connection.chance: 0` 时不生成随机走廊；设为 `1` 也只连接门洞兼容、距离合适且走廊不碰撞的房间。`connection.max-corridor-length` 限定走廊长度。没用到的门洞会封墙，模板也可以不定义门洞。
- `depth-gradient.enabled: true` 让带 `objective`、`boss`、`ore`、`high_value` 标签的房间倾向于出现在深处。`cave-shell-hint: true` 会在洞穴外两格岩层内稀疏混入裂纹深板岩砖。
- 多层使用 `layout.floors` 中显式设置的竖井和层间门，不受随机连廊概率控制。离散洞穴不使用枢纽连接、嵌套地牢或按走廊跳数计算的布局限制。

内置 `subterranean_deepslate` 预设用岩石填满 Y=4–112，上下由基岩封住。调整洞穴高度时，请同时调整地形和挖掘上下限。

## 决定玩家能改哪些方块

`NONE` 保留房间机关、矿脉采集和符合条件的宝箱破坏。`TERRAIN_ONLY` 额外放开房间保留体积之外的区域，`SANDBOX` 同时放开房间内部。系统方块、受保护兴趣点、关闭的门、未建房间及其一格缓冲区始终受保护。副本边界与 `y-bounds` 限制可修改的坐标。`protect-poi` 和 `protect-unready-rooms` 不能关闭。

如果玩家必须挖穿封闭模板自身的墙才能进房，请使用 `SANDBOX`。

启用 `TERRAIN_ONLY` 或 `SANDBOX` 后，以冒险模式入场的玩家将在副本内切换为生存模式，离开时恢复原模式。

玩家操作中，非空白名单优先于对应黑名单；爆炸仍会排除破坏黑名单里的材质。用 `allow-tile-entity-place`、`allow-water-bucket`、`allow-lava-bucket`、`allow-explosions` 分别开放方块实体、水桶、岩浆桶和爆炸地形破坏。`allow-buckets` 可以同时设置两种流体桶的默认值。重力方块默认允许下落。

`drop-policy: NONE` 不掉落普通方块物品；`WHITELIST` 仅放行 `drop-whitelist` 中的方块；`VANILLA` 保留原版掉落和挖掘经验。`TEMP_ONLY` 的掉落供局内使用，需要 `isolated` 或 `limited_gear` 背包模式，以免经合成带出副本。矿脉、宝箱继续使用各自的奖励配置。

## 调整加载、战斗和导航

- `layout.build-strategy.mode: PREBUILD_ALL` 是离散洞穴的默认值，所有房间完成后才进场。`PROXIMITY_ON_DEMAND` 先建起点及直接相连的房间；之后按 `trigger-radius`（默认 36 格）检查玩家与待建房间的三维距离。两种策略都按现有预算分帧写入。
- `combat.lock-mode: OPEN_SWARM` 允许玩家退入隧道作战。`BOUNDARY_LOCK` 在遭遇战期间限制玩家离开或向房间边界外挖掘。`CORRIDOR_BARRIER` 只在有连接的房间使用配置的通道屏障。
- `navigation.minimap-undiscovered` 支持 `HIDDEN`（隐藏）、`SIGNAL`（中心信号）、`OUTLINE`（大致轮廓）。`show-height-indicator` 标记洞穴在上方还是下方，`compass-hud` 显示目标的方向、水平距离和高度差。
- `navigation.sonar.trigger: SNEAK_SWAP` 让玩家在潜行并按交换主副手键时，向最近的未探索洞穴发出脉冲。`cooldown-seconds` 默认 10 秒。
