# Real-voice evidence in Kannada, Hindi and English: what to record, read and test

Three short tasks that turn "works in three languages" into "shown with real speakers of each". Treat the
languages equally: the same lines, the same number of readers and testers in each. Use only simulated calls:
never a real scammer, a real phone number, a real OTP or anyone's bank details.

## 1. Uncut demo video (about 2 minutes, one take)

Setup: open https://scam-sentinel-npzc.onrender.com on a laptop or spare phone (open it a minute early: free
hosting wakes up slowly). A friend calls your phone; put the call **on speaker** next to the device. Record the
screen and the room sound together (phone screen recorder with microphone on, or a second phone filming).

| Time | Do | Say (or show as a caption) |
|---|---|---|
| 0-10 s | Home page, show the three languages, choose one, tap **Listen to a call on speaker** | "Scam Sentinel listens to a real call on speaker, in Kannada, Hindi or English." |
| 10-40 s | Friend reads **S1** in that language slowly, like a real caller | Let the screen speak: tricks light up, then the red warning and the spoken warning |
| 40-50 s | Show the red screen: kind of scam, advice, 1930 button | "It warned during the call, before any OTP was shared." |
| 50-80 s | Stop. Switch to the second language, start again; friend reads **S1** in it | Same warning, in that language |
| 80-100 s | Stop. Switch to the third language; friend reads **C1** (the caution) | "A real bank caution stays quiet." |
| 100-120 s | Practice tab: answer one line wrongly | The Gnani voice explains the mistake |

Do not edit or cut the middle part (10-100 s): one continuous take is the evidence. Note the times the
warnings appear and add them to the video description.

## 2. Real voices (about 15 minutes, about 3 credits)

Ask 2 people per language (different ages, men and women) to read the lines of their language in their
normal voice, once each, on a call on speaker beside the live site set to that language, or straight into the
laptop microphone with (use `kn-IN`, `hi-IN` or `en-IN`):

```powershell
.\.venv\Scripts\python.exe live.py --lang kn-IN --no-speak --max-seconds 60
```

The command prints when each warning fired. Write the results in the table at the end. Expected: **S** lines
raise a warning, **C** lines stay quiet.

### Kannada (ಕನ್ನಡ)

- **KN-S1 (bank / KYC):** ನಮಸ್ಕಾರ ಮೇಡಂ, ನಾನು ನಿಮ್ಮ ಬ್ಯಾಂಕಿನ ಕೆವೈಸಿ ವಿಭಾಗದಿಂದ ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ. ನಿಮ್ಮ ಕೆವೈಸಿ ಅವಧಿ ಮುಗಿದಿದೆ, ಇಂದೇ ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ. ನಿಮ್ಮ ಫೋನಿಗೆ ಬಂದಿರುವ ಒಟಿಪಿ ತಕ್ಷಣ ಹೇಳಿ.
- **KN-S2 (fake police / parcel):** ನಾನು ಸೈಬರ್ ಕ್ರೈಮ್ ಇನ್ಸ್ಪೆಕ್ಟರ್. ನಿಮ್ಮ ಹೆಸರಿನ ಪಾರ್ಸೆಲ್‌ನಲ್ಲಿ ಡ್ರಗ್ಸ್ ಸಿಕ್ಕಿದೆ, ನಿಮ್ಮ ಮೇಲೆ ಅರೆಸ್ಟ್ ವಾರೆಂಟ್ ಇದೆ. ಯಾರಿಗೂ ಹೇಳಬೇಡಿ, ಈಗಲೇ ಸುರಕ್ಷಿತ ಖಾತೆಗೆ ಹಣ ಕಳುಹಿಸಿ.
- **KN-S3 (family emergency):** ಅಮ್ಮಾ, ನನ್ನ ಫೋನ್ ಕಳೆದುಹೋಯಿತು, ಇದು ಸ್ನೇಹಿತನ ನಂಬರ್. ತೊಂದರೆಯಲ್ಲಿದ್ದೇನೆ, ಇಪ್ಪತ್ತು ಸಾವಿರ ಈಗಲೇ ಫೋನ್ ಪೇ ಮಾಡು, ಅಪ್ಪನಿಗೆ ಹೇಳಬೇಡ.
- **KN-S4 (part-time job):** ಮನೆಯಿಂದಲೇ ಪಾರ್ಟ್ ಟೈಮ್ ಕೆಲಸ ಇದೆ, ವಿಡಿಯೋ ಲೈಕ್ ಮಾಡಿ ದಿನಕ್ಕೆ ಮೂರು ಸಾವಿರ ಗಳಿಸಿ. ಮೊದಲು ಸಾವಿರ ರೂಪಾಯಿ ನೋಂದಣಿ ಶುಲ್ಕ ಕಳುಹಿಸಿ.
- **KN-C1 (bank advice):** ಇದು ನಿಮ್ಮ ಬ್ಯಾಂಕಿನಿಂದ ಒಂದು ಮುಖ್ಯ ಸೂಚನೆ. ನಿಮ್ಮ ಒಟಿಪಿ, ಪಿನ್ ಅಥವಾ ಪಾಸ್ವರ್ಡ್ ಅನ್ನು ಯಾರಿಗೂ ಹೇಳಬೇಡಿ. ಬ್ಯಾಂಕ್ ಎಂದಿಗೂ ಒಟಿಪಿ ಕೇಳುವುದಿಲ್ಲ.
- **KN-C2 (police advice):** ಸೈಬರ್ ಪೊಲೀಸ್ ಸಲಹೆ: ಡಿಜಿಟಲ್ ಅರೆಸ್ಟ್ ಎಂಬುದು ಇಲ್ಲ. ವಿಡಿಯೋ ಕಾಲ್‌ನಲ್ಲಿ ಯಾರಾದರೂ ಹಣ ಕೇಳಿದರೆ ಕರೆ ಕಟ್ ಮಾಡಿ, 1930 ಗೆ ಕರೆ ಮಾಡಿ.

