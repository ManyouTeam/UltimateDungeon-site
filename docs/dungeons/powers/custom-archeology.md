# 🏺 CustomArcheology excavation (`room_archeology`)

`room_archeology` places **CustomArcheology** excavation blocks inside protected dungeon rooms so players can brush for loot and carry it out on a successful exit—without enabling general block breaking.

---

## Requirements

1. Install the matching **CustomArcheology 2.3.1** build (exposing `ArcheologyExcavateEvent` with excavation instance IDs) and its **PacketEvents** dependency on the dungeon server.
2. In Velocity clusters, install CustomArcheology and PacketEvents on the **worker** servers running those rooms.
3. The referenced CustomArcheology block ID must have **respawning disabled**; respawning blocks are rejected during `/dungeon reload` validation.

---

## Setup

### 1. Place a non-physical `anchor` POI in the room template

Add an air-cell `anchor` POI (without a `block` field) to your `.droom.json`:

```json
{
  "id": "excavation",
  "type": "anchor",
  "position": [6, 1, 6]
}
```

### 2. Add `room_archeology` under `on-flow-ready`

```yaml
powers:
  on-flow-ready:
    abilities:
      ruin_dig:
        type: room_archeology
        anchor: excavation
        block: suspicious_stone
```

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `anchor` | String | Yes | ID of a non-physical `anchor` POI placed in an empty cell. |
| `block` | String | Yes | ID of a non-respawning CustomArcheology block. |

### 3. Supply a matching brush

Provide the matching CustomArcheology brush through the profile's `starter-kit`, a loot table, or a `room_trade` merchant.

---

## Protection and loot rules

* **Automatic Survival mode:** When a run defaults to `ADVENTURE` mode and contains a valid `room_archeology` block, UltimateDungeon switches players to `SURVIVAL` for the run so brushing works, then restores their original mode on exit.
* **Block protection:** Dungeon-placed archeology blocks are protected against breaking and explosions. Only active members of the live run can brush them.
* **Single excavation and carry-out:** Each excavation point can be excavated once per run. Drops are tagged as current-run loot and can be carried out on a successful exit.
* **Cleanup:** Resetting the room (`room_reset`) or unloading the instance removes only the blocks the dungeon placed, even if another archeology block has replaced one at the same coordinates.
