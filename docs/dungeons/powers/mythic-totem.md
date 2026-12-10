# 🗿 Build a totem in a protected dungeon

Keep the profile's `block-interaction.mode` at `NONE`. The sample altar accepts a copper block underneath an amethyst block. Finishing the totem wakes a guardian or opens a gate, depending on the room's Power.

Players who enter in Adventure mode switch to Survival for a run with an available altar. Dungeon protection still limits building to authorized blocks, and their original game mode is restored on exit.

1. Install UltimateDungeon and a **MythicTotem 4.8.2** build with `ExternalTotemManager` in the server's `plugins/` folder. The JAR under `core/lib/` is a compile-only dependency.
2. Add two non-physical anchor POIs to the room template, in adjacent air cells one above the other. Leave a solid support below the lower cell. Adjust these local positions for your template:

   ```json
   [
     { "id": "totem_base", "type": "anchor", "position": [7, 2, 7] },
     { "id": "totem_top", "type": "anchor", "position": [7, 3, 7] }
   ]
   ```

3. Copy the [boss Power](../../examples/mythic-totem/ud/boss.yml) or [gate Power](../../examples/mythic-totem/ud/gate.yml) to your pack's `powers/` under a unique file name. Reference it as the `power` of a special room or room event. Set the encounter and spawn points for the boss, or replace `vault` with the room's actual connector ID for the gate.

`room_totem` runs under `on-flow-ready` and declares the allowed materials and their anchors. Its `signal` selects the `on-flow-signal-<name>` handler in the same Power. MythicTotem supplies the match; UltimateDungeon confirms the final placement and the state of every configured slot. Each totem can activate once per room instance per run.

Define `mode`, `layout` (or numbered, equally sized `layouts` with `HORIZONTAL` mode and optional `core-blocks` for 3D totems), and `explains` directly under `totem:` for a recipe up to 8 cells per side. The layout must agree with the materials and positions under `slots`. UltimateDungeon registers one external recipe per layout via MythicTotem's `ExternalTotemManager` when the room is ready and removes it on reset or cleanup (MythicTotem's free edition shares 3 3D slots between disk and external recipes). Use the room signal for all gameplay effects.

Number 3D layers from the top down. If you set `core-blocks`, finish the structure by placing one of those blocks.

You can still write `totem: dungeon_trial` to use a [recipe loaded by MythicTotem](../../examples/mythic-totem/mt/dungeon_trial.yml), including 3D recipes. Use vanilla blocks, require `BlockPlaceEvent`, and leave removal, prices, and actions off.

The wrong material is rejected without spending the item. Before activation, players can break and recover blocks they placed themselves; overflow drops at the altar. Other blocks and activated totems remain protected. UltimateDungeon restores the temporary blocks when it resets the room.
