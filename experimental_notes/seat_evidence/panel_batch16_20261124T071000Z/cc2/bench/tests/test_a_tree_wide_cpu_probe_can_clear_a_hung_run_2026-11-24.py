# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ea64a1727f7dd6fc0f1de9af416b8e17316312ad97bcc29c3903fa29cd49ca9c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""B245's proposed repair converts a false ALARM into a false ALL-CLEAR.

DESTINATION `bench/tests/`. Written 2026-11-24 by the batch-16 review seat.

THE SUBJECT. `scripts/cy_watchdog_2026-10-02.py` decides a stall from
`_cpu_seconds(pid)` on the single watched pid: when the log has been quiet past
the threshold it re-samples 1 s later and, if cumulative CPU advanced by more
than 0.02 s, emits QUIET BUT WORKING; otherwise STALLED, which instructs a
session to "pause, diagnose, repair, resume". Entry B245 measures a
near-false-alarm -- the work ran 2 levels below the watched pid, 15.32 s short of
tripping -- and proposes summing CPU over the DESCENDANT TREE.

B245's DEFECT DIAGNOSIS IS CORRECT and `test_the_single_pid_probe_misses_deep_work`
reproduces it. The repair's hazard runs the other way and nothing in B245
measures it.

THE WORKLOAD THAT DEFEATS THE TREE SUM, and it is this project's own shape rather
than a contrived one: **a descendant that BUSY-POLLS for a condition that can
never become true, while the process doing the real work is blocked forever.** A
retry-until-ready loop, a spin on a lock file, a poll for a sentinel another
process will never write. Tree CPU climbs monotonically, nothing progresses, and
no log byte is ever written again. The acceptance bar is 0.02 s of CPU per 1 s
sample -- **2 per cent of 1 core** -- so a single polling descendant pins the
discriminator to QUIET BUT WORKING for as long as the hang lasts.

WHAT IS AND IS NOT NEW, because this is what keeps the finding honest. The
named-pid probe has the SAME blind spot when the watched process itself
busy-waits; `test_a_busy_wait_defeats_the_named_pid_probe_too` demonstrates that.
So the tree sum does not CREATE the false all-clear -- it WIDENS its surface from
1 process to the whole descendant tree, and B245 reports no measurement of the
widening. Under the additive standard a replacement needs a committed measurement
showing it DOMINATES on a named property. B245 measures sensitivity (it catches
deep work) and leaves specificity (it still refuses a hang) unmeasured.

★ WHY THE CPU READ HERE IS NOT `ps`. The panel sandbox denies `ps` outright --
`PermissionError: [Errno 1] Operation not permitted: 'ps'` -- so the subject's
`_cpu_seconds` returns None for every pid under confinement, and the watchdog's
`advanced` flag is then False by construction, so it reports STALLED with
"(CPU time unavailable)". That is fail-LOUD and is the safe direction, so it is
not the defect under review; but it means the subject's own reader cannot be
exercised here. `cpu_of` therefore uses the subject's `_cpu_seconds` when it
works and `psutil.Process.cpu_times` when `ps` is denied, and
`test_which_cpu_route_this_run_used` prints which route decided. The THRESHOLD
and the DECISION RULE are the subject's, read from its source, not retyped
constants. On a machine where `ps` is permitted this file exercises the real
reader with no change.

Run:  python3 -m pytest -q -s bench/tests/test_a_tree_wide_cpu_probe_can_clear_a_hung_run_2026-11-24.py
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import subprocess
import sys
import textwrap
import time

import pytest

psutil = pytest.importorskip("psutil")

REPO = next(c for c in [pathlib.Path(__file__).resolve(),
                        *pathlib.Path(__file__).resolve().parents]
            if (c / "hooks" / "pre-commit").is_file() and (c / "bench").is_dir())
WATCHDOG = REPO / "scripts" / "cy_watchdog_2026-10-02.py"
SAMPLE_GAP = 1.0


def _watchdog():
    spec = importlib.util.spec_from_file_location("_cy_watchdog_under_test", WATCHDOG)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_cy_watchdog_under_test"] = m
    spec.loader.exec_module(m)
    return m


