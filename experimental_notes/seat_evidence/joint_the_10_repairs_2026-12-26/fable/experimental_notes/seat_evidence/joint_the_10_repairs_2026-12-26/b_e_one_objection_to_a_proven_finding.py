# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 20a9badaf9c942f2fcaccea4e480473026a507f7965825af901934b34209541f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(d) and B(e): what 1 CHALLENGE costs a finding that its own test has proven, round by round.

Plays the 3 steps of a round that move a status (`_update_finding_statuses`,
`auto_resolve_contested`, `escalate_stale_contested`) on a register of 1 finding, severity 0.9 or
0.5, CONFIRMED by its own test, with 1 CHALLENGE of 1 model in round 2 and no word after it.
Prints the status, the count of open criticals that the state gate reads, the blocking ids, and
whether the finding is on the list for a person. No model is asked, nothing is tried
(no repair on the entry). Needs CDSFL_SHADOW_LOG_DIR.
"""
import contextlib
import io
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import reference_runner_v3 as R  # noqa: E402

for severity in (0.9, 0.5):
    reg = R.FindingRegistry()
    cid = reg.register(R.Finding(
        finding_id="S_F001", model_id="S", round_idx=0, flaw_class=1, severity=severity,
        abstraction_index=0.5, description="a is wrong and its own test shows it"), "S")
    e = reg.entries[cid]
    e.update(falsifier_code="assert f() == 2", falsifier_verdict="CONFIRMED", verified=True)
    reg.resolve(cid, "CONFIRMED", 1, adjudicator="tool")
    print(f"severity {severity}: round 1 {e['status']}")
    reg.add_verdict(cid, "Gemini", "CHALLENGE", 2, evidence="C0001: CHALLENGE (a line read as one)")
    for rnd in range(2, 10):
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            R._update_finding_statuses(reg, rnd)
            reg.auto_resolve_contested(rnd)
            reg.escalate_stale_contested(rnd, max_contested_rounds=5)
        listed = [r["finding"] for r in R.findings_for_a_person(reg)]
        print(f"  round {rnd}: {e['status']:11} open criticals {reg.open_crit_high_count()} "
              f"blocking {reg.blocking_entry_ids(rnd)} for a person {listed} "
              f"test {e.get('falsifier_verdict')}")
    print(f"  ends {e['status']}, adjudicator {e.get('status_adjudicator')}, "
          f"reason {e.get('hil_reason')!r}")
    print(f"  counted as new by the settled series: "
          f"{e['status'] not in R._NON_NOVEL_TERMINAL_STATUSES}")
