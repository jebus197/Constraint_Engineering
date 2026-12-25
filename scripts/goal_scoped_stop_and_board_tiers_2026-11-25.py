#!/usr/bin/env python3
"""Falsifier for 2 proposals made to the 2026-11-25 free panel (seat: Opus).

Q1  A GOAL-SCOPED STOP. `work_not_narrate.verdict` is passed the count of OPEN
    entries that are BOTH on the path to the goal entry (the existing predicate
    `blocks_the_run` in scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py)
    AND movable without the founder (the existing `movable_count` classifier),
    instead of the count of ALL open entries. `verdict` itself is unchanged, so
    its exemptions (`d`, blocker raised) and its refusal on narration are
    unchanged by construction; this script checks that, rather than assuming it.

Q2  A BOARD MEASUREMENT. Partitions the 348 files in hooks/pre-commit's GUARDS
    literal by whether they import or name a file in the run's transitive import
    closure, and classifies the first-failing file of every recorded refusal in
    .cdsfl_tmp/precommit_durations.jsonl by the same partition.

Exit 1 + 'FALSIFIED' if a proposal's stated property does not hold.
Reads only; writes nothing.
"""
from __future__ import annotations
# ───────────────────────────────────────────────────────────────────────────────
# ★ AUTHORED BY THE `cc2` FREE PANEL SEAT, round `termination_and_tests_2026-11-25`.
#
# NOT MY WORK. This is the falsifier the seat delivered with its answer to the
# founder's 2 questions of 2026-11-25 -- how to redefine the session's stop
# condition so the work can terminate, and how to rationalise the test estate. It
# is reproduced UNALTERED except for this comment block, because
# `public-model-marking` requires a significant model contribution to be marked
# where relevant, and because a falsifier living only in a sandbox harvest is the
# defect `feedback_a_seats_finding_can_sit_in_a_sandbox_2026-10-15` records --
# that one sat for 10 days and reached nowhere else.
#
# WHY IT WAS NOT RUN UNTIL 2026-11-26. The round returned on 2026-11-25 with cc2
# at 19,002 characters and fable at 26,649, and both replies went unread. The
# founder then asked, on 2026-11-25, for a definitive fix to the loop from this
# same panel -- which it had already begun to answer.
#
# ★ IT COULD NOT RUN FROM THE HARVEST: the script derives the repository root
# from its own location, so in place it resolved REPO to the harvest directory
# and died on a missing sibling producer. A property of where it sat, not a
# defect in it. The ONLY change made here is this comment block.
#
# HIS STANDING RULE: a panel's proposal is a HYPOTHESIS, not a fix. This is what
# makes the seat's 2 proposals falsifiable, so it runs before either is adopted
# and its verdict is recorded whichever way it falls.
#
# ★ 4 THINGS IN IT ARE MINE SINCE, 2026-12-24, found in a copy in which every entry
# of the task list was closed. The hook is read from this repository, where it is the
# same file as the live one, so that a copy judges its own. The list is read where
# every other program reads it. And with nothing open the gate has nothing to hold a
# turn to, which used to be reported as a refuted proposal. And the record of past
# boards is kept by each machine for itself, so 1 without it says so and goes on.
# ───────────────────────────────────────────────────────────────────────────────

import ast
import importlib.util
import json
import pathlib
import re
import sys

#: ★ THE CANONICAL HELP ANSWER, wired 2026-11-26. Without it `--help` RUNS THE
#: WHOLE MEASUREMENT, which is what `test_help_is_answered_2026-09-11.py` exists
#: to catch: a reader asking what a script does would instead execute it. The
#: helper is the project's own single definition, not argparse re-rolled here.
for _c in (pathlib.Path(__file__).resolve().parent,
           *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)
from task_list_markers import LIST as TL  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
HOOK = REPO / "hooks" / "work_not_narrate.py"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def q1() -> list[str]:
    bad = []
    wnn = _load(HOOK, "wnn")
    blk = _load(REPO / "scripts" / "what_actually_blocks_the_orchestrator_run_2026-11-24.py", "blk")
    sys.path.insert(0, str(REPO / "scripts"))
    from task_list_markers import parse_entries
    ents = parse_entries(TL)
    opens = [e for e in ents if e.state == "OPEN"]
    goal = next(e.text for e in ents if e.ident == blk.GOAL_ENTRY)
    nb = blk.unbuilt(blk.component_verdicts())
    on_path = [e for e in opens if blk.blocks_the_run(e.text, goal, e.ident, nb)[0]]
    dec = _load(REPO / "scripts" / "how_many_decisions_actually_need_him_2026-11-01.py", "dec")
    bodies = dec.bodies()

    def movable(e):
        b = bodies.get(e.ident, "")
        return (not dec.classify_text(e.state or "", e.ruled, b).get("live_asks")
                and not wnn._residue_is_his(b))
    on_path_movable = [e.ident for e in on_path if movable(e)]
    all_movable = [e.ident for e in opens if movable(e)]
    print("== Q1 ==")
    print(f"   open entries                 : {len(opens)}")
    print(f"   movable (any)                : {len(all_movable)}")
    print(f"   on the path to {blk.GOAL_ENTRY}           : {len(on_path)} {[e.ident for e in on_path]}")
    print(f"   on the path AND movable      : {len(on_path_movable)} {on_path_movable}")
    # current behaviour: a working, committing, non-narrating turn
    cur = wnn.verdict(40, 500, True, False, len(opens), "X", False)
    new = wnn.verdict(40, 500, True, False, len(on_path_movable), "X", False)
    print(f"   CURRENT verdict(n_open={len(opens)}) refuses: {cur[0]}")
    print(f"   SCOPED  verdict(n_open={len(on_path_movable)}) refuses: {new[0]}  ({new[1][:60]})")
    # protections preserved: same function, so check the cases it exists for
    if not wnn.verdict(2, 5000, False, False, 1, "X", False)[0]:
        bad.append("Q1: scoped count 1 with narration no longer refuses")
    if wnn.verdict(2, 5000, False, True, 1, "X", False)[0]:
        bad.append("Q1: `d` no longer honoured")
    if wnn.verdict(2, 5000, False, False, 1, "X", True)[0]:
        bad.append("Q1: raised blocker no longer honoured")
    if not opens:
        print("   nothing is open, so the gate has nothing to hold a turn to")
    elif not cur[0]:
        bad.append("Q1: the current gate does not refuse, so the problem is not as stated")
    if len(on_path_movable) == 0 and new[0]:
        bad.append("Q1: scoped gate still refuses with 0 on-path movable work")
    return bad


