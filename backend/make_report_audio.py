"""Spoken questions for "Report a scam by voice", in Gnani Timbre voices (Kannada, Hindi, English).

The page asks each question out loud (frontend/audio/report/<question>-<lang>.mp3), so a person who cannot read
the screen easily can still answer. Each clip is synthesized ONCE and saved; existing files are skipped.

  python make_report_audio.py          # dry run: what would be made and what it would cost
  python make_report_audio.py --yes    # make the missing files (SPENDS CREDITS, about 3 per 1,000 chars)

Reads GNANI_API_KEY from the environment. Never prints it.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from budget import load_rates
from gnani_client import GnaniClient
from pipeline import speak_alert
from report import QUESTIONS

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "frontend" / "audio" / "report"
LANG_CODES = {"kn": "kn-IN", "hi": "hi-IN", "en": "en-IN"}


def spoken(text: str) -> str:
    """'3 pm' and the like are read naturally; 1930 is spaced so it is read digit by digit."""
    return text.replace("1930", "1 9 3 0")


def plan() -> list[tuple[str, str, str, Path]]:
    return [(q, lang, spoken(text), OUT / f"{q}-{lang}.mp3")
            for lang, qs in QUESTIONS.items() for q, text in qs.items() if not (OUT / f"{q}-{lang}.mp3").exists()]


def write_index() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(p.stem for p in OUT.glob("*.mp3"))
    (OUT / "index.json").write_text(json.dumps({"files": files}, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--yes", action="store_true", help="really call Gnani TTS (spends credits)")
    args = ap.parse_args()
    todo = plan()
    chars = sum(len(text) for _, _, text, _ in todo)
    rate = load_rates().get("tts_credits_per_1k_chars") or 0
    print(f"{len(todo)} question(s) to make, {chars} characters, about {chars * rate / 1000:.1f} credits")
    if not todo or not args.yes:
        write_index()
        if todo:
            print("Dry run. Add --yes to make them.")
        return 0
    client = GnaniClient()
    for q, lang, text, out in todo:
        audio, warning = speak_alert(client, text, LANG_CODES[lang])
        if audio is None:
            print(f"  {q} {lang}: skipped ({warning})")
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(audio)
        print(f"  {q} {lang}: {len(audio) // 1024} KB")
    write_index()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
