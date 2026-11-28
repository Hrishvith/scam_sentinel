"""Report a scam by voice: details picked out of spoken answers in Kannada, Hindi and English, only the missing
ones asked again, a complaint at the end. No network, no credits (speech recognition is faked)."""
import asyncio
import io
import json
import wave

import pytest
from aiohttp.test_utils import TestClient, TestServer

import report as r
from phone_relay import KEY_NOT_SET, WEB, Relay, ReportQuota


# ---- picking the details out of what people say ------------------------------------------------------------

@pytest.mark.parametrize("text, phone", [
    ("98450 12345", "9845012345"),
    ("+91 98450-12345", "9845012345"),
    ("09845012345", "9845012345"),
    ("nine eight four five zero one two three four five", "9845012345"),
    ("ಒಂಬತ್ತು ಎಂಟು ನಾಲ್ಕು ಐದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು", "9845012345"),
    ("नौ आठ चार पांच शून्य एक दो तीन चार पांच", "9845012345"),
    ("೯೮೪೫೦ ೧೨೩೪೫", "9845012345"),                         # Kannada numerals
    ("he called from 70221 33445 and said", "7022133445"),
])
def test_the_scammers_number_in_any_form(text, phone):
    assert r.find_phone(text) == phone


def test_short_numbers_are_not_phone_numbers():
    assert r.find_phone("call 1930") is None and r.find_phone("the OTP was 4 5 6 7") is None


@pytest.mark.parametrize("text, asked, amount", [
    ("I sent 25,000 rupees", False, 25000),
    ("₹5000 went", False, 5000),
    ("5 thousand", False, 5000),
    ("ಐದು ಸಾವಿರ ರೂಪಾಯಿ ಹೋಯಿತು", False, 5000),
    ("2 लाख भेजे", False, 200000),
    ("1.5 lakh", False, 150000),
    ("12000", True, 12000),                                  # a bare number counts only as an answer about money
    ("12000", False, None),
    ("98450 12345", True, None),                             # a phone number is never rupees
    ("today at 3 pm", True, None),
])
def test_the_amount_lost(text, asked, amount):
    assert r.find_amount(text, asked=asked) == amount


@pytest.mark.parametrize("text, how", [
    ("I paid by Google Pay", "Google Pay"), ("ಫೋನ್‌ಪೇ ಮೂಲಕ ಕಳುಹಿಸಿದೆ", "PhonePe"), ("यूपीआई से भेजा", "UPI"),
    ("he asked for my card number and CVV", "Card"), ("transferred to a safe account", "Bank transfer"),
])
def test_how_the_money_went(text, how):
    assert r.find_payment(text) == how


def test_when_it_happened():
    assert r.find_when("yesterday at 4 pm") == "yesterday 4 pm"
    assert r.find_when("ನಿನ್ನೆ ಸಂಜೆ") == "ನಿನ್ನೆ"
    assert r.find_when("आज सुबह 10 बजे") == "आज 10 बजे"
    assert r.find_when("on 27/11") == "27/11"


# ---- the conversation ---------------------------------------------------------------------------------------

def test_one_full_answer_fills_several_fields_and_only_the_rest_is_asked():
    out = r.step(None, "A man said he is cyber crime police, there is an arrest warrant. I sent 25,000 rupees "
                       "by Google Pay yesterday at 4 pm", "what", "en-IN")
    rep = out["report"]
    assert rep["amount"] == 25000 and rep["paid_how"] == "Google Pay" and rep["when"] == "yesterday 4 pm"
    assert rep["scam_type"] == "digital_arrest"
    assert out["next"] == "phone"                            # the only detail still missing
    out = r.step(rep, "98450 12345", "phone", "en-IN")
    assert out["next"] == "check" and "Fake police" in out["complaint"] and "₹25,000" in out["complaint"]
    assert "9845012345" in out["complaint"]


