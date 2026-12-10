# 📦内容包与目录结构

UltimateDungeon 通过**内容包**（`pack/`）与**散配置**（`general_configs/`）双来源组织所有地牢资产。启动或重载时，两处来源会按来源 ID 字典序合并到同一份不可变内容快照（`ContentSnapshot`）中——因此**同类资产的 ID 在全局范围内必须唯一，不允许互相覆盖**。

---

## 内容包 vs 散配置

| 来源目录 | 是否需要 `pack.yml` | 支持 3D 模型（`models/`） | 适用场景 |
| :--- | :--- | :--- | :--- |
| `plugins/UltimateDungeon/pack/<包名>/` | **是** | **是** | 完整地牢主题包，支持解压文件夹或 `.zip` 压缩包分发，内置 `mossdeep` 与 `greyward` 即位于此目录 |
| `plugins/UltimateDungeon/general_configs/` | **否** | 否 | 服主快速追加独立档案、战利品、词缀、怪物或 Power 的散装目录，子目录结构与内容包一致 |

{% hint style="danger" %}
**`general_configs/` 不能覆盖内容包中的同 ID 资源！**
插件合并所有已启用来源时，若在任意两个文件（无论是跨包、同包内，还是 `general_configs/` 与 `pack/` 之间）发现相同的同类资源 ID，都会直接抛出 `Duplicate ID <id>, also defined in <previous>` 并中止加载。
* 如需修改内置内容包中的配置，请直接编辑对应包内文件；
* 或将该包的 `pack.yml` 设为 `enabled: false` 后新建自定义包；
* 如只需在 `general_configs/` 追加内容，请使用**全新的唯一 ID**。
{% endhint %}

---

## `pack.yml` 清单规范

放置在 `plugins/UltimateDungeon/pack/` 下的每个子目录或 `.zip` 压缩包，其**包根目录**必须直接包含 `pack.yml`（打包 `.zip` 时请勿在压缩包内多套一层外层文件夹）：

```yaml
id: mossdeep
version: '1.0.0'
schema: 1
enabled: true
```

内置的 Mossdeep（苔井矿谷）和 Greyward（灰垣旧城）均为 `1.0.0`。

| 字段 | 类型 | 必填 | 默认值与范围 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 匹配 `[a-z0-9_-]{1,64}` | 内容包唯一标识。**禁止包含冒号 `:`**，**禁止使用保留名 `general_configs`**，且不可与其他已启用的内容包重复 |
| `version` | 字符串 | 是 | 非空字符串 | 内容包版本号，参与跨服内容摘要（`revision`）计算。**必须用引号括起**（如 `'1.0.0'`）；若写成无引号的 `1.0`，YAML 会解析为浮点数并导致加载报错 |
| `schema` | 整数 | 是 | 固定 `1` | 清单结构版本，填其他值或非整数均会报错 |
| `enabled` | 布尔 | 否 | `true` | 设为 `false` 时跳过加载整个内容包，无需移动或删除文件；其 `id` 仍会被识别为“已安装” |

### `pack/` 目录扫描规则

* **隐藏条目忽略**：`pack/` 下名称以 `.` 开头的文件或目录（如 `.DS_Store`、`.git`）会被自动跳过。
* **非包文件忽略**：既不是目录、也不是 `.zip` 常规文件的散落文件（如 `README.txt`）会被直接跳过。
* **不跟随符号链接**：所有目录与文件扫描均使用 `NOFOLLOW_LINKS`，不会穿透软链接。
* **ZIP 校验**：`.zip` 文件损坏或根目录缺少 `pack.yml` 时，内容加载将整体报错。

---

## 默认内容包释放、重置与跨服摘要

### 1. 内置内容包与默认文件释放

插件在启动初始化时会执行以下释放逻辑：

* **首次全新安装**：仅当 `pack/` 与 `general_configs/` **均不存在**时，插件通过临时目录原子释放完整的内置 `pack/mossdeep/` 与 `pack/greyward/`。
* **老服升级补齐 `greyward`**：插件通过 `data/.bundled-greyward` 标记文件追踪是否已执行过灰垣旧城补齐。若该标记不存在且当前尚未安装 `id: greyward` 的内容包（无论是目录、`.zip`，还是处于 `enabled: false` 状态，均视为已安装），则自动释放 `pack/greyward/`（若 `pack/greyward` 目录已被其他包占用则会报错提醒），随后创建 `data/.bundled-greyward`。
* **带入配置菜单（`loadout-menu.yml`）**：独立于内容包检测——只要插件根目录不存在 `loadout-menu.yml`，每次启动都会自动释放默认文件（用于 `/dungeon loadout` 限额带入界面）。

{% hint style="tip" %}
**如何重置默认内容包？**
* **仅重新释放灰垣旧城（`greyward`）**：关服后删除 `pack/greyward/`（或同名 `.zip`）以及 `data/.bundled-greyward` 标记文件，重启即可重新释放。
* **完整重置全部内置包**：关服后删除 `pack/`、`general_configs/` 与 `data/.bundled-greyward`（注意先备份你自己的自定义配置），重启即可重新释放 `mossdeep` 与 `greyward`。
{% endhint %}

### 2. 内容摘要（SHA-256 Revision）与跨服一致性

* **统一摘要计算**：插件按固定字典序对所有启用内容包的 `id`、`version`、`block-geometry.json`、3D 模型预设与资产、所有 15 类内容文件的相对路径与原始字节、房间外部资产（`.nbt` / `.dparts.json` / `.jigsaw.json`）哈希，以及兜底加载的内置怪物品质表计算统一的 SHA-256 `revision`。同一份内容包无论以解压目录还是 `.zip` 形式存放，计算出的 `revision` 完全一致。
* **跨服一致性**：在 [Velocity 跨服副本部署](../../features/velocity-cross-server.md) 下，入口服与所有 Worker 副本服必须部署完全一致的 `pack/` 与 `general_configs/`；预约开本时代理端会自动比对 `revision`，仅将队伍分配给内容摘要一致的节点。
* **从源码导出归档包**：开发者可通过 `./gradlew mossdeepPack` 和 `./gradlew greywardPack` 分别打包两套内置包；普通服主直接安装插件 JAR 即可，无需额外安装这些 ZIP。

---

## 本组导航

* [📂目录结构与热重载](directory-and-loading.md)：完整目录树、全部 15 类资产目录规范、字典序加载顺序、重复 ID 禁止机制与原子热重载。
* [🚀快速上手与默认包架构蓝图](quickstart-and-blueprints.md)：5 文件最小可运行内容包教程，以及 Mossdeep（地下多层矿洞）与 Greyward（地面城镇 + B1 下水道）双默认包架构拆解与配置路线图。
* 如需从原版数据包或第三方结构导入建筑，请前往[原版结构导入与 Jigsaw 拼图池](../rooms/structure-import-and-jigsaw.md)。
