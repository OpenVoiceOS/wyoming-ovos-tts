"""The voices of an OVOS TTS plugin, as Wyoming clients see them."""

import inspect
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ovos_plugin_manager.templates.tts import TTS
from ovos_plugin_manager.utils import PluginConfigTypes
from ovos_plugin_manager.utils.config import load_plugin_configs
from wyoming.tts import SynthesizeVoice


@dataclass(frozen=True)
class Voice:
    name: str
    description: str
    language: str
    synth_kwargs: Dict[str, Any] = field(default_factory=dict)


def list_voices(plugin_name: str, tts: TTS, config: dict, default_language: str) -> List[Voice]:
    """The configured voice, the voices that the plugin ships, and one voice for each other language.

    Home Assistant sends the name of a voice and never the language, so each name stands for
    one language. The configured voice comes first and has the name of the plugin.

    ``config`` is the configuration of the plugin and ``default_language`` its language.
    """
    languages = {lang.lower(): lang for lang in tts.available_languages or [default_language]}
    default_language = languages.get(default_language.lower(), default_language)
    # without the language of the plugin, OPM stores the audio under the language of the system
    configured = {"lang": tts.lang} if config.get("lang") else {}
    voices = {plugin_name: Voice(plugin_name, f"OVOS TTS Plugin: {plugin_name}",
                                 default_language, configured)}

    # OPM drops the arguments that get_tts() does not name
    accepted = inspect.signature(tts.get_tts).parameters
    configs = {}
    if "voice" in accepted:
        configs = load_plugin_configs(plugin_name, PluginConfigTypes.TTS) or {}
    for lang, lang_configs in sorted(configs.items()):
        lang = languages.get(lang.lower(), lang)
        for shipped in sorted(lang_configs, key=lambda c: _meta(c, "priority", 60)):
            if not shipped.get("voice"):
                continue
            # the dialects of a language can share the name of a voice
            dialect = shipped.get("lang", lang)
            name = f"{lang if dialect.lower() == lang.lower() else dialect}/{shipped['voice']}"
            voices.setdefault(name, Voice(
                name, _meta(shipped, "display_name", shipped["voice"]), lang,
                {"lang": dialect, "voice": shipped["voice"]}))

    if "lang" not in accepted:
        return list(voices.values())
    covered = {voice.language.lower() for voice in voices.values()}
    for key, lang in sorted(languages.items()):
        if key not in covered:
            # "default" is the voice of OPM for no voice; else it adds the configured one
            voices[lang] = Voice(lang, f"{plugin_name} ({lang})", lang,
                                 {"lang": lang, "voice": "default"})
    return list(voices.values())


def _meta(config: dict, key: str, default: Any) -> Any:
    """Older plugins keep the voice metadata at the top level of the config."""
    return config.get("meta", {}).get(key, config.get(key, default))


def select_voice(voices: List[Voice], requested: Optional[SynthesizeVoice]) -> Voice:
    """Voice for a request: by name, else by language, else the configured one."""
    default = voices[0]
    if requested is None:
        return default
    if requested.name and requested.name != default.name:
        for voice in voices:
            if voice.name == requested.name:
                return voice
        raise ValueError(f"unknown voice {requested.name!r}")
    if requested.language:
        wanted = requested.language.lower()
        for voice in voices:
            if voice.language.lower() == wanted:
                return voice
        for voice in voices:
            if voice.language.lower().split("-")[0] == wanted.split("-")[0]:
                return voice
        raise ValueError(f"no voice for language {requested.language!r}")
    return default
