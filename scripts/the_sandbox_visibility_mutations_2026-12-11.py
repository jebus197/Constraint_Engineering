#!/usr/bin/env python3
"""P-PASS for F16: revert each clause of the fix, demand a RED test.

A fix you have not tried to break is a hypothesis. Each mutation below reverses
exactly 1 decision in `named_paths_a_sandbox_cannot_see` or its helper, and the
harness requires that at least 1 test in the guard file FAILS for it. A
mutation nothing catches is a hole, and the hole is reported rather than
hidden.

WHY EACH MUTATION IS THE PLAUSIBLE WRONG VERSION, not a strawman: every one is
a form I either wrote first or would plausibly have written.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
TARGET = REPO / "scripts" / "panel_brief_validate.py"
GUARD = REPO / "bench" / "tests" / "test_a_brief_cannot_name_a_path_a_seat_cannot_read_2026-10-14.py"

MUTATIONS = [
    ("directory-membership-is-naive",
     '''        if target.is_dir():
            pre = rel + "/"
            if any(v.startswith(pre) for v in visible):
                continue''',
     '''        if target.is_dir():
            pre = rel + "/"
            if rel in visible:
                continue''',
     "git ls-files never lists directories, so this reports every correctly "
     "named directory -- the false-positive class that got the composability "
     "refusal reverted"),

    ("absent-paths-are-double-reported",
     '''        if not target.exists():
            continue  #: the existence check owns this''',
     '''        if not target.exists():
            out.append((cand, "absent"))
            continue''',
     "1 defect renders as 2, and the old check already owns absence"),

    #: ★ RETIRED AND REPLACED, 2026-12-11, AND THE REASON IS A MEASUREMENT.
    #: The original mutation here swapped the file-list membership for
    #: `git check-ignore -q`, on the assumption that check-ignore would call a
    #: TRACKED-but-ignored file ignored and so report all 6536 of them
    #: invisible. DRIVEN DIRECTLY, IT DOES NOT: in a scratch repository with
    #: `bench/logs/**` ignored, `git check-ignore -q` returns rc=1 (NOT ignored)
    #: for a `git add -f` tracked file and rc=0 for its untracked sibling, while
    #: the builder's file list shows exactly the tracked one. The 2 forms AGREE
    #: on that input, so the mutation was a near-equivalent rather than a wrong
    #: version, and no test could have caught it. Counting it as a hole would
    #: have been my instrument accusing a correct fix.
    #:
    #: THE GENUINELY WRONG VERSION is reading `.gitignore` as TEXT, which is
    #: what `bench/panel_sandbox.py:1209` warns against in its own words -- by
    #: CALLING git rather than reading the file. It gets the negation rules
    #: wrong, which is precisely where this check earns its keep.
    ("gitignore-is-parsed-as-text-instead-of-asking-git",
     '''        if rel not in visible:''',
     '''        _ig = (root / ".gitignore").read_text(encoding="utf-8").splitlines() \\
             if (root / ".gitignore").exists() else []
        _pats = [x.strip() for x in _ig if x.strip() and not x.startswith("#")]
        if any(rel.startswith(x.replace("/**", "").replace("*", "")) for x in _pats):''',
     "a text parse gets the NEGATION rules wrong -- !bench/logs/**/*report*.json "
     "un-ignores a file this version still calls invisible, and that negation is "
     "the only reason any bench/logs artefact reaches a seat today"),

    ("not-section-scoped",
     '''    body = _section(text, r"artefact|under review|read these|the files")
    if body is None:
        return []
    visible = _sandbox_visible_set(repo)''',
     '''    body = text
    visible = _sandbox_visible_set(repo)''',
     "refuses every brief that correctly tells a seat to CREATE a file, which "
     "is the normal output instruction"),

    ("git-failure-refuses-everything",
     '''    visible = _sandbox_visible_set(repo)
    if not visible:
        return []''',
     '''    visible = _sandbox_visible_set(repo)''',
     "an empty set means UNKNOWN, not CLEAN; without this an unreadable git "
     "refuses every brief and the gate gets switched off"),

    ("not-wired-into-validate",
     '''    for cand, why in named_paths_a_sandbox_cannot_see(text):
        problems.append(f"names a path a seat cannot READ INTO ITS SANDBOX: {cand} — {why}")''',
     '''    pass  #: mutation: the check exists but no dispatch consults it''',
     "the project's single most common defect class -- 11 of 11 confirmed "
     "defects were additions nothing reached"),
]


def run_guard(cwd: pathlib.Path) -> tuple:
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "--no-header", "-x", str(GUARD.relative_to(REPO))],
        cwd=str(cwd), capture_output=True, text=True, timeout=600)
    return out.returncode, (out.stdout + out.stderr)


def main() -> int:
    original = TARGET.read_text(encoding="utf-8")
    base_rc, base_out = run_guard(REPO)
    print(f"BASELINE: rc={base_rc}  {base_out.strip().splitlines()[-1] if base_out.strip() else ''}")
    if base_rc != 0:
        print("  baseline is RED -- fix that before trusting any mutation", file=sys.stderr)
        return 2

    red, holes = 0, []
    for name, old, new, why in MUTATIONS:
        if old not in original:
            print(f"  {name:38} ANCHOR MISSING -- the mutation could not be applied")
            holes.append((name, "anchor missing"))
            continue
        try:
            TARGET.write_text(original.replace(old, new, 1), encoding="utf-8")
            rc, out = run_guard(REPO)
        finally:
            TARGET.write_text(original, encoding="utf-8")
        tail = ""
        for line in out.splitlines():
            if "FAILED" in line or "Error" in line:
                tail = line.strip()[:72]
                break
        if rc != 0:
            red += 1
            print(f"  {name:38} RED   caught  | {tail}")
        else:
            print(f"  {name:38} GREEN HOLE    | {why}")
            holes.append((name, why))

    print(f"\n{red} of {len(MUTATIONS)} mutations caught; {len(holes)} hole(s)")
    #: restored byte-for-byte, asserted rather than assumed
    assert TARGET.read_text(encoding="utf-8") == original, "TARGET NOT RESTORED"
    print("  target restored byte-for-byte: verified")
    for n, w in holes:
        print(f"  HOLE {n}: {w}")
    return 0 if not holes else 1


if __name__ == "__main__":
    from _cli_help import answer_help  # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
