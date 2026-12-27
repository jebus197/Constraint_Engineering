# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 763c6f12e7811e569ce9ccff92723ab7579711ff331ff206a657c438942866f4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The repair of the double credit, as an exact replacement (the Edit tool is not granted here).
Each old text must stand exactly once. Run once from the project folder."""
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[3]


def swap(rel, old, new):
    path = REPO / rel
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (rel, text.count(old), old[:70])
    path.write_text(text.replace(old, new), encoding="utf-8")
    print("changed", rel)


swap("bench/reference_runner_v3.py",
     '''                        f"(q={q}, R_old={R_old}, sk={sk_result.sk})"
                    )
                entry["sk_result"]["R_old"] = R_old
                entry["sk_result"]["R_new"] = R_new
''',
     '''                        f"(q={q}, R_old={R_old}, sk={sk_result.sk})"
                    )
                # 1 CREDIT FOR 1 ANSWER, ALSO ACROSS A NEW TEST (seat `fable`, joint round of
                # 2026-12-26). `sk_judged` holds the last judgement only. A new test clears the
                # trial, and where the gate passes once before the new trial is made (always
                # when routing brings the test, which runs after the round's trials), the held
                # judgement between the 2 made the same text with the same answer look new: the
                # risk of its class fell 2 times, 0.5, 0.367, 0.263, for 1 repair.
                if _judged in entry.get("sk_credited", ()):
                    R_new = R_old
                else:
                    entry.setdefault("sk_credited", []).append(_judged)
                entry["sk_result"]["R_old"] = R_old
                entry["sk_result"]["R_new"] = R_new
''')

swap("bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py",
     '''        assert judged == [1, 0, 1, 0, 0, 1]
        assert risk == [0.5, 0.5, 0.367, 0.367, 0.367, 0.367]
        assert entry["sk_result"]["tristate"] == "REJECTED"
''',
     '''        assert judged == [1, 0, 1, 0, 0, 1]
        assert risk == [0.5, 0.5, 0.367, 0.367, 0.367, 0.367]
        assert entry["sk_result"]["tristate"] == "REJECTED"

    @pytest.mark.parametrize("late", [True, False])
    def test_a_new_test_does_not_bring_the_same_repair_a_2nd_credit(self, late):
        """Seat `fable`, joint round of 2026-12-26. A new test clears the trial of the repair
        (`clear_stale_resolution_stamps`). Routing brings such a test after the round's trials,
        so the gate passes once with no answer before the new trial is made, and that held
        judgement made the same text with the same answer look new: 0.5, 0.367, 0.263."""
        reg, carry = _mk_registry([1], trial=None), {}
        [entry] = reg.entries.values()
        entry.update(status="CONFIRMED", falsifier_code="old", falsifier_verdict="CONFIRMED")
        risk = []

        def gate():
            _evaluate_sk_for_findings(reg, TARGET_SRC, "toy_target.py", baseline=_BASELINE,
                                      round_idx=len(risk), rk_carry=carry)
            risk.append(round(carry[1], 3))

        gate()
        entry.update(fix_efficacy={"outcome": CURED}, fix_efficacy_attempted=True)
        gate()
        entry["falsifier_code"] = "new"
        clear_stale_resolution_stamps(entry)
        if late:
            gate()
            assert entry["sk_result"]["tristate"] == "NO_SCORE", "held until the new trial"
        entry.update(fix_efficacy={"outcome": CURED}, fix_efficacy_attempted=True)
        gate()
        assert risk[-1] == 0.367 and set(risk) == {0.5, 0.367}, risk
        assert entry["sk_result"]["tristate"] == "ADMISSIBLE"
        # And another answer of the new trial is still judged: the repair is refused.
        entry.update(fix_efficacy={"outcome": NOT_CURED})
        gate()
        assert entry["sk_result"]["tristate"] == "REJECTED" and risk[-1] == 0.367
''')
