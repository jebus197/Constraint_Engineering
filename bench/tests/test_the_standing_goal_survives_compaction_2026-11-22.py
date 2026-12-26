"""His autonomy handover must reach every turn, including the turn after a compaction.

WHAT THIS GUARDS. On 2026-11-21 the founder handed the remaining work up to the
bounded orchestrator run to this instance, and asked in the same breath for the
instruction to be implemented "in a way that will survive every compaction event
from now on". A compaction discards the conversation. It does not discard what a
UserPromptSubmit hook injects, which is the same reasoning that put the master
task list in `hooks/task_list_pulse.py` in the first place.

WHY THE TESTS EXECUTE THE HOOK RATHER THAN READ IT. `execute-do-not-grep`: a test
asserting on the SOURCE TEXT of a hook asserts only that the hook describes
itself consistently, and cannot detect a producer and a consumer that disagree.
Four defects in this project were found by running two forms against each other
and none by reading. So the integration tests run the real hook as a subprocess
with a real payload and parse the JSON it emits.

WHY THE LIVE COPY IS CHECKED. `hooks/task_list_pulse.py` is HARD LINKED to
`~/.claude/hooks/task_list_pulse.py`, and the Edit tool breaks that link by
writing a new inode -- measured on this very file's sibling earlier the same
night, where the live gate went on running old code while the repository copy
showed the fix. A test that only reads the repository copy cannot see that.
"""
import json
import os
import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "task_list_pulse.py"
LIVE = pathlib.Path.home() / ".claude" / "hooks" / "task_list_pulse.py"
GOAL = REPO / "experimental_notes" / "THE_STANDING_GOAL.md"

BEGIN = "<!-- INJECT-BEGIN -->"
END = "<!-- INJECT-END -->"


def _load_hook_module():
    """Import the hook for unit access to its functions.

    THE HOOK IS A SCRIPT, NOT A LIBRARY. Its last two statements call main()
    and then sys.exit(0) unconditionally -- deliberately, because a hook that
    fails to exit 0 is worse than a hook that emits nothing. So importing it
    runs it once and raises SystemExit. Both function definitions execute
    BEFORE that trailing block, so the module object is fully populated by the
    time the exit fires and catching it is sufficient.

    The hook is NOT reshaped with an `if __name__ == "__main__"` guard to make
    this tidier: that would be a change to code which runs on every turn, made
    for the convenience of a test, and the cost of getting it wrong is that the
    task list silently stops reaching the session.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location("tlp_guard", HOOK)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tlp_guard"] = mod
    try:
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    assert hasattr(mod, "standing_goal"), "import did not bind standing_goal"
    return mod


def _run_hook(cwd):
    """Run the LIVE hook exactly as the harness does, and return its context."""
    proc = subprocess.run(
        [sys.executable, str(LIVE)],
        input=json.dumps({"cwd": str(cwd)}),
        capture_output=True, text=True, timeout=120,
    )
    return proc


# ---------------------------------------------------------------- the file

def test_the_goal_file_exists():
    assert GOAL.is_file(), f"{GOAL} is the source of the injected instruction"


def test_the_goal_file_carries_both_markers():
    t = GOAL.read_text()
    assert BEGIN in t and END in t
    assert t.index(BEGIN) < t.index(END), "markers out of order"


def test_the_injected_block_names_all_four_reserved_categories():
    """His 4 categories are the whole content of the handover's HIL clause."""
    t = GOAL.read_text()
    block = t[t.index(BEGIN) + len(BEGIN):t.index(END)].lower()
    for phrase in ("irreducible", "safety", "legal", "fundamental change"):
        assert phrase in block, f"the injected block never says {phrase!r}"


def test_the_injected_block_requires_testing_what_the_panel_proposes():
    """Adopting a panel's proposal untested is the failure he named explicitly."""
    t = GOAL.read_text()
    block = t[t.index(BEGIN) + len(BEGIN):t.index(END)].lower()
    assert "panel" in block
    assert "test" in block, "the block must say the panel's fixes are tested first"


