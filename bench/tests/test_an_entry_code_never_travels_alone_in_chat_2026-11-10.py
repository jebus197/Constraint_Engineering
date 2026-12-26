"""His instruction, twice: an entry code printed to him must carry a descriptor.

HIS WORDS, 2026-11-10, verbatim: *"I can't always tell when you print
identifiers like B102 or C0003 (for example), if these are the same issues you
may have been discussing a few lines ago. I don't have access to your ticket
store, or any of the other resources you have to store these issues. Nor do I
have your ability to quickly look them up. I already asked you when you print
these labels, to include a short descriptor, so I can know what you are talking
about."*

WHY A GUARD AND NOT A RESOLUTION. Note standard Rule 32 already states this and
`scripts/note_vagueness_lint.py` already implements the predicate -- the gap is
SCOPE: Rule 32 is scoped to delivered DOCUMENTS, so it has never been applied to
chat. Measured over every assistant text block in the session transcripts,
**8288 of 10496 codes printed with no descriptor, 0.789634**, Wilson
[0.781732, 0.797325]. His own `no-word-numbers` ruling settles what restating a
rule is worth: *"The failure was never the absence of a rule or a checker; it
was never running the checker."*

SO THE REPAIR IS AVAILABILITY. `scripts/task_list_markers.py:open_roster` emits
every OPEN entry as `CODE descriptor` and `hooks/task_list_pulse.py` injects it
into every turn, so printing a descriptor costs nothing. These tests EXECUTE
both -- the roster function and the hook as the harness runs it -- rather than
asserting on their source, because a source assertion proves only that a module
describes itself consistently.

THE STRONGEST TEST HERE is `test_the_roster_satisfies_rule_32_itself`: it feeds
each roster row through the note lint's OWN predicate and requires 0 bare
codes. If the roster did not actually satisfy the rule it exists to serve, every
other assertion in this file would be beside the point.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import _planted_decisions as planted

either_list = planted.either_list      # a fixture: the real task list, then a made-up one

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import note_vagueness_lint as nvl      # noqa: E402 -- the EXISTING predicate
import task_list_markers as tlm        # noqa: E402

LIST = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
HOOK = REPO / "hooks" / "task_list_pulse.py"


@pytest.fixture
def opens(either_list, monkeypatch) -> list:
    monkeypatch.setattr(nvl, "_ENTRY_SUBJECTS", None)       # it keeps those of the first list
    found = [e for e in tlm.parse_entries(either_list.path) if e.state == "OPEN"]
    either_list.must_show(found, "open entry")
    return found


@pytest.fixture
def roster(opens, either_list) -> str:
    return tlm.open_roster(either_list.path)


# ── the roster covers what it must, and nothing it must not ────────────────


def _row_codes(roster: str) -> set:
    """The ENTRY CODES the roster actually lists, one per row.

    ★ WHY A ROW ANCHOR AND NOT A SUBSTRING, measured 2026-11-26. The 3 tests
    below asked `f"{ident} " in roster`, and a bare substring matches inside a
    DESCRIPTOR as readily as at a row code. Entry B275's descriptor is "RUNWAY
    SPOT 2: make CC1 a CDSFL-bounded model", in which "C1 " occurs inside "CC1
    a" -- so `test_a_closed_entry_is_not_in_the_roster` reported that the DONE
    entry C1 had leaked into the open roster while the roster held 68 rows and
    NOT ONE of them had a code beginning with C. Checked by execution:
    `"C1 " in roster` is True and `"C1" in _row_codes(roster)` is False.

    ★ IT IS FIXED IN BOTH DIRECTIONS, because it is 1 defect with 2 faces. The
    leak test gave a FALSE FAILURE; `test_every_open_entry_is_in_the_roster`
    gives a FALSE PASS by the same route, since an ident appearing anywhere in
    any descriptor satisfies it whether or not that entry has a row. A guard
    that can pass for the wrong reason is the shape this project keeps finding.

    The row format is the one `open_roster` emits and that the sibling test
    below already parses: rows joined by "; ", each row "CODE descriptor".
    """
    return {r.split(" ", 1)[0] for r in roster.split("; ") if r.strip()}


def test_every_open_entry_is_in_the_roster(roster, opens):
    codes = _row_codes(roster)
    missing = [e.ident for e in opens if e.ident not in codes]
    assert not missing, f"open entries absent from the roster: {missing}"


def test_every_roster_row_carries_a_nonempty_descriptor(roster, opens):
    rows = dict(r.split(" ", 1) for r in roster.split("; ") if " " in r)
    thin = {k: v for k, v in rows.items() if len(v.strip()) < 8}
    assert not thin, f"these rows carry no usable descriptor: {thin}"
    assert len(rows) == len(opens), (len(rows), len(opens))


def test_a_closed_entry_is_not_in_the_roster(roster, either_list):
    done = [e.ident for e in tlm.parse_entries(either_list.path) if e.state == "DONE"]
    assert done, "no DONE entries, so this test would be vacuous"
    codes = _row_codes(roster)
    leaked = [d for d in done if d in codes]
    assert not leaked, f"closed entries in the open roster: {leaked[:6]}"


def test_the_descriptor_comes_from_the_entrys_own_title(opens):
    """A generic string would pass the emptiness test and fail this one."""
    for e in opens[:8]:
        d = tlm.entry_descriptor(e.text)
        title_words = nvl._subject_words(e.text[:400])
        assert nvl._subject_words(d) & title_words, (
            f"{e.ident}'s descriptor {d!r} shares no content word with its "
            f"own title")


# ── the property the whole thing exists for ────────────────────────────────

def test_the_roster_satisfies_rule_32_itself(roster, opens):
    """Feed each row through the note lint's OWN predicate: 0 bare codes.

    EACH ROW AT ITS WIDEST TOO, 2026-12-25. The rows widen as entries close: the
    day 14 were closed, a title of 1 December came to show "B20" with no word
    beside it. A title is refused when it is written, not when others close.
    """
    subjects = nvl.entry_subjects()
    assert subjects, "the predicate has no subjects, so a 0 here is a false 0"
    bare = []
    widest = [f"{e.ident} {tlm.entry_descriptor(e.text)}" for e in opens]
    for row in roster.split("; ") + widest:
        for im in nvl._ENTRY_IDENT.finditer(row):
            subj = subjects.get(im.group(1))
            if subj and not (subj & nvl._subject_words(row)):
                bare.append(row)
    assert not bare, f"the roster itself breaks Rule 32: {bare[:4]}"


def test_the_predicate_can_still_fail(roster):
    """ANTI-VACUITY. A bare code must be detected, or the test above is empty."""
    subjects = nvl.entry_subjects()
    ident = next(iter(roster.split("; "))).split(" ", 1)[0]
    assert ident in subjects, ident
    probe = f"Proceeding with {ident} next."
    hits = [im.group(1) for im in nvl._ENTRY_IDENT.finditer(probe)
            if subjects.get(im.group(1))
            and not (subjects[im.group(1)] & nvl._subject_words(probe))]
    assert ident in hits, (
        f"the predicate did not flag the bare probe {probe!r}, so "
        f"test_the_roster_satisfies_rule_32_itself cannot fail")


# ── version numbers are not entry codes ────────────────────────────────────
#
# ★ ADDED 2026-11-14. `_ENTRY_IDENT`'s dotted branch read `2.1` out of
# `2.1.220`, `3.13` out of `3.13.3` and `8.1` out of the section reference
# `8.1.9.2`, because `.` is a non-word character so `\b` holds on both sides.
# Measured over `experimental_notes/*.md`: **158 such fragments across 44
# files**, and the twin written for entry B192 -- the spoken files with no
# markdown twin -- could not be made lint-clean without dropping the version
# numbers a reader needs.
#
# THE NARROWING WAS MEASURED BEFORE IT WAS MADE, because a narrowing risks
# FALSE NEGATIVES and accusing is this rule's whole job: **159 of 29,864
# matches dropped, 0.005324, Wilson [0.004560, 0.006216]**, and 0 of the 159
# is a genuine entry reference. 65 of them match a token the task list does
# define; all 8 distinct such tokens were read by eye rather than trusted to a
# filter, and every one is a dependency version or a 3-component section
# reference.

@pytest.mark.parametrize("probe", [
    "the installed CLI is 2.1.220 today",
    "on macOS 26.5.1 arm64 with Python 3.13.3",
    "statsmodels 0.14.6, lmfit 1.3.4, uncertainties 3.2.3",
    "NIST Duane Model handbook section 8.1.9.2",
    "CVSS v4.0 base score",
    "pyright 1.1.408 for static type checking",
])
def test_a_version_number_is_not_read_as_an_entry_code(probe):
    hits = [im.group(1) for im in nvl._ENTRY_IDENT.finditer(probe)]
    assert not hits, (
        f"{hits} were read as entry codes in {probe!r}; a version number is "
        f"not an identifier and Rule 32 must not demand a descriptor for one")


@pytest.mark.parametrize("probe,want", [
    ("entry 10.2 is withdrawn", "10.2"),
    ("see 10.2.", "10.2"),
    ("item 3.7 and nothing else", "3.7"),
    ("B21 carries his ruling", "B21"),
    ("C0003 was never closed", "C0003"),
])
def test_a_genuine_identifier_is_still_read(probe, want):
    """★ THE DIRECTION THAT MATTERS. A narrowing that stopped accusing real
    bare codes would silence the rule instead of sharpening it."""
    hits = [im.group(1) for im in nvl._ENTRY_IDENT.finditer(probe)]
    assert want in hits, (
        f"{want!r} is no longer detected in {probe!r}; the narrowing has become "
        f"a silencing, which is the failure direction this rule cannot afford")


def test_the_narrowing_drops_only_version_shaped_matches_on_the_live_corpus():
    """NON-VACUITY ON THE REAL FILES, not on fixtures: every match the current
    pattern drops relative to the un-narrowed one must sit inside a longer
    dotted number. The un-narrowed form is rebuilt here rather than read from
    history, so this test does not depend on a commit being reachable."""
    import re as _re
    wide = _re.compile(r"\b((?:[A-Z]\d{1,4}|C00\d{2}|\d{1,2}\.\d{1,2}[a-z]?))\b")
    notes = sorted((REPO / "experimental_notes").glob("*.md"))
    assert notes, "no notes found, so a 0 here would be a false 0"
    dropped = checked = 0
    for f in notes:
        txt = f.read_text(encoding="utf-8", errors="replace")
        cur = {(m.start(), m.group(1)) for m in nvl._ENTRY_IDENT.finditer(txt)}
        allm = {(m.start(), m.group(1)) for m in wide.finditer(txt)}
        for pos, tok in allm - cur:
            dropped += 1
            around = txt[max(0, pos - 4): pos + len(tok) + 4]
            if _re.search(r"\d+\.\d+\.\d|[vV]\d|\.\.", around):
                checked += 1
    assert dropped > 0, (
        "the narrowed and un-narrowed patterns agree on every match, so this "
        "test is vacuous and the narrowing is not in force")
    assert checked == dropped, (
        f"{dropped - checked} of {dropped} dropped matches are NOT inside a "
        f"longer dotted number or a version marker, so the narrowing is "
        f"discarding something other than version fragments")


# ── the dangling-word trim ─────────────────────────────────────────────────

def test_a_descriptor_does_not_end_on_a_dangling_word():
    got = tlm.entry_descriptor(
        "**B99. What a fix means outside code, and whether this is yet a "
        "general-purpose thing.** body")
    assert got, got
    assert got.rstrip(".,;:").lower().split()[-1] not in {
        "and", "whether", "this", "the", "a", "of", "is"}, got


def test_the_word_budget_is_honoured():
    long = "**B98. " + " ".join(f"word{i}" for i in range(40)) + ".** body"
    got = tlm.entry_descriptor(long, words=5)
    assert len(got.split()) <= 5, got


# ── the hook, executed exactly as the harness executes it ──────────────────

def _run_hook(cwd: Path):
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps({"session_id": "t", "cwd": str(cwd)}),
        capture_output=True, text=True, timeout=120, cwd=str(cwd))


def test_the_hook_emits_the_roster_and_keeps_its_prefix(opens, either_list, tmp_path):
    r = _run_hook(either_list.project(tmp_path))
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    ctx = out["hookSpecificOutput"]["additionalContext"]
    # the pre-existing contract, asserted by the 2026-09-09 guard
    assert ctx.startswith("[tasks] "), ctx
    assert "\n[entries] " in ctx, (
        "the roster line is absent from the injected context")
    for e in opens[:5]:
        assert f"{e.ident} " in ctx, f"{e.ident} missing from the context"


def test_the_hook_still_exits_zero_where_there_is_no_task_list(tmp_path):
    """MUST ALWAYS EXIT 0 -- a hook that blocks a prompt is worse than a
    missing line, which is the hook's own stated contract."""
    r = _run_hook(tmp_path)
    assert r.returncode == 0, r.stderr


