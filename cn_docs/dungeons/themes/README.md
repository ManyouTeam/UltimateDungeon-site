# 🎨主题调色板配置

主题调色板文件保存在内容包的 `themes/<主题ID>.theme.yml`，负责将[房间模板](../rooms/README.md)中声明的抽象材质槽（如 `@wall_primary`、`@cave_skin`、`@light`）渲染为具体的 Minecraft 方块状态，按主题微调房间变体与零件权重，并定义程序化走廊的视觉样式与自然矿道断面。

---

## 完整主题文件示例

```yaml
formatVersion: 1
id: mossdeep

palette:
  '@wall_primary':
    contract: FULL_CUBE
    sampling:
      mode: clustered
      cellSize: 6
      blend: 0.18
    choices:
      - block: 'minecraft:tuff_bricks'
        weight: 4
      - block: 'minecraft:mossy_cobblestone'
        weight: 3

  '@floor':
    contract: FULL_CUBE
    sampling:
      mode: clustered
      cellSize: 4
      blend: 0.20
    choices:
      - block: 'minecraft:deepslate_tiles'
        weight: 5
      - block: 'minecraft:polished_tuff'
        weight: 3

  '@cave_skin':
    contract: ROCK_SURFACE
    wall-noise:
      scale: 6
      threshold: 0.50
      amplitude: 3
    sampling:
      mode: clustered
      cellSize: 4
      blend: 0.15
    choices:
      - block: 'minecraft:stone'
        weight: 5
      - block: 'minecraft:tuff'
        weight: 4

  '@light':
    contract: FULL_CUBE
    minEmission: 10
    choices:
      - block: 'minecraft:ochre_froglight'
        weight: 1

  '@container':
    contract: CHEST
    choices:
      - block: 'minecraft:chest[type=single,waterlogged=false]'
        weight: 1

variations:
  center_feature:
    fountain: 3.0
    rubble: 1.0
  corner_props:
    crates_north: 4.0
    empty: 0.5
```

---

## 顶层字段参考

主题文件须为严格 YAML（不允许重复键、不允许 YAML 别名引用，最大嵌套深度 `32`）。只接受下表列出的顶层字段；升级已安装的内容包时，从自定义主题中删除表外顶层字段，再重载。

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `formatVersion` | 整数 | 是 | 主题协议版本，固定为 `1` |
| `id` | 字符串 | 是 | 主题唯一 ID（`[a-z0-9_:-]{1,64}`，供档案 `theme-pool`、`layout.floors.<楼层ID>.theme` 引用） |
| `palette` | 映射节 | 是 | `@槽位名 -> 槽位定义`（必须覆盖所绑定房间模板 `slotContracts` 声明的全部槽位，以及走廊必需的 `@floor` / `@wall_primary` 等槽位） |
| `variations` | 映射节 | 否 | `组ID -> {选项ID: 权重}`（权重 `>= 0`）。**同时支持覆盖房间模板中的 `variationGroups` 以及 `partSockets` 的候选抽取权重** |
| `corridors` | 映射节 | 否 | 程序化走廊样式（`straight` 直道、`bend` 转角、`stairs` 阶梯） |
| `corridor-modules` | 映射节 | 否 | 最多 `256` 个具名 ASCII 走廊横截面模板（需先定义 `corridors.straight`，可独立于 `corridor-noise` 使用） |
| `corridor-noise` | 映射节 | 否 | 自然矿道/洞穴走廊三维起伏噪点配置（必须同时配置 `corridor-modules` 与 `FULL_CUBE` 岩石槽位） |

---

## 本组导航

* [🖌️材质槽位、采样与噪点](palette-and-noise.md)：`palette.<@slot>` 契约校验、走廊强制槽位、空间纹理采样（`sampling`）与岩壁/顶底起伏噪点（`wall-noise` / `surface-noise`）。
* [🚪程序化走廊与地下水道](corridors.md)：`corridors.<straight|bend|stairs|waterway>`、`corridor-modules`、`corridor-noise` 与 `waterway-junction-tag` 地下水道走廊详解。
