# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 99cc63ecf337296b660488dcdd0c6271da73dee42bd50e2f8c9dc4c51a59bed7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a): is 1 repair credited twice when its finding's test is replaced and the new test gives the same answer?

Drives the production `_evaluate_sk_for_findings` and `clear_stale_resolution_stamps` with the
fixture of bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py (imported, not copied).
Round 0: trial CURED, judged and credited. Round 2: the test is replaced, so the trial's answer is
dropped (`clear_stale_resolution_stamps`). Round 3: the new test's trial says CURED again.
The rule in RR says: judged again ONLY when its text or the answer of its trial is another one.
Prints FALSIFIED if the risk of its class is lowered a 2nd time by the same repair with the same answer.
"""
import os
import sys
import pathlib

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tests")]

import importlib  # noqa: E402

t = importlib.import_module("test_rk_carries_forward_across_rounds_2026-10-31")
from bench.reference_runner_v3 import (  # noqa: E402
    _evaluate_sk_for_findings, clear_stale_resolution_stamps)

reg, carry = t._mk_registry([1], trial=None), {}
[entry] = reg.entries.values()
entry["status"] = "CONFIRMED"
entry["falsifier_verdict"] = "CONFIRMED"
judged, risk = [], []


def play(note):
    s = _evaluate_sk_for_findings(reg, t.TARGET_SRC, "toy_target.py", baseline=t._BASELINE,
                                  round_idx=len(judged), rk_carry=carry)
    judged.append(s["evaluated"])
    risk.append(round(carry.get(1, 0.5), 4))
    print(f"round {len(judged) - 1}: {note:<55} evaluated={judged[-1]} "
          f"tristate={entry['sk_result']['tristate']:<10} R_carry={risk[-1]}")


entry["fix_efficacy"] = {"outcome": t.CURED}
entry["fix_efficacy_attempted"] = True
play("trial of test 1 says CURED")
entry["status"] = "CLOSED"
play("nothing changed")
clear_stale_resolution_stamps(entry)          # the test is replaced: the trial is dropped
play("test replaced, trial dropped, new trial not yet made")
entry["fix_efficacy"] = {"outcome": t.CURED}  # the new test's trial gives the same answer
entry["fix_efficacy_attempted"] = True
play("trial of test 2 says CURED, the same answer")

credits = sum(1 for a, b in zip([0.5] + risk, risk) if b < a - 1e-9)
print(f"credits of 1 repair with 1 answer: {credits}; risk series {risk}")
if credits > 1:
    print("FALSIFIED: the same repair with the same answer of its trial lowered the risk of its "
          "class twice, because the dropped trial (outcome None) changed the stamp in between")
