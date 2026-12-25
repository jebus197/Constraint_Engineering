# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 70599c7b0bfbb2cb20214a958ad0a236d9b69c4fa6584cfd4426c87a9138a311
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION F, seat `fable` (fork), 2026-12-24: the sentences of the 2 settings files that are not
true, each replaced by 1 that is. NO SETTING IS TOUCHED: only text inside notes whose name begins
with `_`. Each old sentence must be there exactly once, or nothing is written.

usage: python3 -B <this file>       from the project folder (a 2nd call changes nothing)
"""
import json
import pathlib

DATA = pathlib.Path.cwd() / "experimental_notes/data"
BOTH = [
    # _status: nothing of the reviewers' own proposals lies below experimental_notes/seat_evidence/
    ("made from the 2 reviewers' own, which are kept below experimental_notes/seat_evidence/.",
     "made from the 2 reviewers' own, which are kept below "
     "bench/logs/joint_the_repairs_since_the_last_review_2026-12-24/sandbox_harvest/, in a folder that is "
     "not in the repository."),
    # _status: the start script leaves bench/logs out, or no run could ever be carried on
    ("the start script refuses to start while any file is uncommitted.",
     "the start script refuses to start while any file outside bench/logs is uncommitted."),
    # _what_counts_as_success: a paused run has no sealed report
    ("The run ends or pauses by itself, its report holds every round and is sealed, and",
     "The run ends or pauses by itself, the report of a run that has ended holds every round and is "
     "sealed, and"),
    ("and a person carries it on by starting it again with the name of its folder. (3)",
     "and a person carries it on by starting it again with the name of its folder. Until it has been "
     "carried on to its end, a paused run has only a part report, <experiment_name>_hil_rNN.json, which "
     "is not sealed. (3)"),
    # _what_counts_as_success: the round in which no seat answered is not a round of the report
    ("as when the allowance is used up; it can be carried on like a paused run.",
     "as when the allowance is used up; the round in which that happened is not in the report, and the "
     "run can be carried on like a paused run."),
]
ONLY = {
    "memory": [
        # _why_this_target_first: 2156 lines as dispatched, and any repair of the reader moves it again
        ("It has 489 lines, bench/runner_core.py 2140.", "It has 489 lines, bench/runner_core.py more than 2100."),
    ],
    "runner_core": [
        # _check_on_a_repair: measured before 2 tests were added to 1 of the files the command names
        ("(260 passed, 2 skipped, 2.2 s of the 120 s it may take)",
         "(260 passed, 2 skipped, 2.2 s of the 120 s it may take; tests have been added to these files "
         "since, so the count is higher now)"),
    ],
}
for name, own in ONLY.items():
    path = DATA / f"b20_settings_proposal_{name}.json"
    text = path.read_text(encoding="utf-8")
    before = json.loads(text)
    if all(new in text for _old, new in BOTH + own):
        print(f"{path.name}: already corrected, nothing written")
        continue
    for old, new in BOTH + own:
        assert text.count(old) == 1, f"{path.name}: {text.count(old)} times, not once: {old!r}"
        text = text.replace(old, new)
    after = json.loads(text)
    settings = lambda d: [(k, v) for k, v in d.items() if not k.startswith("_")]      # noqa: E731
    assert settings(before) == settings(after) and list(before) == list(after), "a setting or a key moved"
    path.write_text(text, encoding="utf-8")
    changed = [k for k in before if before[k] != after[k]]
    print(f"{path.name}: {len(BOTH + own)} sentences replaced in the notes {changed}; "
          f"{len(settings(after))} settings, none moved")
