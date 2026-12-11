# 🌐 Cross-server dungeons with Velocity

Use Velocity to connect an entry lobby to multiple dungeon workers.

Players form a party on the entry server and run `/dungeon start`. A worker accepts the reservation if it has capacity and its **content revision and inventory codec match**. After the full party arrives and the configured inventory sync provider (`network.sync-provider`, built-in `husksync` or any custom provider registered through the sync hook API) finishes login synchronization, the worker starts the run. On exit it waits for the sync provider to confirm the inventory save before asking Velocity to send the players back. A single server can keep the default `standalone` mode.

## Single-host example

1. **Install the plugins.** Place `UltimateDungeon-*.jar` in the `plugins/` directory on the entry server and all Paper workers. Place `UltimateDungeon-Velocity-*.jar` in the Velocity proxy's `plugins/` directory.
2. **Configure routing and forwarding.** Register `lobby` (entry server) and `dungeon-1` (worker) in `velocity.toml`, with `lobby` as the default entry. Set up Velocity **modern forwarding** on Paper. The backend game ports should accept connections only from the proxy.
3. **Configure the node token.** Set the same `ULTIMATEDUNGEON_NODE_TOKEN` in the environment of the proxy, entry server, and workers. Use 32 to 128 random URL-safe characters.
4. **Share content and inventory transactions.** Keep `pack/`, `general_configs/`, and `debuild-item-method` identical across all backends. Point `shared-inventory-directory` at an existing, writable absolute shared directory. The entry server saves loadouts to `loadouts/` there, and workers revalidate selected slots after the sync provider finishes synchronizing. If migrating from standalone, stop writes and finish outstanding transactions first. Move existing inventory reward data, completion records, and `loadouts/` if present. When entry uses tickets or money, share the relevant economy data as well. If you use FlipCard or SpinToWin reward menus, install those providers on the entry server (workers save earned menus through the shared inventory directory); if you use `room_archeology`, install CustomArcheology (with `ArcheologyExcavateEvent`) and PacketEvents on the workers.
5. **Configure cross-server inventory synchronization (`network.sync-provider`).** Install a shared inventory sync plugin across all Paper backends and set `network.sync-provider` in `config.yml` to its provider ID (`husksync` is built in; other providers can be registered via the sync hook API). In worker holding areas, forbid dropping, picking up, or otherwise changing inventory.
   * **Using built-in `husksync` (HuskSync 4.2+):** Connect the backends to the same synchronization cluster, database, and Redis, with a unique server name per node and the default `LOCKSTEP` mode. Enable inventory synchronization, and disable world saves, death snapshots, and cross-server location and game mode synchronization.

## Configuration examples

Entry server `plugins/UltimateDungeon/config.yml`:

```yaml
network:
  mode: entry
  sync-provider: husksync
  proxy-url: 'http://127.0.0.1:8763'
  shared-inventory-directory: '/srv/minecraft/dungeon-inventories'
  node-status:
    id: lobby
```

Worker `plugins/UltimateDungeon/config.yml`:

```yaml
network:
  mode: worker
  sync-provider: husksync
  proxy-url: 'http://127.0.0.1:8763'
  shared-inventory-directory: '/srv/minecraft/dungeon-inventories'
  node-status:
    enabled: true
    id: dungeon-1
    port: 8764
```

Velocity `plugins/ultimatedungeon/network.properties`:

```properties
entry-server=lobby
control-port=8763
worker.dungeon-1=http://127.0.0.1:8764
```

## Scaling and recovery

* Give each new worker its own server name and control port, and add `worker.<server-name>` to `network.properties`.
* The control interface listens on loopback only. For multi-host deployments, connect nodes through a trusted HTTPS reverse proxy with restricted access. Use an atomic-rename-capable shared filesystem for inventory transactions.
* A reservation waits **2 minutes** for the whole party. If a member disconnects during a run, Velocity sends them back to the original worker first to restore inventory.
* Persist `data/allocations/` on the proxy and workers. The proxy can recover routing from its journal. Workers restore players from existing inventory transactions and automatically end runs whose instances have been lost.
* Use `/dungeon node` on a node to inspect its status as JSON.
* When `instances.chat` is enabled, lobby party chat stays local on the entry server and run chat stays local on the worker hosting that run—no proxy chat forwarding is required. See [Dungeon and party chat](party-and-extraction.md#dungeon-and-party-chat).
