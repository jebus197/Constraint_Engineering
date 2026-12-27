# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 547ddccf28fd8d5f946d2e19a5099990ec0639517e0940cf9fb3c5c67af09373
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""F(a) and A(a): 1 repair, the same text and the same answer of its trial, lowers the risk of its
class 2 times when a new test clears the trial and the new trial comes a pass later.

What it counts: how many times `_evaluate_sk_for_findings` lowers `rk_carry` for 1 unchanged repair
whose trial answers CURES before and after its finding's test is replaced.

The 2 orders of a round are both played:
  LATE    - the trial of the new test is not made before the next pass of the gate on repairs (the
            limit of 10 a round, or a test replaced by routing AFTER the round's trials);
  AT ONCE - the trial is made before the next pass.
The rule of the batch (RR, "1 REPAIR IS 1 CYCLE OF THE RISK MODEL") says: judged once, and again
only when its text or the answer of its trial is another one. So both orders must give 1 credit.

Prints FALSIFIED when the 2 orders give different risks; exits cleanly when they agree.
Needs CDSFL_SHADOW_LOG_DIR set to a scratch folder.
"""
import importlib.util
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))

spec = importlib.util.spec_from_file_location(
    "t_rk", REPO / "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
import bench.reference_runner_v3 as R  # noqa: E402

CURED = t.CURED


def play(late: bool):
    reg, carry = t._mk_registry([1], trial=None), {}
    [entry] = reg.entries.values()
    entry.update(status="CONFIRMED", falsifier_code="old", falsifier_verdict="CONFIRMED")
    risk, n = [], 0

    def gate():
        nonlocal n
        R._evaluate_sk_for_findings(reg, t.TARGET_SRC, "toy_target.py", baseline=t._BASELINE,
                                    round_idx=n, rk_carry=carry)
        n += 1
        risk.append(round(carry[1], 3))

    gate()                                              # untried: held
    entry["fix_efficacy"] = {"outcome": CURED}
    entry["fix_efficacy_attempted"] = True
    gate()                                              # tried, cures: the 1 credit
    entry.update(falsifier_code="new")                  # another writer's test replaces the old one
    R.clear_stale_resolution_stamps(entry)
    assert "fix_efficacy" not in entry
    if late:
        gate()                                          # the gate passes before the new trial
    entry["fix_efficacy"] = {"outcome": CURED}          # the new trial: the same answer
    entry["fix_efficacy_attempted"] = True
    gate()
    gate()
    return risk


late, at_once = play(True), play(False)
print("trial of the new test a pass late:", late)
print("trial of the new test at once    :", at_once)
credits = lambda r: len(set(r)) - 1                     # noqa: E731
print(f"credits for 1 unchanged repair: late {credits(late)}, at once {credits(at_once)}")
if late[-1] != at_once[-1]:
    print("FALSIFIED: the same repair with the same answer is credited "
          f"{credits(late)} times when its new trial comes a pass late, and "
          f"{credits(at_once)} time when it comes at once")
