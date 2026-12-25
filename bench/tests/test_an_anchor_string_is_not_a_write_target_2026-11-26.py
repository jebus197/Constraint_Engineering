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


# ======================================================================================
# F10, 2026-12-12 -- THE SENTINEL PROTECTED 1 OF THE 5 STEPS, NOT 5
#
# `test_is_work_is_never_silenced_by_the_filter` above states the load-bearing
# property in its own docstring: "An emptied mutation list makes `is_work` False,
# which silences FIND, FOLLOW, ANALYSE and P-PASS together -- strictly worse than
# a phantom name. So the list must never come back empty." It then asserts only
# that the list is NON-EMPTY. The 4 steps it names were never checked, and 3 of
# them were silenced anyway: `audit()` gates FIND, FOLLOW, FIX and P-PASS behind
# `code_touched`, and both sentinels classified as `other`.
#
# MEASURED AT HEAD before the repair (producer
# scripts/the_sentinel_loses_4_of_5_ffafp_steps_2026-12-12.py, and the copy it
# measured was byte-identical to HEAD):
#   * a sentinel-only turn was demanded 1 of 5 steps (ANALYSE) against 4 of 5 for
#     an identical turn naming a real code path;
#   * a heredoc that REALLY wrote `bench/_f10_sentinel_probe.py` -- a path
#     `classify_path` calls 'code' -- was demanded 1 step, driven end to end;
#   * 64 of 1489 real Bash calls reduce to a sentinel, 0.042982, Wilson
#     [0.033803, 0.054513], Clopper-Pearson [0.033256, 0.054558], and 44 of those
#     64 name a code-shaped path (an UPPER bound on entry -- the sentinel erases
#     the distinction, which is the defect itself);
#   * `followed` was reachable for `<in-place>` by 4 of 4 plausible tree scans and
#     for `<heredoc-write>` by 1 of 4, that 1 being a grep for the literal token.
#
# THE REPAIR IS 2 HALVES AND NEITHER WORKS ALONE, which is this project's
# composability standard rather than a claim that 2 fixes coexist:
#   (1) `classify_path` returns 'code' for a sentinel -- an unnameable write is
#       not a benign write. ALONE this re-arms a FOLLOW demand that no genuine
#       scan can satisfy, which is the 2026-11-26 loop arriving from a new door.
#   (2) `_bases_of` returns the empty base set for EVERY sentinel, not just
#       `<in-place>` -- which routes `followed` to the lenient "any tree scan
#       before the edit" branch. ALONE this changes nothing about the lost steps.
# Together: 4 of 5 steps demanded AND the FOLLOW demand satisfiable. The tests
# below assert both halves and the composition.
# ======================================================================================


def _sentinel_turn(fa, path, scans=()):
    """A turn whose ONLY mutation evidence is `path`, built the way `scan` builds one."""
    return {"mutations": [path], "searches": [list(s) for s in scans],
            "scans": [list(s) for s in scans], "reads": {},
            "first_mut": 0, "last_mut": 0, "mut_first": {path: 0}}


def test_the_sentinel_tokens_have_exactly_ONE_definition(fa):
    """The 2 tokens were 4 re-typed literals across 3 functions, which is how
    `_bases_of` came to special-case 1 of them and miss the other."""
    assert hasattr(fa, "MUTATION_SENTINELS"), "the sentinel set is not declared"
    assert fa.MUTATION_SENTINELS == frozenset({"<in-place>", "<heredoc-write>"}), \
        fa.MUTATION_SENTINELS
    assert fa.is_mutation_sentinel("<in-place>")
    assert fa.is_mutation_sentinel("<heredoc-write>")
    assert fa.is_mutation_sentinel("  <heredoc-write> ")      # whitespace tolerated
    # CONTROLS: nothing that is a real path may be called a sentinel.
    for ordinary in ("bench/board_budget.py", "experimental_notes/NOTE.md",
                     "/tmp/x.log", "<heredoc-write", "heredoc-write>", "",
                     "<something-else>"):
        assert not fa.is_mutation_sentinel(ordinary), ordinary


