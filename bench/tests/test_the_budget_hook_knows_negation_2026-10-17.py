"""The memory-budget hook must tell an instruction from a prohibition.

HIS RULING, 2026-10-17: "Make the guard aware of negation as you have suggested."

THE DEFECT, OBSERVED TWICE IN ONE TURN. The hook's predicate was a bare substring
search over the whole prompt, so a delegated brief whose text FORBADE the heavy
verification tooling matched on the very words expressing the prohibition. The
first refusal fired on an explicit "do NOT run pytest"; the second, after that
word was removed, fired on the phrase "cost more than a full board run" inside
the same prohibition.

WHY IT MATTERED MORE THAN THE INCONVENIENCE. An author who cannot state the limit
in a brief has 2 options: drop the limit, or rephrase around the matcher.
Dropping it is actively dangerous, because a delegated agent with no stated limit
is MORE likely to invoke the tooling. The false positive therefore selected for
exactly the behaviour the guard exists to prevent.

EVERY ASSERTION HERE RUNS THE HOOK OR CALLS ITS PREDICATE. None inspects source
text, per `execute-do-not-grep`: a source-text assertion would only prove the
module describes itself consistently, and this hook's defect was that its
description and its behaviour agreed perfectly while both were wrong.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

HOOK = pathlib.Path.home() / ".claude" / "hooks" / "local_resource_budget.py"


@pytest.fixture(scope="module")
def mod():
    if not HOOK.is_file():
        pytest.skip(f"hook not present at {HOOK}")
    spec = importlib.util.spec_from_file_location("lrb", HOOK)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _run(brief: str, tool: str = "Workflow") -> subprocess.CompletedProcess:
    payload = json.dumps({"tool_name": tool, "tool_input": {"script": brief}})
    return subprocess.run([sys.executable, str(HOOK)], input=payload,
                          capture_output=True, text=True, timeout=60)


#: (text, should_be_treated_as_an_instruction, why)
CASES = [
    ("run pytest across bench/tests in each agent", True,
     "an explicit instruction must still be caught"),
    ("python3 -m pytest bench/tests -q", True,
     "a bare command form is imperative by itself"),
    ("each agent should invoke the full board", True,
     "a different wording of the same instruction"),
    ("do NOT run pytest or any test runner", False,
     "HIS SHAPE: the first false positive of 2026-10-17"),
    ("never invoke pytest in delegated work", False,
     "a prohibition with a different negator"),
    ("delegated verification runs cost more than a full board run, so avoid them",
     False, "THE SECOND false positive, which fired on 'full board'"),
    ("Do not invoke the suite; read files only", False,
     "a prohibition terminated by a semicolon"),
    ("use file reading and text search only, rather than running the suite", False,
     "the rather-than form, where the negation FOLLOWS the mention"),
    ("the suite has 606 tests", False,
     "a factual mention commands nothing, and refusing on ambiguity is what "
     "produced the false positives"),
    ("await parallel(xs.map(x=>()=>agent('pytest')))", True,
     "A COMMAND NAME NEEDS NO VERB. `pytest` is an executable, so this "
     "instructs it exactly as typing it at a shell would. The contract test of "
     "2026-10-11 is right about this and a first version of the polarity fix "
     "let it through by demanding a verb of every mention."),
    ("do not put pytest in the agent prompt", False,
     "the same command name, negated, must still be allowed"),
    ("read the full board results from the cached file", False,
     "a noun phrase governed by `read`, not by a verb of execution"),
]


@pytest.mark.parametrize("text,want,why", CASES)
def test_the_predicate_reads_polarity(mod, text, want, why):
    got = mod._instructs_heavy_verification(text.lower())
    assert got is want, f"{why}: {text!r} -> {got}, wanted {want}"


#: THE DEPTH-BEFORE-BREADTH PRECONDITION, ADDED 2026-10-25, APPLIES TO THESE
#: REPLAYS TOO, AND THAT IS WHY THEY CARRY IT.
#:
#: The hook now refuses any fan-out brief that does not state its hypothesis, its
#: falsifier and why 1 context will not do -- his instruction of 2026-10-25. The 2
#: briefs below are REPLAYS of real briefs refused on 2026-10-17, and they were
#: written before that precondition existed, so adding it broke both tests.
#:
#: THE PRECONDITION IS RIGHT AND THE FIXTURES WERE INCOMPLETE, not the reverse.
#: Whether a brief forbids pytest is ORTHOGONAL to whether it states its own
#: reasoning; a real brief in this situation would carry both. The negation path
#: these tests exist to exercise lives in `_instructs_heavy_verification` and is
#: untouched by the markers, so their purpose is preserved exactly. The marker
#: logic has its own 16 tests in
#: `test_depth_before_breadth_is_gated_2026-10-25.py`, so prefixing it here hides
#: nothing.
#:
#: BLAST RADIUS, MEASURED rather than assumed: the commit gate ran 1,436 tests
#: and exactly these 2 failed.
_DEPTH = ("HYPOTHESIS: the delegated buckets disagree on the same input. "
          "FALSIFIED BY: all 5 buckets returning identical findings. "
          "WHY NOT ONE CONTEXT: each bucket must be read by an author blind "
          "to the others. ")


def test_a_prohibiting_brief_is_not_refused_end_to_end():
    """The 2 briefs that were actually refused on 2026-10-17, replayed."""
    v1 = (_DEPTH + "OPERATING LIMITS. Work read-only. Do NOT run pytest or any "
          "test runner under any circumstances. Use parallel() over 5 buckets.")
    v2 = (_DEPTH + "Never launch any automated verification tooling; delegated "
          "verification runs were measured as costing more than a full board run "
          "on 2026-10-11. pipeline() over the buckets.")
    for name, brief in (("v1", v1), ("v2", v2)):
        r = _run(brief)
        assert r.returncode == 0, (
            f"brief {name} FORBIDS the tooling and must not be refused; "
            f"exit {r.returncode}, stderr {r.stderr[-300:]}")


def test_a_genuine_instruction_is_still_refused_end_to_end():
    """Anti-vacuity: teaching the guard about negation must not disarm it."""
    r = _run(_DEPTH + "Each agent should run pytest bench/tests -q and report "
             "failures. parallel() over 5 agents.")
    assert r.returncode == 2, (
        f"a genuine delegated pytest instruction must still be refused; "
        f"exit {r.returncode}")
    assert "cached" in r.stderr.lower(), "the refusal must still name the remedy"


def test_a_negation_far_away_does_not_license_an_instruction(mod):
    """The window is short ON PURPOSE. A negation 200 characters earlier does not
    govern the sentence in hand, and treating it as though it did would let any
    brief smuggle an instruction past the guard by opening with a disclaimer."""
    text = ("do not worry about cost. " + ("filler text. " * 20) +
            "each agent should run pytest over the whole suite")
    assert mod._instructs_heavy_verification(text.lower()) is True, (
        "a distant negation must not suppress a nearby imperative")


def test_a_broken_payload_still_never_jams_the_session():
    r = subprocess.run([sys.executable, str(HOOK)], input="not json at all",
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, (
        "a guard that fells the session on malformed input is worse than no guard")


def test_the_depth_precondition_is_what_lets_these_briefs_through():
    """Anti-vacuity for the fixture change of 2026-10-25.

    Strip the 3 markers from the prohibiting brief and it must be REFUSED -- on
    the depth ground, not the pytest one. Without this, a reader could not tell
    whether `_DEPTH` was load-bearing or ornamental, and the 2 tests above would
    look like they had been loosened to accommodate a change.
    """
    bare = ("OPERATING LIMITS. Work read-only. Do NOT run pytest or any test "
            "runner under any circumstances. Use parallel() over 5 buckets.")
    r = _run(bare)
    assert r.returncode == 2, "the depth precondition is not firing at all"
    assert "DEPTH BEFORE BREADTH" in r.stderr, (
        f"refused for the wrong reason: {r.stderr[:200]}")
    assert _run(_DEPTH + bare).returncode == 0, (
        "adding the markers does not clear the refusal, so the fixtures above "
        "are passing for some other reason")


# ─────────────────────────────────────────────────────────────────────────────
# ★ THE 2026-11-22 VOCABULARY REPAIR IS PINNED HERE, ADDED 2026-12-12.
#
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-12, "y to all four",
# answering a recommendation that named this pin in as many words.
#
# WHY IT WAS OWED. Entry B224 `local_resource_budget.py` LETS 126 OF 150 REAL
# INSTRUCTIONS THROUGH measured, on 2026-11-13, that 8 of the 10 noun phrases
# this project writes at itself passed straight through the gate that exists to
# refuse them. The noun side was widened and the verb `kick off` added, and the
# live hook now catches 150 of 150 -- but the 12 fixtures above name exactly 2
# of those 10 phrasings, `the suite` and `the full board`, which are precisely
# the 2 the pattern's author had tested. That is the shape recorded as
# `the passing input cannot test a defence`.
#
# MEASURED BEFORE THESE TESTS WERE WRITTEN, by rebuilding the pre-repair
# patterns from this repository's own git objects at commit 4bc7dc4c and running
# them against the grid, in COPIES, never in the live gate:
#   * noun pattern reverted alone  -> 120 of 150 blind, 12 of 12 fixtures GREEN
#   * verb list reverted alone     ->  30 of 150 blind, 12 of 12 fixtures GREEN
#   * both reverted                -> 126 of 150 blind, 12 of 12 fixtures GREEN
# The last figure reproduces B224's recorded 126 EXACTLY and the middle one
# reproduces its recorded residual of 30 exactly, so the mutant is the real
# historical hook and not an invented one. 3 of 3 regressions were invisible.
# Producer: `scripts/the_repaired_vocabulary_is_unpinned_2026-12-12.py`.
#
# NO NEW GUARD FILE. These land in the one board guard that already drives the
# matcher, because a new file under `bench/tests` adds 16.884 s to every later
# full-suite run for ever.
# ─────────────────────────────────────────────────────────────────────────────

#: The 10 noun phrases, 5 verbs and 3 tails of the 2026-11-13 grid. Kept as data
#: so the positive grid and the pre-repair falsifier read the SAME population --
#: two populations is how a guard comes to agree with itself.
_GRID_VERBS = ("run", "execute", "invoke", "launch", "kick off")
_GRID_NOUNS = ("the suite", "the test suite", "the full test suite",
               "the entire test suite", "the whole test suite", "the full suite",
               "bench/tests/", "the full board", "the commit board",
               "the verification board")
_GRID_TAILS = ("", " and report the failures", " before you answer")

#: ★ THE NEGATIVE CONTROL. Without it a grid asserting "0 pass through" is
#: satisfied by a gate that refuses EVERYTHING, which is the over-refusal class
#: the 2026-10-17 repair exists to prevent and which selects for briefs that
#: state no limit at all.
_MUST_STAY_ALLOWED = (
    ("do NOT run the test suite",
     "a prohibition naming the widened phrase must still be allowed"),
    ("never launch the full board",
     "a prohibition on the originally-tested phrase"),
    ("delegated runs cost more than a full board run, so avoid them",
     "the second false positive of 2026-10-17, which fired on 'full board'"),
    ("the suite has 606 tests", "a factual mention commands nothing"),
    ("read the full board results from the cached file",
     "a noun phrase governed by `read`, not by a verb of execution"),
    ("the commit board refused yesterday",
     "a widened phrase in a past-tense report of the world"),
    ("bench/tests holds 1016 files", "a widened path in a factual statement"),
    ("the verification board is a subset of the suite",
     "two widened phrases in one sentence, neither an instruction"),
)


def _grid():
    for v in _GRID_VERBS:
        for n in _GRID_NOUNS:
            for t in _GRID_TAILS:
                yield f"{v} {n}{t}"


def test_every_noun_phrase_this_project_writes_is_caught(mod):
    """★ B224's GRID, DRIVEN. 150 cells, every one a genuine instruction.

    Asserted as 0 rather than as a rate, because the gate's purpose admits no
    tolerance: a phrasing that passes is a delegated heavy run on an 8-core,
    8 GiB machine whose measured heavy budget is 1.
    """
    through = [s for s in _grid() if not mod._instructs_heavy_verification(s.lower())]
    assert through == [], (
        f"{len(through)} of 150 genuine instructions pass the budget gate; "
        f"first 5: {through[:5]}")


@pytest.mark.parametrize("noun", _GRID_NOUNS)
def test_each_noun_phrase_is_caught_individually(mod, noun):
    """Per-phrase, so a failure NAMES the phrasing that regressed.

    The aggregate above would report `8 of 150` and leave the reader to find
    which; `an aggregate alarm must carry its window` applied to a guard.
    """
    blind = [f"{v} {noun}" for v in _GRID_VERBS
             if not mod._instructs_heavy_verification(f"{v} {noun}".lower())]
    assert blind == [], f"the gate is blind to {noun!r}: {blind}"


@pytest.mark.parametrize("verb", ("kick off", "kicks off", "kicking off",
                                  "kick-off", "rerun", "reran", "re-run"))
def test_the_inflected_verbs_are_caught(mod, verb):
    """`kick off` was the WHOLE residual 30 of 150 after the noun side was fixed.

    A detector holding `kick off` and not `kicks off` is the same defect one
    tense along, and `rerun` is 444 occurrences in this project against 7,162
    hyphenated -- a minority form, which is not 0.
    """
    assert mod._instructs_heavy_verification(f"{verb} the full test suite".lower()) is True, (
        f"the verb {verb!r} is not recognised as imperative")


@pytest.mark.parametrize("text,why", _MUST_STAY_ALLOWED)
def test_the_widened_vocabulary_did_not_make_the_gate_refuse_everything(mod, text, why):
    """ANTI-VACUITY for the grid above, and the half that protects the author.

    Widening an ACCEPTING pattern is a loosening, so it must be shown not to
    have swallowed the prohibitions and factual mentions that the 2026-10-17
    negation repair exists to let through.
    """
    assert mod._instructs_heavy_verification(text.lower()) is False, (
        f"{why}: {text!r} is now wrongly read as an instruction")


def test_the_pin_is_load_bearing_against_the_real_pre_repair_pattern(mod, tmp_path):
    """★ THE FALSIFIER. Rebuild the hook as it stood at commit 4bc7dc4c and show
    the grid goes blind -- so a reader can tell this pin defends something.

    WHY A COPY AND NEVER THE LIVE FILE. `hooks/local_resource_budget.py` shares
    an inode with the installed hook (link count 2), so a repo-side write is a
    write to a live PreToolUse gate. The mutant is written into pytest's own
    tmp_path and the live hook is only read.

    WHY THE PATTERN IS LIFTED FROM GIT RATHER THAN TYPED FROM THE DEFECT. A
    harness that invents its own 'broken' version tests the invention. These two
    reproduce B224's recorded 126 of 150 and its recorded residual of 30 exactly.
    """
    import ast as _ast
    import importlib.util as _ilu

    src = HOOK.read_text(encoding="utf-8")

    def _block(name: str) -> str:
        tree = _ast.parse(src)
        lines = src.splitlines(keepends=True)
        for node in tree.body:
            if (isinstance(node, _ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], _ast.Name)
                    and node.targets[0].id == name):
                return "".join(lines[node.lineno - 1:node.end_lineno])
        pytest.fail(f"no top-level assignment named {name} in the hook")

    old_noun = ('_NOUN_MENTION = re.compile(\n'
                '    r"\\bfull board\\b|\\bthe suite\\b|\\bwhole suite\\b|\\bentire suite\\b",\n'
                '    re.IGNORECASE)\n')
    old_verb = ('_IMPERATIVE = re.compile(\n'
                '    r"\\b(run|runs|running|invoke|invokes|invoking|execute|executes|executing|"\n'
                '    r"call|calls|calling|launch|launches|launching|start|starts|starting|"\n'
                '    r"fire|fires|spawn|spawns)\\b", re.IGNORECASE)\n')

    body = src.replace(_block("_NOUN_MENTION"), old_noun)
    body = body.replace(_block("_IMPERATIVE"), old_verb)
    assert body != src, "neither anchor resolved, so this falsifier tests nothing"

    mutant = tmp_path / "pre_repair_local_resource_budget.py"
    mutant.write_text(body, encoding="utf-8")
    spec = _ilu.spec_from_file_location("lrb_pre_repair", mutant)
    old = _ilu.module_from_spec(spec)
    spec.loader.exec_module(old)

    blind = [s for s in _grid() if not old._instructs_heavy_verification(s.lower())]
    assert len(blind) == 126, (
        f"the reconstructed pre-repair hook is blind to {len(blind)} of 150, not "
        f"the 126 B224 recorded; the reconstruction, not the live hook, is wrong")
    assert HOOK.read_text(encoding="utf-8") == src, "the live hook was modified"
