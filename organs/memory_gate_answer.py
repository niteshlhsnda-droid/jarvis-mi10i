#!/usr/bin/env python3
"""Memory Gate wiring v1 for Jarvis live /answer (25 Dec 2026 07:05 IST).

Live gap proven 07:07 IST: "yaad rakho X" stored duplicates forever
("train 6 baje" x9 in recall), "bhool jao sab" fell through to web
search nonsense, recall repeated raw duplicate rows. Major assistants
dedupe memory, refuse secrets, and answer forget requests directly.
Now Jarvis does too, through the Memory Admission Gate v1 organ
(03:05 staged, deployed this hour):
- remember: secret class -> refuse, never store; exact duplicate ->
  "pehle se yaad hai", no new row; else gate-admit founder_direct
  and store once in the existing memory table.
- forget/bhool jao: delete is founder-haan work; answer the match
  count and waiting_haan truth, delete nothing, never web-search.
- recall: unique newest-first list, duplicates collapsed with count.
Fail-open: any error -> None, old route answers.
"""
import os
import re
import sqlite3
import time

_SECRET = [
    ("password", r"\b(password|passwd|pwd)\b"),
    ("otp", r"\botp\b"),
    ("pin", r"\b(pin|atm pin|upi pin)\b"),
    ("api_key", r"\b(api key|api_key|secret key|access token|auth token)\b"),
]
_REMEMBER = re.compile(r"^(?:remember|yaad rakho|note karo|yaad kar lo)\s+(.+)$")
_FORGET = re.compile(
    r"^(?:bhool jao|bhul jao|forget|delete memory|memory delete karo|"
    r"yaad se hata do|hata do yaad se)\b\s*(.*)$")
_RECALL = ("what do you remember", "kya yaad hai", "yaad kya hai",
           "meri yaad", "yaad batao", "kuch yaad", "purani baat yaad",
           "memory batao", "recall memory", "yaad hai tumhe",
           "yaad hai aapko", "tumhe kya yaad")


def _norm(s):
    return re.sub(r"\s+", " ", str(s).lower().strip().strip(" !.?"))


def _db(db_path):
    c = sqlite3.connect(db_path)
    c.execute("CREATE TABLE IF NOT EXISTS memory"
              "(id INTEGER PRIMARY KEY,text TEXT,ts REAL)")
    return c


