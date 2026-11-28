"""Report a scam by voice: the 1930 / cybercrime.gov.in complaint, filled in by speaking instead of typing.

Today a victim has to type a long form (or explain everything on a phone line) in a state of panic. Here they
answer a few short spoken questions in Kannada, Hindi or English; each answer is transcribed (Gnani Prisma) and
the details are picked out of it: the scammer's number, the amount lost, how the money went, when, and what kind
of scam it was (the same detector as the live calls). Only the details still missing are asked for. The finished
complaint is read back, then can be copied into cybercrime.gov.in or read out on a 1930 call.

Stateless: the page keeps the report and sends it with every answer, so nothing about the victim is stored on the
server. Typing an answer works too (no key, no credits), so anyone can try the flow.
REVIEW kn/hi with native speakers.
"""
from __future__ import annotations

import re

from alerts import scam_label
from detector import detect_rules
from otp_guard import DIGIT_WORDS
from text_norm import normalize

LANGS = ("kn", "hi", "en")
FIELDS = ("what", "phone", "amount", "paid_how", "when")    # asked in this order, only while still missing

QUESTIONS = {
    "en": {"what": "Tell me what happened. Who called, and what did they ask you to do?",
           "phone": "What number did they call from? Say the digits one by one.",
           "amount": "Did you lose money? How much? If you did not, say no.",
           "paid_how": "How did the money go? For example UPI, Google Pay, PhonePe, card or bank transfer.",
           "when": "When did it happen? For example, today at 3 pm.",
           "check": "Here is your complaint. Please check it. Is it right?"},
    "kn": {"what": "ಏನಾಯಿತು ಎಂದು ಹೇಳಿ. ಯಾರು ಕರೆ ಮಾಡಿದರು, ನಿಮಗೆ ಏನು ಮಾಡಲು ಹೇಳಿದರು?",
           "phone": "ಅವರು ಯಾವ ನಂಬರಿನಿಂದ ಕರೆ ಮಾಡಿದರು? ಅಂಕಿಗಳನ್ನು ಒಂದೊಂದಾಗಿ ಹೇಳಿ.",
           "amount": "ಹಣ ಹೋಯಿತೇ? ಎಷ್ಟು? ಹೋಗದಿದ್ದರೆ ಇಲ್ಲ ಎಂದು ಹೇಳಿ.",
           "paid_how": "ಹಣ ಹೇಗೆ ಹೋಯಿತು? ಉದಾಹರಣೆಗೆ ಯುಪಿಐ, ಗೂಗಲ್ ಪೇ, ಫೋನ್‌ಪೇ, ಕಾರ್ಡ್ ಅಥವಾ ಬ್ಯಾಂಕ್ ವರ್ಗಾವಣೆ.",
           "when": "ಇದು ಯಾವಾಗ ಆಯಿತು? ಉದಾಹರಣೆಗೆ, ಇಂದು ಮಧ್ಯಾಹ್ನ 3 ಗಂಟೆಗೆ.",
           "check": "ಇದು ನಿಮ್ಮ ದೂರು. ದಯವಿಟ್ಟು ನೋಡಿ. ಇದು ಸರಿಯೇ?"},
    "hi": {"what": "बताइए क्या हुआ। किसने कॉल किया, और आपसे क्या करने को कहा?",
           "phone": "उन्होंने किस नंबर से कॉल किया? अंक एक-एक करके बोलिए।",
           "amount": "क्या पैसे गए? कितने? अगर नहीं गए, तो नहीं बोलिए।",
           "paid_how": "पैसे कैसे गए? जैसे यूपीआई, गूगल पे, फोनपे, कार्ड या बैंक ट्रांसफर।",
           "when": "यह कब हुआ? जैसे, आज दोपहर 3 बजे।",
           "check": "यह आपकी शिकायत है। कृपया देखिए। क्या यह सही है?"},
}
LABELS = {
    "en": {"kind": "Kind of scam", "phone": "Caller's number", "amount": "Money lost", "paid_how": "How it was paid",
           "when": "When", "what": "What happened", "none": "No money lost", "unknown": "Not known"},
    "kn": {"kind": "ಮೋಸದ ಬಗೆ", "phone": "ಕರೆ ಮಾಡಿದವರ ನಂಬರ್", "amount": "ಹೋದ ಹಣ", "paid_how": "ಹಣ ಹೋದ ರೀತಿ",
           "when": "ಯಾವಾಗ", "what": "ಏನಾಯಿತು", "none": "ಹಣ ಹೋಗಿಲ್ಲ", "unknown": "ಗೊತ್ತಿಲ್ಲ"},
    "hi": {"kind": "धोखे का प्रकार", "phone": "कॉल करने वाले का नंबर", "amount": "गई रकम", "paid_how": "पैसे कैसे गए",
           "when": "कब", "what": "क्या हुआ", "none": "पैसे नहीं गए", "unknown": "पता नहीं"},
}

