# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_depth_and_domain_cut_2026-11-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8d59d75b0de9092ea0bcdbd83bd721063a743773f133fcda7e62093dc0e53f62
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""FALSIFIER (panel seat, 2026-11-26): does a run's own domain reach the critical cut?

Prints FALSIFIED per defect present; exits clean when none is.
  A. a scale-less domain is handed a NUMBER (7/10) by a call-site helper, where
     `ordinal_gate.critical_cut` returns None and its docstring forbids a fallback.
  B. `reference_runner_v3` resolves its module cut from the hard-coded
     DEFAULT_SEVERITY_DOMAIN only; no `critical_cut(` call receives the run's
     `--domain`, so a `--domain statistics` or `--domain chemistry` run gates at
     software's 0.70 (chemistry's own cut is 0.80; statistics has none).
"""
import ast, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from bench.ordinal_gate import critical_cut
from bench import evidence, convergence_location

bad = 0
assert critical_cut("statistics")[0] is None
for mod in (evidence, convergence_location):
    try:
        got = mod._derived_critical_cut("statistics")
    except ValueError:
        continue
    print(f"FALSIFIED A: {mod.__name__}._derived_critical_cut('statistics') = {got!r}; "
          f"ordinal_gate says None")
    bad += 1

src = (REPO / "bench/reference_runner_v3.py").read_text()
args_used = [ast.unparse(c.args[0]) for c in ast.walk(ast.parse(src))
             if isinstance(c, ast.Call) and getattr(c.func, "id", None) == "critical_cut" and c.args]
if args_used and all(a == "DEFAULT_SEVERITY_DOMAIN" for a in args_used):
    print(f"FALSIFIED B: every critical_cut call in the runner takes {set(args_used)}; "
          f"the run's --domain never reaches it. chemistry's own cut is "
          f"{critical_cut('chemistry')[0]}, the runner applies "
          f"{critical_cut('software')[0]}")
    bad += 1
print("CLEAN" if not bad else f"{bad} defect(s)")
