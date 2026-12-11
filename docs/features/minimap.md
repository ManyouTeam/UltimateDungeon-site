# 🧭 2D dungeon minimap (HUD)

The live minimap follows the actual dungeon layout and updates at **10 Hz** (every 0.1 seconds). It shows rooms, corridors, waterways, walls, and the state of exploration. It also marks chests, veins, merchants, room events, barriers, depth locks, bosses, stairs, escort targets, teammates, and extraction points. An edge beacon points toward extraction when it is outside the map. The center arrow follows your facing, and each floor is drawn separately.

## Choose a display mode

Set `hud.minimap.preset` in `config.yml`.

| Mode | Requirements | Display | Resource pack | BossBar |
| --- | --- | --- | --- | --- |
| `shader` (default) | Paper and a matching Minecraft client; built-in assets for 26.3 and 26.4 | Smooth pixel map in the upper right; its side is 30% of the window's shorter dimension | Generated ZIP | Uses neither the BossBar, ActionBar, nor hotbar |
| `resource_pack` | Paper 1.20+ through 26.3; no shaders required | Bitmap-font map in a BossBar title, with single-pixel scrolling and player offsets | Generated ZIP | Uses one bar, which can share the objective title |
| `unicode` | Paper or Spigot | Text compass or multiline character grid | None | BossBar or sidebar |

A shader preset falls back to `unicode` when the client's protocol differs from Paper's or the shader transport fails. Spigot falls back for both pack-based modes. After upgrading from 26.3 to 26.4, replace the old shader pack: the generated ZIP now includes a 26.4 overlay for text shaders and the post-processing effect.

## Set up the shader minimap

1. In `plugins/UltimateDungeon/config.yml`, use the following settings, which are already the defaults on new installations:
   ```yaml
   hud:
     minimap:
       enabled: true
       preset: shader
       auto-generate-pack: true
   ```
2. Start or reload the server. To regenerate on demand, run `/dungeon admin minimap-pack`.
3. Find `plugins/UltimateDungeon/resourcepack/ultimatedungeon-shader-minimap-pack.zip`. Serve it via `resource-pack` in `server.properties`, or put it in the client's `resourcepacks/` and enable it in the client.
4. **Coexisting with other shader-modifying plugins or resource packs:** The shader minimap modifies vanilla `assets/minecraft/shaders/core/text.vsh` and `text.fsh`. If another plugin or resource pack on your server also modifies those two files (such as CraftEngine or custom font/UI shader packs), loading both packs separately will overwrite one another. Use either of the following approaches:
   * **Option A: Merge the shaders manually (keep the `shader` minimap)**
     1. Extract `plugins/UltimateDungeon/resourcepack/ultimatedungeon-shader-minimap-pack.zip` and copy its `assets/ultimatedungeon/` directory into the other plugin's resource pack. On 26.4, use the post effect in `shader_26_4/assets/ultimatedungeon/post_effect/minimap.json` in place of the base effect. In the examples below, use `#ifdef AFFECTED_BY_FOG_AND_LIGHT` on 26.4 to guard both the `#include` and the call, in the text shaders the client actually loads.
     2. Open the active `assets/minecraft/shaders/core/text.vsh` in the other pack, add the include before `void main()`, and call the minimap vertex hook at the top of `void main()`:
        ```glsl
        #include <ultimatedungeon:minimap_vertex.glsl>

        void main() {
        #if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
            if (udMinimapVertex()) {
                return;
            }
        #endif
            // ...keep the original vertex shader code...
        }
        ```
     3. Open the active `assets/minecraft/shaders/core/text.fsh` in the other pack and add the fragment hook in the same way:
        ```glsl
        #include <ultimatedungeon:minimap_fragment.glsl>

        void main() {
        #if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)
            if (udMinimapFragment()) {
                return;
            }
        #endif
            // ...keep the original fragment shader code...
        }
        ```
     4. Verify that the other shader does not conflict on `layout(location = 5)` or the same varyings, then repackage and distribute the merged resource pack (re-apply these snippets whenever the other plugin regenerates its pack).
   * **Option B: Switch to a shader-free mode (zero conflict)**
     If you prefer not to maintain shader merges, set `hud.minimap.preset` to `resource_pack` (uses bitmap fonts only and does not touch `.vsh` / `.fsh` shaders) or `unicode`.
