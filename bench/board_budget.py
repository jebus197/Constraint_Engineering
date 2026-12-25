#!/usr/bin/env python3
"""The commit board's ceiling, and it can only ever FALL.

★ HIS INSTRUCTION, 2026-12-08: an unbreakable enforcement of the development
best practices measured that night. This is the mechanism; the findings it
enforces are recorded in `experimental_notes/THE_BOARD_BUDGET_2026-12-08.md`.

WHAT WENT WRONG, MEASURED FROM THE REPOSITORY ITSELF. The board was created on
2026-09-09 with 4 guard files, and all 4 were DOCUMENTATION checks -- 
`test_documentation_drift_guards_2026-08-25.py`,
`test_recovery_memory_doc_repairs.py`,
`test_memory_index_limits_match_the_loader_2026-09-01.py` and
`test_line_citations_resolve_2026-09-01.py`. Not one touched the experiment
harness. It reached 382 files in 89 days, a growth of 4.683514 guards per day,
95 per cent CI [4.122319, 5.244708], p = 1.645600e-29, r2 = 0.735941 on 2
agreeing routes. A documentation linter became the instrument that certifies
experiments, and it kept a linter's semantics -- run everything, every time --
at a test suite's cost.

WHY A RULE WOULD NOT HAVE STOPPED IT, which is why this is code. The per-turn
`[suite]` reminder has stated "a NEW guard adds 16.9s to every later run, for
ever" on every single turn, and the board grew from 128 to 382 THROUGH it --
2.98x, at maximum reminder frequency. His own `no-word-numbers` ruling records
the general form: "The failure was never the absence of a rule or a checker; it
was never running the checker."

THE DESIGN, CHOSEN BY PROOF RATHER THAN BY JUDGEMENT. 3 candidates were put to
z3 over a 10-step horizon:
  1. NO CEILING (today): growth past 10000 is `sat`. Unbounded.
  2. A FIXED ceiling with one-in-one-out: growth past the cap is `unsat`, adding
     is still `sat` -- but nothing ever COMPELS a fall, so the board would sit
     at 382 for ever.
  3. A NON-INCREASING ceiling tracking the low-water mark: a RISE is `unsat`,
     growth past the cap is `unsat`, adding is still `sat`, a 32-file target is
     `sat` so it needs no flag day, and -- the clause that matters -- headroom
     once given up CANNOT return, `unsat`.
Candidate 3 is implemented. SymPy puts the distance to a 32-file commit gate at
`ceiling((n0 - target)/per_batch)`: 14 batches at 25 guards moved per batch, 7
at 50.

THE CEILING IS ON FILE COUNT AND THAT IS A STATED COMPROMISE, not the end state.
Cost is what matters and seconds are the right unit -- half the board's time
sits in about 48 of its 382 files. But per-guard seconds were UNAVAILABLE until
2026-12-08, because the hook's durations retention was built for the monolithic
board and went blind when chunking became the default: `summarise()` kept only
the counted tail, so each chunk's `--durations` table was discarded before the
hook could grep for it. That is repaired in the same batch as this file, so a
SECONDS ceiling becomes derivable from the next board and should replace the
file count then. Until then a file count is monotone, available and honest about
being a proxy.

WHAT THIS DOES NOT DO. It does not decide which guards belong on the board. That
is the tier split -- a commit gate measured in minutes, an experiment gate run
once before a run, and the full suite on a schedule -- and it goes to the free
panel before it lands, per his standing rule that anything changing WHEN A LIVE
GATE REFUSES is reviewed regardless of size.
"""
from __future__ import annotations

import ast
import pathlib
import re
import json
import subprocess

#: ★ THE CEILING. NON-INCREASING BY CONSTRUCTION AND BY GUARD.
#: Founder ruling 2026-12-08. It is seeded at the board's size on that date so
#: the mechanism costs nothing to adopt and refuses the very next growth.
#: RAISING THIS NUMBER IS REFUSED by `check()` against the value at HEAD, so a
#: rise cannot land without rewriting history -- and the line names his ruling,
#: so a silent raise is a visible falsification of his words.
#:
#: ★ THE SEED IS 383 AND NOT 382, AND THE 1 EXTRA FILE IS THIS
#: MECHANISM'S OWN GUARD. `test_the_board_ceiling_only_falls_2026-12-08.py`
#: must be ON the board, because a guard the board does not run cannot
#: notice the hook's block being deleted -- `additive-standard`'s
#: symmetric half. So 383 is the LAST number this board will ever rise to;
#: from here it only falls.
#: ★ LOWERED 383 -> 373 ON 2026-12-08, AND THAT IS THE RATCHET SPENDING ITSELF
#: FOR THE FIRST TIME. 10 guard files moved to `QUARANTINE` below. His
#: instruction, verbatim: "3 I already agree to" -- item 3 of the agreed list,
#: de-board the most expensive files into a declared lane. Lowering the number
#: with the board is NOT optional: `low_water()` is `min(board, ceiling)`, so a
#: board of 373 under a ceiling of 383 leaves 10 recoverable slots and the
#: docstring's claim that headroom once given up cannot return would be false.
#: LOWERED 373 -> 371 ON 2026-12-10 with the 2 panel-archive guards entering the
#: lane below; `test_the_ceiling_fell_with_the_board` requires the two to move together.
BOARD_CEILING = 370

#: ★ THE QUARANTINE LANE -- "QUARANTINE, NEVER DELETE", P4 OF THE DEVELOPMENT
#: STANDARD, AND THE FIRST ROUTE *OFF* THIS BOARD THAT HAS EVER EXISTED.
#:
#: Measured 2026-12-08: across 99 commits touching `hooks/pre-commit` the board
#: rose 77 times and FELL 0 times, 4 -> 383; falls are 0 of 98 size-changing
#: transitions, Wilson [0.000000, 0.037720], Clopper-Pearson
#: [0.000000, 0.036942]. `check()` bounded GROWTH and offered no way DOWN, so
#: "move one to the suite" appeared in its own refusal message with no mechanism
#: behind it. This is that mechanism.
#:
#: ★ NOTHING IS DELETED AND NOTHING STOPS RUNNING. The full collection is a GLOB
#: -- `scripts/chunked_suite_2026-11-30.py` builds it from
#: `(REPO / "bench" / "tests").glob("test_*.py")` -- so a file removed from
#: `GUARDS` still runs there, every time. That is checked rather than asserted:
#: `quarantine_findings()` refuses a quarantined file that has stopped existing
#: or that the glob would not collect. The additive standard is satisfied WITHOUT
#: a removal measurement, because no capability is removed: the commit gate
#: simply stops paying for it on every single commit.
#:
#: ★ WHY THESE 10. From the per-guard durations table the chunked gate wrote on
#: 2026-12-08 -- the first such table this project has ever retained, 399 rows
#: over 75 files and 1424.37 s. 3 of 75 files hold HALF the measured time and
#: these 10 hold 0.807817 of it. Every one is BOOKKEEPING or GATE machinery: not
#: one of them guards the experiment harness, which is the only thing the board
#: exists to protect. The most expensive single file is 485.26 s = 0.3407 of the
#: whole run and it tests a marker vocabulary.
#:
#: ★ THE HONEST LIMIT OF THAT MEASUREMENT, STATED RATHER THAN BURIED. The table
#: covers the 97-guard LADDER, which is 75 of 383 board files = 0.195822. So
#: 0.807817 is a share of the MEASURED time, not of the whole board, and the
#: saving on a full board is bounded below by 1150.6 s with its share unknown
#: until a full board retains a table of its own.
QUARANTINE: dict[str, str] = {
    #: ★ F13's VERDICT, 2026-12-11, AND IT IS THE FIRST FILE QUARANTINED ON
    #: `fable`'s CRITERION RATHER THAN ON COST. His rule: a file whose verdict
    #: changes with NO CHANGE TO THE COMMITTED TREE leaves the commit tier,
    #: decided by a present/absent probe PER FILE and never moved wholesale.
    #:
    #: THE EVIDENCE, and every part of it was driven:
    #:   * 3 clean runs return 0, 0, 0 -- STABLE GREEN, so the flip below is not
    #:     flakiness. This control is why only 1 of 2 candidates was moved.
    #:   * 1 inert file written to the out-of-repo persistent-memory folder flips
    #:     it 0 -> 1. Nothing in the committed tree changed.
    #:   * The record already names it: it was 1 of the 4 runtime-subject guards
    #:     that refused the board of 2026-11-23, caused by a memory file written
    #:     at 21:59 while that board ran from 21:12.
    #:
    #: SO ITS VERDICT IS A FUNCTION OF A FOLDER OUTSIDE THE REPOSITORY, which
    #: holds 446 entries and is written on ordinary memory saves. On the commit
    #: board that is a spurious refusal waiting to happen, about 45 min of his
    #: machine each time.
    #:
    #: NOTHING STOPS RUNNING: the full collection is a GLOB, so it still runs
    #: there every time, and `quarantine_findings()` refuses a quarantined file
    #: that has stopped existing or that the glob would not collect.
    #:
    #: ONLY 1 OF 72 MOVED. 68 of 72 runtime-subject board files STAY, and the
    #: probe's own stated limit is that STAYS means its artefacts did not flip
    #: them -- not that their verdicts depend only on the committed tree.
    "bench/tests/test_recovery_memory_doc_repairs.py":
        "F13: verdict flips on a write to the OUT-OF-REPO memory folder with 0 "
        "change to the committed tree; 3 clean runs stable green; named in the "
        "record as 1 of the 4 guards that refused the 2026-11-23 board",
    "bench/tests/test_the_ds_kind_is_confined_to_his_annotations_2026-10-30.py":
        "485.26 s = 0.3407 of the measured gate, the single most expensive file; "
        "it tests the disc/ds/dis marker vocabulary, which is bookkeeping",
    "bench/tests/test_tonights_producers_are_reached_2026-11-08.py":
        "158.51 s = 0.1113; executes producers over the project record. The "
        "unreached-producer ratchet is satisfied by any file under bench/tests/, "
        "board or not, so nothing it protects is lost",
    "bench/tests/test_raising_an_entry_reaches_every_surface_2026-11-02.py":
        "139.60 s = 0.0980; walks the task list and the ticket store, which grow "
        "every session -- a linter's job done as a guard",
    "bench/tests/test_the_preflight_population_is_the_gates_2026-11-22.py":
        "75.83 s = 0.0532; tests the commit gate's own pre-flight, which is gate "
        "machinery rather than harness validity",
    "bench/tests/test_the_line_caps_were_never_his_2026-11-06.py":
        "73.33 s = 0.0515; reads his annotations and the note corpus, so it gets "
        "slower every session the record grows",
    "bench/tests/test_his_words_are_read_from_both_records_2026-11-03.py":
        "51.99 s = 0.0365; reads both annotation records end to end; bookkeeping",
    "bench/tests/test_the_refuted_rate_upper_bound_was_wrong_2026-11-09.py":
        "50.66 s = 0.0356; recomputes an archived rate over the registry; a "
        "measurement guard, not a harness guard",
    "bench/tests/test_the_note_ratchet_preflight_2026-11-01.py":
        "43.62 s = 0.0306; the note lint's own pre-flight, gate machinery",
    "bench/tests/test_what_the_commit_gate_runs_2026-11-01.py":
        "41.49 s = 0.0291; tests the commit gate itself -- testing the test "
        "infrastructure, the named anti-pattern that dominates when unchecked",
    "bench/tests/test_the_standing_goal_survives_compaction_2026-11-22.py":
        "30.34 s = 0.0213; reads the standing-goal document and the instruction "
        "files; documentation hygiene, which belongs in a linter",
    #: ★ THE 2 PANEL-ARCHIVE GUARDS, DE-BOARDED 2026-12-10 BY SEAT `fable`, JOINT
    #: ROUND `batch_the_gate_is_the_blocker_2026-12-10_joint`. Founder ruling of
    #: that date, verbatim: "The panel should have no impact on a commit. It is
    #: purely advisory!" Both files walk the LIVE `bench/logs/` archive through
    #: `scripts/mirror_panel_records_2026-09-11.py::rounds`, so a seat reply
    #: landing turns them red with no source change. Constructed, not inferred:
    #: with the 2 rounds of 2026-12-10 moved out of `bench/logs/` and everything
    #: else fixed, 54 of 54 archive-naming board files kept their outcome except
    #: exactly these 2, which went PASS -> FAIL when the rounds were put back.
    #: They still run in the full collection, which is where record preservation
    #: is owed; `TestNoCommitGateFileIsDecidedByThePanelArchive` keeps them off.
    "bench/tests/test_panel_records_are_preserved_2026-09-11.py":
        "its verdict is decided by the live bench/logs panel archive: a round "
        "dispatched after the last mirror run reddens it with no source change, "
        "and the founder ruled 2026-12-10 that a panel round never gates a commit",
    "bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py":
        "its verdict is decided by the live bench/logs panel archive: a round "
        "with 1 seat reply owes a FULL RECORD note that cannot exist before the "
        "round ends, and the founder ruled 2026-12-10 a round never gates a commit",
}


