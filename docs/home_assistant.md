# Home Assistant integration
<!-- agent-hint
covers: how to add the server to Home Assistant, use it in an assistant, and what to do when it fails
source: wyoming_ovos_tts/__main__.py
generated: no
verify: grep -v '^verify:' docs/home_assistant.md | grep -q 'wyoming-ovos-tts --uri tcp://0.0.0.0:7892 --plugin-name ovos-tts-plugin-espeakng' && grep -q '"--uri"' wyoming_ovos_tts/__main__.py
see: protocol.md
-->

Home Assistant talks to the server through its
[Wyoming integration](https://www.home-assistant.io/integrations/wyoming/).

## Add the service

1. Start the server on a TCP address that Home Assistant can reach, see the
   [README](../README.md#home-assistant) for the installation:

   ```bash
   wyoming-ovos-tts --uri tcp://0.0.0.0:7892 --plugin-name ovos-tts-plugin-espeakng
   ```

2. In Home Assistant, open **Settings > Devices & services > Add integration > Wyoming
   Protocol**, and give the host and the port (`7892`). A Home Assistant container that uses
   the network of its host reaches a server on the same computer at `127.0.0.1`.

The server does not announce itself, so add it by host and port.

## Use it in an assistant

Open **Settings > Voice assistants** and select **Add assistant**. Set the **Conversation
agent**, for example *Home Assistant*, and the **Language**. Then set:

- **Text-to-speech**: `ovos-tts-plugin-espeakng`

Press **Create**. The other parts of the pipeline are in the same dialog.

## Notes

- Select the voice and the language in the assistant dialog.
- The server streams each complete sentence as soon as it has it, which shortens the wait for
  long answers. `--no-streaming` turns this off, see [protocol](protocol.md).
- Run one process for each plugin and port.
- `ovos-tts-plugin-server` sends the text to an OVOS TTS server, a public one unless you set
  `host` in its settings.

## Troubleshooting

| What you see | Cause | What to do |
| :--- | :--- | :--- |
| Home Assistant cannot connect | the server does not listen on an address that Home Assistant reaches | use `tcp://0.0.0.0:7892` and check the firewall |
| the server stops with `Cannot listen on tcp://0.0.0.0:7892` | the text after the address says it: another program uses the port, or the address is not one of this computer | stop that program or use another port here and in Home Assistant, or use `0.0.0.0` as the address |
| the assistant answers without sound | the server stopped | start the server again. Home Assistant connects to it at the next request |
| the server stops with `The TTS plugin <name> is not installed` | the plugin is not installed for the server | run `pip install` in the environment of the server |
| the server stops with a message about the file format | the plugin does not write WAV files | use a plugin that writes WAV files |
| the plugin fails with `espeak-ng` not found | the program is not installed | install `espeak-ng` |

---
[← Configuration](configuration.md) · [Home](index.md) · [Wyoming protocol →](protocol.md)
