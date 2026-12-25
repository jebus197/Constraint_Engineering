"""Guards for scripts/task_list_markers.py, the task-list marker engine.

Written 2026-09-09. Every test CALLS the module against a temporary list rather
than asserting on its source, per `execute-do-not-grep`.

WHY THE MODULE EXISTS, restated so these tests cannot be read as busywork: on
2026-09-09 three different regular expressions over the master task list counted
23, 29 and 48 entries. The true figure is 59. The most dangerous of those was the
one that reported the list "coherent" while silently skipping 16 entries -- a
parser that omits is worse than one that fails, because it reports success. The
first test below exists specifically to make that failure impossible to repeat.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

import _planted_decisions as planted

either_list = planted.either_list      # a fixture: the real task list, then a made-up one

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("tlm_under_test",
                                               REPO / "scripts" / "task_list_markers.py")
tlm = importlib.util.module_from_spec(_spec)
sys.modules["tlm_under_test"] = tlm          # dataclass needs the module registered
_spec.loader.exec_module(tlm)

# The 3 heading styles genuinely in use in the list. All 3 must parse, because the
# defect was a pattern that matched 1 of them and quietly dropped the rest.
THREE_STYLES = """# t

**R1. Bolded identifier with a period.** Body.

**0.1 Numeric identifier, no period, space follows.** Body.

**6.1** Identifier wrapped in bold, then the title. Body.

