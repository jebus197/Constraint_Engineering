#!/usr/bin/env python3
"""A script that disables `answer_help`'s refusal must REPLACE it, and an
unrecognised flag must never reach the work. 2026-12-07.

WHY THIS EXISTS, AND IT IS A LIVE INCIDENT RATHER THAN A HYPOTHETICAL.

`scripts/_cli_help.answer_help` refuses an unrecognised argument with exit 2.
`takes_no_arguments=False` switches that refusal OFF, and its own docstring says
the switch is "for a caller that parses its own arguments afterwards". A caller
that parses none does not RELOCATE the refusal -- it DELETES it.

On 2026-12-06 the chunked sweep ran
`bench/tests/test_operational_scripts.py::test_an_unknown_flag_is_rejected_loudly`,
which executes every swept script with `--this-flag-does-not-exist`.
`scripts/the_ds_vocabulary_mutations_2026-10-30.py` accepted the flag, entered
`main()`, and began planting mutations in live source. Two files were left
holding injected code at 23:30:32 -- `bench/ticket_store.py` (`deferred()`
narrowed) and `scripts/harvest_tickets_2026-10-17.py` (`_unmarked_kind` reduced
to a constant "pf", which inverts the ruling that 0 unmarked annotations default
to `pf`) -- and `scripts/read_founder_responses_2026-10-11.py` was touched at
the same second and restored. Ticket `pf:a0cedaa7b781`.

THE POPULATION IS 7, NOT 125, AND THE FIRST COUNT WAS MINE AND WRONG. The
ticket said 125 mutation harnesses were the hazard. **PRE-FIX MEASUREMENT,
2026-12-07, over 913 swept scripts: 7** call
`answer_help(..., takes_no_arguments=False)`, and 7 of 7 carry no
`ArgumentParser` -- 1.000000, Wilson [0.645670, 1.000000], Clopper-Pearson
[0.590384, 1.000000], 2 routes agreeing to 1.110e-16. Of the 7, **5 already
re-implemented the refusal correctly in their own code**, so the live defect was
1 script that wrote and 1 that bound a flag to a positional. The other
harnesses are safe because `argparse` rejects the bogus flag for them, or
because they never disabled the helper's refusal.

★ THOSE ARE PRE-FIX FIGURES AND THEY HAVE ALREADY MOVED. RE-RUN THE PRODUCER
BEFORE QUOTING ANY OF THEM: `scripts/a_disabled_refusal_needs_a_replacement_2026-12-07.py`,
which exits 1 while any script disables the refusal without replacing it. The
repair itself changes the population -- the fixed script leaves it, and the
producer and this guard are themselves swept scripts that join it -- so the
denominator is 915 immediately after the fix and 6 of 6 replace the refusal.
A count whose own corpus the work alters is the recorded class
`a corpus count needs its corpus`.

WHY THE POPULATION IS DERIVED BY AST AND NOT BY grep. The repair committed
alongside this guard writes the literal `takes_no_arguments=False` into a
CORRECTING COMMENT in the very file it fixes, twice, quoting the false
justification so a reader can see what moved. A text scan would therefore
report the fixed file as still defective, for ever. `ast` sees a keyword
argument of a call; a substring sees a sentence. This is the recorded class
`a substring is not a call`, and it is the same class that CAUSED the incident:
the false comment claimed the script "HAS a `--kind` flag", read out of 3
`--kind` strings that are MUTATION PAYLOAD aimed at `scripts/register.py`.

WHAT THIS ASSERTS THAT `test_operational_scripts.py` DOES NOT. That guard
asserts a NON-ZERO EXIT and nothing else. A non-zero exit does not mean nothing
was written: a script can mutate the tree and then fail, which is exactly what
happened -- the sweep's own log records the chunk as failing while the tree was
left corrupt. It also passes for the WRONG REASON on
`scripts/dump_panel_findings_2026-09-05.py`, where `--this-flag-does-not-exist`
is read as a log-directory name and exits 2 as "no such log dir". So the
property that actually protects the tree -- NO WRITE -- was asserted nowhere.
This guard asserts it.

NO FLOOR ON THE LIVE POPULATION, DELIBERATELY. An anti-vacuity floor fails when
the work PROGRESSES: fixing every script here would empty the population and
turn a floor red for the right reason, which is the recorded class
`a floor must be EXCLUDED, not merely missed`. Instead the DETECTOR is pinned
with constructed cases in both directions, so the scan cannot silently stop
seeing its subject while the live list happens to be empty.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import pathlib
import subprocess
import sys
import textwrap

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "scripts"
BOGUS = "--this-flag-does-not-exist"

sys.path.insert(0, str(SCRIPTS))
from _cli_help import usage_line_present  # noqa: E402


#: ★ ONE DEFINITION, IMPORTED -- NOT A SECOND COPY. 2026-12-07.
#:
#: This guard carried its own `disables_the_refusal`, and measured that day the
#: 2 copies DISAGREED on 4 of 11 constructed cases: `=0`, `=None`, `**{...}` and
#: a 4th positional argument were caught here and missed by the producer, so
#: `scripts/a_disabled_refusal_needs_a_replacement_2026-12-07.py` could exit 0
#: -- "0 script(s) disable the refusal and do not replace it" -- while a hole
#: existed. A producer and its guard disagreeing about what counts is exactly
#: the drift `scripts/suite_record.py`'s gate docstring warns of, and it is the
#: shape `execute-do-not-grep` names: 2 representations of 1 truth with no
#: comparator. The definition now lives in the producer and is imported here,
#: so the 2 cannot drift again.
_prod_spec = importlib.util.spec_from_file_location(
    "_disabled_refusal_producer",
    REPO_ROOT / "scripts" / "a_disabled_refusal_needs_a_replacement_2026-12-07.py")
_prod = importlib.util.module_from_spec(_prod_spec)
sys.modules["_disabled_refusal_producer"] = _prod
_prod_spec.loader.exec_module(_prod)
disables_the_refusal = _prod.disables_the_refusal


def declared_py_targets(src: str) -> list[pathlib.Path]:
    """Repository `.py` paths this script names as string constants.

    PROVEN EXACT ON THE REAL CASE, 2026-12-07: for
    `the_ds_vocabulary_mutations_2026-10-30.py` this returns the 5 files its
    MUTATIONS table targets, and that set CONTAINS all 3 files the 2026-12-06
    incident actually touched. It is a lower bound on what a script can write,
    which is why the wider digest below runs as well.
    """
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and node.value.endswith(".py") and "/" in node.value):
            p = REPO_ROOT / node.value
            if p.is_file():
                out.append(p)
    return sorted(set(out))


def _source_files() -> list[pathlib.Path]:
    """The source a mis-handled flag could plausibly rewrite.

    `bench/logs/` is excluded because it holds run artefacts that legitimately
    change, and including it would make this guard red for work that is not a
    defect -- the shape recorded as `a guard can write to the live file it
    guards`.
    """
    out: list[pathlib.Path] = []
    out += sorted(SCRIPTS.glob("*.py"))
    out += sorted((REPO_ROOT / "bench").glob("*.py"))
    out += sorted((REPO_ROOT / "bench" / "tests").glob("test_*.py"))
    out += sorted(p for p in (REPO_ROOT / "hooks").glob("*") if p.is_file())
    return out


def _combined_digest(paths: list[pathlib.Path]) -> str:
    h = hashlib.sha256()
    for p in paths:
        h.update(p.name.encode())
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


POPULATION = sorted(
    p for p in SCRIPTS.glob("*.py")
    if disables_the_refusal(p.read_text(encoding="utf-8", errors="replace"))
)


class TestTheDetectorSeesItsSubject:
    """The scan is pinned with CONSTRUCTED cases, so it cannot go blind.

    Without these, emptying the live population by fixing every script would
    leave the parametrised tests below collecting 0 cases and reporting green
    for a scan that had stopped working.
    """

    def test_a_disabled_refusal_is_detected(self):
        assert disables_the_refusal(
            "answer_help(__doc__, __file__, takes_no_arguments=False)")

    def test_an_enabled_refusal_is_not_detected(self):
        assert not disables_the_refusal(
            "answer_help(__doc__, __file__, takes_no_arguments=True)")

    def test_a_default_call_is_not_detected(self):
        assert not disables_the_refusal("answer_help(__doc__, __file__)")

    def test_the_literal_in_a_comment_is_not_detected(self):
        """The repair alongside this guard writes exactly this shape."""
        assert not disables_the_refusal(
            "# it read: `takes_no_arguments=False` because it HAS a --kind flag\n"
            "answer_help(__doc__, __file__, takes_no_arguments=True)\n")

    def test_the_literal_in_a_docstring_is_not_detected(self):
        assert not disables_the_refusal(
            '"""takes_no_arguments=False was the false justification."""\n')

    def test_a_different_function_is_not_detected(self):
        assert not disables_the_refusal(
            "something_else(__doc__, takes_no_arguments=False)")

    def test_an_attribute_call_is_detected(self):
        """`_cli_help.answer_help(...)` is the same call by another spelling."""
        assert disables_the_refusal(
            "_cli_help.answer_help(__doc__, takes_no_arguments=False)")

    @pytest.mark.parametrize("src", [
        "from _cli_help import answer_help as _ah\n"
        "_ah(__doc__, __file__, takes_no_arguments=False)",
        "from _cli_help import answer_help as _answer_help\n"
        "_answer_help(__doc__, __file__, takes_no_arguments=False)",
        "from _cli_help import answer_help\nh = answer_help\n"
        "h(__doc__, __file__, takes_no_arguments=False)",
        "answer_help(__doc__, __file__, takes_no_arguments=0)",
        "answer_help(__doc__, __file__, takes_no_arguments=None)",
        "answer_help(__doc__, __file__, None, False)",
        "F = False\nanswer_help(__doc__, __file__, takes_no_arguments=F)",
        "answer_help(__doc__, __file__, **{'takes_no_arguments': False})",
        "answer_help(__doc__, __file__, takes_no_arguments=not True)",
        "answer_help(*a)",
    ])
    def test_every_other_spelling_of_a_disabled_refusal_is_detected(self, src):
        """fable seat, 2026-12-07: 10 forms the first detector could not see."""
        assert disables_the_refusal(src)

    def test_passing_argv_alone_is_not_detected(self):
        """The 3rd positional is `argv`; 9 live scripts pass it."""
        assert not disables_the_refusal("answer_help(__doc__, __file__, argv)")

    def test_unparseable_source_is_not_claimed_either_way(self):
        assert not disables_the_refusal("def (:::")

    def test_the_offender_of_2026_12_06_would_have_been_caught(self):
        """The exact pre-fix line, so the guard is tied to the real incident."""
        assert disables_the_refusal(textwrap.dedent("""
            from _cli_help import answer_help
            answer_help(__doc__, __file__, takes_no_arguments=False)
            raise SystemExit(main())
        """))

    def test_the_fixed_offender_is_no_longer_in_the_population(self):
        """REGRESSION PIN on the 2026-12-07 repair itself."""
        offender = SCRIPTS / "the_ds_vocabulary_mutations_2026-10-30.py"
        assert offender.is_file()
        assert offender not in POPULATION, (
            "the_ds_vocabulary_mutations_2026-10-30.py has had its refusal "
            "disabled again; a bogus flag will rewrite live source")


@pytest.mark.parametrize("script", POPULATION, ids=lambda p: p.name)
class TestEveryDisabledRefusalIsReplaced:

    @pytest.fixture(autouse=True)
    def protected_tree(self):
        """Snapshot and restore every watched source file around a test that
        EXECUTES a script.

        ★ WHY THIS IS A FIXTURE AND NOT A STEP INSIDE ONE TEST -- found by this
        guard's OWN mutation harness on 2026-12-07, which is what a P-pass is
        for. The first version protected only the no-write test.
        `test_an_unknown_flag_is_refused` ran FIRST, executed the script with no
        protection at all, and under mutation M1 left `bench/ticket_store.py`
        and `scripts/read_founder_responses_2026-10-11.py` holding injected
        code -- the very 2 files of the 2026-12-06 incident, reproduced by the
        instrument written to prevent it. Worse, the no-write test then
        snapshotted the ALREADY-CORRUPT tree as its baseline, found no change,
        and PASSED. A guard whose own first action defeats its own measurement
        is the recorded class `a probe's location can manufacture the failure`.

        As a fixture the protection is inherited by every test in this class,
        including any added later, so the hole cannot reopen by omission.
        """
        watched = _source_files()
        before = {p: p.read_bytes() for p in watched}
        yield before
        moved = [p for p in watched if p.read_bytes() != before[p]]
        for p in moved:
            p.write_bytes(before[p])
        still = [p for p in watched if p.read_bytes() != before[p]]
        assert not still, (
            f"this guard changed {[p.name for p in still]} and could not put "
            f"them back. Restore by hand with `git checkout HEAD -- <paths>` "
            f"before trusting any later result.")

    def test_an_unknown_flag_is_refused(self, script: pathlib.Path):
        """Exit 2 AND the output must NAME the argument.

        ★ `returncode != 0` IS NOT ENOUGH, and that weaker form is what mutation
        M2 walked straight through. With its rejection removed,
        `ffafp_liveness_check_2026-09-22.py` binds `--this-flag-does-not-exist`
        to its positional session id, finds no such transcript, and exits **1**
        -- an unrelated failure wearing a refusal's clothes. The predicate here
        is DERIVED FROM THE SUBJECTS rather than chosen: measured 2026-12-07
        across all 6 live members, `rc == 2` holds 6 of 6 and "the output names
        the argument" holds 6 of 6, while M2's observed behaviour satisfies
        neither. Exit 2 is the project's own convention for an unrecognised
        argument -- `argparse` uses it, `answer_help` raises `SystemExit(2)`,
        and all 5 self-rejecting scripts `return 2`.
        """
        proc = subprocess.run(
            [sys.executable, str(script), BOGUS],
            capture_output=True, text=True, timeout=180, cwd=str(REPO_ROOT))
        blob = (proc.stdout or "") + (proc.stderr or "")
        named = (BOGUS in blob
                 or "unrecognis" in blob.lower()
                 or "unrecogniz" in blob.lower())
        assert proc.returncode == 2, (
            f"{script.name} disables answer_help's refusal with "
            f"takes_no_arguments=False and answered {BOGUS} with exit "
            f"{proc.returncode}, not 2. Exit 0 accepts it; any other non-zero "
            f"code reports an unrelated failure. The switch relocates the "
            f"refusal; it does not remove the duty.\n{blob[-800:]}")
        assert named, (
            f"{script.name} exited 2 but never named {BOGUS}, so a caller "
            f"cannot tell a rejected flag from an ordinary failure.\n"
            f"{blob[-800:]}")

    def test_an_unknown_flag_writes_nothing(self, script: pathlib.Path,
                                            protected_tree):
        """The property that actually protects the tree.

        A non-zero exit does not mean nothing was written: on 2026-12-06 the
        chunk recorded a FAILURE while the tree was left corrupt. Nothing
        asserted this before.
        """
        declared = declared_py_targets(
            script.read_text(encoding="utf-8", errors="replace"))
        subprocess.run([sys.executable, str(script), BOGUS],
                       capture_output=True, text=True, timeout=180,
                       cwd=str(REPO_ROOT))
        moved = [p for p in protected_tree
                 if p.read_bytes() != protected_tree[p]]
        assert moved == [], (
            f"{script.name} rewrote {len(moved)} source file(s) in answer to "
            f"{BOGUS}: {[p.name for p in moved]}. Its declared .py targets are "
            f"{[p.name for p in declared]}. An unrecognised argument must not "
            f"reach the work.")

    def test_help_is_answered_and_writes_nothing(self, script: pathlib.Path,
                                                 protected_tree):
        proc = subprocess.run([sys.executable, str(script), "--help"],
                              capture_output=True, text=True, timeout=180,
                              cwd=str(REPO_ROOT))
        moved = [p for p in protected_tree
                 if p.read_bytes() != protected_tree[p]]
        assert moved == [], (
            f"{script.name} rewrote {len(moved)} source file(s) in answer to "
            f"--help: {[p.name for p in moved]}. A --help must never act.")
        assert proc.returncode == 0, proc.stderr[-1500:]
        assert usage_line_present(proc.stdout), (
            f"{script.name} --help printed no usage: line, so it did not "
            f"answer the request")