def _imports(path: pathlib.Path) -> set[str]:
    try:
        tree = ast.parse(path.read_text(errors="replace"))
    except (SyntaxError, OSError):
        return set()
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            out.add(n.module)
            out |= {f"{n.module}.{a.name}" for a in n.names}
    return out


def _resolve(mod: str) -> pathlib.Path | None:
    p = REPO.joinpath(*mod.split("."))
    for c in (p.with_suffix(".py"), p / "__init__.py"):
        if c.is_file():
            return c
    return None


def closure() -> set[pathlib.Path]:
    blk = _load(REPO / "scripts" / "what_actually_blocks_the_orchestrator_run_2026-11-24.py", "blk2")
    sys.path.insert(0, str(REPO / "scripts"))
    from task_list_markers import parse_entries
    goal = next(e.text for e in parse_entries(TL) if e.ident == blk.GOAL_ENTRY)
    seeds = {REPO / p for p in re.findall(r"bench/[\w/.\-]+\.py", goal)
             if "/tests/" not in p and (REPO / p).is_file()}
    seen, todo = set(), list(seeds)
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        for m in _imports(f):
            r = _resolve(m)
            if r and r not in seen:
                todo.append(r)
    return seen


def q2() -> list[str]:
    bad = []
    src = (REPO / "hooks" / "pre-commit").read_text()
    body = re.search(r'^GUARDS="(.*?)"\s*$', src, re.S | re.M).group(1)
    guards = [w for w in body.split() if w.startswith("bench/tests/")]
    live = sorted((REPO / "bench" / "tests").glob("test_*.py"))
    cl = closure()
    rel = {str(p.relative_to(REPO)) for p in cl}
    mods = {".".join(p.relative_to(REPO).with_suffix("").parts) for p in cl}

    def about_run(f: str) -> bool:
        p = REPO / f
        if any(m in mods or any(m.startswith(x + ".") for x in mods) for m in _imports(p)):
            return True
        try:
            t = p.read_text(errors="replace")
        except OSError:
            return False
        return any(r in t for r in rel)
    on = [g for g in guards if about_run(g)]
    print("== Q2 ==")
    print(f"   live test files                 : {len(live)}")
    print(f"   files on the commit board       : {len(guards)}   <- not {len(live)}")
    print(f"   run closure (seeded from B20)   : {len(cl)} files")
    print(f"   board files about the run       : {len(on)} of {len(guards)}")
    record = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
    rows = [json.loads(l) for l in record.open()] if record.is_file() else []
    if not rows:
        print("   this machine has no record of its own boards")
    ref = [r for r in rows if r.get("exit") not in (0, None) and r.get("seconds", 0) >= 120]
    named = [r for r in ref if ":" in str(r.get("why", ""))]
    hit = {}
    for r in named:
        f = "bench/tests/" + r["why"].split(":", 1)[1].strip()
        hit.setdefault(f, 0)
        hit[f] += 1
    caught_on = sum(n for f, n in hit.items() if f in on)
    secs = sum(r["seconds"] for r in ref)
    print(f"   refusals >=120 s                : {len(ref)}, {secs/3600:.2f} h")
    print(f"   refusals naming a first-failing file: {len(named)}")
    print(f"     of which the file is about the run: {caught_on}")
    print(f"     of which it is NOT                 : {len(named) - caught_on}")
    for f, n in sorted(hit.items(), key=lambda x: -x[1])[:8]:
        print(f"       {n:2d}  {'RUN ' if f in on else 'meta'}  {f.split('/')[-1]}")
    if len(hit) > 8:
        print(f"       ... and {len(hit) - 8} more")
    if len(guards) >= len(live):
        bad.append("Q2: the board already runs every live test file")
    return bad


if __name__ == "__main__":
    bad = q1() + q2()
    for b in bad:
        print("FALSIFIED:", b)
    raise SystemExit(1 if bad else 0)
