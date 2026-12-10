# 🧟 Custom mobs

A global mob lives in `entities/<mobId>.yml`. Its required `id` matches `[a-z0-9_-]{1,57}`. Encounters reference it as `'entity:<mobId>'`.

```yaml
# entities/furnace_warden.yml
id: furnace_warden
type: minecraft:husk
max-health: '32~40'
display:
  name: '&6Furnace Warden'
  name-visible: true
```

Profile-local mobs are defined under `profiles/<ID>.yml` → `entities.<mobId>`. Use the key as the ID and omit the inner `id`. A local definition takes precedence over a global mob with the same ID for that profile.

```yaml
# profiles/mossdeep.yml
entities:
  crypt_guard:
    type: zombie
    max-health: '54~66'
    loot-quality-profile: mossdeep_equipment
    display:
      name: '&6Salt Crypt Guard'
      name-visible: true
      glowing: false
    equipment:
      main-hand:
        material: IRON_SWORD
        dynamic:
          enchants:
            pool:
              sharpness:
                weight: 4
                level: '1~2'
      off-hand:
        material: SHIELD
        chance: 50
      helmet:
        material: IRON_HELMET
        chance: 40
    options:
      can-pickup-items: false
      silent: false
      collidable: true
      remove-when-far-away: false
    attributes:
      minecraft:movement_speed: '0.26~0.30'
      minecraft:attack_damage: '7.5~9.0'
      minecraft:knockback_resistance: 0.3
    power:
      - mossdeep_armor
    power-level: '12~20'
    drops:
      - material: IRON_INGOT
        amount: 2
      - material: IRON_SWORD
        chance: 15
        dynamic:
          durability-mode: entry
          durability: '0.45~0.85'
          enchants:
            pool:
              sharpness:
                weight: 4
                level: '1~2'
              unbreaking:
                weight: 2
                level: '1~2'
        quality-weights:
          common: 40
          rare: 60
      - material: EMERALD
        amount: 1
        chance: 25
    drop-exp: 10
    drop-actions:
      notify:
        type: message
        all-dungeon-players: true
        message: '&aThe Salt Crypt Guard has been defeated!'
    mythicrewards: crypt_guard_rank
```

## Fields

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `entity-plugin` | String | `vanilla` | `vanilla` or `MythicMobs`; the latter requires MythicMobs. |
| `type` | String | Required | Vanilla hostile ID, including slimes and magma cubes (`minecraft:` optional), or the MythicMobs internal ID. |
| `max-health` | Number or `'min~max'` | Entity default | Base `minecraft:max_health`, `1–1000000`. Fills the mob's health on spawn. Do not also set `attributes.max_health`. |
| `attributes.<id>` | Number or `'min~max'` | Empty | Bukkit base attributes such as `movement_speed`, `attack_damage`, `scale`, or `armor`; namespace optional. Range `-1000000–1000000` (minimum `1` for `max_health`). A mob's spawn seed determines range draws. |
| `display.name` | String | `null` | Nonempty name; supports colors and `{lang:...}`. |
| `display.name-visible` | Boolean | `null` | Keep the name tag visible from a distance. |
| `display.glowing` | Boolean | `null` | Add the vanilla glowing outline. |
| `options.can-pickup-items` | Boolean | `null` | Allow picking up drops. |
| `options.silent` | Boolean | `null` | Mute vanilla sounds. |
| `options.collidable` | Boolean | `null` | Enable entity pushing and collisions. |
| `options.remove-when-far-away` | Boolean | `null` | Allow distance despawn; `false` is recommended in dungeons. |
| `loot-quality-profile` | String | `null` | ID from `loot_qualities/<ID>.yml`. Required if any equipment or drop uses `dynamic`. |
| `equipment.<slot>` | ItemFormat™ or pool | Empty | `main-hand`, `off-hand`, `helmet`, `chestplate`, `leggings`, `boots`. Fixed items accept `chance` (`0–100`, default `100`), `dynamic`, and `quality-weights`. Plugin-equipped items have vanilla drop chance `0`. |
| `drops` | ItemFormat™ list | `null`, vanilla or global drops | Replaces the death drops. `[]` means no items and takes priority over `mob-drops.prevent-vanilla-drops`. Each [ItemFormat™](../../format/itemformat-tm/README.md) can use `chance` (`0–100`, default `100`), `dynamic`, and `quality-weights`; drops are marked as run loot. |
| `drop-exp` | Integer | Profile `mob-drops.drop-exp` | `-1` keeps default XP; `0` drops none; a positive value sets a fixed amount before the quality's `exp-multiplier`. |
| `drop-actions` | Actions | `null` | [Actions](../../format/action-format.md) for a kill by an active player, usually just for the killer. `all-dungeon-players: true` on an action runs it for each online active teammate in the same world. |
| `power` | List or mapping | Empty | EnchantedMobs IDs, or inline `powers` and `on-...` triggers. Combines with fixed room-binding powers. |
| `power-level` | Integer or `'min~max'` | Default level | EnchantedMobs level or range. A room-binding `power-level` takes precedence. |
| `mythicrewards` | String or mapping | `null` | MythicRewards rule filename without `.yml`, or inline `general-actions`, `all-actions`, and `pack-actions` by damage contribution. |

