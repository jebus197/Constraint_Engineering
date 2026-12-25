#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
# He directed this work in 2 messages on 2026-12-01: "you can write the 28 into
# the existing orchestrator experiment and ensure that this is its verified
# target", and "The only things from the 28 that should be put to me is any B20
# blockers, as per your best practice gate". This script declares that target and
# verifies it. It has NO launch path; the launch stays reserved to his word.
"""THE BOUNDED-ORCHESTRATOR EXPERIMENT'S TARGET, DECLARED AND THEN VERIFIED.

★ WHY IT EXISTS. His instruction, 2026-12-01, verbatim across 2 messages:
*"we already agreed that the 28 should be the subject of B20, the orchestrator
experiment"*, *"you can write the 28 into the existing orchestrator experiment
and ensure that this is its verified target"*, and *"The only things from the 28
that should be put to me is any B20 blockers, as per your best practice gate"*.

Measured before anything was written: the experiment had NO declared target. The
only file mentioning a target for it,
`experimental_notes/data/dry_run_arm_prereg_2026-11-22.json`, carries the key
`_this_is_NOT_the_orchestrator_experiment` and is a recording-only dry-run arm.

★ THE TARGET IS DERIVED, NEVER TYPED, and that is the whole point of the
`--verify` half. `bench/on_path.partition('B20')` is HIS OWN APPROVED PARTITION
(`stm:fc4fda08c1fb`, "Verdict: Approved"), returning (panel_now, experiment_input)
exhaustively and disjointly over the live open entries. A typed list would go
stale the moment an entry opened or closed, and a stale target read as a live one
is `a dated note is not the record`.

★ WHAT THE PARTITION ANSWERED, 2026-12-01, over 99 live open entries: 10 B20
blockers and 89 experiment inputs, overlap 0, union 99. Intersected with the 28
entries the whose-move classifier reports as awaiting him: **0 of the 28 are B20
blockers and all 28 are experiment input**, with 0 of them untriaged and 0
unreachable, so the predicate decided every one. Under his rule nothing from the
28 reaches him.

★ WHAT THIS SCRIPT DELIBERATELY DOES NOT DO: it does not stamp `ruled:` on any
marker to make those entries drop off his per-turn count.
`scripts/task_list_markers.py:112` records why -- measured 2026-11-09,
backfilling `ruled:` into 5 markers "removed all 5 from the decision list while
each still asked him something". Routing an entry to the experiment does not
ANSWER its question; it delegates answering it. Claiming otherwise in a field
named `ruled` would be a false record.

★ IT ALSO DOES NOT LAUNCH ANYTHING. The launch reservation is his and is held
mechanically by `hooks/material_impact_gate.py`, which has refused a launch 3
times. This script has no launch path and `--verify` is read-only.

HYPOTHESIS: a declared target that is re-derived and compared cannot silently go
stale.
FALSIFIED BY: a change to the live open-entry set that `--verify` does not report
as drift. The P-pass drives exactly that case.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _p in (REPO, REPO / "bench", REPO / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

PREREG = REPO / "experimental_notes" / "data" / "b20_target_prereg_2026-12-01.json"
LIST = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
LAUNCHER = "bench/tools/run_simulated_experiment.py"


def _descriptor(text: str, width: int = 90) -> str:
    """An identifier never travels alone: every code carries its own words."""
    return re.sub(r"\*\*|`", "", text or "").strip()[:width]


def derive(task_list: pathlib.Path | None = None) -> dict:
    """The live partition, as data. Nothing here is typed by hand."""
    import on_path
    from task_list_markers import parse_entries

    path = task_list or LIST
    entries = {e.ident: e for e in parse_entries(path)}
    panel_now, experiment_input = on_path.partition("B20", task_list=path)
    survey = on_path.survey("B20", task_list=path)

    #: The 2 halves must stay exhaustive and disjoint, asserted rather than
    #: trusted, because every claim below rests on it.
    assert not (set(panel_now) & set(experiment_input)), "partition halves overlap"

    return {
        "blockers": [
            {"entry": i, "descriptor": _descriptor(entries[i].text if i in entries else "")}
            for i in panel_now
        ],
        "target": [
            {"entry": i, "descriptor": _descriptor(entries[i].text if i in entries else "")}
            for i in experiment_input
        ],
        "untriaged": list(survey.untriaged),
        "unreachable": list(survey.unreachable),
        "open_entries": survey.open_entries,
    }


def declare(task_list: pathlib.Path | None = None, out: pathlib.Path | None = None) -> dict:
    d = derive(task_list)
    doc = {
        "_what_this_is": (
            "The DECLARED TARGET of the bounded-orchestrator experiment (entry B20). "
            "Written on his instruction of 2026-12-01. Derived from "
            "bench/on_path.partition('B20'), never typed."
        ),
        "_his_instruction": (
            "we already agreed that the 28 should be the subject of B20, the orchestrator "
            "experiment ... you can write the 28 into the existing orchestrator experiment "
            "and ensure that this is its verified target ... The only things from the 28 "
            "that should be put to me is any B20 blockers, as per your best practice gate"
        ),
        "_launcher": LAUNCHER,
        "_launch_requires_his_explicit_word": True,
        "_launch_reservation_held_by": "hooks/material_impact_gate.py (rule b20_launch)",
        "_producer": "scripts/the_b20_target_is_declared_and_verified_2026-12-01.py",
        "_verify_with": (
            "python3 scripts/the_b20_target_is_declared_and_verified_2026-12-01.py --verify"
        ),
        "_target_is_derived_not_typed": (
            "bench/on_path.partition('B20') -> (panel_now, experiment_input); the second "
            "half is the target. Re-derived and compared by --verify, which exits 2 on drift."
        ),
        "_what_is_NOT_claimed": (
            "That routing an entry here ANSWERS its question. It delegates answering it. No "
            "marker is stamped `ruled:` by this script, because "
            "scripts/task_list_markers.py:112 records that backfilling `ruled:` into 5 "
            "markers on 2026-11-09 removed all 5 from the decision list while each still "
            "asked him something."
        ),
        "blocker_count": len(d["blockers"]),
        "target_count": len(d["target"]),
        "open_entries_at_declaration": d["open_entries"],
        "blockers_these_are_his": d["blockers"],
        "target_the_experiment_works_these": d["target"],
        "untriaged_at_declaration": d["untriaged"],
        "unreachable_at_declaration": d["unreachable"],
    }
    dest = out or PREREG
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    return doc


def verify(task_list: pathlib.Path | None = None,
           prereg: pathlib.Path | None = None) -> tuple[int, list[str]]:
    """Compare the DECLARED target against a fresh derivation. 0 = agree, 2 = drift."""
    src = prereg or PREREG
    if not src.is_file():
        return 2, [f"no declared target at {src}"]
    doc = json.loads(src.read_text())
    live = derive(task_list)
    problems: list[str] = []

    declared_t = [r["entry"] for r in doc.get("target_the_experiment_works_these", [])]
    declared_b = [r["entry"] for r in doc.get("blockers_these_are_his", [])]
    live_t = [r["entry"] for r in live["target"]]
    live_b = [r["entry"] for r in live["blockers"]]

    for label, dec, liv in (("target", declared_t, live_t), ("blockers", declared_b, live_b)):
        added, gone = sorted(set(liv) - set(dec)), sorted(set(dec) - set(liv))
        if added:
            problems.append(f"{label}: {len(added)} entr(ies) now live but NOT declared: {added}")
        if gone:
            problems.append(f"{label}: {len(gone)} declared entr(ies) no longer live: {gone}")

    #: A count that disagrees with its own set is the defect `pin a set, not a
    #: count` names, so both are checked and the set is authoritative.
    if doc.get("target_count") != len(declared_t):
        problems.append(
            f"declared target_count {doc.get('target_count')} != declared set size {len(declared_t)}")
    if doc.get("blocker_count") != len(declared_b):
        problems.append(
            f"declared blocker_count {doc.get('blocker_count')} != declared set size {len(declared_b)}")

    #: Every identifier must carry a descriptor -- his instruction that an entry
    #: code never travels alone applies to a file he may read.
    bare = [r["entry"] for r in doc.get("target_the_experiment_works_these", [])
            + doc.get("blockers_these_are_his", []) if not (r.get("descriptor") or "").strip()]
    if bare:
        problems.append(f"{len(bare)} declared entr(ies) carry no descriptor: {bare[:5]}")

    #: ★ 7a, 2026-12-10: THE QUARANTINE CONTROL, ADDED ON THE FREE PANEL'S OWN
    #: ORDERING. Both seats of round `batch_the_gate_is_the_blocker_2026-12-10`
    #: put it first, before any further quarantine, and measured on that day
    #: there were 0 references to the lane in any start-side check -- so a
    #: quarantined guard's fault could reach a milestone result undetected.
    #: It ADDS a problem and removes none, which is the seats' own test of
    #: admissibility: "This adds a condition; it weakens nothing."
    #: ★ IT ASKS THE RULE THE STARTS ASK, 2026-12-23. It called
    #: `launch_precondition` alone, which knows only the full-suite route, so once the
    #: founder approved the board-and-lane route this would have reported a problem the
    #: launch itself no longer has.
    try:
        import importlib.util as _ilu
        _sr = pathlib.Path(__file__).resolve().parent / "suite_record.py"
        _sp = _ilu.spec_from_file_location("_sr_for_target", _sr)
        _m = _ilu.module_from_spec(_sp)
        _sp.loader.exec_module(_m)
        _why = _m.validity_refusal()
        if _why is not None:
            problems.append(f"quarantine control: {_why}")
    except Exception as exc:                                       # noqa: BLE001
        #: FAIL CLOSED. An unreadable control is not a satisfied one.
        problems.append(f"quarantine control could not be evaluated: "
                        f"{type(exc).__name__}: {exc}")

    return (2 if problems else 0), problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--declare", action="store_true",
                    help="write the declared target from a fresh derivation")
    ap.add_argument("--verify", action="store_true",
                    help="compare the declared target against a fresh derivation; exit 2 on drift")
    a = ap.parse_args()
    if not (a.declare or a.verify):
        ap.error("give --declare or --verify")

    if a.declare:
        doc = declare()
        print(f"DECLARED -> {PREREG.relative_to(REPO)}")
        print(f"  blockers (his)        : {doc['blocker_count']}")
        print(f"  target (experiment's) : {doc['target_count']}")
        print(f"  open entries          : {doc['open_entries_at_declaration']}")
        print(f"  launch requires his explicit word: {doc['_launch_requires_his_explicit_word']}")

    if a.verify:
        code, problems = verify()
        if code == 0:
            doc = json.loads(PREREG.read_text())
            print(f"VERIFIED: the declared target matches a fresh derivation "
                  f"({doc['target_count']} target, {doc['blocker_count']} blockers)")
        else:
            print("DRIFT -- the declared target no longer matches the live partition:")
            for p in problems:
                print(f"  {p}")
            print("\n  re-declare with --declare once the change is intended")
        return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
