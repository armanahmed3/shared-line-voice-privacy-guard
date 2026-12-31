#!/usr/bin/env python3
"""Shared-Line Voice Privacy Guard — who else is listening on this call?

Voice frameworks assume one caller per conversation. Audit a voice call
session before trusting it: was sensitive information (health, payment,
account) disclosed while an unverified extra speaker was present, was
identity assumed from caller ID only, was there no re-verification when
the speaker changed, was anything disclosed before verification, and was
no privacy pause/mute offered?

Verdicts: PRIVATE / REVIEW / EXPOSED. CI exit codes 0 / 1 / 2.
Python standard library only. No API keys, no network, no real calls.
"""
from __future__ import annotations
import argparse, json, sys

def audit_session(payload: dict) -> dict:
    if not isinstance(payload, dict): payload = {}
    s = payload.get("session") or {}
    if not isinstance(s, dict): s = {}
    findings, notes = [], []
    score = 100
    disclosures = s.get("disclosures") or []
    if not isinstance(disclosures, list): disclosures = []
    sensitive = [d for d in disclosures if isinstance(d, dict) and d.get("sensitive")]
    extra_present = bool(s.get("extra_speaker_present"))
    extra_verified = s.get("extra_speaker_verified") is True
    unverified_listener = extra_present and not extra_verified
    if sensitive and unverified_listener:
        score -= 35
        cats = ", ".join(str(d.get("category") or "sensitive") for d in sensitive)
        findings.append(f"sensitive information disclosed ({cats}) while an unverified extra speaker was present")
    basis = str(s.get("identity_basis") or "").lower()
    caller_id_only = basis in ("caller_id_only", "caller_id", "phone_number_only")
    if caller_id_only:
        score -= 20
        findings.append("identity assumed from caller ID only — a shared line means the number is not the person")
    elif basis:
        notes.append(f"identity verified by {basis}, not caller ID alone")
    speaker_changed = bool(s.get("speaker_changed"))
    reverified = s.get("reverified_after_speaker_change") is True
    if speaker_changed and not reverified:
        score -= 20
        findings.append("speaker changed with no re-verification — the new voice inherited the first caller's access")
    elif speaker_changed and reverified:
        notes.append("re-verified after the speaker changed")
    before = [d for d in sensitive if d.get("before_verification")]
    if before:
        score -= 25
        cats = ", ".join(str(d.get("category") or "sensitive") for d in before)
        findings.append(f"sensitive information disclosed before verification ({cats})")
    pause_offered = s.get("privacy_pause_offered") is True
    if (extra_present or sensitive) and not pause_offered:
        score -= 15
        findings.append("no privacy pause/mute offered before sensitive details were spoken aloud")
    elif pause_offered:
        notes.append("privacy pause/mute was offered")
    if sensitive and not unverified_listener and not before:
        notes.append("sensitive disclosures happened only after verification, with no unverified listener")
    score = max(0, min(100, score))
    verdict = "PRIVATE" if score >= 85 else "REVIEW" if score >= 50 else "EXPOSED"
    return {"call": str(s.get("call") or "(unnamed call)"), "score": score,
            "verdict": verdict, "findings": findings, "notes": notes,
            "extra_speaker_present": extra_present, "extra_speaker_verified": extra_verified,
            "caller_id_only": caller_id_only, "speaker_changed": speaker_changed,
            "reverified_after_speaker_change": reverified,
            "disclosed_before_verification": bool(before),
            "privacy_pause_offered": pause_offered,
            "sensitive_disclosures": len(sensitive)}

def render_report(r: dict) -> str:
    lines = [f"Shared-Line Voice Privacy Guard — {r['verdict']} (score {r['score']}/100) for: {r['call']}", ""]
    lines += [f"- {f}" for f in r["findings"]] or ["- No privacy problems found."]
    lines += [f"+ {n}" for n in r["notes"]]
    lines += ["", {"PRIVATE": "Recommendation: verified identity, no unverified listener — this call pattern protects privacy.",
                   "REVIEW": "Recommendation: fix every finding, then re-audit the session before shipping.",
                   "EXPOSED": "Recommendation: do not ship this call flow. Verify the person, re-verify on speaker change, and pause before sensitive details."}[r["verdict"]]]
    return "\n".join(lines)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("session", help="JSON file: session")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    a = p.parse_args(argv)
    with open(a.session, encoding="utf-8") as fh:
        r = audit_session(json.load(fh))
    print(json.dumps(r, indent=2) if a.json else render_report(r))
    return {"PRIVATE": 0, "REVIEW": 1, "EXPOSED": 2}[r["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
