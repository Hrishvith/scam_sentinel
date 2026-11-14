"""The spoken warnings ship with the app, so a freshly started server (empty cache) needs no Gnani call to get them."""
import time
import wave
import io

import make_warning_audio as m
from gnani_client import SHIPPED_VOICES, GnaniClient
from live import AlertPlayer


def test_every_warning_in_every_language_is_shipped():
    client = GnaniClient(offline=True)
    for lang, level, text, name in m.wanted(client):
        f = SHIPPED_VOICES / name
        assert f.exists(), f"{lang} {level} changed or missing: run python make_warning_audio.py --yes"
        with wave.open(io.BytesIO(f.read_bytes())) as w:
            assert w.getframerate() == 16000 and w.getnframes() / 16000 > 1.0, (lang, level)


def test_a_fresh_server_has_all_warnings_at_once_without_gnani(tmp_path):
    for lang in m.LANGS:
        client = GnaniClient(offline=True, cache_dir=tmp_path / lang)   # empty cache, and any API call would fail
        player = AlertPlayer(client, lang, guard=True)
        t0 = time.monotonic()
        problems = player.prepare()
        assert problems == [] and set(player.audio) == {"medium", "high", "guard"}, (lang, problems)
        assert time.monotonic() - t0 < 1.0, lang
        assert client.stats["tts_calls"] == 0
