# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'chunked_recordability_2026-12-06', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6816feddec6014a436fdc8d3e1d166143cd402a049fb441c6e0566c9467e6207
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER (panel seat, 2026-12-06): `source_digest()` is blind to a NON-IGNORED
bench/logs/**/*_report.json, which guards rglob and assert on (e.g.
bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py). A report written
between legs leaves the digest unchanged, so a stitch can span 2 guard states.
Prints FALSIFIED while the defect is present; exits cleanly once fixed.
Usage: python3 -I scripts/the_suite_digest_is_blind_to_walked_logs_2026-12-06.py [repo]"""
import sys, subprocess, tempfile, pathlib, importlib.util, shutil
REAL = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("suite_record", REAL / "scripts/suite_record.py")
sr = importlib.util.module_from_spec(spec); spec.loader.exec_module(sr)
d = pathlib.Path(tempfile.mkdtemp())
shutil.copy(REAL / ".gitignore", d / ".gitignore")
run = lambda *a: subprocess.run(a, cwd=d, check=True, capture_output=True)
run("git", "init", "-q"); run("git", "add", "."); run("git", "-c", "user.email=x@x", "-c", "user.name=x", "commit", "-qm", "i")
sr.REPO = d
sr.OUT_OF_TREE_INPUTS = ()      # isolate from the host's memory folder
before = sr.source_digest()
p = d / "bench/logs/round_x/seat_report.json"; p.parent.mkdir(parents=True)
p.write_text('{"mode": "undeclared"}')
vis = subprocess.run(["git","status","--porcelain=v1","-z","-uall"],cwd=d,capture_output=True,text=True).stdout
print("git sees it (not ignored):", "seat_report.json" in vis)
after = sr.source_digest()
print("digest before", before, "after", after)
if before == after and "seat_report.json" in vis:
    print("FALSIFIED: a guard-walked, non-ignored report changed and the source digest did not")