def test_EVERY_sentinel_bash_mutations_can_emit_is_covered(fa):
    """★ THE ANCHOR IS DERIVED FROM THE SUBJECT, NEVER RE-TYPED HERE.

    A 3rd sentinel added to `bash_mutations` without a consumer update is exactly
    how F10 arose. This walks `bash_mutations`'s own syntax tree for angle-bracket
    string literals and asserts `is_mutation_sentinel` covers each one, so the
    guard cannot agree with a stale copy of the list.
    """
    import ast
    import inspect
    import textwrap
    tree = ast.parse(textwrap.dedent(inspect.getsource(fa.bash_mutations)))
    found = {n.value for n in ast.walk(tree)
             if isinstance(n, ast.Constant) and isinstance(n.value, str)
             and n.value.startswith("<") and n.value.endswith(">")}
    # The constants are referenced by NAME now, so resolve the module globals too.
    found |= {getattr(fa, nm) for nm in ("SENTINEL_INPLACE", "SENTINEL_HEREDOC")}
    assert found, "no sentinel literal found at all -- the extractor is broken"
    uncovered = sorted(t for t in found if not fa.is_mutation_sentinel(t))
    assert not uncovered, (
        f"bash_mutations can emit {uncovered}, which no consumer treats as a "
        "sentinel -- this is the F10 defect returning")


def test_a_sentinel_only_turn_is_demanded_the_SAME_steps_as_a_real_code_path(fa):
    """HALF 1 OF THE REPAIR, as a property rather than as a mechanism.

    This is the assertion `test_is_work_is_never_silenced_by_the_filter` names in
    its docstring and does not make. At HEAD both sentinels gave ['ANALYSE'].
    """
    control = fa.audit(_sentinel_turn(fa, "bench/board_budget.py"))
    assert control["code"] is True
    expected = set(control["missing"])
    assert {"FIND", "FOLLOW", "P-PASS"} <= expected, expected
    for sent in sorted(fa.MUTATION_SENTINELS):
        v = fa.audit(_sentinel_turn(fa, sent))
        assert v["is_work"] is True, sent
        assert v["code"] is True, (
            f"{sent} still classifies as a non-code write, so FIND, FOLLOW, FIX "
            f"and P-PASS are not demanded of it: {v['missing']}")
        assert set(v["missing"]) == expected, (
            f"{sent} is demanded {sorted(v['missing'])} where a real code path is "
            f"demanded {sorted(expected)}")


def test_the_FOLLOW_demand_on_a_sentinel_turn_IS_SATISFIABLE(fa):
    """HALF 2 OF THE REPAIR, and the reason half 1 is not a loop.

    An unsatisfiable FFAFP demand is the failure mode his 2026-11-26 instruction
    names, and this file exists because of it. A sentinel names no file, so a
    FOLLOW for it can only be credited by the lenient route -- ANY tree scan
    before the edit. Driven over plausible scans, not argued.
    """
    plausible = ["grep -rn ffafp_audit hooks/", "grep -rn heredoc hooks/",
                 "rg write_text hooks/", "grep -rn classify_path hooks/ bench/"]
    for sent in sorted(fa.MUTATION_SENTINELS):
        for cmd in plausible:
            v = fa.audit(_sentinel_turn(fa, sent, scans=[[-1, cmd]]))
            assert v["followed"] is True, (
                f"FOLLOW for {sent} is NOT satisfiable by {cmd!r} -- an "
                "unsatisfiable demand is the loop this file was written to close")
            assert "FOLLOW" not in v["missing"], (sent, cmd, v["missing"])
        # AND IT IS NOT VACUOUS: no scan at all is still a FOLLOW miss.
        v0 = fa.audit(_sentinel_turn(fa, sent))
        assert "FOLLOW" in v0["missing"], (
            f"a turn that scanned NOTHING still passes FOLLOW for {sent}, so the "
            "lenient route has become vacuous")


def test_a_sentinel_does_NOT_relax_FOLLOW_for_the_nameable_paths_beside_it(fa):
    """THE LOOSENING THAT WAS CONSIDERED AND REFUSED.

    Routing a MIXED turn to the lenient branch whenever a sentinel is present
    would let the commonest shape in this project -- a heredoc write plus a file
    edit -- satisfy FOLLOW with any unrelated grep. The nameable paths still
    govern.
    """
    real = "bench/board_budget.py"
    sent = "<heredoc-write>"
    turn = {"mutations": [sent, real], "searches": [[-1, "grep -rn unrelated_token x/"]],
            "scans": [[-1, "grep -rn unrelated_token x/"]], "reads": {},
            "first_mut": 0, "last_mut": 1, "mut_first": {sent: 0, real: 1}}
    v = fa.audit(turn)
    assert "FOLLOW" in v["missing"], (
        "a sentinel in the mutation set relaxed FOLLOW for the real path beside "
        f"it: {v}")
    # ... and a scan that DOES name the real path satisfies it.
    turn2 = dict(turn)
    turn2["scans"] = [[-1, "grep -rn board_budget.py bench/"]]
    turn2["searches"] = turn2["scans"]
    assert "FOLLOW" not in fa.audit(turn2)["missing"]


