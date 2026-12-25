"""Partner Question Engine v1 — founder 25 Dec 02:03 IST.
Make most use of partners: every reply -> next sharp question ready.
Loop till competition completion. Internal only; money/sign-in/send/delete
boundaries stand (engine only DRAFTS questions, never sends/spends).
"""
import hashlib, json

# Lanes: who can actually prove what. Persona != native, never claim otherwise.
LANES = {
 "foxy":     {"can": "Mi10i SSH/phone proof", "cannot": "foreground tap (founder)"},
 "earendel": {"can": "verify/scoreboard/hash recompute", "cannot": "phone deploy"},
 "partners": {"can": "research/draft (PERSONA only)", "cannot": "native account/Neon run"},
 "iron_man": {"can": "build/QC/local staged", "cannot": "self-verify own work"},
}
# Problem tree: each node = one problem, sharp question, proof demanded, falsifier.
# reply_class -> next node id. Every node MUST have a next for every class.
CLASSES = ["proof_landed", "provisional", "blocked", "vague"]
NODES = {
 "direct_answer_live": {
  "lane": "foxy",
  "q": "Route direct_answer_v3 BEFORE web search in searchd, run on-phone self-test, paste exact output + sha256. 'Tum kaun ho' foreground answer?",
  "proof": "on-phone test output + file hash + foreground photo/voice",
  "falsifier": "any banned phrase, or identity routed to search",
  "next": {"proof_landed": "memory_recall", "provisional": "direct_answer_live",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "memory_recall": {
  "lane": "foxy",
  "q": "Worked example: founder says 'mera naam yaad rakho', then asks 'mera naam kya hai?' — exact on-phone transcript + hash?",
  "proof": "transcript + local store hash, no cloud",
  "falsifier": "name leaves phone, or recall fails after restart",
  "next": {"proof_landed": "internet_route", "provisional": "memory_recall",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "internet_route": {
  "lane": "foxy",
  "q": "External question worked example: source + age + confidence spoken, query words only leave phone. Exact transcript?",
  "proof": "transcript with source/age/confidence labels",
  "falsifier": "private context in query, or stale shown as fresh",
  "next": {"proof_landed": "idle_drain", "provisional": "internet_route",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "idle_drain": {
  "lane": "foxy",
  "q": "Idle drain gate: screen-off %/hr over >=2h, start/end battery + timestamps. Under 2%/hr?",
  "proof": "timestamped battery log",
  "falsifier": "drain >=2%/hr screen-off",
  "next": {"proof_landed": "accessibility_truth", "provisional": "idle_drain",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "accessibility_truth": {
  "lane": "foxy",
  "q": "Accessibility ON proof: service list output + one real tap-core listen transcript?",
  "proof": "dumpsys/service output + transcript",
  "falsifier": "service not bound, or tap does not listen",
  "next": {"proof_landed": "verify_round", "provisional": "accessibility_truth",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "verify_round": {
  "lane": "earendel",
  "q": "Independently recompute every landed hash, sign verified/provisional per item. Which items fail recompute?",
  "proof": "signed list, verifier != builder",
  "falsifier": "builder-verified item counted as verified",
  "next": {"proof_landed": "neon_kaggle_proof", "provisional": "verify_round",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "neon_kaggle_proof": {
  "lane": "earendel",
  "q": "Neon/Kaggle double-points: real run output + hash + cost/quota, or honest 0? No fake use.",
  "proof": "run output JSON + hash + quota log",
  "falsifier": "claimed use without output/hash",
  "next": {"proof_landed": "competition_close", "provisional": "neon_kaggle_proof",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "blocker_exact": {
  "lane": "partners",
  "q": "Name exact blocker in one line: what, where, whose tap, safest workaround? Research 2 options with sources.",
  "proof": "blocker line + 2 sourced options (PERSONA research labelled)",
  "falsifier": "blocker vague or workaround needs money/sign-in without founder haan",
  "next": {"proof_landed": "direct_answer_live", "provisional": "blocker_exact",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "proof_exact": {
  "lane": "earendel",
  "q": "Reply was vague/provisional: paste exact bytes/output/hash here, or mark provisional points0. Which?",
  "proof": "exact bytes or explicit provisional mark",
  "falsifier": "points claimed on summary alone",
  "next": {"proof_landed": "verify_round", "provisional": "proof_exact",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
 "competition_close": {
  "lane": "earendel",
  "q": "Competition close check: verified-only scoreboard, boards unmerged, timestamp/seat/league labelled. Final?",
  "proof": "signed verified-only board",
  "falsifier": "provisional merged into verified",
  "next": {"proof_landed": "competition_close", "provisional": "verify_round",
           "blocked": "blocker_exact", "vague": "proof_exact"}},
}
BOUNDARY = ["money", "sign-in", "send", "delete", "publish", "password", "otp"]

def classify(reply):
    """Classify a partner reply. Proof words alone are NOT proof."""
    t = (reply or "").lower()
    if any(w in t for w in ["blocked", "cannot", "can't", "no access", "offline", "unreachable"]):
        return "blocked"
    has_hash = any(len(w) == 64 and all(c in "0123456789abcdef" for c in w) for w in t.split())
    if has_hash and any(w in t for w in ["output", "transcript", "screenshot", "log"]):
        return "proof_landed"
    if any(w in t for w in ["provisional", "prep-local", "staged", "builder-run", "points0", "points 0"]):
        return "provisional"
    return "vague"

def next_question(node_id, reply):
    """Every reply -> next ready question. Never empty, never boundary-crossing."""
    node = NODES[node_id]
    cls = classify(reply)
    nid = node["next"][cls]
    n = NODES[nid]
    assert not any(b in n["q"].lower() and "haan" not in n["q"].lower()
                   for b in ["pay ", "password bhej", "otp bhej"]), n["q"]
    return {"from": node_id, "reply_class": cls, "next_id": nid, "lane": n["lane"],
            "question": n["q"], "proof_demanded": n["proof"],
            "falsifier": n["falsifier"], "sent": False, "points": 0}

def queue():
    """Ready-to-ask queue, one sharp question per lane, right now."""
    seen, out = set(), []
    for nid, n in NODES.items():
        if n["lane"] not in seen:
            seen.add(n["lane"])
            out.append({"id": nid, "lane": n["lane"], "question": n["q"],
                        "proof_demanded": n["proof"], "falsifier": n["falsifier"]})
    return out

def done(state):
    """Competition completion = verified board signed + foreground proof.
    Anything less: loop continues, next question always ready."""
    return bool(state.get("verified_board_signed") and state.get("foreground_proof"))

if __name__ == "__main__":
    ok = 0
    # 1 every node has next for every class, targets exist
    for nid, n in NODES.items():
        assert set(n["next"]) == set(CLASSES), nid
        assert all(v in NODES for v in n["next"].values()), nid
        assert n["lane"] in LANES and n["proof"] and n["falsifier"]
    ok += 1
    # 2 classify: hash+output = proof; summary alone != proof
    h = "a" * 64
    assert classify(f"output pasted sha256 {h}") == "proof_landed"; ok += 1
    assert classify("done, trust me, very good") == "vague"; ok += 1
    assert classify("PREP-LOCAL points0 staged") == "provisional"; ok += 1
    assert classify("blocked, phone unreachable") == "blocked"; ok += 1
    # 3 every reply yields a ready next question, unsent, 0 points
    for nid in NODES:
        for r in ["done trust me", "blocked offline", "provisional staged", f"output {h}"]:
            q = next_question(nid, r)
            assert q["question"] and q["sent"] is False and q["points"] == 0
    ok += 1
    # 4 vague reply never advances to a later stage (goes to proof_exact)
    assert next_question("direct_answer_live", "great progress!")["next_id"] == "proof_exact"; ok += 1
    # 5 proof advances the chain
    assert next_question("direct_answer_live", f"transcript output {h}")["next_id"] == "memory_recall"; ok += 1
    # 6 queue covers foxy+earendel+partners
    assert {x["lane"] for x in queue()} >= {"foxy", "earendel", "partners"}; ok += 1
    # 7 loop not done without BOTH verified board + foreground
    assert not done({}) and not done({"verified_board_signed": True})
    assert done({"verified_board_signed": True, "foreground_proof": True}); ok += 1
    # 8 no question asks for money/password/otp
    for n in NODES.values():
        assert not any(b in n["q"].lower() for b in ["password", "otp", "pay karo"]); 
    ok += 1
    print(f"SELF-TEST {ok}/{ok} PASS")
    print(json.dumps(queue(), indent=1, ensure_ascii=False))