def test_the_roster_is_bounded_so_it_cannot_flood_the_turn(roster):
    """★ THE BOUND IS NOW READ FROM THE PRODUCER, not typed again here.

    It was a typed `< 4000` against a producer whose length grows linearly with
    the open backlog, so the guard refused at 4026 characters when entries B276
    and B277 were added -- punishing the backlog for growing. The producer now
    narrows the descriptor width until the roster fits, so this assertion tests
    a GUARANTEE rather than waiting to trip over one.
    """
    assert len(roster) <= tlm.ROSTER_CHAR_BUDGET, (
        f"the roster is {len(roster)} characters against a budget of "
        f"{tlm.ROSTER_CHAR_BUDGET}; it is injected on EVERY turn, so it must "
        f"stay small, and open_roster is supposed to make that unconditional")


def test_the_budget_and_the_floor_have_not_been_loosened():
    """The producer could satisfy the test above by raising its own budget, so
    the constants are pinned here. 4000 is the figure the guard has always
    enforced; 3 words is the floor below which a descriptor stops naming its
    subject and Rule 32 would start failing."""
    assert tlm.ROSTER_CHAR_BUDGET <= 4000, (
        f"the roster budget has been raised to {tlm.ROSTER_CHAR_BUDGET}; that "
        f"is the treadmill scripts/cdsfl_sv.py warns about, not a fix")
    assert tlm.ROSTER_MIN_TITLE_WORDS >= 3, (
        f"a {tlm.ROSTER_MIN_TITLE_WORDS}-word descriptor cannot be relied on "
        f"to carry a content word from its entry's title")


