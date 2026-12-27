# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8d27a45cfbed538515a05446d5d61f3caf1fb7d581d47023dccf799813f15813
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, question F(b): 1 finding played through the changed functions in the order of a run.
Its own test proves it; its repair is judged untried (held), tried (CURES), judged (the 1 credit); then another writer's
test replaces the old one (`clear_stale_resolution_stamps`), the gate passes before the new trial, the new trial answers,
the gate passes again, the finding is CLOSED and `findings_for_a_person` is written. The new trial's answer is varied:
  A  CURES again                         B  DOES NOT CURE                 C  breaks after the baseline (no answer)
  D  DOES NOT CURE, then a 3rd test comes and its trial says CURES
What is printed per step: the risk of the class (rk_carry), the judgement kept on the entry (sk_result.tristate), and at
the end the rows for a person. `FALSIFIED` is printed where the record at the end contradicts the tools' last word:
a repair counted 2 times, a repair never judged, or a kept judgement that says the opposite of the last trial.
Needs CDSFL_SHADOW_LOG_DIR. Nothing is copied, no model is asked."""
import contextlib, importlib.util, io, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t_rk", REPO / "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py")
t = importlib.util.module_from_spec(spec)
with contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(t)
import bench.reference_runner_v3 as R  # noqa: E402

CURED, NOT_CURED, BROKE = t.CURED, t.NOT_CURED, "INDETERMINATE_PROBE_BROKEN_AFTER_BASELINE"


def play(label, answers):
    reg, carry = t._mk_registry([1], trial=None), {}
    [(cid, entry)] = reg.entries.items()
    entry.update(status="CONFIRMED", falsifier_code="the author's test", falsifier_verdict="CONFIRMED", severity=0.8)
    steps, n = [], 0

    def gate(what):
        nonlocal n
        with contextlib.redirect_stderr(io.StringIO()):
            stats = R._evaluate_sk_for_findings(reg, t.TARGET_SRC, "toy_target.py", baseline=t._BASELINE, round_idx=n, rk_carry=carry)
        n += 1
        steps.append((what, round(carry.get(1, 0.5), 3), (entry.get("sk_result") or {}).get("tristate"), stats["evaluated"]))

    def trial(outcome, detail):
        entry["fix_efficacy"] = {"outcome": outcome, "detail": detail}
        entry["fix_efficacy_attempted"] = True

    gate("gate, repair untried")
    trial(CURED, "the author's test falls silent on the repaired file")
    gate("gate after the trial says CURES")
    for i, answer in enumerate(answers, 2):
        entry.update(falsifier_code=f"test {i}, of another writer", falsifier_verdict="CONFIRMED")
        R.clear_stale_resolution_stamps(entry)          # as routing, the sweep and an in-round test do
        assert "fix_efficacy" not in entry
        gate(f"gate before the trial of test {i}")
        trial(answer, f"test {i}: {answer}")
        gate(f"gate after test {i} says {answer.replace('_ITS_OWN_FALSIFIER', '').replace('INDETERMINATE_', '')}")
    entry["status"] = "CLOSED"
    gate("gate after it is CLOSED")
    rows = R.findings_for_a_person(reg)
    risks = [s[1] for s in steps]
    credits = sum(1 for a, b in zip(risks, risks[1:]) if b < a)
    kept, last = (entry.get("sk_result") or {}).get("tristate"), entry["fix_efficacy"]["outcome"]
    print(f"--- {label}")
    for s in steps:
        print(f"     {s[0]:<58} risk {s[1]:<6} kept judgement {s[2]:<10} judged in this pass: {s[3]}")
    print(f"     at the end: status CLOSED, last trial {last}, kept judgement {kept}, credits {credits}, rows for a person: "
          f"{[(r['finding'], r['message'][:95]) for r in rows]}")
    if credits != 1:
        print(f"     FALSIFIED: 1 repair with 1 text lowered the risk {credits} times")
    if (kept == "REJECTED") == (last == CURED) and last in (CURED, NOT_CURED):
        print(f"     FALSIFIED: the kept judgement says {kept} and the last trial says {last}; `_rejection_lines` and the "
              f"evidence bundle read the kept judgement")
    if last != CURED and not rows:
        print("     FALSIFIED: no tool has seen the present test fall silent and no row tells a person")
    return steps, rows


play("A  the new test's trial says CURES again", [CURED])
play("B  the new test's trial says it does NOT cure", [NOT_CURED])
play("C  the new test's trial breaks after the baseline", [BROKE])
play("D  the 2nd test says NOT cured, a 3rd test's trial says CURES", [NOT_CURED, CURED])
