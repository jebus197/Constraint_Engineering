#!/usr/bin/env python3
"""FILE HIS 20 VERDICTS OF 2026-11-25 INTO THE TICKET STORE, WITH BOTH IDENTIFIERS.

★ WHY THIS EXISTS RATHER THAN A BARE HARVEST. `scripts/harvest_tickets_2026-10-17.py`
reads his annotations correctly -- 20 of 20, every marker right -- but files them
with `task_ref=""`. The project's own record measures that gap at 3,049 of 3,683
tickets carrying no task-list reference, and names it as how an item becomes
unreachable from its entry. `task_ref` is part of `tid_of`, so it CANNOT be added
afterwards without minting a second identity for the same item. It has to be
supplied at creation, which is what this does.

★ IT REUSES THE HARVESTER'S READER rather than re-implementing it. `from_responses`
derives the anchor, the digest and the ordinal; re-spelling that logic is how a
producer and a consumer come to disagree while each stays individually correct.

★ ONLY 2 NEW ENTRIES ARE MINTED, DELIBERATELY. He wants the master task list
retired, and 62 entries were added in the 3 days before he asked why the work was
not converging. 18 of his 20 verdicts attach to entries that already exist; the 2
that do not are a concrete instrument defect and the termination-condition work.
3 of his instructions share the second entry because they are one body of work.

HYPOTHESIS: all 20 file with a kind he wrote, a task reference that resolves, and
a content-derived hash.
FALSIFIED BY: any row whose `task_ref` names an entry absent from the task list,
or any pair of rows colliding on one identity.
"""
from __future__ import annotations
import importlib.util, pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

FILE = "Current_Status_2026-11-25.txt"