def test_kannada_conversation_end_to_end():
    out = r.step(None, "ಬ್ಯಾಂಕಿನಿಂದ ಕರೆ ಮಾಡಿ ಕೆವೈಸಿ ಅಪ್‌ಡೇಟ್ ಎಂದು ಒ ಟಿ ಪಿ ಕೇಳಿದರು, ನಾನು ಹೇಳಿದೆ", "what", "kn-IN")
    assert out["next"] == "phone" and out["question"] == r.QUESTIONS["kn"]["phone"]
    out = r.step(out["report"], "ಒಂಬತ್ತು ಎಂಟು ನಾಲ್ಕು ಐದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು", "phone", "kn-IN")
    out = r.step(out["report"], "ಹತ್ತು ಸಾವಿರ", "amount", "kn-IN")   # not understood: kept as said, not asked again
    assert out["report"]["amount"] == "ಹತ್ತು ಸಾವಿರ" and out["next"] == "paid_how"
    out = r.step(out["report"], "ಯುಪಿಐ", "paid_how", "kn-IN")
    out = r.step(out["report"], "ಇಂದು ಬೆಳಿಗ್ಗೆ", "when", "kn-IN")
    assert out["next"] == "check"
    labels = [row["label"] for row in out["summary"]]
    assert labels[0] == "ಮೋಸದ ಬಗೆ" and "ಕರೆ ಮಾಡಿದವರ ನಂಬರ್" in labels
    assert "in my own words, Kannada" in out["complaint"]


@pytest.mark.parametrize("text, lang", [
    ("ನಿನ್ನೆ ಸಂಜೆ ಪೊಲೀಸರೆಂದು ಕರೆ ಮಾಡಿದರು, ಫೋನ್ ಪೇ ಮೂಲಕ ₹5,000 ಕಳುಹಿಸಿದೆ", "kn"),   # inflected: ಪೊಲೀಸರೆಂದು
    ("ಪೊಲೀಸರು ಕರೆ ಮಾಡಿ ಹಣ ಕಳುಹಿಸಿ ಎಂದರು", "kn"),
    ("पुलिस बनकर कॉल किया, पैसे भेजो बोला", "hi"),
    ("someone from the police said send 5000 rupees", "en"),
])
def test_police_asking_for_money_is_named_fake_police(text, lang):
    out = r.step(None, text, "what", f"{lang}-IN")
    assert out["report"]["scam_type"] == "digital_arrest"
    assert out["summary"][0]["value"] == {"kn": "ನಕಲಿ ಪೊಲೀಸ್ / ಡಿಜಿಟಲ್ ಅರೆಸ್ಟ್", "hi": "नकली पुलिस / डिजिटल अरेस्ट",
                                          "en": "Fake police / digital arrest"}[lang]


def test_real_police_safety_advice_is_still_quiet():
    from detector import detect_rules
    assert detect_rules("ಪೊಲೀಸರು ಹೇಳಿದ್ದಾರೆ ಯಾರಿಗೂ ಒಟಿಪಿ ಹೇಳಬೇಡಿ").level == "low"


def test_hindi_no_money_lost_skips_the_payment_question():
    out = r.step({"what": "x", "phone": "9845012345"}, "नहीं, पैसे नहीं गए", "amount", "hi-IN")
    assert out["report"]["amount"] == 0 and out["next"] == "when"
    rows = {row["field"]: row["value"] for row in out["summary"]}
    assert rows["amount"] == "पैसे नहीं गए" and "paid_how" not in rows


def test_dont_know_is_accepted_and_not_asked_again():
    out = r.step({"what": "x"}, "I don't know the number", "phone", "en-IN")
    assert out["report"]["phone"] == "?" and out["next"] == "amount"
    assert {row["field"]: row["value"] for row in out["summary"]}["phone"] == "Not known"


def test_every_question_and_label_exists_in_all_three_languages():
    for table in (r.QUESTIONS, r.LABELS):
        keys = {lang: set(v) for lang, v in table.items()}
        assert keys["kn"] == keys["hi"] == keys["en"]
    assert set(r.QUESTIONS["en"]) == set(r.FIELDS) | {"check"}


