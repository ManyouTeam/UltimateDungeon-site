# 📦 Content packs and directory structure

Put complete dungeons in `pack/` and standalone assets in `general_configs/`. Both sources load into one immutable `ContentSnapshot` in lexical source ID order. IDs must be globally unique within each asset type; no source can override another by reusing an ID.

| Directory | Requires `pack.yml` | Supports `models/` | Use |
| --- | --- | --- | --- |
| `plugins/UltimateDungeon/pack/<pack>/` | Yes | Yes | Full themed packs as directories or ZIPs, including `mossdeep` and `greyward` |
| `plugins/UltimateDungeon/general_configs/` | No | No | Standalone profiles, loot, affixes, mobs, or Powers with the same subdirectory structure |

{% hint style="danger" %}
A duplicate ID in any two enabled sources, including the same pack, aborts loading with `Duplicate ID <id>, also defined in <previous>`. Edit a bundled definition directly or disable its pack with `enabled: false` before installing a custom replacement. For new standalone definitions, choose unused IDs.
{% endhint %}

## Pack manifest (`pack.yml`)

Each pack directory or ZIP must contain `pack.yml` at its root. Do not add a wrapper directory inside a ZIP.

```yaml
id: mossdeep
version: '1.0.0'
schema: 1
enabled: true
```

Bundled Mossdeep and Greyward are both version `1.0.0`.

| Field | Type | Required | Values |
| --- | --- | --- | --- |
| `id` | String | Yes | Unique among enabled packs; `[a-z0-9_-]{1,64}`. Colons and `general_configs` are forbidden. |
| `version` | String | Yes | Nonempty; included in the cross-server `revision`. Quote it, e.g. `'1.0.0'`. Unquoted `1.0` parses as a number and fails. |
| `schema` | Integer | Yes | Exactly `1`. |
| `enabled` | Boolean | No | Defaults to `true`. `false` skips the whole pack but still recognizes it as installed. |

The loader skips hidden entries such as `.DS_Store` and `.git`, and files that are not regular ZIPs. It uses `NOFOLLOW_LINKS` and does not follow symbolic links. A damaged ZIP or one missing its root manifest aborts loading.

## Bundled pack installation and reset

* On a fresh installation, the plugin atomically extracts both packs through a temporary directory only when neither `pack/` nor `general_configs/` exists.
* On an upgrade, if `data/.bundled-greyward` is absent and no directory or ZIP has `id: greyward` (including disabled packs), it extracts `pack/greyward/`. If that directory is already occupied by another pack, it reports the conflict. The marker records that the check ran.
* `loadout-menu.yml` is independent of pack installation. Startup restores the default if it is missing from the plugin root.

To reset Greyward only, stop the server and remove its pack directory or ZIP and `data/.bundled-greyward`, then restart. To reset both packs, stop the server, **back up custom definitions**, remove `pack/`, `general_configs/`, and the marker, then restart.

## Cross-server content revision

The SHA-256 `revision` covers enabled pack IDs and versions, `block-geometry.json`, model presets and assets, relative paths and original bytes of all 15 asset types, external room assets (`.nbt`, `.dparts.json`, `.jigsaw.json`), and the bundled fallback mob qualities. Directory and ZIP installations of identical pack contents produce the same revision. In [Velocity deployments](../../features/velocity-cross-server.md), the proxy reserves runs only on workers with the same revision as the entry server. Keep `pack/` and `general_configs/` in sync.

Pack authors can export the built-in content with `./gradlew mossdeepPack` and `./gradlew greywardPack`. Server operators only need the plugin JAR; no separate ZIP installation is required.

## Further reading

* [Directory structure and hot reload](directory-and-loading.md): All 15 asset categories, load order, duplicate IDs, and atomic reload.
* [Quick start and bundled pack blueprints](quickstart-and-blueprints.md): A five-file dungeon, the multi-floor Mossdeep mines, and Greyward's town and B1 sewers.
* [Structure imports and Jigsaw](../rooms/structure-import-and-jigsaw.md): Import vanilla data pack or third-party structures.
