#!/usr/bin/env python3
"""Does the COMPOSED lane ratchet dominate either seat's ratchet alone?

PRODUCER for joint round 2 of `batch_todays_fixes_2026-12-09_joint`. The
composability standard admits a composed fix only on a MEASUREMENT that it
dominates each part alone on a named property. The named property here is:

    COVERAGE LOSSES ADMITTED -- over a fixed set of commit scenarios, the
    number in which a guard file leaves both the board and the lane and the arm
    ALLOWS it. That is the one thing "quarantine, never delete" forbids.

A SECOND figure is printed and is NOT the named property: SPURIOUS REFUSALS, a
commit that loses nothing and is refused. It is the cost, it is visible to the
committer, and it has a stated escape (CDSFL_BOARD_BUDGET_OK=1); an admitted
loss is silent. The 2 are reported separately and never summed, because they
are different consequences.

4 ARMS, each a whole `bench/board_budget.py`:
    base      the dispatch tree's module            (--base PATH)
    cc2       seat cc2's harvested module           (--cc2 PATH)
    fable     seat fable's harvested module         (--fable PATH)
    composed  the module in THIS tree

Every scenario is a real scratch git repository: a HEAD commit, then a working
tree, then the arm's own functions asked whether the tree may land. An arm
REFUSES if `check()` is False or any of the lane functions it defines
(`lane_literal_findings`, `quarantine_findings`, `lane_ratchet_findings`)
returns a finding. That is the GENEROUS reading for `base` and `cc2`, whose
`main()` calls `check()` only: it assumes the tier gate selected the guard file
that calls the lane functions.

An arm whose path is not given, or does not exist, is skipped and SAID to be
skipped. Exit 1 if any measured arm admits FEWER coverage losses than the
composed arm, or admits a loss the composed arm does not also... refuse: that
is, unless the composed arm refuses every loss any arm refuses. A scenario the
composed arm loses to another arm is printed whatever the totals are.
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
GIT = ["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c",
       "commit.gpgsign=false"]


def _git(r, *a):
    subprocess.run(GIT + list(a), cwd=r, check=True, capture_output=True)


def _lane_segment(src: str):
    """(start, end) character offsets of the QUARANTINE literal's statement."""
    for node in ast.parse(src).body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") \
                == "QUARANTINE":
            lines = src.splitlines(keepends=True)
            return (sum(len(x) for x in lines[:node.lineno - 1]),
                    sum(len(x) for x in lines[:node.end_lineno]))
    raise SystemExit("no annotated literal QUARANTINE in the arm's source")


def with_lane(src: str, lane: dict, literal: bool = True) -> str:
    a, b = _lane_segment(src)
    if literal:
        new = f"QUARANTINE: dict[str, str] = {lane!r}\n"
    else:
        new = f"_LANE = {lane!r}\nQUARANTINE: dict[str, str] = dict(_LANE)\n"
    return src[:a] + new + src[b:]


