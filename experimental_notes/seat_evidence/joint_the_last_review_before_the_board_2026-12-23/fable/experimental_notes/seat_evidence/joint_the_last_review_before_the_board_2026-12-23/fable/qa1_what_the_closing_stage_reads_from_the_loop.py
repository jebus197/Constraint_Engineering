# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b8d82d763e0637021d5e47c8beb2443fece70926a7644fc1c31b155ff95e9a7e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION A1 / H. What does the closing stage of `run_experiment` read that ONLY the round
loop sets?  A run carried on after its LAST round was judged (a pause at the last round, or
a stop during the closing stage) enters the loop 0 times, so each of these names is unbound.

Reads bench/reference_runner_v3.py with `ast`; runs nothing.

    python3 -B qa1_what_the_closing_stage_reads_from_the_loop.py [path to the runner]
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


def stores(nodes):
    out = {}
    for n in nodes:
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            out.setdefault(n.id, []).append(n.lineno)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.setdefault(n.name, []).append(n.lineno)
        elif isinstance(n, ast.alias):
            out.setdefault((n.asname or n.name).split(".")[0], []).append(0)
        elif isinstance(n, ast.arg):
            out.setdefault(n.arg, []).append(n.lineno)
        elif isinstance(n, ast.ExceptHandler) and n.name:      # `except X as name:` binds it
            out.setdefault(n.name, []).append(n.lineno)
    return out


everything = list(ast.walk(run))
in_loop = {id(n) for n in ast.walk(loop)}
before = stores(n for n in everything if id(n) not in in_loop
                and getattr(n, "lineno", 0) < loop.lineno)
inside = stores(n for n in everything if id(n) in in_loop)
after_nodes = [n for n in everything if id(n) not in in_loop
               and getattr(n, "lineno", 0) > loop.end_lineno]
after_set = stores(after_nodes)
module_names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)
                and isinstance(n.ctx, ast.Store) and n.col_offset == 0}
unbound = {}
for n in after_nodes:
    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in inside \
            and n.id not in before:
        first_set_after = min(after_set.get(n.id, [10 ** 9]))
        if n.lineno < first_set_after:
            unbound.setdefault(n.id, []).append(n.lineno)
print(f"the loop: lines {loop.lineno}-{loop.end_lineno}; the closing stage runs to line "
      f"{run.end_lineno}")
print(f"names set ONLY inside the loop and read by the closing stage before it sets them: "
      f"{len(unbound)}")
for name in sorted(unbound, key=lambda k: unbound[k][0]):
    print(f"  {name:32s} first read at line {unbound[name][0]}  ({len(unbound[name])} read(s))")
print("FALSIFIED" if unbound else "NOT FALSIFIED")
