#!/usr/bin/env python3
"""THE DEVELOPMENT STANDARD: 5 principles, where each is enforced, and where it is NOT.

★ WHY THIS FILE EXISTS. Founder instruction, 2026-12-08, verbatim: *"We can place
the advisory and your earlier take on this at the top of the list yes, and ensure
that you fully mechanise this and that it doesn't conflict with your previous Grok
inspired best practice advisory machinery. This should be considered (and
constructed as) a hard gate that all future work must go through, to prevent you
from drifting again."* And on precedence: *"Your own take on this today seemed more
comprehensive, so you should probably prefer this, but Grok may have suggested
things you missed, so you can adopt a 'best of both' approach."*

★ THE MEASUREMENT THAT MADE IT NECESSARY, and it is about THIS file's absence.
Measured 2026-12-08: the 5 principles below appeared in 0 of the tracked files of
this repository, Wilson 95 per cent [0.000000, 0.434482]. They existed only as
prose in 1 chat message, which the next compaction erases. Over the same period
the commit board went from 4 guard files on 2026-09-09 to 383 -- 77 rises and
0 FALLS across 99 commits touching the hook, falls being 0 of 98 size-changing
transitions, Wilson [0.000000, 0.037720] and Clopper-Pearson [0.000000, 0.036942]
-- while a per-turn reminder saying each new guard costs 16.9 s for ever fired on
every turn. Producer: `scripts/the_board_grew_and_nothing_bounded_it_2026-12-08.py`.

★ WHAT MAKES IT A GATE RATHER THAN A 6th RESTATEMENT, which is the whole point.
A principle here must name an ENFORCEMENT POINT that EXISTS and is REACHED, or be
marked UNENFORCED with a reason. `check()` verifies that by execution, and a board
guard runs `check()`, so a principle cannot silently lapse into prose: either the
mechanism is there or the commit is refused. This is the founder's own ruling of
2026-09-04 applied to itself -- *"The failure was never the absence of a rule or a
checker; it was never running the checker."*

★ IT DOES NOT COMPETE WITH `hooks/material_impact_gate.py`, AND THAT IS DELIBERATE.
He asked for no conflict with the Grok-inspired machinery. 2 reasons a 5th
`PreToolUse` hook was REJECTED in favour of this shape:
  * `material_impact_gate.py` already refuses the EXPANSION and DELIVERY
    populations and already records every refusal, so a second gate on the same
    population would be 2 live readers of 1 question -- the shape that produced
    95 duplicate ticket pairs in this project.
  * A gate that refuses EVERY action is unusable and gets switched off. The gate's
    own header says so: *"a gate that fires on everything gets routed around"*.
So the division is: `material_impact_gate.py` decides whether an ACTION may
proceed, and this module decides whether the STANDARD is still mechanised. The
first is per-action, the second is per-commit, and neither reads the other's
population. `advisory_rule_coverage()` is the join: every rule of the advisory
must be claimed by some principle here.

★ HONESTY IS THE OPERATIVE PROPERTY. 4 of the 5 principles are UNENFORCED today
and this file says so in the data rather than in a footnote. A standard that
claimed 5 of 5 would be the `additive-standard` failure arriving from the other
side: an addition nothing reaches.

ADVISORY: Orchestrator_Advisory_Test_Suite_Inversion_2026-12-08
  (the stem is written in full above so `git grep -F <stem>` finds it, which is
   what `scripts/which_advisories_are_unadopted_2026-11-26.py` requires for the
   CITED half of adoption. The hook names the advisory by its TITLE, "Test-Suite
   Inversion", which that checker cannot see -- measured 2026-12-08.)
"""
from __future__ import annotations

import ast
import dataclasses
import importlib.util
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent

#: The advisories this standard answers. Each stem is written in full so
#: `git grep -F <stem>` finds it, which is what
#: `scripts/which_advisories_are_unadopted_2026-11-26.py` requires for the CITED
#: half of adoption.
#:
#: ★ 2 ADVISORIES, NOT 1, FROM 2026-12-08. The Milestone-Only Boards advisory
#: says of itself: "This advisory is an update to the best-practice mechanics
#: adopted today." An UPDATE, not a replacement -- so the Test-Suite Inversion
#: rules stay in force and both are carried. Collapsing them into one list would
#: lose which advisory a rule came from, and this project has already recorded
#: what happens when a rule's provenance is dropped.
ADVISORY_STEM = "Orchestrator_Advisory_Test_Suite_Inversion_2026-12-08"
ADVISORY_STEM_2 = ("Orchestrator_Advisory_Milestone_Only_Boards_Cy_Monitoring_"
                   "Final_2026-12-08")
