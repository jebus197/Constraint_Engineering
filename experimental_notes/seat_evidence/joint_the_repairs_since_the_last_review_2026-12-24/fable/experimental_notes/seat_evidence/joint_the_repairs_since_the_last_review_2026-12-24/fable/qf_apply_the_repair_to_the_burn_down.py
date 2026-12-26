# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9d4ed4894663053090f2c802d2a1d15ab175256e880ec3e2f91729aa06868e8b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF. Builds the repaired `scripts/task_list_burndown_2026-09-11.py` FROM THE PRISTINE COPY
kept beside this file, by replacements that must each match exactly once."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
ORIG = HERE / "qf_task_list_burndown_2026-09-11.py.orig"
TOOL = REPO / "scripts" / "task_list_burndown_2026-09-11.py"

EDITS = [
    ('''    added, closed = last[2] - first[2], last[3] - first[3]
''', '''    #: ★ CLOSED IS DONE AND WITHDRAWN, SINCE 2026-12-24 (seat `fable`). It was DONE alone,
    #: while `main` below calls a WITHDRAWN entry "already closed" and the register counts
    #: both. On a made-up list where 40 entries were added, 20 were done and he withdrew
    #: 40, the open entries fell from 40 to 20 and his report said "It is growing."
    added, closed = last[2] - first[2], sum(last[3:5]) - sum(first[3:5])
'''),
    ('''    added, closed = f["added"], f["closed"]
    k, n = added, added + closed
''', '''    added, closed = f["added"], f["closed"]
    if closed < 1 or added < 0:
        #: no ratio to give: 1 commit holds the whole list, or nothing was closed between
        #: its 2 ends. `binomtest` raised ValueError here, which his report does not catch.
        raise SystemExit(f"between the first commit of the list and the last, {added} "
                         f"entries were added and {closed} closed, which gives no ratio")
    k, n = added, added + closed
'''),
]
src = ORIG.read_text(encoding="utf-8")
for old, new in EDITS:
    assert src.count(old) == 1, f"must match exactly once, matches {src.count(old)}: {old[:60]!r}"
    src = src.replace(old, new)
TOOL.write_text(src, encoding="utf-8")
print(f"wrote {TOOL.relative_to(REPO)}")
