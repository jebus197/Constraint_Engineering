#!/usr/bin/env python3
"""THE DEVELOPMENT TIER: stop at the first failure, resume where you stopped.

★ GEORGE'S ADVISORY OF 2026-11-26, section 1, verbatim: *"During ordinary
development and batch work, stop at the first failure (or first N failures). Fix
the failure. Resume with pytest's existing mechanisms rather than a full
restart."* And: *"Keep the full board ... for two cases only: a) the final
verification before a commit that is intended to land, and b) Major Milestones
(including the pre-B20 board)."*

★ WHY IT IS A SEPARATE TIER AND NOT A FLAG ON THE BOARD, measured 2026-11-26
before adopting the advice. `hooks/pre-commit:1263` runs the board with
`-p no:cacheprovider`, and `--lf` is then REJECTED outright:
`error: unrecognized arguments: --lf`, because the plugin that defines the flag
is the one being disabled. So the advisory's loop cannot be bolted onto the
board -- the board never records `lastfailed` at all.

AND THE BOARD MUST KEEP DISABLING IT. The cache writes `.pytest_cache` into the
working tree, which was NOT in `.gitignore` until this script was written, so a
board that enabled it would dirty the tree it is judging. That is
`a guard can write to the live file it guards`. The directory is now ignored, so
the development tier keeps a cache and the board keeps its clean tree.

★ WHAT THIS IS NOT. It is NOT a commit gate and refuses to be mistaken for one:
`--gate` exits 2 with the reason. The full board remains the only thing that
decides whether a commit may land, which is the half of the advisory that keeps
the discipline rather than loosening it.

★ THE COST THIS SAVES, measured on tonight's own run. A 187-guard pre-flight
took 1140.97 s = 19.02 min and reported 24 failures across 8 files; running
those 8 files alone took 57.40 s, and the verification re-run took 196.82 s.
Fixing from the 8 rather than re-running 187 is the difference the advisory is
pointing at.

HYPOTHESIS: a stop-at-first-failure loop with `--lf` reaches the same green
state as a full board re-run, in less wall-clock time.
FALSIFIED BY: a defect that only a full board surfaces -- which is why the full
board is retained for the 2 cases the advisory names, not replaced.
WHY NOT ONE CONTEXT: not applicable; this is a runner and runs in one.
"""
from __future__ import annotations
import pathlib
import subprocess
import os
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402

answer_help(__doc__, __file__, takes_no_arguments=False)

#: The flag the board uses and this tier must NOT use. Named so the reason
#: travels with the code rather than living only in the docstring.
BOARD_ONLY_FLAG = "-p no:cacheprovider"

#: ★ THE DEFAULT SCOPE, and it is NOT cosmetic. Measured 2026-11-26: running
#: `--lf` with no paths collects the whole repository and dies with
#: "Interrupted: 299 errors during collection", because
#: `scripts/panel_falsifiers/` holds scripts that are DELIBERATELY broken --
#: they are falsifiers, not tests, and collecting them is the error. So the
#: advisory's `--lf` recommendation is unusable unscoped, and the scope is set
#: here rather than as `testpaths` in pytest.ini: that file is read by the
#: commit board too, and narrowing what the BOARD collects to make a
#: development convenience work would be a loosening of the gate disguised as
#: configuration.
DEFAULT_SCOPE = ["bench/tests"]


