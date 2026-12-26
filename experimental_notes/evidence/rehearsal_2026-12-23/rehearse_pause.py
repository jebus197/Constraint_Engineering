"""Drive the runner's own round loop with canned answers, IN A COPY OF THE PROJECT. No keys, no
model, no network: stand-in seats, each raising 1 new finding a round.

    python3 -B rehearse_pause.py FOLDER ROUNDS [stop=K] [pause=K] [quit=K] [resume]

FOLDER is outside the project. REHEARSE_PLAIN=1: findings without a falsifier, quick.
REHEARSE_RICH=1: 3 seats, votes, a withdrawal, falsifiers handed in later.
REHEARSE_SETTINGS='{"falsifier_gate_enabled": false}' sets runner settings.
`quit=K` ends the process while round K is being answered.

`stop=K` ends the process right after round K's answers are saved, which is where a run that
is stopped by hand while it judges its findings has got to.
"""
import json
import os
import pathlib
import re
import site
import sys
import time

REPO = pathlib.Path(os.environ.get("REHEARSE_REPO") or pathlib.Path(__file__).resolve().parents[3])
folder, rounds = pathlib.Path(sys.argv[1]).resolve(), int(sys.argv[2])
stop = next((int(a[5:]) for a in sys.argv if a.startswith("stop=")), None)
os.environ["PYTHONUSERBASE"] = site.getuserbase()
os.environ["HOME"] = str(folder.parent / (folder.name + "_home"))
pathlib.Path(os.environ["HOME"]).mkdir(parents=True, exist_ok=True)
for k in list(os.environ):
    if k.endswith("_API_KEY"):
        del os.environ[k]
os.chdir(REPO)
sys.dont_write_bytecode = True
sys.path[:0] = [str(REPO), str(REPO / "bench")]

import reference_runner_v3 as R  # noqa: E402
from live_dispatch_policy import install_paid_tripwire  # noqa: E402

install_paid_tripwire()
TARGET = "bench/zz_rehearsal_target.py"
(REPO / TARGET).write_text("".join(
    f"def add_{i}(a, b):\n    \"\"\"The sum of a and b.\"\"\"\n    return a - b - {i}\n\n\n"
    for i in range(24)))

calls = []
RICH = bool(os.environ.get("REHEARSE_RICH"))
SEATS = ["CC2-SIM", "Codex-SIM"] + (["Gemini-SIM"] if RICH else [])


def code(i, fires):
    want = "5" if fires else f"{-1 - i}"
    return (f"```python\nimport pathlib\nns = {{}}\n"
            f"exec(pathlib.Path({str(REPO / TARGET)!r}).read_text(), ns)\n"
            f"got = ns['add_{i}'](2, 3)\n"
            f"assert got == {want}, f'FALSIFIED: add_{i}(2, 3) gave {{got}}'\n"
            f"print('NOT FALSIFIED: add_{i} behaves')\n```\n")


def rich(rnd, seat, prompt):
    """New findings, votes, a withdrawal and a falsifier handed in later, by round and seat."""
    i, out = 3 * rnd + seat, []
    sev = (0.9, 0.5, 0.3, 0.8)[i % 4]
    out.append(f"FINDING_ID: F{i:03d}\nFLAW_CLASS: 1\nSEVERITY: {sev}\nTARGET_FILE: {TARGET}\n"
               f"DESCRIPTION: add_{i} on line {5 * i + 3} returns the difference of its 2 arguments "
               f"less {i}, although its text promises their sum.\nPROPOSED_FIX: return a + b in add_{i}\n")
    if i % 3 != 1:                                # 1 finding in 3 comes without its falsifier
        out.append("FALSIFIER:\n" + code(i, fires=i % 2 == 0))
    if rnd:
        first = 3 * (rnd - 1) + 1                 # the canonical numbers of the round before
        for k in range(3):
            word = ("CONFIRM", "CHALLENGE", "CONFIRM", "CHALLENGE")[(seat + k + rnd) % 4]
            out.append(f"{word} C{first + k:04d} | read again in round {rnd}")
        if seat == 0:
            out.append(f"WITHDRAW C{first + 1:04d}: the text can be read either way")
        if seat == 1:
            out.append(f"FALSIFIER: C{first + 1:04d}\n" + code(first, fires=rnd % 2 == 1))
        out.append(f"CHALLENGE C0003 | seat {seat} still sees no defect here")
    return "\n".join(out)


