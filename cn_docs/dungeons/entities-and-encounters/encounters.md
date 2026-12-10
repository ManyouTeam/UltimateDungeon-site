# ⚔️遭遇生成表配置

遭遇文件保存在 `encounters/<遭遇ID>.yml` 中，供档案顶层 `encounter`、`layout.floors.<楼层ID>.encounter`、`room-bindings`、`room_events`、`special-rooms` 以及 Power `spawn_encounter` 引用。

```yaml
# encounters/mossdeep_deep_watch.yml
id: mossdeep_deep_watch
provider: vanilla
quality-profile: default
count: 3
scale-count: true
waves: 2
interval-seconds: 8
level: 3
activation-radius: 18
spawn-radius: 2
player-clearance: 3
mobs:
  crypt_guard: 4
  'entity:furnace_warden': 2
  'minecraft:skeleton': 2
guaranteed-mobs:
  '1': 'entity:furnace_warden'
  '2': crypt_boss
```

---

## 遭遇完整字段参考表

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 字符串 | 是 | 无 | 遭遇表唯一 ID（匹配 `[a-z0-9_:-]{1,64}`） |
| `provider` | 字符串 | 否 | `vanilla` | 默认实体提供器：`vanilla` 或 `mythicmobs`（当候选键未命中自定义怪物定义时使用该提供器生成） |
| `quality-profile` | 字符串 | 否 | `default` | 指定本遭遇使用的[怪物品质档案](mob-qualities.md) ID（对应 `mob_qualities/<ID>.yml`）；省略时使用 `default` |
| `quality-weights` | 映射节 | 否 | 空（按品质档插值） | `<品质ID>: 权重`（整数 `0 ~ 10000`）。覆写所选 `quality-profile` 中指定品质的权重，并**禁用被覆写品质的深度线性插值**；两端总权重仍须 `> 0` |
| `count` | 整数 | 是 | 无 | 单点单波基础刷怪数量，范围 `1 ~ 8` |
| `scale-count` | 布尔 | 否 | `true` | 是否随难度与词缀缩放数量：`true` 时为 `clamp(count + 难度 - 1 + 词缀extraMobs, 1, 8)`；`false` 时固定刷 `count` 只 |
| `mobs` | 权重映射 | 是 | 无 | `怪物标识: 权重`（`1 ~ 32` 项，权重 `1 ~ 10000`）。键名解析优先级见下文 |
| `waves` | 整数 | 否 | `1` | 总波次数，范围 `1 ~ 8` |
| `guaranteed-mobs` | 映射节 | 否 | 空 | `'波次号': 怪物标识`（波次号必须为 `'1'` 至 `'waves'` 之间的字符串键），指定该波必定刷出 `1` 只的首领或精英怪 |
| `interval-seconds` | 整数 | 否 | `8` | 多波次之间的刷新间隔秒数，范围 `1 ~ 300` |
| `level` | 整数 | 否 | `1` | 提供给 MythicMobs / 缩放系统的遭遇基础等级（`1 ~ 100`，运行时还会叠加楼层 `mob-levels` 与词缀 `levels`） |
| `activation-radius` | 整数 | 否 | `0` | 玩家接近 `mob` POI 多少格内激活刷怪（`0 ~ 64`，`0` 使用系统默认房间/近距激活阈值） |
| `spawn-radius` | 整数 | 否 | `0` | 围绕 `mob` POI 随机散布的水平半径（`0 ~ 6` 格） |
| `player-clearance` | 整数 | 否 | `0` | 刷怪选点时与玩家保持的最小安全间距（`0 ~ 12` 格，避免贴脸刷在玩家脚下） |

---

## 绑定怪物品质与权重覆写示例

### 示例 1：多波次竞技场袭击（`greyward_arena_raid.yml`）

绑定单层高成长曲线 `quality-profile: greyward_mobs`，固定每波 2 只小怪并按波次依次保底刷出精英与劫掠兽：

```yaml
id: greyward_arena_raid
quality-profile: greyward_mobs
count: 2
scale-count: false
waves: 5
interval-seconds: 5
spawn-radius: 4
player-clearance: 4
mobs:
  'entity:greyward_crossbowman': 3
  'entity:greyward_vindicator': 2
guaranteed-mobs:
  '1': 'entity:greyward_crossbowman'
  '2': 'entity:greyward_illusioner'
  '3': witch
  '4': 'entity:greyward_bell_evoker'
  '5': 'entity:greyward_ravager'
```

### 示例 2：使用 `quality-weights` 打造纯精英亲卫队

在 `greyward_royal_guard` 基础上通过 `quality-weights` 将 `normal` 权重压为 `0`、`elite` 设为 `100`，使该遭遇在任意深度都**必定生成精英品质**（同时禁用这两个品质的深度插值）：

```yaml
id: greyward_royal_guard
quality-profile: greyward_mobs
quality-weights:
  normal: 0
  elite: 100
count: 2
scale-count: false
waves: 1
mobs:
  'entity:greyward_vindicator': 1
guaranteed-mobs:
  '1': 'entity:greyward_illusioner'
activation-radius: 10
spawn-radius: 4
player-clearance: 3
```

{% hint style="warning" %}
`quality-weights` 中填写的键名必须存在于当前 `quality-profile` 的 `qualities` 中，否则会在加载时报错。若只覆写部分品质，未被覆写的品质仍按 `quality-profile` 的 `weight` → `late-weight` 进行深度插值，且起点与终点两端的总权重都必须大于 `0`。
{% endhint %}

---

## `mobs` 与 `guaranteed-mobs` 中的怪物标识解析规则

1. **档案本地怪物**：直接写 `crypt_guard`，优先查找当前地牢档案 `entities` 节中的同名定义。
2. **全局自定义怪物**：使用 `entity:<全局怪物ID>` 前缀（如 `'entity:furnace_warden'`），从 `entities/*.yml` 共享注册表解析（若档案本地也有同名定义，本地优先）。
3. **原生或 MythicMobs 实体**：未命中上述自定义怪物且不带 `entity:` 前缀时，`provider: vanilla` 直接生成原版敌对生物（如 `'minecraft:skeleton'` 或 `'minecraft:slime'`）；`provider: mythicmobs` 则生成 MythicMobs 内部生物。
