# Configuration
<!-- agent-hint
covers: the command line flags and the plugin settings
source: wyoming_ovos_tts/__main__.py
generated: no
verify: diff <(grep -o 'add_argument("--[a-z-]*\|^ *"--[a-z-]*",' wyoming_ovos_tts/__main__.py | grep -o -- '--[a-z-]*' | sort) <(grep -o '^| `--[a-z-]*' docs/configuration.md | grep -o -- '--[a-z-]*' | sort)
see: home_assistant.md
-->

CLI flags configure the bridge itself. The **TTS plugin** is configured
through `mycroft.conf` (the standard OVOS config stack), read at startup.

## CLI

| Argument | Required | Default | Meaning |
| --- | --- | --- | --- |
| `--plugin-name` | Yes | none | OVOS TTS plugin module name (e.g. `ovos-tts-plugin-server`) |
| `--uri` | No | `stdio://` | `tcp://HOST:PORT`, `unix:///path`, or `stdio://` |
| `--samples-per-chunk` | No | `1024` | audio samples per Wyoming `AudioChunk` |
| `--no-streaming` | No | `False` | disable the streaming protocol (only `Synthesize`) |
| `--debug` | No | `False` | DEBUG-level logging |
| `--log-format` | No | `%(levelname)s:%(name)s:%(message)s` | Python log format |
| `--version` | No | none | print the version and exit |

`--no-streaming` also advertises `supports_synthesize_streaming=False` in `Info`.
Clients then fall back to the one-shot `Synthesize` flow.

## Plugin configuration

The bridge reads plugin settings from `mycroft.conf`, under `tts.<plugin-name>`. The
section key must match the value passed to `--plugin-name`:

```json
{
  "lang": "en-US",
  "tts": {
    "ovos-tts-plugin-espeakng": {
      "voice": "f3"
    },
    "ovos-tts-plugin-piper": {
      "voice": "en_US-lessac-medium"
    }
  }
}
```

The language of the configured voice comes from `tts.<plugin-name>.lang` if set,
otherwise from the top-level `lang`.

## Supported plugins

Any plugin that implements `TTS` from `ovos_plugin_manager.templates.tts` that writes WAV files. It does not start with a plugin that writes another format, such as MP3. For
example:

| Plugin | Plugin |
| :--- | :--- |
| `ovos-tts-plugin-espeakng` | `ovos-tts-plugin-piper` |
| `ovos-tts-plugin-server` | `ovos-tts-plugin-mimic` |
| `ovos-tts-plugin-nos` | `ovos-tts-plugin-SAM` |
| `ovos-tts-plugin-azure` | `ovos-tts-plugin-polly` |

Install the plugin in the same environment as the server. It is not a dependency of the server.

---
[Home](index.md) · [Home Assistant →](home_assistant.md)