def test_the_file_holds_his_words_verbatim_outside_the_block():
    """The short form is derived; the verbatim quotation is what it derives from."""
    t = GOAL.read_text()
    assert "computationally irreducible" in t
    assert "orchestrator run" in t


# ------------------------------------------------------- the reader function

def test_standing_goal_reads_between_the_markers(tmp_path):
    mod = _load_hook_module()
    d = tmp_path / "experimental_notes"
    d.mkdir(parents=True)
    (d / "THE_STANDING_GOAL.md").write_text(
        f"preamble\n{BEGIN}\nTHE PAYLOAD\n{END}\npostamble\n")
    assert mod.standing_goal(tmp_path) == "THE PAYLOAD"


def test_standing_goal_is_fail_safe_when_the_file_is_absent(tmp_path):
    """A missing file costs one context line. It must never cost the turn."""
    mod = _load_hook_module()
    assert mod.standing_goal(tmp_path) == ""


def test_standing_goal_is_fail_safe_when_a_marker_is_missing(tmp_path):
    mod = _load_hook_module()
    d = tmp_path / "experimental_notes"
    d.mkdir(parents=True)
    (d / "THE_STANDING_GOAL.md").write_text(f"{BEGIN}\nno closing marker\n")
    assert mod.standing_goal(tmp_path) == ""


def test_standing_goal_is_fail_safe_when_the_markers_are_inverted(tmp_path):
    mod = _load_hook_module()
    d = tmp_path / "experimental_notes"
    d.mkdir(parents=True)
    (d / "THE_STANDING_GOAL.md").write_text(f"{END}\nbackwards\n{BEGIN}\n")
    assert mod.standing_goal(tmp_path) == ""


def test_standing_goal_tracks_the_file_rather_than_a_constant(tmp_path):
    """The text must come FROM the file, so he can amend it without a code edit."""
    mod = _load_hook_module()
    d = tmp_path / "experimental_notes"
    d.mkdir(parents=True)
    f = d / "THE_STANDING_GOAL.md"
    f.write_text(f"{BEGIN}\nFIRST\n{END}\n")
    first = mod.standing_goal(tmp_path)
    f.write_text(f"{BEGIN}\nSECOND\n{END}\n")
    second = mod.standing_goal(tmp_path)
    assert first == "FIRST" and second == "SECOND", (first, second)


# ------------------------------------------------------------- end to end

@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_the_live_hook_emits_the_goal():
    proc = _run_hook(REPO)
    assert proc.returncode == 0, proc.stderr
    ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
    assert "\n[goal] " in ctx, "the live hook injected no goal line"


@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_the_live_hook_still_opens_with_the_tasks_prefix():
    """test_task_list_markers_2026-09-09.py asserts this. Adding must not break it."""
    proc = _run_hook(REPO)
    ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
    assert ctx.startswith("[tasks] ")


#: A LABEL, not a list of the labels that happened to exist when this was
#: written. The frozen tuple ("[tasks]", "[entries]", "[goal]") pinned CURRENT
#: BEHAVIOUR rather than the property this test is named for, so the 3 lines
#: added in the 2026-12-01 batch -- [advisories], [suite] and [gate] -- failed
#: it while every one of them identifies itself perfectly. A guard that must be
#: edited whenever a correct new line is added is a guard that punishes the
#: repair, which is the defect class this project records as a guard pinning the
#: defect as current behaviour.
_LABEL = re.compile(r"^\[[a-z][a-z_]*\]")

#: The labels the turn MUST still carry. This is the non-vacuity floor: without
#: it, a hook emitting an EMPTY context would satisfy the stray check trivially.
_REQUIRED_LABELS = frozenset({"[tasks]", "[entries]", "[goal]"})


