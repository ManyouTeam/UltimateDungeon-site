# 🛠️创作工作流、预览命令与 MCP 工具

本页整理了从“选择建模方式”到“游戏内热校验、单房实战联调与 AI 辅助（MCP）编辑”的完整房间开发闭环。

---

## 1. 如何选择房间创作方式？

UltimateDungeon 支持三种互不冲突的房间构建路线，按房间复杂度选择最省力的方式即可：

| 创作方式 | 适用场景 | 优点 | 注意事项 |
| :--- | :--- | :--- | :--- |
| **手写 JSON 图元（`primitives`）** | 中小型规整房间、测试房、起点房、带多套 `variationGroups` / `partSockets` 的模块化房间 | 体积极小、diff 清晰、天然支持 `@slot` 换肤与 MCP 增量修补 | 复杂曲线、雕像、斜顶建筑手写坐标较繁琐 |
| **游戏内建造并导出 `.nbt` / `.schem`** | 精细室内装饰、复杂立面、自然洞穴、复用现成建筑或 Jigsaw 数据包 | 所见即所得；配合 `materialMap`、`poiRules`、`markerBindings` 一键接管换肤与玩法点 | 需确保非空气方块落在 `reservedVolumes` 内，新版原版方块需在 `block-geometry.json` 补录 |
| **脚本生成（如内置包 `greyward` / `mossdeep`）** | 批量构建几十个风格统一的城邦街区、多层洞穴、程序化变体房间 | 复用坐标/门洞/灯柱辅助函数，一键生成 `.droom.json` + `.nbt` 并批量跑离线校验 | 需维护本地生成脚本，适合大型内容包作者 |

---

## 2. 游戏内校验与预览命令（`/dungeon template`）

拥有 `ultimatedungeon.template` 权限的创作者可在游戏内或控制台执行以下三条命令（全部在异步线程编译，不卡主线程）：

### 1) 几何与方块状态校验
```text
/dungeon template validate <roomId>
```
* **磁盘热读取**：命令会**直接从磁盘重新读取 `<roomId>.droom.json`**（无需先执行 `/dungeon reload`），非常适合边改 JSON 边快速验证！
* 校验全部旋转角与变体组合的连接器净空、门洞/POI 站立可达性、阶梯净空以及所有固定 `minecraft:` 方块状态合法性。
* 若该房间使用了 `voxelAsset` 且存在被丢弃的不受支持数据（`losses`），命令会在末尾输出 `losses` 提示列表。

### 2) 主题套用与平面切片预览
```text
/dungeon template preview <roomId> <themeId> [seed] [floorY]
```
* 同样**直接热读取磁盘上的 `.droom.json`**（但 `<themeId>` 取自当前已重载的主题快照）。
* 在聊天栏/控制台输出第 `floorY` 层（默认 `1`）套用指定主题与随机种子（默认 `0`）后的 ASCII 平面切片图（`#` 实心、`+` 连接器门洞、`@` POI），并在存在 `voxelAsset` `losses` 时同步提醒。

### 3) 整座地牢布局导出
```text
/dungeon template layout <profileId> <seed> [themeId] [--size=<sizeId>] [--objective=<objectiveId>]
```
* 用相同内容版本、档案、种子、主题、规模与目标即可复现某局的完整房间树；省略主题或目标时按档案权重池抽取。
* 报告输出至 `plugins/UltimateDungeon/previews/`，记录所选目标、房间坐标与 POI 分布（不模拟战斗与结算）。
* 搜索耗尽时，控制台会输出最接近的一次布局、缺失标签以及各候选在楼层池、深度、连接器、碰撞等检查中的拒绝计数，便于定位死锁原因。

---

## 3. 实战房间调试闭环（`/dungeon roomdebug`）

当房间通过离线校验并执行 `/dungeon reload` 后，可用 `/dungeon roomdebug`（需要 `ultimatedungeon.admin` 权限，仅游戏内可执行）开启专用测试副本，原地查看房间状态、反复开关门洞和重置房间事件，而无需反复重开正式副本：