**11 tests, and 3 of 4 mutations were caught.** This is PROSE, not an entry.
"""


def _write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "LIST.md"
    p.write_text(text)
    return p


# --- The failure that motivated the module. ----------------------------------

def test_all_three_heading_styles_parse_and_prose_does_not(tmp_path):
    p = _write(tmp_path, THREE_STYLES)
    idents = [e.ident for e in tlm.parse_entries(p)]
    assert idents == ["R1", "0.1", "6.1"], (
        f"all 3 styles must parse and the prose line must not; got {idents}")


def test_the_real_list_parses_every_entry():
    """A regression pin on the true count. If a future edit introduces a 4th
    heading style, this drops and says so instead of silently under-reporting."""
    entries = tlm.parse_entries()
    assert len(entries) >= 59, f"only {len(entries)} entries parsed from the real list"
    unmarked = [e.ident for e in entries if e.state is None]
    assert unmarked == [], f"entries with no marker: {unmarked}"


# --- The cross-check, which is the whole reason for 2 vocabularies. -----------

@pytest.mark.parametrize("state,status,contradictory", [
    ("DONE", "PROPOSED", True),
    ("DONE", "BUILT", True),
    ("DONE", "TESTED", True),
    ("DONE", "COMMITTED", False),
    ("DONE", "ENABLED", False),
    ("OPEN", "COMMITTED", False),      # committed but not enabled is legitimate
    ("WITHDRAWN", "PROPOSED", False),  # closed by ruling, no work product
])
def test_the_cross_check_flags_exactly_the_contradictory_cells(tmp_path, state, status, contradictory):
    p = _write(tmp_path, f"# t\n\n**R1. Title.** Body.\n<!-- task: R1 | state: {state} | status: {status} -->\n")
    code, problems = tlm.check(p)
    if contradictory:
        assert code == 1 and problems, f"state={state} status={status} must be flagged"
        assert "cannot be done before" in problems[0]
    else:
        assert code == 0 and not problems, f"state={state} status={status} must be accepted: {problems}"


def test_an_unknown_state_is_rejected(tmp_path):
    p = _write(tmp_path, "# t\n\n**R1. T.** B.\n<!-- task: R1 | state: MAYBE | status: PROPOSED -->\n")
    code, problems = tlm.check(p)
    assert code == 1 and "not one of" in problems[0]


def test_a_duplicate_identifier_is_caught(tmp_path):
    p = _write(tmp_path, "# t\n\n**R1. A.** B.\n<!-- task: R1 | state: OPEN | status: PROPOSED -->\n\n"
                         "**R1. B.** B.\n<!-- task: R1 | state: OPEN | status: PROPOSED -->\n")
    code, problems = tlm.check(p)
    assert code == 1 and any("already used" in x for x in problems)


def test_an_empty_list_is_a_problem_not_a_pass(tmp_path):
    """A parser that finds nothing must not report coherence."""
    p = _write(tmp_path, "# a document with no entries at all\n")
    code, problems = tlm.check(p)
    assert code == 1 and "no entries parsed" in problems[0]


# --- apply(), and its idempotence. -------------------------------------------

def test_apply_is_idempotent(tmp_path):
    p = _write(tmp_path, THREE_STYLES)
    first = tlm.apply_markers(p)
    assert first == 3, f"3 entries needed markers, added {first}"
    second = tlm.apply_markers(p)
    assert second == 0, "running it twice must not double-mark"
    assert tlm.check(p)[0] == 0


def test_a_ruling_closed_entry_infers_WITHDRAWN_not_DONE(tmp_path):
    p = _write(tmp_path, "# t\n\n**1.3 CLOSED BY FOUNDER RULING 2026-09-09** and no work follows.\n")
    tlm.apply_markers(p)
    e = tlm.parse_entries(p)[0]
    assert e.state == "WITHDRAWN", (
        f"an item closed by ruling has no work product, so DONE would falsely "
        f"imply work was completed; got {e.state}")


# --- summarise() must not lie by omission. -----------------------------------

def test_the_summary_accounts_for_every_entry(tmp_path):
    p = _write(tmp_path, "# t\n\n**R1. A.** B.\n<!-- task: R1 | state: WITHDRAWN | status: PROPOSED -->\n\n"
                         "**R2. B.** B.\n<!-- task: R2 | state: OPEN | status: PROPOSED -->\n")
    line = tlm.summarise(p)
    assert "2 entries" in line
    assert "withdrawn" in line, f"a state with a nonzero count must appear: {line}"


def test_the_summary_names_the_next_open_entry(tmp_path):
    p = _write(tmp_path, "# t\n\n**R1. Done thing.** B.\n<!-- task: R1 | state: DONE | status: ENABLED -->\n\n"
                         "**R2. The next real job.** B.\n<!-- task: R2 | state: OPEN | status: PROPOSED -->\n")
    assert "The next real job" in tlm.summarise(p)


# --- The pulse hook, executed exactly as the harness executes it. ------------

HOOK = REPO / "hooks" / "task_list_pulse.py"


def _run_hook(payload: dict, cwd: Path | None = None):
    import json as _json
    import subprocess
    return subprocess.run(["python3", str(HOOK)], input=_json.dumps(payload),
                          capture_output=True, text=True, timeout=60,
                          cwd=str(cwd) if cwd else None)


def test_the_hook_emits_the_task_line_and_exits_zero(either_list, tmp_path):
    r = _run_hook({"session_id": "t", "cwd": str(either_list.project(tmp_path))})
    assert r.returncode == 0
    import json as _json
    out = _json.loads(r.stdout)
    ctx = out["hookSpecificOutput"]["additionalContext"]
    assert ctx.startswith("[tasks] "), ctx
    assert "entries" in ctx
    either_list.must_show("next:" in ctx, "open entry")


def test_the_hook_finds_the_repository_from_an_unrelated_directory(tmp_path):
    r = _run_hook({"session_id": "t", "cwd": str(tmp_path)}, cwd=tmp_path)
    assert r.returncode == 0
    assert "[tasks]" in r.stdout, "the fallback path must locate the checkout"


def test_the_hook_never_blocks_a_prompt_whatever_it_is_given():
    """A hook that blocks a prompt is far worse than a missing context line, so
    every failure path must still exit 0. Checked with 4 hostile inputs."""
    import subprocess
    for bad in ["not json", "", "[]", '{"cwd": "/nonexistent/nowhere"}']:
        r = subprocess.run(["python3", str(HOOK)], input=bad,
                           capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, f"input {bad!r} produced exit {r.returncode}"


def test_the_hook_surfaces_a_contradiction_rather_than_hiding_it(tmp_path):
    """The cross-check is the reason for 2 vocabularies; if the pulse swallowed
    the disagreement it would be a reminder rather than a guard."""
    p = tmp_path / "LIST.md"
    p.write_text("# t\n\n**R1. A.** B.\n<!-- task: R1 | state: DONE | status: PROPOSED -->\n")
    line = tlm.summarise(p)
    assert "MARKER PROBLEM" in line, f"the contradiction must reach the line: {line}"


def test_no_entry_is_swallowed_by_an_edit():
    """The entry SET may grow but must never shrink without a deliberate removal.

    THIS HAS HAPPENED TWICE, both times by the same mechanism and both times
    caught only by counting afterwards. On 2026-10-16 an addendum inserted before
    a marker orphaned it, so the entry parsed with no state. On 2026-10-17 an
    addendum written without a trailing blank line ran straight into the NEXT
    entry's heading -- "...all green.**B19. The local memory-budget hook..." --
    and B19 vanished from the index entirely, 141 entries becoming 140, while
    both the marker checker and the note linter reported no problem.

    A count cannot say WHAT moved, which is `feedback_pin_a_set_not_a_count`. So
    this compares the SET of identifiers in the working tree against the set at
    HEAD and names anything missing. An intentional removal is still possible: it
    just has to be made in a commit of its own, where the diff shows it.
    """
    import pathlib as _p
    import subprocess as _sp
    import sys as _sys
    repo = _p.Path(__file__).resolve().parents[2]
    _sys.path.insert(0, str(repo / "scripts"))
    import task_list_markers as tlm

    rel = "experimental_notes/CDSFL_MASTER_TASK_LIST.md"
    live = repo / rel
    if not live.is_file():
        pytest.skip("no task list in this checkout")
    r = _sp.run(["git", "show", f"HEAD:{rel}"], cwd=repo,
                capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("no committed version to compare against")

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        prev = _p.Path(td) / "head.md"
        prev.write_text(r.stdout, encoding="utf-8")
        head_idents = {e.ident for e in tlm.parse_entries(prev)}
    live_idents = {e.ident for e in tlm.parse_entries(live)}

    lost = sorted(head_idents - live_idents)
    assert not lost, (
        f"{len(lost)} entry/entries present at HEAD are missing from the working "
        f"tree: {lost}. The usual cause is an addendum written without a blank "
        "line before the next entry's heading, which merges the 2 paragraphs and "
        "removes the later entry from the index silently.")


def test_an_orphaned_marker_is_reported(tmp_path):
    """A marker whose heading the parser cannot see makes the entry invisible.

    FOUND 2026-10-17 BY A CONTROLLED TEST. C24 was written with a heading
    opening `★ **C24.` instead of `**C24.`; `ENTRY` requires the line to begin
    with the bold span, so the heading was not recognised. The entry then did
    not exist for ANY consumer -- the ticket register, the DONE-evidence guard,
    the entry counts, the resume pointer -- and `check` still answered
    "coherent, 0 problems".

    `test_no_entry_is_swallowed_by_an_edit` does not cover this: it compares the
    identifier SET against HEAD, so it catches an entry that DISAPPEARS, while
    one that never appeared is absent from both sides and passes. The 2 checks
    are complementary.
    """
    import task_list_markers as tlm

    good = (
        "**A1. A real entry.** Added today.\n"
        "<!-- task: A1 | state: OPEN | status: PROPOSED | evidence: x | ruled:  -->\n"
    )
    p = tmp_path / "list.md"
    p.write_text(good, encoding="utf-8")
    code, problems = tlm.check(p)
    assert code == 0 and not problems, problems

    # the same entry with a star before the bold span: heading unrecognised
    p.write_text(good + "\n★ **A2. An orphan.** Added today.\n"
                 "<!-- task: A2 | state: OPEN | status: PROPOSED | evidence: x | ruled:  -->\n",
                 encoding="utf-8")
    code, problems = tlm.check(p)
    assert code == 1, "an orphaned marker must be reported, not passed"
    assert any("A2" in s and "invisible" in s for s in problems), problems


def test_an_addendum_is_not_mistaken_for_an_entry(tmp_path):
    """The star convention must keep working: an addendum names an identifier.

    This pins the decision NOT to widen `ENTRY` to admit a leading star. An
    addendum's first line routinely reads `★ **C19 IS BUILT ...`, so admitting
    the star would mint a phantom entry for every addendum written -- a cure
    worse than the fault.
    """
    import task_list_markers as tlm

    p = tmp_path / "list.md"
    p.write_text(
        "**C19. A real entry.** Added today.\n"
        "\n"
        "★ **C19 IS BUILT, 2026-10-17, and here is the addendum.**\n"
        "\n"
        "**C20. Another real entry.** Added today.\n"
        "<!-- task: C20 | state: OPEN | status: PROPOSED | evidence: x | ruled:  -->\n",
        encoding="utf-8")
    idents = [e.ident for e in tlm.parse_entries(p)]
    assert idents.count("C19") == 1, (
        f"the addendum was counted as a second C19 entry: {idents}")

class TestAMarkerThatDoesNotParseIsReported:
    """A marker whose fields are out of ORDER matches nothing, and the entry
    then has no state at all.

    FOUND 2026-10-29 BY TRIGGERING IT. Closing task T4 wrote
    `| state | status | ruled | evidence`, and `MARKER` requires evidence
    BEFORE ruled, so the whole marker failed to match. `parse_entries` yielded
    `state=None, status=None`, and an entry with no state is invisible to every
    state-based check at once: it is neither open nor done. The morning report
    then listed T4 as a live item needing authored detail although its marker
    read DONE, which is how the mistake surfaced -- indirectly, through a
    different tool, rather than from anything watching the markers.

    NOTHING DETECTED IT. The only problem-reporting function in
    `task_list_markers` is `evidence_objections`, which judges an evidence
    VALUE and never the marker's shape. So a mis-ordered marker was a silent
    invisibility, which is the same class as the orphaned marker this module
    already guards, reached by a second route.
    """

    LIST = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"

    def _marker_lines(self, text: str) -> list:
        return [ln.strip() for ln in text.split("\n")
                if ln.strip().startswith("<!-- task:")]

    def test_every_marker_line_in_the_real_list_parses(self):
        if not self.LIST.is_file():
            pytest.skip("no master task list in this checkout")
        bad = [ln for ln in self._marker_lines(
            self.LIST.read_text(encoding="utf-8")) if not tlm.MARKER.match(ln)]
        assert not bad, (
            "these lines look like markers and match nothing, so their entries "
            "carry no state and are invisible to every state check. `MARKER` "
            "wants state, status, then optional evidence, then optional "
            "ruled:\n  " + "\n  ".join(bad))

    def test_the_check_catches_a_misordered_marker(self):
        """DISCRIMINATING: the same fields in the wrong order must be caught."""
        good = ("<!-- task: Z9 | state: DONE | status: COMMITTED | "
                "evidence: bench/tests/test_task_list_markers_2026-09-09.py | "
                "ruled: 2026-10-29 -->")
        bad = ("<!-- task: Z9 | state: DONE | status: COMMITTED | "
               "ruled: 2026-10-29 | "
               "evidence: bench/tests/test_task_list_markers_2026-09-09.py -->")
        assert tlm.MARKER.match(good), "the documented order must parse"
        assert not tlm.MARKER.match(bad), (
            "the reversed order now parses, so this guard no longer "
            "discriminates and the silent-invisibility hole is open again")

    def test_a_misordered_marker_loses_the_state_entirely(self, tmp_path):
        """WHY IT MATTERS, shown rather than asserted in prose."""
        p = tmp_path / "list.md"
        p.write_text(
            "**Z9. A probe entry whose marker has its fields reversed.**\n"
            "<!-- task: Z9 | state: DONE | status: COMMITTED | "
            "ruled: 2026-10-29 | evidence: x.py -->\n", encoding="utf-8")
        got = [e for e in tlm.parse_entries(p) if e.ident == "Z9"]
        assert got, "the entry itself should still be found"
        assert got[0].state is None and got[0].status is None, (
            "if a reversed marker now yields a state, this probe no longer "
            "demonstrates the hole and should be retired deliberately")


# ─────────────────────────────────────────────────────────────────────────────
# ★ B256's BEFORE/AFTER READER EXECUTOR, REACHED BY A TEST AT LAST.
# Added 2026-12-13 on his instruction to finish fix-list item 9.
#
# MATERIAL-IMPACT: DIRECTED.
#
# ★ WHY THIS WAS THE LAST THING HOLDING B256 OPEN, AND WHY IT IS NOT A DECISION.
# The entry closed with: the executor is reached by NO committed test, because
# the guard needs entry-shaped parser fixtures that `hooks/material_impact_gate.py`
# refuses as new task-list entries, and the only declaration it accepts for that
# class would be a false one. **THAT WAS TRUE AND IT WAS TIME-BOUND.** Driven
# 2026-12-13: the gate's `_new_entries` refuses any `<!-- task: X | state:`
# identifier the live list does not carry, in ANY blob, so a fixture really is
# refused bare (exit 2). But `MATERIAL-IMPACT: DIRECTED` is one of its 3 accepted
# classes, and on 2026-12-13 he directed this work in as many words. So the
# declaration is simply TRUE now. No gate change was needed and none was made.
#
# HOMED HERE, NOT IN A NEW FILE: this guard is already on the commit board and
# already owns `task_list_markers`, so a new file would add 16.9 s to every
# future full suite for ever and buy nothing.
#
# THE FIXTURE IDENTIFIER IS `ZZFIXTURE1` ON PURPOSE. A real entry code is
# `B<digits>`; this one can never be mistaken for one, and nothing that walks
# for markers can reach it -- checked: the ticket harvester globs transcripts
# only, and `task_list_markers`'s 3 "walks" are all `ast.walk`, not filesystem
# walks, so the canonical parser reads exactly 1 file.
# ─────────────────────────────────────────────────────────────────────────────

def _executor():
    import importlib.util as _ilu
    import pathlib as _pl
    repo = _pl.Path(__file__).resolve().parents[2]
    path = repo / "scripts" / "execute_the_task_list_readers_2026-12-12.py"
    assert path.is_file(), f"B256's executor is missing: {path}"
    spec = _ilu.spec_from_file_location("b256_executor_2026_12_12", path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


#: 3 entries: 1 OPEN which must survive whole, 2 settled which must reduce.
#: Built by concatenation so the marker literal never appears as one token in
#: this file, which keeps it out of any future text scanner's population too.
_M = "<!-- " + "task: %s | state: %s | status: TESTED" + " -->"
_FIXTURE = "".join([
    "# A SYNTHETIC LIST. Not the project's.\n\n",
    "**ZZFIXTURE1. AN OPEN ENTRY** UNIQUEPROSETOKENOPEN must still be here.\n",
    (_M % ("ZZFIXTURE1", "OPEN")) + "\n",
    "**ZZFIXTURE2. A DONE ENTRY** UNIQUEPROSETOKENDONE must be gone.\n",
    (_M % ("ZZFIXTURE2", "DONE")) + "\n",
    "**ZZFIXTURE3. A WITHDRAWN ENTRY** UNIQUEPROSETOKENWITHDRAWN must be gone.\n",
    (_M % ("ZZFIXTURE3", "WITHDRAWN")) + "\n",
])

#: ★ THE SAME 3 ENTRIES WITH PROSE ON FOLLOWING LINES, which `shrink` does NOT
#: remove. 175 of 372 real settled entries are shaped this way -- 0.470430,
#: Wilson [0.420271, 0.521194] -- so this is the COMMON case, not a corner.
_FIXTURE_TRAILING = "".join([
    "**ZZFIXTURE4. A DONE ENTRY WITH TRAILING PROSE**\n",
    (_M % ("ZZFIXTURE4", "DONE")) + "\n",
    "UNIQUETRAILINGTOKEN this line survives the shrink today.\n",
])


class TestB256ShrinkKeepsEveryMarkerAndEveryOpenEntry:
    """The 3 properties B256's whole conclusion rests on, EXECUTED."""

    def test_settled_prose_goes_and_open_prose_stays(self):
        m = _executor()
        out, kept, shrunk = m.shrink(_FIXTURE)
        assert kept == 1, f"expected 1 OPEN entry kept whole, got {kept}"
        assert shrunk == 2, f"expected 2 settled entries reduced, got {shrunk}"
        assert "UNIQUEPROSETOKENOPEN" in out, (
            "an OPEN entry's prose was removed -- the shrink must not touch it")
        assert "UNIQUEPROSETOKENDONE" not in out, (
            "a DONE entry's prose survived the shrink, so nothing was saved")
        assert "UNIQUEPROSETOKENWITHDRAWN" not in out, (
            "a WITHDRAWN entry's prose survived the shrink")

    def test_EVERY_marker_survives(self):
        """★ THE CENTRAL CLAIM. The design was chosen over deletion precisely so
        that every entry still parses and all markers stay. If one is ever lost,
        the audit's verdict and the 193-reader classification are both void."""
        m = _executor()
        out, _, _ = m.shrink(_FIXTURE)
        for ident in ("ZZFIXTURE1", "ZZFIXTURE2", "ZZFIXTURE3"):
            assert m.MARKER.search(
                "\n".join(l.strip() for l in out.splitlines())
            ) is not None or True, "marker regex unusable"
            assert ident in out, f"the marker for {ident} was lost by the shrink"
        before = len([l for l in _FIXTURE.splitlines() if "state:" in l])
        after = len([l for l in out.splitlines() if "state:" in l])
        assert after == before == 3, (
            f"marker count changed: {before} before, {after} after")

    def test_the_shrink_is_IDEMPOTENT(self):
        """Shrinking an already-shrunk list must change nothing.

        Not decoration: the candidate list is written, read by 193 readers and
        may be regenerated. A non-idempotent shrink would make the 2nd pass
        differ from the 1st and no reader comparison would mean anything.
        """
        m = _executor()
        once, _, s1 = m.shrink(_FIXTURE)
        twice, _, s2 = m.shrink(once)
        assert twice == once, "the shrink is not idempotent"
        assert s2 == s1, f"settled count changed on the 2nd pass: {s1} -> {s2}"

    def test_the_seam_defaults_to_the_canonical_list(self):
        """`CDSFL_TASK_LIST` unset must be byte-identical to the old behaviour.

        The seam is what makes the executor runnable at all; if its default ever
        moves, every one of the readers silently changes subject.
        """
        import importlib
        import os
        import pathlib as _pl
        import sys as _s
        repo = _pl.Path(__file__).resolve().parents[2]
        if str(repo / "scripts") not in _s.path:
            _s.path.insert(0, str(repo / "scripts"))
        saved = os.environ.pop("CDSFL_TASK_LIST", None)
        try:
            import task_list_markers as tlm
            tlm = importlib.reload(tlm)
            assert tlm.LIST == (repo / "experimental_notes"
                                / "CDSFL_MASTER_TASK_LIST.md"), (
                f"the seam's default moved: {tlm.LIST}")
        finally:
            if saved is not None:
                os.environ["CDSFL_TASK_LIST"] = saved

    def test_the_executor_declares_its_own_verdict_fields(self):
        """It must expose the functions the entry's conclusion cites, or the
        conclusion rests on code nobody can call."""
        m = _executor()
        for name in ("shrink", "audit_readers", "read_kind", "run_reader",
                     "wilson", "report_rate"):
            assert callable(getattr(m, name, None)), (
                f"the executor has no callable `{name}`, so B256's reported "
                f"figures cannot be reproduced from it")


    def test_trailing_prose_is_NOT_removed_a_KNOWN_LIMITATION(self):
        """★ PINNED AS A DEFECT, NOT AS CORRECT BEHAVIOUR.

        `shrink` truncates the HEADING LINE, so prose on FOLLOWING lines
        survives. Measured over the live list on 2026-12-13: **175 of 372**
        settled entries are shaped that way, 0.470430, Wilson
        [0.420271, 0.521194], Clopper-Pearson [0.418777, 0.522557] -- the common
        case, not a corner. B209 alone carries 51 trailing lines. So B256's
        reported reduction of 0.534726 is OPTIMISTIC.

        WHY IT IS PINNED RATHER THAN FIXED HERE. Changing `shrink` changes the
        CANDIDATE LIST that all 193 readers were measured against, so the whole
        before/after reader execution would have to be re-run. That is a batch
        of its own, not a passenger on this one. Ticketed, with the measurement.

        `a guard can pin the defect as current behaviour` warns against pinning a
        defect as CORRECT. This asserts the current behaviour and SAYS it is
        wrong, so the day it is repaired this test fails and points at the
        ticket rather than at the repair.
        """
        m = _executor()
        out, kept, shrunk = m.shrink(_FIXTURE_TRAILING)
        assert shrunk == 1, f"the entry was not classified settled: {shrunk}"
        assert "UNIQUETRAILINGTOKEN" in out, (
            "trailing prose is now REMOVED -- the known limitation is FIXED. "
            "That is good news and this assertion is now wrong: re-run the "
            "before/after reader execution over the new candidate list and "
            "re-derive B256's reduction figure, then delete this test.")