@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_every_injected_line_identifies_itself():
    """An unmarked continuation line is indistinguishable from unrelated context.

    THE PROPERTY, not an allow-list: every non-blank line must OPEN with a
    bracketed lowercase label. A new self-identifying line is therefore
    admitted without editing this file, while a genuinely unmarked
    continuation line still fails -- which is the risk the test exists for.
    """
    proc = _run_hook(REPO)
    ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
    lines = [l for l in ctx.split("\n") if l.strip()]
    stray = [l for l in lines if not _LABEL.match(l)]
    assert stray == [], (
        f"{len(stray)} unlabelled line(s) -- each is indistinguishable from "
        f"unrelated context once injected: {stray[:3]}")

    present = {m.group(0) for l in lines if (m := _LABEL.match(l))}
    missing = _REQUIRED_LABELS - present
    assert not missing, (
        f"the turn lost {sorted(missing)}; the stray check above passes "
        f"vacuously on an empty or truncated context, so the floor is asserted "
        f"too. present: {sorted(present)}")


def _judge_context(ctx: str) -> str:
    """The predicate above, over a GIVEN context rather than the live hook.

    ★ WHY IT IS EXTRACTED. The live-hook test can only see the context this
    machine happens to produce, so it cannot show that the predicate REFUSES
    anything -- and a check that never refuses is the vacuous-pass defect this
    project keeps finding. These cases were run by hand on 2026-12-01 when the
    frozen allow-list was replaced; running them by hand proves the predicate
    once, on one day. Encoded here they are proved on every board.
    """
    lines = [l for l in ctx.split("\n") if l.strip()]
    if [l for l in lines if not _LABEL.match(l)]:
        return "STRAY"
    present = {m.group(0) for l in lines if (m := _LABEL.match(l))}
    return "MISSING" if (_REQUIRED_LABELS - present) else "PASS"


_CORE = "[tasks] a\n[entries] b\n[goal] c"


@pytest.mark.parametrize("ctx,want,why", [
    (_CORE, "PASS", "all labelled and the floor is met"),
    (_CORE + "\n[advisories] d\n[suite] e\n[gate] f", "PASS",
     "a NEW self-identifying label is admitted with no edit to this file"),
    (_CORE + "\n  next: B215 THE JOINT PANEL ROUND", "STRAY",
     "an unlabelled continuation line is STILL refused"),
    ("[tasks] a\n[entries] b", "MISSING",
     "a lost core label is STILL refused"),
    ("", "MISSING",
     "an EMPTY context cannot pass vacuously -- the old frozen-list form did"),
    ("[2026-12-01] dated, not a label", "STRAY",
     "a bracketed non-label is not a label"),
    ("[TASKS] shouting", "STRAY",
     "uppercase is not the labelling scheme"),
])
def test_the_label_predicate_actually_refuses(ctx, want, why):
    """NON-VACUITY: 7 cases, 2 of which the previous frozen-list form got wrong."""
    got = _judge_context(ctx)
    assert got == want, f"{why}: wanted {want}, got {got} for {ctx!r}"


@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_the_goal_reaches_the_turn_whole():
    """Every non-blank line of the block must arrive, not just the first."""
    t = GOAL.read_text()
    block = t[t.index(BEGIN) + len(BEGIN):t.index(END)].strip()
    want = [l for l in block.splitlines() if l.strip()]
    proc = _run_hook(REPO)
    ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
    got = [l[len("[goal] "):] for l in ctx.split("\n") if l.startswith("[goal] ")]
    assert got == want, f"{len(got)} line(s) injected of {len(want)}"


@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_the_live_hook_and_the_repo_copy_are_the_same_file():
    """The Edit tool breaks this hard link; a fix in the repo then runs nowhere."""
    assert os.stat(LIVE).st_ino == os.stat(HOOK).st_ino, (
        "hooks/task_list_pulse.py and ~/.claude/hooks/task_list_pulse.py have "
        "diverged -- re-link with: ln -f hooks/task_list_pulse.py "
        "~/.claude/hooks/task_list_pulse.py")


