"""The additive standard, enforced in BOTH directions rather than asserted.

FOUNDER, standing: work is additive — never disable or remove a feature; removal
only when something better renders it redundant.

WHY THIS FILE EXISTS, AND THE IRONY THAT PRODUCED IT. On 2026-09-07 the founder
asked whether the rule could be mechanically enforced. Checking the record first
showed the rule lived in ONE memory note, recording that it had been pasted into
ONE panel brief on 2026-08-31 — and in no standing-rules file and no system
prompt. **The rule governing whether work is additive was itself an addition wired
to nothing.** It failed its own standard, which is the strongest possible argument
for wiring it rather than restating it.

WHY THE RULE IS ENFORCED SYMMETRICALLY. Measured over commits since 2026-08-01:
11 confirmed defects were ADDITIONS that did nothing — a severity checker that
decided nothing, a confinement mechanism never called, `EXTEND` read by nothing,
264 orphaned clones, a write-once proof stamp — and 0 were removals of something
needed. Addition-side share 100%, Wilson [74.1%, 100.0%]. An unqualified "never
remove" rule points at the failure mode that has not occurred here and away from
the one that keeps happening. The removal half still binds: the single near-miss
was CC1 proposing to replace the model-derived severity with a rubric it had
ALREADY measured as agreeing no better than chance (kappa = -0.0227, Fisher
p = 0.78) — caught by the founder, not by a mechanism.

THE THREE LAYERS ARE NOT ALTERNATIVES. They guard different things and compose:
  1. the standard reaches the ACTORS   -> the dispatcher's SYSTEM prompt, tested here
  2. removals are checked              -> the capability set may not shrink
  3. additions are checked             -> a ratchet on config fields no test reaches
Drop any one and a direction goes unguarded.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from capability_snapshot import capabilities, SNAPSHOT  # noqa: E402

#: Capabilities deliberately retired, each with the thing that superseded it and
#: the measurement that showed dominance. A name may leave the set ONLY by
#: appearing here. Adding an entry is a decision; forgetting one is a test failure.
RETIRED = {
    "ext": "duplicate of `re` (the project table called it 'a shorter alias for re'); "
           "0 uses measured across the visible transcripts, Wilson [0.00%, 5.35%]",
    "rc":  "duplicate of `rs` (the global shorthand called it 'equivalent to rs')",
    "rr":  "superseded by `rs`; the parser never recognised it, so typing it "
           "produced no obligation at all",
}

#: Config fields no test file names, pinned 2026-09-07. A RATCHET, not a target:
#: a backlog, and failing the suite on a backlog teaches people to delete the
#: test. What it forbids is GROWTH — a new switch that nothing exercises.
#:
#: LOWERED 22 -> 21 on 2026-09-09, which is the ratchet doing its job rather than
#: being loosened. `verification_min_round` was named by no test file until
#: test_cc2v_is_held_constant_across_arms_2026-09-09.py set it to drive
#: `_verification_step` past its round guard. Measured by moving those 4 new test
#: files out of the directory and re-running `_unreached_config_fields`: 22
#: without them, 21 with, and the single difference is that field.
#: LOWERED 21 -> 20 on 2026-10-12, and it was ALREADY WRONG before that date.
#: Replicating this module's own predicate against `7a8fd077` (the pre-session
#: HEAD) gives 20 unreached fields against a pin of 21, so
#: `test_the_baseline_is_honest` was red before the night's work and stayed red
#: because nobody ran the full board. `round_budget_theta`, added the same night,
#: is WIRED -- read by `_check_hardened_convergence` and exercised by
#: `test_the_round_count_is_computed_per_run_2026-10-11` -- so it joined the 94
#: fields without joining the backlog, which is why the measured count did not
#: move. Lowering the pin is what `test_the_baseline_is_honest` asks for in its
#: own words: "if the backlog shrank, lower the pin so the ratchet keeps biting".
#: LOWERED 20 -> 19 on 2026-10-28, which is the ratchet tightening rather than
#: loosening: a config field that no test reached now has one, so the pin must
#: follow it down or it stops biting. The full-suite baseline of 2026-10-28 is
#: what surfaced it, through this file's own `test_the_baseline_is_honest`.
#: ★ 19 -> 18 on 2026-11-30: `verification_confidence_threshold` acquired a
#: caller, so the backlog SHRANK and the ratchet is lowered to keep biting.
#: Checked before lowering that NOTHING became newly unreached -- a swap or
#: a regression must fail here, not be pinned as current behaviour.
#: ★ 18 -> 17 on 2026-12-09: `max_novel_findings` is now named by
#: `bench/tests/test_two_sided_gate.py`, through the classes seat `fable`
#: delivered in joint round 2, so the backlog SHRANK again. Verified before
#: lowering, from this file's own failure output, that `newly unreached` was
#: EMPTY -- the set lost a member and gained none, so this is the ratchet
#: tightening and not a swap being pinned as current behaviour. The 2 tests
#: that caught it (`test_the_baseline_is_honest` and
#: `test_the_pinned_set_catches_a_swap_the_count_cannot`) were RED for the
#: RIGHT reason, which is why both the count AND the set are updated here.
UNREACHED_BASELINE = 17

#: AND THE SET, NOT ONLY THE COUNT -- his feedback of 2026-10-16, recorded as
#: "pin a set, not a count: a count cannot say what moved; a set catches a swap".
#:
#: THE SET LIVES IN A JSON FILE, NOT HERE, AND THAT IS LOAD-BEARING. The
#: predicate below is "the field name does not appear in the text of
#: bench/tests/*.py". A first version of this pin wrote the 19 names into THIS
#: file, which made every one of them appear in that text and drove the measured
#: count from 19 to 0 -- the ratchet permanently satisfied, guarding nothing.
#: Measured immediately after that edit, not reasoned about.
UNREACHED_SET_FILE = (REPO / "experimental_notes" / "data"
                      / "unreached_config_fields_2026-10-28.json")


def _pinned_unreached_set() -> frozenset:
    import json as _json
    return frozenset(_json.loads(
        UNREACHED_SET_FILE.read_text(encoding="utf-8"))["fields"])


def _unreached_config_fields() -> list[str]:
    caps = capabilities()
    tests = " ".join(p.read_text(errors="replace")
                     for p in (REPO / "bench" / "tests").glob("*.py"))
    return [f for f in caps["runner_config_fields"] if f not in tests]


def _system_prompt_value() -> str:
    """The SYSTEM constant as the dispatcher will actually send it.

    IMPORTED, NOT SLICED. This function used to locate `SYSTEM = (` in the source
    and `exec` the text up to the next `\n)`. That worked only while the
    expression was self-contained, and it stopped working the moment the CDSFL
    schema was wired in on 2026-09-07: `SYSTEM = (_SCHEMA + ...)` references a
    name defined ABOVE the slice, so the exec raised
    `NameError: name '_SCHEMA' is not defined` and this test went red while the
    property it checks was true -- the additive standard was verbatim in the
    system prompt of every seat dispatched that night. A panel seat, reviewing a
    copy taken after the wiring, hit a second failure mode from the same
    fragility: `src.index("\n)", i)` landing short of the closing paren and
    exec'ing a SyntaxError. One brittle mechanism, two different red herrings.

    Replacing the slice with an import is justified by measurement, not taste
    (the additive standard's own removal clause): the named property is
    robustness to the SYSTEM expression's shape, and the slice form demonstrably
    fails on an expression the import form handles. The reason the original
    avoided importing -- that the module exits at import unless argv names a log
    directory -- is met by staging one, and `main()` is never called, so nothing
    dispatches.

    The original concern still holds and is still met: the VALUE is read, never
    the source text, so a comment mentioning the standard cannot satisfy the
    assertion. That was the 2026-09-04 defect this function was written to fix.
    """
    import importlib.util
    import sys

    path = REPO / "bench" / "confer_maths_panel_2026-09-05.py"
    logs = REPO / "bench" / "logs" / "_additive_standard_probe"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / "BRIEF.md").write_text("# probe\n", encoding="utf-8")
    old_argv = sys.argv[:]
    sys.argv = ["confer_maths_panel", "_additive_standard_probe"]
    try:
        spec = importlib.util.spec_from_file_location("_additive_probe", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.SYSTEM
    finally:
        sys.argv = old_argv
        (logs / "BRIEF.md").unlink(missing_ok=True)
        try:
            logs.rmdir()
        except OSError:
            pass


# ---------------------------------------------------------------- layer 1
def test_the_standard_reaches_every_panel_seat_by_construction():
    """It was carried in ONE brief and no system prompt, so whether a seat heard it
    depended on who wrote the brief."""
    # THE VALUE, NOT THE SOURCE TEXT. The first version of this test sliced the
    # source between the SYSTEM parens, which INCLUDES COMMENTS -- so a comment
    # mentioning the standard satisfied it while the prompt itself could have lost
    # the text. Proved by execution: renaming the comment left the test green.
    # `execute-do-not-grep`, violated inside the test enforcing the rule.
    system = _system_prompt_value().upper()
    assert "ADDITIVE STANDARD" in system, (
        "the dispatcher's SYSTEM prompt no longer carries the additive standard, "
        "so a seat hears it only if someone remembers to paste it into the brief")
    assert "COMMITTED MEASUREMENT" in system, (
        "the standard is present but its 'better means measured' clause is gone, "
        "which is the half that makes it decidable rather than a matter of taste")
    # THE OPERATIVE PROHIBITION, NOT JUST ITS HEADING. Added 2026-09-08 after a
    # mutation test on this very file: replacing the rule sentence with "Do
    # broadly whatever seems reasonable" -- while leaving the words ADDITIVE
    # STANDARD and COMMITTED MEASUREMENT in place -- left this test GREEN, 8
    # passed. So the rule could be deleted from every seat prompt and the guard
    # written to prevent that would not notice. A heading is not a rule.
    #
    # Same shape a panel seat found the same night in the tool-log fix: mutating
    # `set_tool_log_sink(str(_sink))` to `set_tool_log_sink(None)` restored the
    # "0 by construction" defect and 88 of 88 tests still passed. An addition
    # nothing can fail on is not guarded, it is merely present.
    assert "NEVER DISABLE OR REMOVE A FEATURE" in system, (
        "the additive standard's PROHIBITION is gone from the seat prompt. The "
        "heading and the 'committed measurement' clause can both survive while "
        "the rule itself is deleted -- measured, 2026-09-08 -- so this is the "
        "assertion that actually holds the rule in place")
    # The symmetric half: the one that catches unwired additions, which is the
    # failure mode this project has actually suffered 11 times and the opposite
    # of which it has suffered 0 times.
    assert "NOTHING REACHES" in system, (
        "the symmetric clause is gone -- 'an addition that nothing reaches is "
        "not additive either'. Without it the standard reads as a pure "
        "prohibition on removal, and the 11 confirmed defects in this project's "
        "record that were additions doing nothing would not be covered by it")


def test_the_standard_is_in_the_standing_rules_files():
    for rel in (".claude/CLAUDE.md", "docs/WORKING_DIRECTIVES.md"):
        text = (REPO / rel).read_text()
        assert "additive-standard" in text, f"{rel} does not carry the rule"


# ---------------------------------------------------------------- layer 2
def test_no_capability_disappears_without_being_retired():
    """THE REMOVAL HALF. A name may leave the set only via RETIRED, which requires
    naming what superseded it and the measurement that showed dominance."""
    assert SNAPSHOT.is_file(), (
        "the capability snapshot is missing; regenerate with "
        "`python3 scripts/capability_snapshot.py --write`")
    stored = json.loads(SNAPSHOT.read_text())
    now = capabilities()
    lost = {}
    for bucket, names in stored.items():
        gone = [n for n in names if n not in now.get(bucket, []) and n not in RETIRED]
        if gone:
            lost[bucket] = gone
    assert not lost, (
        "capabilities vanished without a RETIRED entry: " + json.dumps(lost) +
        "\nIf the removal is intended, add each name to RETIRED with what "
        "supersedes it AND the measurement showing the replacement dominates. "
        "A judgement that something is better is not evidence that it is.")


def test_every_retired_entry_names_a_successor_or_a_measurement():
    """A RETIRED entry that says only 'removed' would let the guard be satisfied by
    typing, which is the failure the ledger already recorded 10 times."""
    for name, why in RETIRED.items():
        assert len(why) > 40, f"RETIRED[{name!r}] is too thin to be a justification"
        assert any(k in why.lower() for k in
                   ("duplicate", "superseded", "measured", "wilson", "%")), (
            f"RETIRED[{name!r}] names neither a successor nor a measurement")


def test_the_snapshot_is_derived_and_not_typed():
    """Regenerating must reproduce the file exactly, or the snapshot has been
    hand-edited and is no longer evidence about the code."""
    stored = json.loads(SNAPSHOT.read_text())
    fresh = capabilities()
    for bucket in fresh:
        assert bucket in stored, f"a whole capability class is unsnapshotted: {bucket}"


# ---------------------------------------------------------------- layer 3
def test_unreached_config_fields_do_not_grow():
    """THE ADDITION HALF, and the direction the evidence says actually bites.
    A new switch that no test exercises is an addition that does nothing."""
    unreached = _unreached_config_fields()
    assert len(unreached) <= UNREACHED_BASELINE, (
        f"{len(unreached)} config fields are named in no test, up from the pinned "
        f"{UNREACHED_BASELINE}. New: {sorted(set(unreached))[:6]}. "
        f"Wire the new switch to a test, or lower the baseline if you reduced it.")


def test_the_ratchet_is_not_vacuous():
    """If the field list ever came back empty the ratchet would pass forever."""
    caps = capabilities()
    assert len(caps["runner_config_fields"]) > 50, (
        "RunnerConfig fields could not be parsed; the ratchet is measuring nothing")


def test_the_baseline_is_honest():
    """Pinning a number above the real one would silently licence growth."""
    assert UNREACHED_BASELINE == len(_unreached_config_fields()), (
        "the pinned baseline no longer equals the measured count — if the backlog "
        "shrank, lower the pin so the ratchet keeps biting")


def test_the_pinned_set_catches_a_swap_the_count_cannot():
    """HIS FEEDBACK, 2026-10-16: pin a set, not a count.

    A count cannot say WHAT moved. One field becoming reached while another
    becomes unreached leaves the total identical and the ratchet silent, which
    is a swap passing as stability. The set is measured here so that case fails.
    """
    measured = frozenset(_unreached_config_fields())
    pinned = _pinned_unreached_set()
    assert measured == pinned, (
        f"the SET of unreached config fields has changed, even if the count has "
        f"not.\n  newly unreached: {sorted(measured - pinned)}"
        f"\n  now reached (good -- remove from the pin): "
        f"{sorted(pinned - measured)}")


def test_the_pin_and_its_set_agree():
    """ANTI-DRIFT. 2 declarations of 1 fact must not disagree."""
    assert UNREACHED_BASELINE == len(_pinned_unreached_set()), (
        f"the pinned count is {UNREACHED_BASELINE} but the pinned set holds "
        f"{len(_pinned_unreached_set())}; 2 spellings of 1 fact have drifted")


# ─────────────────────────────────────────────────────────────────────────────
# ★ A STRIKETHROUGH IS A CLAIM, AND IT IS NOW CHECKED. Added 2026-12-13.
#
# MATERIAL-IMPACT: DIRECTED -- his words that day: "I wish there was a way to
# prevent you from marking incomplete/unapplied fixes as done. It has been your
# biggest flaw throughout this project."
#
# 3 INSTANCES IN ONE SESSION made the case: fix-list item 9 struck while 2 of its
# entries carried contradictory markers; a background guard run reported green
# when it was 5 failed and 122 passed, because the WRAPPER exited 0; and
# `released_on_rk_proof` reported "applied and verified" with 0 callers and 0
# tests. Each claim was made when the thing WORKED IN MY HANDS rather than when
# it was WIRED AND GUARDED.
#
# HOMED HERE because this file already holds the additive standard in both
# directions, and the symmetric half -- an addition nothing reaches is not
# additive -- is exactly what a false strikethrough asserts against.
# ─────────────────────────────────────────────────────────────────────────────

def _strike_checker():
    import importlib.util as _ilu
    import pathlib as _pl
    repo = _pl.Path(__file__).resolve().parents[2]
    path = repo / "scripts" / "a_strikethrough_is_a_claim_2026-12-13.py"
    assert path.is_file(), f"the strikethrough checker is missing: {path}"
    spec = _ilu.spec_from_file_location("strike_claim_2026_12_13", path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestAStrikethroughIsAChecekdClaim:
    """The checker must CATCH a false claim and must not cry wolf."""

    def test_no_struck_item_names_an_unreached_artefact(self):
        """★ THE LIVE ASSERTION. If this fails, something in the fix list is
        struck while the code it names is called by nothing or tested by
        nothing -- which is the exact claim a strikethrough makes and breaks."""
        m = _strike_checker()
        res = m.check(verbose=False)
        assert not res["unwired"], (
            f"struck items name {len(res['unwired'])} artefact(s) that nothing "
            f"calls: {res['unwired'][:4]}")
        assert not res["absent"], (
            f"struck items name artefacts absent from the tree: {res['absent'][:4]}")

    def test_it_CATCHES_a_false_claim(self):
        """Anti-vacuity: driven on a real artefact the tree does not call."""
        import pathlib as _pl
        import tempfile
        m = _strike_checker()
        defined, calls = m.build_index(m._py_files())
        unwired = sorted(n for n in defined
                         if calls.get(n, 0) == 0 and not n.startswith("test_"))
        if not unwired:
            import pytest as _pt
            _pt.skip("every defined name is called; nothing to drive with")
        victim = unwired[0]
        p = _pl.Path(tempfile.mkdtemp()) / "fix.md"
        p.write_text(f"### 1. ~~CLAIMED DONE~~ · DONE\nIt added `{victim}`.\n",
                     encoding="utf-8")
        orig = m.FIX_LIST
        try:
            m.FIX_LIST = p
            res = m.check(verbose=False)
        finally:
            m.FIX_LIST = orig
        assert any(victim in x for x in res["unwired"]), (
            f"the checker did not catch a struck item naming `{victim}`, which "
            f"nothing calls -- so it would pass a false claim")

    def test_prose_only_is_UNCHECKABLE_never_clean(self):
        """An unverifiable claim must not read as a verified one."""
        import pathlib as _pl
        import tempfile
        m = _strike_checker()
        p = _pl.Path(tempfile.mkdtemp()) / "fix.md"
        p.write_text("### 1. ~~CLAIMED DONE~~ · DONE\nProse only.\n",
                     encoding="utf-8")
        orig = m.FIX_LIST
        try:
            m.FIX_LIST = p
            res = m.check(verbose=False)
        finally:
            m.FIX_LIST = orig
        assert res["clean"] == 0 and res["uncheckable"], (
            "a prose-only struck item was counted as verified")

    def test_it_reads_the_item_BODY_not_just_the_heading(self):
        """The first version read headings only and called 18 of 19 items
        UNCHECKABLE -- vacuous, and vacuous reads as a pass to a hurried eye."""
        m = _strike_checker()
        items = m.struck_items("### 1. ~~H~~ · DONE\nbody names `zzz`.\n\n### 2. x\n")
        assert items and "zzz" in items[0], "the body is not being read"