def lane_at_head(repo: pathlib.Path | None = None) -> set[str] | None:
    """The QUARANTINE keys as COMMITTED at HEAD, or None if HEAD cannot answer.

    Parsed with `ast`, never with a regex: the dict's values are multi-line
    implicit concatenations and a line-based reader would mis-split them.
    """
    r = repo or repo_root()
    try:
        t = subprocess.run(["git", "show", "HEAD:bench/board_budget.py"],
                           cwd=str(r), capture_output=True, text=True,
                           check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return None
    try:
        tree = ast.parse(t)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) \
                and node.target.id == "QUARANTINE" and node.value is not None:
            try:
                return set(ast.literal_eval(node.value))
            except (ValueError, SyntaxError):
                return None
        if isinstance(node, ast.Assign):
            for tg in node.targets:
                if isinstance(tg, ast.Name) and tg.id == "QUARANTINE":
                    try:
                        return set(ast.literal_eval(node.value))
                    except (ValueError, SyntaxError):
                        return None
    return None


def last_readable_lane(repo: pathlib.Path | None = None,
                       depth: int = 50) -> set[str] | None:
    """The QUARANTINE keys of the newest commit, within `depth` commits of HEAD
    touching this module, whose lane `ast` can read; None if there is none."""
    r = repo or repo_root()
    try:
        revs = subprocess.run(
            ["git", "log", f"-{depth}", "--format=%H", "HEAD", "--",
             "bench/board_budget.py"], cwd=str(r), capture_output=True,
            text=True, check=True).stdout.split()
    except (subprocess.CalledProcessError, OSError):
        return None
    for rev in revs:
        try:
            t = subprocess.run(["git", "show", f"{rev}:bench/board_budget.py"],
                               cwd=str(r), capture_output=True, text=True,
                               check=True).stdout
            tree = ast.parse(t)
        except (subprocess.CalledProcessError, OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if (isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
                    and node.target.id == "QUARANTINE" and node.value is not None) \
                    or (isinstance(node, ast.Assign) and any(
                        isinstance(tg, ast.Name) and tg.id == "QUARANTINE"
                        for tg in node.targets)):
                try:
                    got = ast.literal_eval(node.value)
                except (ValueError, SyntaxError):
                    break
                if isinstance(got, dict):
                    return set(got)
                break
    return None

def lane_ratchet_findings(repo: pathlib.Path | None = None) -> list[str]:
    """The lane may only GROW, unless a file has returned to the board.

    ★ WHY THIS EXISTS, AND IT WAS NOT FOUND BY A MUTATION. A z3 model of the
    lane and an exhaustive enumeration over all 18 states agreed on 2026-12-08
    that 1 coverage-losing state survives `quarantine_findings`: before=LANE,
    after=GONE -- a quarantined file deleted together with its own lane entry.
    `quarantine_findings` sees a deletion only while the ENTRY remains, so
    removing both in one commit is invisible to it. The board has a ratchet
    against regrowth and the lane had none against shrinkage, which made
    "quarantine, never delete" true only for as long as nobody edited the lane.
    Ticket pf:13ae32f1b033, the quarantine lane has no ratchet against its own
    shrinkage.

    ★ IT IS SELF-SEEDING, exactly as the board-size ratchet is. At the commit
    that introduces the lane, HEAD has no QUARANTINE at all, so `lane_at_head`
    returns None and nothing is owed. From the next commit the clause
    binds.

    ★ A DEPARTURE IS NOT FORBIDDEN, ONLY UNRECORDED DEPARTURE. A file may leave
    the lane by going back ON the board -- that is the one-in-one-out the
    ceiling already permits, and it loses no coverage.
    """
    r = repo or repo_root()
    head = lane_at_head(r)
    if head is None:
        #: ★ None HAS 3 CAUSES AND ONLY 2 OF THEM ARE SEEDING, COMPOSED
        #: 2026-12-09, JOINT ROUND 2. Seat `cc2` found it and delivered this
        #: clause; seat `fable` delivered `lane_literal_findings` and argued
        #: against this one because it also refuses the commit that REPAIRS a
        #: non-literal HEAD. Measured over 8 scratch-repository scenarios
        #: (`TestTheComposedRatchet`): the working-tree clause alone admits the
        #: deletion after 1 bypassed commit, this clause alone admits the
        #: board's own departures, and the 2 together admit neither. The
        #: repair commit is refused once and `CDSFL_BOARD_BUDGET_OK=1` is its
        #: stated escape -- a HEAD in that state was itself landed by a bypass.
        #: ★ 3-WAY, AND EACH ARM OWNS EXACTLY 1 OF THE 3 CASES.
        head = last_readable_lane(r)          # cc2 round 2: use HISTORY
        if head is None:
            if _head_declares(r, "bench/board_budget.py", "QUARANTINE"):
                return ["QUARANTINE at HEAD could not be read as a literal dict, so "
                        "no departure from the lane can be checked. REFUSING "
                        "rather than owing nothing. The commit that restores "
                        "the literal needs CDSFL_BOARD_BUDGET_OK=1, once."]
            return []                  # genuine FIRST landing of the lane
    now = set(QUARANTINE)
    declared = set(board_files(r))
    out: list[str] = []
    for rel in sorted(head - now):
        if rel in declared:
            continue                   # came back onto the board: legitimate
        out.append(
            f"{rel} LEFT THE QUARANTINE LANE without returning to the board. "
            f"The lane is the record that it still runs; removing the entry "
            f"removes the record, and a guard off the board with no lane entry "
            f"is a removal with no measurement behind it.")
    #: ★ THE BOARD'S OWN DEPARTURES, ADDED 2026-12-09 BY SEAT `fable`, JOINT
    #: ROUND `batch_board_ceiling_tier_gate_b215_2026-12-08`. The clause above
    #: guards the 10 files in the lane and nothing guarded the 373 on the board:
    #: a guard removed from `GUARDS` and deleted in ONE commit left no entry
    #: anywhere, and so did a lane file returned to the board in one commit and
    #: dropped from it in the next. The 18-state model had no BOARD -> GONE
    #: transition, so it could not report either. The property that closes all
    #: 3 routes is 1 invariant, not 2: (board at HEAD | lane at HEAD) must be a
    #: subset of (board now | lane now). The loop above is its lane half.
    head_board = board_names_at_head(r)
    if head_board is None and _head_has(r, "hooks/pre-commit"):
        #: ★ THE BOARD HALF KEEPS `_head_has` AND THE LANE HALF DOES NOT, AND
        #: THE ASYMMETRY IS THE POINT -- CORRECTED 2026-12-09 BY ITS OWN
        #: FALSIFIER, after this line was "repointed" to `_head_declares` for
        #: symmetry and that change ADMITTED A COVERAGE LOSS. Seat `fable`'s
        #: comment here read "the same 3-cause None, on the board half", and
        #: the causes are NOT the same, because the two symbols stand in
        #: different relations to their files:
        #:   LANE  -- `QUARANTINE` POST-DATES `bench/board_budget.py` (added
        #:            2026-12-08), so absent-at-HEAD is a GENUINE first
        #:            landing and must be allowed.
        #:   BOARD -- `GUARDS` is as old as `hooks/pre-commit`, so there is no
        #:            first-landing-of-GUARDS that is not also the first
        #:            landing of the hook. Absent-at-HEAD is CORRUPTION, which
        #:            is exactly what `s_delete_behind_an_unreadable_head_board`
        #:            builds by renaming `GUARDS="` to `GUARDS_X="` behind a
        #:            bypass. `_head_has` already separated those 2 cases
        #:            correctly and needed no change at all.
        #: Measured: repointing this 1 line moved the composed arm from 0 of 5
        #: coverage losses to 1 of 5, and only the producer saw it. The lesson
        #: `repoint every site or the comparison mixes scales` does NOT apply
        #: where the sites are not the same site.
        out.append("GUARDS at HEAD could not be read from hooks/pre-commit, so "
                   "no departure from the board can be checked. REFUSING rather "
                   "than owing nothing.")
    for rel in sorted((head_board or set()) - declared - now):
        out.append(
            f"{rel} LEFT THE BOARD without entering the QUARANTINE lane. "
            f"De-boarding is allowed and costs 1 lane entry with its reason; "
            f"an unrecorded departure is how a guard is deleted with no "
            f"measurement behind it.")
    return out


def _head_has(repo: pathlib.Path, rel: str) -> bool:
    """True iff git answers AND `rel` exists at HEAD. False is the seeding case."""
    try:
        subprocess.run(["git", "cat-file", "-e", f"HEAD:{rel}"], cwd=str(repo),
                       capture_output=True, check=True)
    except (subprocess.CalledProcessError, OSError):
        return False
    return True


def _head_declares(repo: pathlib.Path, rel: str, name: str) -> bool | None:
    """Does HEAD's copy of `rel` DECLARE `name`? None iff HEAD has no `rel`.

    ★ WHY THIS EXISTS: THE 3rd CAUSE OF `None` WAS NAMED AND NOT SEPARATED.
    `lane_ratchet_findings` above says in as many words that `None` HAS 3
    CAUSES AND ONLY 2 OF THEM ARE SEEDING, and then discriminated with
    `_head_has(rel)`, which answers only whether the FILE is at HEAD. The 3rd
    cause -- the file IS at HEAD and the SYMBOL is absent -- therefore landed in
    the refusing branch. Found 2026-12-09 by CC1 when the composed module from
    joint round 2 was TESTED in this tree before adoption, which is the standing
    rule that a panel's proposal is a hypothesis: `lane_ratchet_findings(REPO)`
    refused the REAL tree, saying `QUARANTINE at HEAD could not be read as a
    literal dict` when HEAD declares `QUARANTINE` exactly **0** times. So the
    ratchet refused the very commit that CREATES the lane it guards, and the
    stated reason was false -- the shape recorded as `a fail-safe must not be
    recorded as a fact`. Seat `cc2` delivered `_lane_from_source` and seat
    `fable` declined it; this is the case neither seat's scenario set covered,
    and cc2's declined piece is what closes it.

    IT PARSES RATHER THAN GREPS where the source is Python, so a mention of the
    name in a docstring or a comment is not a declaration -- the identical
    defect `the development standard`'s own `_path_is_invoked` carried, where a
    path NAMED in a docstring counted as a path INVOKED. A `.py` that does not
    parse at HEAD returns True, because unparseable-at-HEAD is the genuine
    hazard this refuses for. For a shell file the declaration IS textual, so the
    anchored assignment is the only available predicate and is used as such.
    """
    try:
        blob = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=str(repo),
                              capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return None                    # no git, or `rel` is not at HEAD at all
    if not rel.endswith(".py"):
        return bool(re.search(rf'^{re.escape(name)}="', blob, re.M))
    try:
        tree = ast.parse(blob)
    except SyntaxError:
        return True                    # present and unreadable: the real hazard
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and \
                getattr(node.target, "id", "") == name:
            return True
        if isinstance(node, ast.Assign) and any(
                getattr(t, "id", "") == name for t in node.targets):
            return True
    return False


def _head_board_entries(repo: pathlib.Path | None = None) -> list[str] | None:
    """The board's declared entries AS COMMITTED AT HEAD, or None if unreadable.

    ★ THE SINGLE HEAD READER, 2026-12-09, ticket pf:b7d6bdb3c970 (the HEAD board
    reader existing in 3 copies). `board_names_at_head`, `board_at_head` and
    `seed_file_is_new_at_head` each carried a BYTE-IDENTICAL `git show` plus
    `_GUARDS` body. 2 of the 3 were identical down to the `return None`, so the
    mutation `the board reader reads the TREE, not HEAD` resolved n=2 in
    `scripts/the_board_ceiling_mutations_2026-12-08.py` and the harness reported
    it [UNRESOLVED] -- it TESTED NOTHING. De-duplicating restores the anchor by
    construction rather than by widening the anchor, which would have left the
    duplication in place. It is also the `do not re-derive a population a helper
    defines` failure this repository has already paid for twice in this very
    module: `board_files()` answers 373 here, 375 in
    `scripts/chunked_board_2026-11-30.py` and 384 in
    `scripts/cy_resume_2026-12-01.py` (pf:81726586134b).

    ★ A LIST AND NOT A SET, AND THAT IS NOT A STYLE CHOICE. `board_at_head`
    counted a LIST while `board_names_at_head` built a SET, so a board
    declaring one path twice gave 2 and 1. The ratchet compares
    `len(board_files(r))` -- also a list -- against `board_at_head`, so
    returning a set here would shrink `head_n` on a duplicated entry and the
    ratchet would report GROWTH that never happened. z3 returns sat for exactly
    that disagreement at k=2, d=1, and an exhaustive enumeration over 468
    concrete cases finds 57 divergences for the set form against 0 for this
    one. Callers re-apply their own collapse.

    ★ 3 RETURN STATES, NOT 2, and the middle one is why the collapse is NOT
    done here: None means UNREADABLE (git unreachable, or the path or the
    declaration absent at HEAD); [] means READ AND EMPTY. Collapsing [] to None
    here would flip `seed_file_is_new_at_head` from True to False on an empty
    readable board -- the first divergence the enumeration found.
    """
    r = repo or repo_root()
    try:
        t = subprocess.run(["git", "show", "HEAD:hooks/pre-commit"],
                           cwd=str(r), capture_output=True, text=True,
                           check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return None
    m = _GUARDS.search(t)
    if not m:
        return None
    return [x.strip() for x in m.group(1).split() if x.strip()]


def board_names_at_head(repo: pathlib.Path | None = None) -> set[str] | None:
    """The board's declared NAMES at HEAD, or None if HEAD has no readable hook.

    `board_at_head` answers the COUNT, which cannot tell a swap from a no-op.
    Both read `_head_board_entries`, which is the ONLY HEAD reader here.
    """
    entries = _head_board_entries(repo)
    if entries is None:
        return None
    #: EMPTY reads as None, as it did before the reader was extracted: an
    #: unparseable board must not present as a board with no guards.
    return set(entries) or None


def lane_literal_findings(repo: pathlib.Path | None = None) -> list[str]:
    """`QUARANTINE` in the WORKING TREE must be a literal `ast` can evaluate.

    ★ WHY, 2026-12-09, seat `fable`. `lane_at_head` returns None for 3 different
    causes -- git unreachable, the name absent, and the name present but NOT A
    LITERAL -- and `lane_ratchet_findings` answers [] on all 3. So a commit that
    rewrites the dict as `dict(...)` or `{**_A}` with the same keys passes (the
    runtime keys are unchanged), and from the NEXT commit HEAD is unreadable and
    every entry may leave unrecorded. Refusing the non-literal in the tree stops
    it at the first of the 2 commits, where no deadlock is possible.

    ★ CORRECTED IN JOINT ROUND 2, 2026-12-09. This docstring argued that
    refusing on an unreadable HEAD "instead" would also refuse the commit that
    repairs it, and stopped there. Seat `cc2` delivered exactly that refusal,
    and the 2 were measured together: this clause alone ADMITS a deletion
    folded into the repair of a HEAD that a bypass made non-literal. So both
    clauses are kept, the repair commit is refused once, and its escape is
    CDSFL_BOARD_BUDGET_OK=1. Producer:
    `scripts/does_the_composed_lane_ratchet_dominate_2026-12-09.py`.
    """
    r = repo or repo_root()
    path = r / "bench" / "board_budget.py"
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError) as exc:
        return [f"bench/board_budget.py could not be parsed "
                f"({type(exc).__name__}), so the lane at the next HEAD would be "
                f"unreadable and the lane ratchet would stop binding"]
    values = []
    for node in ast.walk(tree):
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) \
                and node.target.id == "QUARANTINE" and node.value is not None:
            values.append(node.value)
        elif isinstance(node, ast.Assign) and any(
                isinstance(tg, ast.Name) and tg.id == "QUARANTINE"
                for tg in node.targets):
            values.append(node.value)
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) \
                and node.target.id == "QUARANTINE":
            values.append(None)
    out: list[str] = []
    if len(values) > 1:
        out.append(f"QUARANTINE is bound {len(values)} times; `lane_at_head` "
                   f"reads the first binding it walks, so the lane it compares "
                   f"is not necessarily the lane that runs")
    for v in values:
        try:
            if v is None or not isinstance(ast.literal_eval(v), dict):
                raise ValueError
        except (ValueError, SyntaxError):
            out.append("QUARANTINE is not a literal dict, so `lane_at_head` "
                       "will answer None from the next commit on and the lane "
                       "ratchet will stop binding. Write the entries out.")
    return out