def run(paths: list[str], *, mode: str, maxfail: int, extra: list[str]) -> int:
    """Run pytest in the development tier. The cache is ON, deliberately."""
    cmd = [sys.executable, "-m", "pytest", "-q", "--no-header"]
    if mode == "stepwise":
        cmd.append("--stepwise")
    elif mode == "lf":
        cmd.append("--lf")
    elif mode == "ff":
        cmd.append("--ff")
    if maxfail:
        cmd.append(f"--maxfail={maxfail}")
    cmd += extra + paths
    print(f"[dev-board] {' '.join(cmd[2:])}", flush=True)
    return subprocess.run(cmd, cwd=REPO).returncode


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog="The full board is still the only commit gate. This tier exists "
               "to find and fix fast, not to decide whether work may land.")
    ap.add_argument("paths", nargs="*",
                    help="test paths; omitted means whatever --lf/--stepwise "
                         "remembers, which is the point of the tier")
    ap.add_argument("--mode", choices=("stepwise", "lf", "ff", "plain"),
                    default="stepwise",
                    help="stepwise (default): stop at the first failure and "
                         "continue from there next time; lf: only last "
                         "failures; ff: failures first, then the rest")
    ap.add_argument("--maxfail", type=int, default=0,
                    help="stop after this many failures (0 = pytest default)")
    ap.add_argument("--timeout", type=int, default=300,
                    help="per-test timeout in seconds")
    ap.add_argument("--gate", action="store_true",
                    help="REFUSED: this tier is not a commit gate")
    a, rest = ap.parse_known_args()

    if a.gate:
        print("REFUSING: this is the DEVELOPMENT tier and it is not a commit "
              "gate. George's advisory of 2026-11-26 reserves the full board for "
              "the final verification before a landing commit and for Major "
              "Milestones. Run the board.", file=sys.stderr)
        return 2
    #: ★ BOTH LISTS, NOT ONLY `rest`, corrected 2026-11-26 by execution.
    #: `-p no:cacheprovider` SPLITS across argparse: `-p` is an unknown
    #: optional and lands in `rest`, while `no:cacheprovider` is a bare
    #: token and lands in `paths` because `paths` is nargs="*". Scanning
    #: `rest` alone therefore missed the only spelling anyone types, the
    #: refusal never fired, and pytest exited 4 on a path that does not
    #: exist instead of this tier refusing with 2.
    #: ★ THE ENVIRONMENT IS A THIRD INPUT SOURCE, AND IT WAS UNCHECKED.
    #: Found by the `fable` seat in the joint round
    #: `batch_89_problems_2026-11-26_joint` and REPRODUCED HERE BEFORE ADOPTION
    #: with a proper control:
    #:
    #:     no variable, real run : exit 0, .pytest_cache WRITTEN
    #:     PYTEST_ADDOPTS set    : exit 0, .pytest_cache NOT WRITTEN
    #:
    #: pytest reads `PYTEST_ADDOPTS` and prepends it to argv, so the flag
    #: arrived by a route this refusal never looked at. The tier then lost the
    #: resume state that is its entire reason for existing -- silently, and at
    #: exit 0, which is the outcome the message below names. The argv route
    #: exits 2 as intended; only the environment route was silent.
    #:
    #: `adding_to_a_fallback_config_is_a_loosening` in reverse: this TIGHTENS,
    #: so the direction to check is false positives. A run with the variable
    #: UNSET is unaffected, which the guard asserts.
    _flag = BOARD_ONLY_FLAG.split()[-1]
    _addopts = os.environ.get("PYTEST_ADDOPTS", "")
    _where = ("the PYTEST_ADDOPTS environment variable" if _flag in _addopts
              else "the command line")
    if _flag in _addopts or any(_flag in r for r in (*rest, *a.paths)):
        print(f"REFUSING: {BOARD_ONLY_FLAG} disables the plugin that defines "
              f"--lf and --stepwise, so passing it here would silently turn "
              f"this tier back into a full re-run. It belongs on the board, "
              f"which must not write .pytest_cache into the tree. "
              f"It arrived through {_where}.",
              file=sys.stderr)
        return 2
    if a.mode == "stepwise" and not a.paths and not (REPO / ".pytest_cache").exists():
        print("note: no cache yet, so --stepwise has nothing to resume from. "
              "Name some paths on the first run.", file=sys.stderr)
    extra = [f"--timeout={a.timeout}"] + rest
    paths = a.paths or DEFAULT_SCOPE
    if not a.paths:
        print(f"[dev-board] no paths given, scoping to {DEFAULT_SCOPE} "
              f"(the repository root does not collect: see DEFAULT_SCOPE)",
              flush=True)
    return run(paths, mode=a.mode, maxfail=a.maxfail, extra=extra)


if __name__ == "__main__":
    raise SystemExit(main())
