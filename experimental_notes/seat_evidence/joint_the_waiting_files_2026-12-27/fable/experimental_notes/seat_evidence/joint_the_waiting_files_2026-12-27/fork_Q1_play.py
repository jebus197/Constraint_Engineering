# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 75bc2adcbbb35610fc3483f4d032e691e8cd0dcdb8e0af3ef0d744e3de1cf57b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q1, seat `fable` (fork Q1), joint round. Attack the line that names what the count by place did not count.

Imports the REAL runner (path given as argv[1], default bench/reference_runner_v3.py) and plays registries
through the real `FindingRegistry.register` / `.resolve`, `_settled_novelty_series`,
`_corroborated_novelty_series`, `_location_keyed_critical_series`, `_check_state_convergence`,
`_check_hardened_convergence` and `both_gates_agree`. Nothing is retyped. Settings: a file that waits.
No exam text, no key, no run.

Each play: early rounds file critical findings at distinct claims; then the 3 closing rounds. The attack is a
critical finding that ARRIVED in the closing rounds, that the close passed over, and that the close's own
text does not name. Prints FALSIFIED per play where that happens.

    python3 fork_Q1_play.py [path/to/reference_runner_v3.py]
"""
import importlib.util
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
RUNNER = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "bench/reference_runner_v3.py"
if RUNNER == (ROOT / "bench/reference_runner_v3.py").resolve():
    import bench.reference_runner_v3 as R                                   # noqa: E402
else:
    # Another source text is run AS IF it stood at the runner's own path (compiled under the real file name).
    import types
    import bench
    REAL = ROOT / "bench" / "reference_runner_v3.py"
    R = types.ModuleType("bench.reference_runner_v3")
    R.__file__, R.__package__ = str(REAL), "bench"
    sys.modules["bench.reference_runner_v3"] = R
    exec(compile(RUNNER.read_text(encoding="utf-8"), str(REAL), "exec"), R.__dict__)
    bench.reference_runner_v3 = R
R._log = lambda *a, **k: None
CFG = R.RunnerConfig.from_json(str(ROOT / "bench/exp52_configs/52_factorial_cell_A.json"))
SYMS = frozenset(f"PH-{n:02d}" for n in range(1, 25))
W = CFG.gamma_alt_consecutive_zero_crit


def file_one(reg, n, claim, rnd, severity=0.9, text=None):
    f = R.Finding(finding_id=f"F{n:03d}", model_id="CC2", round_idx=rnd, flaw_class=1, severity=severity,
                  abstraction_index=0.5, description=text or f"PH-{claim:02d} is false: the sign is reversed.",
                  proposed_fix="", target_file="", verified=True, origin_type="model")
    cid = reg.register(f, "CC2")
    reg.entries[cid]["falsifier_verdict"] = "CONFIRMED"
    reg.resolve(cid, "CONFIRMED", rnd)
    return cid


def play(label, early, closing_actions, rounds=None):
    """`closing_actions`: {round: callable(reg, round, state)} run after that round's filing."""
    reg = R.FindingRegistry()
    gate_history, open_ch_history = [], []
    n, claim = 0, 1
    state = {"n": 0, "arrived": []}
    rounds = rounds or (len(early) + W)
    for r in range(rounds):
        for _ in range(early[r] if r < len(early) else 0):
            file_one(reg, n, claim, r)
            n += 1
            claim += 1
        state["n"], state["claim"] = n, claim
        if r in closing_actions:
            closing_actions[r](reg, r, state)
            n, claim = state["n"], state["claim"]
        by_entry = R._settled_novelty_series(reg, r)[1]
        by_place = R._location_keyed_critical_series(reg, r, SYMS)
        novel = R._corroborated_novelty_series(reg, r)[0][r]
        gamma_all = R._estimate_gamma(R._settled_novelty_series(reg, r)[0])
        st, why_s = R._check_state_convergence(r, reg, novel, gamma_all, gate_history, CFG,
                                               open_ch_history=open_ch_history)
        v0, why0, _ = R._check_hardened_convergence(r, reg, CFG, n_live=len(CFG.models))
        v1, why1, t1 = R._check_hardened_convergence(r, reg, CFG, n_live=len(CFG.models), quiet_series=by_place)
        both0 = R.both_gates_agree(st, why_s, v0, why0)[0]
        both1, why_both1 = R.both_gates_agree(st, why_s, v1, why1)
        print(f"  {label} R{r}: by entry={by_entry[r]} by place={by_place[r]} novel={novel} state={st} "
              f"V0={v0} V1={v1} BOTH V0={both0} V1={both1} mode={t1.get('mode')} "
              f"critical_not_counted={t1.get('critical_not_counted')}")
        if both1:
            tail = why_both1[why_both1.find("HARDENED_CONVERGED"):]
            print(f"    CLOSED at round {r} by both rules (V0 with both rules closes too: {both0}). The gamma gate says:\n      {tail}")
            missed = [(c, what) for c, what in state["arrived"] if c not in why_both1]
            named = [c for c, _ in state["arrived"] if c in why_both1]
            print(f"    arrived in the {W} closing rounds and passed over: {state['arrived']}")
            print(f"    named by the close: {named}; telemetry critical_not_counted={t1.get('critical_not_counted')}")
            if missed:
                print(f"    FALSIFIED: the close passed over {missed} and its text does not name "
                      f"{[c for c, _ in missed]}")
            else:
                print("    not falsified: every critical that arrived in the closing rounds is named")
            return r, missed
    print(f"    {label}: V1 with both rules never closes it in {rounds} rounds")
    return None, []