ADVISORY_STEMS = (ADVISORY_STEM, ADVISORY_STEM_2)

#: Its 4 hard rules plus its Immediate-action section, by id. Every one must be
#: claimed by at least 1 principle below, or `check()` reports it uncovered.
ADVISORY_RULES = {
    "R1": "the full board / full suite is a MILESTONE gate only",
    "R2": "new guards or board extensions need a material-impact justification",
    "R3": "between gates the default is targeted or chunked verification; "
          "pause on failure, fix, resume -- do not restart the full board",
    "R4": "scope expansion is refused, and the refusal is recorded",
    "R5": "mechanise the rules so they fail closed on my own output "
          "(the advisory's Immediate action section)",
}

#: ★ THE MILESTONE-ONLY BOARDS advisory of 2026-12-08, his ruling the same day:
#: adopt it "as our working methodology for the rest of the project, so the board
#: only runs at the start of each major experiment". Ids are M-prefixed so they
#: can never be confused with the Test-Suite Inversion advisory's R rules.
ADVISORY_RULES_2 = {
    "M1": "full board and full suite runs are reserved for MAJOR MILESTONE "
          "events only -- before B20 on his explicit instruction, between "
          "subsequent major experiments, and one final board at completion",
    "M2": "during experiments use CY MONITORING -- FFAFP with a check every "
          "minute and pause-and-repair in place -- and do not restart a board "
          "to verify a local fix",
    "M3": "a new guard may be added only if it materially affects an "
          "experiment's ability to RUN or the INTERPRETABILITY of its results, "
          "stated in 1 sentence naming the concrete failure prevented",
    "M4": "scope expansion is refused, the refusal and its reason are recorded, "
          "and it is escalated only if already on the priority list",
    "M5": "mechanise these rules so they fail closed on my own output -- a gate "
          "requiring his interaction on every turn is not a gate",
}

#: status values. ENFORCED means a mechanism REFUSES. PARTIAL means a mechanism
#: exists and does not cover the whole statement. UNENFORCED means nothing
#: refuses, and the `gap` field must then say what is missing.
ENFORCED, PARTIAL, UNENFORCED = "ENFORCED", "PARTIAL", "UNENFORCED"

#: ★ THE MERGED VIEW, and every reader below uses THIS rather than either dict.
#: 2 advisories are in force and a rule must be claimable from both. Deriving
#: the union once is the `do not re-derive a population a helper defines` rule
#: applied to the rules themselves: 2 readers each merging their own way is how
#: 2 live derivations of 1 population come to disagree.
def all_rules() -> dict:
    merged = dict(ADVISORY_RULES)
    overlap = set(merged) & set(ADVISORY_RULES_2)
    assert not overlap, f"rule ids collide across advisories: {sorted(overlap)}"
    merged.update(ADVISORY_RULES_2)
    return merged


@dataclasses.dataclass(frozen=True)
class Principle:
    pid: str
    name: str
    statement: str
    status: str
    #: "path::symbol" for a Python module (verified by IMPORT and getattr), or
    #: "path::literal:<text>" for a shell file (verified by literal presence,
    #: which is weaker and is labelled so).
    enforced_at: tuple[str, ...]
    rules: tuple[str, ...]
    gap: str = ""
    #: ★ THE EVIDENCE FOR AN `ENFORCED` CLAIM, ADDED 2026-12-09. Guard files
    #: that DRIVE the enforcement point. `check()` requires every ENFORCED
    #: principle to name at least 1 which is tracked, ON THE COMMIT BOARD, and
    #: named by a committed mutation harness -- so a status cannot be promoted
    #: by editing a string. PARTIAL and UNENFORCED may name them too; the
    #: requirement binds only ENFORCED, because that is the claim that lies.
    verified_by: tuple[str, ...] = ()
    #: ★ OUTSTANDING POPULATION DEBT, as DATA rather than prose. A ratchet that
    #: refuses every NEW violator is full enforcement of a standard on new
    #: work; it is not a claim that the existing population complies. Carrying
    #: the count here means an ENFORCED principle cannot hide its backlog in a
    #: paragraph. (count, producer) or None where the principle has no
    #: population debt.
    debt: tuple[int, str] | None = None


