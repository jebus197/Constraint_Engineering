# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 60fd786a989af7e5ab7e3023f527b3447d038befe0011f6f347f41dbba7446e8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable` (fork C_E), question E(b). The score names a reviewer's rounds without an answer, and the
rounds its paid backup answered, from 2 lists of the run's report. Are those lists kept across `--resume`?
Reads the runner's text only (a resume itself would start a run, which this round forbids). Prints
FALSIFIED when the lists are emptied at every start and nothing writes them to, or reads them from, a
checkpoint: then a resumed run reports its last leg alone.

    python3 -B E_flags_do_not_survive_a_resume.py [path of reference_runner_v3.py]
"""
import ast, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "bench/reference_runner_v3.py"
tree = ast.parse(path.read_text(encoding="utf-8"))
NAMES = {"_persistent_empty_flags", "_secondary_route_usage"}
uses = {n: [] for n in NAMES}
parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
for node in ast.walk(tree):
    if isinstance(node, ast.Name) and node.id in NAMES:
        p = parents[node]
        if isinstance(p, ast.Attribute):
            how = f".{p.attr}()"
        elif isinstance(p, ast.AnnAssign):
            how = "defined"
        elif isinstance(p, ast.Subscript):
            g = parents[p]
            tgt = g.targets[0] if isinstance(g, ast.Assign) else None
            how = ("copied into " + ast.unparse(tgt)) if tgt is not None else "sliced"
        else:
            how = type(p).__name__
        uses[node.id].append((node.lineno, how))
kept = False
for name, seen in sorted(uses.items()):
    print(name, sorted(seen))
    kept |= any(h not in ("defined", ".append()", ".clear()") and not h.startswith("copied into result[") for _, h in seen)
in_checkpoint = [k for k in ("persistent_empty_flags", "secondary_route_usage")
                 if sum(1 for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == k) > 1]
print("the 2 report keys are written or read anywhere else in the runner:", in_checkpoint or "no")
if not kept and not in_checkpoint:
    print("FALSIFIED: emptied at each start, never saved, never restored; a resumed run reports its last leg alone")