5. Enter a dungeon. The map appears in the upper right without BossBar changes. `{dungeon_minimap}` returns an empty string in shader mode.

{% hint style="warning" %}
When switching from `resource_pack` to `shader`, stop distributing the old `ultimatedungeon-minimap-pack.zip`. Its transparent textures can still hide BossBar progress for the configured color.
{% endhint %}

## Set up the BossBar minimap

1. In `plugins/UltimateDungeon/config.yml`:
   ```yaml
   hud:
     minimap:
       enabled: true
       preset: resource_pack
       auto-generate-pack: true
       hidden-bar-color: green
       require-resource-pack: false
       position: top-right
       offset-x: 130
   ```
2. Restart or run `/dungeon admin minimap-pack` to generate `plugins/UltimateDungeon/resourcepack/ultimatedungeon-minimap-pack.zip`.
3. Distribute it through the server or proxy. Alternatively merge `assets/ultimatedungeon/` into the existing pack and, for a transparent progress bar, include `assets/minecraft/textures/gui/sprites/boss_bar/`.
4. Append `{dungeon_minimap}` to the profile's BossBar title. The built-in `mossdeep.yml` and `greyward.yml` already use `{lang:hud.bossbar}{dungeon_minimap}`. On a shared bar, the plugin measures the preceding title and keeps the map at a fixed offset as the title changes. For a separate bar, set its title to `{dungeon_minimap}` and its color to `GREEN` (matching `hidden-bar-color: green`). **Every bar of that color**, including other plugins' bars, becomes transparent. To keep all colors visible, set `hidden-bar-color: none` and regenerate the pack.
5. Players can tune the position for their resolution and GUI scale. Overrides persist across connections:
   * `/dungeon minimap offset` shows the personal and server values.
   * `/dungeon minimap offset <0~640>` sets the offset from screen center to the map's left edge in GUI pixels; larger values move it right in `top-right` mode.
   * `/dungeon minimap offset reset` restores the server default.

## Set up a text minimap

Set `preset: unicode`. No pack is required.

* `unicode-full-mode: compass` (default) shows one line, such as `[▲ N] N:■ E:▪ S:· W:? ◎▶NE`: facing, cardinal terrain, and extraction direction.
* `unicode-full-mode: grid` joins character-grid rows using `row-separator`.
* `{dungeon_minimap_row_0}` through `{dungeon_minimap_row_8}` return individual rows regardless of `unicode-full-mode`, for sidebars such as TAB or AnimatedScoreboard.

## Read the map

| Terrain | Appearance | Meaning |
| --- | --- | --- |
| Explored room | Warm gray, bright border | Entered but not fully cleared |
| Cleared room | Dark gray, dark border | Encounters cleared |
| Adjacent unexplored room | Translucent fill, dashed border | Connected to an explored room with fog enabled; more distant rooms stay hidden |
| Corridor | Narrow gray-brown strip | Visible once either endpoint has been explored |
| Waterway | Blue-green strip | Corridor with water, such as Greyward's sewers |
| Boss room | Dark red, bright red border | Room tag mapped to `boss` in `tag-tiles`, by default `arena` and `warden_sanctum` |
| Special or event room | Warm gold, gold border | `geode` tag or assigned random room event |
| Extraction room | Teal fill and bright cyan border | Objective complete, extraction has uses left |

| Icon | Meaning | Toggle |
| --- | --- | --- |
| White center arrow | Your position and facing | Always |
| Cyan / gray edge diamond | Direction to nearest available extraction outside the map; cyan means ready | Always |
| Cyan / gray ring | Extraction point or portal; gray means not ready or exhausted | Always |
| Red skull | Boss room | Always |
| Red X or doorway bar | Closed combat barrier, locked event room, or depth lock waiting for more clears | Always |
| White steps with triangle | Stairs, shaft, or height change, with direction | Always |
| Gold shield | Escort target | Always |
| Light-green silhouette | Living teammate on this floor | `overlays.teammates`, default `true` |
| Closed / open gold chest | Unopened or still contains items; disappears when emptied | `overlays.chests`, default `true` |
| Gold coin | Merchant / trade | `overlays.merchants`, default `true` |
| Gold `!` | Unfinished room event | `overlays.events`, default `true` |
| Purple diamond | Unharvested vein | `overlays.veins`, default `true` |
| Red dot | Room with surviving encounter mobs | `overlays.mobs`, default `false` |
| Warm gray `?` | Adjacent unexplored room | `overlays.fog-marks`, default `false` |

