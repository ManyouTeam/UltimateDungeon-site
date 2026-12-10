# 👹 Custom mobs, qualities, and encounters

Separate the mob definition, its scaling curve, and where it spawns. This makes them reusable across profiles and floors.

1. **Custom mobs (`entities`):** Base type, attribute ranges, display, dynamic equipment, drops, and plugin integrations. Share `entities/<mobId>.yml` globally or define mobs in a profile's `entities:` mapping. A local definition takes precedence over a global one with the same ID.
2. **Mob qualities and scaling (`mob_qualities`):** `mob_qualities/<profileId>.yml` defines how room depth and difficulty affect health, damage, the EnchantedMobs Power budget, and quality weights, attributes, XP, and loot rarity.
3. **Encounters (`encounters`):** `encounters/<id>.yml` sets waves, count scaling, weighted mobs, guaranteed bosses, and a `quality-profile` or `quality-weights` overrides.

```text
Profile / floor / room binding / room event / Power
  └── Encounter: encounters/<id>.yml
        ├── mobs and guaranteed-mobs → mob definitions
        │     Profile entities: take precedence, followed by global entity: IDs,
        │     then vanilla or MythicMobs. Dynamic gear and drops use strength and rarity.
        └── quality-profile and quality-weights → mob_qualities/<id>.yml (default: default)
              Room depth and difficulty determine quality, stats, Power budget, and rarity.
```

* [Custom mobs](entities.md): Global and local definitions, random ranges, dynamic equipment and drops, equipment pools, and EnchantedMobs / MythicRewards.
* [Mob qualities and scaling](mob-qualities.md): Fields, formulas, single- and multi-floor depth, and `default` and `greyward_mobs` examples.
* [Encounters](encounters.md): Fields, quality overrides, count scaling, and mob ID lookup.