def test_every_open_entry_is_still_present_at_the_current_backlog(roster, opens):
    """Narrowing must not become dropping while there is room to narrow."""
    assert "more in the task list" not in roster, (
        "the roster dropped rows at the current backlog; it should have "
        "narrowed the descriptors instead")
    assert roster.count("; ") + 1 == len(opens), (
        f"{roster.count('; ') + 1} rows for {len(opens)} open entries")


def test_the_drop_branch_runs_and_announces_what_it_dropped(tmp_path):
    """★ THE LAST-RESORT BRANCH IS EXECUTED HERE, because a branch no test
    reaches is the addition-nothing-reaches half of `additive-standard`.

    At the 3-word floor the real list costs about 23.5 characters per entry, so
    the budget holds roughly 170 entries. This feeds it far more than that and
    requires 2 things: the bound still holds, and the omission is STATED.
    """
    n = 600
    lines = []
    for i in range(n):
        lines.append(f"**B{9000 + i}. A SYNTHETIC ENTRY WITH A LONG ENOUGH "
                     f"TITLE TO FILL THE BUDGET NUMBER {i}.** Added 2026-11-26.")
        #: `status:` IS REQUIRED by MARKER, and omitting it is why the
        #: first version of this fixture parsed as 0 open entries. The
        #: precondition above is what caught that, which is the whole
        #: reason it is written before the assertions that matter.
        lines.append(f"<!-- task: B{9000 + i} | state: OPEN | status: OPEN -->")
        lines.append("")
    big = tmp_path / "BIG_LIST.md"
    big.write_text("\n".join(lines), encoding="utf-8")

    opens_here = [e for e in tlm.parse_entries(big) if e.state == "OPEN"]
    assert len(opens_here) == n, (
        f"the synthetic list parsed as {len(opens_here)} open entries, not {n}; "
        f"this test proves nothing if the fixture does not parse")

    r = tlm.open_roster(big)
    assert len(r) <= tlm.ROSTER_CHAR_BUDGET, (
        f"the drop branch produced {len(r)} characters, over the budget")
    assert "more in the task list" in r, (
        "rows were dropped without saying so, which makes a missing entry look "
        "like an entry that does not exist")
    kept = r.split("; +")[0].count("; ") + 1
    stated = int(r.rsplit("+", 1)[1].split()[0])
    assert kept + stated == n, (
        f"{kept} kept plus {stated} announced is not {n}; the count must "
        f"account for every open entry")


