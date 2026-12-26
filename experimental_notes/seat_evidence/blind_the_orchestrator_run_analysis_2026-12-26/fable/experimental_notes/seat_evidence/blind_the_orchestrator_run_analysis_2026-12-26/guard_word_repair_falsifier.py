# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 773f613dc0154bbe17af6ff92b9db6552925e4abe44ba57fff4fc83ba15331a6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Falsifier for the smaller repair of the guard-word rule: the REAL _read_verdict BEFORE (kept copy) and AFTER (real path).
Prints FALSIFIED and raises when the declared demonstration is not CONFIRMED after, when a row that must stay ERROR changes,
or when the new test passes on the reader BEFORE."""
import importlib.util, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]; HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
def load(p, name):
    spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
before = load(HERE / "before/falsifier_verify.py", "fv_before"); import bench.falsifier_verify as after
ROWS = [  # stdout, stderr, returncode, wanted after, what it is
    ("", "AssertionError: FALSIFIED: the duplicate guard accepted a repeat", 1, "CONFIRMED", "the case of the run (C0017)"),
    ("FALSIFIED", "AssertionError: FALSIFIED: precondition check in load() is skipped", 1, "CONFIRMED", "subject word precondition"),
    ("", "AssertionError: the duplicate guard accepted a repeat", 1, "ERROR", "the price: no declaration in the line"),
    ("", "AssertionError: test setup failed: policy was not mutated", 1, "ERROR", "pinned"),
    ("FALSIFIED", "AssertionError: setup failed: no target", 1, "ERROR", "declared elsewhere only"),
    ("", "AssertionError: NOT FALSIFIED, the guard held", 1, "ERROR", "a denial"),
    ("", "AssertionError: accepted tampered record", 1, "CONFIRMED", "pinned"),
    ("FALSIFIED: guard skipped on empty hash", "", 0, "CONFIRMED", "pinned"),
    ("NOT FALSIFIED: defect absent", "", 0, "REFUTED", "pinned"),
    ("", "AssertionError: FALSIFIED setup failed", 1, "ERROR", "THE KNOWN BREAK of this repair"),
]
bad = 0
for out, err, rc, want, what in ROWS:
    b, a = before._read_verdict(out, err, rc), after._read_verdict(out, err, rc); mark = "" if a == want else "  <-- not as wanted"
    bad += a != want and "KNOWN BREAK" not in what
    print(f"  before {b:9s} after {a:9s} wanted {want:9s} | {what}{mark}")
T = load(REPO / "bench/tests/test_exp43_fixes.py", "t43"); cls = next(c for c in vars(T).values() if isinstance(c, type) and hasattr(c, "test_a_guard_word_in_a_line_that_declares_the_fault_is_no_breakage"))
def run(reader):
    sys.modules["bench.falsifier_verify"]._read_verdict, keep = reader, sys.modules["bench.falsifier_verify"]._read_verdict
    try:
        res = []
        for n in ("test_a_guard_word_in_a_line_that_declares_the_fault_is_no_breakage", "test_setup_guard_assertion_is_error", "test_genuine_falsified_still_confirms", "test_genuine_assertion_still_confirms", "test_not_falsified_is_refuted"):
            try: getattr(cls(), n)(); res.append("pass")
            except AssertionError: res.append("FAIL")
        return res
    finally: sys.modules["bench.falsifier_verify"]._read_verdict = keep
ra, rb = run(after._read_verdict), run(before._read_verdict); print("tests of the existing file | after", ra, "| before", rb)
ok = not bad and ra == ["pass"] * 5 and rb == ["FAIL"] + ["pass"] * 4
print("REPAIR HOLDS (with its 1 known break)" if ok else "FALSIFIED"); assert ok
