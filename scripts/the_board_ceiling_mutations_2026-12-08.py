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

# ★ ANSWER `--help` BEFORE DOING ANYTHING, 2026-12-14. This script WRITES, and
# until now `--help` ran its ordinary work instead of describing it -- which is
# `test_help_never_acts_2026-09-11.py`'s whole subject. The import is located by
# walking up from this file so the script keeps working from any directory.
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402

# ★ ONLY WHEN RUN AS A SCRIPT, 2026-12-14. Called unconditionally this
# refused at IMPORT time: a committed guard `exec_module`s this harness to read
# its MUTATIONS, and `answer_help` saw pytest's argv, judged it "not --help",
# and exited 2. The first version of this repair fixed one guard and broke
# another, which is why the condition is here.
if __name__ == "__main__":
    answer_help(__doc__, __file__, sys.argv[1:])

REPO = pathlib.Path(__file__).resolve().parent.parent
MODULE = REPO / "bench" / "board_budget.py"
MODULE_STD = REPO / "bench" / "development_standard.py"
LADDER = REPO / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py"
MODULE_SR = REPO / "scripts" / "suite_record.py"
MODULE_RR = REPO / "bench" / "reference_runner_v3.py"
MODULE_PANEL2 = REPO / "bench" / "confer_maths_panel_2026-09-05.py"
GUARD_SUITE = REPO / "bench" / "tests" / "test_a_partial_suite_cannot_be_recorded_2026-11-30.py"
GUARD_C2 = REPO / "bench" / "tests" / "test_c2_reopens_the_batch_2026-12-07.py"
HOOK = REPO / "hooks" / "pre-commit"


def _live_ceiling() -> int:
    """★ DERIVED, NOT TYPED -- 2026-12-11, and this is the 3rd time this anchor broke.

    The `quarantine: the ceiling may stay above the board` mutation anchored on
    the literal `BOARD_CEILING = <n>`. That literal MOVES EVERY TIME THE RATCHET
    SPENDS ITSELF, which is the mechanism working as designed -- so the anchor is
    guaranteed to go stale and the mutation to test NOTHING. It was re-typed from
    373 to 371 on 2026-12-10, and F13's quarantine of 1 file took it to 370 on
    2026-12-11. A 3rd hand-typed value would break on the 4th quarantine.

    `a mutation harness must derive its anchors`: read the value out of the
    module it mutates. If it cannot be read, RAISE -- a harness that silently
    falls back to a guess is how 2 of 5 earlier misses were the probe itself
    rather than the subject.
    """
    import re
    m = re.search(r"^BOARD_CEILING\s*=\s*(\d+)", MODULE.read_text(encoding="utf-8"),
                  re.M)
    if not m:
        raise SystemExit(
            "BOARD_CEILING could not be read from bench/board_budget.py, so this "
            "mutation cannot be anchored and must not be run on a guess")
    return int(m.group(1))


