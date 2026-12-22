"""OPM TTS plugins whose audio frames spell the call they received."""

import time
import wave

from ovos_plugin_manager.templates.tts import TTS
from ovos_utils import classproperty
from ovos_utils.log import LOG

FakeTTSConfig = {
    "en-US": [
        {"voice": "amy", "meta": {"display_name": "Amy", "priority": 50}},
        {"voice": "ryan", "meta": {"display_name": "Ryan", "priority": 40}},
    ],
    # the "lang" of a voice is the value for the plugin, as in the espeak-ng plugin
    "en-GB": [{"voice": "amy", "lang": "en-gb"}, {"voice": "amy", "lang": "en-gb-scotland"}],
}


class FakeTTS(TTS):
    active = 0

    def __init__(self, config=None):
        super().__init__(config, audio_ext="wav")
        LOG.info("the OVOS logger writes to stdout")

    def get_tts(self, sentence, wav_file, lang=None, voice=None):
        if "fail" in sentence:
            raise ConnectionRefusedError("the plugin failed")
        self.active += 1
        with wave.open(wav_file, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(1)
            wav.setframerate(16000)
            time.sleep(0.2)
            wav.writeframes(f"[{sentence}|{lang}|{voice}|{self.active}]".encode())
        self.active -= 1
        return wav_file, None

    @classproperty
    def available_languages(cls):
        return {"en-US", "en-GB", "pt-PT"}


class PlainTTS(FakeTTS):
    """Ships no voice configuration, and reads the text in ``self.lang`` by default."""

    def get_tts(self, sentence, wav_file, lang=None, voice=None):
        return super().get_tts(sentence, wav_file, lang or self.lang, voice)


class FixedTTS(FakeTTS):
    """Has no choice of voice or language, as the Azure plugin."""

    def get_tts(self, sentence, wav_file):
        return super().get_tts(sentence, wav_file, self.lang, self.voice)


class LangOnlyTTS(FakeTTS):
    def get_tts(self, sentence, wav_file, lang=None):
        return super().get_tts(sentence, wav_file, lang)


class FakeMP3TTS(FakeTTS):
    def __init__(self, config=None):
        super().__init__(config)
        self.audio_ext = "mp3"
