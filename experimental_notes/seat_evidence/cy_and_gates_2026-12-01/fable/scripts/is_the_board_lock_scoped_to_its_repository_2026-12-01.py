# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'cy_and_gates_2026-12-01', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 94feb96f0cc5302b690e1163a8bea8778532d6a566d2b49129b417a7fc979f51
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Is the B217 board lock scoped to the REPOSITORY it protects?

Usage:
  python3 scripts/is_the_board_lock_scoped_to_its_repository_2026-12-01.py [--hook PATH]

Slices the live lock block out of hooks/pre-commit, exactly as
bench/tests/test_the_board_lock_binds_2026-12-01.py does, and runs it in
throwaway git repositories under a throwaway TMPDIR. 2 questions:
  A. a board is running in repository X. Is a hook in an UNRELATED repository Y
     refused? It must NOT be: the suite holds tests that run this hook in
     scratch repositories, and they would go red whenever a real board runs.
  B. 2 boards start in the SAME repository from sessions whose TMPDIR differs.
     Is the 2nd refused? It MUST be, or the lock excludes nothing.
Prints FALSIFIED and exits 1 if either answer is wrong. Writes only inside a
temporary directory it removes.

Panel round 2026-12-01, fable seat.
"""
from __future__ import annotations
import argparse
import os
import pathlib
import shutil
import subprocess
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parent.parent
START = "# ★ B217 ENFORCED: NEVER 2 BOARDS AT ONCE."
HARNESS = """#!/bin/sh
set -u
CDSFL_EXIT_EXTRA=""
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


def lock_block(hook: pathlib.Path) -> str:
    src = hook.read_text(encoding="utf-8")
    i = src.index(START)
    tail = src.index("_cdsfl_take_lock || echo", i)
    return src[i:src.index("\nfi\n", tail) + len("\nfi\n")]


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hook", default=str(REPO / "hooks" / "pre-commit"))
    a = ap.parse_args(argv)
    root = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_lockscope_"))
    wrong = []
    try:
        # the harness is named pre-commit, as git names the real one
        h = root / "pre-commit"
        h.write_text(HARNESS % lock_block(pathlib.Path(a.hook)), encoding="utf-8")
        h.chmod(0o755)
        x, y = root / "x", root / "y"
        t1, t2 = root / "tmp1", root / "tmp2"
        for d in (x, y, t1, t2):
            d.mkdir()
        for d in (x, y):
            subprocess.run(["git", "init", "-q", str(d)], check=True)

        def start(repo, tmp, hold):
            env = dict(os.environ, TMPDIR=str(tmp), HOLD=str(hold))
            p = subprocess.Popen(["/bin/sh", str(h)], cwd=str(repo), env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True)
            time.sleep(1.0)
            return p

        def once(repo, tmp):
            env = dict(os.environ, TMPDIR=str(tmp))
            r = subprocess.run(["/bin/sh", str(h)], cwd=str(repo), env=env,
                               capture_output=True, text=True, timeout=30)
            return r.returncode, r.stdout + r.stderr

        first = start(x, t1, 4)
        rc, txt = once(y, t1)
        first.wait(timeout=30)
        print(f"A. board live in repository x; hook in UNRELATED repository y: "
              f"rc={rc} {'GOT_THE_LOCK' if 'GOT_THE_LOCK' in txt else 'REFUSED concurrent-board'}")
        if rc != 0:
            wrong.append("A: a hook in an unrelated repository is refused")

        first = start(x, t1, 4)
        rc, txt = once(x, t2)
        first.wait(timeout=30)
        print(f"B. board live in repository x; 2nd board in x, different TMPDIR: "
              f"rc={rc} {'GOT_THE_LOCK -- 2 BOARDS OVERLAP' if 'GOT_THE_LOCK' in txt else 'REFUSED concurrent-board'}")
        if rc == 0:
            wrong.append("B: 2 boards overlap in 1 repository")

        rc, txt = once(x, t1)
        print(f"C. nothing running: rc={rc} (must be 0, the lock was released)")
        if rc != 0:
            wrong.append("C: the lock was not released")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    if wrong:
        print("FALSIFIED: " + "; ".join(wrong))
        return 1
    print("the lock is scoped to the repository it protects")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