def test_the_sentinel_branch_swallowed_NOTHING_ELSE(fa):
    """CONTROLS on `classify_path`, because a new early return can shadow the
    rules below it."""
    assert fa.classify_path("bench/board_budget.py") == "code"
    assert fa.classify_path("experimental_notes/NOTE.md") == "doc"
    assert fa.classify_path("/tmp/exp45.log") == "transient"
    assert fa.classify_path("bench/cdsfl_registry/targets/exp51_biology") == "other"
    assert fa.classify_path("$NEVER_SET_ANYWHERE_XYZ/file.py") == "unresolved"


def test_a_real_heredoc_code_write_through_a_COMPUTED_path_is_demanded_the_cycle(fa):
    """END TO END, with a file that really lands in the repository.

    The shape `bash_mutations`'s own RESIDUAL LIMIT comment names: the body READS
    a stale existing file (whose quoted name survives existence and fails
    freshness) and WRITES through a computed path (so no literal reaches the
    syntax-tree resolver). The list empties, falls back to the sentinel, and a
    real `.py` file is on disk.
    """
    import subprocess
    rel = "bench/_f10_guard_probe.py"
    target = REPO / rel
    assert not target.exists(), f"probe target already exists: {target}"
    stale = "docs/GLOSSARY.md"
    assert (REPO / stale).exists(), f"fixture missing: {stale}"
    cmd = ("python3 - <<'PY'\n"
           "import pathlib\n"
           f"cfg = pathlib.Path({stale!r})\n"
           "_ = cfg.read_text(encoding='utf-8')[:10]\n"
           'parts = ["bench", "_f10_guard_probe", "py"]\n'
           "tgt = pathlib.Path(parts[0]) / (parts[1] + chr(46) + parts[2])\n"
           "tgt.write_text(chr(120) + ' = 1' + chr(10))\n"
           "PY\n")
    try:
        rc = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True,
                            cwd=str(REPO))
        assert rc.returncode == 0, rc.stderr
        assert target.exists(), "the probe did not write the file it claims to"
        muts = fa.bash_mutations(cmd)
        assert muts == ["<heredoc-write>"], (
            f"this shape no longer reduces to the sentinel, so it no longer "
            f"tests the F10 defect: {muts}")
        assert fa.classify_path(rel) == "code", "the real target is not code-shaped"
        turn = _sentinel_turn(fa, muts[0])
        v = fa.audit(turn)
        assert v["code"] is True, (
            "a real repository code write was judged a non-code write, so FIND, "
            f"FOLLOW, FIX and P-PASS went undemanded: {v['missing']}")
        assert {"FIND", "FOLLOW", "P-PASS"} <= set(v["missing"]), v["missing"]
    finally:
        if target.exists():
            target.unlink()
    assert not target.exists(), f"the probe failed to remove {target}"
    porc = subprocess.run(["git", "status", "--porcelain", "--", rel],
                          capture_output=True, text=True, cwd=str(REPO)).stdout.strip()
    assert porc == "", f"the probe left the tree dirty: {porc}"


# ======================================================================================
# F15's STANDING OBLIGATION, applied to F10's own 2 new scripts: a producer no test
# reaches is an addition reaching nothing, which `additive-standard`'s symmetric half
# forbids. Neither is RUN in full here, and the reason is specific rather than
# squeamish: the mutation harness edits `hooks/ffafp_audit.py` in place, and a board
# running it concurrently would be judged against a mutated gate. The precedent for
# reaching a heavy producer through `--help` and its pure helpers is this project's own
# `test_the_second_route_harness_is_reached_by_help`.
# ======================================================================================

_F10_PRODUCER = "scripts/the_sentinel_loses_4_of_5_ffafp_steps_2026-12-12.py"
_F10_HARNESS = "scripts/the_sentinel_classification_mutations_2026-12-12.py"


