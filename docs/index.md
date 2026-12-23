# wyoming-ovos-tts documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z_0-9-]*\.md)' docs/index.md | grep -v README | tr -d '()' | sort -u)
see: ../README.md
-->

This bridge exposes any [OpenVoiceOS](https://openvoiceos.org) TTS plugin as a
[Wyoming protocol](https://github.com/OHF-voice/wyoming) server, for use with
Home Assistant, Rhasspy, and other Wyoming-compatible voice pipelines.

The bridge loads one OVOS `TTS` plugin (selected with `--plugin-name`), runs the
plugin's blocking `synth()` off the event loop, and streams the resulting audio
back as Wyoming `AudioChunk`s. It supports both the one-shot `Synthesize` flow and
the incremental `SynthesizeStart`/`Chunk`/`Stop` streaming flow.

## Quickstart

```bash
python3 -m venv ~/wyoming-ovos-tts
. ~/wyoming-ovos-tts/bin/activate
pip install --pre "wyoming-ovos-tts>=0.2.1a4" "ovos-tts-plugin-espeakng>=0.1.2a1"
```

```bash
wyoming-ovos-tts --uri tcp://0.0.0.0:7892 --plugin-name ovos-tts-plugin-espeakng
```

Add the server in Home Assistant with its host and port. See [Home Assistant](home_assistant.md).

## Pages

- **[Configuration](configuration.md)**: selecting a plugin, its `mycroft.conf`
  settings, and the streaming CLI flags.
- **[Home Assistant](home_assistant.md)**: adding the bridge as a Wyoming TTS
  service.
- **[Wyoming protocol](protocol.md)**: the non-streaming and streaming flows,
  and how sentences are segmented for low-latency streaming.

## Container image

The `Dockerfile` of this repository installs the server without a plugin. Add the plugin in an
image of your own, for example:

```bash
docker build -t wyoming-ovos-tts .
printf 'FROM wyoming-ovos-tts\nRUN apt-get update && apt-get install -y espeak-ng\nRUN pip install --no-cache-dir --pre ovos-tts-plugin-espeakng\n' \
  | docker build -t wyoming-ovos-tts-espeakng -
docker run --rm -p 7892:7892 wyoming-ovos-tts-espeakng \
  --uri tcp://0.0.0.0:7892 --plugin-name ovos-tts-plugin-espeakng
```

[ovos-wyoming-docker](https://github.com/OpenVoiceOS/ovos-wyoming-docker) builds such images
with compose.
