# 🚀性能

UltimateDungeon 针对多副本并发和大型程序化地牢构建做了大量异步与分帧优化。合理配置以下选项，可以显著降低对服务器主线程（TPS）的影响。

## 分帧方块写入预算

程序化地牢在生成和清理时需要放置或清除大量方块。在 `config.yml` 中调整 `instances.block-writes-per-tick`：

```yaml
instances:
  maximum-active: 2
  block-writes-per-tick: 1500
```

* `block-writes-per-tick` 控制每 tick 最多写入多少个方块（默认 `1500`）。如果服务器 CPU 较弱或同时开本人数较多，可以适当调小此值（例如 `800` ~ `1000`）以平滑帧时间。
* `maximum-active` 控制单台服务器同时运行的最大地牢实例数。对于高负载服，建议配合[Velocity 跨服副本部署](../features/velocity-cross-server.md)将副本分流到多个后端 Worker 节点。

## 后台补全分层地牢

在 `profiles/*.yml` 的 `layout.descent` 中配置：

```yaml
layout:
  descent:
    initial-rooms-per-floor: 4
    complete-in-background: true
```

开启后，开局时仅优先放置设为预建的各层前 `initial-rooms-per-floor` 间普通房间以便玩家快速入场，其余房间在后台按写入预算逐步拼接，大幅缩短开局等待时间。

## 虚空区块生成器

档案不配置 `terrain` 时，地牢实例使用虚空背景，不生成原版地形、群系装饰或矿洞。配置 `vanilla` 或 `external` 时，区块生成开销由原版或外部地形插件决定。

## 第三方物品生成的开销

使用 **MMOItems** / **MythicMobs** 等插件动态生成物品通常比原版物品消耗更多资源。如果战利品表或起始装备中的物品是静态的（不包含动态随机属性），可以使用[保存物品](../features/saved-item-item-manager.md)功能预先保存后再引用。
