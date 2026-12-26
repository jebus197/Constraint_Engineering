# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6969dc2d8d76229f6bd9f9be0093530e92911d2aa623c0a77cd716c97ee06b37
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. Ticket fr:3599a74cc1aa -- does the record a pause writes say WHY it paused?

REAL `hil_review_trigger.assess` produces the Verdict (a stalled run at round 3 of 4), and
the REAL `interaction_record` builds the pause record from it, with the 3 elements the
B20 proposal supplies plus the target.
FALSIFIED is printed iff the record's reason is empty or its verdict is not the clause.
usage: qf_the_pause_record_says_why.py [path to hil_review_trigger.py]
"""
import importlib.util, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/hil_review_trigger.py"
spec = importlib.util.spec_from_file_location("hil_under_test", SRC)
T = importlib.util.module_from_spec(spec); sys.modules["hil_under_test"] = T; spec.loader.exec_module(T)
v = T.assess(T.RunEvidence(round_idx=3, max_rounds=4, gamma_critical=0.0, gamma_critical_threshold=0.41,
                           earliest_round=3, gamma_critical_history=(0.0, 0.0, 0.0, 0.0),
                           mechanical_faults=0, total_findings=5, elapsed_s=100.0, wall_clock_cap_s=7200.0))
assert v.should_pause, v
el = json.load(open(REPO / "bench/b20_configs/b20_dry_run_arm.json"))["hil_interaction"]
el = dict(el, which_target_to_use="bench/runner_core.py")
rec = T.interaction_record(v, 3, el, repo=REPO)
print("verdict:", str(rec["verdict"])[:70], f"({len(str(rec['verdict']))} characters)")
print("reason :", repr(rec["reason"][:110]))
print("complete:", rec["complete"])
if not rec["reason"] or rec["verdict"] != v.clause:
    print("the pause record does not say why the run paused")
    print("FALSIFIED")
