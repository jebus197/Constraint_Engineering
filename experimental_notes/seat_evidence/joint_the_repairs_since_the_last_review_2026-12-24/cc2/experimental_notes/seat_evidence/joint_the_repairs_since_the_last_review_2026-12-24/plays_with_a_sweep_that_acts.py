# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9a2e53b241680be67d2afede59102139d677a5ae10b9eaa205c996df34fa4b80
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The author's PLAYS driver from bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py,
copied verbatim and changed in 3 places only (ROUNDS from the environment; a sweep answer
that acts; `sweepcutK` and `aftersweep` cut points). argv: REPO RUN HOW."""

import collections, inspect, os, pathlib, sys, time
REPO, RUN, HOW = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
WORDS = pathlib.Path(f"{RUN}_words"); WORDS.mkdir(exist_ok=True)
os.environ["HOME"] = f"{RUN}_home"
for name in [n for n in os.environ if n.endswith("_API_KEY")]:
    del os.environ[name]
os.chdir(REPO)
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R
import bench.immune_agents as IA
from live_dispatch_policy import install_paid_tripwire
install_paid_tripwire()
IA.run_immune_pipeline = lambda new_findings, **k: IA.ImmuneResponse(
    [], {}, {}, {}, list(new_findings), [], 0.0, False, {}, {}, True)
R._build_discrimination_overlay = lambda *a, **k: None
R.FINGERPRINT_DIR = pathlib.Path(f"{RUN}_fingerprints")
SEATS, TARGET = ["CC2-SIM", "Codex-SIM"], "bench/dm/_types.py"
ROUNDS = 1 if HOW == "agree" else int(os.environ.get("ROUNDS", "3"))
now, asked = {}, collections.Counter()

SWEPT = collections.Counter()
def answer(mc, prompt, system, *a, **k):
    seat = SEATS.index(mc.label)
    if system == R._SWEEP_SYSTEM:
        SWEPT["calls"] += 1
        if HOW == f"sweepcut{SWEPT['calls']}":
            os._exit(137)
        (WORDS / f"sweep_{seat}_{SWEPT['calls']}").write_text(prompt)
        return ("".join(f"FALSIFIER: {c}\n```python\nprint('the claim holds')\n```\n"
                        for c in ("C0001", "C0002"))), 0.01
    rnd = now["round_idx"]
    if HOW == f"stop{rnd}":
        os._exit(137)
    time.sleep(0.3 * seat)                                  # always in the same order
    (WORDS / f"{rnd}_{seat}_{asked[rnd, seat]}").write_text(prompt)
    asked[rnd, seat] += 1
    n = 2 * rnd + seat
    votes = "".join(f"{('CONFIRM', 'CHALLENGE')[(seat + c) % 2]} C{c:04d} | read again\n"
                    for c in range(1, 2 * rnd + 1))
    return (f"FINDING_ID: F{n}\nFLAW_CLASS: 1\nSEVERITY: {(0.9, 0.5, 0.8)[n % 3]}\n"
            f"TARGET_FILE: {TARGET}\nDESCRIPTION: definition {n} promises what it does not hold\n"
            f"PROPOSED_FIX: say what definition {n} holds\n"
            f"FALSIFIER:\n```python\nprint('NOT FALSIFIED')\n```\n{votes}"
            + ("WITHDRAW C0002: it can be read either way\n" if n == 2 else "")), 0.01

def knowing_the_round(name):
    real = getattr(R, name)
    def dispatch(*a, **k):
        now.update(inspect.signature(real).bind(*a, **k).arguments)
        return real(*a, **k)
    setattr(R, name, dispatch)

knowing_the_round("_dispatch_round_star")
knowing_the_round("_dispatch_round_relay")
R.dispatch_to_model = answer
R._multiturn_fallback = lambda mc, prompt, *a, **k: answer(mc, prompt, "")
saves = R.InsectBrain.persist
def persist(self, round_idx, *a, **k):
    saves(self, round_idx, *a, **k)
    if HOW == f"cut{round_idx}":
        os._exit(137)
R.InsectBrain.persist = persist
weighs = R._hil_trigger.assess
def assess(evidence):
    if HOW == f"pause{now['round_idx']}":
        return R._hil_trigger.Verdict(True, "PLANTED")
    return weighs(evidence)
R._hil_trigger.assess = assess
if HOW == "agree":
    R._check_state_convergence = lambda *a, **k: (True, "PLANTED")
if os.environ.get("IRQ_FROM"):                              # a queue over its bound from round N on
    R.build_irreducible_queue_alarm = lambda registry, cfg, round_idx: (
        {"notify": "PLANTED queue over its bound", "count": 3, "bound": 2}
        if round_idx >= int(os.environ["IRQ_FROM"]) else None)
if HOW == "aftersweep":
    R.export_finding_catalogue = lambda *a, **k: os._exit(137)
if HOW == "close":                                          # cut off after its rounds are over
    R.both_gates_agree = lambda *a, **k: (True, "PLANTED")
    R._post_convergence_sweep = lambda *a, **k: os._exit(137)

core = REPO / "bench/directives/universal/cdsfl_core_formal.md"
models = [R.ModelConfig(label=s, model_id=s, api="sim", role=role, timeout=60, max_retries=1,
                        system_prompt_path=str(core))
          for s, role in zip(SEATS, ("player_manager", "participant"))]
R.run_experiment(
    R.ExperimentConfig(models=models, logs_dir=str(RUN), budget_limit=0.0, cdsfl_system_prompt=""),
    core.read_text(),
    R.RunnerConfig(
        experiment_name="played", models=SEATS, test_article=TARGET, domain="software",
        max_rounds=ROUNDS, extension_cap=ROUNDS,
        wall_clock_cap_s=float(os.environ.get('WALL', '1e9')), earliest_stop_round=9, pattern="four_layer",
        hil_review=True, hil_interaction={"purpose_of_the_experiment": "p"},
        burst_mode="off", routing_enabled=False, apply_fixes_back_enabled=False,
        falsifier_gate_enabled=True, sk_enabled=True, hardened_gate_enabled=True,
        location_keyed_convergence=True, severity_calibration_enabled=True,
        merge_arbitration_enabled=True, stall_gamma_terminate=1.01, stall_gamma_advisory=1.01,
        immune_memory_path=f"{RUN}_memory.json",
        resume=HOW not in ("through", "agree", "cut0", "close")))