PRINCIPLES: tuple[Principle, ...] = (
    Principle(
        pid="P1",
        name="TIERED-GATE",
        statement=(
            "The per-commit gate is measured in seconds or low minutes. The full "
            "board and the full suite are MILESTONE gates, not per-commit gates. "
            "Industry practice is unit on commit, integration on push, full "
            "regression on a schedule."),
        status=ENFORCED,
        rules=("R1", "R3", "M1"),
        enforced_at=(
            "hooks/pre-commit::literal:CDSFL_MILESTONE_GATE",
            "hooks/pre-commit::literal:SMOKE_GUARDS",
            "bench/board_budget.py::check",
            "bench/board_budget.py::smoke_findings",
            "bench/board_budget.py::ladder_cost_findings",
            "bench/board_budget.py::max_ladder_files",
        ),
        verified_by=("bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py",),
        gap=("ENFORCED 2026-12-09. 3 tiers are wired -- MILESTONE, LADDER "
             "(diff-derived, the default) and SMOKE -- and the LADDER now has "
             "the COST BOUND whose absence kept this PARTIAL. The bound is "
             "DERIVED, never typed: the board's own recorded 7.241147 s per "
             "guard file against a 600 s cheap-tier ceiling, giving 82 files. "
             "Driven live 2026-12-09: the real ladder selected 84 against 82, "
             "about 608 s, so it bites on the next commit and not in theory. "
             "Exceeding it exits 3, which hooks/pre-commit already captures as "
             "_CDSFL_LADDER_RC and FAILS CLOSED to the milestone board -- the "
             "cheap tier handing over rather than trimming itself and "
             "reporting a pass."),
    ),
    Principle(
        pid="P2",
        name="IMPACT-ANALYSIS-ON-SEALED-FIXTURES",
        statement=(
            "Run only the guards whose declared inputs changed. This requires "
            "guards to read SEALED FIXTURES rather than globbing the live "
            "project record, because a guard with no declared inputs cannot be "
            "selected by impact analysis."),
        status=ENFORCED,
        rules=("R3",),
        enforced_at=(
            "scripts/which_guards_does_this_commit_risk_2026-11-22.py::entrypoint",
            "bench/board_budget.py::population_findings",
            "bench/board_budget.py::derives_subjects_at_runtime",
        ),
        verified_by=("bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py",),
        gap=("ENFORCED 2026-12-09 as a RATCHET, which is what a development "
             "standard governs: no NEW board guard may build its subject set "
             "at runtime, and the count may fall but not rise. The SELECTION "
             "half already existed; the refusal did not, and that was the "
             "whole gap -- its own last sentence read 'Nothing refuses a NEW "
             "guard that globs.' The existing 116 are NOT claimed to comply: "
             "that debt is carried in `debt` as data so it cannot hide in "
             "prose, and impact analysis stays unsound for them, which is why "
             "the ladder fails closed to the board."),
        debt=(116, "AST over the board 2026-12-09: 116 of 373 board files = 0.310992, Wilson [0.266143, 0.359695], Clopper-Pearson [0.264339, 0.360675], call a glob/rglob/iterdir/walk/scandir/listdir. The ratchet stops this GROWING; it is not a claim that the 116 comply. Producer scripts/the_board_grew_and_nothing_bounded_it_2026-12-08.py"),
    ),
    Principle(
        pid="P3",
        name="POST-SUBMIT-FOR-EXPENSIVE-CHECKS",
        statement=(
            "Expensive verification runs AFTER the change lands, on a schedule, "
            "with culprit-finding -- not before every commit. A broken branch is "
            "detected in minutes and reverted, rather than prevented by making "
            "every commit expensive."),
        status=UNENFORCED,
        enforced_at=(),
        rules=("R1",),
        gap=("nothing exists. The full suite of 1016 guard files at 4.77 h is run "
             "by hand or not at all, there is no scheduled post-merge run, and no "
             "culprit-finding. Building it is a change to how CDSFL certifies, "
             "which is the founder's 4th human-in-the-loop category, so it is HIS "
             "decision and not mine."),
    ),
    Principle(
        pid="P4",
        name="QUARANTINE-NEVER-DELETE",
        statement=(
            "A slow or environment-sensitive guard moves to a separate lane. It "
            "stays in the full collection and keeps running there; it stops being "
            "paid for on every commit. Nothing is deleted, so the additive "
            "standard is satisfied without a removal measurement."),
        status=ENFORCED,
        enforced_at=("bench/board_budget.py::quarantine_findings",
                     "bench/board_budget.py::lane_ratchet_findings",),
        rules=("R1", "R3"),
        verified_by=("bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py",),
        gap=("BUILT 2026-12-08 and this is the first route OFF the board that has "
             "ever existed: before it the board rose 77 times and fell 0 times, "
             "4 -> 383, falls being 0 of 98 size-changing transitions, Wilson "
             "[0.000000, 0.037720]. 10 files moved on 2026-12-08, holding "
             "0.807817 of the measured gate cost, and the ceiling fell 383 -> 373 "
             "with them so the headroom is not recoverable. STILL PARTIAL because "
             "the lane is AVAILABLE and not REQUIRED: nothing refuses a slow or "
             "bookkeeping guard that stays on the board, which is P5's gap. "
             "Producer: scripts/the_board_grew_and_nothing_bounded_it_2026-12-08.py"),
    ),
    Principle(
        pid="P5",
        name="BOOKKEEPING-IS-A-LINTER",
        statement=(
            "A check on documentation, the task list, the ticket store or the "
            "notes is a LINTER: it runs in milliseconds on the files it lints. "
            "Running it as a guard over the whole living record makes it slower "
            "every session, which is the mechanism by which this board grew."),
        status=ENFORCED,
        rules=("R1",),
        enforced_at=(
            "bench/board_budget.py::population_findings",
            "bench/board_budget.py::reads_the_living_record",
        ),
        verified_by=("bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py",),
        gap=("ENFORCED 2026-12-09 as a RATCHET: no NEW board guard may READ "
             "the living record, and the count may fall but not rise. Its own "
             "gap read 'Nothing refuses a new bookkeeping check written as a "
             "guard.' ★ THE PREDICATE WAS PINNED WRONG TWICE INSIDE 1 HOUR, "
             "IN BOTH DIRECTIONS, and the history is kept in board_budget.py: "
             "a substring scan gave 131 of 373 (6.2x over -- 110 were "
             "docstring mentions), a read-check looking only inside the call "
             "gave 21 (UNDER, the direction that lets a violator in, and the "
             "miss was caught by this predicate's own guard), and following 1 "
             "hop of local assignment gives 62 of 373 = 0.166220, Wilson "
             "[0.131882, 0.207363]. Only the 3rd follows what the code does."),
        debt=(62, "AST over the board 2026-12-09, following 1 assignment hop: 62 of 373 = 0.166220, Wilson [0.131882, 0.207363], Clopper-Pearson [0.129878, 0.207959], READ the task list, the ticket store, the notes or a mirror. Producer scripts/the_board_grew_and_nothing_bounded_it_2026-12-08.py"),
    ),
    Principle(
        pid="P6",
        name="CY-MONITORING-DURING-EXPERIMENTS",
        statement=(
            "A running experiment is WATCHED, not launched and left: a check "
            "every minute, PAUSE on anything odd before diagnosing, FFAFP the "
            "fault, fix in place, resume. A board is never restarted to verify "
            "a local fix, and the founder has a terminal tailing the run."),
        status=ENFORCED,
        rules=("M2",),
        enforced_at=("hooks/cy_monitor_gate.py::decide",
                     "hooks/cy_monitor_gate.py::live_runs"),
        verified_by=("bench/tests/test_the_cy_gate_refuses_while_a_run_is_live_2026-11-02.py",
                     "bench/tests/test_cy_is_mechanical_2026-12-01.py"),
        gap=("ENFORCED 2026-12-09. The MONITOR half refuses a stop while a run's "
             "pulse is stale, and the PAUSE half is in the runner's default plus "
             "hooks/chunk_the_board.py, which refuses an explicit disable. ★ THE "
             "CADENCE TOLERANCE IS 3x THE 60 s INTERVAL, NOT 60 s, and that is "
             "derived rather than lax: PULSE_STALE_SECONDS = 180 so one slow "
             "cycle is not a false alarm, and an alarm that cries wolf is how a "
             "gate gets parked. ★ WHY THIS LOOKED UNVERIFIED FOR AN HOUR: the "
             "monitor half has been mutation-tested since 2026-11-02 with 11 "
             "mutations, but that harness names its guard `TEST` and this "
             "module's first subject predicate read GUARD-named constants only, "
             "so it could not see evidence that already existed. The predicate "
             "is now a union of 2 routes. WHAT IS STILL NOT MECHANISED, and it "
             "is 1 clause: the founder having a terminal tailing the run is a "
             "thing done for him, not a predicate over this tree."),
    ),
)