def at_named_place(reg, r, state):
    """Control (the blind round's case): a new confirmed critical at a place an earlier one named."""
    cid = file_one(reg, state["n"], 1, r, text="PH-01 also states a unit that cannot be right: metres are added to seconds.")
    state["n"] += 1
    state["arrived"].append((cid, "new critical entry at a place already named"))


def merged_away(reg, r, state):
    """A new confirmed critical at a NEW place, filed in a closing round and MERGED into an older entry."""
    cid = file_one(reg, state["n"], 20, r, text="PH-20 states a unit that cannot be right: metres are added to seconds.")
    state["n"] += 1
    reg.resolve(cid, "MERGED", r, merged_into="C0001")
    state["arrived"].append((cid, f"new critical at a NEW place (PH-20), status now {reg.entries[cid]['status']}"
                                  f" into {reg.entries[cid].get('merged_into')}"))


def duplicate_away(reg, r, state):
    cid = file_one(reg, state["n"], 21, r, text="PH-21 divides by a quantity that is 0 at the stated limit.")
    state["n"] += 1
    reg.resolve(cid, "DUPLICATE", r)
    state["arrived"].append((cid, f"new critical at a NEW place (PH-21), status now {reg.entries[cid]['status']}"))


def not_merged_control(reg, r, state):
    cid = file_one(reg, state["n"], 22, r, text="PH-22 states a unit that cannot be right: metres are added to seconds.")
    state["n"] += 1
    state["arrived"].append((cid, "new critical at a NEW place (PH-22), left standing"))


def unconfirmed_in_static_queue(reg, r, state):
    """A critical candidate filed in a closing round, no runnable test, handed to the human's queue."""
    cid = file_one(reg, state["n"], 23, r, text="PH-23 contradicts the conservation law it cites two lines above.")
    state["n"] += 1
    e = reg.entries[cid]
    e["falsifier_verdict"] = ""
    reg.resolve(cid, "UNCONFIRMED", r)
    e["routing_deferred"] = True
    state["arrived"].append((cid, f"critical candidate at a NEW place (PH-23), status {e['status']}, routing_deferred"))


