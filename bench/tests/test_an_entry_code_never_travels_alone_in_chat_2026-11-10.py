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

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import note_vagueness_lint as nvl      # noqa: E402 -- the EXISTING predicate
import task_list_markers as tlm        # noqa: E402

LIST = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
HOOK = REPO / "hooks" / "task_list_pulse.py"


@pytest.fixture(scope="module")
def roster() -> str:
    return tlm.open_roster(LIST)


@pytest.fixture(scope="module")
def opens() -> list:
    return [e for e in tlm.parse_entries(LIST) if e.state == "OPEN"]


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
    assert opens, "the task list reports 0 open entries; nothing to assert"
    codes = _row_codes(roster)
    missing = [e.ident for e in opens if e.ident not in codes]
    assert not missing, f"open entries absent from the roster: {missing}"


def test_every_roster_row_carries_a_nonempty_descriptor(roster, opens):
    rows = dict(r.split(" ", 1) for r in roster.split("; ") if " " in r)
    thin = {k: v for k, v in rows.items() if len(v.strip()) < 8}
    assert not thin, f"these rows carry no usable descriptor: {thin}"
    assert len(rows) == len(opens), (len(rows), len(opens))


def test_a_closed_entry_is_not_in_the_roster(roster):
    done = [e.ident for e in tlm.parse_entries(LIST) if e.state == "DONE"]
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

def test_the_roster_satisfies_rule_32_itself(roster):
    """Feed each row through the note lint's OWN predicate: 0 bare codes."""
    subjects = nvl.entry_subjects()
    assert subjects, "the predicate has no subjects, so a 0 here is a false 0"
    bare = []
    for row in roster.split("; "):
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


def test_the_hook_emits_the_roster_and_keeps_its_prefix():
    r = _run_hook(REPO)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    ctx = out["hookSpecificOutput"]["additionalContext"]
    # the pre-existing contract, asserted by the 2026-09-09 guard
    assert ctx.startswith("[tasks] "), ctx
    assert "\n[entries] " in ctx, (
        "the roster line is absent from the injected context")
    for e in [x for x in tlm.parse_entries(LIST) if x.state == "OPEN"][:5]:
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
