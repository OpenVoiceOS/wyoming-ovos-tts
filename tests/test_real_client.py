"""The server process, with OPM plugins, driven by the ``wyoming`` client.

The events are the ones of the text-to-speech entity of Home Assistant.
"""

import asyncio
import json
import socket
import subprocess
import sys

import pytest
from wyoming.audio import AudioChunk
from wyoming.client import AsyncTcpClient
from wyoming.info import Describe, Info
from wyoming.tts import (
    Synthesize,
    SynthesizeChunk,
    SynthesizeStart,
    SynthesizeStop,
    SynthesizeVoice,
)

CONFIG = {"lang": "en-US"}


async def synthesize(port, text, voice=None):
    """Audio of one Synthesize request, or the text of the error."""
    async with AsyncTcpClient("127.0.0.1", port, read_timeout=20) as client:
        await client.write_event(Synthesize(text=text, voice=voice).event())
        return await read_until(client, "audio-stop")


async def stream(port, chunks, voice=None):
    """Audio of one streaming request, or the text of the error."""
    async with AsyncTcpClient("127.0.0.1", port, read_timeout=20) as client:
        await client.write_event(SynthesizeStart(voice=voice).event())
        for chunk in chunks:
            await client.write_event(SynthesizeChunk(text=chunk).event())
        await client.write_event(Synthesize(text="".join(chunks), voice=voice).event())
        await client.write_event(SynthesizeStop().event())
        return await read_until(client, "synthesize-stopped")


async def read_until(client, last_type):
    audio = b""
    while True:
        event = await client.read_event()
        assert event is not None, "the server closed the connection"
        if event.type == "error":
            return event.data["text"]
        if event.type == last_type:
            return audio.decode()
        if AudioChunk.is_type(event.type):
            audio += AudioChunk.from_event(event).audio


async def test_request_without_a_voice_uses_the_configured_one(start_server):
    config = {"lang": "en-US", "tts": {"fake-tts": {"voice": "ryan"}}}
    port = start_server("--plugin-name", "fake-tts", config=config)
    assert await synthesize(port, "hello") == "[hello|None|ryan|1]"
    # Home Assistant stores the voice name; the plugin name is the default voice
    assert await synthesize(port, "bye", SynthesizeVoice(name="fake-tts")) == "[bye|None|ryan|1]"


