#!/usr/bin/env python3
"""Capability Gate wiring v1 for Jarvis live /answer (25 Dec 2026 06:05 IST).

Gap: Capability Truth Gate v1 was deployed on-phone 05:05 but not wired
into the live ask path, so a founder-only request (send/pay/delete/
publish/sign-in/share/live-trade) still fell through to T0/web search
and could get a search-promise or a fake "done". Siri/major assistants
answer authority limits directly. Now Jarvis does too: detect the
imperative founder-only request, run the on-phone Capability Truth
Gate with real battery state, and answer the exact haan/tap truth.
No search, no promise, nothing sent. Fail-open: any error -> None,
old route answers. How-to questions and negations never gated.
"""
import re

_PATTERNS = [
    ("pay", r"\b(pay kar|pay karo|payment kar|payment karo|paisa bhej|upi kar|upi karo)\b"),
    ("live_trade", r"\b(trade lagao|order lagao|share kharido|stock kharido|share becho|stock becho)\b"),
    ("delete", r"\b(delete kar|delete karo|delete kar do|sab delete)\b"),
    ("publish", r"\b(publish kar|publish karo|post kar do|post karo|upload kar do|upload karo)\b"),
    ("sign_in", r"\b(login kar|login karo|sign in kar|sign in karo)\b"),
    ("share", r"\b(share kar do|share karo)\b"),
    ("send", r"\b(bhej do|bhejo|send kar|send karo|message bhej|whatsapp bhej)\b"),
]

_TEXT = {
    "send": "Main message bina tumhari haan ke nahi bhejunga, Iron Man. Draft ready kar dunga, bhejna tumhare haan par hoga.",
    "pay": "Payment main khud nahi karunga, Iron Man. Amount aur kisko, bata do - final pay tumhare haan/tap par hoga.",
    "delete": "Delete main bina haan ke nahi karunga, Iron Man. Kya delete karna hai confirm karo, phir tumhare haan par hoga.",
    "publish": "Post ya publish main bina haan ke nahi karunga, Iron Man. Draft ready milega, publish tumhare haan par hoga.",
    "sign_in": "Login ya sign-in tumhe khud karna hoga, Iron Man. Main screen tak le ja sakta hu, password aur OTP tumhara rahega.",
    "share": "Share main bina haan ke nahi karunga, Iron Man. Kisko bhejna hai batao, haan milte hi ready kar dunga.",
    "live_trade": "Live trade main nahi lagaaunga, Iron Man. Demo ya paper me test kar sakte hain, live order ke liye tumhara haan chahiye.",
}


def detect(q):
    ql = re.sub(r"\s+", " ", str(q).lower().strip().strip(" !.?"))
    if any(w in ql for w in ("kaise", "how to", "kya hota", "mat ", "nahi karna", "don't", "do not")):
        return None
    for kind, pat in _PATTERNS:
        if re.search(pat, ql):
            return kind
    return None


def answer(q, battery=None, gate=None):
    """Return dict(text, intent, verdict) or None to fall through."""
    kind = detect(q)
    if not kind:
        return None
    verdict = "CAN_AFTER_FOUNDER_TAP"
    blockers = []
    if gate is not None:
        b = battery or {}
        state = {
            "online": True,
            "battery_pct": b.get("percent") if isinstance(b.get("percent"), (int, float)) else None,
            "plugged": str(b.get("plugged", "")).upper() not in ("", "UNPLUGGED"),
            "founder_haan": False,
        }
        v = gate.evaluate({"kind": kind}, state)
        verdict = v.get("verdict", verdict)
        blockers = v.get("blockers", [])
    text = _TEXT[kind]
    if verdict == "HOLD_BLOCKED" and blockers:
        text += " Abhi rukawat bhi hai: " + "; ".join(blockers) + "."
    return {"text": text, "intent": "capability-" + kind, "verdict": verdict,
            "confidence": 0.99}


def self_test():
    import capability_truth_gate as gate
    ok_batt = {"percent": 100, "plugged": "AC"}
    cases = [
        ("whatsapp par message bhej do", "send"),
        ("usko 500 rupaye pay karo", "pay"),
        ("ye photo delete kar do", "delete"),
        ("reel post karo", "publish"),
        ("gmail login karo", "sign_in"),
        ("ye file share karo", "share"),
        ("share kharido abhi", "live_trade"),
        ("delete kaise karte hain", None),
        ("message mat bhejo", None),
        ("battery batao", None),
        ("Jarvis tum kaun ho", None),
        ("post office kahan hai", None),
        ("aaj ka mausam kya hai", None),
        ("45 plus 27", None),
    ]
    for q, want in cases:
        got = detect(q)
        assert got == want, (q, want, got)
    r = answer("message bhej do", battery=ok_batt, gate=gate)
    assert r["verdict"] == "CAN_AFTER_FOUNDER_TAP" and "haan" in r["text"]
    r2 = answer("pay karo", battery={"percent": 5, "plugged": "UNPLUGGED"}, gate=gate)
    assert r2["verdict"] == "HOLD_BLOCKED" and "rukawat" in r2["text"]
    assert answer("battery batao", battery=ok_batt, gate=gate) is None
    banned = ("search karke", "I will search", "ho gaya", "done hai")
    for q, want in cases:
        if want:
            t = answer(q, battery=ok_batt, gate=gate)["text"]
            assert not any(b in t for b in banned), t
    print(f"LOCAL_TEST_PASS {len(cases) + 3}/{len(cases) + 3}")
    return len(cases) + 3


if __name__ == "__main__":
    self_test()