#: THE GRok-INSPIRED MACHINERY, named rather than duplicated. R2 and R4 are
#: enforced by it and NOT by a principle here, because duplicating them would
#: create 2 readers of 1 question. `advisory_rule_coverage()` counts these.
EXTERNAL_ENFORCEMENT = {
    "R2": "hooks/material_impact_gate.py::verdict",
    "R4": "hooks/material_impact_gate.py::_record",
    "R5": "hooks/material_impact_gate.py::main",
    #: M3, M4 and M5 restate R2, R4 and R5 of the earlier advisory almost word
    #: for word, so they point at the SAME gate rather than getting duplicate
    #: principles. 2 readers of 1 question is the shape that produced 95
    #: duplicate ticket pairs in this project.
    "M3": "hooks/material_impact_gate.py::verdict",
    "M4": "hooks/material_impact_gate.py::_record",
    "M5": "hooks/material_impact_gate.py::main",
}


# ----------------------------------------------------------------- reachability

def _tracked(rel: str) -> bool:
    r = subprocess.run(["git", "ls-files", "--error-unmatch", rel],
                       cwd=REPO, capture_output=True, text=True)
    return r.returncode == 0


def _py_symbol_exists(rel: str, sym: str) -> tuple[bool, str]:
    """EXECUTED, not grepped: import the module and getattr the symbol.

    `execute-do-not-grep` -- a test asserting on source text proves only that a
    module describes itself consistently. An import proves the symbol is really
    there and really loads.
    """
    p = REPO / rel
    if not p.exists():
        return False, f"{rel} does not exist"
    try:
        spec = importlib.util.spec_from_file_location(
            f"_ds_probe_{abs(hash(rel))}", p)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    except Exception as exc:                                  # noqa: BLE001
        return False, f"{rel} failed to import: {type(exc).__name__}: {exc}"
    else:
        pass
    if not hasattr(mod, sym):
        return False, f"{rel} imports but has no attribute {sym!r}"
    return True, ""