_DIGIT_OF = {}
for _digit, _words in enumerate([
        ("zero", "ಸೊನ್ನೆ", "ಝೀರೋ", "ಜೀರೋ", "शून्य", "ज़ीरो", "जीरो"),
        ("one", "ಒಂದು", "ವನ್", "एक", "वन", "ek"),
        ("two", "ಎರಡು", "दो"),
        ("three", "ಮೂರು", "ತ್ರೀ", "तीन", "थ्री", "teen"),
        ("four", "ನಾಲ್ಕು", "ಫೋರ್", "चार", "फोर", "char", "chaar"),
        ("five", "ಐದು", "ಫೈವ್", "पांच", "पाँच", "फ़ाइव", "फाइव", "paanch", "panch"),
        ("six", "ಆರು", "ಸಿಕ್ಸ್", "छह", "छः", "छै", "सिक्स", "chhe"),
        ("seven", "ಏಳು", "ಸೆವೆನ್", "सात", "सेवन", "saat"),
        ("eight", "ಎಂಟು", "ಎಯ್ಟ್", "आठ", "एट", "aath"),
        ("nine", "ಒಂಬತ್ತು", "ನೈನ್", "नौ", "नाइन", "nau")]):
    for _w in _words:
        _DIGIT_OF[_w] = str(_digit)
assert set(_DIGIT_OF) >= DIGIT_WORDS, "every digit word the OTP guard knows is understood here too"

MULTIPLIERS = {"thousand": 1_000, "hazar": 1_000, "hazaar": 1_000, "हज़ार": 1_000, "हजार": 1_000, "ಸಾವಿರ": 1_000,
               "lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "लाख": 100_000, "ಲಕ್ಷ": 100_000,
               "crore": 10_000_000, "करोड़": 10_000_000, "ಕೋಟಿ": 10_000_000}
CURRENCY = ("₹", "rs", "rs.", "inr", "rupees", "rupee", "रुपये", "रुपए", "रुपया", "रूपये", "ರೂಪಾಯಿ", "ರೂ")
NONE_WORDS = ("no", "none", "nothing", "not lost", "nahi", "nahin", "नहीं", "नही", "कुछ नहीं", "ಇಲ್ಲ", "ಏನೂ ಇಲ್ಲ", "ಹೋಗಿಲ್ಲ")
UNKNOWN_WORDS = ("don't know", "dont know", "do not know", "not sure", "pata nahi", "पता नहीं", "मालूम नहीं",
                 "ಗೊತ್ತಿಲ್ಲ", "ಗೊತ್ತಾಗಿಲ್ಲ", "ನೆನಪಿಲ್ಲ")
PAYMENT = [  # (label, words); first match wins
    ("UPI", ("upi", "यूपीआई", "ಯುಪಿಐ", "ಯು ಪಿ ಐ", "collect request")),
    ("Google Pay", ("google pay", "gpay", "g pay", "गूगल पे", "ಗೂಗಲ್ ಪೇ")),
    ("PhonePe", ("phonepe", "phone pe", "फोनपे", "फोन पे", "ಫೋನ್‌ಪೇ", "ಫೋನ್ ಪೇ", "ಫೋನ್ಪೇ")),
    ("Paytm", ("paytm", "पेटीएम", "ಪೇಟಿಎಂ")),
    ("Card", ("card", "कार्ड", "ಕಾರ್ಡ್", "cvv")),
    ("Bank transfer", ("bank transfer", "neft", "imps", "rtgs", "account transfer", "बैंक ट्रांसफर", "ಬ್ಯಾಂಕ್ ವರ್ಗಾವಣೆ",
                       "ಬ್ಯಾಂಕ್ ಟ್ರಾನ್ಸ್‌ಫರ್", "safe account", "सुरक्षित खाते", "ಸುರಕ್ಷಿತ ಖಾತೆ")),
    ("Gift card or crypto", ("gift card", "crypto", "bitcoin", "usdt", "क्रिप्टो", "ಕ್ರಿಪ್ಟೋ")),
]
WHEN_WORDS = ("day before yesterday", "yesterday", "today", "this morning", "last night", "tonight", "last week",
              "परसों", "कल", "आज", "सुबह", "शाम", "रात", "दोपहर",
              "ಮೊನ್ನೆ", "ನಿನ್ನೆ", "ಇಂದು", "ಇವತ್ತು", "ಈವತ್ತು", "ಬೆಳಿಗ್ಗೆ", "ಮಧ್ಯಾಹ್ನ", "ಸಂಜೆ", "ರಾತ್ರಿ", "ಕಳೆದ ವಾರ")