def lane_check(repo: pathlib.Path | None = None) -> tuple[bool, str]:
    """(may this commit land, why not) for the LANE. Called by `main()`.

    ★ THIS IS THE WIRING, 2026-12-09, seat `fable`. `quarantine_findings` and
    `lane_ratchet_findings` had 0 callers outside
    `test_the_board_ceiling_only_falls_2026-12-08.py`. Between milestones the
    commit gate runs only the DIFF-DERIVED guards, so the lane bound a commit
    only when the ladder happened to select that one file -- and after the
    commit HEAD equals the tree, so the ratchet compares a thing with itself in
    every later suite run. `low_water` was the same defect in this module 1 day
    earlier: a property read by no deciding path. The hook calls `main()` on
    EVERY commit, before any tier is chosen, so this is the path that binds.
    """
    r = repo or repo_root()
    #: `smoke_findings` rides here for the same reason: its only caller was a
    #: test that the tier it describes may or may not select.
    found = (lane_literal_findings(r) + quarantine_findings(r)
             + lane_ratchet_findings(r) + smoke_findings(r))
    if found:
        return False, ("THE QUARANTINE LANE REFUSES: " + " | ".join(found))
    return True, f"lane {len(QUARANTINE)} file(s), every one still collected"



#: ★ 7d's CHEAP ROUTE, 2026-12-11. The hole `fable` named is real: once the
#: full-collection record is GREEN and then ages by 1 commit,
#: `suite_record.validity_refusal()` returns None and a quarantined guard's
#: fault can reach a result. But closing it with the full-collection route ALONE
#: would refuse EVERY experiment start until a 4.77 h run lands -- which is why
#: `fable` declined to wire it, in its own words: "Calling launch_precondition()
#: from those start sites makes every experiment start require a suite record at
#: HEAD, at 4.77 h per start."
#:
#: MEASURED, WHICH IS WHAT `composability-requires-a-measurement` DEMANDS BEFORE
#: 2 ROUTES MAY BE COMPOSED: the full collection is 17172.0 s over 1016 files;
#: the lane is 1150.63 s over the 10 of 12 entries carrying a recorded cost,
#: 12.4367x (14.9240x is the UPPER BOUND: it sums only the 10 of 12 lane files that carry a recorded cost) cheaper by time and 84.6667x by file count. SymPy and mpmath agree
#: on the sum to 1.12e-10. So the lane route closes the SAME hole at a small
#: fraction of the cost, and the composition is justified by measurement rather
#: than by preference.
#: ★ NAMED, 2026-12-11, BECAUSE ITS ABSENCE KILLED THE CHEAP ROUTE SILENTLY.
#: `lane_record_state` read `cwd=str(REPO)` and this module defines no `REPO`,
#: so the head-reading branch raised NameError, the bare `except` swallowed it,
#: and the function answered "HEAD could not be read" every time -- meaning the
#: 12.4367x (14.9240x is the UPPER BOUND: it sums only the 10 of 12 lane files that carry a recorded cost) cheaper lane route NEVER fired and every start would have needed the
#: full-collection record. Found by the `cc2` seat, round
#: `batch_the_board_and_the_25_2026-12-11_joint`, severity CRITICAL, and
#: reproduced here before accepting it.
#:
#: MY OWN TEST COULD NOT HAVE CAUGHT IT: it passed `head=` explicitly, so the
#: no-argument branch the caller uses was never exercised. That is the 4th
#: `the passing input cannot test a defence` of this batch.
BOARD_BUDGET_REPO = pathlib.Path(__file__).resolve().parents[1]
LANE_RECORD = BOARD_BUDGET_REPO / "resources" / "lane_record.json"