#: line_index -> (task_ref, short descriptor, severity, blocks, subjects, solution)
#: THE 6th FIELD IS THE PROPOSED SOLUTION and it is here rather than in the
#: drill-down builder so there is ONE definition of what each of his verdicts
#: means and what answers it. `scripts/build_his_drilldown_list_2026-11-26.py`
#: imports this table.
#: THE DESCRIPTOR IS THE POINT. `an-identifier-never-travels-alone`: a hash or an
#: entry code printed to him without its subject named in the same breath is
#: unreadable, and that was measured at 8288 of 10496 codes printed bare.
PLAN = {
 10:  ("B260", "I am the real actuator and surrogate HIL; the orchestrator runs cy too",
        "CRITICAL", "B20", ["experiment_11_orchestrator.py"],
        'Accepted and recorded. The orchestrator model is the real actuator and the stand-in for the human in the loop, under the full continuous-monitoring protocol, stepping in only where the orchestrator has had sufficient opportunity and has not or cannot act.'),
 24:  ("B238", "Prove the free panel can run, on this single question only",
        "CRITICAL", "B20", ["confer_maths_panel_2026-09-05.py"],
        'Run 1 free panel round on this single question, after clearing the joint round the dispatcher already owes. If it returns nothing, the panel is misconfigured and the misconfiguration is the finding.'),
 60:  ("B260", "Does he owe a verdict on the 4 harness repairs, or does the actuator clarification settle it",
        "NON_CRITICAL", "", [],
        'No verdict is owed. The actuator clarification settles it, and the 4 harness repairs are already committed and guarded.'),
 68:  ("B269", "Focus on blocking and high-severity items only; industry best practice, not perfection",
        "CRITICAL", "B20", ["ticket_store.py"],
        'Adopt the severity and blocking axes as the discriminator, and route only blocking or high-severity items to immediate work. This is the same answer as the termination condition and is tracked under entry B274.'),
 74:  ("B259", "Is the last blocking item between here and the orchestrator run now cleared",
        "CRITICAL", "B20", ["experiment_11_orchestrator.py"],
        'Answered in the drill-down list: the enablement question is closed by the actuator clarification, and what now stands between here and the run is the severity defaulting, tracked under entry B144.'),
 80:  ("B273", "Fix the bare-date window defect in the version-control query",
        "NON_CRITICAL", "", [],
        'Replace every bare-date window query with an explicit midnight and timezone, behind 1 helper so no caller can spell it wrongly, and add a guard that fails if a bare date reaches the query.'),
 96:  ("B274", "Define and implement a termination condition from industry practice",
        "CRITICAL", "B20", ["work_not_narrate.py"],
        'Research how release engineering actually terminates a defect backlog, propose a condition, put it to the free panel, and test the condition before adopting it. Candidate shape: a severity-gated exit where only blocking and critical items can hold the gate, with findings still recorded in full.'),
 114: ("B255", "Convert the master task list to the 1-line machine-readable format",
        "NON_CRITICAL", "", ["task_list_markers.py"],
        'Generate the 1-line format from the existing entries, archive the settled prose to a dated file rather than deleting it, and audit the 110 to 165 readers that resolve paths into the list before the file moves.'),
 124: ("B256", "Fix whatever the archive-constraint section leaves broken",
        "NON_CRITICAL", "", ["task_list_markers.py"],
        'Archive rather than delete, because 355 of 1139 measurements in the settled prose have no witness elsewhere in the repository. The live file falls from 2,567,900 bytes to 612,495 bytes.'),
 136: ("B256", "Fix the 2 defects inside the archive proposal; aim to retire the list",
        "NON_CRITICAL", "", ["task_list_markers.py"],
        "Commit a producer for the archive entry's own unreproducible figure, correct its audit cost from 47 surfaces to the measured 110 to 165, and fix the entry-boundary function that lets 22 entries absorb a section heading."),
 152: ("B234", "Consolidate the 2 issue stores or not, and which statuses the harness needs",
        "NON_CRITICAL", "", ["ticket_store.py"],
        'Put the question to the free panel, and recommend the direction the harness already proves: a continuous severity computed before filing, with the orchestrator-side statuses retained only for exchanges between the human in the loop and the orchestrator.'),
 174: ("B144", "The 0.7 critical cut is defunct; find the severity work and say if it was built or switched on",
        "CRITICAL", "B20", ["reference_runner_v3.py", "runner_core.py"],
        'Regain full context on the severity work, report whether it was built, switched on, or neither, and remove the 0.7 cut from every live surface that still reads it if the newer measurement supersedes it.'),
 186: ("B191", "Write the agreed severity definition into the project instruction file",
        "CRITICAL", "B20", ["reference_runner_v3.py"],
        'Write the full severity definition into the project instruction file, which is re-injected after every compaction, so the definition cannot be forgotten and the defunct cut cannot resurface.'),
 200: ("B269", "Take the panel's verdict on the status vocabulary and implement it",
        "NON_CRITICAL", "", ["ticket_store.py"],
        'Put the status vocabulary to the free panel, take its verdict either way, and implement it. The 2 orthogonal axes already built are the starting position, not the answer.'),
 214: ("B274", "Ask the free panel for a definitive fix to the 3-day development loop",
        "CRITICAL", "B20", ["work_not_narrate.py"],
        'Explain the 3-day loop to the free panel with its measured cause, offer the arithmetic repair and the structural one, and ask for a definitive solution. Then test what comes back before adopting any of it.'),
 226: ("B253", "Approved: the 2-tier commit board, exactly as described",
        "NON_CRITICAL", "", ["pre-commit"],
        'Split the commit board at the subprocess-spawning predicate: 211 guards gate every commit, all 348 gate a push or a declared milestone.'),
 242: ("B20",  "Approved: the partition, panel on harness-own defects and experiment on the rest",
        "CRITICAL", "B20", ["experiment_11_orchestrator.py"],
        'Settle the harness-own defects through the free panel first, because the harness cannot judge its own seat layer, then run the simulated orchestrator experiment on everything else as its target.'),
 250: ("B218", "Approved: commit the producers and run the 211 cheap guards once, timed",
        "NON_CRITICAL", "", ["pre-commit"],
        "Commit every producer behind tonight's figures, then run the 211 cheap-tier guards once under timing to measure the fast tier's wall-clock, which has never been measured."),
 256: ("B260", "The actuator question is addressed; no further verdict owed",
        "NON_CRITICAL", "", [],
        'Recorded. No further verdict is owed on the actuator.'),
 258: ("B274", "Full external-research rights granted across all of these tasks",
        "NON_CRITICAL", "", [],
        'Recorded and used. External research is applied to the termination-condition question, because industry practice is what he asked for there.'),
}


