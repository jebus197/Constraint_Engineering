# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ea8ecf14c9e854e615eca9d77fdad5f62662eee84255076d7ae143fce5a60627
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION B (b): does every round of the runner's loop that reaches the stop check add exactly 1 number to
`novel_critical_history`? Asked of the syntax tree, not of the text: every `continue` of the round loop itself
(not of a loop inside it), and every place that appends to, or rebinds, the list inside the loop."""
import ast
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
tree = ast.parse((ROOT / "bench/reference_runner_v3.py").read_text(encoding="utf-8"))
run = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "run_experiment")
loop = next(n for n in ast.walk(run) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
            and n.target.id == "round_idx" and "start_round" in ast.unparse(n.iter))


def own(node, kinds):
    """Nodes of `kinds` that belong to THIS loop: not inside a loop or a function nested in it."""
    found = []
    for child in ast.iter_child_nodes(node):
        if isinstance(child, kinds):
            found.append(child)
        if isinstance(child, (ast.For, ast.While, ast.AsyncFor, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        found += own(child, kinds)
    return found


appends = [n for n in ast.walk(loop) if isinstance(n, ast.Call) and ast.unparse(n.func) == "novel_critical_history.append"]
rebinds = [n for n in ast.walk(loop) if isinstance(n, (ast.Assign, ast.AugAssign))
           and any(isinstance(t, ast.Name) and t.id == "novel_critical_history"
                   for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
shrinks = [n for n in ast.walk(loop) if isinstance(n, ast.Call)
           and ast.unparse(n.func) in {"novel_critical_history." + m for m in ("pop", "clear", "insert", "extend", "remove")}]
gate = next(n for n in ast.walk(loop) if isinstance(n, ast.Call) and ast.unparse(n.func) == "_check_hardened_convergence")
conts = own(loop, (ast.Continue,))
print(f"the round loop: lines {loop.lineno} to {loop.end_lineno}; the stricter check is called at line {gate.lineno}")
print(f"appends to the list inside the loop: {[n.lineno for n in appends]}")
print(f"the list bound anew inside the loop: {[n.lineno for n in rebinds]}; pop/clear/insert/extend/remove: {[n.lineno for n in shrinks]}")
print(f"`continue` of the round loop itself: {[n.lineno for n in conts]}; of them before the append: "
      f"{[n.lineno for n in conts if appends and n.lineno < appends[0].lineno]}; between the append and the check: "
      f"{[n.lineno for n in conts if appends and appends[0].lineno < n.lineno < gate.lineno]}")
ok = len(appends) == 1 and not rebinds and not shrinks and not [n for n in conts if n.lineno < gate.lineno]
# the append must not sit inside an `if`, a `try` or an inner loop of the round loop
direct = any(isinstance(stmt, ast.Expr) and stmt.value is appends[0] for stmt in loop.body) if appends else False
print(f"the append is a statement of the loop's own body, under no condition: {direct}")
print("1 number per round that reaches the check: HOLDS" if ok and direct else "FALSIFIED: a round can reach the check without exactly 1 new number")