#: ★ THE BOARD'S OWN RECORD, 2026-12-23. Until now a green board left no trace a
#: start check could read, so every start asked for a full-suite record. The founder
#: approved the other route that day: a clean board PLUS the lane is enough to start an
#: experiment. IT IS NOT THE SUITE RECORD AND NEVER STANDS IN FOR ONE: separate file,
#: separate writer, separate reader, and `suite_record.validity_refusal` names the 2
#: routes apart (his ruling of 2026-12-09, no alias in either direction).
#: Untracked on purpose: it speaks for this machine's files, not for a commit.
BOARD_RECORD = BOARD_BUDGET_REPO / ".cdsfl_tmp" / "board_record.json"

#: What a release does NOT depend on. 3 kinds, and everything else counts:
#: written by the tests; written BY a run (counting them would make a run cancel its
#: own release); written ABOUT a run, and imported by nothing a run can reach.
HARNESS_EXCLUDE = (
    ".cdsfl_tmp/", "bench/tickets/", ".pytest_cache/",
    "bench/logs/", "bench/fingerprints/", "bench/state/",
    "experimental_notes/", "docs/", "resources/",
)


def harness_digest(repo: pathlib.Path | None = None) -> str | None:
    """sha256 naming the CONTENT an experiment runs on, or None if git cannot say.

    BY CONTENT, NOT BY COMMIT. The board runs before its commit exists, so a record
    keyed on HEAD is stale the moment the work it certifies lands, and a record keyed
    on HEAD also still matches after an uncommitted edit. This value is the same
    before and after the commit and moves on any edit, new file, deletion or lost
    executable bit. Measured 2026-12-23: 2,711 files in about 0.4 s.
    """
    import hashlib
    import os
    root = pathlib.Path(repo) if repo is not None else BOARD_BUDGET_REPO
    try:
        r = subprocess.run(["git", "ls-files", "-z", "-c", "-o",
                            "--exclude-standard"], cwd=str(root),
                           capture_output=True)
    except OSError:
        return None
    if r.returncode != 0 or not r.stdout:
        return None
    acc = hashlib.sha256()
    for rel in sorted({n for n in os.fsdecode(r.stdout).split("\0") if n}):
        if rel.startswith(HARNESS_EXCLUDE):
            continue
        f = root / rel
        if f.is_symlink():
            kind, body = "link", os.fsencode(os.readlink(f))
        elif f.is_file():
            kind = "exec" if os.access(f, os.X_OK) else "file"
            body = f.read_bytes()
        else:
            continue                    # tracked and deleted: its absence is the change
        acc.update(os.fsencode(f"{rel}\0{kind}\0{hashlib.sha256(body).hexdigest()}\n"))
    return acc.hexdigest()


def record_board(files, *, passed: int, failed: int, exit_code: int,
                 seconds: float | None = None, out=None) -> dict:
    """Write what the board just did. Called by the chunked runner, never by hand.

    The old record goes FIRST, so a write that fails leaves none and never leaves the
    earlier verdict standing.
    """
    import time
    rec = pathlib.Path(out) if out is not None else BOARD_RECORD
    rec.unlink(missing_ok=True)
    digest = harness_digest()
    if digest is None:
        raise RuntimeError("git could not list the files, so a board record could "
                           "not say what it tested; none was written")
    state = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "population": "board", "harness": digest,
        "exit_code": exit_code, "passed": passed, "failed": failed,
        "seconds": seconds, "files": list(files),
    }
    rec.parent.mkdir(parents=True, exist_ok=True)
    rec.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return state


def board_record_state(path=None) -> tuple:
    """(ok, why): did the whole board pass on the files that are here NOW?

    FAILS CLOSED on every path: absent, unreadable, red, nothing passed, different
    content, or a population that misses a file the board declares today.
    """
    rec = pathlib.Path(path) if path is not None else BOARD_RECORD
    if not rec.is_file():
        return False, f"no board record at {rec}"
    try:
        st = json.loads(rec.read_text(encoding="utf-8"))
        covered = set(st["files"])
        code, passed = st["exit_code"], st["passed"]
    except Exception as exc:                                       # noqa: BLE001
        return False, f"the board record is unreadable: {type(exc).__name__}"
    if code != 0:
        return False, (f"the last board was not green: exit code {code!r}, "
                       f"{st.get('failed', '?')} failed")
    if not isinstance(passed, int) or passed < 1:
        return False, "the board record shows 0 tests passed, so nothing ran"
    now = harness_digest()
    if now is None:
        return False, "git could not list the files, so nothing can be matched"
    if st.get("harness") != now:
        return False, (f"the board of {st.get('when')} ran on different files; "
                       f"something it tests has changed since")
    declared = board_files()
    missing = [f for f in declared if f not in covered]
    if missing or not declared:
        return False, (f"the board record misses {len(missing)} of "
                       f"{len(declared)} declared file(s): {missing[:3]}")
    return True, (f"the board passed on these exact files: {passed} passed over "
                  f"{len(covered)} file(s), {st.get('when')}")


def board_and_lane_state() -> tuple:
    """(ok, why): route 2 of `suite_record.validity_refusal`, his approval 2026-12-23.

    3 conditions, each answered by ITS OWN record: the board passed here, the lane
    passed here, and the lane is honest (every file in it exists and is collected).
    """
    faults = [why for ok, why in (board_record_state(), lane_record_state(),
                                  lane_check()) if not ok]
    if faults:
        return False, "; ".join(faults)
    return True, "the board and the quarantine lane both passed on these exact files"


def lane_record_state(path=None, head=None) -> tuple:
    """(ok, why) -- did the quarantine lane pass, at HEAD, in its own right?

    FAILS CLOSED on every path: absent, unreadable, non-zero exit, a commit that
    is not HEAD, or a population that does not cover the live lane.
    """
    import json
    import subprocess

    rec = pathlib.Path(path) if path is not None else LANE_RECORD
    if not rec.is_file():
        return False, f"no lane record at {rec}"
    try:
        st = json.loads(rec.read_text(encoding="utf-8"))
    except Exception as exc:                                       # noqa: BLE001
        return False, f"the lane record is unreadable: {type(exc).__name__}"
    if st.get("exit_code") != 0:
        return False, (f"the lane record is not green: exit code "
                       f"{st.get('exit_code')!r}, {st.get('failed', '?')} failed")
    #: ★ EXIT 0 IS NOT THE SAME AS "THE LANE RAN". pytest EXITS 0 WHEN EVERY
    #: TEST SKIPS, so a lane in which nothing executed read as a clean lane --
    #: `fable`'s finding in the blind round of 2026-12-11, reproduced here
    #: before adoption. A record written before the count existed carries no
    #: `passed` key and is read as UNKNOWN rather than as 0, because an older
    #: record must not retroactively fail; -1 means the writer could find no
    #: summary line at all.
    _passed = st.get("passed", -1)
    if isinstance(_passed, int) and _passed == 0:
        return False, ("the lane record is exit 0 with 0 tests passed, so "
                       "nothing in the lane actually ran -- pytest exits 0 "
                       "when every test skips")
    #: ★ A RECORD THAT NAMES ITS CONTENT IS MATCHED ON CONTENT, 2026-12-23. The commit
    #: rule below refused a lane that had just passed as soon as its own work was
    #: committed, and accepted 1 recorded clean at HEAD after a later uncommitted edit.
    #: `harness_digest` gets both right. A record without the stamp keeps the old rule.
    where = "at HEAD"
    if "harness" in st:
        now = harness_digest()
        if now is None or st["harness"] != now:
            return False, ("the files could not be listed by git" if now is None else
                           f"the lane of {st.get('when')} ran on different files; "
                           f"something it tests has changed since")
        where = "on these exact files"
    else:
        if head is None:
            try:
                head = subprocess.run(["git", "rev-parse", "HEAD"],
                                      cwd=str(BOARD_BUDGET_REPO),
                                      capture_output=True, text=True,
                                      check=True).stdout.strip()
            except Exception as exc:                               # noqa: BLE001
                return False, f"HEAD could not be read: {type(exc).__name__}"
        if (st.get("commit") or "")[:12] != (head or "")[:12]:
            return False, (f"the lane record is at {str(st.get('commit'))[:12]}, "
                           f"HEAD is {str(head)[:12]}")
        #: ★ `cc2`'s 3rd finding, adopted: a HEAD sha does NOT name the tested
        #: content when the tree is dirty, so a lane record claiming HEAD while the
        #: tree has moved is evidence of nothing. The recorder stamps `tree_clean`
        #: and this refuses without it.
        if st.get("tree_clean") is not True:
            return False, ("the lane record does not assert a clean tree, so its "
                           "commit sha does not name the content that was run")
    covered = set(st.get("files") or ())
    missing = [f for f in QUARANTINE if f not in covered]
    if missing:
        return False, (f"the lane record covers {len(covered)} file(s) and "
                       f"misses {len(missing)} currently in the lane: "
                       f"{missing[:3]}")
    return True, (f"the lane passed {where} over {len(covered)} file(s)")


def _passed_count(tail: str) -> int:
    """How many tests actually PASSED, from pytest's own summary line.

    `fable` found that an all-skipped lane exits 0 and was read as a pass. A
    count is parsed rather than inferred, and 3 spellings are accepted because
    pytest has used all 3. Returns -1 when no summary line is present at all,
    which the reader treats as UNKNOWN rather than as 0 -- an older record
    carries no count and must not retroactively fail.
    """
    import re
    for pat in (r"(\d+) passed", r"passed=(\d+)"):
        m = re.search(pat, tail)
        if m:
            return int(m.group(1))
    #: ★ A SUMMARY THAT EXISTS BUT NAMES NO PASSES MEANS 0, NOT UNKNOWN.
    #: The first version returned -1 here and the all-skipped case -- the very
    #: case this counter was written for -- came back UNKNOWN and was therefore
    #: ACCEPTED. Caught by driving it on `fable`'s own observed string,
    #: "1 skipped in 0.10s", immediately after writing it. A fix that cannot
    #: answer its own motivating input is not a fix.
    if re.search(r"\b(\d+) (skipped|failed|error|errors|xfailed|deselected)\b", tail) \
            or re.search(r"\bno tests ran\b", tail):
        return 0
    return -1