# ------------------------------------------------- the cost of silence, 2026-11-24
#
# ★ WHY THESE 2 TESTS EXIST, AND IT COST THE GOAL ABOUT 40 MINUTES OF REAL TURNS.
# The hook's contract is MUST ALWAYS EXIT 0, and it states the price: "the cost of
# silence is one absent context line". That was true of its 4 INNER swallows and
# FALSE of its outer one. `mod.summarise(lst)` was the only unguarded call in
# `main()`, while `open_roster` beside it had a guard all along -- so a task-list
# parse error fell through to `except Exception: pass` and cost the WHOLE injected
# context: [tasks], [entries] and every [goal] line, 3812 characters, with nothing
# recorded anywhere.
#
# The trigger was mundane: an AMENDMENT appended on its OWN LINE between an entry's
# body and its `<!-- task: ... -->` marker severs the two, so `summarise`'s state
# counts stop summing to the entry count and it asserts -- 396 entries against 395
# counted states. B248's amendment is INLINE on its body line and works; mine was
# not. Neither half was detectable from the hook's output, because its output was
# empty and its exit code was 0.


def _fake_repo(tmp_path, task_list_text):
    """A minimal tree the live hook will accept, with a task list we control."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "experimental_notes").mkdir()
    (tmp_path / "scripts" / "task_list_markers.py").write_text(
        (REPO / "scripts" / "task_list_markers.py").read_text(), encoding="utf-8")
    (tmp_path / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md").write_text(
        task_list_text, encoding="utf-8")
    (tmp_path / "experimental_notes" / "THE_STANDING_GOAL.md").write_text(
        (REPO / "experimental_notes" / "THE_STANDING_GOAL.md").read_text(),
        encoding="utf-8")
    return tmp_path


SEVERED = (
    "# list\n\n"
    "**B1. AN ENTRY WHOSE MARKER IS SEVERED FROM ITS BODY.** Added 2026-11-24.\n"
    "**AMENDMENT to B1, on its own line, which is the defect.** Added 2026-11-24.\n"
    "<!-- task: B1 | state: OPEN | status: TESTED | evidence: x.py -->\n"
)


@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_an_unreadable_task_list_costs_ONE_LINE_not_the_whole_context(tmp_path):
    """The docstring's own cost model, now true of the outer path as well."""
    repo = _fake_repo(tmp_path, SEVERED)
    proc = _run_hook(repo)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip(), (
        "the hook emitted NOTHING on an unreadable task list, which is the "
        "2026-11-24 defect: a parse error cost the whole context, not one line")
    ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
    assert ctx.startswith("[tasks] "), ctx[:120]
    assert "[goal]" in ctx, (
        "the standing goal did not survive an unreadable task list. The goal is "
        "the one line that must outlive every other failure here, because a "
        "compaction discards the conversation and not the instruction")


@pytest.mark.skipif(not LIVE.is_file(), reason="no live hook on this machine")
def test_a_total_failure_leaves_a_RECORD_and_still_exits_zero(tmp_path):
    """A swallowed exception is not a record. The swallow stays; the silence goes."""
    src = LIVE.read_text()
    assert "task_list_pulse_errors.log" in src, (
        "the outer swallow records nothing, so a total failure of this hook is "
        "indistinguishable from success -- which is how 3812 characters of "
        "context went missing for about 40 minutes on 2026-11-24")
    # the recording write must itself be guarded, or recording could break a turn
    tail = src[src.index("try:\n    main()"):]
    assert tail.count("except Exception") >= 2, (
        "the sidecar write is not itself wrapped; a failure to RECORD a failure "
        f"would then block a prompt, which MUST ALWAYS EXIT 0 forbids\n{tail}")
    assert "sys.exit(0)" in tail, "the hook must still exit 0 on every path"