def _load_script(rel):
    spec = importlib.util.spec_from_file_location(
        "f10_" + pathlib.Path(rel).stem.replace("-", "_"), REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_both_F10_scripts_answer_help():
    """The cheapest reach, and it is not nothing: an argparse error or an import
    error at module scope turns this red."""
    import subprocess
    for rel in (_F10_PRODUCER, _F10_HARNESS):
        assert (REPO / rel).exists(), rel
        p = subprocess.run([sys.executable, str(REPO / rel), "--help"],
                           capture_output=True, text=True, cwd=str(REPO))
        assert p.returncode == 0, (rel, p.returncode, p.stderr[-400:])
        assert "usage" in p.stdout.lower(), (rel, p.stdout[:200])


def test_the_F10_producers_intervals_agree_with_an_INDEPENDENT_route():
    """VALIDATE THE INSTRUMENT AGAINST A KNOWN ANSWER.

    The exact-tail Clopper-Pearson route in that producer raised OverflowError at
    n = 1489 on its first run -- `comb(1489, i)` is a 400-digit int and
    `int ** float` overflows -- so it now sums in mpmath. That is the n the real
    measurement uses, so the regression is pinned at that n and not at a toy one.
    """
    m = _load_script(_F10_PRODUCER)
    for k, n in ((64, 1489), (44, 64), (1, 19), (0, 13)):
        w1 = m.wilson(k, n)
        w2 = m.wilson_scipy(k, n)
        if w2 is not None:
            assert max(abs(w1[0] - w2[0]), abs(w1[1] - w2[1])) < 1e-9, (k, n, w1, w2)
        c1 = m.cp_scipy(k, n)
        c2 = m.cp_exact(k, n)                      # the route that used to overflow
        assert isinstance(c2[0], float) and isinstance(c2[1], float), (k, n, c2)
        if c1 is not None:
            assert max(abs(c1[0] - c2[0]), abs(c1[1] - c2[1])) < 1e-6, (k, n, c1, c2)
        assert 0.0 <= c2[0] <= k / n <= c2[1] <= 1.0, (k, n, c2)


def test_the_F10_mutation_harness_anchors_STILL_RESOLVE_against_the_live_hook():
    """★ THE PROPERTY WORTH A TEST, not a smoke check.

    Every mutation anchor is lifted from the live source at run time, so a
    refactor of `classify_path` or `_bases_of` that moved the repair would make
    the harness raise instead of silently passing -- the failure this project has
    had 3 times under `derive the anchor, never re-type it`. This drives that
    derivation without applying a single mutation.
    """
    h = _load_script(_F10_HARNESS)
    src = (REPO / "hooks" / "ffafp_audit.py").read_text(encoding="utf-8")
    muts = h.mutations(src)
    assert len(muts) >= 7, len(muts)
    for label, old, new in muts:
        assert old != new, label
        assert src.count(old) == 1, (
            f"anchor for {label!r} resolves {src.count(old)} times in the live "
            "hook, so that mutation would test nothing")
    # AND IT IS NOT VACUOUS: a source missing the repair must RAISE, not pass.
    broken = src.replace("    if is_mutation_sentinel(p):\n", "    if False:\n", 1)
    with pytest.raises(SystemExit):
        h.mutations(broken)


def test_the_F10_mutation_harness_REFUSES_a_nested_run():
    """★ THIS LOOP RAN, so the fuse is pinned rather than trusted.

    The harness runs this guard file, and this guard file now reaches the harness.
    Before the harness had an argparse, `--help` fell through to its `main()`:
    pytest ran the harness, which ran pytest, which ran the harness -- 5 minutes
    and 12+ interleaved processes on an 8 GiB machine. Worse, each instance
    captures its OWN copy of the subject before mutating it, so the interleaving
    left `hooks/ffafp_audit.py` MUTATED when the chain was killed, with
    `classify_path`'s sentinel branch still `if False`. Argparse closed the
    `--help` route; this asserts the fuse that closes the rest.
    """
    import os
    import subprocess
    h = _load_script(_F10_HARNESS)
    assert h.RECURSION_FUSE, "the harness declares no recursion fuse"
    env = dict(os.environ)
    env[h.RECURSION_FUSE] = "1"
    before = (REPO / "hooks" / "ffafp_audit.py").read_bytes()
    p = subprocess.run([sys.executable, str(REPO / _F10_HARNESS)],
                       capture_output=True, text=True, cwd=str(REPO), env=env)
    assert p.returncode == 2, (p.returncode, p.stdout[-300:], p.stderr[-300:])
    assert "NESTED" in p.stderr, p.stderr[-300:]
    assert (REPO / "hooks" / "ffafp_audit.py").read_bytes() == before, (
        "a refused nested run still touched the subject")
