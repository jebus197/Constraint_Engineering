# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0b072f95a6ac8914ed4b32f7448819d797cbe2423b97eefa8ecf3715c427b713
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. Can the review gate's MECHANICALLY_BROKEN clause fire on a real registry?

`_hil_count_mechanical(registry)` feeds `RunEvidence.mechanical_faults`. The real
`FindingRegistry.entries` is a dict keyed by canonical id. This builds a REAL
FindingRegistry whose every entry carries the stamp the runner itself writes
(`entry["mechanical_fault"] = True`), and asks the real counter and the real
`assess`.

FALSIFIED is printed iff the counter returns fewer than the stamped entries.
usage: qi_the_mechanical_clause_can_fire.py [path to reference_runner_v3.py]
"""
import importlib.util, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench" / "reference_runner_v3.py"
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
spec = importlib.util.spec_from_file_location("runner_under_test", SRC)
R = importlib.util.module_from_spec(spec); sys.modules["runner_under_test"] = R
spec.loader.exec_module(R)
from bench import hil_review_trigger as T

reg = R.FindingRegistry.from_dict({})
assert isinstance(reg.entries, dict), type(reg.entries)
for i in range(8):
    reg.entries[f"C{i:04d}"] = {"status": "OPEN", "severity": "CRITICAL",
                                "mechanical_fault": True}
n = R._hil_count_mechanical(reg)
print(f"entries stamped mechanical_fault=True: {len(reg.entries)}; the counter returned: {n}")
ev = T.RunEvidence(round_idx=1, max_rounds=4, gamma_critical=0.0,
                   gamma_critical_threshold=0.30, earliest_round=3,
                   gamma_critical_history=(0.0, 0.0),
                   mechanical_faults=n, total_findings=len(reg.entries),
                   elapsed_s=10.0, wall_clock_cap_s=1800.0)
v = T.assess(ev)
print("assess ->", v.should_pause, v.clause)
if n != len(reg.entries):
    print("a run whose every finding is a mechanical fault is not paused")
    print("FALSIFIED")