TIME_RE = re.compile(r"\b\d{1,2}(?:[:.]\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.|baje|बजे|ಗಂಟೆಗೆ|ಗಂಟೆ)", re.I)
DATE_RE = re.compile(r"\b\d{1,2}\s*(?:st|nd|rd|th)?\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b"
                     r"|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b", re.I)


def lang_of(code: str) -> str:
    code = (code or "en").split("-")[0]
    return code if code in LANGS else "en"


def _has(text: str, words) -> str | None:
    """The first of `words` that appears as a whole word in (normalised) `text`."""
    for w in words:
        if re.search(rf"(?<!\w){re.escape(normalize(w, keep_dots=True))}(?!\w)", text):
            return w
    return None


def find_phone(text: str) -> str | None:
    """A 10-digit Indian number, written as numerals ("98450 12345") or said digit by digit ("nine eight ...")."""
    digits, runs = "", []
    t = re.sub(r"(?<=\d)[-–](?=\d)", " ", normalize(text))
    for tok in re.findall(r"\+?\d+|[^\s,.!?।]+", t):
        tok = tok.lstrip("+")
        if tok.isdigit():
            digits += tok
        elif tok in _DIGIT_OF:
            digits += _DIGIT_OF[tok]
        elif tok in ("-", "double", "triple"):
            continue
        else:
            runs.append(digits); digits = ""
    runs.append(digits)
    for run in runs:
        for start in (run[2:] if run.startswith("91") and len(run) == 12 else None,
                      run[1:] if run.startswith("0") and len(run) == 11 else None, run):
            if start and len(start) == 10 and start[0] in "6789":
                return start
        if len(run) >= 10:                       # landline or a number said with extra digits: keep what was said
            return run[:13]
    return None


def find_amount(text: str, asked: bool = False) -> int | None:
    """Rupees lost: "₹5,000", "5000 rupees", "5 thousand", "ಐದು ಸಾವಿರ", "2 लाख". A bare number only counts as an
    amount when the question was about money (so a phone number or a time is never taken for one)."""
    t = normalize(text, keep_dots=True).replace("₹", " ₹ ")
    phone_said = find_phone(text) is not None          # "98450 12345" is a number to call, not rupees
    toks = re.findall(r"₹|\d[\d,]*(?:\.\d+)?|[^\s!?।]+", t)
    best = None
    for i, tok in enumerate(toks):
        num = None
        if re.fullmatch(r"\d[\d,]*(?:\.\d+)?", tok):
            num = float(tok.replace(",", ""))
        elif tok in _DIGIT_OF and i + 1 < len(toks) and toks[i + 1].strip(".,") in MULTIPLIERS:
            num = float(_DIGIT_OF[tok])
        if num is None:
            continue
        nxt = toks[i + 1].strip(".,") if i + 1 < len(toks) else ""
        nxt2 = toks[i + 2].strip(".,") if i + 2 < len(toks) else ""
        prev = toks[i - 1] if i else ""
        mult = MULTIPLIERS.get(nxt, 1)
        money = mult > 1 or prev in CURRENCY or nxt in CURRENCY or nxt2 in CURRENCY
        if not money and (not asked or phone_said):
            continue
        if not money and (len(tok.replace(",", "")) >= 10 or TIME_RE.match(" ".join(toks[i:i + 2]))):
            continue                             # a phone number or "3 pm", not rupees
        value = int(num * mult)
        if value > 0 and (best is None or value > best):
            best = value
    return best


def find_payment(text: str) -> str | None:
    t = normalize(text)
    for label, words in PAYMENT:
        if _has(t, words):
            return label
    return None


