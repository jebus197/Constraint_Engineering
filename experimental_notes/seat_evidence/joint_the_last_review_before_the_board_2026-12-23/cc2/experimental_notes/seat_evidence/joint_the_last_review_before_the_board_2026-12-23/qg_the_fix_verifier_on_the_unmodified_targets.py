# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 69fadfcdd285fe5b92a4a3dc621a439c56ae3855c1a3aff21c4ae0a9c477f25a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Can the fix verifier close ANY fix on each B20 target? (question G)

`bench/bugzilla_loop.attempt_close` closes a finding only on
`VerificationOutcome.PASS`, which needs ruff AND mypy AND bandit to pass on the
patched copy of the target, plus the run's test_cmd. If the UNMODIFIED target
already fails one of the 3 static tools, a fix that does not also clean that
up can never close, and the run reads as one whose fixes all failed.

This calls the REAL `run_verification` on a byte copy of each target, named the
way `apply_fix_to_sandbox` names its copy, with test_cmd=None, so no pytest
runs. It prints FALSIFIED if any target fails a static tool unmodified.

Run from the repository root:  python3 -B <this file>
"""
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bugzilla_loop import run_verification  # noqa: E402  the real verifier

bad = []
for rel in ("bench/dm/_memory.py", "bench/runner_core.py"):
    d = tempfile.mkdtemp(prefix="qg_")
    copy = Path(d) / f"bugzilla_sandbox_x_{Path(rel).name}"
    shutil.copyfile(REPO / rel, copy)
    v = run_verification(copy, None, timeout=120)
    print(f"{rel:24s} outcome={v.outcome.name} ruff={v.ruff_passed} "
          f"mypy={v.mypy_passed} bandit={v.bandit_passed} "
          f"test_skipped={v.test_skipped} {v.elapsed_s}s")
    for f in v.failures:
        print("    failure:", f.replace("\n", " | ")[:300])
    if not (v.ruff_passed and v.mypy_passed and v.bandit_passed):
        bad.append(rel)
    shutil.rmtree(d, ignore_errors=True)

if bad:
    print(f"FALSIFIED: unmodified target(s) fail a static check: {bad}")
else:
    print("clean: both unmodified targets pass ruff, mypy and bandit")
