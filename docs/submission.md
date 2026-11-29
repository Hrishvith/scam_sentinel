# Submission text (Scaler × Wispr Flow: India Runs on Voice, Round 2)

Copy each section into the form. Replace the `[brackets]`. Submit **once**, by **30 Nov 2026, 11:59 pm**.
Before clicking Submit: the repo is public, the GitHub Actions run is green (it runs `docker compose up` with no
keys), and the YouTube video is unlisted or public and at most 3:00.

## Project name
Scam Sentinel: a voice-first scam-call shield for Kannada, Hindi and English

## Theme
**Everyday access for all.** Older and first-time phone users get protection that needs no typing, tapping or
reading: they hear the warning, during the call, in their own language (Kannada, Hindi or English).

## One line
It listens to a phone call as it happens and, when the caller starts using scam tricks, says out loud in the
listener's own language: "This looks like a scam. Don't share the OTP. Cut the call and dial 1930."

## Problem
Phone scams ("digital arrest", fake KYC, courier drugs, electricity or SIM cut-off, prize, job and loan fees,
"read me the code we sent") talk people into sharing an OTP, installing a remote-control app or sending money,
under time pressure and often in their own language. Indians lost ₹22,845 crore to cyber fraud in 2024. Today's
protection is something you type, tap or read: spam labels, SMS warnings, an online complaint form. None of it
helps **during** the call, and little of it works in Kannada or Hindi. The people most at risk, older people who
think in their own language, are the least likely to read a warning on a screen mid-call.

## Solution: voice in, voice out
- **Input is voice:** the call itself. The person does not type or tap anything during the call; one tap starts
  listening (phone on speaker next to a second device, or the call routed through the protected line).
- **Live understanding:** Gnani Prisma realtime speech-to-text in `kn-IN`, `hi-IN` and `en-IN` (including
  Kanglish and Hinglish). A detector tracks ten scam tactics adding up over the call (authority, threat,
  urgency, secrecy, OTP or PIN request, payment, remote access or links, lure, family emergency).
- **Output is voice:** when the risk crosses *medium* and then *high*, a calm spoken warning in the listener's
  language (Gnani Timbre), with the 1930 helpline read out digit by digit. Optionally the final warning is in a
  family member's own (consented, labelled) cloned voice.
- **OTP guard:** if the person starts reading out digits after the caller asked for an OTP or money, the phone
  says "Stop! Don't say the numbers".
- **Family alarm:** a family member's phone rings when a call turns into a likely scam, names the kind of scam
  and offers to call them.
- **Report a scam by voice (new in Round 2):** if money is already gone, the person does not have to type the
  long cyber crime complaint form. They answer a few spoken questions in their language; the app picks out the
  scammer's number, the amount, how it was paid, when, and the kind of scam, asks only for what is missing, reads
  the complaint back, and gives "Call 1930" and "Open cybercrime.gov.in" with the text ready to paste.
- **Practice and Real scams:** a spoken quiz and real reported cases in all three languages, so people learn
  the patterns before a real call.
- Normal calls, and bank or police "never share your OTP" caution calls, stay quiet.

## Users
- Older people and first-time smartphone users who take calls mainly in Kannada, Hindi or English, and their
  families.
- Next: banks, telecom operators and police cyber cells, who could offer it as an opt-in on-call safety layer.

## Results (all test audio simulated; no real calls or personal data)
- **Live on the deployed site** (speakerphone demo): "Likely scam" during the call at 26 s (English), 27 s
  (Hindi) and 21 s (Kannada), each with a spoken warning in that language; a Kannada bank caution call stayed
  quiet. Listening starts in about 2 s.
- **Noise benchmark** (20 scripts × 3 noise levels, full app path): scams flagged 8/8, 8/8 and 7/8 at 47, 13 and
  5 dB SNR; normal calls with a false alert 0/12 at every level.
- **Wider phrasing check:** 137 scam lines and 115 everyday or caution lines across the three languages, all
  flagged or quiet as they should be. 653 offline tests run on every push.

## What it depends on (third-party), with cost and availability risks
| Dependency | Used for | Cost (measured) | Risk and fallback |
|---|---|---|---|
| Gnani Prisma STT, realtime | Listening during the call | ≈0.44 credits per minute | Outage or price change: the phone shows "Protection paused", never a false "safe"; budget guard and usage ledger cap spend |
| Gnani Timbre TTS | Spoken warnings | ≈0.5 credits per warning | Warnings are pre-made and shipped with the code, so they play instantly and still work if TTS is down |
| Gnani voice cloning | Optional family-voice warning | ≈ same as TTS; enrolment ~free | Optional; falls back to the standard voice |
| Hosting (Render free tier) | Public website | Free now; paid tier for production | Free tier sleeps (about 1 minute to wake); `docker compose up` runs anywhere |
| Internet connection | Streaming speech to Gnani | User's data plan | No connection means no live listening; the phone says so |
| Phone platform | Hearing the call | — | An app on the same phone cannot hear a normal call (tested on OnePlus and Samsung), so it uses speaker mode next to a second device, or the call routed through the protected line; long term: a telecom or OS partnership |
| Evon (optional) | Second opinion on a full call | Self-hosted GPU | Off by default; can only raise the level |

## Go-to-market plan
[Edit to your plan. Suggested:]
1. **Now to 3 months: family pilot.** Free web app and Android listener; 20–50 families in Karnataka with an
   older parent; measure warnings that came in time, false alarms, and whether they hung up.
2. **3 to 6 months: community partners.** Senior-citizen groups, NGOs and police cyber cells run Practice
   sessions and set up the family alarm; native-speaker review of every Kannada and Hindi line.
3. **6 to 12 months: banks and telecom operators.** Offer it as an opt-in on-call safety layer (the network
   already carries the audio, which removes the second-device step); B2B pricing per protected user.
4. **Free for individuals**, always: Practice, Real scams and the family alarm. Paid by partners.

## Wispr Flow: how I used it, and why the app runs on Gnani
**Planned in Round 1:** the app's speech-to-text was going to be Wispr Flow. **What changed:** I could not get a
Wispr Flow API key, which the app would need to call Wispr's speech-to-text from its own server. So the running
app uses **Gnani**: Prisma for speech-to-text and Timbre for the spoken warnings. Gnani also covers Kannada and
gives the app a voice to answer with, which the product needs (voice in, voice out). Gnani's cost and risks are
under "What it depends on".

**Where I used Wispr Flow:** as my way of working, speaking instead of typing (in English):

- **Round 1:** I dictated my Idea, Prompt and Impact answers on the hackathon site.
- **Round 2:** I dictated the wording of the README, the submission text and the pitch deck, then edited it.

If a Wispr Flow API key becomes available, the speech-to-text step can be switched to it: the detector,
warnings and pages do not depend on which speech-to-text service is used.

## Contribution
[Solo: "Built by Hrishvith, solo: design, implementation, testing, benchmark and demo."]

## Links
- Code (public): https://github.com/Hrishvith/scam_sentinel
- Run it: `docker compose up`, then http://localhost:8765 (no key needed to start)
- YouTube demo (2:20): https://youtu.be/jvqSjeZGwu8
- Pitch deck: `Solution_pitch_updated.pdf` (3 pages, text, not images), uploaded with the submission
- Live link (optional): https://scam-sentinel-npzc.onrender.com
