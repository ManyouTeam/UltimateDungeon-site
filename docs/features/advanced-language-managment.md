# 🌏 Advanced language management

## Default language

Set the default language in `config.yml`:

```yaml
config-files:
  language: en_US
  per-player-language: true
```

Use the language filename without its extension. All language files go in `languages/`. To add a language, copy `en_US.yml` and rename it to the appropriate locale, such as `zh_CN.yml`.

## Per-player language

Enable `per-player-language` in `config.yml` to select text from each player's client locale. Install the corresponding language files on the server first. Missing locales fall back to the default language.

{% file src="../.gitbook/assets/QQ202613-144954.mp4" %}

## Language placeholders

Use `{lang:<langKey>}` in plugin messages to display localized text. Add custom strings under `override-lang` in each language file as `ID: text`:

```yaml
# Added content
override-lang:
  # This means menu-title it's language key.
  menu-title: 'Dungeon Menu'
```

The Chinese locale defines the same key with its own translation:

```yaml
# Added content
override-lang:
  # This means menu-title it's language key.
  menu-title: 'Dungeon Menu'
```

Use `{lang:menu-title}` where that text should appear.

In `config.yml` you can also use `{lang}` by itself. The key in the language file then matches the configuration path.

In `config.yml`:

```yaml
placeholder:
  # Premium version only
  compare:
    up: '{lang}'
    down: '{lang}'
    same: '{lang}'
```

In each language file:

```yaml
override-lang:
  placeholder:
    compare:
      up: '↑'
      down: '↓'
      same: '-'
```

If the string is absent from the player's language file, the plugin checks the default language file. If neither file defines it, the placeholder is left unresolved.

## Advanced messages

For ordinary text, enter the message directly, with [color codes](color-code.md) if needed. Advanced messages can also send action bars, titles, boss bars, and sounds. Color codes, including MiniMessage, still work.

### Plain text

```yaml
welcome: 'Welcome to the server!'
```

### Chat

```yaml
welcome: '[message]&aWelcome![/message]'
```

### Title

<pre class="language-yaml"><code class="lang-yaml"><strong>welcome: '[title=20,60,20]&#x26;6Welcome;;&#x26;eThis is sub title[/title]'
</strong># Format: [title=fadeIn,Stay,fadeOut]title;;subTitle[/title]
</code></pre>

### Chat and title together

Combine message types in one value:

```yaml
welcome: '[message]&aGood day![/message][title=20,60,20]&6Welcome;;&eThis is sub title[/title]'
```

### Action bar

```yaml
welcome: '[actionbar]&7Please wait...[/actionbar]'
```

### Boss bar (early testing)

```yaml
welcome: '[bossbar=GREEN,SOLID,1.0]&aHappy Today[/bossbar]'
```

### Sound

```yaml
welcome: '[sound=ENTITY_EXPERIENCE_ORB_PICKUP,1,1][/sound][sound=ENTITY_PLAYER_LEVELUP,1,1][/sound]'
```
