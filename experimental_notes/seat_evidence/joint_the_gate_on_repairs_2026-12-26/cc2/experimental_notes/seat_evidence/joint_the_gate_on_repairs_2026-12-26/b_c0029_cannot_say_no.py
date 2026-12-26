# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b263a26d68578ecc5374511d7b44d9c0f393133cf3953c2b995e034e203c2318
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B item 3: an archived test NOT among the 122 that cannot say no. Runs exp44 C0029's stored test against a stub
bench.evidence with and without the method, and reads each outcome with the harness's own _read_verdict.
Usage: python3 -B b_c0029_cannot_say_no.py REPO"""
import json, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(REPO))
from bench.falsifier_verify import _read_verdict
rep = next((REPO / "bench/logs/exp44_evidence_locationkey_live_20260727T002705Z").glob("*_report.json"))
code = json.loads(rep.read_text(errors="replace"))["registry"]["entries"]["C0029"]["falsifier_code"]
verdicts = {}
for state, body in (("fault present (no load_json)", "class EvidenceBundle:\n    pass\n"),
                    ("fault repaired (load_json exists)", "class EvidenceBundle:\n    def load_json(self): pass\n")):
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td); (p / "bench").mkdir(); (p / "bench/__init__.py").write_text("")
        (p / "bench/evidence.py").write_text(body); (p / "t.py").write_text(code)
        r = subprocess.run([sys.executable, "-B", "-E", "-s", "t.py"], cwd=td, capture_output=True, text=True, timeout=60)
        v = _read_verdict(r.stdout, r.stderr, r.returncode, code, str(p / "t.py")); verdicts[state] = v  # as reverify_falsifier calls it, line 1783
        print(f"{state:34s} | exit {r.returncode} | last line: {(r.stdout + r.stderr).strip().splitlines()[-1][:70]!r} | checker: {v}")
assert "REFUTED" not in verdicts.values(), "it can say no"
print("FALSIFIED: no state of the target makes this test say REFUTED, and the note's rule does not count it")
