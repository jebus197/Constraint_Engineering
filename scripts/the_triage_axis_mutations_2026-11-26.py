#!/usr/bin/env python3
"""REVERT EACH LAYER OF THE TRIAGE AXIS AND CONFIRM THE GUARD GOES RED.

★ WHY. A guard that passes on a broken mechanism is worse than no guard: it
reports health it has not checked. This project has shipped that twice in 1
night -- 1 red test beside 2 asserting nothing.

★ IT RESTORES FROM BYTES CAPTURED BEFORE THE MUTATION, NEVER FROM GIT.
`git checkout --` would discard every other uncommitted change in the same file,
and this batch is uncommitted. `a harness must restore what it FOUND`.

★ THE ANCHORS ARE DERIVED FROM THE SUBJECT, NOT TYPED. Each mutation locates its
target by reading the live file and asserting the anchor appears exactly once;
a typed anchor that no longer matches produces a mutation that changes nothing
and therefore a false GREEN. `a mutation harness must derive its anchors`.

HYPOTHESIS: each of the 5 layers is covered by at least 1 assertion that fails
when that layer is reverted.
FALSIFIED BY: any mutation that leaves the guard green.
WHY NOT ONE CONTEXT: not applicable; this runs in one.
"""
from __future__ import annotations
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402

answer_help(__doc__, __file__)

GUARD = "bench/tests/test_the_seats_triage_their_own_findings_2026-11-26.py"
STORE = REPO / "bench" / "ticket_store.py"
PANEL = REPO / "bench" / "confer_maths_panel_2026-09-05.py"
PARSER = REPO / "scripts" / "the_seats_triage_their_own_findings_2026-11-26.py"

#: (label, file, anchor, replacement). The anchor must appear EXACTLY once.
MUTATIONS = [
    ("the SYSTEM clause is removed, so no seat is asked",
     PANEL, 'TRIAGE EVERY FINDING YOU RETURN', 'TRIAGE_CLAUSE_REMOVED_BY_MUTATION'),
    ("workable() stops excluding his queue, so the gate prods for his work",
     STORE, "                and t.escalation not in ESCALATIONS]",
     "                ]"),
    ("set_escalation accepts any category, so the vocabulary is unenforced",
     STORE, "        if cat and cat not in ESCALATIONS:",
     "        if False:"),
    ("set_escalation stops requiring a reason",
     STORE, "        if cat and len(why) < 12:", "        if False:"),
    ("his_queue returns every open ticket, breaking the partition",
     STORE, "        return [t for t in self.open_tickets() if t.escalation in ESCALATIONS]",
     "        return list(self.open_tickets())"),
    ("the parser accepts an invented severity",
     PARSER, "        if sev not in SEVERITIES:", "        if False:"),
    ("the parser accepts a why under 12 characters",
     PARSER, "        if len(why) < 12:", "        if False:"),
]


def run_guard() -> tuple[int, str]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", GUARD, "-q", "--no-header",
         "-p", "no:cacheprovider"],
        cwd=REPO, capture_output=True, text=True, timeout=600)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else ""


def main() -> int:
    base_rc, base_tail = run_guard()
    print(f"BASELINE: rc={base_rc}  {base_tail}")
    if base_rc != 0:
        print("REFUSING: the guard is not green before any mutation, so a red "
              "result below would prove nothing.", file=sys.stderr)
        return 2

    red = 0
    for label, path, anchor, repl in MUTATIONS:
        original = path.read_bytes()          # ← the bytes we restore from
        text = original.decode("utf-8")
        n = text.count(anchor)
        if n != 1:
            print(f"  ANCHOR ERROR ({n} matches, need exactly 1): {label}")
            print(f"    in {path.relative_to(REPO)}: {anchor!r}")
            return 2
        try:
            path.write_text(text.replace(anchor, repl, 1), encoding="utf-8")
            rc, tail = run_guard()
        finally:
            path.write_bytes(original)        # ← always restored
        assert path.read_bytes() == original, f"restore failed for {path}"
        ok = rc != 0
        red += ok
        print(f"  {'RED  ' if ok else 'GREEN'} {label}")
        if not ok:
            print(f"        the guard PASSED on a broken mechanism: {tail}")

    print()
    print(f"{red} of {len(MUTATIONS)} mutations turned the guard RED")
    after_rc, after_tail = run_guard()
    print(f"AFTER RESTORE: rc={after_rc}  {after_tail}")
    if after_rc != 0:
        print("REFUSING: the tree did not come back green; a restore failed.",
              file=sys.stderr)
        return 2
    return 0 if red == len(MUTATIONS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