async def test_voice_of_the_request_reaches_the_plugin(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    assert await synthesize(port, "a", SynthesizeVoice(name="en-US/ryan")) == "[a|en-US|ryan|1]"
    assert await synthesize(port, "b", SynthesizeVoice(name="en-gb-scotland/amy")) == "[b|en-gb-scotland|amy|1]"
    assert await synthesize(port, "c", SynthesizeVoice(name="pt-PT")) == "[c|pt-PT|default|1]"


async def test_language_of_the_request_selects_a_voice(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    assert await synthesize(port, "a", SynthesizeVoice(language="pt-pt")) == "[a|pt-PT|default|1]"
    assert await synthesize(port, "b", SynthesizeVoice(language="pt")) == "[b|pt-PT|default|1]"
    assert await synthesize(port, "c", SynthesizeVoice(language="en-GB")) == "[c|en-gb|amy|1]"
    # the configured voice wins in its own language
    assert await synthesize(port, "d", SynthesizeVoice(language="en")) == "[d|None|default|1]"


async def test_unknown_voice_is_an_error(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    assert "'../../x'" in await synthesize(port, "a", SynthesizeVoice(name="../../x"))
    assert "'zz'" in await synthesize(port, "a", SynthesizeVoice(language="zz"))
    assert "'nope'" in await stream(port, ["a"], SynthesizeVoice(name="nope"))


async def test_streaming_request(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    audio = await stream(port, ["Hello wor", "ld. Good", "bye now."], SynthesizeVoice(name="en-US/amy"))
    assert audio == "[Hello world.|en-US|amy|1][Goodbye now.|en-US|amy|1]"


async def test_no_streaming_ignores_the_stream_events(start_server):
    port = start_server("--plugin-name", "fake-tts", "--no-streaming", config=CONFIG)
    async with AsyncTcpClient("127.0.0.1", port, read_timeout=20) as client:
        await client.write_event(SynthesizeStart().event())
        await client.write_event(SynthesizeChunk(text="Hello world. Goodbye now.").event())
        await client.write_event(Synthesize(text="Hello world. Goodbye now.").event())
        await client.write_event(SynthesizeStop().event())
        await client.write_event(Describe().event())
        assert await read_until(client, "info") == "[Hello world. Goodbye now.|None|default|1]"


async def test_empty_text_ends_the_request(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    assert await synthesize(port, "") == ""
    assert await synthesize(port, " \n") == ""


async def test_plugin_error_reaches_the_client(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    assert await synthesize(port, "fail") == "the plugin failed"
    assert await synthesize(port, "hello") == "[hello|None|default|1]"


async def test_plugin_never_runs_twice_at_once(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    texts = ["same", "same", "same", "other"]
    results = await asyncio.gather(*(synthesize(port, text) for text in texts))
    assert results == [f"[{text}|None|default|1]" for text in texts]


@pytest.mark.parametrize("names", [("plain-tts", "en-US"), ("en-US", "plain-tts")])
async def test_configured_language_has_its_own_cache(start_server, names):
    config = {"lang": "en-US", "tts": {"plain-tts": {"lang": "pt-PT"}}}
    port = start_server("--plugin-name", "plain-tts", config=config)
    audio = {name: await synthesize(port, "hello", SynthesizeVoice(name=name)) for name in names}
    assert audio == {"plain-tts": "[hello|pt-PT|default|1]", "en-US": "[hello|en-US|default|1]"}


async def test_voice_of_a_language_is_not_the_configured_one(start_server):
    config = {"lang": "en-US", "tts": {"plain-tts": {"voice": "ryan"}}}
    port = start_server("--plugin-name", "plain-tts", config=config)
    assert await synthesize(port, "a", SynthesizeVoice(name="pt-PT")) == "[a|pt-PT|default|1]"
    assert await synthesize(port, "a") == "[a|en-US|ryan|1]"


@pytest.mark.parametrize("plugin,names", [
    ("fixed-tts", ["fixed-tts"]),
    ("lang-only-tts", ["lang-only-tts", "en-GB", "pt-PT"]),
])
async def test_info_offers_only_what_the_plugin_accepts(start_server, plugin, names):
    port = start_server("--plugin-name", plugin, config=CONFIG)
    assert [voice.name for voice in await offered_voices(port)] == names


async def offered_voices(port):
    async with AsyncTcpClient("127.0.0.1", port, read_timeout=20) as client:
        await client.write_event(Describe().event())
        return Info.from_event(await client.read_event()).tts[0].voices


async def test_info_offers_each_voice_in_its_language(start_server):
    port = start_server("--plugin-name", "fake-tts", config=CONFIG)
    assert [(v.name, v.description, v.languages) for v in await offered_voices(port)] == [
        ("fake-tts", "OVOS TTS Plugin: fake-tts", ["en-US"]),
        ("en-GB/amy", "amy", ["en-GB"]),
        ("en-gb-scotland/amy", "amy", ["en-GB"]),
        ("en-US/ryan", "Ryan", ["en-US"]),
        ("en-US/amy", "Amy", ["en-US"]),
        ("pt-PT", "fake-tts (pt-PT)", ["pt-PT"]),
    ]


def test_plugin_that_does_not_write_wav_stops_the_start(server_env):
    result = subprocess.run(
        [sys.executable, "-m", "wyoming_ovos_tts", "--uri", "tcp://127.0.0.1:1",
         "--plugin-name", "fake-mp3-tts"],
        capture_output=True, text=True, timeout=60, env=server_env(CONFIG),
    )
    assert result.returncode == 1
    assert result.stderr.splitlines()[-1] == (
        "fake-mp3-tts writes mp3 files. Wyoming carries raw audio: use a plugin that writes wav files."
    )


def test_stdio_carries_only_events(server_env):
    result = subprocess.run(
        [sys.executable, "-m", "wyoming_ovos_tts", "--plugin-name", "fake-tts"],
        input=b'{"type": "describe"}\n', capture_output=True, timeout=60, env=server_env(CONFIG),
    )
    header, _, data = result.stdout.partition(b"\n")
    assert json.loads(header)["type"] == "info"
    assert json.loads(data)["tts"][0]["name"] == "fake-tts"


def test_a_missing_plugin_stops_the_start_with_its_name(server_env):
    result = subprocess.run(
        [sys.executable, "-m", "wyoming_ovos_tts", "--uri", "tcp://127.0.0.1:1",
         "--plugin-name", "no-such-plugin"],
        capture_output=True, text=True, timeout=60, env=server_env(CONFIG),
    )
    assert result.returncode == 1
    assert result.stderr.splitlines()[-1].startswith(
        "The TTS plugin no-such-plugin is not installed. Installed: ")
    assert "fake-tts" in result.stderr.splitlines()[-1]


def test_a_port_in_use_stops_the_start_with_the_address(server_env):
    with socket.create_server(("127.0.0.1", 0)) as other:
        uri = f"tcp://127.0.0.1:{other.getsockname()[1]}"
        result = subprocess.run(
            [sys.executable, "-m", "wyoming_ovos_tts", "--plugin-name", "fake-tts", "--uri", uri],
            env=server_env(CONFIG), capture_output=True, text=True, timeout=60)
    assert result.returncode == 1
    assert result.stderr.splitlines()[-1].startswith(f"Cannot listen on {uri}: ")
    assert "Traceback" not in result.stderr


def test_an_address_of_another_computer_is_named_as_the_reason(server_env):
    result = subprocess.run(
        [sys.executable, "-m", "wyoming_ovos_tts", "--plugin-name", "fake-tts", "--uri", "tcp://192.0.2.1:17891"],
        env=server_env(CONFIG), capture_output=True, text=True, timeout=60)
    assert result.returncode == 1
    assert result.stderr.splitlines()[-1].startswith("Cannot listen on tcp://192.0.2.1:17891: could not bind")
