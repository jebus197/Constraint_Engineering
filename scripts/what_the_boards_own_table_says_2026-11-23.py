#!/usr/bin/env python3
"""Every figure quoted to the founder on 2026-11-23 about the board, reproducibly.

DESTINATION `scripts/`. Written 2026-11-23.

WHY THIS EXISTS. `measured-rate-travels-with-its-script` holds that a rate,
proportion or count may be cited only if the script producing it is committed
alongside it. Entries B218, the board's per-guard cost growing with every
measurement, and B219, a write outside the repository refusing a commit, each
quote figures that were produced by ad-hoc commands during one session. Without
this file they are claims ABOUT evidence rather than evidence.

WHAT IT DOES NOT DO, stated rather than implied. It does not re-run a board.
The durations figures are read from a CAPTURED board log supplied with
`--durations-log`, because the hook writes that table into a file it removes 1
line later -- which is the defect B218 names -- so no log is retained for this
script to find. With no log the durations section reports UNAVAILABLE and the
remaining sections still run.

EVERY POPULATION COMES FROM THE INSTRUMENT THAT DEFINES IT, never from a
re-derivation here: board membership from
`scripts/which_guards_does_this_commit_risk_2026-11-22.py:board_guards`, and the
durations rows from
`scripts/which_tests_outlive_the_global_timeout_2026-10-18.py:read_durations`.
Re-deriving either would make a 2nd definition of 1 truth with no comparator.

THE ROOT IS FOUND BY WALKING UP FOR A MARKER, never by counting path parents.
3 scripts in this session resolved their root with `parents[N]` and 1 of them
measured an EMPTY SET from a directory that did not exist.
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import re
import sys

import numpy as np
from scipy import stats as st


def _is_root(c: pathlib.Path) -> bool:
    #: ★ `.git` WAS A CONJUNCT HERE AND A FREE PANEL SEAT SHOWED IT DEFEATS THE
    #: DOCSTRING'S OWN STATED PURPOSE. A panel sandbox is a staged COPY with no
    #: `.git`, so this script -- whose whole job is re-deriving figures -- exited
    #: "cannot locate the repository root by marker" in exactly the environment
    #: built to re-derive them. Replaced by a 3rd DIRECTORY marker rather than
    #: dropped to 2, so the marker is no weaker and no longer needs a git dir.
    return ((c / "bench").is_dir() and (c / "hooks").is_dir()
            and (c / "scripts").is_dir())


def repo_root(start: pathlib.Path | None = None) -> pathlib.Path:
    """Walk up for a MARKER, from this file and then from the working directory.

    NEVER `parents[N]`: 3 scripts in one session resolved their root by counting
    path components and 1 of them measured an EMPTY SET from a directory that
    did not exist. The CWD fallback matters because a marker walk from
    `__file__` presumes the file already sits inside the tree, which is true at
    this file's destination under `scripts/` and false while it is drafted
    elsewhere -- so without the fallback the script cannot be tested before it
    is installed, and an untested producer is the thing this file exists to
    prevent.
    """
    for origin in ((start or pathlib.Path(__file__)).resolve(), pathlib.Path.cwd().resolve()):
        for c in [origin, *origin.parents]:
            if _is_root(c):
                return c
    raise SystemExit(
        "cannot locate the repository root by marker from this file or the "
        "working directory; run it from inside the checkout")


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


#: Runtime population derivation: a guard holding none of these names its members
#: literally, so a diff-derived selector CAN reach it.
RUNTIME = re.compile(r"\.glob\(|\.rglob\(|\.iterdir\(|os\.walk\(|listdir\(")
#: Locations an experiment, a panel round or a memory write touches.
EXPWRITE = re.compile(r"bench/logs|exp\d+_evidence|panel_records|/memory")
#: The founder's spoken-output folder, which lies outside the repository.
DESKTOP = re.compile(r"Desktop|CDSFL_tts|_tts")
#: A guard that EXECUTES a producer rather than merely naming one.
INVOKES = re.compile(r"subprocess\.(run|check_call|check_output|Popen)|runpy\.|exec_module")
#: A dated producer script name as the producer guards spell it.
DATED = re.compile(r"""["']([a-z0-9_]+_20\d\d-\d\d-\d\d\.py)["']""")


def interval(k: int, n: int) -> str:
    """Wilson and Clopper-Pearson, each on 2 agreeing routes."""
    w = st.binomtest(k, n).proportion_ci(method="wilson")
    c = st.binomtest(k, n).proportion_ci(method="exact")
    z = 1.959963984540054
    ph = k / n
    lo = (ph + z * z / (2 * n) - z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))) / (1 + z * z / n)
    hi = (ph + z * z / (2 * n) + z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))) / (1 + z * z / n)
    agree = abs(w.low - lo) < 1e-9 and abs(w.high - hi) < 1e-9
    return (f"{k} of {n} = {k/n:.6f}  Wilson [{w.low:.6f}, {w.high:.6f}] "
            f"(numpy agrees={agree})  Clopper-Pearson [{c.low:.6f}, {c.high:.6f}]")