def test_indian_rupee_grouping():
    assert (r.rupees(999), r.rupees(25000), r.rupees(250000), r.rupees(12345678)) == \
           ("₹999", "₹25,000", "₹2,50,000", "₹1,23,45,678")


def test_every_spoken_question_has_its_saved_clip():
    index = json.loads((WEB / "audio" / "report" / "index.json").read_text(encoding="utf-8"))["files"]
    assert sorted(index) == sorted(f"{q}-{lang}" for lang, qs in r.QUESTIONS.items() for q in qs)


# ---- the website ---------------------------------------------------------------------------------------------

class FakeClient:
    def __init__(self, text="nine eight four five zero one two three four five"):
        self.text, self.calls = text, []

    def transcribe(self, audio, lang, **kw):
        self.calls.append((len(audio), lang, kw))
        return self.text


def wav_bytes(seconds: float) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(16000)
        w.writeframes(b"\x00\x01" * int(16000 * seconds))
    return buf.getvalue()


def run(body, api_key="k", client=None, quota=None):
    async def main():
        relay = Relay(api_key, key="link", lang="en-IN", save_dir=None, client=client, report_quota=quota)
        async with TestClient(TestServer(relay.app())) as http:
            return await body(http)
    return asyncio.run(main())


def test_the_page_and_the_typed_conversation_need_no_key():
    async def body(http):
        page = await (await http.get("/report")).text()
        assert "Report a scam by voice" in page and page.count("keyNotSet:") == 3
        info = await (await http.get("/api/report/info")).json()
        assert info["voice"] is False and info["key_not_set"] == KEY_NOT_SET and info["questions"]["kn"]["what"]
        out = await (await http.post("/api/report/step", json={"text": "they took 5000 rupees on UPI", "asked": "what",
                                                               "lang": "en-IN", "report": None})).json()
        assert out["report"]["amount"] == 5000 and out["next"] == "phone"
        res = await http.post("/api/report/listen?lang=kn-IN", data=wav_bytes(2))
        assert res.status == 503 and (await res.json())["error"] == KEY_NOT_SET
        assert "Allow: /report" in await (await http.get("/robots.txt")).text()
    run(body, api_key=None)


def test_a_spoken_answer_is_transcribed_with_digits_as_numerals():
    fake = FakeClient()
    async def body(http):
        res = await http.post("/api/report/listen?lang=en-IN", data=wav_bytes(3))
        assert res.status == 200 and (await res.json())["text"] == fake.text
        assert fake.calls[0][1] == "en-IN" and fake.calls[0][2]["itn"] is True
    run(body, client=fake)


def test_spoken_answers_are_capped():
    fake = FakeClient()
    now = [1_800_000_000.0]
    quota = ReportQuota(daily_seconds=5, per_ip_seconds=2, clock=lambda: now[0])
    async def body(http):
        assert (await http.post("/api/report/listen", data=wav_bytes(31))).status == 400      # longer than 30 s
        assert (await http.post("/api/report/listen", data=b"not audio")).status == 400
        assert (await http.post("/api/report/listen", data=wav_bytes(3))).status == 200
        assert (await http.post("/api/report/listen", data=wav_bytes(1))).status == 429       # too soon again
        now[0] += 3
        res = await http.post("/api/report/listen", data=wav_bytes(3))                         # 3 + 3 > 5 s today
        assert res.status == 429 and "type" in (await res.json())["error"]
        assert len(fake.calls) == 1
    run(body, client=fake, quota=quota)


def test_help_screen_and_home_page_lead_to_it_in_every_language():
    common = (WEB / "common.js").read_text(encoding="utf-8")
    assert common.count("s5:") == 3 and '["/report", words.s5, words.s5n]' in common
    home = (WEB / "call.html").read_text(encoding="utf-8")
    assert 'href="/report"' in home and home.count("reportT:") == 3