def _literal_present(rel: str, text: str) -> tuple[bool, str]:
    """WEAKER THAN AN IMPORT AND LABELLED SO. A shell hook cannot be imported."""
    p = REPO / rel
    if not p.exists():
        return False, f"{rel} does not exist"
    if text not in p.read_text(encoding="utf-8", errors="replace"):
        return False, f"{rel} does not contain the literal {text!r}"
    return True, ""


def _has_caller(rel: str, sym: str) -> tuple[bool, str]:
    """Is the enforcement point REACHED from some other tracked file?

    ★ A CALL BY NAME IS NOT A CALL TO THIS MODULE'S SYMBOL. The first version of
    this function matched the bare name, and its own mutation harness refuted it
    on 2026-12-08: `status_counts` was reported REACHED because
    `bench/reprocess_exp33.py` independently defines a function of that name. The
    names actually declared below are `check` and `main`, which are among the
    commonest in the tree, so the clause was VACUOUS for every real enforcement
    point while appearing to pass. Same class as `a_prefix_is_not_an_identity`
    and `a_substring_is_not_a_call`.

    2 kinds of reach are accepted, because an enforcement point is either a
    FUNCTION or a SCRIPT ENTRY POINT and they are reached by different means:
      (a) a file that REFERS TO THIS MODULE -- by its import stem or by its
          path -- AND contains a real `ast.Call` to the symbol. Both halves are
          required: the reference establishes identity, the AST call establishes
          that it is a call rather than a mention in a comment or a string.
      (b) any tracked file that INVOKES THE PATH. Running `python3 path/x.py`
          reaches `main` through `__main__` without any AST call to it, so a
          script entry point whose path is invoked IS reached. A shell hook is
          judged this way because it cannot be parsed as Python.
    """
    stem = pathlib.Path(rel).stem
    #: (a) IMPORT PLUS CALL. This is the ONLY route for a named function.
    #: Clause (b) is NOT tried here: it is reached only when the standard
    #: DECLARES the point an entry point, because a file that merely names this
    #: module's path would otherwise make EVERY symbol in it read as reached --
    #: the same vacuity the name-only version had, arriving from the other side.
    r2 = subprocess.run(["git", "grep", "-l", "-F", sym], cwd=REPO,
                        capture_output=True, text=True)
    for c in r2.stdout.splitlines():
        if c == rel or not c.endswith(".py"):
            continue
        src = (REPO / c).read_text(encoding="utf-8", errors="replace")
        if stem not in src and rel not in src:
            continue                      # does not refer to THIS module
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id == sym:
                    return True, f"{c} (imports and calls)"
                if isinstance(f, ast.Attribute) and f.attr == sym:
                    return True, f"{c} (imports and calls)"
    return False, ""


