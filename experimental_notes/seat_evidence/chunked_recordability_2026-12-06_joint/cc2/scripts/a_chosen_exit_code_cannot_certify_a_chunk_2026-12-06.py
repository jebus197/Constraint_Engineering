# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'chunked_recordability_2026-12-06_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f133e5102166093867d5efc005289d8d7c9baec35e70fd31aa83d6e110676d98
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Can `pytest.exit(returncode=0|1)` make an early-ended chunk read as KNOWN?

Runs REAL pytest children on 5 scratch files and feeds each (rc, red, out) to the
REAL `chunk_outcome_is_unknown`, the same way `attempt()` derives them. Prints
FALSIFIED when an early-ended session is judged KNOWN, or when an ordinary
completed red or green session is judged UNKNOWN (over-refusal).
"""
import importlib.util, pathlib, re, subprocess, sys, tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "_cs", REPO / "scripts" / "chunked_suite_2026-11-30.py")
cs = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(REPO / "scripts"))
spec.loader.exec_module(cs)

CASES = {   # name: (body, ended_early)
    "exit_rc0_after_pass": ("import pytest\ndef test_a(): pass\n"
        "def test_b(): pytest.exit('x', returncode=0)\ndef test_c(): assert False\n", True),
    "exit_rc1_after_fail": ("import pytest\ndef test_a(): assert False\n"
        "def test_b(): pytest.exit('x', returncode=1)\ndef test_c(): assert False\n", True),
    "exit_default":        ("import pytest\ndef test_a(): pass\n"
        "def test_b(): pytest.exit('x')\ndef test_c(): assert False\n", True),
    "complete_green":      ("def test_a(): pass\ndef test_b(): pass\n", False),
    "complete_red":        ("def test_a(): pass\ndef test_b(): assert False\n", False),
}
bad = 0
with tempfile.TemporaryDirectory() as d:
    for name, (body, early) in CASES.items():
        f = pathlib.Path(d) / f"test_{name}.py"
        f.write_text(body)
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header",
                            "-p", "no:cacheprovider", str(f)], cwd=d,
                           capture_output=True, text=True)
        out = p.stdout + p.stderr
        summ = cs.summarise(out)
        red = sum(int(m.group(1).replace(",", "")) for m in cs.TOKEN.finditer(summ)
                  if m.group(2) in ("failed", "error", "errors"))
        unk = cs.chunk_outcome_is_unknown(p.returncode, red, out)
        unk_old = cs.chunk_outcome_is_unknown(p.returncode, red)
        ok = unk == early
        bad += not ok
        print(f"{name:22} rc={p.returncode} red={red} summary={summ!r:32} "
              f"unknown(rc,red)={unk_old!s:5} unknown(rc,red,out)={unk!s:5} "
              f"truth={early!s:5} {'ok' if ok else 'WRONG'}")
print("FALSIFIED" if bad else f"0 of {len(CASES)} wrong")
sys.exit(1 if bad else 0)