def advance_floor() -> float:
    """The subject's own acceptance bar, PARSED from its source, not retyped."""
    src = WATCHDOG.read_text(encoding="utf-8")
    m = re.search(r"again > cpu \+ ([0-9.]+)", src)
    assert m, "the watchdog's CPU-advance comparison changed shape"
    return float(m.group(1))


FLOOR = advance_floor()


def ps_is_permitted() -> bool:
    try:
        subprocess.run(["ps", "-o", "cputime=", "-p", str(1)],
                       capture_output=True, text=True, timeout=10)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


PS_OK = ps_is_permitted()


def cpu_of(mod, pid: int) -> float:
    if PS_OK:
        v = mod._cpu_seconds(pid)
        if v is not None:
            return v
    try:
        return sum(psutil.Process(pid).cpu_times()[:2])
    except Exception:                                       # noqa: BLE001
        return 0.0


def test_which_cpu_route_this_run_used():
    print(f"\n  advance floor parsed from the subject: {FLOOR} s")
    print(f"  `ps` permitted in this sandbox: {PS_OK}  "
          f"-> CPU route = {'subject _cpu_seconds' if PS_OK else 'psutil fallback'}")
    assert FLOOR > 0


def test_the_subject_reports_stalled_when_the_cpu_read_is_unavailable():
    """SCOPE. Under confinement the subject fails LOUD, which is not the defect."""
    src = WATCHDOG.read_text(encoding="utf-8")
    assert "advanced = (cpu is not None" in src
    assert "(CPU time unavailable)" in src
    if not PS_OK:
        mod = _watchdog()
        assert mod._cpu_seconds(1) is None, (
            "`ps` is denied yet _cpu_seconds returned a value")


# --------------------------------------------------------------------------- #
# B245's proposed mechanism, implemented to its own description.
# The drafted patch `scripts/patch_the_stall_probe_walks_the_tree_2026-11-24.py`
# is NOT in this tree -- the brief states it lives in the session scratchpad --
# so what is tested is the MECHANISM B245 specifies: sum CPU over descendants.
# --------------------------------------------------------------------------- #
def descendants(pid: int) -> "list[int]":
    try:
        return [c.pid for c in psutil.Process(pid).children(recursive=True)]
    except Exception:                                       # noqa: BLE001
        return []


def tree_cpu(mod, pid: int) -> float:
    return cpu_of(mod, pid) + sum(cpu_of(mod, k) for k in descendants(pid))


def _sample(fn, gap=SAMPLE_GAP):
    a = fn()
    time.sleep(gap)
    b = fn()
    return a, b, b - a


def watchdog_verdict(delta: float) -> str:
    """The subject's decision rule, applied to a measured CPU delta."""
    return "QUIET BUT WORKING" if delta > FLOOR else "STALLED"


# --------------------------------------------------------------------------- #
# The hung workload: a grandchild polls forever; the parent is blocked forever.
# --------------------------------------------------------------------------- #
HUNG_TREE = textwrap.dedent("""
    import os, subprocess, sys, pathlib
    sentinel = sys.argv[1]           # a file NOTHING will ever create
    log = pathlib.Path(sys.argv[2])  # the watchdog's log: never grows again
    log.write_text("starting the run\\n")
    # LEVEL 2: a descendant that busy-polls for a condition that never holds.
    # No sleep, no I/O, no progress -- a retry-until-ready loop whose
    # precondition is unsatisfiable.
    kid = subprocess.Popen([sys.executable, "-c",
        "import os,sys\\nn=0\\nwhile not os.path.exists(sys.argv[1]):\\n    n+=1\\n",
        sentinel])
    # LEVEL 1 (the WATCHED pid): blocked forever on a pipe nothing writes.
    r, w = os.pipe()
    os.read(r, 1)                    # never returns; no CPU accrues here
""")


