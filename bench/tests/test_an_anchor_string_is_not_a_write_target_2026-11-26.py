"""A path a heredoc body merely READS cannot be credited with being written.

★ THE LOOP THIS CLOSES, and it is the founder's own diagnosis of 2026-11-26:
*"you should probably fix FFAFP too so that it can continue to be genuinely
useful, but also so that it won't trap you again in yet another potentially
infinite task/testing loop"*.

THE MECHANISM, MEASURED. `hooks/ffafp_audit.py` credited a heredoc body with
writing every path-shaped literal in it that existed on disk. Its own comment
stated the residual limit -- a path that EXISTS but was only READ inside a
write-containing body is still reported -- and on 2026-11-26 that fired: a body
editing `hooks/pre-commit` used
`bench/tests/test_no_memory_is_unreachable_2026-11-24.py` as its ANCHOR STRING,
and the gate demanded a FOLLOW for a file `git` confirms byte-identical to HEAD.

WHY THAT IS A LOOP RATHER THAN NOISE. A FOLLOW cannot be produced for an edit
that never happened, so the demand is unsatisfiable; the gate refuses up to 3
times per turn; and the next turn re-reads the same body and re-attributes the
same file. 4 consecutive refusals in 1 session, every one about a file nothing
had touched.

THE REPAIR IS PRECISION, NOT PERMISSIVENESS, and it went through 3 versions here
because the first 2 were each caught by a guard:
  1. an mtime freshness filter -- correct for live commands, but it fell back to
     the UNFILTERED list and re-admitted the very false positive it was written
     to remove;
  2. the same filter falling back to the sentinel -- the false positive went, but
     a STATIC fixture became unattributable, which
     `test_a_heredoc_write_is_detected_as_work` correctly refused;
  3. resolving the write target from the body's SYNTAX TREE, which needs no
     filesystem evidence at all, with existence still applied (the 2026-10-25
     repair, pf:bc80040e3b48) and freshness kept only as the fallback for shapes
     the tree cannot read.

So the gate now names the file that WAS edited and demands a FOLLOW that can
actually be given.
"""
import importlib.util
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "ffafp_audit.py"

ANCHOR_ONLY = '''python3 - <<PY
import pathlib
p = pathlib.Path("hooks/pre-commit"); s = p.read_text()
old = "bench/tests/test_no_memory_is_unreachable_2026-11-24.py"
p.write_text(s.replace(old, old, 1))
PY'''

READ_MODIFY_WRITE = '''python3 - <<PY
from pathlib import Path
p = Path("bench/openrouter_tools.py"); s = p.read_text()
p.write_text(s.replace("a", "b"))
PY'''

OPEN_NONEXISTENT = '''python3 - <<PY
open("scripts/_never_created_probe.py", "w").write("x")
PY'''


@pytest.fixture(scope="module")
def fa():
    assert HOOK.is_file(), HOOK
    spec = importlib.util.spec_from_file_location("_ffafp_anchor", HOOK)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_ffafp_anchor"] = m
    spec.loader.exec_module(m)
    return m


def test_the_anchor_is_not_credited_and_the_real_target_is(fa):
    """BOTH HALVES, because avoiding the wrong name is not the same as finding
    the right one. Version 2 of the repair achieved only the first."""
    got = fa.bash_mutations(ANCHOR_ONLY)
    assert "bench/tests/test_no_memory_is_unreachable_2026-11-24.py" not in got, (
        f"the anchor string is credited as written: {got}")
    assert "hooks/pre-commit" in got, (
        f"the file actually edited is not named, so the gate's FOLLOW demand "
        f"points nowhere: {got}")


def test_the_anchor_file_is_genuinely_untouched():
    """PRECONDITION. If that file really had changed, the case above proves
    nothing -- which is why this asserts it against HEAD rather than assuming."""
    import subprocess
    rel = "bench/tests/test_no_memory_is_unreachable_2026-11-24.py"
    head = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=REPO,
                          capture_output=True).stdout
    assert head, "cannot read the file at HEAD"
    assert (REPO / rel).read_bytes() == head, (
        "the anchor file differs from HEAD, so it is not an untouched-file case")


def test_a_read_modify_write_still_names_its_target(fa):
    """THE COMMONEST REAL SHAPE, and the one the hook's own comment says the
    broad scan exists for. It must survive, or the repair bought silence."""
    got = fa.bash_mutations(READ_MODIFY_WRITE)
    assert got == ["bench/openrouter_tools.py"], got


def test_a_proven_target_that_cannot_exist_reports_the_sentinel(fa):
    """EXISTENCE STILL APPLIES to a proven target. Naming a file that was never
    created is the 2026-10-25 defect, and the first version of the syntax-tree
    resolver reintroduced it by skipping the check."""
    probe = REPO / "scripts" / "_never_created_probe.py"
    assert not probe.exists(), "the probe path must not exist for this to test"
    got = fa.bash_mutations(OPEN_NONEXISTENT)
    assert got == ["<heredoc-write>"], got


def test_is_work_is_never_silenced_by_the_filter(fa):
    """THE LOAD-BEARING PROPERTY. An emptied mutation list makes `is_work` False,
    which silences FIND, FOLLOW, ANALYSE and P-PASS together -- strictly worse
    than a phantom name. So the list must never come back empty."""
    for body in (ANCHOR_ONLY, READ_MODIFY_WRITE, OPEN_NONEXISTENT):
        got = fa.bash_mutations(body)
        assert got, f"empty mutation list would silence all 4 steps: {body[:40]}"


#: A shape the SYNTAX TREE CANNOT RESOLVE: the receiver comes from a loop
#: variable, so no literal reaches the write call. This is the path where the
#: broad scan plus the freshness filter is still the only available answer, and
#: without a case for it that filter is untested -- which a reversion harness
#: showed by leaving the old fallback GREEN.
UNRESOLVABLE_SHAPE = '''python3 - <<PY
import pathlib
paths = ["bench/openrouter_tools.py"]
for q in paths:
    pathlib.Path(q).write_text("x")
PY'''


def test_the_fallback_path_still_refuses_a_stale_path(fa):
    """THE FRESHNESS FILTER, exercised. The tree cannot name this body's target,
    so attribution falls to the broad scan -- and a committed file with an old
    mtime must NOT be credited, while the list must stay non-empty."""
    got = fa.bash_mutations(UNRESOLVABLE_SHAPE)
    assert got, "the fallback must never return an empty list"
    assert fa.heredoc_write_targets(
        UNRESOLVABLE_SHAPE.split("<<PY", 1)[1]) == [], (
        "the tree CAN resolve this shape, so it does not test the fallback")
    assert got == ["<heredoc-write>"], (
        f"a committed file with an old mtime was credited via the fallback: {got}")


def test_the_window_is_declared_and_wide(fa):
    """A narrow window would discard real writes from a long command."""
    assert hasattr(fa, "HEREDOC_WRITE_WINDOW_S")
    assert fa.HEREDOC_WRITE_WINDOW_S >= 600.0, fa.HEREDOC_WRITE_WINDOW_S
