#!/usr/bin/env python3
"""Revert each half of the board ceiling and require the guard to go red.

★ 2 SUBJECTS, 2 FILES: `bench/board_budget.py` is the decision and
`hooks/pre-commit` is where it refuses. Mutating only the module would leave the
WIRING untested, which is the `a guarded mechanism can reach no caller` shape --
0 of 148 callers, guard green.

THE TREE IS RESTORED IN A `finally` AND ASSERTED BYTE-FOR-BYTE, because a
harness that dies mid-mutation leaves injected code behind, and this project has
measured 13 chunks -- 0.373486 of a sweep -- running against exactly that.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
MODULE = REPO / "bench" / "board_budget.py"
HOOK = REPO / "hooks" / "pre-commit"
GUARD = (REPO / "bench" / "tests"
         / "test_the_board_ceiling_only_falls_2026-12-08.py")

#: ★ C1's TARGETS AND ITS OWN GUARD, added 2026-12-08. The batch's 2nd repair
#: lives in different files and is held by a different guard, so a mutation
#: carries an OPTIONAL 6th element naming the guard to run. Extending this
#: harness is deliberate: a 2nd mutation script would be a 2nd file for 1 job,
#: and the board ceiling this very harness tests is what argues against that.
PANEL = REPO / "bench" / "confer_maths_panel_2026-09-05.py"
SUITE = REPO / "scripts" / "suite_record.py"
C1_GUARD = (REPO / "bench" / "tests"
            / "test_c2_reopens_the_batch_2026-12-07.py")

MUTATIONS = [
    ("module: check() always allows", MODULE,
     '    n = len(board_files(r))\n    if n == 0:',
     '    n = len(board_files(r))\n    if True:\n        return True, "allowed"\n    if n == 0:',
     "the whole decision, leaving every caller intact and inert"),

    ("module: a RAISED ceiling is accepted", MODULE,
     "    if BOARD_CEILING > head:",
     "    if False:",
     "the one-way property -- the ceiling becomes free to rise"),

    ("module: a board OVER the ceiling is accepted", MODULE,
     '    if n > BOARD_CEILING:\n        return False, (\n            f"THE BOARD IS {n} FILES',
     '    if False:\n        return False, (\n            f"THE BOARD IS {n} FILES',
     "the size check, so a guard can be added without removing one"),

    ("module: git unavailable reads as permission", MODULE,
     '    if state == "no-git":',
     '    if False:',
     "fail-closed on an unreadable ceiling -- it would fail OPEN"),

    ("module: the first landing refuses instead of seeding", MODULE,
     '    if state == "absent":',
     '    if False:',
     "the seeding path, so the mechanism blocks its own adoption"),

    ("module: the board list is re-derived instead of read from the hook",
     MODULE,
     '    m = _GUARDS.search(t)\n    if not m:\n        return []',
     '    m = _GUARDS.search(t)\n    if not m:\n        return []\n    return sorted(set(x.strip() for x in m.group(1).split() if x.strip()))',
     "the hook's own ORDER and duplicates, which is a second derivation"),

    ("hook: the budget block is deleted", HOOK,
     "# >>> CDSFL board budget\n",
     "# >>> CDSFL board budget REMOVED\n",
     "the wiring, so the ceiling is decided by nothing"),

    ("hook: the block computes the verdict and ignores it", HOOK,
     '    if [ "$_CDSFL_BB_RC" -ne 0 ]; then',
     '    if false; then',
     "the refusal, leaving the check decorative"),

    ("hook: the guard is dropped from the board", HOOK,
     "bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py\"",
     "bench/tests/test_a_nonexistent_placeholder_2026-12-08.py\"",
     "the second lock, so the hook's block could be deleted unnoticed"),

    #: ★ ADDED 2026-12-08 with the TIER GATE, advisory rule 1's mechanisation.
    #: The advisory is a compulsory standing rule: the full board is a milestone
    #: gate only. These 5 revert each half of that.

    ("tier: the gate is deleted", HOOK,
     "# >>> CDSFL tier gate\n",
     "# >>> CDSFL tier gate REMOVED\n",
     "the whole tier decision, so every commit runs the full board again"),

    ("tier: a milestone always applies, so nothing is ever scoped", HOOK,
     '    if [ "$CDSFL_MILESTONE_GATE" = "1" ]; then',
     '    if true; then',
     "the scoped tier -- the advisory's rule 1 becomes inert"),

    ("tier: the scoped set is used even when the ladder was SKIPPED", HOOK,
     '    elif [ -n "${CDSFL_SKIP_LADDER:-}" ]; then',
     '    elif false; then',
     "fail-closed on a skipped ladder -- a commit gates on nothing"),

    ("tier: an EMPTY ladder is accepted as the gate", HOOK,
     '    elif [ -z "$_CDSFL_LADDER" ]; then',
     '    elif false; then',
     "fail-closed on an empty selection -- a board of 0 files is not a gate"),

    ("tier: the scoped gate stops saying it is incomplete", HOOK,
     '        echo "  tier: INCOMPLETE BY DESIGN',
     '        echo "  tier: complete and sufficient',
     "the honesty clause -- a fast gate implying completeness is worse than a "
     "slow one"),

    # ---- C1's BATCH DIGEST, the fable seat's 2026-12-05 findings ----------
    ("C1: the batch row is never written", PANEL,
     "    PROMPT = freeze_batch_row(BRIEF, PROMPT)",
     "    pass  # freeze_batch_row(BRIEF, PROMPT)",
     "the only writer of the batch row -- C1 falls back to NAMED artefacts "
     "only, which is the 16-of-48 coverage the row replaces", C1_GUARD),

    ("C1: the row is written but not returned to the seats", PANEL,
     "        brief.write_text(out, encoding=\"utf-8\")\n        print(f\"    batch row: {where}",
     "        brief.write_text(out, encoding=\"utf-8\")\n        out = body\n        print(f\"    batch row: {where}",
     "the return of the FROZEN text -- the file is stamped and the seats get "
     "the unstamped bytes, a cosmetic fix wearing a real one's name", C1_GUARD),

    ("C1: no table means no row, so a brief naming nothing escapes", PANEL,
     "        if last is not None:\n            lines.insert(last + 1, row)",
     "        if last is None:\n            return body\n        if last is not None:\n            lines.insert(last + 1, row)",
     "the create-a-table branch -- a brief that names no resolvable artefact "
     "is unbounded by C1 again", C1_GUARD),

    ("C1: a clean tree reads as UNKNOWN again", PANEL,
     "    #: 0 changed paths is a DERIVED answer",
     "    if not counted:\n        return None, 0\n    #: 0 changed paths is a DERIVED answer",
     "the clean-vs-unknown distinction -- a brief frozen on a clean tree can "
     "never be refused however much work follows", C1_GUARD),

    ("C1: the blind line[3:] parser comes back", PANEL,
     "        records = _sr._porcelain_records(_REPO)",
     "        import subprocess as _sp2\n        _r2 = _sp2.run([\"git\", \"status\", \"--porcelain\"], cwd=str(_REPO), capture_output=True, text=True)\n        records = [l[3:].strip() for l in _r2.stdout.splitlines()]",
     "the shared correct parser -- untracked directories, staged renames and "
     "spaced paths all hash as ABSENT again", C1_GUARD),

    ("C1: the shared parser ignores the repo it is handed", SUITE,
     "    repo = REPO if repo is None else repo",
     "    repo = REPO",
     "the repo argument, so the panel's digest silently reads the WRONG "
     "working tree", C1_GUARD),

    ("C1: the exclusion asymmetry is collapsed onto the suite's list", PANEL,
     '_BATCH_EXCLUDE = ("bench/logs/", ".cdsfl_tmp/", "bench/tickets/",\n                  "experimental_notes/seat_evidence/", ".pytest_cache/")',
     '_BATCH_EXCLUDE = (".cdsfl_tmp/", "bench/tickets/", ".pytest_cache/")',
     "the panel-only exclusions -- a brief writing into bench/logs/ would then "
     "refuse its own dispatch", C1_GUARD),

    # ---- THE BOARD-SIZE RATCHET, adopted from the free panel 2026-12-08 ----
    ("ratchet: the board-size clause is deleted", MODULE,
     "    head_n = board_at_head(r)\n    if head_n is not None and n > head_n:",
     "    head_n = board_at_head(r)\n    if False:",
     "the clause BOTH seats found missing -- the ceiling becomes a fixed cap "
     "again and a board that dipped can refill"),

    ("ratchet: the seed allowance admits ANY file", MODULE,
     "        seeding = (seed_file_is_new_at_head(r)\n                   and n == head_n + 1\n                   and RATCHET_SEED_FILE in set(board_files(r)))",
     "        seeding = True",
     "the narrowness of the allowance -- every growth rides in on it"),

    ("ratchet: the seed allowance drops its +1 bound", MODULE,
     "                   and n == head_n + 1\n",
     "                   and n >= head_n + 1\n",
     "the 1-file bound, so any amount of growth rides in on a 1-file "
     "allowance"),

    ("ratchet: the seed allowance never retires", MODULE,
     "        seeding = (seed_file_is_new_at_head(r)\n",
     "        seeding = (True\n",
     "the self-retiring precondition -- the allowance becomes a standing hole "
     "once the guard is committed"),

    ("ratchet: board_at_head reads the TREE, not HEAD", MODULE,
     '        t = subprocess.run(["git", "show", "HEAD:hooks/pre-commit"],\n                           cwd=str(r), capture_output=True, text=True,\n                           check=True).stdout\n    except (subprocess.CalledProcessError, OSError):\n        return None\n    m = _GUARDS.search(t)\n    if not m:\n        return None',
     '        t = (r / "hooks" / "pre-commit").read_text()\n    except (subprocess.CalledProcessError, OSError):\n        return None\n    m = _GUARDS.search(t)\n    if not m:\n        return None',
     "the HEAD comparison -- the ratchet compares the tree against itself and "
     "can never refuse"),

    ("ratchet: an unreadable HEAD reads as 0 rather than None", MODULE,
     "    return n or None\n\n\ndef seed_file_is_new_at_head",
     "    return n\n\n\ndef seed_file_is_new_at_head",
     "fail-closed on an unreadable HEAD -- 0 makes every growth look like a "
     "fall"),

    ("attribution: the number is credited to him again", MODULE,
     'CEILING_NUMBER_MEASURED_BY = "CC1, 2026-12-08: the board\'s size when built"',
     'CEILING_NUMBER_MEASURED_BY = "founder, 2026-12-08"',
     "the split attribution -- his name returns to a figure he never named"),
]


def run_guard(guard=None) -> tuple[bool, str]:
    #: `guard=None`, NOT `guard=GUARD`: a default argument binds at DEFINITION
    #: time, which this project has already recorded as 3 wrong boundaries.
    guard = GUARD if guard is None else guard
    r = subprocess.run(
        [sys.executable, "-m", "pytest", str(guard), "-q",
         "-p", "no:cacheprovider"],
        cwd=str(REPO), capture_output=True, text=True, timeout=600)
    return r.returncode == 0, (r.stdout + r.stderr)[-300:]


def main() -> int:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return 0
    print("MUTATING THE BOARD CEILING AND C1's BATCH DIGEST")
    #: ★ EVERY GUARD THIS RUN WILL USE IS BASELINED, NOT JUST THE DEFAULT ONE.
    #: Baselining one guard and then mutating against another would attribute a
    #: pre-existing failure to a mutation, which is the "redness must be
    #: attributable" property this harness exists to hold.
    guards = sorted({(m[5] if len(m) > 5 else GUARD) for m in MUTATIONS},
                    key=lambda p: p.name)
    for g in guards:
        ok, tail = run_guard(g)
        print(f"  baseline {g.name}: {'GREEN' if ok else 'RED'}")
        if not ok:
            print(f"  REFUSING: {g.name} is red before any mutation, so "
                  f"nothing below would be attributable.", file=sys.stderr)
            print(tail, file=sys.stderr)
            return 2
    print()
    originals = {p: p.read_bytes()
                 for p in {MODULE, HOOK} | {m[1] for m in MUTATIONS}}
    red = green = unresolved = 0
    try:
        for mut in MUTATIONS:
            name, path, anchor, repl, reverts = mut[:5]
            this_guard = mut[5] if len(mut) > 5 else GUARD
            src = path.read_text(encoding="utf-8")
            n = src.count(anchor)
            if n != 1:
                print(f"  [UNRESOLVED] {name}")
                print(f"      anchor resolved {n} times, expected 1 -- this "
                      f"mutation tested NOTHING")
                unresolved += 1
                continue
            path.write_text(src.replace(anchor, repl), encoding="utf-8")
            g_ok, g_tail = run_guard(this_guard)
            if g_ok:
                print(f"  [GREEN -- HOLE] {name}")
                print(f"      reverts {reverts} and NO test noticed")
                green += 1
            else:
                print(f"  [RED -- caught] {name}")
                print(f"      reverts {reverts}")
                red += 1
            path.write_bytes(originals[path])
    finally:
        for p, b in originals.items():
            p.write_bytes(b)
            assert p.read_bytes() == b, f"RESTORE FAILED for {p}"
        print()
        print("  tree restored; both subjects byte-identical to before")
    final_ok, _ = run_guard()
    print()
    print(f"★ {red} of {len(MUTATIONS)} mutations caught, {green} hole(s), "
          f"{unresolved} unresolved")
    print(f"  guard after restoration: {'GREEN' if final_ok else 'RED'}")
    return 0 if (red == len(MUTATIONS) and final_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
