# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 26e4e7163554e2f2398bb84c626ee462dbeea2051d195875d80a7078e5103b7b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A. The author's OWN rehearsal program (the text `PLAYS` of
bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py), taken unchanged out of the test
file, with 1 block of extra ways to stop a run put in front of its last statement.

    python3 -B qa_plays_plus.py REPO RUN HOW

HOW is the author's (through, cutN, stopN, pauseN, on, agree, close) and the extra ways are asked
for through the environment, so that his `resume=HOW not in (...)` line is left as it is:

    QA_ROUNDS=4            play 4 rounds, as the 2 `fable` proposals for the run do
    QA_CONVERGE_AT=K       both gates say "converged" in round K (his `close` plants round 0 only)
    QA_CUT=<point>         end the process (os._exit 137) at a point of the CLOSE:
                             sweep_start    as his `close` does: before the sweep has done anything
                             after_sweep    the sweep is over and its registry is saved
                             after_memory   the immune memory is saved, the chain is not yet built
                             catalogue      the chain is sealed and saved, the report is not written
    QA_HALT_AT=K           the irreducible-queue alarm halts the run in round K
    QA_SWEEP=clear         the sweep's seats hand in a falsifier that confirms for every residual
    QA_MEMORY=<path>       where the immune memory is kept (his is 1 file per run folder)
    QA_SETTINGS='{...}'    further RunnerConfig fields

Nothing here calls a model, holds a key or writes outside RUN and its siblings RUN_*.
"""
import ast
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve()
REPO = pathlib.Path(sys.argv[1]).resolve()
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
plays = next(n.value.value for n in ast.parse(TEST.read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")

EXTRA = r'''
# ---- the extra ways, from qa_plays_plus.py -------------------------------------------------
import json as _json
_ROUNDS = int(os.environ.get("QA_ROUNDS", "0") or 0)
if _ROUNDS:
    ROUNDS = _ROUNDS
_AT = os.environ.get("QA_CONVERGE_AT", "")
if _AT != "":
    _both = R.both_gates_agree
    def _planted(*a, **k):
        return (True, "PLANTED") if now.get("round_idx") == int(_AT) else _both(*a, **k)
    R.both_gates_agree = _planted
_HALT = os.environ.get("QA_HALT_AT", "")
if _HALT != "":
    _alarm = R.build_irreducible_queue_alarm
    def _planted_alarm(registry, cfg, round_idx):
        if round_idx == int(_HALT):
            return {"notify": "PLANTED ALARM: 3 criticals are locked as irreducible",
                    "count": 3, "bound": 2, "round": round_idx, "evidence": []}
        return _alarm(registry, cfg, round_idx)
    R.build_irreducible_queue_alarm = _planted_alarm
_CUT = os.environ.get("QA_CUT", "")
def _end(*a, **k):
    print("QA: CUT at", _CUT, flush=True)
    os._exit(137)
if _CUT == "sweep_start":
    R._post_convergence_sweep = _end
elif _CUT == "after_sweep":
    import bench.dm._memory as _M
    _M.ImmuneMemory.load = classmethod(lambda cls, path, *a, **k: _end())
elif _CUT == "after_memory":
    R.study_programme_report = _end
elif _CUT == "catalogue":
    R.export_finding_catalogue = _end
if os.environ.get("QA_SWEEP") == "clear":
    _answer = answer
    def answer(mc, prompt, system, *a, **k):
        if system is R._SWEEP_SYSTEM:
            ids = sorted(set(__import__("re").findall(r"\bC\d{4}\b", prompt)))
            return "".join(
                f"FALSIFIER: {c}\n```python\nassert False, 'FALSIFIED: {c} shown again'\n```\n"
                for c in ids), 0.01
        return _answer(mc, prompt, system, *a, **k)
    R.dispatch_to_model = answer
_MORE = _json.loads(os.environ.get("QA_SETTINGS", "{}"))
_MEM = os.environ.get("QA_MEMORY", "")
_run = R.run_experiment
def _run_plus(exp, text, cfg):
    if _MEM:
        cfg.immune_memory_path = _MEM
    for _k, _v in _MORE.items():
        setattr(cfg, _k, _v)
    return _run(exp, text, cfg)
R.run_experiment = _run_plus
# ---- his program goes on ------------------------------------------------------------------
'''
anchor = 'core = REPO / "bench/directives/universal/cdsfl_core_formal.md"'
assert plays.count(anchor) == 1, "the author's program has changed; this driver must be read again"
program = plays.replace(anchor, EXTRA + anchor)
sys.argv = [str(HERE), *sys.argv[1:]]
exec(compile(program, "PLAYS+extra", "exec"), {"__name__": "__main__"})