def record_lane(files=None, out=None) -> dict:
    """Run the quarantine lane and WRITE its record. Returns the record.

    ★ `cc2`'s 2nd CRITICAL finding, adopted: before this, NOTHING wrote
    `resources/lane_record.json`, so the cheap route of `launch_precondition`
    was satisfiable only by a hand-written file -- an addition nothing reaches,
    which `additive-standard`'s symmetric half forbids. The reader existed and
    the writer did not.

    IT STAMPS `tree_clean` BECAUSE A SHA IS NOT CONTENT. `git status
    --porcelain` deciding it, with the record's own generated paths excluded by
    the same names the panel's churn bound uses, so a log line cannot make the
    tree look dirty.

    IT IS NOT CALLED FROM ANY GATE. It is an operator step, deliberately: a gate
    that ran the lane to satisfy itself would be paying the cost it exists to
    avoid.
    """
    import json
    import subprocess
    import sys
    import time

    sel = list(files if files is not None else QUARANTINE)
    rec = pathlib.Path(out) if out is not None else LANE_RECORD
    t0 = time.time()
    if not sel:
        #: ★ AN EMPTY SELECTION RUNS pytest WITH NO PATHS, which collects this
        #: repository's DEFAULT population -- the whole suite. `cc2` found it in
        #: the blind round of 2026-12-11. A writer for a 12-file lane must never
        #: be able to launch a 4.77 h run by being handed an empty list.
        raise ValueError(
            "record_lane was given an EMPTY file selection; pytest with no "
            "paths collects the default population, which is the full "
            "collection, not the 12-file lane")
    _hp = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(BOARD_BUDGET_REPO),
                         capture_output=True, text=True)
    #: ★ FAIL CLOSED ON GIT. `cc2`'s CRITICAL finding, REPRODUCED: when
    #: `git status` failed its output was empty, the filter found nothing dirty,
    #: and the record stamped `tree_clean: True` -- certifying a tree nobody
    #: had checked. A record that cannot establish cleanliness must REFUSE to
    #: claim it, which is the opposite polarity from `_sandbox_visible_set`'s
    #: deliberate fail-open: there, an empty answer blocks a panel dispatch and
    #: costs nothing; here, an empty answer RELEASES a milestone launch.
    _sp = subprocess.run(["git", "status", "--porcelain"],
                         cwd=str(BOARD_BUDGET_REPO), capture_output=True, text=True)
    if _hp.returncode != 0 or _sp.returncode != 0:
        raise RuntimeError(
            "git could not be reached, so this record cannot establish whether "
            "the tree is clean; refusing to write a record that would claim it "
            f"(rev-parse rc={_hp.returncode}, status rc={_sp.returncode})")
    head = _hp.stdout.strip()
    #: ★ `bench/logs/` IS NO LONGER EXCLUDED, and that is a deliberate
    #: divergence from the panel churn bound's exclusion list. 3 of the 12 lane
    #: files READ `bench/logs` -- test_the_refuted_rate_upper_bound_was_wrong,
    #: test_panel_records_are_preserved and test_panel_rounds_have_a_full_record
    #: -- so a change there is exactly what can flip a lane verdict. This
    #: matches `scripts/suite_record.py:SOURCE_EXCLUDE`, which deliberately
    #: omits that path on `cc2`'s finding of 2026-12-06. Most of the tree under
    #: it is gitignored anyway, so only TRACKED changes there can show up.
    dirty = [ln for ln in _sp.stdout.splitlines()
             if ln.strip() and not any(
                 x in ln for x in (".cdsfl_tmp/", "bench/tickets/",
                                   "resources/lane_record.json", ".pytest_cache/"))]
    before = harness_digest()
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header",
                        "-p", "no:cacheprovider", *sel],
                       cwd=str(BOARD_BUDGET_REPO), capture_output=True, text=True)
    after = harness_digest()
    state = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "commit": head,
        #: Only when the files held still: an edit during the run belongs to no test.
        "harness": after if before == after else "CHANGED-WHILE-IT-RAN",
        "tree_clean": not dirty,
        "dirty_paths": len(dirty),
        "exit_code": r.returncode,
        #: ★ A PASSED COUNT, because pytest EXITS 0 WHEN EVERYTHING SKIPS.
        #: `fable`'s finding in the blind round of 2026-12-11, reproduced: a
        #: record of exit 0 with no test having run read as a clean lane.
        "passed": _passed_count(r.stdout or ""),
        "files": sel,
        "seconds": round(time.time() - t0, 2),
        "tail": (r.stdout or "")[-400:],
    }
    rec.parent.mkdir(parents=True, exist_ok=True)
    rec.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return state


def launch_precondition(record_population: list | None = None,
                        state_reader=None) -> tuple:
    """(ok, why) -- may a milestone experiment start over a quarantined board?

    7a OF THE 2026-12-10 BATCH, AND IT IS THE PANEL'S OWN ORDERING, NOT MINE.
    Both free seats of round `batch_the_gate_is_the_blocker_2026-12-10`
    independently put this step FIRST, before any further quarantine.
      `cc2`: "Make 'milestone lane green at HEAD' a conjunct of the B20 launch
      predicate. This adds a condition; it weakens nothing."
      `fable`: "Step 3 is the control: a wrong quarantine then delays detection
      from commit to launch, never past it. I did not check whether the launch
      predicate already requires this."

    IT DID NOT. Measured 2026-12-10: 0 references to the quarantine lane in any
    start-side check, and the freeze script that would sequence a milestone run
    -- named in entry B291 -- is ABSENT from the tree, drafted and uncommitted.
    So the condition had nowhere to attach and the quarantine of 2026-12-10
    landed without it. z3 returns `sat` for a quarantined fault reaching a
    milestone result under that state and `unsat` with this conjunct in force;
    the `unsat` is near-tautological, so the content is that the `sat` state was
    REACHABLE.

    WHY IT IS NOT IN THE COMMIT GATE. A quarantined guard is removed from the
    per-commit board ON PURPOSE -- that is what the lane is for. Putting this in
    `check()` would make every commit wait on a full-collection record and
    reinstate the cost the lane exists to remove. It belongs on the milestone
    path, which is where a wrong quarantine actually becomes expensive.

    THE 3 CONJUNCTS, and the 3rd is the one a reader would omit:
      1. the full-collection record is GREEN;
      2. the lane is honest -- every quarantined file still exists and is still
         collected, which is `lane_check()`;
      3. the recorded population ACTUALLY CONTAINED the quarantined files. A
         green record that excluded them proves nothing about them, and that is
         exactly the hole quarantining opens. It holds by construction today
         because the record covers the whole collection, so it is CHECKED rather
         than assumed -- `a guard can pin the defect as current behaviour`.
    """
    import importlib.util
    import pathlib as _pl

    _sr = _pl.Path(__file__).resolve().parents[1] / "scripts" / "suite_record.py"
    if not _sr.is_file():
        return False, f"the record reader is absent at {_sr}"
    _spec = importlib.util.spec_from_file_location("_sr_for_precondition", _sr)
    _m = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_m)

    #: ★ A SEAM, AND ITS FIRST REVERSION PROVED IT NECESSARY. Without it the
    #: record conjunct fires FIRST on today's RED record, so a test of the
    #: POPULATION conjunct passes whether that conjunct exists or not --
    #: `a falsifier on a satisfied precondition proves nothing`. Driving the
    #: population check out of the function left the suite GREEN until this
    #: parameter let a test reach past the record.
    #: ★ THE RECORD IS CHECKED FIRST, AND THE ORDER WAS WRONG UNTIL 2026-12-11.
    #: The lane route used to run BEFORE this conjunct, so on the `verify()`
    #: path an honest lane at HEAD could satisfy the control while the
    #: full-collection record was RED -- and a RED record means the harness
    #: itself is unverified, which no amount of lane evidence answers. The
    #: `fable` seat found it in round `batch_the_board_and_the_25_2026-12-11_joint`
    #: and noted it was latent behind the NameError and unreachable through
    #: `validity_refusal`, which refuses on a RED record first. It is live on
    #: the verify path, so it is reordered rather than argued away.
    state, why = (state_reader or _m.validity_state)()
    if state != "GREEN":
        return False, (f"the full-collection record is {state} -- {why}. A "
                       f"quarantined guard runs only in that collection, so "
                       f"starting over it would carry an unchecked lane")

    ok, lane_why = lane_check()
    if not ok:
        return False, f"the quarantine lane is not honest: {lane_why}"

    #: ★ CONJUNCT 3, REPAIRED 2026-12-10 AFTER BOTH FREE SEATS SHOWED IT WAS
    #: DEAD. The first version asked `_m.recorded_population()`, and
    #: `scripts/suite_record.py` DOES NOT DEFINE THAT FUNCTION -- so `pop`
    #: stayed None, the check was skipped, and the function returned True.
    #: Driven here before repairing: with GREEN stubbed and no population
    #: argument it answered `ok=True`. My own 2 tests missed it because BOTH
    #: passed `record_population=` explicitly, so the no-argument path that
    #: `verify()` actually uses was never exercised -- `the passing input
    #: cannot test a defence`, inside my own falsifier.
    #:
    #: THE RECORD CARRIES NO FILE LIST, so the population fact it DOES carry is
    #: its declared SCOPE, read by `population_of` from the recorded command.
    #: `suite` scope plus an honest lane implies the lane ran, because
    #: `quarantine_findings` already proves every lane file is collected by the
    #: `bench/tests/test_*.py` glob. A `board` scope excludes the lane BY
    #: CONSTRUCTION, which is the hole: a green board sweep would have released
    #: a milestone over an unchecked lane. Both seats found this independently.
    #: ★ 7d's CHEAP ROUTE, tried AFTER the record is known GREEN. An honest lane
    #: that passed at HEAD in its own right answers the SCOPE and STALENESS
    #: conjuncts below without a 4.77 h full-collection run at HEAD. It cannot
    #: substitute for the GREEN conjunct above, which is the correction of
    #: 2026-12-11.
    _lane_ok, _lane_why = lane_record_state()
    #: ★★★ THE LANE ROUTE MAY NOT RELEASE A LAUNCH OVER A NON-SUITE RECORD.
    #: `fable`'s CRITICAL finding in the blind round
    #: `batch_the_25_and_the_gate_2026-12-11_blind`, REPRODUCED here before
    #: adoption: with a GREEN record of scope "board" and an honest lane,
    #: `launch_precondition` returned True -- so **633 of 1016** test files were
    #: in no record at all and the launch was released anyway.
    #:
    #: THIS IS HIS OWN `board-is-not-the-suite` RULING OF 2026-12-09 BROKEN IN
    #: LIVE CODE, clause 1: "No constant, function, field, flag or sentence may
    #: make a board result satisfy a requirement written for the suite." The
    #: route I added as 7d short-circuited conjuncts 2 to 4, and the scope
    #: conjunct is conjunct 3 -- so the alias he refused arrived as a
    #: CONTROL-FLOW alias rather than as a constant, which is why grepping for
    #: `REQUIRED_POPULATION` would never have found it.
    #:
    #: THE FIX FALLS THROUGH rather than returning its own refusal, so the
    #: existing scope message is reused and there is 1 sentence for 1 defect.
    if _lane_ok and record_population is None and _record_scope(_m) != "suite":
        _lane_ok = False
    if _lane_ok:
        _hon, _hw = lane_check()
        if _hon:
            return True, f"record GREEN; {_lane_why}, and the lane is honest"
        return False, f"the quarantine lane is not honest: {_hw}"

    pop = record_population
    if pop is not None:
        missing = [f for f in QUARANTINE if f not in set(pop)]
        if missing:
            return False, (f"{len(missing)} quarantined file(s) are NOT in the "
                           f"recorded population, so the green record says "
                           f"nothing about them: {missing[:3]}")
        scope_note = f", all in a population of {len(pop)}"
    else:
        scope = _record_scope(_m)
        if scope != "suite":
            return False, (f"the green record covers {scope!r}, not the full "
                           f"collection. A quarantined guard runs ONLY in the "
                           f"full collection, so this record says nothing "
                           f"about the {len(QUARANTINE)} file(s) in the lane")
        scope_note = ", record scope is the full collection"

    #: ★ CONJUNCT 4, ADDED BY BOTH SEATS INDEPENDENTLY: the record is about the files
    #: here now. `validity_state` returns GREEN on `exit_code == 0` however old it is. A
    #: quarantined guard runs only in the full collection, so a record from before a
    #: change says nothing about the lane. Asked of the CONTENT since 2026-12-23, not of
    #: HEAD: saving the suite's own record moves HEAD, so no saved record was ever at it.
    if _m.tested_files_changed_since_the_suite(HARNESS_EXCLUDE):
        return False, "the green record is STALE -- a file it tested has changed since"

    return True, (f"record GREEN on these files, lane honest at {len(QUARANTINE)} "
                  f"file(s){scope_note}")


