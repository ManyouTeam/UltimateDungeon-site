# 💬 Dungeon and party chat

UltimateDungeon includes a dedicated chat system for dungeon runs and parties (**enabled by default**; an existing `instances.chat.enabled: false` in `config.yml` still disables it). It keeps team communication private without cluttering public chat or conflicting with third-party chat plugins.

* **Run chat:** During a run, all online members of that run—including downed and spectating players—can communicate in a channel isolated from other runs and public chat.
* **Party chat:** When `allow-party-outside-run` is enabled, grouped players outside a run (at least two online members) can also use a private party channel.
* **Velocity clusters:** Lobby party chat runs locally on the entry server and run chat runs locally on the worker hosting that instance, with no proxy forwarding required.

---

## Commands and quick prefixes

| Usage | Description |
| :--- | :--- |
| `/dungeon chat` (alias `/dungeon c`) | Switch between your active private channel (run or party) and public chat. |
| `/dungeon chat <message>` or `@message` | Send one run or party message without changing your current channel. Prefixes apply only when a private channel is available; use the command if you are unsure so you do not send to public chat by mistake. |
| `!message` | Send one public message while in a private channel (unavailable to ordinary players in `isolated` runs). |
| `/dungeon chat mute-global` | Toggle hiding public chat from players outside your current run. System announcements and third-party broadcasts that bypass the server chat event are unaffected. |
| `/dungeon admin chatspy` | Toggle live run-chat monitoring on your current server (requires `ultimatedungeon.admin.chatspy`). |

---

## Configuration and profile overrides

### 1. Global defaults (`config.yml`)

Configure global defaults under `instances.chat` in `config.yml` (enabled by default; set `enabled: false` to disable globally):

```yaml
instances:
  chat:
    enabled: true
    # toggle | isolated | opt_in
    mode: toggle
    auto-join: true
    hide-external-chat: false
    allow-party-outside-run: true
    # Set a prefix to '' to disable it.
    dungeon-prefix: '@'
    global-prefix: '!'
    format: '&#98FB98[Dungeon] &7[{room}] &f{player}&7: &f{message}'
    spectator-format: '&#98FB98[Dungeon] &8[Spectator] &7{player}: &7{message}'
    party-format: '&#87CEFA[Party] &f{player}&7: &f{message}'
    log-to-console: true
    cooldown-ms: 500
```

### 2. Profile overrides (`profiles/<id>.yml`)

Any profile can override individual settings under a top-level `chat:` section (for example, enabling isolated chat for a single story dungeon; reloaded profile settings apply to new runs):

```yaml
chat:
  enabled: true
  mode: isolated
  hide-external-chat: true
```

### 3. Field reference

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enabled` | Boolean | `true` | Enables run and party chat. |
| `mode` | String | `toggle` | Channel mode:<br>• `toggle`: players can switch freely; initial channel uses `auto-join`<br>• `opt_in`: always starts in public chat<br>• `isolated`: forces run chat inside the dungeon |
| `auto-join` | Boolean | `true` | Used by `toggle` mode; automatically switches players into run chat on entry and restores public chat on exit. |
| `hide-external-chat` | Boolean | `false` | Whether public chat from outside the run is hidden by default while inside a dungeon. |
| `allow-party-outside-run` | Boolean | `true` | Allows party chat outside a run when at least two party members are online. |
| `dungeon-prefix` | String | `'@'` | Prefix to send one private message from public chat. Set to `''` to disable. Must not contain whitespace, start with `/`, or overlap with `global-prefix`. |
| `global-prefix` | String | `'!'` | Prefix to send one public message from a private channel. Set to `''` to disable. Same validation rules apply. |
| `format` | String | See example above | Message format for active and downed run members (**must include `{message}`**). |
| `spectator-format` | String | See example above | Message format for spectating run members (**must include `{message}`**). |
| `party-format` | String | See example above | Message format for party chat outside a run (**must include `{message}`**). |
| `log-to-console` | Boolean | `true` | Logs chat audit lines to the server console. Setting `false` disables UltimateDungeon's audit output (server or third-party command logs may still record `/dungeon chat <message>`). |
| `cooldown-ms` | Integer | `500` | Per-player send cooldown in milliseconds (`>= 0`; `0` disables the cooldown). |

---

## Formats and placeholders

`format`, `spectator-format`, and `party-format` support these placeholders:

| Placeholder | Description |
| :--- | :--- |
| `{player}` | Sender's username |
| `{message}` | Message body (up to 256 code points; control characters are replaced with spaces) |
| `{room}` | Sender's current room display name from `room-names` (empty in party chat) |
| `{floor}` | Sender's current floor display name in layered dungeons (empty otherwise) |
| `{role}` | `Leader`, `Member`, or `Spectator` |
| `{profile}` | Active profile ID (`party` in party chat) |
| `{run}` | Active run UUID (party leader UUID in party chat) |

{% hint style="info" %}
**Colors and formatting safety**
Only players with `ultimatedungeon.chat.color` can use `&0`–`&f` and `&#RRGGBB` color codes in their messages. MiniMessage tags in player message text are never parsed.
{% endhint %}

---

## Permissions and developer API

| Permission | Default | Grants |
| :--- | :--- | :--- |
| `ultimatedungeon.chat` | Inherited from `ultimatedungeon.use` | Send messages to run and party channels and switch channels |
| `ultimatedungeon.chat.bypass` | `false` | Use public chat in `isolated` runs and receive external public chat |
| `ultimatedungeon.chat.color` | `false` | Use `&0`–`&f` and `&#RRGGBB` colors in run and party chat |
| `ultimatedungeon.admin.chatspy` | Inherited from `ultimatedungeon.admin` | Monitor run chat on the current server with `/dungeon admin chatspy` |

* **Developer API:** Plugins can listen for the synchronous, cancellable [`DungeonChatEvent`](../develop/events.md). Cancelling it stops delivery, ChatSpy output, and console logging for that message; listeners can also replace the message text or narrow the recipient set (adding players from outside the run has no effect).
