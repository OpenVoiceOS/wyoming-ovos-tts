# Wyoming OVOS TTS Bridge
<!-- agent-hint
covers: what the server does and how to use it with Home Assistant
source: wyoming_ovos_tts/__main__.py, pyproject.toml
generated: no
verify: test $(grep -c -- '--plugin-name ovos-tts-plugin-espeakng' README.md) -ge 1 && grep -v '^verify:' README.md | grep -q 'wyoming-ovos-tts --uri tcp://0.0.0.0:7892 --plugin-name ovos-tts-plugin-espeakng' && grep -q '^wyoming-ovos-tts = ' pyproject.toml && for f in $(grep -o '(docs/[a-z_]*\.md)' README.md | tr -d '()'); do test -f $f || exit 1; done
see: docs/index.md
-->

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![Wyoming](https://img.shields.io/badge/wyoming-1.9+-blueviolet.svg)](https://github.com/OHF-voice/wyoming)
[![OVOS](https://img.shields.io/badge/OVOS-plugin--manager-ff69b4.svg)](https://github.com/OpenVoiceOS/ovos-plugin-manager)

Use any [OpenVoiceOS](https://openvoiceos.org) text-to-speech plugin as a
[Wyoming](https://github.com/OHF-voice/wyoming) server, for Home Assistant and other Wyoming
clients. The server has each voice that the plugin ships, and it streams audio sentence by
sentence.

## Home Assistant

These steps add a text-to-speech server to an Assist voice pipeline. You need Python 3.11 or later on
the computer that runs the server.

1. Install `espeak-ng`, for example with `sudo apt install espeak-ng`.

2. Install the server and a plugin:

   ```bash
   python3 -m venv ~/wyoming-ovos-tts
   . ~/wyoming-ovos-tts/bin/activate
   pip install --pre "wyoming-ovos-tts>=0.2.1a4" "ovos-tts-plugin-espeakng>=0.1.2a1"
   ```

3. Start the server:

   ```bash
   wyoming-ovos-tts --uri tcp://0.0.0.0:7892 --plugin-name ovos-tts-plugin-espeakng
   ```

   The server stops when you close the terminal.
   [ovos-wyoming-docker](https://github.com/OpenVoiceOS/ovos-wyoming-docker) runs the servers as
   services that start again by themselves.

4. In Home Assistant, open **Settings > Devices & services > Add integration > Wyoming
   Protocol**. In **Host**, give the address of the computer that runs the server. In **Port**,
   give `7892`.

5. Open **Settings > Voice assistants**, select **Add assistant**, and set the part below.
   Use one assistant for the three servers of a voice pipeline.

   **Text-to-speech**: `ovos-tts-plugin-espeakng`

A voice pipeline needs speech-to-text and text-to-speech, and a wake word for hands-free use:

| Part | Server | Plugin | Port |
| :--- | :--- | :--- | :--- |
| speech-to-text | [wyoming-ovos-stt](https://github.com/OpenVoiceOS/wyoming-ovos-stt#home-assistant) | `ovos-stt-plugin-fasterwhisper` | 7891 |
| wake word | [wyoming-ovos-wakeword](https://github.com/OpenVoiceOS/wyoming-ovos-wakeword#home-assistant) | `ovos-ww-plugin-precise-onnx` | 7893 |

Tested with Home Assistant 2026.12.3: it accepts the three servers, and recordings of "hey mycroft"
and "what time is it" go through wake word, speech-to-text and text-to-speech with these three
plugins. A microphone and a speaker are not tested.

[Home Assistant](docs/home_assistant.md) has the details and what to do when a step fails.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configuration](docs/configuration.md) | the command line, the plugin settings and the plugins |
| [Home Assistant](docs/home_assistant.md) | the integration, the assistant and troubleshooting |
| [Wyoming protocol](docs/protocol.md) | the one-shot and streaming flows |

## Related projects

- [ovos-wyoming-docker](https://github.com/OpenVoiceOS/ovos-wyoming-docker): compose services that run these servers in containers.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager): loads the OVOS plugins.

## Credits

[TigreGótico](https://tigregotico.pt) develops this project for [OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).
