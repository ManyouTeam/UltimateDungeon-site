# 💹 EconomyFormat™

EconomyFormat defines fees in the profile's `open-prices` and a [menu's dungeon start button](../menus/menus.md#dungeon-start-buttons-start-dungeon-and-prices) `prices`.

{% hint style="info" %}
**UltimateDungeon** does not provide an economy. For currency fees, install **Vault** and a Vault-compatible economy plugin, such as EssentialsX, CMI, or ExcellentEconomy. Vanilla experience fees require no additional plugin.
{% endhint %}

## Fee types and fields

The run-opening price parser (`ObjectPrice`) supports only the **default Vault currency** and **vanilla experience points (`exp`)**.

| Field | Type | Required | Default | Values |
| --- | --- | --- | --- | --- |
| `economy-plugin` | String | For currency only | None | Set to `Vault` for currency. Omit for experience. |
| `economy-type` | String | For experience | Empty | Omit or use `default` for currency. Use `exp` to charge points, not levels. |
| `amount` | Number | Yes | None | In `(0, 1000000000]`, with up to 12 decimal places. `exp` requires a positive integer. |
| `placeholder` | String | No | `{amount}` | Display template, 1–512 characters. Supports color codes and `{lang:...}`. |

## Example

```yaml
open-prices:
  coins:
    economy-plugin: Vault
    amount: 150
    placeholder: '&6{amount} coins'
  experience:
    economy-type: exp
    amount: 25
    placeholder: '&a{amount} XP'
```

{% hint style="tip" %}
If a profile has `open-prices` and the start button adds `prices`, the plugin combines the two currency and experience fees. The total appears at the end of the button lore.
{% endhint %}