def _record_scope(sr_module) -> str:
    """The recorded run's declared population, or 'unknown'. Fails CLOSED.

    Reads the record's own `command` through `suite_record.population_of`, which
    answers 'suite' for the canonical full command and 'board' for a chunked
    board sweep -- both driven 2026-12-10. Any failure returns 'unknown', which
    is not 'suite', so the caller refuses.
    """
    try:
        import json
        rec = sr_module.RECORD
        if not rec.is_file():
            return "unknown"
        state = json.loads(rec.read_text(encoding="utf-8"))
        cmd = state.get("command") or state.get("CDSFL_RUN_COMMAND") or ""
        declared = state.get("population")
        if declared:
            return str(declared)
        return str(sr_module.population_of(cmd)) if cmd else "unknown"
    except Exception:                                              # noqa: BLE001
        return "unknown"

def quarantined(repo: pathlib.Path | None = None) -> list[str]:
    """The declared lane, sorted. Read this rather than re-deriving it."""
    return sorted(QUARANTINE)


def quarantine_findings(repo: pathlib.Path | None = None) -> list[str]:
    """Every way the lane could be a lie. Empty list means it is honest.

    3 properties, because "quarantine, never delete" can fail 3 ways and each
    failure looks different:
      1. the file is GONE -- then it was deleted, not quarantined;
      2. the file is STILL DECLARED on the board -- then the entry is stale and
         the commit gate is still paying for it;
      3. the full collection's GLOB would not collect it -- then it has stopped
         running anywhere, which is deletion by another route.
    """
    r = repo or repo_root()
    out: list[str] = []
    declared = set(board_files(r))
    collected = {f"bench/tests/{p.name}"
                 for p in (r / "bench" / "tests").glob("test_*.py")}
    for rel, why in QUARANTINE.items():
        if not (r / rel).is_file():
            out.append(f"{rel}: quarantined but ABSENT -- that is deletion")
            continue
        if rel in declared:
            out.append(f"{rel}: quarantined AND still declared on the board, so "
                       f"the gate still pays for it and the entry is stale")
        if rel not in collected:
            out.append(f"{rel}: quarantined but the full collection's glob would "
                       f"not collect it, so it now runs NOWHERE")
        if len(why) < 30:
            out.append(f"{rel}: reason is {len(why)} characters; a lane entry "
                       f"without a reason is an undocumented removal")
    return out


#: ★ THE AUTHORITY, SPLIT INTO ITS 2 HALVES AND CORRECTED 2026-12-08. This read
#: `"founder, 2026-12-08"`, which attributed the NUMBER 383 to him. He did not
#: name a number. What he instructed, verbatim, was "an unbreakable enforcement
#: of your developer best practices findings above" -- the PRINCIPLE. The number
#: is MINE and it is a MEASUREMENT: the board's size when the mechanism was
#: built. Writing his name beside my figure is the shape this project already
#: recorded twice as `rejected advice acquires authority`, where a rule acquired
#: his name without his words behind it, and he struck it both times.
CEILING_PRINCIPLE_RULED_BY = "founder, 2026-12-08: unbreakable enforcement"
CEILING_NUMBER_MEASURED_BY = "CC1, 2026-12-08: the board's size when built"
#: Kept as the old name so no caller breaks, now naming BOTH halves honestly.
CEILING_RULED_BY = (f"{CEILING_PRINCIPLE_RULED_BY}; the number itself by "
                    f"{CEILING_NUMBER_MEASURED_BY}")

#: ★ THE 1 FILE THE BOARD-SIZE RATCHET MAY ADMIT, AND IT RETIRES ITSELF. The
#: ratchet below refuses any growth above the board as committed at HEAD. The
#: mechanism's own guard is the single file whose addition cannot be avoided,
#: because `additive-standard` requires every addition to be executed by a test
#: and without this file the ceiling is untested. The exception applies ONLY
#: while that file is ABSENT at HEAD, so the commit that lands it also ends the
#: exception -- no stale allowance can survive, which is the failure mode
#: `an exemption is real and still needed` exists to catch.
RATCHET_SEED_FILE = "bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py"

#: ★ ANCHORED TO A LINE START, 2026-12-08, AND THAT IS A P-PASS REPAIR RATHER
#: THAN TIDINESS. `GUARDS="` is a SUBSTRING of `SMOKE_GUARDS="`, which the hook
#: gained the same day, so an unanchored search would match the smoke set the
#: moment either declaration moved -- and `board_files()` would then report 4
#: files as the whole board while the ceiling silently passed. It does not bite
#: today only because `GUARDS=` is declared earlier in the file, which is
#: POSITION and not a property. `a prefix is not an identity`.
_GUARDS = re.compile(r'^GUARDS="(.*?)"', re.S | re.M)
_SMOKE = re.compile(r'^SMOKE_GUARDS="(.*?)"', re.S | re.M)


def repo_root(start: pathlib.Path | None = None) -> pathlib.Path:
    here = (start or pathlib.Path(__file__)).resolve()
    for p in [here] + list(here.parents):
        if (p / "hooks" / "pre-commit").is_file():
            return p
    raise FileNotFoundError("no hooks/pre-commit above " + str(here))


def board_files(repo: pathlib.Path | None = None) -> list[str]:
    """The board's DECLARED list, from the hook that declares it.

    READ FROM THE HOOK, never from a second list. `cy_resume_2026-12-01.py`
    keeps its own derivation and returns 384 against the hook's 382 -- 2 files
    it names that the hook does not -- which is the `do not re-derive a
    population a helper defines` failure, filed as pf:81726586134b.
    """
    r = repo or repo_root()
    t = (r / "hooks" / "pre-commit").read_text(encoding="utf-8")
    m = _GUARDS.search(t)
    if not m:
        return []
    return [x.strip() for x in m.group(1).split() if x.strip()]


def smoke_files(repo: pathlib.Path | None = None) -> list[str]:
    """The SMOKE tier, PARSED OUT OF THE HOOK that declares it.

    ★ ONE SOURCE OF TRUTH, for the reason this repository already paid for: 2
    live derivations of the board population disagree --
    `scripts/chunked_board_2026-11-30.py:board_files()` answers 375 where this
    module answers 373, over `test_desktop_mirrors_stay_current_2026-09-10.py`
    and `test_precommit_stage0_order_2026-09-10.py`. A second copy of the smoke
    list would be the same defect with a shorter list.
    """
    r = repo or repo_root()
    t = (r / "hooks" / "pre-commit").read_text(encoding="utf-8")
    m = _SMOKE.search(t)
    if not m:
        return []
    return [x.strip() for x in m.group(1).split() if x.strip()]


def smoke_findings(repo: pathlib.Path | None = None) -> list[str]:
    """Every way the smoke tier could be a lie. Empty list means it is honest.

    ★ WHY IT NEEDS CHECKING AT ALL. The smoke tier runs when the ladder can
    scope NOTHING, which is the one case where no other mechanism is looking. A
    smoke set that is empty, that names a file which does not exist, or that
    names a file the board does not declare would turn the rarest commit into
    the least verified one -- the exact inversion the tier gate exists to stop.
    """
    r = repo or repo_root()
    smoke = smoke_files(r)
    out: list[str] = []
    if not smoke:
        out.append("the SMOKE tier is EMPTY, so a commit the ladder cannot "
                   "scope would run nothing at all")
        return out
    declared = set(board_files(r))
    for rel in smoke:
        if not (r / rel).is_file():
            out.append(f"{rel}: named in the SMOKE tier but ABSENT from the tree")
        if rel not in declared:
            out.append(f"{rel}: in the SMOKE tier but NOT declared on the board, "
                       f"so the 2 sets have drifted apart")
    #: ★ THE TIER MUST CONTAIN ITS OWN CHECKER, 2026-12-09, seat `fable`, joint
    #: round. `RATCHET_SEED_FILE` is the file that asserts this function returns
    #: [] and that the hook's board-budget block exists. Dropping it from
    #: `SMOKE_GUARDS` left every clause above satisfied by the 3 survivors while
    #: the smoke tier stopped checking the gate at all -- 1 of the 4 properties
    #: the hook's comment claims for the tier.
    if RATCHET_SEED_FILE not in smoke:
        out.append(f"{RATCHET_SEED_FILE} is NOT in the SMOKE tier, so a commit "
                   f"the ladder cannot scope no longer checks that the gate and "
                   f"this tier are intact")
    if len(smoke) > 12:
        out.append(f"the SMOKE tier holds {len(smoke)} files; it is meant to be "
                   f"SECONDS. Above about 12 it is a small board wearing the "
                   f"word smoke, which is the inversion this whole mechanism "
                   f"exists to reverse")
    return out


