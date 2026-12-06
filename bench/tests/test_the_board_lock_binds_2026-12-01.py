"""B217 is MECHANISED: never 2 boards at once. Driven, not read.

★ IT WAS A RULE WITH NO MECHANISM. Both CLAUDE.md files said "never run 2 boards
concurrently" and nothing enforced it -- `hooks/pre-commit` held no lock, no pid
guard and no flock. MEASURED over the ledger's 150 determinate boards: 6 of 149
adjacent pairs OVERLAP IN TIME = 0.040268, Wilson [0.018584, 0.085062],
Clopper-Pearson [0.014919, 0.085585] on 2 routes agreeing to 5.20e-18. 8.68 h of
board time sits inside those overlaps, and at least 1 member of ALL 6 pairs
refused, because each board detects the other and both give up.

★ IT SLICES THE LIVE FILE'S OWN BYTES. A test of a hand-copied duplicate would
pass while `hooks/pre-commit` drifted, which is the defect this project records
as `execute-do-not-grep`. The lock block is extracted from the live hook at test
time by its marker comments and run under /bin/sh.

★ ITS OWN P-PASS FOUND A REAL DEFECT BEFORE THE LOCK SHIPPED. The first liveness
test refused only when `ps -o command=` contained the literal `pre-commit`, so a
holder invoked under any other name was judged "not a board" and the lock was
TAKEN FROM IT -- the exact collision the block exists to prevent. Driving these
bytes showed a second board acquiring a held lock.

★ AND ONE OF THESE TESTS WAS ITSELF WRONG, which is recorded rather than tidied
away: the pid-recycling case first paired a recycled pid with a lock created
milliseconds earlier, a state that cannot occur because recycling requires
elapsed time. The reachable state -- an OLD lock plus a live unrelated pid -- is
what is tested now, and the conservative fresh-lock case is pinned separately as
intended behaviour rather than left to look accidental.
"""
from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "pre-commit"
START = "# \u2605 B217 ENFORCED: NEVER 2 BOARDS AT ONCE."


def _slice_live_lock() -> str:
    src = HOOK.read_text(encoding="utf-8")
    i = src.index(START)
    tail = src.index("_cdsfl_take_lock || echo", i)
    j = src.index("\nfi\n", tail) + len("\nfi\n")
    block = src[i:j]
    assert "_cdsfl_take_lock" in block and "concurrent-board" in block
    assert block.rstrip().endswith("fi"), "the slice does not close the if"
    return block


HARNESS = """#!/bin/sh
set -u
CDSFL_EXIT_EXTRA="echo RECORDER_STILL_RUNS"
CDSFL_REFUSAL=""
_cdsfl_on_exit() {
    _rc=$?
    if [ -n "$CDSFL_EXIT_EXTRA" ]; then eval "$CDSFL_EXIT_EXTRA"; fi
    echo "REFUSAL=$CDSFL_REFUSAL"
    return $_rc
}
trap _cdsfl_on_exit EXIT
%s
echo "GOT_THE_LOCK pid=$$"
if [ -n "${HOLD:-}" ]; then sleep "$HOLD"; fi
exit 0
"""


@pytest.fixture()
def rig(tmp_path):
    h = tmp_path / "harness.sh"
    h.write_text(HARNESS % _slice_live_lock(), encoding="utf-8")
    h.chmod(0o755)
    home = tmp_path / "lockhome"
    home.mkdir()
    lock = home / "cdsfl_board.lock"

    def run(hold=None, timeout=40):
        env = dict(os.environ, TMPDIR=str(home))
        if hold:
            env["HOLD"] = str(hold)
        r = subprocess.run(["/bin/sh", str(h)], capture_output=True, text=True,
                           env=env, timeout=timeout, cwd=str(tmp_path))
        return r.returncode, r.stdout + r.stderr

    def clean():
        shutil.rmtree(lock, ignore_errors=True)

    return type("Rig", (), {"h": h, "home": home, "lock": lock,
                            "run": staticmethod(run),
                            "clean": staticmethod(clean)})


def test_a_single_board_takes_the_lock_and_releases_it(rig):
    rc, txt = rig.run()
    assert rc == 0 and "GOT_THE_LOCK" in txt, txt
    assert not rig.lock.exists(), "the lock was not released on exit"


