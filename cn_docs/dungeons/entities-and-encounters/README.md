# 👹自定义怪物、品质与遭遇

UltimateDungeon 将副本战斗实体拆分为**三层协作架构**，让怪物原型、强度成长曲线与房间刷怪配置相互解耦，便于在不同档案与楼层之间复用：

1. **自定义怪物（`entities`）**：定义怪物的基础实体类型、属性区间、展示外观、动态装备池、掉落物与第三方联动。可写在全局 `entities/<怪物ID>.yml` 供所有档案共享，也可写在 `profiles/<档案ID>.yml` 的 `entities:` 节内作为档案本地怪物（**同名时档案本地定义覆盖全局定义**）。
2. **怪物品质与缩放（`mob_qualities`）**：在 `mob_qualities/<品质档ID>.yml` 中定义按房间深度与副本难度动态成长的生命/攻击倍率、EnchantedMobs Power 预算，以及普通/精英等品质词条的权重插值、属性倍率、经验倍率与掉落稀有度加成。
3. **遭遇生成表（`encounters`）**：在 `encounters/<遭遇ID>.yml` 中组合具体的刷怪波次、数量缩放、候选怪物权重池与首领保底，并绑定要使用的 `quality-profile` 或按需用 `quality-weights` 覆盖品质权重。

---

## 三层协作关系概览

```text
档案 / 楼层 / 房间绑定 / 房间事件 / Power
  └── 引用 encounters/<遭遇ID>.yml（遭遇生成表）
        ├── mobs & guaranteed-mobs ──▶ 怪物原型（档案本地 entities: 优先 > entity:全局怪物 > 原版 / MythicMobs）
        │                                  └── 装备池（pool）与动态装备/掉落读取怪物强度与掉落稀有度
        └── quality-profile & quality-weights ──▶ mob_qualities/<品质档ID>.yml（默认 default）
                                                   └── 按房间深度 + 副本难度计算品质、属性倍率、Power 预算与稀有度
```

---

## 本组导航

* [🧟自定义怪物配置](entities.md)：全局与本地写法、属性随机区间、动态装备与掉落（`dynamic` / `quality-weights`）、按强度穿戴装备池，以及 EnchantedMobs / MythicRewards 对接。
* [⭐怪物品质与难度缩放](mob-qualities.md)：`mob_qualities/*.yml` 完整字段表、深度与难度成长数学公式、单层/多层深度算法及 `default` / `greyward_mobs` 完整示例。
* [⚔️遭遇生成表配置](encounters.md)：遭遇完整字段表、`quality-profile` 与 `quality-weights` 品质覆盖、数量缩放公式及怪物标识解析优先级。