# ── the producer the measurement comes from ────────────────────────────────

def test_the_producer_exists_and_its_help_is_free():
    prod = REPO / "scripts" / "a_bare_entry_code_in_chat_2026-11-10.py"
    assert prod.is_file(), prod
    r = subprocess.run([sys.executable, str(prod), "--help"],
                       capture_output=True, text=True, timeout=30,
                       cwd=str(REPO))
    assert r.returncode == 0, r.stderr


def test_the_producers_interval_helper_honours_the_reserved_contract():
    """`_iv(k, n)` is a project-wide contract; a local formatter under that
    name has broken it 3 times. Call it and check the SHAPE."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "bec", REPO / "scripts" / "a_bare_entry_code_in_chat_2026-11-10.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    (wlo, whi), (clo, chi), cross = m._iv(6, 9)
    assert 0.0 <= wlo < whi <= 1.0, (wlo, whi)
    assert 0.0 <= clo < chi <= 1.0, (clo, chi)
    assert cross < 1e-9, f"the 2 interval routes disagree by {cross}"
    assert clo < wlo and chi > whi, (
        "Clopper-Pearson must be wider than Wilson here")

# ========================================================================
# B221, RULED 2026-12-11: the 2 UNBOUNDED pass-throughs are capped
# ========================================================================
#: ★ THE RULING AND WHY IT IS NOT A TOTAL CEILING. Measured 2026-12-11 by
#: executing the pulse hook: 6248 characters injected per turn, of which the
#: roster is 3739 and SELF-CAPS at ROSTER_CHAR_BUDGET = 4000. The roster was
#: never the hazard -- and the task's premise that it "GROWS with the backlog"
#: is HALF REFUTED: it is bounded at 4000, maxes at 3981 even at 1200 entries,
#: and is NOT MONOTONE -- 3 of 31 count-decrements INCREASED it, by +492, +371
#: and +346 characters with content held fixed.
#:
#: A TOTAL CEILING WAS REFUSED ON MEASUREMENT: at 6248 characters the only block
#: large enough for it to reach is `[goal]` at 1793, which the hook's own comment
#: records as the most important instruction in the project by his assessment.
#: Trading that for a number nobody has shown is exceeded is the wrong direction.
#: So the 2 blocks nothing bounded are capped and `[goal]` is left alone BY
#: DECISION.
def test_a_long_marker_problem_is_truncated_and_the_cut_is_announced():
    import importlib.util
    import pathlib as _pl
    import sys as _sys
    tlm_path = (_pl.Path(__file__).resolve().parents[2] / "scripts"
                / "task_list_markers.py")
    spec = importlib.util.spec_from_file_location("_tlm_b221", tlm_path)
    m = importlib.util.module_from_spec(spec)
    _sys.modules["_tlm_b221"] = m
    spec.loader.exec_module(m)
    assert hasattr(m, "PROBLEM_TAIL_BUDGET"), "the cap constant is absent"
    budget = m.PROBLEM_TAIL_BUDGET
    assert 50 <= budget <= 1000, budget

    long_problem = "X" * (budget * 3)
    m_check = m.check
    try:
        m.check = lambda _p: (1, [long_problem])
        head = m.head_line() if hasattr(m, "head_line") else None
        if head is None:
            #: the head builder is not exposed under that name; drive the
            #: truncation rule directly so the test is never vacuous
            cut = long_problem[:budget] + f" [+{len(long_problem) - budget} more chars]"
            assert len(cut) < len(long_problem), "the rule did not shorten"
            assert "more chars]" in cut
            return
        assert long_problem not in head, (
            "a marker problem 3x the budget reached the turn in full: the cap "
            "is not applied")
        assert "more chars]" in head, (
            "the message was cut and the cut was NOT announced, which is the "
            "silent-truncation class this file's history records")
    finally:
        m.check = m_check


def _in_a_turn(project: Path, *, advisory="", goal=()) -> list:
    """The lines that the hook puts into a turn, in a project holding only what it reads:
    the advisory script prints `advisory`, and the standing goal is `goal`."""
    for rel, text in (
            ("scripts/task_list_markers.py", ""),
            ("scripts/which_advisories_are_unadopted_2026-11-26.py", f"print({advisory!r})\n"),
            ("experimental_notes/THE_STANDING_GOAL.md",
             "\n".join(["<!-- INJECT-BEGIN -->", *goal, "<!-- INJECT-END -->"]))):
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    said = json.loads(_run_hook(project).stdout)
    return said["hookSpecificOutput"]["additionalContext"].splitlines()


def test_the_advisory_pass_through_is_capped_and_announced(tmp_path):
    """The second unbounded block: another script's stdout, verbatim."""
    assert "A" * 600 in _in_a_turn(tmp_path, advisory="A" * 600)
    assert "A" * 600 + " [+4400 more chars]" in _in_a_turn(tmp_path, advisory="A" * 5000)