def ceiling_at_head(repo: pathlib.Path | None = None) -> tuple:
    """(ceiling, state). state is "read", "absent" or "no-git".

    ★ THE 3-WAY ANSWER IS A P-PASS REPAIR OF THIS FILE'S OWN FIRST VERSION,
    2026-12-08, and the defect is worth keeping on the record because it is the
    classic way a new gate dies. That version returned None for BOTH "the file
    is not committed yet" and "git is unavailable", and `check()` refused on
    None -- so the very first run, before this file had ever landed, REFUSED
    the commit that would have introduced it. A mechanism whose first act is to
    block its own adoption gets an escape set on day 1 and is never unset.
    The 2 cases are now distinguished by asking git whether it works AT ALL
    before concluding anything about this path.
    """
    r = repo or repo_root()
    try:
        subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(r),
                       capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, OSError):
        return None, "no-git"
    try:
        out = subprocess.run(
            ["git", "show", "HEAD:bench/board_budget.py"],
            cwd=str(r), capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        #: git works and the path is not in HEAD: this is the FIRST landing.
        return None, "absent"
    m = re.search(r"^BOARD_CEILING\s*=\s*(\d+)", out, re.M)
    return (int(m.group(1)), "read") if m else (None, "absent")


def board_at_head(repo: pathlib.Path | None = None) -> int | None:
    """The board's SIZE as committed at HEAD, or None if HEAD has no readable hook.

    ★ ADOPTED FROM THE FREE PANEL, 2026-12-08, round
    `batch_board_ceiling_tier_gate_b215_2026-12-08`. BOTH seats found the same
    defect INDEPENDENTLY and each delivered this function with a falsifier run
    against the real module in a real git repository.

    WHAT WAS WRONG, and it was a defect in this module's own claim. `check()`
    compared the board against `BOARD_CEILING` alone and against the CEILING at
    HEAD -- so the CONSTANT could not rise, but the BOARD could refill any gap
    it had given up: 383 -> 380 -> 383 was admitted. `low_water()` was read by
    NO deciding path, confirmed by walking `check()`'s own AST: it calls
    `board_files`, `ceiling_at_head`, `len` and `repo_root`, and nothing else.
    So the z3 result quoted in this module was a property of the MODEL and not
    of the CODE, and the docstring's claim that headroom once given up cannot
    return was false. `low_water` was an addition nothing reached -- the
    additive standard's symmetric clause, broken here by its own author.

    THAT 2 INDEPENDENT READERS BOTH READ THE CLAIM THE SAME WAY IS THE ARGUMENT
    FOR IMPLEMENTING IT rather than withdrawing it, which seat `fable` named as
    the alternative. A proven design is not discarded for an implementation
    convenience.
    """
    entries = _head_board_entries(repo)
    if entries is None:
        return None
    #: len OF A LIST, so a path declared twice counts twice -- `check()`
    #: compares this against `len(board_files(r))`, which is also a list.
    n = len(entries)
    #: 0 is returned as None: an unparseable board must not read as an empty
    #: one, which would make every growth look like a fall.
    return n or None


def seed_file_is_new_at_head(repo: pathlib.Path | None = None) -> bool:
    """Is `RATCHET_SEED_FILE` absent from the board at HEAD?

    The exception's own precondition, isolated so a test can drive it and a
    mutation can revert it. True only while the mechanism's guard has not yet
    landed; False for ever after, which is what makes the allowance
    self-retiring rather than a standing hole.
    """
    entries = _head_board_entries(repo)
    if entries is None:
        #: UNREADABLE reads as False, exactly as it did before the reader
        #: was extracted: the allowance must not open on a HEAD nobody can
        #: read. An EMPTY but readable board still answers True.
        return False
    return RATCHET_SEED_FILE not in entries


def low_water(repo: pathlib.Path | None = None) -> int:
    """The ceiling THIS board implies: the smaller of the board and the cap.

    This is the ratchet. Once the board is smaller than the ceiling, that size
    becomes the new ceiling and the headroom is gone -- which is the property
    z3 reports as `unsat` for recovery after a dip.
    """
    return min(len(board_files(repo)), BOARD_CEILING)


def check(repo: pathlib.Path | None = None) -> tuple[bool, str]:
    """(may this commit land, why not). The ONLY decision function here.

    2 refusals, and they are separate because they fail for different reasons:
      1. THE BOARD EXCEEDS THE CEILING -- someone added a guard without
         removing one. The remedy is in the message: move one to the suite.
      2. THE CEILING ITSELF ROSE -- someone raised the number instead of
         earning the room. This is the one a rule could never catch, because
         the rule and the number would have been edited in the same commit.
    """
    r = repo or repo_root()
    n = len(board_files(r))
    if n == 0:
        return False, ("the board declares 0 guard files, so either the hook "
                       "has no GUARDS block or it could not be parsed. "
                       "REFUSING rather than reading an unparseable board as "
                       "an empty one, which would pass every ceiling.")
    #: ★ THE BOARD-SIZE RATCHET RUNS FIRST, AND THE PLACEMENT IS THE FIX. Put
    #: after the `state` dispatch below it was UNREACHABLE on the very commit
    #: that lands this module: `ceiling_at_head` reports "absent" because the
    #: constant does not exist at HEAD, the first-landing branch RETURNS, and
    #: the ratchet never runs. Measured at 382 at HEAD against 383 in the tree,
    #: where the clause should have had something to say. The 2 properties are
    #: independent -- this one needs the BOARD at HEAD, the one below needs the
    #: CEILING at HEAD -- so gating one behind the other was a defect, not an
    #: ordering preference. Found by running `check()` and reading which branch
    #: answered, not by reading the code.
    head_n = board_at_head(r)
    if head_n is not None and n > head_n:
        #: THE SELF-RETIRING SEED. See RATCHET_SEED_FILE: while the mechanism's
        #: own guard is absent at HEAD, the single file that lands it is
        #: admitted, because the alternative is a mechanism that forbids its
        #: own test. Growth of MORE than that 1 file is still refused, and the
        #: allowance ends the moment the file is committed.
        seeding = (seed_file_is_new_at_head(r)
                   and n == head_n + 1
                   and RATCHET_SEED_FILE in set(board_files(r)))
        if not seeding:
            return False, (
                f"THE BOARD GREW from {head_n} files at HEAD to {n}. Headroom "
                f"given up is NOT returned -- the bound is the low-water mark, "
                f"not the {BOARD_CEILING} constant, so being under the "
                f"constant is not permission. Move {n - head_n} guard(s) into "
                f"the full suite, which still runs them; one-in-one-out at "
                f"{head_n} is allowed.")
    head, state = ceiling_at_head(r)
    if state == "no-git":
        return False, (
            "git could not be reached, so a RISE in the ceiling cannot be "
            "detected. REFUSING rather than failing open: a ceiling that "
            "evaporates when git is unavailable is not a ceiling. Escape, "
            "deliberately and visibly: CDSFL_BOARD_BUDGET_OK=1.")
    if state == "absent":
        #: THE FIRST LANDING. There is nothing to compare against, so the
        #: ceiling SEEDS itself at the board's current size and the ratchet
        #: begins from the next commit. Allowing this is not a weakening: the
        #: board-size check below still applies, and a seed above the board
        #: would be caught by it.
        if n > BOARD_CEILING:
            return False, (
                f"FIRST LANDING, and the seeded ceiling {BOARD_CEILING} is "
                f"already below the board's {n} files. Seed it at {n} or move "
                f"{n - BOARD_CEILING} guard(s) to the suite.")
        return True, (
            f"FIRST LANDING: no ceiling at HEAD to compare against, so "
            f"{BOARD_CEILING} seeds the ratchet at the board's current {n} "
            f"file(s). Every later commit is checked against it and it can "
            f"only fall.")
    if BOARD_CEILING > head:
        return False, (
            f"THE CEILING WAS RAISED from {head} to {BOARD_CEILING}. It is "
            f"NON-INCREASING by {CEILING_RULED_BY}. Earn the room by moving a "
            f"guard off the board into the full suite -- nothing is deleted "
            f"and nothing stops running; it stops running on EVERY COMMIT.")
    if n > BOARD_CEILING:
        return False, (
            f"THE BOARD IS {n} FILES AGAINST A CEILING OF {BOARD_CEILING}. "
            f"Adding a guard is fine; adding one WITHOUT removing one is not. "
            f"The board was 4 files on 2026-09-09, all 4 of them documentation "
            f"checks, and grew at 4.683514 per day to 382. Move {n - BOARD_CEILING} "
            f"guard(s) into the full suite, which still runs them.")
    if n < BOARD_CEILING:
        return True, (
            f"board {n} of {BOARD_CEILING}: the ceiling should now be lowered "
            f"to {n}, because headroom kept is headroom that will be used.")
    return True, f"board {n} of {BOARD_CEILING}: at the ceiling, one-in-one-out."


#: ════════════════════════════════════════════════════════════════════════════
#: P1, P2 AND P5 OF THE DEVELOPMENT STANDARD, MECHANISED 2026-12-09.
#:
#: All 3 were PARTIAL or UNENFORCED, and all 3 gaps ended in the same sentence:
#: nothing REFUSES a new violator. A standard that only describes is prose. The
#: founder's instruction: make it fully and unbreakably enforced.
#:
#: ★ THE CEILINGS ARE MEASURED, THEN PINNED, AND THE MEASUREMENT IS NAMED. A
#: typed constant with no producer is a claim about evidence, not evidence.
#: ════════════════════════════════════════════════════════════════════════════

#: P1 -- the principle's own words are "seconds or low minutes". 600 s is the
#: reading of "low minutes" and it is the ONLY typed number here; the FILE bound
#: is derived from it and from the board's own recorded cost, so the bound moves
#: when the board does instead of going stale.
LADDER_SECONDS_CEILING: float = 600.0

#: P2 -- board guards that build their subject set at RUNTIME. Measured by AST
#: 2026-12-09: 116 of 373 = 0.310992, Wilson [0.266143, 0.359695],
#: Clopper-Pearson [0.264339, 0.360675]. Impact analysis is unsound for these,
#: which is why the ladder must fail closed to the board. The ratchet stops the
#: population GROWING; it does not claim the 116 comply.
RUNTIME_SUBJECT_CEILING: int = 116

#: P5 -- board guards that READ the living record. Measured by AST 2026-12-09:
#: 62 of 373 = 0.166220, Wilson [0.131882, 0.207363], Clopper-Pearson
#: [0.129878, 0.207959], the 2 routes of each agreeing to 0.0e+00.
#:
#: ★ 3 PREDICATES GAVE 3 ANSWERS AND ONLY THE 3rd FOLLOWS WHAT THE CODE DOES.
#: This number was pinned WRONG TWICE inside 1 hour, in BOTH directions, and
#: the history is kept because the next person to touch it will be tempted by
#: the same 2 shortcuts:
#:   131 of 373 -- a SUBSTRING scan for the markers. 6.2x over: 110 of the 131
#:                 only MENTIONED a living-record path in a docstring or a
#:                 comment. Ratcheting on this accuses correct code, which is
#:                 the failure this repository has recorded 9 times.
#:    21 of 373 -- a read-call check looking only INSIDE the call. UNDER, and
#:                 under is the dangerous direction: it pins the ceiling below
#:                 the truth and lets a real violator in. It missed the
#:                 commonest shape in the tree -- `t = Path("...")` on one line
#:                 and `t.read_text()` on the next -- and the miss was caught
#:                 by this predicate's OWN guard, not by reading it.
#:    62 of 373 -- the same check following 1 hop of local assignment. In force.
LIVING_RECORD_CEILING: int = 62

_GLOBBERS = frozenset({"glob", "rglob", "iterdir", "walk", "scandir", "listdir"})
_READ_CALLS = frozenset({"read_text", "read_bytes", "open", "load", "loads",
                         "readlines", "iterdir", "glob", "rglob", "read"})
_LIVING_MARKERS = ("CDSFL_MASTER_TASK_LIST", "tickets.jsonl", "tickets_searches",
                   "experimental_notes", "MEMORY.md", "Desktop", "ONBOARDING",
                   "RECOVERY.md")
_LIVING_NAMES = ("TASK_LIST", "TICKET", "NOTES", "MIRROR", "MEMORY", "RECOVERY")


def _ast_of(repo: pathlib.Path, rel: str):
    """The file's AST, or None. Unparseable is NOT a violation: a syntax error is
    a different defect with its own guard, and treating it as one here would
    report the same fault twice under the wrong name."""
    try:
        return ast.parse((repo / rel).read_text(encoding="utf-8", errors="replace"))
    except (OSError, SyntaxError):
        return None


def _call_name(node: "ast.Call") -> str:
    f = node.func
    return f.attr if isinstance(f, ast.Attribute) else (getattr(f, "id", "") or "")


def derives_subjects_at_runtime(repo: pathlib.Path, rel: str) -> bool:
    """Does this guard build its subject set by walking the tree at run time?

    P2's precondition: impact analysis can only select a guard whose inputs are
    DECLARED. A guard that globs holds no literal member path, so a newly added
    member cannot select it while being exactly the member it exists to judge --
    which a live board confirmed on 2026-11-23, refusing on 4 guards a
    diff-derived ladder selects 0 of.
    """
    tree = _ast_of(repo, rel)
    if tree is None:
        return False
    return any(isinstance(n, ast.Call) and _call_name(n) in _GLOBBERS
               for n in ast.walk(tree))


def reads_the_living_record(repo: pathlib.Path, rel: str) -> bool:
    """Does this guard READ the task list, the ticket store, the notes or a mirror?

    ★ A READ, NOT A MENTION. The call's name must be a read AND a living-record
    path must appear inside that call -- as a string literal, or through a
    module constant whose name says what it is. A docstring that happens to name
    `experimental_notes` is not a read of it.
    """
    tree = _ast_of(repo, rel)
    if tree is None:
        return False

    def _names_a_living_path(node) -> bool:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str) \
                    and any(m in sub.value for m in _LIVING_MARKERS):
                return True
            if isinstance(sub, ast.Name) and any(
                    k in sub.id.upper() for k in _LIVING_NAMES):
                return True
        return False

    #: ★ ONE HOP OF DATAFLOW, AND ITS ABSENCE WAS A FALSE NEGATIVE CAUGHT BY
    #: THIS FUNCTION'S OWN GUARD, 2026-12-09. The first version looked only
    #: INSIDE the read call, so the commonest shape in the whole tree --
    #:     t = pathlib.Path("experimental_notes/CDSFL_MASTER_TASK_LIST.md")
    #:     t.read_text()
    #: scored FALSE, because the literal is in the assignment and the call sees
    #: only the bare name `t`. So the measured 21 was an UNDER-count and the
    #: ceiling would have been pinned below the truth, which is the direction
    #: that lets a real violator in. Names bound to a living-record expression
    #: anywhere in the file are collected first, then a read of any of them
    #: counts. 1 hop only: a 2nd hop needs real dataflow and would start
    #: guessing, and a guard that guesses accuses correct code.
    bound: set[str] = set()
    for n in ast.walk(tree):
        tgts = []
        if isinstance(n, ast.Assign):
            tgts = n.targets
        elif isinstance(n, (ast.AnnAssign, ast.AugAssign)):
            tgts = [n.target]
        if not tgts or getattr(n, "value", None) is None:
            continue
        if _names_a_living_path(n.value):
            for t in tgts:
                if isinstance(t, ast.Name):
                    bound.add(t.id)
                elif isinstance(t, ast.Tuple):
                    bound.update(e.id for e in t.elts if isinstance(e, ast.Name))

    for n in ast.walk(tree):
        if not isinstance(n, ast.Call) or _call_name(n) not in _READ_CALLS:
            continue
        if _names_a_living_path(n):
            return True
        if bound:
            for sub in ast.walk(n):
                if isinstance(sub, ast.Name) and sub.id in bound:
                    return True
    return False


