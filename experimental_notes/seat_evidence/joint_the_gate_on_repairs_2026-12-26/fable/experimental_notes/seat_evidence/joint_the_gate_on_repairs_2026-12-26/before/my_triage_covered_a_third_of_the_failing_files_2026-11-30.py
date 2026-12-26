# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 894c090dff001eaf93978a3dde9af981517a870b6fe2cc7296c8b07ecf503300
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""How much of the LAST FULL-SUITE failure set is the 22 I already know?

★ WHY THIS NUMBER DECIDES THE PLAN. The 22 failures were measured over a
623-test SUBSET, not the 18,419-test full suite. If the full suite's failures
are a near-superset of the 22, fixing the 22 plus one full run gets a green
record. If they are largely disjoint, a second full run is near-certain and the
schedule must carry it.

★ TWO ROUTES, per the 21 Apr 2026 rule. Set arithmetic by hand and by NumPy;
the proportion's interval by statsmodels and by scipy's exact beta quantiles.
"""
from __future__ import annotations
import json
import pathlib
import subprocess
import numpy as np
from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as _beta

#: DERIVED from `__file__`, never typed: `scripts/<this file>` sits one level
#: under the repository, so the parent of the parent is whichever checkout this
#: copy belongs to. A typed literal here is entry B293's defect.
REPO = pathlib.Path(__file__).resolve().parent.parent

#: THE RECORD THIS WAS MEASURED ON, read from the commit that holds it: 23 November
#: 2026, 19 failing tests in 16 files. The file in the tree is always the LATEST
#: record. Since the suite turned green on 25 December 2026 it names no failing file,
#: and the share below was a division by 0.
RECORD = "40b00160:resources/suite_record.json"



def main() -> int:
    """The measurement, inside a function so importing this file does
    nothing. Returns 0: it reports a state of the world, not a verdict.
    """
    rec = json.loads(subprocess.run(["git", "show", RECORD], cwd=REPO, check=True,
                                    capture_output=True, text=True).stdout)
    old = set(rec["failed_tests"])

    #: the 22, lifted verbatim from the short test summary of the 2026-11-30 run
    NOW = """
    bench/tests/test_additive_standard_2026-09-07.py::test_the_baseline_is_honest
    bench/tests/test_additive_standard_2026-09-07.py::test_the_pinned_set_catches_a_swap_the_count_cannot
    bench/tests/test_d9_d11_configs_valid_2026-09-05.py::TestSeatContrastArm::test_the_arm_is_not_null_today
    bench/tests/test_every_versioned_hook_is_the_live_one_2026-10-03.py::test_the_committed_hook_really_fires_a_desktop_notification
    bench/tests/test_falsifier_C0036_C0054_conflict_topics_2026-09-10.py::TestTheBlindSpotIsMostOfTheCorpus::test_the_examples_topic_never_fires_at_all
    bench/tests/test_footline_is_read_from_the_footline_2026-09-17.py::TestNoRealNoteIsExempted::test_any_note_gaining_enforcement_is_reviewed
    bench/tests/test_fresh_clone_is_actually_run_2026-09-11.py::TestTheHelperIsNotUsedWhereArgparseAlreadyWorks::test_no_script_uses_both
    bench/tests/test_help_never_acts_2026-09-11.py::TestNoWriterIgnoresTheFlag::test_every_script_that_writes_answers_help
    bench/tests/test_help_never_acts_2026-09-11.py::TestImportingAScriptChangesNothing::test_no_tracked_script_writes_at_import
    bench/tests/test_help_writers_rate_2026-09-17.py::test_the_working_tree_has_no_offender_under_either_form
    bench/tests/test_his_ruling_reaches_the_report_2026-10-19.py::test_no_two_live_decisions_restate_the_same_measurement
    """.split()
    for d in ("24", "25", "26", "29", "30"):
        NOW.append("bench/tests/test_note_standard_v17_enforced_2026-08-26.py::TestTheRealNotes"
                   f"::test_v17_notes_obey_rules_27_and_28[Decisions_Awaiting_You_2026-11-{d}_GENERATED.md]")
    for d in ("24", "25", "26", "27", "29", "30"):
        NOW.append("bench/tests/test_note_standard_v17_enforced_2026-08-26.py::TestTheRealNotes"
                   f"::test_v17_notes_obey_rules_27_and_28[Morning_Report_2026-11-{d}_GENERATED.md]")
    now = set(NOW)
    assert len(now) == 22, f"expected 22 distinct node ids, got {len(now)}"

    def f(n): return n.split("::", 1)[0]
    old_f, now_f = {f(n) for n in old}, {f(n) for n in now}

    print(f"last full-suite record: commit {rec['commit']} at {rec['when']}")
    print(f"  exit {rec['exit_code']}, {rec['failed']} failed + {rec['errors']} error, "
          f"{rec['passed']} passed, {rec['seconds']:.0f} s")
    print(f"  node ids listed: {len(old)}   distinct files: {len(old_f)}")
    print(f"today's targeted run: {len(now)} failures across {len(now_f)} files")
    print()

    #: ROUTE 1 -- plain set arithmetic
    inter_f = old_f & now_f
    only_old_f = old_f - now_f
    only_now_f = now_f - old_f
    #: ROUTE 2 -- NumPy over indicator vectors, which must agree exactly
    univ = sorted(old_f | now_f)
    a = np.array([x in old_f for x in univ], dtype=bool)
    b = np.array([x in now_f for x in univ], dtype=bool)
    assert int(np.sum(a & b)) == len(inter_f), "the 2 routes disagree on the intersection"
    assert int(np.sum(a & ~b)) == len(only_old_f), "the 2 routes disagree on old-only"
    assert int(np.sum(~a & b)) == len(only_now_f), "the 2 routes disagree on new-only"
    print(f"ROUTE AGREEMENT: set arithmetic and NumPy indicators agree exactly "
          f"({len(inter_f)}, {len(only_old_f)}, {len(only_now_f)})")
    print()

    print(f"FILES IN BOTH ({len(inter_f)}):")
    for x in sorted(inter_f):
        print("   ", x)
    print(f"\nFILES FAILING IN THE FULL RECORD BUT NOT IN TODAY'S SUBSET "
          f"({len(only_old_f)}) -- these are the ones a full run will surface AGAIN:")
    for x in sorted(only_old_f):
        print("   ", x)
    print(f"\nFILES FAILING TODAY BUT NOT IN THAT RECORD ({len(only_now_f)}) -- "
          f"REGRESSIONS OR NEWLY-ADDED GUARDS since 2026-11-23:")
    for x in sorted(only_now_f):
        print("   ", x)
    print()

    #: the proportion that decides the plan: of the full record's failing FILES,
    #: how many are ones today's triage already covers?
    k, n = len(inter_f), len(old_f)
    lo_s, hi_s = proportion_confint(k, n, alpha=0.05, method="wilson")
    #: scipy route for Clopper-Pearson, independent of statsmodels
    lo_cp = 0.0 if k == 0 else float(_beta.ppf(0.025, k, n - k + 1))
    hi_cp = 1.0 if k == n else float(_beta.ppf(0.975, k + 1, n - k))
    lo_s2, hi_s2 = proportion_confint(k, n, alpha=0.05, method="beta")
    print("COVERAGE OF THE FULL RECORD'S FAILING FILES BY TODAY'S TRIAGE:")
    print(f"  {k} of {n} = {k/n:.6f}")
    print(f"  Wilson        [{lo_s:.6f}, {hi_s:.6f}]   (statsmodels)")
    print(f"  Clopper-Pearson [{lo_cp:.6f}, {hi_cp:.6f}] (scipy beta ppf)")
    print(f"  Clopper-Pearson [{lo_s2:.6f}, {hi_s2:.6f}] (statsmodels 'beta')")
    agree = abs(lo_cp - lo_s2) < 1e-12 and abs(hi_cp - hi_s2) < 1e-12
    print(f"  the 2 Clopper-Pearson routes agree to 1e-12: {agree}")
    print()
    print("★ WHAT THIS DOES NOT SAY. It compares 2 failure sets measured over "
          "DIFFERENT populations\n  (18,419 tests against 623), so a file absent "
          "from today's set may simply never have\n  been run today. It is a lower "
          "bound on what a full run will surface, never an upper one.")
    return 0


if __name__ == "__main__":
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    raise SystemExit(main())
