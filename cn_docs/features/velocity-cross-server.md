# 🌐Velocity 跨服副本部署

在大型服务器架构中，可以通过 Velocity 代理将入口大厅与多个副本服务器连接起来。

Velocity 负责队伍路由：玩家在入口服创建队伍并执行 `/dungeon start`，有空闲容量且**内容摘要（版本）与背包编码一致**的副本服会接收预约。整队到齐且背包同步提供者（`network.sync-provider`，当前内置支持 `husksync`，并预留扩展接口以兼容其他背包同步插件）完成登录同步后，副本服按正常流程开局；副本结束后，副本服先等待背包同步插件确认写入持久化存储，再通知 Velocity 将玩家送回入口服。单服部署继续使用默认的 `standalone` 模式即可。

## 同一主机部署示例

1. **安装插件**
   将 `UltimateDungeon-*.jar` 放入入口服和所有 Paper 副本服的 `plugins/` 目录，将 `UltimateDungeon-Velocity-*.jar` 放入 Velocity 代理端的 `plugins/` 目录。

2. **配置 Velocity 路由与转发**
   在 Velocity 的 `velocity.toml` 中注册 `lobby`（入口服）和 `dungeon-1`（副本服），将 `lobby` 设为默认入口。按 Velocity 的 **modern forwarding** 配置 Paper，后端游戏端口仅接受来自代理的连接。

3. **配置节点通信令牌**
   在 Velocity、入口服及所有副本服的进程环境变量中设置相同的 `ULTIMATEDUNGEON_NODE_TOKEN`（值为 32 至 128 位随机 URL 安全字符）。

4. **统一内容包与共享事务目录**
   入口服与所有副本服需配置**完全相同**的 UltimateDungeon 内容包（`pack/` 与 `general_configs/`）以及相同的 `debuild-item-method` 背包编码。同时配置一个已创建且可写的绝对共享目录用于保存背包事务（`shared-inventory-directory`）。入口服保存的选物方案也写入该目录的 `loadouts/`；副本服在背包同步插件完成登录同步后，重新按档案校验所选槽位。若此前已上线运行过单服版本，请先停止写入、处理完旧的待结事务，再将已有的背包奖励、完成记录和 `loadouts/`（如有）迁移到该目录。使用门票或金币时，相关经济插件的数据也应在各后端间共享。若配置了 FlipCard / SpinToWin 奖励界面，请在**入口服**安装对应插件（副本服通过共享背包目录记录奖励）；若使用了 `room_archeology`，请在**副本服**安装支持 `ArcheologyExcavateEvent` 的 CustomArcheology 构建及 PacketEvents。

5. **配置跨服背包同步插件（`network.sync-provider`）**
   各 Paper 后端需安装同一个跨服背包同步插件并共享后端存储，将 `config.yml` 中的 `network.sync-provider` 设为对应的提供者 ID（当前内置提供者为 `husksync`，其他同步插件可通过开发者接口注册接入）。副本服的等待区应禁止掉落、拾取和其他修改背包的玩法。
   * **若使用内置 `husksync`（HuskSync 4.2+）**：各节点连接同一同步集群、数据库与 Redis，配置唯一服务器名，启用背包同步与默认 `LOCKSTEP` 锁步模式，并禁用世界存档、死亡快照及跨服位置/游戏模式同步。

## 配置文件示例

入口服 `plugins/UltimateDungeon/config.yml` 中加入：

```yaml
network:
  mode: entry
  sync-provider: husksync
  proxy-url: 'http://127.0.0.1:8763'
  shared-inventory-directory: '/srv/minecraft/dungeon-inventories'
  node-status:
    id: lobby
```

副本服 `plugins/UltimateDungeon/config.yml` 中加入：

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

Velocity 的 `plugins/ultimatedungeon/network.properties`：

```properties
entry-server=lobby
control-port=8763
worker.dungeon-1=http://127.0.0.1:8764
```

## 扩展与容灾说明

* 每个新增副本服需使用自己的服务器名和控制端口，并在 `network.properties` 中增加对应的 `worker.<服务器名>`。
* 跨主机部署时，控制接口本身仅监听回环地址；请通过可信的 HTTPS 反向代理连接各节点并限制访问来源，背包事务目录需使用支持原子重命名的共享文件系统。
* 预约等待整队到齐的时限为 **2 分钟**。运行期间离线的队员重新登录时，Velocity 会将其送回原副本服优先恢复背包。
* 代理端及副本服的 `data/allocations/` 目录应持久化：代理重启后按日志恢复路由；副本服重启后通过现有背包事务恢复玩家，已丢失的副本实例自动结束。
* 管理员可在各节点执行 `/dungeon node` 查看当前节点状态 JSON。
* 启用 `instances.chat` 时，大厅队伍频道仅在入口服本地运行，副本频道仅在托管该局的副本服本地运行，无需代理转发。详见[副本与队伍聊天](party-and-extraction.md#副本与队伍聊天)。
