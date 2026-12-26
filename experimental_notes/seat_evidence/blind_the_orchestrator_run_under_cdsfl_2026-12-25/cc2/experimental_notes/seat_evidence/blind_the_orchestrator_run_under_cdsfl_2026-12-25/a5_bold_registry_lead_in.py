# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9a98132c0eb22843efb5e2feb62424b10bcec94f21c80a44a177892b1eae0ac
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Candidate repair: a line that OPENS with a registry id (`**C0028** -- ...`, `- C0002:`) opens
a section owned by that entry, which is not a finding of the reply, so its test goes to nobody
rather than to the reply's last finding. Measures (1) the 165 judged blocks and (2) every
placement in the archive whose owner changes, printing each so it can be read."""
import collections, hashlib, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "scripts")]
import runner_core as rc
rc._log = lambda *a, **k: None
OLD = rc._SECTION_OPENS_RE
NEW = re.compile(OLD.pattern + r"|^\*\*(C\d{4})\b[^\n*]{0,40}\*\*[ \t]*(?:—|–|:)|^\*\*(C\d{4})[ \t]*(?:—|–|:)", OLD.flags)
import importlib.util
spec = importlib.util.spec_from_file_location("w", REPO / "scripts" / "where_each_test_went_2026-12-25.py")
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
def judged(pattern):
    rc._SECTION_OPENS_RE = pattern
    counts, found, all_ = w.score(old=False)
    return {k: w.share("since", k, counts) for k in ("simulated", "live")}, {k: v for k, v in counts.items() if k[0] == "since"}
print("as shipped :", judged(OLD))
print("candidate  :", judged(NEW))
rc._SECTION_OPENS_RE = OLD
changed = []; n = 0; seen = set()
for path in sorted(w.LOGS.rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000: continue
    got = w.reply_of(path)
    if got is None or "FALSIFIER" not in got[1].upper(): continue
    k = hashlib.sha256(got[1].encode()).hexdigest()
    if k in seen: continue
    seen.add(k); n += 1
    seat, text = got
    rc._SECTION_OPENS_RE = OLD; a = rc.parse_findings(seat, 0, text)
    rc._SECTION_OPENS_RE = NEW; b = rc.parse_findings(seat, 0, text)
    rc._SECTION_OPENS_RE = OLD
    for fa, fb in zip(a, b):
        if (fa.falsifier_code or "") != (fb.falsifier_code or ""):
            changed.append((str(path.relative_to(w.LOGS)), fa.finding_id, w.digest(fa.falsifier_code or ""), w.digest(fb.falsifier_code or "") if fb.falsifier_code else "-"))
print("replies", n, "findings whose test changes", len(changed))
for c in changed: print(c)