def test_the_duration_recorder_still_runs(rig):
    """★ CDSFL_EXIT_EXTRA, NOT A SECOND `trap`. The hook's own header records
    that a second `trap ... EXIT` silently discarded its duration recorder."""
    rc, txt = rig.run()
    assert "RECORDER_STILL_RUNS" in txt, txt


def test_a_second_concurrent_board_is_refused(rig):
    first = subprocess.Popen(["/bin/sh", str(rig.h)],
                             env=dict(os.environ, TMPDIR=str(rig.home), HOLD="8"),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, cwd=str(rig.h.parent))
    try:
        for _ in range(80):
            if rig.lock.exists():
                break
            time.sleep(0.1)
        assert rig.lock.exists(), "the first board never took the lock"
        rc, txt = rig.run()
        assert rc == 1, f"the second board was NOT refused: {txt}"
        assert "B217" in txt, txt
        assert "REFUSAL=concurrent-board" in txt, (
            "the refusal must name its cause for the ledger (B128)")
    finally:
        first.wait(timeout=30)
    assert first.returncode == 0
    assert not rig.lock.exists()


def test_a_stale_lock_with_a_dead_holder_is_taken_over(rig):
    """A permanent block would be worse than the collision it prevents."""
    rig.lock.mkdir()
    (rig.lock / "pid").write_text("999999", encoding="utf-8")
    rc, txt = rig.run()
    assert rc == 0 and "GOT_THE_LOCK" in txt, txt


def test_pid_recycling_an_old_lock_with_a_live_unrelated_pid_is_taken_over(rig):
    sleeper = subprocess.Popen(["/bin/sh", "-c", "sleep 25"])
    try:
        rig.lock.mkdir()
        pidf = rig.lock / "pid"
        pidf.write_text(str(sleeper.pid), encoding="utf-8")
        old = time.time() - 3600          # past the 1800 s floor
        os.utime(pidf, (old, old))
        rc, txt = rig.run()
        assert rc == 0 and "GOT_THE_LOCK" in txt, txt
    finally:
        sleeper.kill()
        sleeper.wait()


def test_a_fresh_lock_with_a_live_pid_refuses_and_that_is_intended(rig):
    """CONSERVATIVE BY DESIGN, pinned so it cannot be mistaken for a bug.

    A lock created seconds ago whose holder is alive is treated as a live board
    whatever its process name: a brief wait beats a collision, and the refusal
    self-clears once the lock ages past the DERIVED bound.
    """
    sleeper = subprocess.Popen(["/bin/sh", "-c", "sleep 25"])
    try:
        rig.lock.mkdir()
        (rig.lock / "pid").write_text(str(sleeper.pid), encoding="utf-8")
        rc, txt = rig.run()
        assert rc == 1, txt
        assert "B217" in txt, txt
    finally:
        sleeper.kill()
        sleeper.wait()


@pytest.mark.parametrize("pid_body", ["", "not-a-number"])
def test_a_malformed_pid_file_does_not_block_for_ever(rig, pid_body):
    rig.lock.mkdir()
    (rig.lock / "pid").write_text(pid_body, encoding="utf-8")
    rc, txt = rig.run()
    assert rc == 0 and "GOT_THE_LOCK" in txt, txt


def test_a_lock_dir_with_no_pid_file_at_all(rig):
    rig.lock.mkdir()
    rc, txt = rig.run()
    assert rc == 0 and "GOT_THE_LOCK" in txt, txt


def test_the_live_hook_is_syntactically_valid(rig):
    """A syntax error in hooks/pre-commit blocks EVERY commit."""
    r = subprocess.run(["sh", "-n", str(HOOK)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_the_hook_git_actually_runs_is_the_one_we_edited(rig):
    """★ `a guarded mechanism can reach no caller`. core.hooksPath points
    somewhere; this asserts it points at the file this test slices."""
    hp = subprocess.run(["git", "config", "--get", "core.hooksPath"],
                        cwd=str(REPO), capture_output=True, text=True).stdout.strip()
    if not hp:
        live = REPO / ".git" / "hooks" / "pre-commit"
    else:
        live = pathlib.Path(hp) / "pre-commit"
    assert live.is_file(), f"git runs {live}, which does not exist"
    assert os.stat(live).st_ino == os.stat(HOOK).st_ino, (
        f"git runs {live} but this test slices {HOOK}; they are different files")
