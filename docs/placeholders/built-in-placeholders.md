# 🔧 Built-in placeholders

Use these in language files, boss bars, HUD text, room event messages, and menus. If PlaceholderAPI is enabled, the plugin also resolves `%...%` placeholders.

## Run placeholders

These update on the main thread while the player is in a run.

| Placeholder | Meaning | Example |
| --- | --- | --- |
| `{dungeon_profile}` | Profile ID | `mossdeep` |
| `{dungeon_theme}` | Theme ID | `mossdeep` |
| `{dungeon_state}` | Lowercase run state | `running` |
| `{dungeon_difficulty}` | Run difficulty | `2` |
| `{dungeon_affixes}` | Selected affix names, comma-separated | `Lucky Chests, Extra Time` |
| `{dungeon_objective_id}` | Objective ID | `mossdeep_resonance` |
| `{dungeon_objective}` | Objective display name | `Resonant Essence` |
| `{dungeon_progress}` | Current objective progress | `5` |
| `{dungeon_target}` | Objective target | `12` |
| `{dungeon_seconds}` | Total seconds left | `330` |
| `{dungeon_time}` | Remaining time as minutes:seconds | `5:30` |
| `{dungeon_extract_hint}` | Localized suffix when `completion: extract`; otherwise empty | ` Head to extraction after completing the objective` |
| `{dungeon_status}` | Custom run status set by `room_control(operation: STATUS)` | `Forge activated` |
| `{dungeon_navigation}` | Direction arrow, horizontal distance, and height difference to the nearest objective, extraction point, or undiscovered cave (when `navigation.compass-hud: true` or placed in a BossBar/HUD title) | `↗ Target 26m (↓ 8m)` |
| `{dungeon_minimap}` | [Live minimap](../features/minimap.md): 2D bitmap font in `resource_pack`, compass or grid in `unicode` based on `unicode-full-mode`, empty in `shader` | `[▲ N] N:■ E:▪ S:· W:? ◎▶NE` |
| `{dungeon_minimap_row_0}` to `{dungeon_minimap_row_8}` | Nine rows of the text minimap, zero-indexed, suitable for scoreboard sidebars | `· · ■ ■ ·` |

## Room and floor placeholders

| Placeholder | Meaning |
| --- | --- |
| `{dungeon_room}` | Current room name from `room-names`, or `hud.room-location-corridor` in a corridor |
| `{dungeon_room_id}` | Unique room instance ID |
| `{dungeon_room_template}` | Room template ID; empty in a corridor |
| `{dungeon_room_number}` | One-based room number; empty in a corridor |
| `{dungeon_room_count}` | Total run rooms |
| `{dungeon_room_task}` | `task-title` of the unfinished event or special-room task; empty if none or completed |
| `{dungeon_floor}` | Display name from `layout.floors.<floor>.name` |
| `{dungeon_floor_id}` | Floor ID such as `upper`, `lower`, or `forge` |
| `{dungeon_floor_suffix}` | Nonempty floor name formatted as ` &7· &f<floor name>` |
| `{dungeon_wave_remaining}` | Remaining mobs in the current active wave (`0` outside an active wave) |
| `{dungeon_wave_size}` | Total mobs in the current wave (`0` outside an active wave) |
| `{dungeon_wave_break_seconds}` | Seconds remaining until the next wave starts during a wave break (`0` otherwise) |
| `{dungeon_room_remaining}` | Total remaining encounter mobs across all groups in the current room |
| `{dungeon_room_total}` | Total encounter mobs across all waves and groups in the current room |
| `{dungeon_room_kills}` | Kills recorded so far in the current room's event or special-room task |
| `{dungeon_room_kill_target}` | Configured kill target of the current room's event or special-room task |
| `{dungeon_room_progress}` | Completed control/step count in the current room's event or special-room task |
| `{dungeon_room_steps}` | Total control/step count in the current room's event or special-room task |
| `{dungeon_room_seconds}` | Remaining seconds on the current room event timer (`0` if inactive) |
| `{dungeon_room_total_seconds}` | Total configured duration in seconds of the current room event timer |

> All room and wave metric placeholders above (`{dungeon_wave_*}`, `{dungeon_room_*}`) can also be used directly inside [`boss_bar` `progress` numeric expressions](../dungeons/profiles/rooms-and-hud.md#boss-bar-boss_bar).

## Events, objectives, and language variables

| Placeholder | Where | Meaning |
| --- | --- | --- |
| `{lang:<langKey>}` | Global | Text from `override-lang.<langKey>` in the player's [language file](../features/advanced-language-managment.md). |
| `{var:<name>}` | Run Powers, HUD, room objects | Number set by a `state` ability in `scope: RUN`; whole numbers omit the decimal part. |
| `{number:<number>}` | Text | Strip trailing zeros, e.g. `1.50` → `1.5`. |
| `{seconds}`, `{step}`, `{progress}`, `{kills}`, `{target}`, `{missing}` | `room_message` and floating labels | Remaining event seconds, current control index, sequence steps, kills, target kills, or missing prerequisite room tags, respectively. |
| `{remaining_seconds}` | `room_actions`, including `title.sub-title` | Time to the current `room_timer` deadline rounded up; `0` when inactive or expired. |
| `{player}`, `{player_x}`, `{player_y}`, `{player_z}`, `{player_pitch}`, `{player_yaw}`, `{world}` (`{player_world}`) | General [actions](../format/action-format.md) | Triggering player's name, coordinates, rotation, and world. |
| `{arg}`, `{arg_1}`, `{arg_2}`… | Menu `prompt` | Full chat input and its space-separated words. |
