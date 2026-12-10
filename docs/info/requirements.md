# ✅ Requirements

## Java

UltimateDungeon is built with **Java 25** (`JavaLanguageVersion.of(25)`). Use Java 25 on both servers and proxies.

## Server software

| Platform | Runs the plugin | Official support |
| --- | --- | --- |
| Paper / Purpur | Yes. Full Paper component mode (`COMPONENT`), asynchronous chunks, and the recommended performance optimizations. | Yes |
| Spigot | Yes, except for Paper-only features such as `debuild-item-method: COMPONENT`. | Yes |
| Velocity (cross-server proxy) | Yes. The `proxy-velocity` module (`UltimateDungeon-Velocity-*.jar`) routes dungeon runs across servers. | Yes |
| Other platforms | No | No |

## Minecraft server version

* The plugin declares `api-version: 26.3` and targets modern Paper and Spigot.
* Report problems with specific versions on [Discord](https://discord.gg/rzajeybhbw).

## Economy and cross-server requirements

UltimateDungeon does not provide its own economy or cross-server inventory database.

* For entry fees or rewards in currency, install **Vault** and a Vault-compatible economy plugin, or another supported economy plugin.
* For a Velocity dungeon cluster, configure a cross-server inventory sync plugin (built-in support for **HuskSync 4.2+**, or another provider registered via the sync hook API) and a shared inventory transaction directory on entry and worker servers. See [Cross-server dungeons with Velocity](../features/velocity-cross-server.md).
