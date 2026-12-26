# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'termination_and_tests_2026-11-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ca812058d61b8bec6b5132e5404695532ae2417d78a29319906d600950584e32
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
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

import ast
import importlib.util
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
HOOK = pathlib.Path.home() / ".claude" / "hooks" / "work_not_narrate.py"
TL = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"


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
    if not cur[0]:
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
    rows = [json.loads(l) for l in (REPO / ".cdsfl_tmp" / "precommit_durations.jsonl").open()]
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
    if len(guards) >= len(live):
        bad.append("Q2: the board already runs every live test file")
    return bad


if __name__ == "__main__":
    bad = q1() + q2()
    for b in bad:
        print("FALSIFIED:", b)
    raise SystemExit(1 if bad else 0)
