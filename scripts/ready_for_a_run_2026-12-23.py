#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his message of 2026-12-23, quoted below.
"""Put the project in order before its tests run.

WHY. On 2026-12-23 he asked for the tests that keep failing to be repaired "in
such a way that they will remain valid/useful, but would be unlikely to happen
again". `scripts/why_the_tests_keep_failing_2026-12-23.py` measures what those
failures were. Most were not faults in the code a test guards. 2 causes lead:

  1. a file that is made from other files had not been made again;
  2. a new file did not meet a written rule, such as answering `--help`.

Both came to light only when a run reached the test, which could be hours in.

WHAT THIS DOES ABOUT THEM.
  REBUILDS  runs the programs that already exist for cause 1, in the order they
            depend on each other. Nothing here decides anything: a program that
            refuses, or crashes, is named, and the exit code says so.
  RULES     runs the tests that hold every script, test and note to a written
            rule, all of them in 1 go, and prints everything they find. 2 of them
            try a script on the command line; those run for the scripts that
            differ from the last commit, since the others passed at theirs.

WHAT IT DOES NOT DO. It changes no test and skips none. Each still runs in its own
place in the board or the suite, and still goes red when this step was left out.
A real fault in the code is not something this can find or hide.

WHO CALLS IT. `scripts/chunked_suite_2026-11-30.py` before the full suite,
`scripts/chunked_board_2026-11-30.py` before a board started by hand, and
`hooks/pre-commit` with `--rules` when a commit adds or changes a file the rules
are about. It runs BEFORE the first chunk and never between 2 chunks.

    python3 scripts/ready_for_a_run_2026-12-23.py              # both parts
    python3 scripts/ready_for_a_run_2026-12-23.py --rebuild    # part 1 alone
    python3 scripts/ready_for_a_run_2026-12-23.py --rules      # part 2 alone

Exit 0 when everything is in order, 1 when something is not.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent

#: ★ (what it keeps current, the program that does it), IN THE ORDER THEY DEPEND ON
#: EACH OTHER. The copies on his Desktop come after everything that writes one of those
#: files, as in the commit check. All but 4 of them (the panel's records, the verdicts on
#: the reviewers' modules, the board's size and his burndown list) also run by themselves
#: at every commit.
REBUILDS = (
    ("the ledger of experiment runs",
     ("scripts/experiment_run_ledger.py", "--refresh")),
    ("the ledger of memory files",
     ("scripts/refresh_memory_ledger_2026-11-07.py",)),
    ("the versioned copies of the panel's records",
     ("scripts/mirror_panel_records_2026-09-11.py",)),
    ("the verdict on each module that a reviewer delivered and nobody took over",
     ("scripts/triage_the_unadopted_designs_2026-11-02.py", "--write")),
    ("the board's size as the task list states it",
     ("scripts/precommit_gate_cost_2026-09-10.py", "--write", "--repeats", "0")),
    ("his task list with 1 line for each entry",
     ("scripts/render_the_task_list_as_one_line_each_2026-11-26.py", "--write")),
    ("the line numbers the notes cite",
     ("scripts/citation_content_guard_2026-09-10.py", "--fix")),
    ("the line numbers the supervisor cites",
     ("scripts/repoint_the_actuator_citations_2026-11-09.py", "--apply-clean")),
    ("the decisions that wait for him",
     ("scripts/build_decisions_file_2026-11-07.py", "--write", "--if-changed")),
    #: It shows the state of each ticket, so closing one puts it out of date: on 2026-12-25,
    #: after 140 closings, its own test would have paused the full suite.
    ("his burndown list of verdicts",
     ("scripts/build_his_drilldown_list_2026-11-26.py",)),
    ("the spoken report",
     ("scripts/morning_report_build_2026-10-12.py", "--write", "--if-changed")),
    ("the copies on his Desktop",
     ("scripts/sync_desktop_mirrors.py",)),
    #: This one only READS them. iCloud can hold back the files of a Desktop folder until
    #: something opens them: on 2026-12-24 that took 180 s, all inside 1 test, and a test
    #: that takes 300 s is killed together with the rest of its chunk.
    ("the files outside the project that tests read, fetched if iCloud holds them",
     ("scripts/which_guards_read_outside_the_repo_2026-11-24.py", "--paths-only")),
)

#: ★ THE TESTS THAT HOLD A NEW FILE TO A WRITTEN RULE, from the record of what has
#: failed. Named here, and only here, so that they can be asked before a run; what each
#: rule says stays in its own test. `what_does_a_new_script_owe_2026-11-07.py` found on
#: 7 November that a commit asked none of the 5 that had just refused its new scripts.
#: All of them together took 121 s on 2026-12-25, with 106 new or changed scripts to try.
#:
#: 2 OF THE RECORD ARE LEFT OUT, because the same is asked elsewhere in time:
#:   - every measuring script tried with `--help` takes 2 minutes, and the changed
#:     scripts are tried below;
#:   - every note read for spelled numbers takes over 1 minute, and the commit check
#:     reads the notes it is given.
_T = "bench/tests/test_"
RULES = tuple(_T + rule for rule in """
a_bare_date_is_not_a_window_bound_2026-11-26.py::test_no_live_file_hands_a_bare_date_to_a_git_date_flag
a_cited_path_must_exist_2026-10-30.py::test_the_task_list_has_no_unexplained_dead_citation
a_deliverable_pair_uses_the_right_check_2026-11-03.py::test_a_converted_pair_differs_only_by_heading_markers
a_disabled_refusal_needs_a_replacement_2026-12-07.py::TestEveryDisabledRefusalIsReplaced::test_an_unknown_flag_is_refused
a_response_is_not_a_ruling_2026-11-09.py::TestTheSevenOwedDefects::test_every_live_derivation_reads_as_english
a_ticket_identity_survives_a_reword_2026-10-17.py::test_every_non_canonical_record_is_a_redirect
a_ticket_identity_survives_a_reword_2026-10-17.py::test_no_reference_has_live_work_at_a_superseded_identity
a_ticket_identity_survives_a_reword_2026-10-17.py::test_the_closed_count_equals_the_task_lists_own
an_entry_code_never_travels_alone_in_chat_2026-11-10.py::test_the_roster_satisfies_rule_32_itself
an_interval_rests_on_two_routes_2026-11-03.py::TestEveryHelperIsExecutedNotJustRead::test_every_helper_agrees_with_every_other
an_interval_rests_on_two_routes_2026-11-03.py::TestEveryHelperIsExecutedNotJustRead::test_every_helper_reports_its_cross_check_magnitude
an_interval_rests_on_two_routes_2026-11-03.py::TestEveryHelperIsExecutedNotJustRead::test_the_intervals_are_ordered_and_bounded
an_interval_rests_on_two_routes_2026-11-03.py::TestTheWorkingTreeIsClean::test_no_producer_rests_a_quantity_on_one_route
an_unreached_producer_set_cannot_grow_2026-11-08.py::test_no_producer_is_unreached_outside_the_pin
cited_evidence_is_recoverable_2026-09-11.py::TestTheRatchet::test_the_unrecoverable_present_set_has_not_grown
cited_evidence_is_recoverable_2026-09-11.py::TestTheRatchet::test_the_unrecoverable_set_is_exactly_the_pinned_one
every_test_file_is_collected_2026-09-01.py::TestEveryTestFileIsReachable::test_no_test_file_sits_outside_the_collected_root
fresh_clone_is_actually_run_2026-09-11.py::TestTheHelperIsNotUsedWhereArgparseAlreadyWorks::test_no_script_uses_both
help_is_answered_2026-09-11.py::TestTheWiringIsReal::test_every_measurement_script_is_covered
help_never_acts_2026-09-11.py::TestNoWriterIgnoresTheFlag::test_every_script_that_writes_answers_help
help_writers_rate_2026-09-17.py::test_the_working_tree_has_no_offender_under_either_form
line_citations_resolve_2026-09-01.py::TestEveryCitationNamesSomethingReal::test_no_live_citation_names_a_missing_file
live_notes_are_reproducible_2026-09-10.py::TestEveryLiveNoteIsSufficient::test_none_carries_a_figure_without_a_source
memory_index_limits_match_the_loader_2026-09-01.py::TestBoldTitlesAreEntriesToo::test_the_live_index_has_no_over_long_entries
memory_index_limits_match_the_loader_2026-09-01.py::TestTheOneLineRuleRefuses::test_the_live_index_passes_the_rule
operational_scripts.py::TestNoScriptSwallowsAnErrorIntoSilence::test_no_bare_or_silently_swallowed_exception_handlers
operational_scripts.py::TestTruncatedListsStateTheirRemainder::test_no_script_prints_a_capped_listing_in_silence
operational_scripts.py::TestVerdictTuplesAreNeverTestedForTruth::test_no_script_discards_a_verdict_by_testing_the_tuple
overstated_entries_2026-09-11.py::TestTheFigureClassStaysClosed::test_no_named_entry_carries_a_figure_without_a_script
panel12_instrument_repairs_2026-09-11.py::TestTheChecksReadTheBlock::test_no_entry_carries_a_figure_without_a_producer
panel_conditions_are_met_2026-09-10.py::TestP5DisagreementIsPreserved::test_the_misses_are_the_ones_we_think_they_are
panel_rounds_have_a_full_record_2026-09-11.py::TestEveryPostRulingRoundHasARecord::test_none_is_missing
raising_an_entry_reaches_every_surface_2026-11-02.py::TestItChecksTheSurfacesItClaimsTo::test_it_returns_one_row_per_surface_THE_DOCSTRING_NAMES
raising_an_entry_reaches_every_surface_2026-11-02.py::TestItChecksTheSurfacesItClaimsTo::test_the_live_entry_reaches_every_surface
recovery_session_state_is_current_2026-09-11.py::TestASuiteFigureNamesItsProducer::test_the_block_carries_suite_figures_at_all
scripts_are_reached_2026-09-11.py::TestItRuns::test_check_mode_exits_zero_today
scripts_are_reached_2026-09-11.py::TestTheRatchet::test_the_unreached_set_has_not_grown
source_text_and_neighbour_audit_2026-09-11.py::TestTheCensusIsCurrent::test_the_class_has_not_grown_silently
stated_gate_count_matches_measurement_2026-09-07.py::test_the_repo_carries_no_count_interval_disagreement
task_list_figures_have_producers_2026-09-10.py::TestEveryFigureHasAProducer::test_entries_resting_on_the_evidence_field_alone_do_not_grow
task_list_figures_have_producers_2026-09-10.py::TestEveryFigureHasAProducer::test_no_entry_cites_a_figure_without_a_live_script
the_census_mark_is_derived_not_pinned_2026-11-27.py::test_the_resolved_mark_reaches_pytest_as_a_number
the_material_impact_gate_binds_2026-12-01.py::TestItsOwnProducersAreExecuted::test_the_gates_false_positive_class_measurement_runs
ticket_harvest_2026-10-17.py::test_no_single_subject_dominates_the_real_task_list
tonights_producers_are_reached_2026-11-10.py::test_every_2026_11_10_producer_is_accounted_for
tonights_producers_are_reached_2026-11-10.py::test_the_decision_can_actually_refuse
""".split())

#: The same, for the tests that take 1 script at a time.
RULES_FOR_1_SCRIPT = (
    _T + "operational_scripts.py::TestUsageTextAdvertisesOnlyImplementedFlags::test_help_builds_and_lists_every_advertised_flag",
    _T + "operational_scripts.py::TestUsageTextAdvertisesOnlyImplementedFlags::test_an_unknown_flag_is_rejected_loudly",
)

#: A rebuild that takes longer than this is stuck. The slowest collects every test
#: of the board, which takes about a minute.
LIMIT_S = 900


def contents() -> dict[str, str]:
    """Every versioned or new file that differs from the last commit, by content."""
    r = subprocess.run(["git", "status", "--porcelain", "-uall", "-z"], cwd=REPO,
                       capture_output=True, text=True)
    if r.returncode != 0:
        return {}
    out = {}
    for row in r.stdout.split("\0"):
        p = REPO / row[3:]
        if len(row) > 3 and p.is_file():
            out[row[3:]] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def rebuild(rows=REBUILDS) -> list[str]:
    """Run each program in turn. Returns what could not be put in order."""
    wrong = []
    before = contents()
    for what, (script, *args) in rows:
        if not (REPO / script).is_file():
            wrong.append(f"{what}: {script} does not exist")
            print(f"  NOT IN ORDER  {wrong[-1]}", flush=True)
            continue
        try:
            r = subprocess.run([sys.executable, str(REPO / script), *args], cwd=REPO,
                               capture_output=True, text=True, timeout=LIMIT_S)
            code, said = r.returncode, (r.stdout + r.stderr).strip().splitlines()
        except subprocess.TimeoutExpired:
            code, said = f"no answer in {LIMIT_S} s", []
        after = contents()
        wrote = sorted(p for p in after if after[p] != before.get(p))
        before = after
        if code != 0 or any(line.lstrip().startswith("REFUSED") for line in said):
            wrong.append(f"{what}: {script} " + (
                f"ended with {code}" if code != 0 else "refused"))
            print(f"  NOT IN ORDER  {wrong[-1]}", flush=True)
            for line in said[-6:]:
                print(f"                {line}", flush=True)
        else:
            print(f"  {'rebuilt     ' if wrote else 'in order    '}  {what}"
                  + (f": {', '.join(wrote[:4])}"
                     + (f" and {len(wrote) - 4} more" if len(wrote) > 4 else "")
                     if wrote else ""), flush=True)
    return wrong


def rules(tests=RULES, for_1_script=RULES_FOR_1_SCRIPT) -> list[str]:
    """Run the tests that hold a file to the written rules, all of them."""
    mine = sorted(pathlib.Path(f).name for f in contents()
                  if f.startswith("scripts/") and f.endswith(".py")
                  and f.count("/") == 1 and not f.endswith("/generate_topology.py"))
    asked = [*tests, *(f"{t}[{name}]" for t in for_1_script for name in mine)]
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "--tb=short", *asked], cwd=REPO, capture_output=True, text=True)
    if r.returncode == 0:
        print(f"  in order      {len(tests)} written rule(s), and {len(mine)} new or "
              f"changed script(s) tried on the command line", flush=True)
        return []
    print(r.stdout[-12000:], flush=True)
    print(r.stderr[-2000:], file=sys.stderr, flush=True)
    return [f"the written rules for new files: the tests above ended with {r.returncode}"]


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rebuild", action="store_true",
                    help="only make the files again that are made from other files")
    ap.add_argument("--rules", action="store_true",
                    help="only ask whether new files meet the written rules")
    a = ap.parse_args(argv)
    both = a.rebuild == a.rules
    wrong = rebuild() if a.rebuild or both else []
    wrong += rules() if a.rules or both else []
    if wrong:
        print(f"\nNOT READY: {len(wrong)} thing(s) to put right first.")
        for w in wrong:
            print(f"  - {w}")
        return 1
    print("  READY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