With `layout.floors`, only current-floor rooms and markers are shown. Otherwise the map filters vertically to ±`y-range` blocks (default ±18).

For [scattered cave profiles](../dungeons/profiles/scattered-caves.md#tune-loading-and-exploration), profiles can also override how undiscovered rooms appear via `navigation.minimap-undiscovered` (`DEFAULT`, `HIDDEN`, `SIGNAL`, or `OUTLINE`) and mark caves above or below the player with `navigation.show-height-indicator: true`.

## Configuration reference

```yaml
hud:
  minimap:
    enabled: true
    preset: shader
    unicode-full-mode: compass
    auto-generate-pack: true
    hidden-bar-color: green
    require-resource-pack: false
    position: top-right
    offset-x: 130
    radius: 7
    cell-blocks: 5
    y-range: 18
    fog-of-war: true
    overlays:
      chests: true
      events: true
      mobs: false
      merchants: true
      veins: true
      fog-marks: false
      teammates: true
    frame-prefix: ''
    frame-suffix: ''
    row-separator: ' &8| '
    row-prefixes: []
    tiles:
      void: '&8·'
      fog: '&8?'
      corridor: '&7▪'
      room: '&b■'
      cleared: '&a■'
      boss: '&c☠'
      geode: '&d◆'
      extract: '&3◎'
      extract-inactive: '&7◎'
      teammate: '&e●'
    tag-tiles:
      arena: boss
      warden_sanctum: boss
      geode: geode
    player-arrows:
      - '&f▲'
      - '&f◥'
      - '&f▶'
      - '&f◢'
      - '&f▼'
      - '&f◣'
      - '&f◀'
      - '&f◤'
    extraction-beacon: ' &b◎▶{dir}'
    extraction-beacon-inactive: ' &7◎▶{dir}'
```

| Key | Default | Values and effect |
| --- | --- | --- |
| `enabled` | `true` | Master switch |
| `preset` | `shader` | `shader`, `resource_pack`, or `unicode` |
| `unicode-full-mode` | `compass` | Unicode output: `compass` or `grid` |
| `auto-generate-pack` | `true` | Generate the ZIP in `resourcepack/` on startup; skip if the version matches |
| `hidden-bar-color` | `green` | Resource-pack only: transparent BossBar texture for `pink`, `blue`, `red`, `green`, `yellow`, `purple`, or `white`. Use `none` to preserve all colors. |
| `require-resource-pack` | `false` | Text modes only: wait for a successful pack-load report. Keep false for manual installation or proxy delivery. |
| `position` | `top-right` | Resource-pack only: `top-right`, `top-left` (`left`), `top-center` (`center`). |
| `offset-x` | `130` | Resource-pack only; `0–640` GUI pixels, overridable by players |
| `radius` | `7` | Sample radius in cells; 2D `5–8` (`7` gives 15×15), Unicode `2–4` (default `3`) |
| `cell-blocks` | `5` | World blocks per cell; 2D `2–8` (`5` with radius `7` gives 75×75 blocks), Unicode `4–32` (default `12`) |
| `y-range` | `18` | `6–64`; vertical window without explicit floors, ± this value |
| `fog-of-war` | `true` | When disabled, all built rooms are visible from the start |
| `tag-tiles` | See configuration above | Maps template tags in order to tile styles; `boss` and `geode` also highlight rooms and markers in 2D |
| `overlays.*` | See legend | Controls the seven optional marker types |

See [Global options](../dungeons/global-options.md) for the complete per-mode field reference.

## Commands and permissions

| Command | Permission | Behavior |
| --- | --- | --- |
| `/dungeon minimap offset [0~640\|reset]` | `ultimatedungeon.use` | Inspect, set, or reset the personal horizontal offset in `resource_pack` mode; shader mode stays in the upper right. |
| `/dungeon admin minimap-pack` | `ultimatedungeon.admin` | Regenerate the ZIP for the current preset. |
