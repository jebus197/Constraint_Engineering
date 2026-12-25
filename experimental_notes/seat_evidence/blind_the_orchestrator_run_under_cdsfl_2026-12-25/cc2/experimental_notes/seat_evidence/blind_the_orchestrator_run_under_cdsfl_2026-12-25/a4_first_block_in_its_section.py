# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e836bea5add4e07bf5c76b08201b90030e59782488d147f85ff4df3b46e34274
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Candidate repair P: of several blocks placed to 1 finding, take Python first and then the
FIRST in the reply, not the one under a bare label. Scores the 165 judged blocks and lists every
finding in the archive whose test changes."""
import collections, hashlib, json, pathlib, re, sys, inspect, textwrap
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "scripts")]
import runner_core as rc
rc._log = lambda *a, **k: None
SHIPPED = rc._attach_falsifiers
src = textwrap.dedent(inspect.getsource(SHIPPED)).replace(
    "placed, key=lambda p: (not _is_python(p[1]), not p[2])):",
    "placed, key=lambda p: not _is_python(p[1])):")
assert "key=lambda p: not _is_python(p[1])" in src
ns = dict(vars(rc)); exec(src, ns); CAND = ns["_attach_falsifiers"]
import importlib.util
spec = importlib.util.spec_from_file_location("w", REPO / "scripts" / "where_each_test_went_2026-12-25.py")
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
def judged(fn):
    rc._attach_falsifiers = fn
    counts, _, _ = w.score(old=False)
    return {k: w.share("since", k, counts) for k in ("simulated", "live")}, sorted((k[1:], v) for k, v in counts.items() if k[0] == "since" and k[2] not in ("right", "no test, left out"))
print("as shipped :", judged(SHIPPED))
print("candidate P:", judged(CAND))
rc._attach_falsifiers = SHIPPED
changed = []; seen = set()
for path in sorted(w.LOGS.rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000: continue
    got = w.reply_of(path)
    if got is None or "FALSIFIER" not in got[1].upper(): continue
    k = hashlib.sha256(got[1].encode()).hexdigest()
    if k in seen: continue
    seen.add(k)
    rc._attach_falsifiers = SHIPPED; a = rc.parse_findings(*got[:1], 0, got[1])
    rc._attach_falsifiers = CAND; b = rc.parse_findings(*got[:1], 0, got[1])
    rc._attach_falsifiers = SHIPPED
    for fa, fb in zip(a, b):
        if (fa.falsifier_code or "") != (fb.falsifier_code or ""):
            changed.append((str(path.relative_to(w.LOGS)), fa.finding_id))
print("replies", len(seen), "findings whose test changes", len(changed))
for c in changed: print(c)
