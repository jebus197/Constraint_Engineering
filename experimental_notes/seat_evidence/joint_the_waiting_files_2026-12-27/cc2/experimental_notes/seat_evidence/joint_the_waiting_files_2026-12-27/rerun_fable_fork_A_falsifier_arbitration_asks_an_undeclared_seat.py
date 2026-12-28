# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e314a3dcd82bee7f9681a6386a7009bc27e3e4ec1e3fd5cf20762368c094ef9b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 67ae5f31b4aed0a15d8a5f52f6c4d7a0f4931118ff7a761dc188d5ce90e5a832
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER, fork_A. Claim: 6 waiting files (exp52's 5 and the restart of exp53) type merge_arbitration_enabled
true and declare 5 seats; the runner arms the arbitration with the orchestrator's WHOLE roster, which has had a
6th seat (Fable) since 2026-09-20, so an arbitration asks a seat the file does not declare.
The panel expression is CUT OUT of run_experiment with ast and evaluated, not retyped; the dispatcher is the real
bench.merge_arbitration.dispatch_merge_arbitration with a stand-in for the call (nothing is asked, nothing paid).
Prints FALSIFIED when an undeclared seat is asked; exits clean otherwise."""
import ast, glob, json, os, pathlib, sys, types
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR"), "set CDSFL_SHADOW_LOG_DIR to a scratch folder"
import bench.reference_runner_v3 as rr
import experiment_11_orchestrator as seats
from bench.merge_arbitration import dispatch_merge_arbitration

RUNNER_SOURCE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/reference_runner_v3.py"   # or a patched copy
tree = ast.parse(RUNNER_SOURCE.read_text(encoding="utf-8"))
run = next(n for n in tree.body if getattr(n, "name", "") == "run_experiment")
panel_expr = next(v for n in ast.walk(run) if isinstance(n, ast.Dict)
                  for k, v in zip(n.keys, n.values)
                  if isinstance(k, ast.Constant) and k.value == "panel"
                  and any(isinstance(k2, ast.Constant) and k2.value == "majority" for k2 in n.keys))
print("the runner's own expression for the arbitration panel:", ast.unparse(panel_expr))
src = (REPO / "bench/launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "build_runner_config_from_dict")
ns = {"RunnerConfig": rr.RunnerConfig, "Any": __import__("typing").Any}
exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), ns)
rr._log = lambda *a, **k: None
leaks = []
for f in sorted(glob.glob(str(REPO / "bench/exp5[01236]_configs/*.json"))):
    raw = json.load(open(f, encoding="utf-8"))
    if os.path.basename(f) == "53_control_zero_live.json":
        continue                                                     # archived, not waiting
    cfg = ns["build_runner_config_from_dict"](raw, types.SimpleNamespace(resume=False))
    if not cfg.merge_arbitration_enabled:
        continue
    exp_config = seats.load_default_config()                         # what launcher_core.load_experiment_config returns
    panel = eval(compile(ast.Expression(panel_expr), "run_experiment", "eval"), vars(rr), {"exp_config": exp_config, "cfg": cfg})
    asked = []
    def stand_in(mc, prompt):
        asked.append(mc.label); return "KEEP_DISTINCT\nrationale: stand-in", 0.0
    result = dispatch_merge_arbitration(
        {"finding_id": "C0009", "description": "d", "proposed_fix": "", "target_file": "", "severity": 0.9},
        [{"canonical_id": "C0001", "description": "a"}, {"canonical_id": "C0002", "description": "b"}],
        panel, stand_in, majority=3, log_fn=lambda *a: None)
    undeclared = sorted(set(asked) - set(cfg.models))
    declared = [m.label for m in rr._declared_models(exp_config, cfg)]
    print(f"{os.path.basename(f)[:40]:40s} declares {len(cfg.models)} seats; arbitration asked {len(asked)}: {asked}; "
          f"undeclared: {undeclared}; _declared_models gives {len(declared)}; decision {result.decision}")
    if undeclared:
        leaks.append(os.path.basename(f))
if leaks:
    print(f"FALSIFIED: in {len(leaks)} waiting file(s) an armed arbitration asks a seat the file does not declare: {leaks}")
    sys.exit(1)
print("clean: no waiting file's arbitration asks an undeclared seat")
