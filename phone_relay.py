"""Kept for hosts set up before the backend/ folder existed (e.g. Render's start command `python phone_relay.py`).
Runs backend/phone_relay.py. Use `docker compose up` or `run.ps1` instead."""
import os
import runpy
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BACKEND))
os.chdir(BACKEND)
runpy.run_path(str(BACKEND / "phone_relay.py"), run_name="__main__")
