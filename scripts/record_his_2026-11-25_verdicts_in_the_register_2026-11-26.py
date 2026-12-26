#!/usr/bin/env python3
"""Record a verdict row for every annotation of his in the window that lacks one.

★ WHY THIS EXISTS. `bench/tests/test_every_annotation_verdict_names_its_evidence_
2026-10-17.py::test_coverage_is_a_set_intersection_and_not_a_count_ratio` requires
that EVERY annotation of his dated inside the window carries a row in
`experimental_notes/data/annotation_verdicts_2026-10-17.json`. On 2026-11-26 it
reported 24 with no row: the 20 verdicts of his 2026-11-25 reply and the 4
decisions of his 2026-11-26 Morning Report answers.

All 24 were acted on -- they were filed as tickets and the work was done -- but
the ticket store and this register are SEPARATE SURFACES, and filling 1 does not
fill the other. That is `feedback_closing_an_entry_means_closing_its_ticket`
applied to a third surface.

THE ROWS ARE DERIVED, NOT TYPED, which is the point of a producer. For each
annotation:
  * `text` is the reader's LIVE text, byte-exact. His rule is that a quotation of
    him must be exact, and the reader recovers text that earlier versions dropped,
    so a typed quote would be a truncated one.
  * `verdict` follows a stated rule rather than a judgement call, so it can be
    re-derived and disagreed with:
      - his text contains "Verdict:"            -> RULING  (he decided)
      - otherwise the ticket for it is settled  -> ACTED_ON
      - otherwise                               -> TRACKED (recorded, still carried)
  * `evidence` names the ticket identity and status and the task entry, so any
    row can be checked by looking the ticket up.
  * `why` names the entry code WITH its descriptor, per
    `an-identifier-never-travels-alone`.

IT REFUSES rather than guessing: an annotation it cannot match to a planned
verdict or to a known decision is reported and left without a row, because
inventing a verdict against his words is the failure this register exists to
prevent.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "scripts"))

RECORD = REPO / "experimental_notes" / "data" / "annotation_verdicts_2026-10-17.json"
AUDITED = "2026-11-26"

#: His 4 Morning Report decisions of 2026-11-26, keyed by line index. Each is a
#: RULING: he answered a question the report put to him.
DECISIONS = {
    150: ("B260", "the asterisk attribution convention: he can see the markings "
                  "and they work",
          "kept and enforced by scripts/note_vagueness_lint.py Rule 35; guard "
          "bench/tests/test_the_attribution_convention_binds_2026-11-26.py, "
          "15 tests, 7 of 7 mutations red"),
    154: ("B274", "build the depth limit and the parentage field now",
          "built and wired; --set-parent writes the chain and refuses a "
          "self-parent, an unknown parent and a cycle; guard "
          "bench/tests/test_the_depth_limit_terminates_the_work_2026-11-26.py, "
          "19 tests, 14 of 14 mutations red"),
    158: ("B144", "replace the frozen cut now, and never the defunct 0.7 again",
          "the cut resolves from the run's own domain and is recorded in the run "
          "artefact; enforcement is opt-in and OFF because a domain cut cannot be "
          "compared against a bare float; guard "
          "bench/tests/test_the_cut_is_the_domains_not_a_constant_2026-11-26.py, "
          "33 tests, 10 of 10 reversions red"),
    162: ("B256", "shrink the task list once the readers are audited, and do not "
                  "wait for him",
          "the audit is done -- 174 readers, 144 touching the prose body, Wilson "
          "[0.764544, 0.876476] -- and the shrink is sequenced as its own batch "
          "because it needs all 144 executed before and after; producer "
          "scripts/audit_the_task_list_readers_2026-11-26.py"),
}


def _load(path: pathlib.Path, name: str, argv=None):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    saved = sys.argv[:]
    sys.argv = argv or [str(path)]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(mod)
    except SystemExit:
        pass
    finally:
        sys.argv = saved
    return mod


def _verdict(text: str, settled: bool) -> str:
    if "Verdict:" in text:
        return "RULING"
    return "ACTED_ON" if settled else "TRACKED"


def main() -> int:
    from bench.ticket_store import TicketStore

    audit = _load(REPO / "scripts" / "audit_his_annotations_2026-10-17.py", "_aud")
    plan = _load(REPO / "scripts" / "file_his_2026-11-25_verdicts_2026-11-26.py", "_plan")
    reader = audit._reader()
    store = TicketStore()
    terminal = {"CLOSED", "MERGED", "WITHDRAWN", "DEPRECATED", "REJECTED", "INVALID"}

    rec = json.loads(RECORD.read_text(encoding="utf-8"))
    have = {r["anchor"] for r in rec["rows"]}
    window = [a for a in reader.annotations()
              if str(a.get("date", "")) >= audit.WINDOW_FROM]
    missing = [a for a in window
               if f"{a['file']}#{a.get('line_index')}" not in have]
    if not missing:
        print("every annotation in the window already carries a row; nothing to do")
        return 0
    print(f"annotations in the window {len(window)}, rows {len(have)}, "
          f"missing {len(missing)}")

    added, refused = [], []
    for a in missing:
        anchor = f"{a['file']}#{a['line_index']}"
        li = a["line_index"]
        if a["file"].startswith("Current_Status_2026-11-25") and li in plan.PLAN:
            ref, desc, _sev, _blocks, _subs, solution = plan.PLAN[li]
        elif a["file"].startswith("Morning_Report_2026-11-26") and li in DECISIONS:
            ref, desc, solution = DECISIONS[li]
        else:
            refused.append((anchor, "no planned verdict and no known decision"))
            continue

        tickets = [t for t in store.by_task_ref(ref)]
        settled = any(t.status in terminal for t in tickets)
        ids = ", ".join(f"{t.kind}:{t.tid[:12]} {t.status}" for t in tickets[:4]) \
            or "no ticket reachable from this entry"
        rec["rows"].append({
            "anchor": anchor,
            "audited": AUDITED,
            "evidence": f"task:{ref}; tickets {ids}; {solution}",
            "file": a["file"],
            "line_index": li,
            "text": a["text"],
            "verdict": _verdict(a["text"], settled),
            "why": f"{ref} {desc}",
        })
        added.append((anchor, rec["rows"][-1]["verdict"], ref))

    rec["rows"].sort(key=lambda r: (r["file"], r["line_index"]))
    RECORD.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n",
                      encoding="utf-8")
    print(f"\nrows added: {len(added)}")
    for anchor, v, ref in added:
        print(f"  {anchor:44s} {v:9s} {ref}")
    if refused:
        print(f"\nREFUSED {len(refused)} rather than inventing a verdict:")
        for anchor, why in refused:
            print(f"  {anchor:44s} {why}")
    return 1 if refused else 0


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, first inside `__main__` so the flag is
    # answered before any work. The `sys.path` insert built from `__file__`
    # precedes the import in the same `try`, which is what makes the call
    # reachable under `python3 -m`.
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
    sys.exit(main())