@pytest.fixture()
def hung_run(tmp_path):
    log = tmp_path / "run.log"
    proc = subprocess.Popen(
        [sys.executable, "-c", HUNG_TREE, str(tmp_path / "never_created"), str(log)])
    deadline = time.time() + 20
    while time.time() < deadline and not descendants(proc.pid):
        time.sleep(0.2)
    assert descendants(proc.pid), "the descendant never started; the test is void"
    time.sleep(1.0)
    yield proc, log
    for p in descendants(proc.pid):
        try:
            psutil.Process(p).kill()
        except Exception:                                   # noqa: BLE001
            pass
    proc.kill()
    proc.wait(timeout=15)


def test_the_run_really_is_hung(hung_run):
    """PREMISE. The log is a fixed point and the watched pid is blocked."""
    proc, log = hung_run
    size = log.stat().st_size
    time.sleep(2.0)
    assert log.stat().st_size == size, "the log grew; this run is not hung"
    assert proc.poll() is None, "the run ended; it was not hung"


def test_the_single_pid_probe_misses_deep_work(hung_run):
    """B245's OWN FINDING, reproduced: the watched pid's CPU does not advance."""
    mod = _watchdog()
    proc, _ = hung_run
    before, after, delta = _sample(lambda: cpu_of(mod, proc.pid))
    print(f"\n  named-pid CPU {before:.3f} -> {after:.3f} s, delta {delta:.4f} s"
          f"  -> verdict {watchdog_verdict(delta)}")
    assert delta <= FLOOR, delta
    assert watchdog_verdict(delta) == "STALLED"


def test_the_tree_sum_reports_progress_on_a_genuinely_hung_run(hung_run):
    """★ THE FALSIFIER. Tree CPU climbs; the run is hung; the verdict flips."""
    mod = _watchdog()
    proc, log = hung_run
    before, after, delta = _sample(lambda: tree_cpu(mod, proc.pid))
    named = cpu_of(mod, proc.pid)
    size = log.stat().st_size
    time.sleep(0.5)
    still_hung = (log.stat().st_size == size and proc.poll() is None)

    print(f"\n  descendants {descendants(proc.pid)}")
    print(f"  named-pid CPU {named:.3f} s (flat) -> single-pid verdict STALLED")
    print(f"  TREE CPU {before:.3f} -> {after:.3f} s over {SAMPLE_GAP} s, "
          f"delta {delta:.4f} s (floor {FLOOR}) -> tree verdict "
          f"{watchdog_verdict(delta)}")
    print(f"  log still frozen and process still alive: {still_hung}")
    if watchdog_verdict(delta) == "QUIET BUT WORKING" and still_hung:
        print("FALSIFIED")
    assert still_hung
    assert delta > FLOOR, (
        f"tree CPU advanced only {delta:.4f} s; the workload did not reproduce")
    raise AssertionError(
        f"FALSIFIED: tree-wide CPU advanced {delta:.4f} s in {SAMPLE_GAP} s, over "
        f"the subject's {FLOOR} s floor, so B245's probe emits QUIET BUT WORKING "
        f"-- while the log is a fixed point, the watched pid is blocked forever on "
        f"a pipe, and the only active descendant polls for a condition that can "
        f"never hold. A hang reported as healthy.")


def test_a_busy_wait_defeats_the_named_pid_probe_too(tmp_path):
    """SCOPE, and it is what keeps this finding honest.

    The false all-clear is NOT created by B245: a watched process that itself
    busy-waits already defeats the single-pid probe. B245 widens the surface
    from 1 process to the descendant tree; it does not open it.
    """
    mod = _watchdog()
    proc = subprocess.Popen(
        [sys.executable, "-c",
         "import os,sys\nn=0\nwhile not os.path.exists(sys.argv[1]):\n    n+=1\n",
         str(tmp_path / "never")])
    try:
        time.sleep(1.0)
        _, _, delta = _sample(lambda: cpu_of(mod, proc.pid))
        print(f"\n  self-busy-waiting pid: named-pid CPU delta {delta:.4f} s "
              f"-> verdict {watchdog_verdict(delta)}")
        assert watchdog_verdict(delta) == "QUIET BUT WORKING", delta
    finally:
        proc.kill()
        proc.wait(timeout=15)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "-s"]))
