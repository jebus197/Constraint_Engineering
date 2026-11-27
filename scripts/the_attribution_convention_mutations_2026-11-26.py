#!/usr/bin/env python3
"""MUTATIONS FOR HIS ATTRIBUTION CONVENTION -- does the guard actually bite?

Reverts each half of the 2026-11-26 implementation of his 2026-11-08 ruling and
requires `bench/tests/test_the_attribution_convention_binds_2026-11-26.py` to go
RED. A guard that stays green under reversion is not a guard.

HYPOTHESIS: all 7 reversions turn it red.
FALSIFIED BY: any reversion leaving it green, which names an uncovered branch.
WHY NOT ONE CONTEXT: it is 1 script, not a fan-out; this header is here because
the anchors are DERIVED from the live files and the script states what it asserts.

MEASURED 2026-11-26: 7 of 7 red, 15 tests green at baseline and green again after
restore. The 4th mutation -- removing the bullet exemption -- was GREEN on the
first run and that is why this harness exists: nothing tested that a declaring
file escapes the accusation, so the rule authorised a format it would then
refuse.

★ IT RESTORES WHAT IT FOUND, not what it assumes: each file's bytes are read
before mutation and written back in a `finally`, per
`feedback_a_harness_must_restore_what_it_found_2026-11-01`.
"""
import pathlib, subprocess, sys, shutil, tempfile
REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
GUARD = "bench/tests/test_the_attribution_convention_binds_2026-11-26.py"
LINT = REPO / "scripts/note_vagueness_lint.py"
READER = REPO / "scripts/read_founder_responses_2026-10-11.py"

MUTS = [
 ("reader: my marker no longer ends his comment", READER,
  "                    if _MY_MARKER.match(_nxt):\n                        break",
  "                    if False and _MY_MARKER.match(_nxt):\n                        break"),
 ("reader: the walk ignores the declaration", READER,
  'if s.endswith("#") or ((_report or _declared) and not _closes):',
  'if s.endswith("#") or (_report and not _closes):'),
 ("reader: the oracle may be younger than his copy", READER,
  "return orig.stat().st_mtime <= p.stat().st_mtime + 120",
  "return True"),
 ("lint: the bullet exemption is removed", LINT,
  '                if (what.startswith("a bullet marker")\n                        and _declared_attribution_for_this_file):\n                    continue',
  '                if False:\n                    continue'),
 ("lint: Rule 35 unwired from main()", LINT,
  "                   + unattributed_paragraphs(p))",
  "                   )"),
 ("lint: the standard bump reverted", LINT,
  'CURRENT_NOTE_STANDARD = "v2.0"', 'CURRENT_NOTE_STANDARD = "v1.9"'),
 ("lint: structure test accepts anything (headings unmarked -> prose unmarked ok)", LINT,
  "    return not any(c.islower() for c in s)", "    return True"),
]

def run():
    r = subprocess.run([sys.executable, "-m", "pytest", GUARD, "-q", "--no-header", "-x"],
                       cwd=REPO, capture_output=True, text=True, timeout=600)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1] if r.stdout else ""

rc, line = run()
print(f"BASELINE (unmutated): exit {rc}   {line}")
assert rc == 0, "baseline must be GREEN before mutating"
print()
red = 0
for name, path, old, new in MUTS:
    src = path.read_text()
    if src.count(old) != 1:
        print(f"  [ANCHOR MISS {src.count(old)}] {name}"); continue
    bak = src
    path.write_text(src.replace(old, new))
    try:
        rc, line = run()
    finally:
        path.write_text(bak)
    ok = rc != 0
    red += ok
    print(f"  [{'RED' if ok else 'STILL GREEN -- NOT COVERED'}] {name}")
    if ok: print(f"        {line}")
print()
print(f"{red} of {len(MUTS)} mutations turn the guard RED.")
rc, line = run()
print(f"RESTORED: exit {rc}   {line}")
