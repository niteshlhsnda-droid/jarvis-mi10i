# Jarvis on Mi 10i

An open-source personal AI phone project: a Xiaomi Mi 10i turned into a
voice-first assistant ("Jarvis") that answers directly on-device first,
and only reaches for search or a model when a local answer does not exist.

## Idea

Most assistants send every question to the cloud. Jarvis inverts that:

1. **Direct Answer organs** — small, tested Python modules that answer
   everyday questions (identity, battery, time, family, feelings, home,
   safety, learning) instantly on the phone, in Hindi/Hinglish/English,
   with zero tokens and no network.
2. **Capability Truth Gate** — money, sign-in, OTP, send, delete and
   publish requests never fake success. They stop and ask the owner
   for a clear yes ("haan") first.
3. **Memory Gate** — "remember this" dedupes, secrets are refused and
   never stored, and "forget everything" asks before deleting.
4. **Partner Question Engine** — classifies collaborator replies
   (proof landed / provisional / blocked / vague) and generates the
   next sharp question. Vague never advances.

Every organ ships with an on-phone self-test and is wired fail-open:
if an organ errors, the request falls through to the next layer instead
of breaking the assistant.

## Layout

- `organs/direct_answer_v17.py` — curiosity + honest limits
- `organs/direct_answer_v18.py` — home wisdom + year-end + relationships
- `organs/capability_gate_answer.py` — owner-approval gate
- `organs/memory_gate_answer.py` — dedupe / secret-refusal / forget gate
- `organs/partner_question_engine.py` — collaborator reply classifier

## Run the self-tests

```bash
python3 organs/direct_answer_v18.py
python3 organs/capability_gate_answer.py
python3 organs/memory_gate_answer.py
python3 organs/partner_question_engine.py
```

## Status

Actively maintained daily on a real Mi 10i (Android 12, Termux).
New Direct Answer organs land most days; each is verified live on the
phone before it counts. Personal data, credentials and device-specific
configuration are intentionally not in this repository.

## License

MIT — see `LICENSE`.