_CEILING = _live_ceiling()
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
    #: ---- ITEM 5: THE 2 CRITICAL PANEL FINDINGS, ADDED 2026-12-08 ----
    ("validity: the preflight's validity refusal is deleted", MODULE_RR,
     '    _vrefusal = _suite_record.validity_refusal()\n',
     '    _vrefusal = None\n',
     "cc2's CRITICAL finding -- an experiment could start on a RED or MISSING "
     "record whenever the paid-seat count is 0, which is every dry run",
     GUARD_SUITE),

    ("validity: the refusal is made conditional on the paid-seat count again",
     MODULE_RR,
     '    _vrefusal = _suite_record.validity_refusal()\n',
     '    _vrefusal = _suite_record.validity_refusal() if _paid else None\n',
     "the whole distinction between SPEND and VALIDITY -- the exemption that is "
     "right for money would again decide what is right for a result",
     GUARD_SUITE),

    ("C1: HEAD is dropped from the batch digest", MODULE_PANEL2,
     '    acc.update(b"HEAD:" + _head.encode() + b"\\n")',
     '    pass  # HEAD not folded in',
     "the hole BOTH free seats demonstrated -- committing work between freezing "
     "a brief and dispatching it removes it from the digest and C1 reports CLEAN",
     GUARD_C2),

    ("C1: idempotency reverts to a SUBSTRING test", MODULE_PANEL2,
     '        if _rowpat0.search(body):',
     '        if BATCH_ROW_NAME in body:',
     "the live 2026-12-08 failure -- a brief that merely QUOTES the literal while "
     "discussing the mechanism gets no row at all, so C1's batch half does not "
     "bind on the round reviewing it",
     GUARD_C2),

    #: ---- THE SMOKE TIER, ADDED 2026-12-08 WITH THE TIER ITSELF ----
    #: His ruling the same day adopted milestone-only boards as the working
    #: methodology for the rest of the project, and the smoke tier is what the
    #: 0-selection branch runs instead of a full board. A tier that can be
    #: emptied, or that silently becomes a board, is worse than the fallback it
    #: replaced, so each clause gets a mutation BEFORE it is trusted.
    ("smoke: the 0-selection branch runs the FULL board again", HOOK,
     '        printf \'%s\\n\' "$SMOKE_GUARDS" > "$_CDSFL_BOARD_LIST"',
     '        printf \'%s\\n\' "$GUARDS" > "$_CDSFL_BOARD_LIST"',
     "the whole point of the tier -- a commit the ladder cannot scope would pay "
     "a full board, which advisory M1 forbids between milestones"),

    ("smoke: the EMPTY-tier check is removed", MODULE,
     '    if not smoke:',
     '    if False:',
     "the clause that stops the rarest commit becoming the least verified one"),

    ("smoke: the OFF-THE-BOARD check is removed", MODULE,
     '        if rel not in declared:\n            out.append(f"{rel}: in the SMOKE tier but NOT declared',
     '        if False:\n            out.append(f"{rel}: in the SMOKE tier but NOT declared',
     "the clause that keeps the smoke set a SUBSET of the board, so the 2 cannot "
     "drift and a smoke guard cannot escape the milestone board as well"),

    ("smoke: the tier may grow into a board", MODULE,
     '    if len(smoke) > 12:',
     '    if False:',
     "the size bound -- above about 12 files it is a small board wearing the word "
     "smoke and the cost it was built to avoid returns"),

    ("standard: the 2 advisories' rule ids may collide silently", MODULE_STD,
     '    overlap = set(merged) & set(ADVISORY_RULES_2)\n    assert not overlap',
     '    overlap = set()\n    assert not overlap',
     "the collision check across 2 advisories -- an M rule reusing an R id would "
     "silently overwrite it and one advisory's rule would vanish"),

    #: ---- THE LANE RATCHET, ADDED 2026-12-08 WITH THE RATCHET ITSELF ----
    #: The lane's 4 clauses shipped on 2026-12-08 with NO mutation against
    #: them and all 4 came back as holes, because the guard asserted the
    #: HEALTHY state and removing a clause can only REDUCE the findings. A
    #: clause with no mutation is a clause asserting nothing, so the ratchet
    #: gets its 2 before it is trusted.
    ("lane ratchet: the departure clause is removed", MODULE,
     "    for rel in sorted(head - now):",
     "    for rel in sorted(set()):",
     "the whole ratchet -- an entry could leave the lane with its file and "
     "nothing would notice, which is the state z3 found surviving"),

    ("lane ratchet: a return TO THE BOARD is refused as well", MODULE,
     "        if rel in declared:\n            continue",
     "        if False:\n            continue",
     "the legitimate departure -- one-in-one-out back onto the board would be "
     "refused, which would make the lane a trap rather than a lane"),

    #: ---- THE QUARANTINE LANE, P4, ADDED 2026-12-08 WITH THE LANE ITSELF ----
    #: Each reverts 1 of the 3 ways "quarantine, never delete" can be a lie, plus
    #: the ceiling half that is easy to forget. A lane whose checks have never
    #: been attacked is a promise, not a mechanism.
    #: ★ THE ANCHOR CARRIES ITS NEXT LINE -- the 2nd time in one session that a
    #: bare clause line stopped resolving uniquely. `smoke_findings()`, added the
    #: same day, opens with the identical `if not (r / rel).is_file():`, exactly
    #: as the lane ratchet had already duplicated `if rel in declared:`. THE
    #: PATTERN IS WORTH MORE THAN EITHER FIX: a mutation anchored on a bare
    #: clause is fragile against any SIBLING FUNCTION with the same shape, and
    #: this harness caught it both times by refusing an ambiguous anchor rather
    #: than silently mutating the wrong site.
    ("quarantine: the ABSENT-file check is removed", MODULE,
     '        if not (r / rel).is_file():\n            out.append(f"{rel}: quarantined but ABSENT',
     '        if False:\n            out.append(f"{rel}: quarantined but ABSENT',
     "the deletion check -- a quarantined file that no longer exists would "
     "report as safely quarantined, which is removal with no measurement"),

    #: ★ THE ANCHOR CARRIES ITS NEXT LINE, and that is not decoration. On
    #: 2026-12-08 the lane ratchet added a SECOND `if rel in declared:` and this
    #: mutation went UNRESOLVED -- the harness refused to mutate an anchor that
    #: resolved twice rather than silently hit the wrong site, which is
    #: `a substring count is not a line anchor` caught by the instrument itself.
    ("quarantine: the STILL-ON-THE-BOARD check is removed", MODULE,
     '        if rel in declared:\n            out.append(f"{rel}: quarantined AND still declared',
     '        if False:\n            out.append(f"{rel}: quarantined AND still declared',
     "the staleness check -- a file could sit in the lane AND on the board, so "
     "the gate keeps paying for it while the lane claims the saving"),

    ("quarantine: the STILL-COLLECTED check is removed", MODULE,
     '        if rel not in collected:',
     '        if False:',
     "the only clause proving nothing stopped running -- a file off the board "
     "and outside the glob runs NOWHERE, which is deletion by another route"),

    ("quarantine: a lane entry needs no reason", MODULE,
     '        if len(why) < 30:',
     '        if False:',
     "the documented-removal requirement, so a guard could leave the gate with "
     "no stated reason"),

    ("quarantine: the ceiling may stay above the board", MODULE,
     f'BOARD_CEILING = {_CEILING}',
     'BOARD_CEILING = 383',
     "the half that makes the ratchet true -- headroom survives the de-boarding, "
     "so the growth just given up is recoverable. RE-ANCHORED TWICE AND NOW "
     "DERIVED: 2026-12-10 from 373 to 371 when the 2 panel-archive guards "
     "entered the lane, and 2026-12-11 again when F13 quarantined "
     "test_recovery_memory_doc_repairs.py and the ceiling fell to 370. Both "
     "times the old literal resolved 0 times, so the mutation tested NOTHING, "
     "and both times the commit-time anchor check caught it. The anchor is now "
     "READ OUT OF THE MODULE by `_live_ceiling()`, because a value that moves "
     "whenever the mechanism works cannot be hand-typed"),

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

    #: ★ RENAMED 2026-12-09, pf:b7d6bdb3c970. The anchor below used to
    #: resolve n=2 -- `board_names_at_head` and `board_at_head` carried
    #: byte-identical bodies -- so this harness reported it [UNRESOLVED]
    #: and it tested NOTHING. The reader is now extracted as
    #: `_head_board_entries`, the anchor resolves once, and the mutation
    #: is caught by 12 tests. The name follows the code it mutates.
    ("ratchet: the single HEAD reader reads the TREE, not HEAD", MODULE,
     '        t = subprocess.run(["git", "show", "HEAD:hooks/pre-commit"],\n                           cwd=str(r), capture_output=True, text=True,\n                           check=True).stdout\n    except (subprocess.CalledProcessError, OSError):\n        return None\n    m = _GUARDS.search(t)\n    if not m:\n        return None',
     '        t = (r / "hooks" / "pre-commit").read_text()\n    except (subprocess.CalledProcessError, OSError):\n        return None\n    m = _GUARDS.search(t)\n    if not m:\n        return None',
     "the HEAD comparison -- the ratchet compares the tree against itself and "
     "can never refuse"),

    ("ratchet: an unreadable HEAD reads as 0 rather than None", MODULE,
     "    return n or None\n\n\ndef seed_file_is_new_at_head",
     "    return n\n\n\ndef seed_file_is_new_at_head",
     "fail-closed on an unreadable HEAD -- 0 makes every growth look like a "
     "fall"),

    #: ════════════════════════════════════════════════════════════════════
    #: P1, P2 AND P5 OF THE DEVELOPMENT STANDARD, 2026-12-09. Each principle
    #: was PARTIAL or UNENFORCED with the same gap sentence -- nothing refuses
    #: a NEW violator -- and each now has a refusal. A refusal nothing can
    #: break is a hypothesis, so each gets a reversion here.
    #: ════════════════════════════════════════════════════════════════════

    ("P1: the ladder's cost bound never fires", MODULE,
     "    cap = max_ladder_files(r)\n    if cap is None:\n        return []",
     "    cap = max_ladder_files(r)\n    if True:\n        return []",
     "the cheap tier's bound -- the LADDER measured 2975 s = 49.58 min with "
     "nothing bounding it, which is what kept P1 at PARTIAL"),

    ("P1: the ladder script stops asking the bound", LADDER,
     "        _over = _ladder_over_bound(deciding)\n        if _over:\n"
     "            print(_over, file=sys.stderr)\n            return 3",
     "        _over = \"\"\n        if _over:\n"
     "            print(_over, file=sys.stderr)\n            return 3",
     "the only wiring between the bound and the commit path -- the bound would "
     "be correct and unreachable, the additive standard's symmetric failure"),

    ("P2: the runtime-subject ceiling is raised instead of earned", MODULE,
     "RUNTIME_SUBJECT_CEILING: int = 116",
     "RUNTIME_SUBJECT_CEILING: int = 9999",
     "the P2 ratchet -- a ceiling raised rather than earned is the one thing a "
     "rule can never catch, because the rule and the number move together"),

    ("P2: the globbing predicate decides nothing", MODULE,
     "    return any(isinstance(n, ast.Call) and _call_name(n) in _GLOBBERS\n"
     "               for n in ast.walk(tree))",
     "    return False  # noqa\n    return any(isinstance(n, ast.Call))",
     "detection of a guard that builds its subjects at runtime, so every new "
     "one is admitted and impact analysis stays unsound"),

    ("P5: the living-record ceiling is raised instead of earned", MODULE,
     "LIVING_RECORD_CEILING: int = 62",
     "LIVING_RECORD_CEILING: int = 9999",
     "the P5 ratchet -- the board grew 4 -> 383 with 0 falls under exactly this "
     "absence"),

    ("P5: the read check stops following the assignment hop", MODULE,
     "        if bound:\n            for sub in ast.walk(n):\n"
     "                if isinstance(sub, ast.Name) and sub.id in bound:\n"
     "                    return True",
     "        if False:\n            for sub in ast.walk(n):\n"
     "                if isinstance(sub, ast.Name) and sub.id in bound:\n"
     "                    return True",
     "the 1 hop that sees `t = Path(...)` then `t.read_text()` -- the commonest "
     "shape in the tree, and reverting it UNDER-counts, which is the direction "
     "that lets a real violator in"),

    ("P2+P5: main() stops consulting the population ratchets", MODULE,
     "    pop_ok, pop_why = population_check()",
     "    pop_ok, pop_why = (True, \"skipped\")",
     "both ratchets at once -- they would be correct, tested, and reached by "
     "nothing the commit gate runs"),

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
