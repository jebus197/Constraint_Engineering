# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f8096d3191f60e4d8887d1553c6dd4de194a007ea13f4369ec58c1d1313f2229
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Over every different archived reply that writes FALSIFIER: in how many does the rule of
'tests that stand together below the last finding' change what `_tests_by_place` hands out,
and in how many of those is a withheld test 1 that stands inside the last finding's own
section (no heading, no '---' between that finding's opening line and the test)?
Runs the real reader; the rule is switched off in a copy of the function made from its source."""
import hashlib, inspect, json, pathlib, re, sys, textwrap, time
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import runner_core as rc
rc._log = lambda *a, **k: None
src = textwrap.dedent(inspect.getsource(rc._tests_by_place))
assert "if len({out[i][1] for i in tail}) > 1 and" in src
ns = dict(vars(rc))
exec(src.replace("if len({out[i][1] for i in tail}) > 1 and", "if False and")
        .replace("def _tests_by_place(", "def _off("), ns)
real, fired = rc._tests_by_place, []
def spy(ids, seat, response):
    on, off = real(ids, seat, response), ns["_off"](ids, seat, response)
    if on != off:
        fired.append((ids, response, on, off))
    return on
rc._tests_by_place = spy
seen, n, t0, inside = set(), 0, time.time(), []
for path in sorted((REPO / "bench/logs").rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
        continue
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        continue
    if not isinstance(d, dict) or not isinstance(d.get("response"), str) or "FALSIFIER" not in d["response"].upper():
        continue
    k = hashlib.sha256(d["response"].encode()).hexdigest()
    if k in seen:
        continue
    seen.add(k)
    before = len(fired)
    found = rc.parse_findings(str(d.get("model_label") or d.get("model_id") or "X"), 0, d["response"])
    n += bool(found)
    if len(fired) > before:
        print("FIRES:", path.relative_to(REPO), "| findings", len(found), flush=True)
print(f"replies {len(seen)}, with a finding {n}, the rule changes the outcome in {len(fired)}; {time.time()-t0:.0f} s")