def answer(mc, prompt, cdsfl_text, *a, **k):
    rnd = CURRENT["round"]
    seat = SEATS.index(mc.label)
    if f"quit={rnd}" in sys.argv:
        print(f"STOPPED while round {rnd} was being answered", flush=True)
        os._exit(137)
    i = 2 * rnd + seat
    time.sleep(0.4 * seat)            # the seats always answer in the same order
    calls.append((rnd, mc.label, len(prompt)))
    kept = folder.parent / (folder.name + "_prompts")
    kept.mkdir(exist_ok=True)
    n = sum(1 for c in calls if c[:2] == (rnd, mc.label))
    (kept / f"r{rnd}_{mc.label}_{n}.txt").write_text(f"{cdsfl_text}\n=====\n{prompt}")
    if RICH:
        return rich(rnd, seat, prompt), 0.01
    plain = os.environ.get("REHEARSE_PLAIN")
    text = (f"FINDING_ID: F{i:03d}\nFLAW_CLASS: 1\nSEVERITY: 0.8\n"
            f"TARGET_FILE: {TARGET}\n"
            f"DESCRIPTION: add_{i} on line {5 * i + 3} returns the difference of its 2 "
            f"arguments less {i}, although its text promises their sum.\n"
            f"PROPOSED_FIX: return a + b in add_{i}\n"
            f"FALSIFIER:\n```python\nimport pathlib\n"
            f"src = pathlib.Path({str(REPO / TARGET)!r}).read_text()\n"
            f"ns = {{}}\nexec(src, ns)\n"
            f"assert ns['add_{i}'](2, 3) == 5, 'FALSIFIED: add_{i} does not add'\n```\n")
    return (text.split('FALSIFIER:')[0] if plain else text), 0.01


CURRENT = {"round": 0}
for name in ("_dispatch_round_star", "_dispatch_round_relay"):
    if hasattr(R, name):
        real = getattr(R, name)

        def wrapped(*a, _real=real, **k):
            for v in list(a) + list(k.values()):
                if isinstance(v, int) and not isinstance(v, bool):
                    CURRENT["round"] = v
                    break
            return _real(*a, **k)
        setattr(R, name, wrapped)
R.dispatch_to_model = answer
R._multiturn_fallback = lambda mc, prompt, *a, **k: answer(mc, prompt, "")
# The claim classifier would call a small model through the command line; it does not here.
import bench.immune_agents as IA  # noqa: E402
for m in (IA, sys.modules.get("immune_agents")):
    if m is not None:
        m._get_claude_cli = lambda: None

pause = next((int(a[6:]) for a in sys.argv if a.startswith("pause=")), None)
if pause is not None:
    assess = R._hil_trigger.assess

    def paused(evidence, *a, **k):
        v = assess(evidence, *a, **k)
        if evidence.round_idx == pause:
            v = R._hil_trigger.Verdict(True, "REHEARSED", ("a rehearsed pause",), v.measured, "")
        return v
    R._hil_trigger.assess = paused

if stop is not None:
    persist = R.InsectBrain.persist

    def cut(self, round_idx, *a, **k):
        out = persist(self, round_idx, *a, **k)
        if round_idx == stop:
            print(f"STOPPED right after round {round_idx}'s answers were saved", flush=True)
            sys.stdout.flush()
            os._exit(137)
        return out
    R.InsectBrain.persist = cut

settings = json.loads(os.environ.get("REHEARSE_SETTINGS", "{}"))
if RICH:
    # As the start route sets them, less what copies the whole project for every check.
    settings = {**dict(sk_enabled=True, merge_arbitration_enabled=True, hardened_gate_enabled=True,
                       severity_calibration_enabled=True, latent_tagger_enabled=True,
                       discrimination_control_ask=True, verification_min_round=2,
                       consecutive_rounds_required=3, max_contested_rounds=3,
                       shadow_cell_config={"_macrophage": {"mode": "patrol"}},
                       apply_fixes_back_enabled=False, falsifier_gate_enabled=True), **settings}
    R._build_discrimination_overlay = lambda *a, **k: None
core = (REPO / "bench/directives/universal/cdsfl_core_formal.md")
seats = SEATS
models = [R.ModelConfig(label=v, model_id="sim", api="sim",
                        role="player_manager" if i == 0 else "participant",
                        system_prompt_path=str(core), timeout=60, max_retries=1)
          for i, v in enumerate(seats)]
exp = R.ExperimentConfig(models=models, logs_dir=str(folder), budget_limit=0.0,
                         cdsfl_system_prompt="")
base = dict(experiment_name="rehearsal", models=list(seats), test_article=TARGET,
            domain="software", max_rounds=rounds, extension_cap=rounds,
            falsifier_gate_enabled=True, hil_review=True, resume="resume" in sys.argv,
            routing_enabled=False, burst_mode="off", pattern="four_layer",
            location_keyed_convergence=True, earliest_stop_round=rounds + 5,
            stall_gamma_terminate=1.01, stall_gamma_advisory=1.01)
base.update(settings)
cfg = R.RunnerConfig(**base)
try:
    result = R.run_experiment(exp, core.read_text(), cfg)
except SystemExit as e:
    print("EXIT", e.code, flush=True)
    sys.exit(e.code)
print("rounds dispatched:", sorted({c[0] for c in calls}), "calls:", len(calls))
state = json.loads((folder / "runner_state.json").read_text())
print("findings in the registry:", len(state["registry"].get("entries", {})))
print("per-round series:", {k: len(v) for k, v in state.items()
                            if isinstance(v, list) and k != "itc_hil_flags"})
print("report rounds:", len(result.get("rounds", [])),
      "gamma_critical_history:", result.get("gamma_critical_history"))
