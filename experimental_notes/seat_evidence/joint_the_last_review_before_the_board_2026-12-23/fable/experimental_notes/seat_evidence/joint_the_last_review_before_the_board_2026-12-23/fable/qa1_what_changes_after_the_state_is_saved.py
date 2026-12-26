# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 15c113776bc593af8788a3b311046334bde318acaedf90581420dc7b3223de51
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION A1. What does the round loop change AFTER it has saved runner_state.json?

The saved state is read back by a carried-on run. Anything the loop changes between the
save and the next round's start is therefore one round stale in a carried-on run, or lost.
Reads bench/reference_runner_v3.py with `ast`; runs nothing.

    python3 -B qa1_what_changes_after_the_state_is_saved.py [path to the runner]
"""
import ast
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
RUNNER = pathlib.Path(sys.argv[1]) if sys.argv[1:] else REPO / "bench/reference_runner_v3.py"
tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_experiment")
loop = next(n for n in ast.walk(run) if isinstance(n, ast.For)
            and "start_round" in ast.unparse(n.iter))
saved = next(n for n in ast.walk(loop) if isinstance(n, ast.Dict)
             and "completed_round" in [getattr(k, "value", None) for k in n.keys])
MUTATORS = ("append", "extend", "update", "add", "setdefault", "pop", "clear", "insert",
            "remove", "discard")


def root(target):
    while isinstance(target, (ast.Attribute, ast.Subscript)):
        target = target.value
    return {n.id for n in ast.walk(target) if isinstance(n, ast.Name)}


def changed(nodes):
    for n in nodes:
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            for t in getattr(n, "targets", None) or [n.target]:
                for x in root(t):
                    yield x, n
        elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
              and n.func.attr in MUTATORS):
            for x in root(n.func):
                yield x, n


before_loop = [n for n in ast.walk(run) if getattr(n, "lineno", loop.lineno) < loop.lineno]
set_before = {x for x, _ in changed(before_loop)}
read_in_loop = {}
for n in ast.walk(loop):
    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
        read_in_loop.setdefault(n.id, []).append(n.lineno)
in_saved = {n.id for n in ast.walk(saved) if isinstance(n, ast.Name)}
print(f"the loop: lines {loop.lineno}-{loop.end_lineno}; the state is saved at lines "
      f"{saved.lineno}-{saved.end_lineno}")
late = {}
for x, n in changed(ast.walk(loop)):
    if n.lineno > saved.end_lineno and x in set_before:
        late.setdefault(x, []).append(n.lineno)
print(f"names set before the loop and changed after the save: {len(late)}")
for x in sorted(late):
    reads_next_round = [ln for ln in read_in_loop.get(x, []) if ln < saved.lineno]
    print(f"  {x:45s} changed at {sorted(set(late[x]))[:6]}  "
          f"{'SAVED' if x in in_saved else 'not saved'}; read earlier in a round at "
          f"{sorted(set(reads_next_round))[:4]}")
