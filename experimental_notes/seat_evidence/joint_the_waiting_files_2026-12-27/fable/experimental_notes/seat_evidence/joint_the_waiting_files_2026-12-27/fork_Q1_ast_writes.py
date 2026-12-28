# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 78552eb20beae32eca9ac360f1cc6499475deca4eeec2c555ea6d9aa767c78b8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Fork Q1, seat `fable`. On the syntax tree, over every non-test Python file under bench/ (a complete list):
  (1) every assignment to <x>["severity"] on a subscript (a write to an entry's severity);
  (2) every assignment to <x>["status"] and <x>["open_since_round"];
  (3) every call <x>.resolve(<id>, "MERGED" | "DUPLICATE", ...), with its `adjudicator` keyword.
`named in the runner` = the file's module name occurs in bench/reference_runner_v3.py."""
import ast
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
runner_text = (ROOT / "bench/reference_runner_v3.py").read_text(encoding="utf-8")
files = [p for p in sorted((ROOT / "bench").rglob("*.py"))
         if "tests" not in p.parts and "logs" not in p.parts and "logs_quarantine" not in p.parts and "results" not in p.parts]
writes, merges, n = [], [], 0
for p in files:
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except Exception:
        continue
    n += 1
    rel = p.relative_to(ROOT)
    named = p.stem in runner_text or p.name == "reference_runner_v3.py"
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        for t in targets:
            if (isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant)
                    and t.slice.value in ("severity", "status", "open_since_round")):
                writes.append((t.slice.value, str(rel), node.lineno, named, ast.unparse(node)[:110]))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "resolve"
                and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
                and node.args[1].value in ("MERGED", "DUPLICATE")):
            adj = next((ast.unparse(k.value) for k in node.keywords if k.arg == "adjudicator"), "DEFAULT (tool)")
            merges.append((str(rel), node.lineno, node.args[1].value, adj, named))
print(f"{n} files parsed")
for key in ("severity", "open_since_round", "status"):
    rows = [w for w in writes if w[0] == key and w[3]]
    other = [w for w in writes if w[0] == key and not w[3]]
    print(f'writes to [...]["{key}"] in files named in the runner: {len(rows)}; in files it does not name: {len(other)}')
    for w in rows[:12]:
        print(f"   {w[1]}:{w[2]}  {w[4]}")
print(f"resolve(..., MERGED|DUPLICATE) calls: {len(merges)}")
for m in merges:
    print(f"   {m[0]}:{m[1]}  {m[2]}  adjudicator={m[3]}  file named in the runner: {m[4]}")