## Dynamic gear and drops

Fixed or pooled equipment and each drop can use `dynamic` and `quality-weights`. A valid top-level `loot-quality-profile` is required. `dynamic` uses the same fields as [loot tables](../loot-and-keys/loot-tables.md): `durability-mode`, `durability`, `enchants.pool`, and quality attribute modifiers. Item-level `quality-weights` overrides the [gear quality pool](../loot-and-keys/loot-qualities.md) and is invalid without `dynamic`. The mob quality's `drop-quality-rarity-percent` also boosts rare dynamic gear and drops.

## Equipment pools by strength

Use `equipment.<slot>.pool` to equip stronger mobs more often and offer higher-tier candidates. The example follows `greyward_vindicator` and `mossdeep_salt_crypt_guard`.

```yaml
loot-quality-profile: greyward_equipment
equipment:
  off-hand:
    material: SHIELD
    chance: 40
  helmet:
    base-chance: 25
    chance-per-power-level: 2
    pool:
      - material: CHAINMAIL_HELMET
        max-power-level: 23
        weight: 5
        dynamic:
          enchants:
            pool:
              protection:
                weight: 4
                level: '1~2'
              unbreaking:
                weight: 2
                level: 1
      - material: IRON_HELMET
        min-power-level: 20
        max-power-level: 35
        weight: 5
        dynamic:
          enchants:
            pool:
              protection:
                weight: 4
                level: '2~3'
      - material: DIAMOND_HELMET
        min-power-level: 32
        qualities:
          - elite
        weight: 2
        dynamic:
          enchants:
            pool:
              protection:
                weight: 5
                level: '2~3'
              unbreaking:
                weight: 2
                level: 2
```

* At the slot level, `chance` or `base-chance` is `0–100`, default `100`. The two are equivalent and cannot coexist. `chance-per-power-level` is `0–100`, default `0`. Fixed slots do not allow `base-chance` or `chance-per-power-level`.
* The equip chance is `clamp(base-chance + powerLevel × chance-per-power-level, 0, 100)`. [Mob quality strength](mob-qualities.md) `powerLevel` uses depth, difficulty, and quality, independent of a manually configured EnchantedMobs `power-level`.
* A pool has `1–32` items. Each needs a nonempty `material` and accepts ItemFormat™, `dynamic`, and `quality-weights`. Entries cannot include slot-level chance fields or another `pool`.
* Filter candidates with inclusive integer `min-power-level` (default `0`) and `max-power-level` (default unlimited, at least the minimum), and with unique `qualities` matching `[a-z0-9_-]{1,64}`. Empty or omitted qualities means any. Draw among eligible candidates by `weight` (`1–10000`, default `1`).
* If the equip roll fails or no candidate qualifies, a pool explicitly clears the slot. A fixed item that fails its chance leaves original gear in place.

## Third-party plugins

* **EnchantedMobs:** If no power or level is set, draw powers automatically from the [quality profile](mob-qualities.md). Default budgets start at `8` for normal mobs and `12` for elites, plus `8` per depth and `2` per difficulty step. Change `power-level-bonus`, `scaling.power-per-depth`, or `scaling.power-per-difficulty` to tune them. Explicit mob or room powers and levels take precedence and do not stack with automatic selection. With supported versions installed, UltimateDungeon owns dungeon mob base attributes, quality, and names. EnchantedMobs does not scan dungeon worlds, and `set_attribute` does not overwrite their enemies' base attributes.
* **MythicRewards:** Dungeon worlds do not participate in global matching. Only mobs with `mythicrewards` receive one settlement on a credited kill. Aborts or mob cleanup grant no rewards. Damage accumulates until settlement regardless of the rule's `time-out-ticks`.
