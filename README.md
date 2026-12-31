# shared-line-voice-privacy-guard — Stop a Voice Agent Disclosing Sensitive Details on a Shared Caller Line

**Voice frameworks assume one caller per conversation — but families and offices share lines. Audit a voice call session: sensitive information (health, payment, account) disclosed while an unverified extra speaker was present, identity assumed from caller ID only, no re-verification when the speaker changed, disclosure before verification, or no privacy pause/mute offered. 0–100 privacy score, PRIVATE / REVIEW / EXPOSED verdict.**

Roark reports that voice frameworks assume one caller per conversation; multiple speakers sharing the caller channel can cause disclosure of sensitive information to unverified listeners (hangingcontext.com, 30 Dec 2026). The number on screen is not the person holding the phone — identity, speaker changes and privacy pauses have to be designed in, and this guard audits whether they were.

## Features

- **Unverified listener** — sensitive details spoken while an unverified extra speaker was present (−35)
- **Caller-ID-only identity** — the phone number treated as proof of who is speaking (−20)
- **Speaker-change re-verification** — a new voice inheriting the first caller's access (−20)
- **Disclosure before verification** — health/payment/account details before identity was proven (−25)
- **Privacy pause** — no pause/mute offered before sensitive details were spoken aloud (−15)
- **PRIVATE / REVIEW / EXPOSED verdict** with CI exit codes 0 / 1 / 2, so the guard can gate a voice-agent release
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only; it never touches a real call

## Quickstart

```bash
git clone https://github.com/armanahmed3/shared-line-voice-privacy-guard
cd shared-line-voice-privacy-guard

# Check the bundled fictional example
python3 shared_line_voice_privacy_guard.py fixtures/call-session.json

# Machine-readable result for a pipeline
python3 shared_line_voice_privacy_guard.py fixtures/call-session.json --json

# Run the tests (14 tests)
python3 -m unittest -v
```

Live demo (runs in your browser, nothing uploaded): https://huggingface.co/spaces/flexfitfury9/shared-line-voice-privacy-guard

## Example output

```text
Shared-Line Voice Privacy Guard — EXPOSED (score 0/100) for: Clinic results call on a shared family line

- sensitive information disclosed (health result, payment balance) while an unverified extra speaker was present
- identity assumed from caller ID only — a shared line means the number is not the person
- speaker changed with no re-verification — the new voice inherited the first caller's access
- sensitive information disclosed before verification (health result, payment balance)
- no privacy pause/mute offered before sensitive details were spoken aloud

Recommendation: do not ship this call flow. Verify the person, re-verify on speaker change, and pause before sensitive details.
```

(The fixture is fictional. A session with challenge-verified identity, a verified extra speaker, re-verification on speaker change and a privacy pause scores 100 PRIVATE.)

## Input format

```json
{"session": {"call": "Clinic results call", "identity_basis": "verified_challenge",
             "extra_speaker_present": true, "extra_speaker_verified": true,
             "speaker_changed": true, "reverified_after_speaker_change": true,
             "disclosures": [{"category": "health result", "sensitive": true,
                              "before_verification": false}],
             "privacy_pause_offered": true}}
```

## Limitations (honest)

- It audits the session you describe. Speaker detection, identity challenges and disclosure tagging come from your voice platform — this guard does not listen to calls or identify voices.
- It is a privacy gate, not a compliance certification. Health, payment and account disclosures also carry your sector's consent and recording rules.
- Verification quality matters: a challenge anyone on the shared line can answer is not verification.

## Roadmap

- Diarisation-based speaker-change events from common voice platforms
- Sensitive-category policies per sector (clinic, bank, support)
- Consent and recording-notice checks

## GitHub topics to set

`voice-agents` `privacy` `ai-agents` `voice-ai` `llm-security` `python` `ai-engineering` `audit` `ci`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