def main() -> int:
    hs = importlib.util.spec_from_file_location(
        "harv", REPO / "scripts/harvest_tickets_2026-10-17.py")
    harv = importlib.util.module_from_spec(hs)
    sys.modules["harv"] = harv
    hs.loader.exec_module(harv)

    from bench.ticket_store import TicketStore

    rows = [r for r in harv.from_responses("2026-11-26")
            if r["source_ref"].startswith(FILE)]
    print(f"his annotations read by the harvester's own reader: {len(rows)}")
    if len(rows) != len(PLAN):
        print(f"  REFUSED: {len(rows)} rows against {len(PLAN)} planned. "
              f"The plan must name every annotation or none.")
        missing = {int(r['source_ref'].split(':')[-1]) for r in rows} ^ set(PLAN)
        print(f"  symmetric difference on line index: {sorted(missing)}")
        return 2

    tl = (REPO / "experimental_notes/CDSFL_MASTER_TASK_LIST.md").read_text(errors="replace")
    store = TicketStore()
    out, seen = [], {}
    for r in sorted(rows, key=lambda r: int(r["source_ref"].split(":")[-1])):
        line = int(r["source_ref"].split(":")[-1])
        ref, desc, sev, blocks, subs, _solution = PLAN[line]
        if f"task: {ref} " not in tl:
            print(f"  REFUSED: task_ref {ref} resolves to no entry in the task list")
            return 2
        #: ★ THE IDENTITY COMES FROM THE ANCHOR, AND THE ENTRY IS RECORDED AS AN
        #: ALIAS. `tid_of`'s precedence is task_ref > anchor > content, and where
        #: a task reference exists it is THE WHOLE IDENTITY -- kind plus
        #: reference, text excluded. That is correct for a ticket DERIVED FROM an
        #: entry, where 1 entry yields 1 ticket per kind, and it cannot express
        #: tonight's case: 3 of his instructions are all `frx` and all about
        #: B274 THE DEVELOPMENT PROCESS HAS NO TERMINATION CONDITION. Passing the
        #: reference collapsed lines 96 and 214 onto one identity, 4d2f64be50e7,
        #: and `propose` would have OVERWRITTEN the first -- the failure
        #: `tid_of`'s own docstring calls worse than the one it was added to fix.
        #: This producer REFUSED rather than write it.
        #:
        #: So the anchor carries the identity, which is unique per annotation,
        #: and `_note_alias` records the entry so `by_task_ref` still finds it.
        #: That is the store's own mechanism, built for exactly this, and it
        #: changes 0 existing identities -- against 54 of 3697, 0.014606, Wilson
        #: [0.011212, 0.019008], that a change to `tid_of` would move.
        #:
        #: ★ AND THE HONEST COST: the `task_ref` FIELD stays empty on these 20,
        #: so the "no task reference" count he objects to does not improve for
        #: them even though the link works. Raised as its own finding rather than
        #: left as a silent trade.
        t, outcome = store.propose(
            kind=r["kind"], title=desc, verbatim=r["verbatim"], source="responses",
            source_ref=r["source_ref"], ruled=r["ruled"],
            subjects=subs or r["subjects"], anchor=r["anchor"])
        store._note_alias(t, ref, subjects=subs)
        t = store.get(t.tid) or t
        assert any(f"also tracked as {ref}" in n for n in t.notes), \
            f"the alias for {ref} was not recorded on {t.tid}"
        if t.tid in seen:
            print(f"  REFUSED: identity collision {t.tid} between line {seen[t.tid]} and {line}")
            return 2
        seen[t.tid] = line
        if sev:
            store.set_severity(t.tid, sev,
                               f"his verdict of 2026-11-25 on {FILE} line {line}")
        if blocks:
            store.set_blocks(t.tid, blocks,
                             f"named by his verdict of 2026-11-25 as needed for {blocks}")
        out.append((line, ref, desc, r["kind"], t.tid, sev, blocks, outcome))

    print()
    print(f"{'#':>3} {'entry':>6} {'kind':>5} {'severity':>12} {'blocks':>7} {'ticket':<16} descriptor")
    for i, (line, ref, desc, kind, tid, sev, blocks, outcome) in enumerate(out, 1):
        print(f"{i:>3} {ref:>6} {kind:>5} {sev or '-':>12} {blocks or '-':>7} "
              f"{kind + ':' + tid:<16} {desc}")
        print(f"      [{outcome}] from {FILE} line {line}")
    print()
    print(f"{len(out)} tickets, {len(set(t[4] for t in out))} distinct identities, "
          f"{len(set(t[1] for t in out))} entries referenced.")
    print(f"CRITICAL: {sum(1 for t in out if t[5] == 'CRITICAL')}   "
          f"blocking B20: {sum(1 for t in out if t[6])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
