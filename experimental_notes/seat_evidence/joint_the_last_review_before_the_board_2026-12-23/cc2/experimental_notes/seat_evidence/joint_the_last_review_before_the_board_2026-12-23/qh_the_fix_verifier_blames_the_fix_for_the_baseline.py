# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4c604be70d9435550a3a2311c10dcd00c6e0f6ae31b856b54e1002cbbdce73c1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""H: does the fix verifier refuse a fix for a defect the fix did not introduce?

`bench/bugzilla_loop.attempt_close` runs ruff, mypy and bandit on the patched copy
and closes only on PASS. Both B20 targets FAIL those tools UNMODIFIED
(qg_the_fix_verifier_on_the_unmodified_targets.py), so on them a fix that changes
nothing a tool can see is refused -- the verdict does not depend on the fix.

Imports the REAL module. Prints FALSIFIED if:
  A. a statically neutral fix (a trailing comment) on either REAL target is refused;
  or if any control that MUST still be refused is closed:
  B. a fix adding a new unused import (new ruff diagnostic);
  C. a fix adding a new type error (new mypy diagnostic);
  D. a mypy that is not installed (the tool gave no verdict, at baseline or after);
  E. a fix that adds a SECOND copy of a diagnostic the baseline already has once.
test_cmd is None throughout, so no pytest runs. Exits cleanly when none holds.

Run from the repository root:  python3 -B <this file>
"""
import sys
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bugzilla_loop as bz  # noqa: E402  the real verifier

MEM = REPO / "bench/dm/_memory.py"
CORE = REPO / "bench/runner_core.py"
LOG = 'logger = logging.getLogger("cdsfl.memory")'


def fix(old, new, hint):
    return f"<<<< SEARCH {hint}\n{old}\n==== REPLACE\n{new}\n>>>>"


def close(old, new, target):
    a = bz.attempt_close({"finding_id": "T", "proposed_fix": fix(old, new, target.name)},
                         target)
    return a.closed, a.reason.replace("\n", " | ")[:170]


failed = []
core_line = next(l for l in CORE.read_text().splitlines() if l.startswith("REPO_ROOT = "))
for label, target, old, new in (
        ("A1 neutral fix, _memory.py", MEM, LOG, LOG + "  # neutral"),
        ("A2 neutral fix, runner_core.py", CORE, core_line, core_line + "  # neutral")):
    ok, why = close(old, new, target)
    print(f"{label:44s} closed={ok}  {why}")
    if not ok:
        failed.append(label)

controls = (
    ("B  new unused import (ruff)", MEM, LOG, "import os\n" + LOG),
    ("C  new type error (mypy)", MEM, LOG, 'logger: int = logging.getLogger("cdsfl.memory")'),
    ("E  second copy of the baseline's unused import", MEM, LOG,
     "from dataclasses import field as _field2\n" + LOG),
)
for label, target, old, new in controls:
    ok, why = close(old, new, target)
    print(f"{label:44s} closed={ok}  {why}")
    if ok:
        failed.append(label)

real = bz._run_tool
bz._run_tool = lambda cmd, timeout=60: ((False, "tool not installed: no module named mypy")
                                        if "mypy" in cmd else real(cmd, timeout=timeout))
_orig_diag = getattr(bz, "_tool_diagnostics", None)
try:
    ok, why = close(LOG, LOG + "  # neutral", MEM)
finally:
    bz._run_tool = real
print(f"{'D  mypy not installed':44s} closed={ok}  {why}")
if ok:
    failed.append("D")

print(f"FALSIFIED: {failed}" if failed else "clean: neutral fixes close, every control is refused")
