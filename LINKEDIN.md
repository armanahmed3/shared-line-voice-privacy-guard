# LinkedIn post — shared-line-voice-privacy-guard (attach social-card.png)

Voice frameworks assume one caller per conversation. Real life does not: families and offices share lines, pass the phone around, and listen in.

Roark reports exactly this failure: multiple speakers sharing the caller channel can cause disclosure of sensitive information to unverified listeners (hangingcontext.com, 30 Dec 2026).

Built: shared-line-voice-privacy-guard — audit a voice call session for who else was listening.

What it checks:
• Sensitive info (health, payment, account) disclosed with an unverified extra speaker present
• Identity assumed from caller ID only — the number is not the person
• Speaker changed with no re-verification
• Disclosure before verification
• No privacy pause/mute offered before sensitive details
• 0–100 privacy score, PRIVATE / REVIEW / EXPOSED, CI exit codes

The bundled fictional session — a clinic result and payment balance read aloud on a shared family line, caller-ID-only identity, a second unverified speaker, no privacy pause — scores 0/100 EXPOSED. A verified session with re-verification and a pause scores 100 PRIVATE.

14 tests passing, Python stdlib only, no API keys.

GitHub: https://github.com/armanahmed3/shared-line-voice-privacy-guard
Live demo: https://huggingface.co/spaces/flexfitfury9/shared-line-voice-privacy-guard

I build AI receptionists, chatbots, voice agents and agent tooling for clinics and service businesses, and I'm open to remote AI roles and client projects. Your voice agent handling sensitive calls? Message me.

#VoiceAI #Privacy #AIAgents #VoiceAgents #BuildInPublic
