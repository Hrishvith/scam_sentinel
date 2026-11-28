"""Starts without any secret key (the hackathon rule: `docker compose up` with no .env shows the main screen).
Free features work; only live listening needs GNANI_API_KEY, and it says "key not set" instead of crashing."""
import asyncio
import json
import os

from aiohttp.test_utils import TestClient, TestServer

import gnani_client
import phone_relay
from phone_relay import KEY_NOT_SET, PublicQuota, Relay

KEY = "link-key"


def run(body, public=None):
    async def main():
        relay = Relay(None, key=KEY, lang="en-IN", save_dir=None, public=public)
        async with TestClient(TestServer(relay.app())) as http:
            return await body(http)
    return asyncio.run(main())


def test_the_site_starts_and_the_free_pages_work_without_a_gnani_key():
    async def body(http):
        for path in ("/", "/practice", "/scams", "/guardian", "/practice.json", "/scams.json", "/theme.css"):
            assert (await http.get(path)).status == 200, path
        check = await http.post("/api/check", json={"text": "tell me the OTP to unblock your account", "lang": "en-IN"})
        assert (await check.json())["level"] != "low"                 # Practice: the real detector, no Gnani
        demo = await (await http.get("/api/guardian-demo?lang=kn-IN")).json()
        assert any(e.get("msg", {}).get("level") == "high" for e in demo["events"])   # family alarm demo rings
    run(body)


def test_live_listening_says_key_not_set():
    async def body(http):
        for query in ("", f"?key={KEY}"):                             # with or without the private link key
            info = await (await http.get(f"/info{query}")).json()
            assert info["gnani_key"] is False and info["langs"]
        ws = await http.ws_connect(f"/ws/call?role=listener&lang=kn-IN&key={KEY}")
        msg = json.loads((await ws.receive()).data)
        assert msg == {"type": "error", "message": KEY_NOT_SET} and "key not set" in KEY_NOT_SET
    run(body, public=PublicQuota(5, 60, 0.01))


def test_the_call_page_explains_key_not_set_in_all_three_languages():
    page = (phone_relay.WEB / "call.html").read_text(encoding="utf-8")
    assert page.count("nogkey:") == 3 and page.count("glocked:") == 3     # English, Kannada, Hindi
    assert "info.gnani_key === false" in page


def test_main_does_not_stop_without_a_key(monkeypatch):
    monkeypatch.delenv("GNANI_API_KEY", raising=False)
    started = {}
    monkeypatch.setattr(phone_relay.web, "run_app", lambda app, **kw: started.update(kw))
    phone_relay.main(["--port", "8799"])
    assert started["port"] == 8799


def test_the_env_example_placeholder_is_not_treated_as_a_key(monkeypatch):
    monkeypatch.setenv("GNANI_API_KEY", "your-gnani-api-key")
    monkeypatch.setenv("EVON_API_KEY", "real-looking-key")
    gnani_client._drop_placeholder_keys()
    assert "GNANI_API_KEY" not in os.environ and os.environ["EVON_API_KEY"] == "real-looking-key"


def test_every_variable_the_code_reads_is_listed_in_env_example():
    import re
    from pathlib import Path
    backend = Path(gnani_client.__file__).resolve().parent
    code = "".join(p.read_text(encoding="utf-8") for p in backend.glob("*.py"))
    used = set(re.findall(r'os\.(?:getenv|environ\.get)\("([A-Z_]+)"', code)) | set(re.findall(r'environ\["([A-Z_]+)"\]', code))
    listed = (backend.parent / ".env.example").read_text(encoding="utf-8")
    assert used and not [v for v in used if f"{v}=" not in listed]
