"""The voices of an OVOS TTS plugin, as Wyoming clients see them."""

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from ovos_plugin_manager.utils import PluginConfigTypes
from ovos_plugin_manager.utils.config import load_plugin_configs
from wyoming.tts import SynthesizeVoice


@dataclass(frozen=True)
class Voice:
    name: str
    description: str
    language: str
    synth_kwargs: Dict[str, Any] = field(default_factory=dict)


def list_voices(plugin_name: str, languages: Iterable[str], default_language: str) -> List[Voice]:
    """The configured voice, the voices that the plugin ships, and one voice for each other language.

    Home Assistant sends the name of a voice and never the language, so each name stands for
    one language. The configured voice comes first and has the name of the plugin.
    """
    languages = {lang.lower(): lang for lang in languages}
    default_language = languages.get(default_language.lower(), default_language)
    voices = {plugin_name: Voice(plugin_name, f"OVOS TTS Plugin: {plugin_name}", default_language)}

    configs = load_plugin_configs(plugin_name, PluginConfigTypes.TTS) or {}
    for lang, lang_configs in sorted(configs.items()):
        lang = languages.get(lang.lower(), lang)
        for config in sorted(lang_configs, key=lambda c: _meta(c, "priority", 60)):
            if not config.get("voice"):
                continue
            name = f"{lang}/{config['voice']}"
            voices.setdefault(name, Voice(
                name, _meta(config, "display_name", config["voice"]), lang,
                {"lang": config.get("lang", lang), "voice": config["voice"]}))

    covered = {voice.language.lower() for voice in voices.values()}
    for key, lang in sorted(languages.items()):
        if key not in covered:
            voices[lang] = Voice(lang, f"{plugin_name} ({lang})", lang, {"lang": lang})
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
