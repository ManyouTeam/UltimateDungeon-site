# ⚖️ Condition format

Use conditions for profile entry (`entry.conditions`) and extraction (`extraction.conditions`), opening menus (`conditions`), showing or clicking buttons (`display-conditions` and `conditions`), and the `conditional` action.

## Common modifiers

Named entries in a `conditions:` mapping use AND by default: all must pass.

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `type` | String | Required | One of the nine built-in types below |
| `click-type` | String | Unrestricted | For button click conditions only; check this condition for the specified click. |
| `meet-actions` | Actions | Empty | [Actions](action-format.md) when this condition is true. |
| `not-meet-actions` | Actions | Empty | [Actions](action-format.md) when this condition is false. Can also be placed directly in the `conditions:` mapping. |

```yaml
conditions:
  not-meet-actions:
    deny:
      type: message
      message: '&cYou do not meet the entry requirements for this dungeon.'
  1:
    type: permission
    permission: 'dungeon.mossdeep.enter'
```

## Nine built-in conditions

| `type` | Required | Checks |
| --- | --- | --- |
| `permission` | `permission` | The player has the permission node. |
| `world` | `world` | The current world name matches exactly. |
| `biome` | `biome` | The biome at the player's current position. |
| `game_mode` | `modes` (nonempty string list) | The current mode is in the list, e.g. `[survival, adventure]`. Also supports `creative` and `spectator`. |
| `menu` | `menu` | The ID of the open plugin menu. |
| `menu_type` | `menu-type` | The current menu type. All general menus currently use `common`. |
| `placeholder` | `placeholder`, `rule`, `value` | Compare text or a resolved placeholder with a value. Supports built-in placeholders and PlaceholderAPI. |
| `any` | Nested `conditions` | OR: at least one child condition passes. |
| `not` | Nested `conditions` | NOT: the child group fails. |

### Placeholder comparison operators

| `rule` | Comparison |
| --- | --- |
| `==` | Left text exactly equals `value`. |
| `!=` | Left text is not equal to `value`. |
| `*=` | Left text contains `value`. |
| `=*` | `value` contains the left text. |
| `!*=` | Left text does not contain `value`. |
| `!=*` | `value` does not contain the left text. |
| `>=` / `>` / `=` / `<` / `<=` | Compare both sides as exact decimal numbers (`BigDecimal`). Returns false if either side is not numeric. |

```yaml
conditions:
  allowed_gamemode:
    type: game_mode
    modes:
      - survival
      - adventure
  min_level:
    type: placeholder
    placeholder: '%player_level%'
    rule: '>='
    value: '15'
  either_rank:
    type: any
    conditions:
      vip:
        type: permission
        permission: 'group.vip'
      mvp:
        type: permission
        permission: 'group.mvp'
```
