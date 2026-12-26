# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 39106dbf212ab9d352bece9607140a0aaa4fc8b256b27f2fe61635c4988614a7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for Q3 pair 2. Imports the REAL bench/runner_core.py (with the added branch) and builds the old one from the
same text with the branch taken out. Without pytest:
1. the 3 declaration tests of bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py, with a capsys stand-in;
2. the new test against the OLD module: prints FALSIFIED if the old code makes a finding of a CONVERGENCE declaration;
3. all 36 replies of the run through parse_findings, old against new: what changes (expected: only the 2 declarations)."""
import sys, io, json, pathlib, importlib.util, contextlib, types
ROOT = pathlib.Path(".").resolve(); sys.path[:0] = [str(ROOT / "bench"), str(ROOT / "bench/tests")]
import runner_core as new
src = (ROOT / "bench/runner_core.py").read_text()
a = src.index("        # AND ONE THAT BEGINS CONVERGENCE AND CLAIMS NOTHING"); b = src.index("            continue\n", src.index("carries no severity, test or repair")) + len("            continue\n")
old = types.ModuleType("runner_core_old"); old.__file__ = str(ROOT / "bench/runner_core.py"); sys.modules["runner_core_old"] = old
exec(compile(src[:a] + src[b:], old.__file__, "exec"), old.__dict__)
spec = importlib.util.spec_from_file_location("t_vendor", ROOT / "bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
class Cap:
    def __init__(s): s.buf = io.StringIO()
    def readouterr(s):
        v = s.buf.getvalue(); s.buf.seek(0); s.buf.truncate(); return types.SimpleNamespace(out="", err=v)
def call(fn, mod):
    T.runner_core = mod; cap = Cap()
    with contextlib.redirect_stderr(cap.buf): fn(cap) if fn.__code__.co_argcount else fn()
names = ["test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number",
         "test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding",
         "test_a_declaration_that_begins_convergence_and_claims_nothing_is_no_finding"]
for n in names: call(getattr(T, n), new)
print(f"1. {len(names)} of {len(names)} declaration tests pass on the new code")
try: call(getattr(T, names[2]), old); print("2. the new test passes on the OLD code too: it does not discriminate")
except AssertionError: print("2. FALSIFIED: on the old code a declaration beginning CONVERGENCE is made a finding")
moved = []
for p in sorted((ROOT / "bench/logs/orchestrator_sim_20261225T234012Z").glob("r[0-9]_*.json")):
    d = json.loads(p.read_text()); r = int(p.name[1]); seat = d["model_label"]
    with contextlib.redirect_stderr(io.StringIO()):
        f0 = sorted(f.finding_id for f in old.parse_findings(seat, r, d["response"])); f1 = sorted(f.finding_id for f in new.parse_findings(seat, r, d["response"]))
    if f0 != f1: moved.append((p.name.split("_2026")[0], sorted(set(f0) - set(f1)), sorted(set(f1) - set(f0))))
print("3. replies whose findings change, (reply, no longer made, newly made):", moved)
assert len(moved) == 2 and all(not added for _, _, added in moved)