def _path_is_invoked(rel: str) -> tuple[bool, str]:
    """Is this SCRIPT actually INVOKED by path from another tracked file?

    Running `python3 scripts/x.py` reaches `main` through `__main__` with no AST
    call to it anywhere, so a script entry point is reached by its PATH. Declared
    explicitly as `path::entrypoint` so it can never be used as a silent fallback
    for a named function.

    ★ A PATH MENTIONED IS NOT A PATH INVOKED, and the first version of this
    function failed on exactly that: `scripts/the_development_standard_mutations_
    2026-12-08.py` names this module's path in its own DOCSTRING, and that was
    counted as an invocation. Found by mutation M11 on 2026-12-08, the same class
    as `a_substring_is_not_a_call` one level up. So an invocation site must now be
    established, not assumed:
      * in a Python file, by AST -- the path must be an argument of a real
        subprocess-style call (`run`, `check_call`, `check_output`, `Popen`,
        `call`), so a docstring or comment cannot qualify;
      * in a shell or hook file, by LINE-LEVEL co-occurrence with an interpreter
        token on the same line. That is weaker than an AST and is labelled so: a
        shell file cannot be parsed as Python.
    """
    _SPAWN = {"run", "check_call", "check_output", "Popen", "call"}
    _INTERP = ("python3", "python ", "bash ", "sh ", "zsh ")
    _SHELL_EXT = (".sh", ".bash", ".zsh")

    def _is_invoking_surface(c: str) -> bool:
        """★ ONLY AN EXECUTABLE SURFACE CAN INVOKE -- added 2026-12-09.

        Route 2 below is LINE-LEVEL and cannot be an AST, so its POPULATION has
        to carry the weight instead. It used to admit EVERY non-Python tracked
        file, and a panel seat's reply quoting a command line matched -- so a
        model's PROSE counted as an invocation. Found by the M11 regression
        test going red on chunk 63 of 63 of the 2026-12-09 board, via
        `experimental_notes/evidence/panel_records_2026-12-09/`...`/cc2.json`.

        POSITIVELY identified, never a blacklist: a new evidence directory
        cannot re-open this. An exclusion list by prefix would not have
        survived it -- `experimental_notes/seat_evidence/` was already excluded
        elsewhere in the project while `experimental_notes/evidence/` was not,
        which is the `a prefix is not an identity` shape.

        Measured 2026-12-09: for the 1 declared entry point this KEEPS the 1
        real invoker and drops 20 data-file matches; for this module's own path
        it drops the single evidence match, which is exactly what M11 asserts.
        """
        if c.startswith("hooks/") or c.endswith(_SHELL_EXT):
            return True
        if pathlib.Path(c).name in {"Makefile", "makefile"}:
            return True
        try:
            with (REPO / c).open("rb") as fh:
                return fh.read(2) == b"#!"
        except OSError:
            return False

    r = subprocess.run(["git", "grep", "-l", "-F", rel], cwd=REPO,
                       capture_output=True, text=True)
    for c in r.stdout.splitlines():
        if c == rel:
            continue
        src = (REPO / c).read_text(encoding="utf-8", errors="replace")
        if c.endswith(".py"):
            try:
                tree = ast.parse(src)
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                f = node.func
                nm = (f.attr if isinstance(f, ast.Attribute)
                      else f.id if isinstance(f, ast.Name) else "")
                if nm not in _SPAWN:
                    continue
                for seg in ast.walk(node):
                    if isinstance(seg, ast.Constant) and \
                            isinstance(seg.value, str) and rel in seg.value:
                        return True, f"{c} (spawns the path)"
            continue
        if not _is_invoking_surface(c):
            continue
        for line in src.splitlines():
            if rel in line and any(t in line for t in _INTERP):
                return True, f"{c} (command line, line-level match)"
    return False, ""


#: ★ THE BOARD'S OWN DECLARATION, NEVER A SECOND DERIVATION. `board_budget`
#: parses `GUARDS` out of `hooks/pre-commit`; re-parsing it here would be the
#: `do not re-derive a population a helper defines` failure this repository has
#: already paid for 3 times (373 here, 375 in chunked_board, 384 in cy_resume).
#: Imported LAZILY so a broken sibling cannot stop this module importing.
def _board_files() -> set[str]:
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_bb_for_standard", REPO / "bench" / "board_budget.py")
        bb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bb)
        return set(bb.board_files(REPO))
    except Exception:                                          # noqa: BLE001
        return set()


