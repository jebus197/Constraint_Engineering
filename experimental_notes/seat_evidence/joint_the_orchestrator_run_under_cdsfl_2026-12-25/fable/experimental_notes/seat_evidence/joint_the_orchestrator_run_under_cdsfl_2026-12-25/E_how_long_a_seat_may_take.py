# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9948befda7acb63a5964bea7435b4cb9872692519546e1f514b0f8c43991de91
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION E (a): the settings say "A seat may take 3600 s over 1 answer, 3 or 5 times that for
the longer kinds of call". What does a reviewer's FINDINGS call get?

1. The 3 lines of bench/reference_runner_v3.py that set `wall_limit` for that call are taken from
   the source as they stand and evaluated for each of the 6 seats, with the ModelConfig values of
   bench/tools/run_simulated_experiment.py (timeout from --timeout 3600, max_retries 1).
2. The REAL shim dispatch is called with that limit and a made-up Claude program that answers at
   once (the fence is left out: sandbox-exec cannot be applied inside this seat's sandbox), and the
   budget it wrote down for the call is printed.
"""
import os, pathlib, re, sys, tempfile, types
os.environ.setdefault("CDSFL_UNDER_PYTEST", "1")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from bench.tools import sim_dispatch_shim as S
R = S.R
src = (REPO / "bench/reference_runner_v3.py").read_text(encoding="utf-8")
lines = re.search(r"\n(    _mult = [^\n]+\n    _retry_budget = [^\n]+\n    wall_limit = [^\n]+\n)", src).group(1)
print("the runner's own lines:\n" + lines)
call = re.search(r"mc, prompt, model_cdsfl, wall_clock_limit=wall_limit", src)
print("handed to the findings call as wall_clock_limit:", bool(call))
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp).resolve()
    (tmp / "claude").write_text(f"#!{sys.executable}\nimport sys; sys.stdin.read(); print('FINDING_ID: F001')\n")
    (tmp / "claude").chmod(0o755)
    os.environ["PATH"] = f"{tmp}{os.pathsep}{os.environ['PATH']}"
    S.panel_sandbox.confine = lambda cmd, *a, **k: (list(cmd), "none: left out in the seat's sandbox")
    R._PANEL_CWD_FOR_WORKERS["path"] = str(tmp)
    dispatch = S.make_shim("opus", 3600, S.DEFAULT_LADDER)
    for seat in ("CC2", "ChatGPT", "Codex", "DeepSeek", "Fable", "Gemini"):
        mc = R.ModelConfig(label=f"{seat}-SIM", model_id="sim", api="sim", role="participant",
                           system_prompt_path="", timeout=3600, max_retries=1)
        scope = {"mc": mc, "base_model_label": R.base_model_label, "getattr": getattr, "max": max, "int": int}
        exec("\n".join(l[4:] for l in lines.splitlines()), scope)
        try:
            dispatch(mc, "the question", "", wall_clock_limit=scope["wall_limit"])
        except Exception as exc:                                    # noqa: BLE001
            print("   (the made-up call:", type(exc).__name__, str(exc)[:60], ")")
        wrote = S.calls()[-1]
        print(f"{seat + '-SIM':13s} wall_limit {scope['wall_limit']:6d} s = {scope['wall_limit'] / 3600:.0f} x 3600"
              f" | budget the shim wrote down for the call: {wrote.get('budget_s')} s")