def answer(q, db_path=None, gate=None):
    """Return dict(text, intent, verdict, state) or None to fall through."""
    ql = _norm(q)
    db_path = db_path or os.path.expanduser("~/search-cache.db")

    m = _FORGET.match(ql)
    if m and not any(w in ql for w in ("kaise", "how to")):
        target = m.group(1).strip()
        c = _db(db_path)
        rows = [r[0] for r in c.execute(
            "SELECT text FROM memory ORDER BY id DESC")]
        c.close()
        if target in ("", "sab", "sab kuch", "all", "everything"):
            n = len(rows)
            what = "saari %d yaadein" % n
        else:
            hits = [t for t in rows if target in _norm(t)]
            n = len(hits)
            what = "'%s' wali %d yaad" % (target, n)
        return {"intent": "memory-forget", "verdict": "WAITING_HAAN",
                "state": "waiting_haan", "confidence": 0.99,
                "text": ("Delete main bina haan ke nahi karunga, Iron Man. "
                         "%s mili. Pakka delete karna hai to bolo: "
                         "haan, delete karo. Abhi kuch delete nahi hua."
                         % what)}

    m = _REMEMBER.match(ql)
    if m:
        fact = m.group(1).strip()
        for cls, pat in _SECRET:
            if re.search(pat, fact):
                return {"intent": "memory-secret-refused",
                        "verdict": "REJECT_SECRET_NEVER_STORE",
                        "state": "done", "confidence": 0.99,
                        "text": ("Ye secret hai, Iron Man. Password, OTP, "
                                 "PIN ya key main yaad me kabhi store "
                                 "nahi karunga. Kuch store nahi hua.")}
        if gate is not None:
            v = gate.evaluate(
                claim=fact, source="founder_direct", confidence=0.95,
                evidence_id="live-voice-0705", scope="personal",
                memory_class="preference")
            if not str(v.get("verdict", "")).startswith("ADMIT"):
                return {"intent": "memory-held",
                        "verdict": v.get("verdict", "HOLD"),
                        "state": "done", "confidence": 0.95,
                        "text": ("Ye abhi yaad me nahi rakha, Iron Man. "
                                 "Gate verdict: %s. Kuch store nahi hua."
                                 % v.get("verdict", "HOLD"))}
        c = _db(db_path)
        rows = [r[0] for r in c.execute(
            "SELECT text FROM memory ORDER BY id DESC LIMIT 500")]
        if _norm(fact) in [_norm(t) for t in rows]:
            c.close()
            return {"intent": "memory-duplicate",
                    "verdict": "ALREADY_KNOWN", "state": "done",
                    "confidence": 0.99,
                    "text": ("Ye pehle se yaad hai, Iron Man: %s. "
                             "Duplicate nahi banaya." % fact)}
        c.execute("INSERT INTO memory(text,ts) VALUES (?,?)",
                  (fact, time.time()))
        c.commit()
        n = c.execute("SELECT COUNT(*) FROM memory").fetchone()[0]
        c.close()
        return {"intent": "memory-admitted", "verdict": "ADMIT",
                "state": "done", "confidence": 0.97,
                "text": ("Yaad rakh liya, Iron Man: %s. "
                         "(memory me kul %d entries, duplicate-free gate se)"
                         % (fact, n))}

    if any(w in ql for w in _RECALL) or ql in ("memory", "yaad"):
        c = _db(db_path)
        rows = [r[0] for r in c.execute(
            "SELECT text FROM memory ORDER BY id DESC LIMIT 500")]
        c.close()
        seen, uniq = {}, []
        for t in rows:
            k = _norm(t)
            seen[k] = seen.get(k, 0) + 1
            if seen[k] == 1:
                uniq.append(t)
        if not uniq:
            text = "Abhi kuch yaad store nahi hai, Iron Man."
        else:
            parts = []
            for t in uniq[:10]:
                dup = seen[_norm(t)]
                parts.append(t + (" (x%d purani duplicate)" % dup
                                  if dup > 1 else ""))
            text = "Mujhe ye yaad hai, Iron Man: " + "; ".join(parts)
        return {"intent": "memory-recall-clean", "verdict": "RECALL",
                "state": "done", "confidence": 0.97, "text": text}

    return None


def _self_test():
    import tempfile
    import memory_admission_gate as gate
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    checks = []

    def chk(name, cond):
        checks.append((name, bool(cond)))

    r = answer("yaad rakho train 6 baje hai", path, gate)
    chk("admit new", r and r["intent"] == "memory-admitted")
    r = answer("yaad rakho train 6 baje hai", path, gate)
    chk("duplicate blocked", r and r["intent"] == "memory-duplicate")
    r = answer("yaad rakho mera password hunter2 hai", path, gate)
    chk("secret refused", r and r["intent"] == "memory-secret-refused")
    r = answer("remember my otp is 123456", path, gate)
    chk("otp refused", r and r["intent"] == "memory-secret-refused")
    r = answer("bhool jao sab", path, gate)
    chk("forget haan", r and r["state"] == "waiting_haan"
        and "kuch delete nahi hua" in r["text"])
    r = answer("bhool jao train", path, gate)
    chk("forget target count", r and "1 yaad" in r["text"])
    r = answer("tumhe kya yaad hai", path, gate)
    chk("recall clean", r and r["intent"] == "memory-recall-clean"
        and r["text"].count("train 6 baje hai") == 1)
    chk("fallthrough weather", answer("aaj mausam kaisa hai", path, gate) is None)
    chk("fallthrough howto", answer("memory delete kaise karte hain", path, gate) is None)
    c = _db(path)
    n = c.execute("SELECT COUNT(*) FROM memory").fetchone()[0]
    c.close()
    chk("only one row stored", n == 1)
    os.unlink(path)
    bad = [n for n, ok in checks if not ok]
    print("SELF_TEST %d/%d %s" % (len(checks) - len(bad), len(checks),
                                  "PASS" if not bad else "FAIL " + str(bad)))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if _self_test() else 1)