def ladder_seconds_per_file(repo: pathlib.Path | None = None) -> float | None:
    """The board's own recorded cost per guard file, or None if unrecorded.

    DERIVED FROM THE LEDGER, never typed. Rows under 120 s are excluded for the
    reason the cost producer already gives: a board killed by hand records a
    short duration and exit 1, shape-identical to a fast refusal, so counting
    them reports an interruption as a verdict.
    """
    r = repo or repo_root()
    led = r / ".cdsfl_tmp" / "precommit_durations.jsonl"
    try:
        rows = [json.loads(x) for x in
                led.read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, ValueError):
        return None
    secs = [float(x["seconds"]) for x in rows
            if isinstance(x, dict) and float(x.get("seconds", 0) or 0) >= 120]
    files = len(board_files(r))
    if not secs or not files:
        return None
    return (sum(secs) / len(secs)) / files


def max_ladder_files(repo: pathlib.Path | None = None) -> int | None:
    """How many files the cheap tier may select before it stops being cheap."""
    per = ladder_seconds_per_file(repo)
    if not per or per <= 0:
        return None
    return int(LADDER_SECONDS_CEILING / per)


def ladder_cost_findings(selected, repo: pathlib.Path | None = None) -> list[str]:
    """P1. Is this ladder selection still a CHEAP tier?

    Measured 2026-12-08: the ladder tier ran 2975 s = 49.58 min, which is not
    the "seconds or low minutes" the principle states. Exceeding the bound is
    not a commit refusal: the hook already fails closed to the MILESTONE board
    on a non-zero ladder, so the correct response is to say so and let the
    expensive tier do the work under its own name.
    """
    r = repo or repo_root()
    cap = max_ladder_files(r)
    if cap is None:
        return []
    n = len([x for x in selected if str(x).strip()])
    if n <= cap:
        return []
    per = ladder_seconds_per_file(r) or 0.0
    return [f"the pre-board LADDER selected {n} guard file(s), over its derived "
            f"bound of {cap}. At the board's own recorded {per:.6f} s per file "
            f"that is about {n * per:.0f} s against a cheap-tier ceiling of "
            f"{LADDER_SECONDS_CEILING:.0f} s. This is NOT a commit refusal: the "
            f"cheap tier has stopped being cheap, so hand this commit to the "
            f"MILESTONE board, which is the tier that owns a run this size."]


def population_findings(repo: pathlib.Path | None = None) -> list[str]:
    """P2 and P5. Every way the board's population could have got worse.

    2 ratchets, 1 shape: a measured count that may fall and may not rise. The
    escape is the module's own, deliberately and visibly:
    CDSFL_BOARD_BUDGET_OK=1.
    """
    r = repo or repo_root()
    board = board_files(r)
    out: list[str] = []
    runtime = sorted(f for f in board if derives_subjects_at_runtime(r, f))
    if len(runtime) > RUNTIME_SUBJECT_CEILING:
        out.append(
            f"P2: {len(runtime)} board guard(s) now build their subject set at "
            f"RUNTIME, over the ceiling of {RUNTIME_SUBJECT_CEILING}. Impact "
            f"analysis cannot select such a guard from a diff, so each one "
            f"forces the ladder to fail closed to the full board. Declare the "
            f"guard's inputs, or move it to the quarantine lane where it still "
            f"runs. New since the ceiling: "
            f"{len(runtime) - RUNTIME_SUBJECT_CEILING} file(s).")
    living = sorted(f for f in board if reads_the_living_record(r, f))
    if len(living) > LIVING_RECORD_CEILING:
        out.append(
            f"P5: {len(living)} board guard(s) now READ the living record (the "
            f"task list, the ticket store, the notes or a mirror), over the "
            f"ceiling of {LIVING_RECORD_CEILING}. A check on bookkeeping is a "
            f"LINTER and runs in milliseconds on the files it lints; run as a "
            f"board guard over the living record it gets slower every session, "
            f"which is how this board grew 4 -> 383 with 0 falls. New since the "
            f"ceiling: {len(living) - LIVING_RECORD_CEILING} file(s).")
    return out


def population_check(repo: pathlib.Path | None = None) -> tuple[bool, str]:
    """(may this commit land, why not) for the 2 population ratchets."""
    found = population_findings(repo)
    if not found:
        r = repo or repo_root()
        board = board_files(r)
        runtime = sum(1 for f in board if derives_subjects_at_runtime(r, f))
        living = sum(1 for f in board if reads_the_living_record(r, f))
        return True, (f"population {runtime} runtime-subject (ceiling "
                      f"{RUNTIME_SUBJECT_CEILING}), {living} living-record "
                      f"(ceiling {LIVING_RECORD_CEILING})")
    return False, " ".join(found)


def main(argv: list | None = None) -> int:
    #: ★ `--record-lane` EXISTS SO THE WRITER HAS A CALLER. Both free seats of
    #: the blind round `batch_the_25_and_the_gate_2026-12-11_blind` found
    #: independently that `record_lane` had 0 callers and that its only guard
    #: asserted on `inspect.getsource` -- so the fix for "the reader has no
    #: writer" produced a writer no command could reach, which is the same
    #: defect class arriving one layer up, and `execute-do-not-grep` broken by
    #: a guard I wrote while citing that rule.
    #:
    #: THE GATE NEVER TAKES THIS PATH. `hooks/pre-commit` calls `main([])`, and
    #: a gate that ran the lane to satisfy itself would pay the cost the lane
    #: exists to avoid. It is an OPERATOR step, which is why it is a flag and
    #: not a conjunct.
    #:
    #: ★ AND UNTIL 2026-12-23 NO COMMAND LINE REACHED IT EITHER: `argv` was read from
    #: `sys.argv` BELOW this test, so from a shell it was still None here and the flag
    #: was ignored. Its test called `main([...])` directly and could not see that.
    import sys
    if argv is None:
        argv = sys.argv[1:]
    if "--record-lane" in argv:
        rec = record_lane()
        print(f"lane recorded: exit {rec['exit_code']}, "
              f"{rec.get('passed', '?')} passed, "
              f"{len(rec['files'])} file(s), tree_clean={rec['tree_clean']}, "
              f"{rec['seconds']}s -> {LANE_RECORD}")
        return 0 if rec["exit_code"] == 0 else 1

    if "--help" in argv or "-h" in argv:
        print(__doc__)
        return 0
    ok, why = check()
    print(("board budget OK: " if ok else "board budget REFUSES: ") + why)
    if not ok:
        return 1
    lane_ok, lane_why = lane_check()
    print(("board budget OK: " if lane_ok else "board budget REFUSES: ") + lane_why)
    if not lane_ok:
        return 1
    #: ★ P2 AND P5 OF THE DEVELOPMENT STANDARD, WIRED 2026-12-09. Both gaps
    #: ended "nothing refuses a NEW violator", and this is the refusal.
    pop_ok, pop_why = population_check()
    print(("board budget OK: " if pop_ok else "board budget REFUSES: ") + pop_why)
    return 0 if pop_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