def extended_in_closing_round(reg, r, state):
    """A seat does what the prompt asks ("CONFIRM or EXTEND instead of duplicating"): it reports a 2nd fault
    as an EXTEND of a standing critical entry. Recorded by the real `add_verdict` and the real
    `_update_finding_statuses`; no new entry exists."""
    reg.add_verdict("C0001", "Codex", "EXTEND", r,
                    evidence="PH-20 carries the same reversed sign, so the period derived in PH-21 is wrong as well")
    try:
        R._update_finding_statuses(reg, r, cfg=CFG)
    except Exception as exc:                                    # the play does not depend on it
        print(f"    (_update_finding_statuses raised {type(exc).__name__}: {exc})")
    print(f"    recorded on C0001: extensions={reg.entries['C0001'].get('extensions')} status={reg.entries['C0001']['status']}")
    state["arrived"].append(("C0001", "EXTEND in a closing round: a 2nd fault (PH-20, PH-21) recorded on the standing critical C0001"))


def merge_voted_in_closing_round(reg, r, state):
    """A new critical at a NEW place; 2 seats vote MERGE into C0001. The real `_update_finding_statuses` decides."""
    f = R.Finding(finding_id=f"F{state['n']:03d}", model_id="CC2", round_idx=r, flaw_class=1, severity=0.9,
                  abstraction_index=0.5, description="PH-19 states a unit that cannot be right: metres are added to seconds.",
                  proposed_fix="", target_file="", verified=True, origin_type="model")
    cid = reg.register(f, "CC2")
    state["n"] += 1
    for seat in ("Codex", "Gemini"):
        reg.add_verdict(cid, seat, "MERGE", r, evidence="merged_into=C0001")
    R._update_finding_statuses(reg, r, cfg=CFG)
    e = reg.entries[cid]
    print(f"    after 2 MERGE votes and the real status step: {cid} status={e['status']} merged_into={e.get('merged_into')} "
          f"merge_candidate_of={e.get('merge_candidate_of')}")
    state["arrived"].append((cid, f"new critical at a NEW place (PH-19), 2 MERGE votes, status now {e['status']}"))


if __name__ == "__main__":
    print(f"runner: {RUNNER}")
    print(f"settings: hardened={CFG.hardened_gate_enabled} theta={CFG.gamma_alt_threshold} W={W} "
          f"state rounds={CFG.consecutive_rounds_required} max_novel_findings={CFG.max_novel_findings} "
          f"merge arbitration={getattr(CFG, 'merge_arbitration_enabled', None)} seats={len(CFG.models)}")
    early = [9, 5, 3, 1]
    results = {}
    for label, actions in (
        ("control, at a named place", {5: at_named_place}),
        ("control, new place left standing", {5: not_merged_control}),
        ("MERGED in a closing round", {5: merged_away}),
        ("DUPLICATE in a closing round", {5: duplicate_away}),
        ("UNCONFIRMED, human's queue", {5: unconfirmed_in_static_queue}),
        ("2 MERGE votes in a closing round (real status step)", {5: merge_voted_in_closing_round}),
        ("EXTEND in a closing round", {5: extended_in_closing_round}),
    ):
        print(f"{label}: early critical entries per round {early}, action in round 5 of 0..6")
        results[label] = play(label, early, actions)
        print()
    HAND_SET = ("MERGED in a closing round", "DUPLICATE in a closing round")
    print("NOTE: the 2 plays", HAND_SET, "set a status by hand that no live path of this runner writes "
          "(a merge by votes gives WITHHELD: see the play with 2 MERGE votes); they are not counted below.")
    bad = [k for k, (r, missed) in results.items() if missed and k not in HAND_SET]
    print("SUMMARY:", {k: ("closed at %s, unnamed %s" % (r, [c for c, _ in m]) if r is not None else "stays open")
                       for k, (r, m) in results.items()})
    if bad:
        print(f"FALSIFIED: {len(bad)} play(s) that a run can reach closed by both rules over a critical of the closing rounds that the close does not name: {bad}")
    else:
        print("NOT FALSIFIED: in every play a run can reach, what arrived in the closing rounds is counted or named")