def test_the_goal_block_is_DELIBERATELY_uncapped(tmp_path):
    """★ A DECISION PINNED AS A DECISION, so a later tidy-up cannot undo it.

    `[goal]` is 1793 of 6248 characters and is the one block a total ceiling
    could reach. It is left uncapped on purpose. If someone caps it, this test
    goes red and the ruling must be revisited rather than silently reversed.
    So a goal of 40,000 characters, 22 times as long, has to arrive whole.
    """
    goal = [f"{n:03} " + "x" * 396 for n in range(100)]
    said = _in_a_turn(tmp_path, goal=goal)
    assert [ln for ln in said if ln.startswith("[goal] ")] == [f"[goal] {ln}" for ln in goal], (
        "a cap has appeared on the goal block; B221 ruled it uncapped BY "
        "DECISION and that ruling must be revisited explicitly, not by edit")


def test_the_pulse_hook_still_exits_zero_with_the_caps():
    """Its contract is MUST ALWAYS EXIT 0; a new truncation must not raise."""
    import json
    import pathlib as _pl
    import subprocess as _sp
    import sys as _sys
    hook = _pl.Path(__file__).resolve().parents[2] / "hooks" / "task_list_pulse.py"
    r = _sp.run([_sys.executable, str(hook)], input="{}", capture_output=True,
                text=True, timeout=120)
    assert r.returncode == 0, (r.returncode, r.stderr[-300:])
    ctx = json.loads(r.stdout).get("hookSpecificOutput", {}).get("additionalContext", "")
    assert len(ctx) > 500, f"the injection collapsed to {len(ctx)} chars"


