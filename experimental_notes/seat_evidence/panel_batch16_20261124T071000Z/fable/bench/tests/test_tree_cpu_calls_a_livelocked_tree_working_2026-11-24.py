# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 60b93adcd03f35b67262203e52e12058d2add8a5e2b359fbd4edc94eb1c4e383
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""B245's proposed tree-CPU probe reports a livelocked, genuinely hung tree as working.

DESTINATION `bench/tests/`. 2026-11-24, panel seat, batch-16 review target 5.
Subject: the FIX PROPOSED in entry B245 -- "Sum CPU time over the descendant
TREE rooted at the watched pid ... and treat advancement anywhere in the tree
as advancement" -- and specifically its justifying claim that "a genuinely
hung tree ... every member is frozen by definition".

THE COUNTEREXAMPLE, CONSTRUCTED AND EXECUTED. A parent blocks forever on a
child; the child busy-spins on a condition that can never become true. The
tree is genuinely hung -- by construction it can never terminate -- yet the
child's CPU time advances continuously. The tree probe therefore reads
"advanced" and the watchdog's `advanced` branch prints QUIET BUT WORKING
against a run that will never finish. B245's claim defines "hung" as
zero-CPU, which makes it circular: deadlock implies frozen, livelock does
not, and livelock is hung in the only sense the operator cares about.

WHAT THIS DOES NOT REFUTE. The tree probe is still STRICTLY BETTER than the
single-pid probe (which false-alarms on healthy nested work, B245's own
near-miss at 15.32 s). This test bounds what the fix buys: it removes the
false STALLED on working trees and ADDS a false WORKING on spinning hung
trees. The residual discriminator for the spin case is progress of OUTPUT,
not of CPU -- which the probe should say, rather than claiming the hung case
is covered by definition.
"""
from __future__ import annotations

import subprocess
import sys
import time

CHILD = r"""
import subprocess, sys
spin = subprocess.Popen([sys.executable, "-c",
    "x=0\nwhile True:\n    x += 1\n"])   # can never become true: hung by construction
spin.wait()                               # parent blocks forever: frozen member
"""


def _cpu_seconds(pid: int) -> float:
    """The watchdog's probe semantics -- cumulative CPU of 1 pid. `ps` is
    denied in this panel sandbox, so psutil supplies the same number
    (user+system cputime, which is what `ps -o cputime=` prints)."""
    import psutil
    try:
        t = psutil.Process(pid).cpu_times()
        return float(t.user + t.system)
    except psutil.NoSuchProcess:
        return 0.0


def _descendants(pid: int) -> list:
    """B245's proposed walk, transitively -- children(recursive=True) is the
    `pgrep -P` fixpoint."""
    import psutil
    try:
        return [c.pid for c in psutil.Process(pid).children(recursive=True)]
    except psutil.NoSuchProcess:
        return []


def _tree_cpu(pid: int) -> float:
    return _cpu_seconds(pid) + sum(_cpu_seconds(c) for c in _descendants(pid))


def test_the_tree_probe_reports_progress_on_a_run_that_can_never_finish():
    parent = subprocess.Popen([sys.executable, "-c", CHILD])
    try:
        time.sleep(1.5)                       # let the spinner accrue CPU
        before_tree = _tree_cpu(parent.pid)
        before_parent = _cpu_seconds(parent.pid)
        time.sleep(2.5)
        after_tree = _tree_cpu(parent.pid)
        after_parent = _cpu_seconds(parent.pid)
        assert parent.poll() is None, "the hung construction exited; invalid run"
        #: the single-pid probe (current instrument) sees a frozen parent...
        assert after_parent - before_parent < 0.5, (
            f"parent CPU advanced {after_parent - before_parent:.2f}s; the "
            f"frozen-parent construction failed")
        #: ...while B245's tree probe sees advancement on a tree that is
        #: GENUINELY HUNG: its spin condition is `while True`, unsatisfiable.
        assert after_tree - before_tree > 0.5, (
            "tree CPU did not advance; the livelock construction failed")
    finally:
        import psutil
        try:
            kids = psutil.Process(parent.pid).children(recursive=True)
        except psutil.NoSuchProcess:
            kids = []
        for c in kids:
            try:
                c.kill()
            except psutil.NoSuchProcess:
                pass
        parent.kill()
        parent.wait()
