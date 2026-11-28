"""The spoken warnings of a live call, made ONCE and shipped with the app in voice_cache/.

A free host (Render) wipes its cache on every restart, so the first call in each language used to wait ~25 s
while Gnani Timbre made "suspicious", "likely scam" and "stop, don't say the numbers". With these files the
warnings are ready at once and cost nothing. They are found by the Gnani client's own content hash, so a changed
wording is simply made again (tests/test_warning_audio.py fails until this is rerun).

  python make_warning_audio.py          # dry run: which files are missing
  python make_warning_audio.py --yes    # make the missing ones (SPENDS CREDITS, a few for all 9; reuses .cache)

Reads GNANI_API_KEY from the environment. Never prints it.
"""
from __future__ import annotations

import argparse
import shutil
import sys

from alerts import GUARD_WARNINGS, alert_text, lang_key
from detector import Detection
from gnani_client import SHIPPED_VOICES, GnaniClient
from pipeline import ALERT_VOICES

LANGS = ("kn-IN", "hi-IN", "en-IN")
FORMAT = dict(container="wav", sample_rate=16000)        # as AlertPlayer.prepare asks for them


def warnings(lang: str) -> dict[str, str]:
    return {"medium": alert_text(lang, Detection(level="medium")), "high": alert_text(lang, Detection(level="high")),
            "guard": GUARD_WARNINGS[lang_key(lang)]}


def wanted(client: GnaniClient) -> list[tuple[str, str, str, str]]:
    """(lang, level, text, file name) for every warning, in the voice speak_alert tries first."""
    model, voice = ALERT_VOICES[0]
    out = []
    for lang in LANGS:
        for level, text in warnings(lang).items():
            f = client._cache_file("tts", text, lang, voice, model, "1.0", FORMAT["container"],
                                   str(FORMAT["sample_rate"]), ext=FORMAT["container"])
            out.append((lang, level, text, f.name))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    client = GnaniClient(offline=not a.yes)
    model, voice = ALERT_VOICES[0]
    SHIPPED_VOICES.mkdir(exist_ok=True)
    missing = 0
    for lang, level, text, name in wanted(client):
        dst = SHIPPED_VOICES / name
        if dst.exists():
            continue
        missing += 1
        if not a.yes:
            print(f"  missing {lang} {level}: {len(text)} chars")
            continue
        if not (client.cache_dir / name).exists():          # reuse a copy already made, else make it now
            client.synthesize(text, language=lang, voice=voice, model=model, **FORMAT)
        shutil.copyfile(client.cache_dir / name, dst)
        print(f"  {lang} {level}: {dst.name}")
    print(f"{missing} missing" + ("" if a.yes else " (dry run; --yes makes them)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
