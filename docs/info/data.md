# 📊 Data storage

UltimateDungeon combines atomic file writes (temporary file + `fsync` + `ATOMIC_MOVE`) with an asynchronous SQLite database to protect important state against inventory loss, item duplication, and inconsistent state during crashes or server transfers.

## Files and directories

Paths are relative to `plugins/UltimateDungeon/`. All runtime state goes under `data/`. The current version does not read, migrate, or delete legacy runtime data in the root. Saved items, previews, ItemFormat exports, and minimap resource packs still live in the [plugin root](configuration-files.md).

| Path | Format | Contents |
| --- | --- | --- |
| `data/inventories/<UUID>.yml` | YAML (`schema: 1`) | Original inventory snapshots, pending restores, unclaimed overflow rewards, queued reward menus (`reward-uis` / `reward-uis-opening`), and completion records |
| `data/inventories/loadouts/` | YAML | Player-saved limited-gear loadouts |
| `data/run-completions/<RunUUID>.yml` | YAML (`schema: 1`) | Completed profile ID, item codec ID, and rewards awaiting settlement for each party member |
| `data/run-fees/<FeeUUID>.yml` | YAML (`schema: 1`) | Entry fee transactions, including payer, fee type, amount, and refund status |
| `data/admin-audit.db` | SQLite | Audit records for `/dungeon admin` operations |
| `data/instances/` | Instance manifests | Temporary world locations for safe cleanup. The server still stores worlds in its world directory. |
| `data/allocations/` | Allocation journals | Cross-server allocation transactions on workers. Velocity also uses `data/allocations/` in its own plugin directory. |
| `data/.bundled-greyward` | Marker file | Records that the plugin handled the initial installation of bundled Greyward |

{% hint style="info" %}
Item records in `data/inventories/` and `data/run-completions/` validate their encoding with `inventoryCodecId`. In a cross-server deployment, the entry server and all workers must use the same `debuild-item-method` and compatible server version generation.
{% endhint %}

## Shared storage for cross-server deployments

* Set `network.shared-inventory-directory` on the entry server and every worker to the same existing, writable absolute path on shared storage that supports atomic renames. Player `<UUID>.yml` records and `loadouts/` go directly in that directory instead of local `data/inventories/`.
* Persist `data/allocations/` on the Velocity proxy and each worker so routing and original inventories can be recovered from transaction journals after a restart.
* See [Cross-server dungeons with Velocity](../features/velocity-cross-server.md) for the full setup.
