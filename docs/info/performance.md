# 🚀 Performance

UltimateDungeon spreads large procedural builds across ticks and moves suitable work off the main thread. Start with the block-write budget and the number of simultaneous runs.

## Block writes per tick

Generating and clearing a dungeon can change many blocks. Set `instances.block-writes-per-tick` in `config.yml`:

```yaml
instances:
  maximum-active: 2
  block-writes-per-tick: 1500
```

* `block-writes-per-tick` caps block writes per tick (default `1500`). On a slower CPU or during busy periods, try a lower value such as `800` to `1000` to stabilize tick times.
* `maximum-active` limits simultaneous instances on one server. For a busy deployment, [use Velocity to distribute dungeons](../features/velocity-cross-server.md) across multiple worker nodes.

## Finish multi-floor dungeons in the background

In `profiles/*.yml`, configure `layout.descent`:

```yaml
layout:
  descent:
    initial-rooms-per-floor: 4
    complete-in-background: true
```

At startup, build only the first `initial-rooms-per-floor` ordinary rooms on each floor marked for prebuilding so players can enter sooner. The rest are added in the background within the block-write budget.

## Void chunk generation

Without a `terrain` setting, the instance has a void background. It generates no vanilla terrain, biome decoration, or caves. With `vanilla` or `external` terrain, chunk generation costs depend on Minecraft or the external terrain plugin.

## Third-party item generation

Dynamically creating items through plugins such as **MMOItems** and **MythicMobs** is usually more expensive than creating vanilla items. If loot or starter equipment has no randomized properties, [save it ahead of time](../features/saved-item-item-manager.md) and reference the saved item.
