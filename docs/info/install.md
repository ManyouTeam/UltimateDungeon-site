# ⚙️ Installation

## Standalone server

* Put `UltimateDungeon-*.jar` in the server's `plugins` directory.
* Stop the server and start it again. <mark style="color:red;">The plugin must load on server startup. Do not hot-load it through another plugin.</mark>
* When upgrading, remove the previous plugin JAR.
* On a fresh install, the first startup extracts both bundled packs: Mossdeep (`pack/mossdeep/`) and Greyward (`pack/greyward/`). The first upgrade to a version that includes Greyward installs it if it is missing. No separate ZIP installation is required. Use `/dungeon start` for Mossdeep or `/dungeon start greyward` for Greyward.
* If you downgrade to an **older Minecraft version**, delete the `items` directory under the plugin configuration directory to prevent item deserialization errors.
* The defaults show how the configuration fits together. Adapt them or create a content pack of your own.

## Cross-server deployment with Velocity

To route runs to separate Paper worker servers, also place `UltimateDungeon-Velocity-*.jar` in the Velocity proxy's `plugins/` directory. Follow [Cross-server dungeons with Velocity](../features/velocity-cross-server.md) to configure the nodes and inventory synchronization.
