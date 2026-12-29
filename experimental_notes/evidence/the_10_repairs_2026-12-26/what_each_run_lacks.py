"""What the register of each archived run lacks of its reviewers' answers, or holds wrongly, because the reader of the answers lost or changed it.

Every stored answer is read by the published programs (commit 13831b8f) and by the present ones; what differs is counted for each run folder. A
finding is matched by its words, and where these differ by its name.
Printed is what the entry `changed-or-lost-by-the-reader-of-the-answers` of bench/directives/universal/archived_run_confounds.json holds: each run with
the counts that are not 0; the folders that hold such a run a 2nd time; and the runs with findings whose answers cannot be read again. The answers
themselves are whole: whoever needs a figure from such a run reads them again.
Run from the project folder; 4 processes, about 2 minutes. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import pathlib
import sys

import forms_not_read
import verdicts_not_read as verdicts
import what_the_reader_lost as reader
from registers import answers, other_names, registers
from repairs_read_again import does_it

KINDS = {
    "findings_never_read": "written as JSON, under a name that the reader did not take, or in a heading, in brackets or on 1 line without the field FINDING_ID; the answer gave no entry, or an empty one",
    "findings_still_not_read": "declared without the field FINDING_ID, and the present reader loses them too: none since 2026-12-28",
    "entries_that_are_no_finding": "empty ones, 2nd entries of a finding, quotations of older entries, code, declarations of having finished",
    "words_cut_off_or_changed": "cut off where their own text or code names a finding, run on into the next one, or without 2 stars, so that z**2 stands as z2",
    "repairs_lost_or_changed": "not stored, or only the 1st piece, or its code changed, or in a form that the steps which apply a repair do not read",
    "tests_never_read": "of findings that were read",
    "classes_drawn_by_chance": "the class of fault, by which the remaining risk is kept",
    "severities_passed_over": "0.5 or 0.7 was filed instead",
    "verdicts_never_read": "judgements on the findings of others",
}


def lacks(path):
    """1 answer: its run, and how often each kind occurs in it."""
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat, n = d.get("response") or "", d.get("model_label") or d.get("model") or "X", collections.Counter()
    if not isinstance(reply, str) or not reply:
        return "", n
    reader.ASKED.clear()
    old, new = reader.quiet(reader.BEFORE, seat, reply), reader.quiet(reader.NOW, seat, reply)
    n["findings_still_not_read"] = len(forms_not_read.still(reply, new))
    if reader.ASKED:                        # read again with another chance: what differs was drawn
        chance, reader.BEFORE.hash = reader.BEFORE.hash, lambda key: 1
        again = reader.quiet(reader.BEFORE, seat, reply)
        reader.BEFORE.hash = chance
        n["classes_drawn_by_chance"] = sum(f.flaw_class != g.flaw_class for f, g in zip(old, again))
    old, new, pairs = [f for f in old if not f.finding_id.endswith("UNSTRUCTURED")], [f for f in new if reader.words(f)], []
    for same in (reader.words, lambda f: f.finding_id):
        for f in new[:]:
            if (g := next((g for g in old if same(g) == same(f)), None)) is not None:
                pairs.append((f, g))
                new.remove(f)
                old.remove(g)
    n["entries_that_are_no_finding"], n["findings_never_read"] = len(old), len(new)
    for f, g in pairs:
        if not reader.words(g):
            n["findings_never_read"] += 1
            continue
        n["words_cut_off_or_changed"] += reader.words(f) != reader.words(g) or f.description.count("**") > g.description.count("**")
        fix, was = f.proposed_fix or "", g.proposed_fix or ""
        blocks = verdicts.NOW.reference_runner_v3.parse_search_replace_blocks(fix)
        n["repairs_lost_or_changed"] += not does_it(blocks, was) if blocks else bool(fix.strip()) and fix.split() != was.split()
        n["tests_never_read"] += bool(f.falsifier_code) and not g.falsifier_code
        n["severities_passed_over"] += f.severity != g.severity
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        was, now = ({(w, c) for w, c, _ in m.reference_runner_v3._parse_verdicts(reply, "X", 0)} for m in (verdicts.BEFORE, verdicts.NOW))
    n["verdicts_never_read"] = len(now - was)
    return pathlib.Path(path).parent.name, n


if __name__ == "__main__":
    verdicts.BEFORE, verdicts.NOW = verdicts.program(True), verdicts.program(False)
    runs, everywhere = collections.defaultdict(collections.Counter), collections.Counter()
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for run, n in pool.imap_unordered(lacks, answers(), chunksize=24):
            runs[run] += n                  # drops what is 0
            everywhere += n
    rows = {run: {k: n[k] for k in KINDS if n[k]} for run, n in sorted(runs.items()) if n}
    cannot = {}
    for f, _, entries in registers():
        if f.parent.name not in runs:
            rounds = [json.loads(r.read_text(errors="replace")) for r in sorted(f.parent.glob("round_*.json"))]
            cannot[f.parent.name] = (
                f"{len(entries)} findings; its {sum(len(r['model_responses']) for r in rounds)} answers stand only in its {len(rounds)} round files, "
                f"{sum(bool(r.get('model_responses_truncated')) for r in rounds)} of them cut short")
    print(json.dumps({"kinds": KINDS, "in_all": {k: everywhere[k] for k in KINDS}, "runs": rows,
                      "the_same_run_under_another_name": {name: twin for name, twin in other_names().items() if twin in rows},
                      "runs_that_could_not_be_read_again": cannot}, indent=2))
    print(f"{len(rows)} of {len(runs)} run folders", file=sys.stderr)