| 命令 | 适用范围 | 功能说明 |
| :--- | :--- | :--- |
| `/dungeon roomdebug start <profileId> [参数...]` | 任意位置 | 以测试实例模式启动一场副本（参数语法与 `/dungeon start` 一致） |
| `/dungeon roomdebug` 或 `/dungeon roomdebug inspect` | 正式或测试副本内 | 输出当前脚下已就绪房间的实例 ID、模板 ID、运行模式、绑定的房间事件/特殊房间 Power 阶段与倒计时、全部 POI 坐标及所有连接器配对与开关状态 |
| `/dungeon roomdebug door <connectorId> <open\|close>` | **仅测试副本内** | 手动强制打开或关闭当前房间的指定连接器通道，验证 `sealSlot` 封门与门洞事件 |
| `/dungeon roomdebug reset` | **仅测试副本内** | 重置当前房间的事件状态，方便连续反复测试同一场机关/事件 |
| `/dungeon roomdebug stop` | **仅测试副本内** | 立即中止并清理当前测试副本 |

更多全局管理命令与权限节点，请参阅[命令与权限](../../info/commands-and-permissions.md)。

---

## 4. MCP 模板创作服务器（`mcp-server`）

项目内置独立的 `mcp-server` 模块（支持 MCP 协议 `2025-11-25` 及向后兼容版本，基于 `stdio` JSON-RPC 2.0），供 AI 编程助手直接查询、切片渲染、几何校验和原子增量修改房间模板。

### 启动方式

传入目标内容包的 `rooms` 目录作为唯一参数（所有文件读写均严格沙箱限制在该目录内）：

```bash
java -jar mcp-server.jar plugins/UltimateDungeon/pack/<包名>/rooms
```

### 工作区安全与容量限制
* 单个 `.droom.json` 模板文件大小上限 **`1 MB`（`1,000,000` 字节）**；
* 工作区最多扫描 **`1,000`** 个模板，目录递归最大深度 **`12`** 层；
* **禁止任何符号链接**（symlink）与目录穿越（`..`）；
* 写入时使用工作区根目录 `.template-write.lock` 文件锁 + SHA-256 `revision` 乐观锁，先写临时文件并通过模板校验器全量校验后才原子替换。

### 暴露的全部 6 个工具参考

| 工具名 | 参数（`*` 为必填） | 功能说明 |
| :--- | :--- | :--- |
| `template_query` | `id`（可选字符串） | 省略 `id` 时列出工作区内全部模板的相对路径与当前 `revision`；传入 `id` 时返回模板尺寸、`slotContracts`、变体列表及完整 JSON 文档 |
| `template_format` | 无 | 返回 `.droom.json` 规范的必填字段、可选字段、`template_patch` 支持增量修改的集合列表与可设置顶层字段 |
| `template_validate` | `*id`, `rotation`（`0`/`90`/`180`/`270`）, `seed`（整数）, `variants`（`{组ID: 选项ID}`）, `allRotations`（布尔，默认 `false`） | 对指定旋转角（或开启 `allRotations: true` 后遍历全部允许旋转角）与变体组合运行离线几何与连通性校验，返回 `valid` 与详细 `issues` 列表 |
| `template_render` | `*id`, `axis`（`"x"`/`"y"`/`"z"`，默认 `"y"`）, `layer`（切片层号，默认 `0`）, `rotation`, `seed`, `variants` | 渲染指定高度层（`y`）或纵剖面（`x`/`z`）的 ASCII 结构图（均标注 `+` 门洞锚点与 `@` POI 位置），直观检查空间与门洞对齐 |
| `template_patch` | `*id`, `*baseRevision`（字符串或 `null`）, `file`（新建时可选相对路径）, `document`（新建时必填）, `changes`（编辑时必填，`1 ~ 64` 项） | 乐观锁原子写入：`baseRevision: null` + `document` 创建全新模板（支持 `file` 指定子目录路径）；`baseRevision: "<当前revision>"` + `changes` 对集合执行 `add`/`replace`/`remove` 或对顶层字段执行 `set`/`unset` |
| `schematic_convert` | `*input`（相对 `.schem` 路径）, `*output`（相对 `.nbt` 路径）, `overwrite`（布尔，默认 `false`） | 将 Sponge `.schem` 转换为局部坐标原版 `.nbt` 结构文件（支持 `overwrite: true` 覆盖已有文件），并返回 `size`、`dataVersion` 与 `losses` 报告 |

{% hint style="info" %}
**`template_patch` 支持的修改范围：**
* **`collection` 集合（`add` / `replace` / `remove`）**：`primitives`、`connectors`、`pois`、`variationGroups`、`floorZones`、`modelSockets`、`partSockets`。
* **`field` 顶层字段（`set` / `unset`）**：`boundsConvention`、`allowedRotations`、`tags`、`size`、`reservedVolumes`、`slotContracts`、`validation`、`partLibraries`、`voxelAsset`、`connectorOpenings`。
{% endhint %}