#: Every committed mutation harness, by the convention this project already
#: uses: a script whose module-level `MUTATIONS` sequence names the files it
#: reverts. A guard named by one has been SHOWN to go red, which is the
#: difference between a guard and a guard-shaped file.
def _mutation_harness_subjects() -> set[str]:
    """Guards a mutation harness actually RUNS, by AST and not by mention.

    ★ THE FIRST VERSION SELF-DEFEATED, 2026-12-09, and the failure is worth
    keeping. It counted any `test_*.py` MENTIONED in a `scripts/*mutation*.py`
    file -- so naming a guard as a NEGATIVE FIXTURE inside a mutation harness
    made that guard satisfy "is mutation-tested", and the mutation written to
    prove the clause bites reported a HOLE against itself. `a substring is not
    a call`, committed by the author of the clause 20 lines after writing it.

    A single-line `GUARD` text match was then too tight: the real harness
    assigns `GUARD = (REPO / "bench" / "tests"` and puts the filename on the
    NEXT line, so the name's own line holds no `GUARD` and both real guards
    vanished. Measured: mention 135, single-line 58, AST 47 -- and only the AST
    form both includes the 2 real guards and excludes the 2 fixtures.

    So: walk the harness, take every string constant assigned to a name
    containing GUARD, however many lines the expression spans.
    """
    import ast
    import re
    out: set[str] = set()
    d = REPO / "scripts"
    if not d.is_dir():
        return out
    name = re.compile(r"test_[\w.\-]+\.py")
    #: ★ A UNION OF 2 ROUTES, AND NEITHER ALONE IS ENOUGH -- MEASURED 2026-12-09.
    #: ROUTE A, the GUARD-named constant, finds 47 guards and is the only route
    #: that reaches `the_board_ceiling_mutations_2026-12-08.py`, whose pytest
    #: call passes a function PARAMETER (`run_guard(guard=None)`) so no
    #: module-level name flows into it.
    #: ROUTE B, the path that actually reaches a pytest call, finds 53 and is
    #: the only route that reaches `the_cy_gate_mutations_2026-11-02.py`, which
    #: names its guard `TEST` rather than `GUARD` -- 11 mutations on the cy
    #: monitor gate that a name-based predicate could not see, which is how P6
    #: came to look unverified when its evidence had existed since 2026-11-02.
    #: BOTH routes exclude a filename used only as a NEGATIVE FIXTURE inside a
    #: MUTATIONS entry, which is the self-reference that defeated the first
    #: version of this predicate.
    for p in sorted(d.glob("*mutation*.py")):
        try:
            body = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "MUTATIONS" not in body:
            continue
        try:
            tree = ast.parse(body)
        except SyntaxError:
            continue

        def _literals(node) -> set:
            return {s.value.strip() for s in ast.walk(node)
                    if isinstance(s, ast.Constant) and isinstance(s.value, str)
                    and name.fullmatch(s.value.strip())}

        #: module-level NAME -> the test filenames its value holds
        bound: dict = {}
        for node in tree.body:
            tgts = (node.targets if isinstance(node, ast.Assign)
                    else [node.target] if isinstance(node, ast.AnnAssign) else [])
            if not tgts or getattr(node, "value", None) is None:
                continue
            names = [t.id for t in tgts if isinstance(t, ast.Name)]
            lits = _literals(node.value)
            for nm in names:
                if lits:
                    bound.setdefault(nm, set()).update(lits)
                #: ROUTE A -- the name says GUARD, so the author said so
                if "GUARD" in nm:
                    out.update(f"bench/tests/{x}" for x in lits)

        #: ROUTE B -- the name reaches a call that also says "pytest"
        if "pytest" in body:
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                if not any(isinstance(s, ast.Constant) and s.value == "pytest"
                           for s in ast.walk(node)):
                    continue
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Name) and sub.id in bound:
                        out.update(f"bench/tests/{x}" for x in bound[sub.id])
    return out