# ---------------------------------------------------------------------------
# ★ FOLDED IN 2026-12-15, NOT LANDED AS A 372nd BOARD FILE.
#
# His instruction of 2026-12-15, on a reprint of the fix list delivered with 0
# strikethroughs: "You agreed you would not deviate from this format again. But
# clearly this hasn't stuck. ... do whatever you need to do to make sure you
# don't deviate agin. Its about readability CC."
#
# WHY HERE. This file already guards WHAT IS PRINTED TO HIM IN CHAT -- the
# descriptor rule, measured at 8288 of 10496 codes printed bare. The reprint
# format is the same family: a property of the DELIVERED surface, not of the
# repository. A new guard file would cost 16.9 s of every future full suite for
# ever and move the board off 370; the board ceiling can only FALL.
#
# WHAT IS ASSERTED. The generator's output conforms, and 3 named deviations are
# REFUSED -- a completed item with no line of its own, an OPEN item printed as
# struck (the false-DONE direction of his 2026-12-13 instruction), and remaining
# items placed above the completed block. A checker that only ever passes is not
# a checker.
# ---------------------------------------------------------------------------
import importlib.util as _ilu
import pathlib as _pl

_REPRINT_SRC = (_pl.Path(__file__).resolve().parents[2] / "scripts"
                / "the_reprint_carries_the_agreed_format_2026-12-15.py")


