# 💹EconomyFormat™

EconomyFormat 是本插件用于描述入场收费与菜单开本费用的配置格式，应用于地牢档案的 `open-prices` 与[菜单开本按钮](../menus/menus.md#地牢开本按钮start-dungeon-与-prices)的 `prices`。

{% hint style="info" %}
**UltimateDungeon** 本身不提供经济系统。使用金币收费时，需要安装 **Vault** 及一款支持 Vault 的经济插件（如 EssentialsX、CMI、ExcellentEconomy 等）。经验收费则直接使用原版经验点数，无需额外插件。
{% endhint %}

## 支持的收费方式与字段

当前开本收费校验（`ObjectPrice`）仅支持 **Vault 默认货币** 与 **原版经验点数（`exp`）**：

| 字段 | 类型 | 必填 | 默认值 | 取值范围与说明 |
| --- | --- | --- | --- | --- |
| `economy-plugin` | 字符串 | 仅金币项必填 | 无 | 金币项填写 `Vault`；经验项**必须省略**此字段 |
| `economy-type` | 字符串 | 经验项必填 | 空 | 金币项可省略或填 `default`；经验项必须填写 `exp`（按点数扣除，非等级） |
| `amount` | 数值 | 是 | 无 | 正数金额，范围 `(0, 1000000000]`（最多 12 位小数；`exp` 必须为正整数） |
| `placeholder` | 字符串 | 否 | `{amount}` | 费用显示模板（1~512 字符），支持颜色代码与 `{lang:...}` |

## 配置示例

```yaml
open-prices:
  coins:
    economy-plugin: Vault
    amount: 150
    placeholder: '&6{amount} 金币'
  experience:
    economy-type: exp
    amount: 25
    placeholder: '&a{amount} 经验点'
```

{% hint style="tip" %}
若某地牢档案配置了 `open-prices`，且玩家通过额外配置了 `prices` 的菜单按钮启动该地牢，两处配置的金币与经验费用会自动累加，并在按钮 Lore 末尾按合并后的总额显示。
{% endhint %}
