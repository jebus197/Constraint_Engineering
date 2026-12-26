# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4b34c02daf1a353314fd798aaec007e419d8c1fc6b00685d24ddf87199bfac93
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. Does a carried-on run get back every series its last round SAVED?

The runner saves its end-of-round state to `runner_state.json` and reads it back in
the `if cfg.resume and brain.load_checkpoint():` block of `run_experiment`. This
falsifier does NOT retype that block. It takes the block's own syntax tree out of
bench/reference_runner_v3.py, runs it against a state file written with the key
names the runner's own save uses, and compares each list the round loop appends
to with what was saved.

FALSIFIED is printed iff a series that is saved is not restored.
usage: qi_resume_restores_what_was_saved.py [path to reference_runner_v3.py]
"""
import ast, json, pathlib, sys, tempfile, types

REPO = pathlib.Path(__file__).resolve().parents[4]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench" / "reference_runner_v3.py"
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import importlib.util
spec = importlib.util.spec_from_file_location("runner_under_test", SRC)
R = importlib.util.module_from_spec(spec); sys.modules["runner_under_test"] = R
spec.loader.exec_module(R)

tree = ast.parse(SRC.read_text(encoding="utf-8"))
block = None
for node in ast.walk(tree):
    if isinstance(node, ast.If) and ast.unparse(node.test) == "cfg.resume and brain.load_checkpoint()":
        block = node
assert block is not None, "the resume block was not found"

# the keys the runner's own save writes, read from the save's own dict literal
saved_keys = None
for node in ast.walk(tree):
    if isinstance(node, ast.Dict):
        keys = [k.value for k in node.keys if isinstance(k, ast.Constant)]
        if "registry" in keys and "gamma_critical_history" in keys and "round_wall_clock" in keys:
            saved_keys = keys
assert saved_keys, "the save was not found"

SERIES = ["novelty_counts", "raw_counts", "rho_history", "gamma_history",
          "gamma_critical_history", "round_withdrawals",
          "round_falsifier_reattachments", "gate_history", "round_wall_clock",
          "open_ch_history", "stall_history", "novel_critical_history"]
SAVED = {
    "registry": {}, "novelty_counts": [5, 3], "raw_counts": [6, 4],
    "rho_history": [0.5, 0.25], "gamma_history": [0.0, 0.11],
    "gamma_critical_history": [0.0, 0.77],
    "round_withdrawals": [{"recorded": 1}, {"recorded": 2}],
    "round_falsifier_reattachments": [{"executed": 3}, {"executed": 4}],
    "gate_history": ["NO_GATE", "NO_GATE"], "round_wall_clock": [10.0, 11.0],
    "open_ch_history": [1, 1], "stall_history": [0, 0],
    "novel_critical_history": [2, 1],
}
for k in SERIES:
    assert k in saved_keys, f"{k} is not a key the runner saves"

with tempfile.TemporaryDirectory() as d:
    logs = pathlib.Path(d)
    (logs / "runner_state.json").write_text(json.dumps(SAVED))
    for m in ("a", "b"):
        (logs / f"r1_{m}_x.json").write_text("{}")
    ns = dict(vars(R))
    ns.update(
        cfg=types.SimpleNamespace(resume=True, models=["a", "b"]),
        brain=types.SimpleNamespace(load_checkpoint=lambda: True, logs_dir=logs,
                                    state=types.SimpleNamespace(current_round=1, active_models=[])),
        _log=lambda *a, **k: None, _itc_model_state={}, _itc_hil_flags=[],
        burst_state=None, start_round=0, registry=None,
        novelty_counts_per_model={}, raw_counts_per_model={},
        cumulative_context_chars=0, consecutive_churn_rounds=0,
        gamma_all_history=[],
    )
    for k in SERIES:
        ns[k] = []          # as run_experiment initialises them before the block
    exec(compile(ast.Module(body=[block], type_ignores=[]), str(SRC), "exec"), ns)

lost = [k for k in SERIES if ns[k] != SAVED[k]]
print("start_round after resume:", ns["start_round"])
for k in SERIES:
    print(f"  {k:34s} saved {len(SAVED[k])}  restored {len(ns[k])}")
print("gamma_all_history (never saved; equals gamma_history when built):",
      ns["gamma_all_history"])
if lost or ns["gamma_all_history"] != SAVED["gamma_history"]:
    print("saved but NOT restored:", lost,
          "| gamma_all_history restored:", ns["gamma_all_history"] == SAVED["gamma_history"])
    print("FALSIFIED")
else:
    print("every saved series is restored")