def find_when(text: str) -> str | None:
    t = normalize(text, keep_dots=True)
    parts = [m.group(0) for m in DATE_RE.finditer(t)]
    word = _has(t, WHEN_WORDS)
    if word:
        parts.insert(0, word)
    parts += [m.group(0) for m in TIME_RE.finditer(t)]
    return " ".join(dict.fromkeys(parts)) or None


def empty() -> dict:
    return {f: None for f in FIELDS} | {"words": [], "scam_type": None}


def update(report: dict | None, text: str, asked: str | None = None) -> dict:
    """Merge one answer into the report. Everything found in the answer is used (a first long answer can fill
    several fields); the field that was asked for is never asked again, even if nothing was recognised in it."""
    r = empty() | {k: v for k, v in (report or {}).items() if k in FIELDS or k in ("words", "scam_type")}
    text = (text or "").strip()[:600]
    if not text:
        return r
    t = normalize(text)
    r["words"] = (list(r.get("words") or []) + [text])[-8:]
    if asked == "what":
        r["what"] = " ".join(x for x in (r["what"], text) if x)
    elif not r["what"]:
        r["what"] = text
    r["phone"] = r["phone"] or find_phone(text)
    amount = find_amount(text, asked=asked == "amount")
    if amount:
        r["amount"] = amount
    elif asked == "amount" and _has(t, NONE_WORDS):
        r["amount"], r["paid_how"] = 0, r["paid_how"] or "-"
    r["paid_how"] = r["paid_how"] or find_payment(text)
    r["when"] = r["when"] or find_when(text)
    if asked in FIELDS and r[asked] in (None, ""):   # not understood: keep the person's own words, ask no more
        r[asked] = "?" if _has(t, UNKNOWN_WORDS) else text
    det = detect_rules(" ".join(r["words"]))
    r["scam_type"] = det.scam_type or r.get("scam_type")
    return r


def next_question(r: dict) -> str | None:
    for f in FIELDS:
        if f == "paid_how" and r.get("amount") == 0:
            continue
        if r.get(f) in (None, ""):
            return f
    return None


def rupees(n: int) -> str:
    s = str(n)
    if len(s) <= 3:
        return "₹" + s
    head, tail = s[:-3], s[-3:]
    head = ",".join(re.findall(r"\d{1,2}", head[::-1]))[::-1] if len(head) > 2 else head   # Indian grouping
    return f"₹{head},{tail}"


def _value(r: dict, f: str, lang: str) -> str:
    v, L = r.get(f), LABELS[lang]
    if v in (None, "", "?"):
        return L["unknown"]
    if f == "amount":
        return L["none"] if v == 0 else (rupees(v) if isinstance(v, int) else str(v))
    if f == "paid_how" and v == "-":
        return "-"
    return str(v)


def summary(r: dict, lang: str) -> list[dict]:
    """Rows for the screen (and to read back), in the person's language."""
    L = LABELS[lang]
    rows = [{"field": "kind", "label": L["kind"], "value": scam_label(f"{lang}-IN", r.get("scam_type"))}]
    for f in ("phone", "amount", "paid_how", "when", "what"):
        if f == "paid_how" and r.get("amount") == 0:
            continue
        rows.append({"field": f, "label": L[f], "value": _value(r, f, lang)})
    return rows


def complaint(r: dict, lang: str) -> str:
    """Text to paste into cybercrime.gov.in (in English, which the portal accepts) with the person's own words."""
    rows = summary(r, "en")
    lines = ["Complaint: cyber fraud by phone call", ""] + [f"{row['label']}: {row['value']}" for row in rows[:-1]]
    lines += ["", "What happened (in my own words" + ("" if lang == "en" else f", {dict(kn='Kannada', hi='Hindi')[lang]}") + "):"]
    lines += [f"- {w}" for w in r.get("words") or []]
    lines += ["", "Please help me stop the money and block this number. Helpline 1930 informed: [yes/no]."]
    return "\n".join(lines)


def step(report: dict | None, text: str, asked: str | None, lang_code: str) -> dict:
    """One turn of the conversation: the updated report, what to ask next (or "check"), and the read-back."""
    lang = lang_of(lang_code)
    r = update(report, text, asked if asked in FIELDS else None)
    nxt = next_question(r)
    out = {"report": r, "next": nxt or "check", "question": QUESTIONS[lang][nxt or "check"],
           "summary": summary(r, lang)}            # shown as it fills up, so the person sees what was understood
    if not nxt:
        out["complaint"] = complaint(r, lang)
    return out
