# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d2f206e2add79b93cb47743ca89118ef0e0234d9e0a452dfe8de3eda7357dbe3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""What does each S_k e2 / apply-back test run cost BEFORE pytest starts? (G)

`_run_effect_regression` and `_apply_back_gate` each copy the whole repository
(ignoring .git, __pycache__, .pytest_cache, *.pyc, logs and secrets) for EVERY
finding they judge, then run test_cmd there. This times that copy with the
runner's own `secret_ignore`, on a repository copy given as argv[1], and times
the cold imports the chosen test files pull in. No pytest is run.

Usage: python3 -B <this> REPO_COPY
"""
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

src = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(src), str(src / "bench")]
import reference_runner_v3 as R  # noqa: E402  (its secret_ignore)

for i in range(2):
    with tempfile.TemporaryDirectory() as td:
        t0 = time.monotonic()
        shutil.copytree(src, Path(td) / "sb", symlinks=True,
                        ignore=R.secret_ignore(".git", "__pycache__",
                                               ".pytest_cache", "*.pyc", "logs"))
        print(f"copytree pass {i}: {time.monotonic() - t0:.2f} s")

for mod in ("bench.dm._memory", "bench.dynamic_management", "bench.runner_core",
            "reference_runner_v3"):
    t0 = time.monotonic()
    r = subprocess.run([sys.executable, "-B", "-c",
                        f"import sys; sys.path[:0]=['.','bench']; import {mod}"],
                       cwd=src, capture_output=True, text=True)
    print(f"cold import {mod:28s} rc={r.returncode} {time.monotonic() - t0:.2f} s"
          + (f"  {r.stderr.strip().splitlines()[-1][:120]}" if r.returncode else ""))