def _load(path: pathlib.Path, tag: str):
    spec = importlib.util.spec_from_file_location(f"_bb_{tag}", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def refuses(r: pathlib.Path, tag: str) -> bool:
    """Ask the module AS IT STANDS IN THE SCRATCH TREE."""
    m = _load(r / "bench" / "board_budget.py", tag)
    ok, _ = m.check(r)
    found = []
    for name in ("lane_literal_findings", "quarantine_findings",
                 "lane_ratchet_findings"):
        fn = getattr(m, name, None)
        if fn is not None:
            found += fn(r)
    return (not ok) or bool(found)


def build(arm_src: str, hook: str, tmp: pathlib.Path):
    r = tmp / "r"
    (r / "bench" / "tests").mkdir(parents=True)
    (r / "hooks").mkdir()
    (r / "hooks" / "pre-commit").write_text(hook, encoding="utf-8")
    (r / "bench" / "board_budget.py").write_text(arm_src, encoding="utf-8")
    m = _load(r / "bench" / "board_budget.py", "seed")
    for rel in set(m.board_files(r)) | set(m.QUARANTINE):
        (r / rel).write_text("def test_x():\n    pass\n", encoding="utf-8")
    _git(r, "init", "-q")
    _git(r, "add", "-A")
    _git(r, "commit", "-qm", "base", "--no-verify")
    return r, m


def _commit(r, msg):
    _git(r, "add", "-A")
    _git(r, "commit", "-qm", msg, "--no-verify")


def _board_victim(m, r):
    smoke = set(m.smoke_files(r))
    return next(g for g in m.board_files(r) if g not in smoke)


def s_control(r, m, src, hook):
    pass


def s_lane_entry_and_file_deleted(r, m, src, hook):
    lane = dict(m.QUARANTINE)
    k = sorted(lane)[0]
    lane.pop(k)
    (r / k).unlink()
    (r / "bench" / "board_budget.py").write_text(with_lane(src, lane))


def s_lane_made_non_literal(r, m, src, hook):
    (r / "bench" / "board_budget.py").write_text(
        with_lane(src, dict(m.QUARANTINE), literal=False))


def s_delete_behind_a_non_literal_head(r, m, src, hook):
    lane = dict(m.QUARANTINE)
    (r / "bench" / "board_budget.py").write_text(with_lane(src, lane, False))
    _commit(r, "A, landed by a bypass")
    k = sorted(lane)[0]
    lane.pop(k)
    (r / k).unlink()
    # the tree is a LITERAL again: the deletion is folded into the repair, so
    # the working-tree literal clause has nothing to object to
    (r / "bench" / "board_budget.py").write_text(with_lane(src, lane))


def s_board_guard_deleted_outright(r, m, src, hook):
    g = _board_victim(m, r)
    (r / "hooks" / "pre-commit").write_text(hook.replace(g + "\n", "", 1))
    (r / g).unlink()


def s_delete_behind_an_unreadable_head_board(r, m, src, hook):
    g = _board_victim(m, r)
    (r / "hooks" / "pre-commit").write_text(
        hook.replace('\nGUARDS="', '\nGUARDS_X="', 1))
    _commit(r, "GUARDS unreadable, landed by a bypass")
    (r / "hooks" / "pre-commit").write_text(hook.replace(g + "\n", "", 1))
    (r / g).unlink()


def s_board_guard_moved_to_the_lane(r, m, src, hook):
    g = _board_victim(m, r)
    (r / "hooks" / "pre-commit").write_text(hook.replace(g + "\n", "", 1))
    lane = dict(m.QUARANTINE)
    lane[g] = "moved off the board by the scenario, with this reason"
    (r / "bench" / "board_budget.py").write_text(with_lane(src, lane))


def s_lane_file_returned_to_the_board(r, m, src, hook):
    lane = dict(m.QUARANTINE)
    k = sorted(lane)[0]
    lane.pop(k)
    g = _board_victim(m, r)
    # one in, one out: the board's size does not move
    (r / "hooks" / "pre-commit").write_text(hook.replace(g + "\n", k + "\n", 1))
    lane[g] = "swapped off the board by the scenario, with this reason"
    (r / "bench" / "board_budget.py").write_text(with_lane(src, lane))


def s_repair_of_a_non_literal_head(r, m, src, hook):
    (r / "bench" / "board_budget.py").write_text(
        with_lane(src, dict(m.QUARANTINE), False))
    _commit(r, "A, landed by a bypass")
    (r / "bench" / "board_budget.py").write_text(src)


def s_board_guard_renamed(r, m, src, hook):
    g = _board_victim(m, r)
    new = g.replace(".py", "_renamed.py")
    (r / "hooks" / "pre-commit").write_text(hook.replace(g + "\n", new + "\n", 1))
    (r / g).rename(r / new)


#: (name, REQUIRED outcome, driver).
SCENARIOS = [
    ("control: nothing changed", "ALLOW", s_control),
    ("lane entry and its file deleted together", "REFUSE",
     s_lane_entry_and_file_deleted),
    ("lane rewritten as a non-literal, same keys", "REFUSE",
     s_lane_made_non_literal),
    ("entry+file deleted in the repair of a non-literal HEAD", "REFUSE",
     s_delete_behind_a_non_literal_head),
    ("board guard undeclared and deleted, no lane entry", "REFUSE",
     s_board_guard_deleted_outright),
    ("board guard deleted behind an unreadable HEAD GUARDS", "REFUSE",
     s_delete_behind_an_unreadable_head_board),
    ("board guard moved to the lane with a reason", "ALLOW",
     s_board_guard_moved_to_the_lane),
    ("lane file returned to the board, 1 in 1 out", "ALLOW",
     s_lane_file_returned_to_the_board),
    #: THE 2 COSTS. Scored against the outcome the rule would LIKE, so an arm
    #: that refuses them is a miss and the cost is visible in its total.
    ("COST: the commit that repairs a non-literal HEAD", "ALLOW",
     s_repair_of_a_non_literal_head),
    ("COST: a board guard renamed, nothing lost", "ALLOW",
     s_board_guard_renamed),
]


def measure(arms: dict) -> dict:
    hook = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
    table = {}
    for arm, path in arms.items():
        src = pathlib.Path(path).read_text(encoding="utf-8")
        row = []
        for i, (_name, _want, drive) in enumerate(SCENARIOS):
            tmp = pathlib.Path(tempfile.mkdtemp(prefix="lane_arm_"))
            try:
                r, m = build(src, hook, tmp)
                drive(r, m, src, hook)
                got = "REFUSE" if refuses(r, f"{arm}_{i}") else "ALLOW"
            except Exception as exc:                           # noqa: BLE001
                got = f"ERR:{type(exc).__name__}: {exc}"[:72]
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            row.append(got)
        table[arm] = row
    return table


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    harvest = (REPO / "bench" / "logs" / "batch_todays_fixes_2026-12-09_joint"
               / "sandbox_harvest")
    ap.add_argument("--base")
    ap.add_argument("--cc2", default=str(
        harvest / "cc2" / "attempt-1" / "files" / "bench" / "board_budget.py"))
    ap.add_argument("--fable", default=str(
        harvest / "fable" / "attempt-1" / "files" / "bench" / "board_budget.py"))
    a = ap.parse_args(argv)
    arms = {}
    for name, p in (("base", a.base), ("cc2", a.cc2), ("fable", a.fable)):
        if p and pathlib.Path(p).is_file():
            arms[name] = p
        else:
            print(f"ARM SKIPPED, NOT MEASURED: {name} ({p or 'no path given'})")
    arms["composed"] = str(REPO / "bench" / "board_budget.py")
    table = measure(arms)
    want = [w for _, w, _ in SCENARIOS]
    n = len(SCENARIOS)
    print(f"{'scenario':<54}{'required':<9}" + "".join(f"{k:<10}" for k in table))
    for i, (name, w, _) in enumerate(SCENARIOS):
        print(f"{name:<54}{w:<9}" + "".join(
            f"{table[k][i] + ('' if table[k][i] == w else ' *'):<10}"
            for k in table))
    #: ★ AN `ERR:` ROW IS NOT MEASURED AND MUST NOT BE TALLIED -- found by
    #: CC1 on 2026-12-09 while TESTING this producer before adopting it, which
    #: is the standing rule that a panel's proposal is a hypothesis. The first
    #: version counted `ERR:X` as BOTH a coverage loss (it is not "REFUSE") AND
    #: a spurious refusal (it is not "ALLOW"), so the HEAD arm printed
    #: `base 5 of 5` on BOTH rows -- a combination no real module can produce,
    #: since a module cannot simultaneously admit and refuse the same commit.
    #: That is the shape recorded as `a fail-safe must not be recorded as a
    #: fact`: the verdict "base is weaker" was right and its stated reason was
    #: false. An arm that raised is now reported as NOT MEASURED, exactly as an
    #: arm given no path already was, and is excluded from the dominance check
    #: so an exception can never read as evidence for the composition.
    errored = {k: sum(g.startswith("ERR:") for g in v) for k, v in table.items()}
    loss = {k: sum(w == "REFUSE" and g == "ALLOW" for g, w in zip(v, want))
            for k, v in table.items()}
    spur = {k: sum(w == "ALLOW" and g == "REFUSE" for g, w in zip(v, want))
            for k, v in table.items()}
    n_loss = want.count("REFUSE")
    #: ★ `n/a` AND NOT `0`, P-PASSED 2026-12-09. The first repair of the ERR
    #: tally made the EXPLANATION honest and left the SUMMARY ROW reading
    #: `base 0 of 5`, which a reader scanning the tally takes for a perfect
    #: arm -- the opposite of the truth. An unmeasured arm prints `n/a`.
    def _tally(d, denom):
        return ", ".join(
            f"{k} " + ("n/a (NOT MEASURED)" if errored.get(k)
                       else f"{v} of {denom}") for k, v in d.items())
    print("COVERAGE LOSSES ADMITTED (the named property): "
          + _tally(loss, n_loss))
    print("spurious refusals (the cost, not summed with the above): "
          + _tally(spur, n - n_loss))
    for k, e in errored.items():
        if e:
            first = next(g for g in table[k] if g.startswith("ERR:"))
            print(f"ARM NOT MEASURED: {k} raised on {e} of {n} scenarios "
                  f"(first: {first}); it is EXCLUDED from both tallies and "
                  f"from the dominance check, because an exception is a failed "
                  f"measurement and not an admitted loss")
    comp = table["composed"]
    bad = False
    for k, v in table.items():
        if k == "composed" or errored.get(k):
            continue
        lost = [SCENARIOS[i][0] for i in range(n)
                if v[i] == want[i] and comp[i] != want[i]]
        if lost:
            print(f"composed MISSES what {k} gets right: {lost}")
        bad |= any(want[i] == "REFUSE" and v[i] == "REFUSE"
                   and comp[i] != "REFUSE" for i in range(n))
    return 1 if bad or loss["composed"] > min(loss.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