def guard_classes(repo: pathlib.Path) -> dict:
    ladder = _load(repo / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py", "_ladder")
    board = list(ladder.board_guards(repo))
    runtime, both, desk, desk_rt, prod, prod_inv = set(), set(), set(), set(), set(), set()
    dated: set[str] = set()
    for g in board:
        p = pathlib.Path(str(g))
        if not p.is_absolute():
            p = repo / p
        if not p.exists():
            p = repo / "bench" / "tests" / p.name
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        rt = bool(RUNTIME.search(t))
        if rt:
            runtime.add(p.name)
            if EXPWRITE.search(t):
                both.add(p.name)
        if DESKTOP.search(t):
            desk.add(p.name)
            if rt:
                desk_rt.add(p.name)
        if "producer" in p.name:
            prod.add(p.name)
            if INVOKES.search(t):
                prod_inv.add(p.name)
                dated |= set(DATED.findall(t))
    return {"n": len(board), "runtime": runtime, "both": both, "desktop": desk,
            "desktop_runtime": desk_rt, "producer": prod,
            "producer_invoking": prod_inv, "dated": dated}


def durations(repo: pathlib.Path, log: pathlib.Path | None) -> dict | str:
    """Rows, or a STRING naming which of 3 distinct absences occurred.

    A FAIL-SAFE MUST NOT BE RECORDED AS A FACT. The first version returned None
    for all 3 cases and the caller printed "no durations log supplied" for every
    one, so a reader given an existing log with no table was told the opposite
    of what happened -- the right decision under a false reason, which sends
    someone chasing the wrong thing.
    """
    if log is None:
        return "none supplied"
    if not log.is_file():
        return f"the path given does not exist: {log}"
    reader = _load(repo / "scripts" / "which_tests_outlive_the_global_timeout_2026-10-18.py", "_rd")
    rows = reader.read_durations(log)
    if not rows:
        return (f"{log.name} exists and carries NO durations table -- the run "
                f"was not given --durations, or the table was already removed")
    PROD = re.compile(r"producers?_(run|are_reached)|test_the_producer_still_runs")
    per = {k: sum(v.values()) for k, v in rows.items()}
    tot = sum(per.values())
    pk = [k for k in per if PROD.search(k)]
    return {"rows": len(per), "total_s": tot, "producer_rows": len(pk),
            "producer_s": sum(per[k] for k in pk)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--durations-log", default=None,
                    help="a CAPTURED board log carrying a pytest durations table; "
                         "the hook deletes its own, which is entry B218's subject")
    ap.add_argument("--board-seconds", type=float, default=None,
                    help="the board's own reported wall-clock, for share figures")
    a = ap.parse_args(argv)
    repo = repo_root()
    print(f"repository: {repo}")

    g = guard_classes(repo)
    n = g["n"]
    print(f"\nBOARD GUARD CLASSES  (board size {n}, from the ladder's own board_guards)")
    print(f"  derive their population AT RUNTIME        : {interval(len(g['runtime']), n)}")
    print(f"  runtime AND read an experiment location   : {interval(len(g['both']), n)}")
    print(f"  reference the Desktop or a tts folder     : {interval(len(g['desktop']), n)}")
    print(f"    of those, also walking a directory      : {len(g['desktop_runtime'])}")
    print("  -> a diff-derived selector cannot name a RUNTIME guard for a NEW")
    print("     member, because such a guard holds no literal member path.")

    npd = len(g["producer"])
    print(f"\nPRODUCER EXECUTION  (entry B218)")
    if npd:
        print(f"  board guards named for producers          : {npd}")
        print(f"  of those, invoking a script               : {interval(len(g['producer_invoking']), npd)}")
    print(f"  distinct dated producers they name        : {len(g['dated'])}")

    d = durations(repo, pathlib.Path(a.durations_log) if a.durations_log else None)
    print(f"\nDURATIONS ATTRIBUTION")
    if isinstance(d, str):
        print(f"  UNAVAILABLE, and the reason is NAMED rather than assumed: {d}.")
        print("  The hook removes its own board log 1 line after reading it, so")
        print("  no log is retained for this script to find. That absence IS")
        print("  entry B218's defect and not a failure here.")
    else:
        print(f"  rows read by the real reader             : {d['rows']}")
        print(f"  their total                              : {d['total_s']:.2f} s")
        print(f"  rows executing a producer                : {interval(d['producer_rows'], d['rows'])}")
        print(f"  producer seconds                         : {d['producer_s']:.2f} s "
              f"= {d['producer_s']/60:.4f} min")
        print(f"    share of the rows read                 : {d['producer_s']/d['total_s']:.6f}")
        if a.board_seconds:
            print(f"    share of the {a.board_seconds:.2f} s board        : "
                  f"{d['producer_s']/a.board_seconds:.6f}  (LOWER bound: top rows only)")
    print("\nLIMITS. pytest reports only its slowest rows, so every share of a WHOLE")
    print("board is a LOWER bound. A dated name quoted inside a guard is not proof")
    print("that it ran: the producer tests are parametrised and a skip would not show.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        from _cli_help import answer_help
        answer_help(__doc__, __file__, takes_no_arguments=False)
    except ImportError:
        pass
    raise SystemExit(main())
