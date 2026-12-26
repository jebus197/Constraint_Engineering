# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a4b651732fcbece4a4d084b840e058a5953bf8e8cf63ada6ced3da7bc0d524a7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Falsifier for the structural branch on a declared convergence (bench/runner_core.py, after the guard on CONVERGED).

The REAL parser, BEFORE (kept copy) and AFTER (real path), on every archived reply that uses field envelopes (189 files):
which findings does the repair no longer make? Expected: only declarations, and every finding of the orchestrator run stays.
Then the 2 tests of the existing test file are called with a stand-in for pytest's capsys, on both parsers.
Prints FALSIFIED and raises when a finding that is no declaration is lost, or when the new test rows pass BEFORE."""
import importlib.util, io, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]; HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "bench")); sys.path.insert(0, str(REPO))
def load(p, name):
    spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
import runner_core as after                                   # the real path, as the tests import it
before = load(HERE / "before/runner_core.py", "runner_core_before")
quiet = io.StringIO(); lost, files, made = [], 0, [0, 0]
real_err = sys.stderr
for p in sorted((REPO / "bench/logs").glob("*/r[0-9]*_*.json")):
    try: d = json.loads(p.read_text(errors="replace"))
    except Exception: continue
    resp = d.get("response") or ""
    if not isinstance(resp, str) or after.FIELD_BEGIN_PREFIX not in resp: continue
    files += 1; seat = str(d.get("model_id") or d.get("model") or "X-SIM"); rnd = int(re.match(r"r(\d+)_", p.name)[1])
    sys.stderr = quiet
    try: b, a = before.parse_findings(seat, rnd, resp), after.parse_findings(seat, rnd, resp)
    finally: sys.stderr = real_err
    made[0] += len(b); made[1] += len(a); ids = {f.finding_id for f in a}
    lost += [(p.parent.name[:36], seat, f.finding_id, " ".join(f.description.split())[:60]) for f in b if f.finding_id not in ids]
    assert not ({f.finding_id for f in a} - {f.finding_id for f in b}), ("the repair made a finding that was not there", p)
print("replies with envelopes", files, "| findings before", made[0], "after", made[1], "| no longer made", len(lost))
for l in lost: print("   ", l)
not_declared = [l for l in lost if not re.search(r"CONVERG", " ".join(l[3].split()[:3]), re.I)]
class Capsys:                                                  # pytest's capsys, as far as these 2 tests use it
    def __enter__(self): self.buf = io.StringIO(); sys.stderr = self.buf; return self
    def __exit__(self, *a): sys.stderr = real_err
    def readouterr(self):
        v = self.buf.getvalue(); self.buf.seek(0); self.buf.truncate(); return type("O", (), {"err": v, "out": ""})()
T = load(REPO / "bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py", "tt")
def run_tests(parser):
    T.runner_core = parser; out = []
    for fn in (T.test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding, T.test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number):
        try:
            with Capsys() as c: fn(c) if fn.__code__.co_argcount else fn()
            out.append("pass")
        except AssertionError as e: out.append("FAIL " + str(e)[:50])
    return out
ra, rb = run_tests(after), run_tests(before); print("the 2 existing tests | after:", ra, "| before:", rb)
ok = not not_declared and len(lost) >= 2 and ra == ["pass", "pass"] and rb[0].startswith("FAIL") and rb[1] == "pass"
print("REPAIR HOLDS" if ok else "FALSIFIED"); assert ok
