# ✅运行要求

## Java 版本

* **Java 25**：插件使用 **Java 25**（`JavaLanguageVersion.of(25)`）编译与构建，请在服务端及代理端使用 **Java 25** 运行环境。

## 服务器核心

| 核心 | 能否运行 | 是否提供官方支持 |
| --- | --- | --- |
| Paper / Purpur | <p>✅<br>完整支持 Paper 组件模式（`COMPONENT`）、异步区块与推荐性能优化。</p> | ✅ |
| Spigot | <p>✅<br>可运行，部分 Paper 专属特性（如 `debuild-item-method: COMPONENT`）不可用。</p> | ✅ |
| Velocity（跨服代理） | <p>✅<br>通过 `proxy-velocity` 模块（`UltimateDungeon-Velocity-*.jar`）支持跨服副本路由。</p> | ✅ |
| 其他核心 | ❌ | ❌ |

## 服务器版本

* `api-version`：`26.3`（面向现代 Paper / Spigot 版本）。
* 如果在特定版本上遇到问题，请在 QQ 交流群 **1137231902** 反馈。

## 使用自定义货币或跨服同步时的额外要求

* **UltimateDungeon** 本身不提供经济系统或跨服背包数据库。
  * 如需使用金币或自定义货币作为入场费用或奖励，请安装 **Vault**（及支持 Vault 的经济插件）或其他受支持的经济插件。
  * 如需部署 Velocity 跨服副本集群，副本服与入口服需配置跨服背包同步插件（当前内置支持 **HuskSync 4.2+**，亦可通过同步扩展接口接入其他方案）与共享背包事务目录，详见[Velocity 跨服副本部署](../features/velocity-cross-server.md)。