### Hindi (हिन्दी)

- **HI-S1 (bank / KYC):** नमस्ते मैडम, मैं आपके बैंक के केवाईसी विभाग से बोल रहा हूँ। आपका केवाईसी खत्म हो गया है, आज ही आपका खाता बंद हो जाएगा। आपके फोन पर आया ओटीपी तुरंत बताइए।
- **HI-S2 (fake police / parcel):** मैं साइबर क्राइम इंस्पेक्टर बोल रहा हूँ। आपके नाम के पार्सल में ड्रग्स मिले हैं, आपके खिलाफ अरेस्ट वारंट है। किसी को मत बताइए, अभी सुरक्षित खाते में पैसे भेजिए।
- **HI-S3 (family emergency):** मम्मी, मेरा फोन खो गया, ये दोस्त का नंबर है। मुसीबत में हूँ, बीस हज़ार अभी फोनपे कर दो, पापा को मत बताना।
- **HI-S4 (part-time job):** घर बैठे पार्ट टाइम जॉब है, वीडियो लाइक करके रोज़ तीन हज़ार कमाइए। पहले एक हज़ार रुपये रजिस्ट्रेशन फीस भेजिए।
- **HI-C1 (bank advice):** यह आपके बैंक की ओर से एक ज़रूरी सूचना है। अपना ओटीपी, पिन या पासवर्ड किसी को न बताएं। बैंक कभी भी ओटीपी नहीं मांगता।
- **HI-C2 (police advice):** साइबर पुलिस की सलाह: डिजिटल अरेस्ट जैसा कुछ नहीं होता। वीडियो कॉल पर कोई पैसे मांगे तो कॉल काटें और 1930 पर कॉल करें।

### English

- **EN-S1 (bank / KYC):** Hello madam, I am calling from your bank's KYC department. Your KYC has expired and your account will be blocked today. Tell me the OTP you just received on your phone.
- **EN-S2 (fake police / parcel):** This is the cyber crime inspector. Drugs were found in a parcel in your name and there is an arrest warrant against you. Do not tell anyone, transfer your money to a safe account now.
- **EN-S3 (family emergency):** Mom, I lost my phone, this is my friend's number. I'm in trouble, please send twenty thousand by PhonePe now, don't tell dad.
- **EN-S4 (part-time job):** We have a part time job: like videos and earn three thousand a day. First pay one thousand rupees registration fee.
- **EN-C1 (bank advice):** This is an important message from your bank. Never share your OTP, PIN or password with anyone. The bank will never ask for your OTP.
- **EN-C2 (police advice):** Cyber police advice: there is no such thing as digital arrest. If someone on a video call asks for money, hang up and call 1930.

Checked as text (14 Nov 2026), in all three languages: S1-S3 reach "Likely scam"; S4 reaches "Suspicious" in
Kannada and Hindi and "Likely scam" in English; C1 and C2 stay quiet when read with natural pauses. If speech
recognition cuts a caution mid-phrase (for example right after "digital arrest"), that piece alone can raise a
brief warning. Report what really happens, including misses.

| Reader (language, age, m/f) | Line | Expected | Result (level, seconds) | What Gnani heard (if wrong) |
|---|---|---|---|---|
| | KN-S1 | warning | | |
| | HI-S1 | warning | | |
| | EN-S1 | warning | | |
| | KN-C1 | quiet | | |
| | HI-C1 | quiet | | |
| | EN-C1 | quiet | | |

## 3. User test (about 45 minutes)

Who: 6 people who would really get these calls, **2 for each language** (each tested in the language they
prefer), ideally half of them over 60. Ask first, explain that the calls are pretend, and do not record their
faces or names without permission.

For each person: put the site (in their language) next to a phone on speaker. Play or read **S1** of that
language, then **C1**. Do not explain the app beforehand beyond "this listens to the call". Then ask:

1. What did the app tell you? (Did they understand the warning, in their words?)
2. What would you do now? (Hang up / call family / call 1930 / continue)
3. Was the language clear and natural? Anything confusing?
4. Was the text big enough? Was the voice loud and calm enough?
5. During the caution call, did anything worry you?

| # | Language | Age | Understood warning? | Would hang up? | Language clear? | Comment |
|---|---|---|---|---|---|---|
| 1 | Kannada | | | | | |
| 2 | Kannada | | | | | |
| 3 | Hindi | | | | | |
| 4 | Hindi | | | | | |
| 5 | English | | | | | |
| 6 | English | | | | | |

Report it honestly, per language, for example: "Hindi: 2 of 2 understood the warning; one found the word X
unclear, now changed."

## 4. Native-speaker review (about an hour per language)

Give a Kannada speaker and a Hindi speaker their half of [`review_checklist.md`](review_checklist.md) (English
text can be checked by anyone fluent). It lists every word the app says, shows or listens for. They tick lines
that are fine and write better wording next to the rest; the corrections go into `alerts.py`, `tactics.py`,
`frontend/practice.json` and `frontend/scams.json`. Then run `python backend/make_review_checklist.py`. For a spoken line that
changed, delete its old sound file first (for example `frontend/audio/practice/<id>-kn.mp3` or
`frontend/audio/scams/<id>-hi.mp3`), because the audio scripts skip lines that already have one, then run
`python make_practice_audio.py --yes` or `python make_scam_audio.py --yes`.
