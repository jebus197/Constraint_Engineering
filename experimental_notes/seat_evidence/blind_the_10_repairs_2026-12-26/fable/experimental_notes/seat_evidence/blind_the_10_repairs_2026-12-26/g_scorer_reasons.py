# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fc0971dc75fc885162bf21b1cff7beac56103e2f2f9d90c4dca45cbc4a576921
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""G: the scorer of the orchestrator arm (`score_o2`), fed the end of a run as its own test
feeds it. For every reason under which an archived report carries `converged_at`, the verdict.
A run that used up its rounds is not converged (core directive, section 3: budget exhaustion is
not convergence), so FALSIFIED where such an end is scored HOLDS. Exits cleanly otherwise.
Run: python3 <this file>"""
import importlib.util, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "scripts")]
spec = importlib.util.spec_from_file_location(
    "scorer", ROOT / "scripts/score_the_orchestrator_arm_2026-11-03.py")
S = importlib.util.module_from_spec(spec); sys.modules["scorer"] = S; spec.loader.exec_module(S)

def scored(report):
    here = pathlib.Path(tempfile.mkdtemp(prefix="fable_score_"))
    (here / "runner_state.json").write_text(json.dumps(
        {"gamma_history": [0.1] * 6, "gate_history": [False] * 6}))
    (here / "x_report.json").write_text(json.dumps(report))
    return S.score_o2(here)["verdict"]

wrong = 0
for f in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    try:
        d = json.loads(f.read_text(errors="replace"))
    except Exception:
        continue
    reason = str(d.get("convergence_reason") or "") if isinstance(d, dict) else ""
    if isinstance(d, dict) and d.get("converged_at") is not None and reason.upper().startswith(
            ("MAX_ROUNDS", "BUDGET", "EXTENSION", "STALL", "CHURN")):
        v = scored({k: d.get(k) for k in ("converged_at", "total_rounds", "max_rounds", "convergence_reason")})
        used_up = reason.upper().startswith(("MAX_ROUNDS", "BUDGET"))
        wrong += used_up and v == "HOLDS"
        print(f"{f.parent.name[:34]:34} {reason[:26]:26} converged_at={d.get('converged_at')} "
              f"rounds={d.get('total_rounds')}/{d.get('max_rounds')} -> {v}")
if wrong:
    print(f"FALSIFIED: {wrong} archived end(s) that used up their rounds are scored HOLDS")