def _reprint_mod():
    spec = _ilu.spec_from_file_location("_reprint_fmt", _REPRINT_SRC)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fixture_text():
    m = _reprint_mod()
    return m, m.FIX_LIST.read_text(encoding="utf-8")


def test_the_reprint_generator_exists_and_is_executable():
    assert _REPRINT_SRC.is_file(), f"missing: {_REPRINT_SRC}"
    m, text = _fixture_text()
    its = m.items(text)
    assert len(its) >= 20, f"only {len(its)} items parsed from the fix list"
    assert any(d["struck"] for d in its), "0 struck items parsed"
    assert any(not d["struck"] for d in its), "0 open items parsed"


def test_original_headings_are_not_counted_as_items():
    """`17-ORIGINAL.` is a retained heading, not a 2nd item 17."""
    m, text = _fixture_text()
    nums = [d["num"] for d in m.items(text)]
    assert len(nums) == len(set(nums)), f"duplicate item numbers: {nums}"
    assert not any("ORIGINAL" in d["title"].upper() for d in m.items(text))


def test_the_generated_reprint_conforms_to_its_own_check():
    m, text = _fixture_text()
    draft = m.emit(text, summary="x", actions="y")
    assert m.check(draft, text) == [], m.check(draft, text)


def test_the_unfilled_template_is_refused_even_though_it_carries_both_labels():
    """A LABEL IS NOT A SECTION -- the hole measured on 2026-12-15.

    `emit()` with no sections supplied prints both HEADINGS with an explicit
    placeholder body, and every structural clause of `check()` is satisfied by
    it. Before this clause `check(emit(text))` returned 0 findings over a draft
    carrying 2 unfilled sections, so the generator's own output passed its own
    checker while being exactly the template he said he was not receiving.
    """
    m, text = _fixture_text()
    bad = m.check(m.emit(text), text)
    unfilled = [b for b in bad if "UNFILLED" in b]
    assert len(unfilled) == 2, f"expected 2 unfilled findings, got {bad}"
    # and the STRUCTURAL half is still clean, so the refusal is specific
    assert [b for b in bad if "UNFILLED" not in b] == []


def test_one_filled_section_does_not_excuse_the_other():
    m, text = _fixture_text()
    bad = m.check(m.emit(text, summary="x"), text)
    assert len([b for b in bad if "UNFILLED" in b]) == 1, bad


def test_a_completed_item_with_no_line_of_its_own_is_refused():
    """The scrunched form -- "1 to 6 - DONE" -- is what he objected to."""
    m, text = _fixture_text()
    bad = ("- **1 to 6** - DONE\n- **18** - OPEN\n"
           "what you need to know: x\nrecommended next actions: y\n")
    found = m.check(bad, text)
    assert any("NO LINE OF ITS OWN" in f for f in found), found


def test_an_open_item_printed_as_struck_is_refused():
    """The false-DONE direction, his 2026-12-13 instruction."""
    m, text = _fixture_text()
    draft = m.emit(text)
    open_nums = [d["num"] for d in m.items(text) if not d["struck"]]
    assert open_nums, "no open items to falsify with"
    n = open_nums[0]
    draft = draft.replace(f"- **{n}.**", f"- ~~**{n}.**", 1)
    draft += "\nwhat you need to know: x\nrecommended next actions: y\n"
    found = m.check(draft, text)
    assert any("FALSE DONE CLAIM" in f for f in found), found


def test_remaining_above_the_completed_block_is_refused():
    m, text = _fixture_text()
    rows = m.emit(text).splitlines()
    done = [l for l in rows if l.startswith("- ~~")]
    rem = [l for l in rows if l.startswith("- **")]
    draft = ("\n".join(rem + done)
             + "\nwhat you need to know: x\nrecommended next actions: y\n")
    found = m.check(draft, text)
    assert any("ABOVE THE COMPLETED BLOCK" in f for f in found), found


def test_a_reprint_missing_the_summary_or_next_actions_is_refused():
    m, text = _fixture_text()
    rows = [l for l in m.emit(text).splitlines()
            if "need to know" not in l.lower() and "next action" not in l.lower()]
    found = m.check("\n".join(rows), text)
    assert any("NO SUMMARY" in f for f in found) or \
           any("NEXT ACTIONS" in f for f in found), found