def check() -> list[str]:
    """Every violation of the standard's own contract. Empty list means clean."""
    out: list[str] = []
    for pr in PRINCIPLES:
        if pr.status not in (ENFORCED, PARTIAL, UNENFORCED):
            out.append(f"{pr.pid} {pr.name}: unknown status {pr.status!r}")
        if pr.status in (ENFORCED, PARTIAL) and not pr.enforced_at:
            out.append(f"{pr.pid} {pr.name}: status {pr.status} with no "
                       f"enforcement point named")
        if pr.status in (PARTIAL, UNENFORCED) and len(pr.gap) < 40:
            out.append(f"{pr.pid} {pr.name}: status {pr.status} needs a gap "
                       f"reason of at least 40 characters, got {len(pr.gap)}")
        if pr.status == UNENFORCED and pr.enforced_at:
            out.append(f"{pr.pid} {pr.name}: UNENFORCED but names "
                       f"{len(pr.enforced_at)} enforcement point(s)")
        #: ★ AN `ENFORCED` CLAIM NEEDS EVIDENCE, 2026-12-09. Until this clause
        #: existed, declaring all 6 ENFORCED and blanking every gap left
        #: `check()` returning 0 findings -- measured by attacking it. The 3
        #: conditions are each a thing a string edit cannot fake.
        if pr.status == ENFORCED:
            if not pr.verified_by:
                out.append(f"{pr.pid} {pr.name}: ENFORCED names no verified_by "
                           f"guard, so the claim rests on the label alone")
            else:
                _board = _board_files()
                _mut = _mutation_harness_subjects()
                for rel in pr.verified_by:
                    if not _tracked(rel):
                        out.append(f"{pr.pid}: verified_by {rel} is not tracked "
                                   f"by git")
                    elif _board and rel not in _board:
                        out.append(f"{pr.pid}: verified_by {rel} is NOT on the "
                                   f"commit board, so nothing runs it per commit")
                if _mut and not any(rel in _mut for rel in pr.verified_by):
                    out.append(f"{pr.pid}: no verified_by guard of "
                               f"{list(pr.verified_by)} is named by any committed "
                               f"mutation harness, so none has been SHOWN to go "
                               f"red -- a guard that cannot fail is not a guard")
            if pr.debt is not None:
                _n, _producer = pr.debt
                if _n < 0 or len(_producer) < 12:
                    out.append(f"{pr.pid}: ENFORCED with debt {pr.debt!r} -- a "
                               f"debt needs a non-negative count and a producer")
        for ref in pr.enforced_at:
            rel, _, tail = ref.partition("::")
            if not _tracked(rel):
                out.append(f"{pr.pid}: {rel} is not tracked by git")
                continue
            if tail.startswith("literal:"):
                ok, why = _literal_present(rel, tail.split(":", 1)[1])
                if not ok:
                    out.append(f"{pr.pid}: {why}")
                continue
            if tail == "entrypoint":
                ok, where = _path_is_invoked(rel)
                if not ok:
                    out.append(f"{pr.pid}: {rel} is declared an entry point but "
                               f"NO other tracked file invokes its path")
                continue
            ok, why = _py_symbol_exists(rel, tail)
            if not ok:
                out.append(f"{pr.pid}: {why}")
                continue
            reached, where = _has_caller(rel, tail)
            if not reached:
                out.append(f"{pr.pid}: {rel}::{tail} exists but NO other tracked "
                           f"file calls it -- an addition nothing reaches")
        _rules = all_rules()
        for rid in pr.rules:
            if rid not in _rules:
                out.append(f"{pr.pid}: claims unknown advisory rule {rid!r}")
    for rid in all_rules():
        claimed = any(rid in pr.rules for pr in PRINCIPLES)
        if not claimed and rid not in EXTERNAL_ENFORCEMENT:
            out.append(f"advisory rule {rid} is claimed by no principle and has "
                       f"no external enforcement point")
    for rid, ref in EXTERNAL_ENFORCEMENT.items():
        rel, _, sym = ref.partition("::")
        ok, why = _py_symbol_exists(rel, sym)
        if not ok:
            out.append(f"external enforcement of {rid}: {why}")
    return out


def advisory_rule_coverage() -> dict[str, str]:
    """rule id -> where it is enforced, or the empty string if nowhere."""
    cov: dict[str, str] = {}
    for rid in all_rules():
        if rid in EXTERNAL_ENFORCEMENT:
            cov[rid] = EXTERNAL_ENFORCEMENT[rid]
            continue
        holders = [pr for pr in PRINCIPLES if rid in pr.rules]
        enforcing = [pr for pr in holders if pr.status in (ENFORCED, PARTIAL)]
        cov[rid] = ("; ".join(f"{pr.pid}:{pr.status}" for pr in enforcing)
                    if enforcing else "")
    return cov


def status_counts() -> dict[str, int]:
    c = {ENFORCED: 0, PARTIAL: 0, UNENFORCED: 0}
    for pr in PRINCIPLES:
        c[pr.status] = c.get(pr.status, 0) + 1
    return c


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    findings = check()
    if "--brief" in argv:
        c = status_counts()
        print(f"development standard: {len(PRINCIPLES)} principle(s) -- "
              f"{c[ENFORCED]} enforced, {c[PARTIAL]} partial, "
              f"{c[UNENFORCED]} unenforced; {len(findings)} violation(s)")
        return 1 if findings and "--check" in argv else 0
    print("THE DEVELOPMENT STANDARD -- 5 principles, 2026-12-08")
    print(f"answering advisory {ADVISORY_STEM}")
    print()
    for pr in PRINCIPLES:
        print(f"  [{pr.status:10s}] {pr.pid} {pr.name}   rules={','.join(pr.rules)}")
        for ref in pr.enforced_at:
            print(f"               enforced at {ref}")
        if pr.gap:
            print(f"               GAP: {pr.gap[:150]}")
    print()
    print("ADVISORY RULE COVERAGE")
    for rid, where in advisory_rule_coverage().items():
        print(f"  {rid}: {where or 'NOWHERE'}   -- {all_rules()[rid][:70]}")
    print()
    if findings:
        print(f"★ {len(findings)} VIOLATION(S) OF THE STANDARD'S OWN CONTRACT:")
        for f in findings:
            print(f"    {f}")
    else:
        print("★ 0 violations: every claimed enforcement point exists and is reached.")
    return 1 if findings and "--check" in argv else 0


if __name__ == "__main__":
    raise SystemExit(main())
