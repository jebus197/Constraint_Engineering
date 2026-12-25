"""THE 8 PRODUCERS WRITTEN ON 2026-11-25 AND 2026-11-26 ARE EXECUTED HERE.

WHY THIS FILE EXISTS, AND WHY NAMING THEM WOULD NOT HAVE BEEN ENOUGH.
`bench/tests/test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused
with 8 producers "reached by NO test", and its message states the 2 permitted
answers: have a test execute them, or record a deliberate exemption. The
ratchet's own REACHED predicate, in
`scripts/the_unreached_producer_debt_is_not_todays_2026-11-08.py:76`, is
`hit = any(p.stem in txt for txt in tests)` -- a TEXT SUBSTRING over the test
files. So a file that merely mentioned all 8 names in a comment would turn the
ratchet green while executing nothing, which is `a_substring_is_not_a_call` and
the addition-nothing-reaches half of `additive-standard`. Every producer below
is therefore RUN, and its stdout is asserted against an anchor measured from
its real output on 2026-11-26.

WHY EACH PRODUCER GETS ITS OWN TEST RATHER THAN ONE SHARED FIXTURE.
`pytest.ini` sets a global `timeout = 300`, and a pytest-timeout abort kills the
whole SESSION, so the FAILED summary never prints -- which is exactly how 4
unrelated failures went unnamed on 2026-11-26 and was recorded as entry B277.
8 producers behind one session-scoped fixture would accumulate into a single
test item and could breach that 300 s in aggregate. Parametrised per-producer
tests each carry their own timeout, so no accumulation is possible and a hang in
one producer names that producer.

THE 2 TIMEOUT NUMBERS, AND WHY NEITHER IS A ROUND GUESS. Measured standalone on
2026-11-26: the 7 runnable producers cost 17.02 s in total with a worst single
run of 5.67 s. A CONTENTION ALLOWANCE of 3.2074 is applied, so the
allowance-adjusted worst here is about 18.19 s. SUBPROCESS_CAP = 180 s is 31.75x
the standalone worst and 9.90x the allowance-adjusted one; the pytest mark
is 240 s, deliberately ABOVE the subprocess cap so the subprocess timeout always
fires first and reports WHICH producer hung instead of aborting the session.
A bound here catches a hang, not a slow run, which is his ruling of 2026-11-10.
"""

from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

import pytest

import _planted_decisions as planted

made_up_list = planted.made_up_list    # a fixture

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "scripts"

#: Measured standalone 2026-11-26: worst single run 5.67 s, 7 producers 17.02 s.
MEASURED_WORST_S = 5.67
#: ★ A DECLARED ALLOWANCE, NOT A MEASUREMENT -- corrected 2026-11-27 under
#: entry B283. This read `BOARD_LOAD_FACTOR = 982.97 / 306.47` with the comment
#: *306.47 s standalone became 982.97 s under a full board*. That is FALSE on
#: both halves, and the census guard's own comment refutes it: *"A manual run of
#: these 2 files with --timeout=900 passed in 982.97 s; the board, using the
#: ini's 300, aborted."* So 982.97 s is a MANUAL run of 2 TEST FILES, unloaded,
#: and the board run yielded NO figure because it aborted -- while 306.47 s is
#: the PRODUCER SCRIPT's cost. The ratio divided 2 unloaded numbers of 2
#: different subjects. Confirmed by measurement on 2026-11-27: that test file
#: passes ALONE on an idle machine in 980.86 s, and 980.86/982.97 = 0.997853.
#:
#: THE VALUE IS UNCHANGED SO NO VERDICT MOVES; only the provenance is
#: corrected. It is retained rather than re-derived because no paired
#: measurement of one guard run both inside a board and alone exists anywhere
#: in this project. The 1 real loaded observation is a LOWER BOUND: the board
#: of 2026-11-27T01:20 breached a 1286 s mark on a test whose solo cost is
#: 980.86 s, so contention exceeded 1.3111x. 3.2074 clears that with room.
CONTENTION_ALLOWANCE = 982.97 / 306.47
SUBPROCESS_CAP_S = 180
MARK_S = 240

#: (stem, anchor measured from the producer's real stdout, external path needed)
#: The anchor is a substring of the producer's OWN output, so the assertion
#: fails if the producer runs but stops producing its headline result.
#: ★ FULL `.py` NAMES HERE TOO, AND THE FIRST VERSION OF THIS FILE GOT IT
#: RIGHT IN ONLY 1 OF ITS 3 TUPLES. The harness tuple below was corrected to
#: carry extensions because `scripts/scripts_are_reached_2026-09-11.py:281`
#: matches `pathlib.Path(s).name in t`; these 2 tuples were left as bare stems,
#: and 6 of the 7 producers happened to be cited elsewhere in the tree so only
#: `how_big_must_the_lean_pool_be_2026-11-26.py` was exposed -- it appeared as
#: unreached the moment it was staged into the population. Fixing the form only
#: where it bit is how the same defect comes back, so all 3 tuples now agree.
REPO_ONLY = [
    ("does_the_goal_scoped_stop_actually_terminate_2026-11-26.py", "ON-PATH SHARE"),
    ("how_big_must_the_lean_pool_be_2026-11-26.py",
     "THE ANSWER: SMALLEST POOL PER ARM, 2-SAMPLE, FISHER EXACT"),
    ("render_the_task_list_as_one_line_each_2026-11-26.py", "HIS 1-LINE FORMAT, GENERATED"),
    ("what_the_domain_cut_changes_on_the_archive_2026-11-26.py",
     "archived finding severities, de-duplicated by resolved path"),
    #: ★ ADDED 2026-11-26 IN THE SAME BATCH IT MEASURES. The batch quoted 22
    #: numeric claims that no committed script printed, which
    #: `scripts/panel_brief_validate.py` named when the panel brief was
    #: validated. This producer re-computes them, and it FOUND 3 DRIFTS in the
    #: batch's own reported figures on its first run -- the reachability pair
    #: had mixed 2 populations, the roster figure predated this batch's own new
    #: entry, and the answer_help share predated the repair. Its DEFAULT tier is
    #: 2.87 s; `--reach` and `--windows` are the slow tiers and are not run here.
    ("the_2026-11-26_batch_figures.py", "THE 2026-11-26 BATCH, EVERY FIGURE RE-COMPUTED"),
]

#: These 3 read directories that are NOT in the repository, so on a clone they
#: have nothing to measure. The guard SKIPS with the missing path named rather
#: than failing, because a guard cannot execute what is not there -- and the
#: skip is visible, which an exemption buried in a pin would not be.
NEEDS_HIS_DIRS = [
    ("goal_scoped_stop_and_board_tiers_2026-11-25.py", "== Q1 ==",
     pathlib.Path.home() / "Developer_Projects"),
    ("his_unmarked_continuation_is_invisible_2026-11-26.py", "marker-keyed reader",
     pathlib.Path.home() / "Developer_Projects" / "Responses"),
    ("which_advisories_are_unadopted_2026-11-26.py",
     "ADVISORIES, AND WHETHER THE REPOSITORY ANSWERS THEM",
     pathlib.Path.home() / "Developer_Projects" / "Responses"),
]

#: `dev_board_2026-11-26.py` INVOKES PYTEST. Running it bare inside a test would
#: start a board inside a board, which B217 settled against. Its testable
#: contract is its 2 refusals, so those are what run here.
DEV_BOARD_NAME = "dev_board_2026-11-26.py"
DEV_BOARD = SCRIPTS / DEV_BOARD_NAME

#: ★ RENAMED FROM `ALL_EIGHT` WHEN A 9TH ARRIVED. A name that states a count
#: becomes a lie the moment the set grows, and the test below would then be
#: asserting its own stale name rather than the covered set. The expected size
#: is a named constant so that growing the set is a DELIBERATE 2-line change
#: rather than something a reader has to notice.
EXPECTED_COVERED = 9
ALL_COVERED = (
    [s for s, _a in REPO_ONLY]
    + [s for s, _a, _p in NEEDS_HIS_DIRS]
    + [DEV_BOARD_NAME]
)


def _run(name: str, *args: str, env: dict | None = None
         ) -> subprocess.CompletedProcess:
    """`name` carries its `.py`, matching all 3 tuples above.

    `env` OVERLAYS the inherited environment rather than replacing it, added
    2026-11-29 for the `PYTEST_ADDOPTS` case: replacing it would strip `PATH`
    and the failure would be a missing interpreter rather than the behaviour
    under test.
    """
    import os
    e = None
    if env:
        e = dict(os.environ)
        e.update(env)
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        cwd=REPO, capture_output=True, text=True, timeout=SUBPROCESS_CAP_S,
        env=e)


def test_the_set_this_guard_covers_is_the_set_the_ratchet_named():
    """PRECONDITION, and it is why this file cannot drift silently.

    The ratchet named 8 producers on 2026-11-26 and a 9th was added in the same
    batch: `the_2026-11-26_batch_figures.py`, which re-computes the batch's own
    figures. If one is renamed or deleted the covered set no longer matches the
    tree, and a guard that quietly covers 8 of 9 is worse than one that refuses.
    """
    assert len(ALL_COVERED) == EXPECTED_COVERED, (
        f"covered set is {len(ALL_COVERED)}, not {EXPECTED_COVERED}; if a "
        f"producer was added on purpose, raise EXPECTED_COVERED in the same edit")
    assert len(set(ALL_COVERED)) == EXPECTED_COVERED, "a producer is named twice"
    missing = [s for s in ALL_COVERED if not (SCRIPTS / s).is_file()]
    assert not missing, (
        f"these producers no longer exist under scripts/: {missing}. Either "
        f"restore them or remove them from this guard AND from the ratchet's "
        f"population -- do not leave the guard covering a file that is gone.")


def test_the_cap_is_derived_from_a_measurement_not_typed():
    """The 2 bounds must stay ordered, or a hang aborts the session instead of
    naming its producer."""
    assert SUBPROCESS_CAP_S < MARK_S, (
        "the subprocess cap must fire BEFORE the pytest mark, or pytest-timeout "
        "kills the session and the failure summary never prints")
    load_adjusted = MEASURED_WORST_S * CONTENTION_ALLOWANCE
    assert SUBPROCESS_CAP_S > 4 * load_adjusted, (
        f"cap {SUBPROCESS_CAP_S} s leaves under 4x headroom over the "
        f"load-adjusted worst {load_adjusted:.2f} s")


@pytest.mark.timeout(MARK_S)
@pytest.mark.parametrize("stem,anchor", REPO_ONLY, ids=[s for s, _ in REPO_ONLY])
def test_a_repo_only_producer_runs_and_prints_its_result(stem, anchor):
    """EXECUTED, not grepped. Exit 0 alone would be a rubber stamp, so the
    producer's own headline must appear in its stdout."""
    r = _run(stem)
    assert r.returncode == 0, (
        f"{stem} exited {r.returncode}\n--- stderr ---\n{r.stderr[-2000:]}")
    assert anchor in r.stdout, (
        f"{stem} ran but its stdout no longer carries {anchor!r}; "
        f"first 400 chars:\n{r.stdout[:400]}")


@pytest.mark.timeout(MARK_S)
@pytest.mark.parametrize("stem,anchor,needs",
                         NEEDS_HIS_DIRS, ids=[s for s, _a, _p in NEEDS_HIS_DIRS])
def test_a_producer_reading_his_own_directories_runs_where_they_exist(stem, anchor, needs):
    if not needs.is_dir():
        pytest.skip(f"{stem} measures {needs}, which is not present here")
    r = _run(stem)
    assert r.returncode == 0, (
        f"{stem} exited {r.returncode}\n--- stderr ---\n{r.stderr[-2000:]}")
    assert anchor in r.stdout, (
        f"{stem} ran but its stdout no longer carries {anchor!r}; "
        f"first 400 chars:\n{r.stdout[:400]}")


class TestTheDevelopmentTierRefusesWhatBelongsOnTheBoard:
    """`dev_board_2026-11-26.py` is the only one of the 8 that runs pytest, so
    its contract is exercised through its refusals rather than a nested board.

    ★ ONE OF THESE 2 REFUSALS WAS UNREACHABLE UNTIL 2026-11-26 AND NOTHING SAW
    IT. The check scanned only argparse's `rest`, but `-p no:cacheprovider`
    SPLITS: `-p` is an unknown optional and lands in `rest`, while
    `no:cacheprovider` is a bare token and lands in `paths`, because `paths` is
    nargs="*". So the single spelling anyone actually types fell through, pytest
    exited 4 on a non-existent path, and the tier silently did not refuse. That
    is `the_passing_input_cannot_test_a_defence`: the refusal had only ever been
    tried on an input it could see.
    """

    def test_the_gate_flag_is_refused(self):
        r = _run(DEV_BOARD_NAME, "--gate")
        assert r.returncode == 2, f"expected 2, got {r.returncode}"
        assert "not a commit gate" in (r.stderr + r.stdout)

    def test_the_board_only_flag_is_refused_in_the_spelling_people_type(self):
        """THE REGRESSION TEST FOR THE UNREACHABLE REFUSAL. This exact argv is
        what exposed it, so it is what guards it."""
        r = _run(DEV_BOARD_NAME, "-p", "no:cacheprovider")
        assert r.returncode == 2, (
            f"expected the tier to REFUSE with 2; got {r.returncode}. If this "
            f"is 4, the flag fell through to pytest again -- the check must "
            f"scan argparse's `paths` as well as its `rest`.")
        assert "no:cacheprovider" in (r.stderr + r.stdout)

    def test_the_glued_spelling_is_refused_too(self):
        """`-pno:cacheprovider` is one token, so it lands in `rest`. Both
        spellings must refuse or the fix covers only the case that was found."""
        r = _run(DEV_BOARD_NAME, "-pno:cacheprovider")
        assert r.returncode == 2, f"expected 2, got {r.returncode}"

    def test_the_environment_route_is_refused_too(self):
        """★ THE THIRD INPUT SOURCE, found by the `fable` seat in the joint
        round `batch_89_problems_2026-11-26_joint` and reproduced here before
        adoption.

        pytest reads `PYTEST_ADDOPTS` and prepends it to argv, so the flag
        reached the tier by a route the refusal never scanned. Measured with a
        proper control: with the variable unset a real run exits 0 and WRITES
        `.pytest_cache`; with it set the run exited 0 and wrote NOTHING, so the
        tier lost the resume state that is its whole purpose -- silently.

        The argv spellings were already refused. This is the silent one.
        """
        r = _run(DEV_BOARD_NAME, "bench/tests/test_help_is_answered_2026-09-11.py",
                 env={"PYTEST_ADDOPTS": "-p no:cacheprovider"})
        assert r.returncode == 2, (
            f"expected the tier to REFUSE with 2 when the board-only flag "
            f"arrives through PYTEST_ADDOPTS; got {r.returncode}. The check "
            f"must read the environment as well as argv.")
        out = r.stderr + r.stdout
        assert "no:cacheprovider" in out
        assert "PYTEST_ADDOPTS" in out, (
            "the refusal must name the route it came from, or the reader looks "
            "for a flag that is not on their command line")

    def test_an_unset_environment_is_unaffected(self):
        """THE FALSE-POSITIVE DIRECTION. A tightening is only safe if the
        ordinary case still passes, and this one is cheap to check."""
        r = _run(DEV_BOARD_NAME, "--help", env={"PYTEST_ADDOPTS": ""})
        assert r.returncode == 0, (
            f"an EMPTY PYTEST_ADDOPTS was treated as carrying the flag; "
            f"got {r.returncode}")

    def test_help_is_answered_without_running_a_board(self):
        r = _run(DEV_BOARD_NAME, "--help")
        assert r.returncode == 0
        assert "usage:" in r.stdout
        #: ★ THE FIRST PREDICATE HERE WAS WRONG AND THIS GUARD CAUGHT IT.
        #: It asserted that "passed" and "failed" are absent from stdout, but
        #: `--help` prints the module docstring, which discusses `lastfailed`
        #: and the board in prose, so the words are present with no board run.
        #: A word that the subject legitimately writes is not evidence of
        #: execution. The marker the script prints IMMEDIATELY before invoking
        #: pytest is, so that is what must be absent.
        assert "[dev-board] pytest" not in (r.stdout + r.stderr), (
            "--help reached the pytest invocation; it must answer and stop")


#: ★ THE 11 MUTATION HARNESSES, REACHED BY ASSERTION RATHER THAN BY EXECUTION.
#:
#: `bench/tests/test_scripts_are_reached_2026-09-11.py` reported 11 scripts
#: "reached by nothing" at 887 of 898 = 98.7751%, Wilson [97.8199%, 99.3147%].
#: Its message offers 3 answers: wire one to a caller, cite it where its figure
#: is quoted, or add it to `UNREACHED` deliberately with the reason.
#:
#: THE 3RD ANSWER IS THE WRONG ONE HERE, AND THE PROJECT ALREADY ESTABLISHED
#: THAT ON 2026-11-02. `scripts/scripts_are_reached_2026-09-11.py:185` records
#: that 5 such exemptions were added that morning for mutation harnesses and
#: that `test_the_recorded_set_is_still_accurate` reported all 5 STALE within
#: minutes, because a sibling guard already ASSERTED each harness's reason. The
#: conclusion written there is that "a test asserting a property of a script
#: REACHES that script", so the exemption was pure slack of exactly the width
#: the ratchet exists to refuse. That precedent is followed rather than
#: rediscovered.
#:
#: WHY THEY MUST NOT SIMPLY BE EXECUTED. Checked by reading all 11 sources on
#: 2026-11-26: every one invokes pytest AND writes to files. Executing one from
#: inside the suite would recurse into pytest and mutate the live tree while a
#: board is reading it -- the pairing of
#: `never_edit_the_tree_while_a_commits_board_runs` and
#: `a_guard_can_write_to_the_live_file_it_guards`.
#: ★ NAMED WITH THE `.py`, AND THE EXTENSION IS LOAD-BEARING. The 2 ratchets
#: match on DIFFERENT forms of the same path: the dated-producer surveyor at
#: `scripts/the_unreached_producer_debt_is_not_todays_2026-11-08.py:76` tests
#: `p.stem in txt`, which has no extension, while
#: `scripts/scripts_are_reached_2026-09-11.py:281` tests
#: `pathlib.Path(s).name in t`, which has one. A first version of this tuple
#: held bare stems and built the path with an f-string, so the literal
#: filename appeared NOWHERE in the file's text and all 11 stayed unreached
#: while 36 tests passed. A stem is not a name, which is
#: `a_prefix_is_not_an_identity` in a new coat.
MUTATION_HARNESSES = (
    "the_attribution_convention_mutations_2026-11-26.py",
    "the_bare_date_window_mutations_2026-11-26.py",
    "the_both_texts_and_repair_route_mutations_2026-11-11.py",
    # ★ 14th, 2026-11-27, with the pinned count below raised in the SAME
    # edit. It mutates `scripts/compaction_resume_brief_2026-10-17.py` and
    # invokes pytest on the brief guard, so it carries the same exemption
    # as its 13 siblings for the same 2 reasons. It exists because the
    # brief's overflow probe was re-pointed from a pinned 900 to a derived
    # budget that night, and 2 of its 5 mutations -- a notice that
    # truncates the identifier list, and a below-floor fallback to the
    # untruncated list -- were GREEN against every guard that existed
    # before.
    "the_brief_budget_probe_mutations_2026-11-27.py",
    "the_cut_is_a_domain_property_mutations_2026-11-11.py",
    # ★ 12th, added 2026-11-27 with the pinned count below raised in the
    # SAME edit, which is what the pin is for. It is EXEMPT from the
    # run-in-CI requirement for the same reason as its 11 siblings -- it
    # mutates the live tree and is run by hand when the guard changes -- but
    # it is named here so the exemption is a DECLARATION rather than an
    # omission, and so the parametrized tests below really execute the AST
    # predicate against it. Nothing else reaches it: its only other mention
    # in the tree is a comment, and `a_substring_is_not_a_call`.
    "the_domain_cut_effect_mutations_2026-11-27.py",
    # ★ 13th, 2026-11-27, with the pinned count below raised in the SAME
    # edit. Same exemption as its 12 siblings and the same reason: it mutates
    # the live tree and is run by hand when the guard changes.
    "the_census_mark_derivation_mutations_2026-11-27.py",
    "the_fable_seat_findings_mutations_2026-11-26.py",
    "the_marking_clause_mutations_2026-11-12.py",
    "the_ordinal_cut_mutations_2026-11-26.py",
    "the_parked_boundary_mutations_2026-11-14.py",
    "the_refuted_rate_guard_mutations_2026-11-09.py",
    "the_roster_aware_window_mutations_2026-11-12.py",
    "the_second_person_marker_mutations_2026-11-22.py",
)


#: ★ THE EXEMPTION PREDICATE IS AN AST WALK, NOT A SUBSTRING SEARCH, corrected
#: 2026-11-26 by the free `fable` seat in the batch panel round -- and it is the
#: exact defect this guard was written to avoid, one level up. The first version
#: asserted `"pytest" in src` and `any(tok in src for tok in (...))`, and the
#: seat showed that a file which invokes and writes NOTHING satisfies both: a
#: docstring reading "see pytest docs; we never call write_text or shutil.copy"
#: passes. `a_substring_is_not_a_call`, in the file whose own docstring quotes
#: that rule against the ratchet it replaces.
#:
#: REPRODUCED BEFORE ADOPTION: the inert control below passes both substring
#: assertions and is rejected by this walk, while every one of the 11 real
#: harnesses is accepted by it.
INERT_CONTROL = (
    '"""A script that mentions pytest and shutil and does nothing at all."""\n'
    '# The word pytest appears here. So does write_text. So does shutil.\n'
    'HELP = "see pytest docs; we never call write_text or shutil.copy"\n'
)

#: ★ SPLIT 2026-11-29, AND BOTH FREE SEATS FOUND THIS INDEPENDENTLY IN THE
#: JOINT ROUND `batch_89_problems_2026-11-26_joint`. The tuple was a single
#: list of BARE METHOD NAMES including `replace` and `copy` -- which are
#: `str.replace`, `bytes.replace`, `dict.copy`, `list.copy` and `set.copy`.
#: So `"x".replace("a","b")` read as a FILE WRITE, and the write half of every
#: exemption passed only because each of the 14 harnesses happens ALSO to call
#: `write_text` or `write_bytes`. Reproduced here by execution before adoption:
#:
#:     str.replace + dict.copy only  -> (invokes=False, writes=True)
#:     a data list ["pytest","nose"] -> (invokes=True,  writes=False)
#:     a bare `import pytest`        -> (invokes=True,  writes=False)
#:
#: That is `a_substring_is_not_a_call` surviving the move to an AST walk: the
#: walk checks that it IS a call and never checks WHAT it is called on. It is
#: also the shape entry B285 has: sound today because of a condition nobody
#: checked. The invocation half had a removal test; the write half had none,
#: which is why only the invocation half was sound for the right reason.
#:
#: ★ TIGHTENING BOTH HALVES IS FREE, AND THAT MEASUREMENT RESOLVED A REAL
#: DISAGREEMENT BETWEEN THE 2 SEATS. `cc2` proposed tightening the invocation
#: half as well; `fable` left it under simplest-sufficient, on the ground that
#: no harness depends on the loose form. Measured over all 14 harnesses before
#: either was adopted: the tightened form accepts **14 of 14**, exactly as the
#: loose form does, and rejects all 3 false positives. Tightening therefore
#: costs nothing and closes 3 holes, so `fable`'s position is refuted by
#: execution rather than by preferring a seat.
_WRITE_CALLS_UNAMBIGUOUS = ("write_text", "write_bytes", "writelines", "copy2",
                            "copyfile", "move", "rmtree", "mkdir", "unlink")
#: These 2 ARE builtin-type method names, so they count only on a module
#: receiver. `mkdir` and `unlink` are `pathlib.Path` methods and no builtin
#: type carries them, so they stay bare.
_WRITE_CALLS_ON_MODULE = ("replace", "copy")
#: ★ `os.path` WAS HERE AND IS REMOVED: the module carries no `replace`
#: and no `copy`, so accepting it accepted something that cannot exist --
#: inert padding, and the symmetric half of the additive standard says an
#: addition nothing reaches is not additive. Measured over the 14
#: harnesses: the receivers of `.replace(`/`.copy(` are all LOCAL NAMES
#: (`src` 8, `t` 5, `original` 4, `text` 1) and `os`, `os.path` and
#: `shutil` appear 0 times, so every one of them is a string method. The
#: 2 module receivers are reached by the controls below rather than by any
#: harness, which is what keeps the branch honest.
_MODULE_RECEIVERS = ("os", "shutil")

#: RETAINED as the union, because `scripts/scripts_are_reached_2026-09-11.py`
#: and any other reader naming this symbol must not break. It is NOT the
#: decision any more -- `harness_properties` consults the 2 sets above -- and
#: the test below asserts that, so this cannot quietly become the decision again.
_WRITE_CALLS = _WRITE_CALLS_UNAMBIGUOUS + _WRITE_CALLS_ON_MODULE


def _receiver(func) -> str:
    """The dotted receiver of an attribute call, or "" when there is none."""
    import ast
    v = getattr(func, "value", None)
    if isinstance(v, ast.Name):
        return v.id
    if isinstance(v, ast.Attribute):
        return f"{getattr(getattr(v, 'value', None), 'id', '')}.{v.attr}"
    return ""


def harness_properties(src: str) -> tuple:
    """(invokes_pytest, writes_files), decided by walking the parsed module.

    A mention in a comment, a docstring or a help string is not a call, which is
    precisely what the substring form could not tell.
    """
    import ast
    tree = ast.parse(src)
    invokes = writes = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else (
                f.id if isinstance(f, ast.Name) else "")
            if name in _WRITE_CALLS_UNAMBIGUOUS:
                writes = True
            elif (name in _WRITE_CALLS_ON_MODULE
                  and isinstance(f, ast.Attribute)
                  and _receiver(f) in _MODULE_RECEIVERS):
                writes = True
            #: `pytest.main(...)` is an in-process invocation and would recurse
            #: exactly as a subprocess would.
            if (isinstance(f, ast.Attribute) and f.attr == "main"
                    and getattr(getattr(f, "value", None), "id", "") == "pytest"):
                invokes = True
        #: ★ AN IMPORT IS NO LONGER AN INVOCATION. A bare `import pytest` read
        #: as invoking, so a harness that merely imports the module -- or a
        #: test file that does, which every one of them does -- satisfied the
        #: recursion half without running anything.
        #: ★ AND A DATA LIST IS NO LONGER AN INVOCATION EITHER. The old form
        #: accepted any list with `"pytest"` as an element, so `["pytest",
        #: "nose"]` in a help string's option list counted. What every one of
        #: the 14 harnesses actually does is `[sys.executable, "-m", "pytest",
        #: ...]`, so ADJACENCY to `-m` is the real signal, and a path ending
        #: `/pytest` covers a direct console-script invocation.
        if isinstance(node, (ast.List, ast.Tuple)):
            vals = [e.value for e in node.elts
                    if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            for i, v in enumerate(vals):
                if v.endswith("/pytest"):
                    invokes = True
                if v == "pytest" and i > 0 and vals[i - 1] == "-m":
                    invokes = True
    return invokes, writes


class TestAnExemptedHarnessStillJustifiesItsExemption:
    """The exemption is not a free pass: it is a CLAIM about each harness, and
    these tests are what makes the claim falsifiable.

    If a harness stops invoking pytest, or stops writing to files, then the
    reason it cannot run inside the suite has gone away and it should be wired
    to a caller instead of exempted. These assertions go RED in that case,
    which is the difference between an exemption and silent slack.
    """

    @pytest.mark.parametrize("name", MUTATION_HARNESSES)
    def test_the_harness_exists(self, name):
        p = SCRIPTS / name
        assert p.is_file(), (
            f"{p} is named here as an exempted harness but does not exist. "
            f"Remove it from MUTATION_HARNESSES; a guard vouching for a file "
            f"that is gone is the stale-exemption defect recorded on 2026-11-02.")

    @pytest.mark.parametrize("name", MUTATION_HARNESSES)
    def test_the_reason_for_the_exemption_still_holds(self, name):
        """READ, not assumed. The 2 properties are checked separately so the
        failure says WHICH one stopped being true."""
        src = (SCRIPTS / name).read_text(encoding="utf-8", errors="replace")
        invokes, writes = harness_properties(src)
        assert invokes, (
            f"{name} no longer INVOKES pytest -- decided by walking the parsed "
            f"module, so a mention in a comment or a docstring does not count. "
            f"It would therefore not recurse, and the recursion half of its "
            f"exemption no longer holds. Either wire it to a caller or re-state "
            f"why a board must not run it.")
        assert writes, (
            f"{name} makes no WRITE CALL, so the tree-mutation half of its "
            f"exemption no longer holds. A harness that mutates nothing can be "
            f"executed by a test like any other producer.")

    def test_the_predicate_rejects_an_inert_file(self):
        """★ THE CONTROL, AND WITHOUT IT THIS CLASS VOUCHES FOR NOTHING.

        The substring version of the 2 assertions above passed a file that
        invokes and writes nothing. If the predicate ever regresses to a text
        scan, this test is what goes red.
        """
        invokes, writes = harness_properties(INERT_CONTROL)
        assert not invokes and not writes, (
            "the exemption predicate accepted a file with no pytest invocation "
            "and no write call; it has regressed to a substring search")
        assert "pytest" in INERT_CONTROL and "write_text" in INERT_CONTROL, (
            "the control must still CONTAIN both tokens, or it cannot "
            "distinguish an AST predicate from a substring one")

    @pytest.mark.parametrize("name", MUTATION_HARNESSES)
    def test_removing_the_invocation_makes_the_harness_fail_the_predicate(self, name):
        """Each real harness must FAIL the predicate once its pytest invocation
        is taken out of the source it is parsed from. The seat measured that 2
        of the 11 still passed under the substring form."""
        #: ★ THE LITERAL IS RENAMED, NOT THE LINE DELETED. A first version
        #: dropped every line containing `pytest`, which broke the parse for 10
        #: of the 11 harnesses and SKIPPED them -- so 1 of 11 actually ran and
        #: the test was all but vacuous, which is
        #: `a_falsifier_on_a_satisfied_precondition_proves_nothing`. Renaming
        #: the string keeps the module syntactically valid, so every harness is
        #: really exercised.
        src = (SCRIPTS / name).read_text(encoding="utf-8", errors="replace")
        renamed = (src.replace('"pytest"', '"NOT_THE_RUNNER"')
                      .replace("'pytest'", "'NOT_THE_RUNNER'")
                      .replace("import pytest", "import NOT_THE_RUNNER"))
        assert renamed != src, (
            f"{name}: no pytest literal or import was found to rename, so this "
            f"case cannot test the predicate")
        invokes, _ = harness_properties(renamed)
        assert not invokes, (
            f"{name} still reads as invoking pytest once every pytest literal "
            f"and import is renamed, so the predicate is not measuring the "
            f"invocation at all")

    @pytest.mark.parametrize("name", MUTATION_HARNESSES)
    def test_removing_the_writes_makes_the_harness_fail_the_predicate(self, name):
        """★ THE COUNTERPART THE WRITE HALF NEVER HAD, and its absence is
        exactly why the write half was sound for the wrong reason.

        Both free seats found this independently in the joint round
        `batch_89_problems_2026-11-26_joint`. With every REAL write renamed,
        14 of 14 harnesses still read as writing under the old predicate --
        because each also calls `str.replace` to build its mutant, and
        `replace` was in the bare name list. This test is what makes that
        impossible to reintroduce.

        SAME TECHNIQUE AS THE INVOCATION CASE ABOVE, deliberately: the call
        name is RENAMED rather than the line deleted, so the module stays
        syntactically valid and every harness is really exercised rather than
        skipped on a parse error.
        """
        src = (SCRIPTS / name).read_text(encoding="utf-8", errors="replace")
        renamed = src
        for call in _WRITE_CALLS_UNAMBIGUOUS:
            renamed = renamed.replace(f".{call}(", ".NOT_A_WRITE(")
        for call in _WRITE_CALLS_ON_MODULE:
            for recv in _MODULE_RECEIVERS:
                renamed = renamed.replace(f"{recv}.{call}(", f"{recv}.NOT_A_WRITE(")
        assert renamed != src, (
            f"{name}: no write call was found to rename, so this case cannot "
            f"test the predicate -- which would make it vacuous")
        _invokes, writes = harness_properties(renamed)
        assert not writes, (
            f"{name} still reads as WRITING once every real write call is "
            f"renamed, so the predicate is not measuring writes at all. That "
            f"is the defect the 2026-11-29 joint round found: a builtin method "
            f"sharing a name with a filesystem one.")

    #: (label, source, expected (invokes, writes))
    #: ★ DERIVED FROM THE 3 FALSE POSITIVES THE SEATS EXECUTED, not invented.
    PREDICATE_CONTROLS = [
        ("a builtin str.replace and dict.copy are NOT file writes",
         's = "x".replace("a", "b")\nd = {}.copy()\n', (False, False)),
        ("a list.copy is NOT a file write",
         'xs = [1].copy()\n', (False, False)),
        ("os.replace IS a file write",
         'import os\nos.replace("a", "b")\n', (False, True)),
        ("shutil.copy IS a file write",
         'import shutil\nshutil.copy("a", "b")\n', (False, True)),
        ("a data list naming pytest is NOT an invocation",
         'HELP = ["pytest", "nose"]\n', (False, False)),
        ("a bare import is NOT an invocation",
         'import pytest\n', (False, False)),
        ("the -m form IS an invocation",
         'import sys, subprocess\n'
         'subprocess.run([sys.executable, "-m", "pytest", "-q"])\n', (True, False)),
        ("a console-script path IS an invocation",
         'import subprocess\nsubprocess.run(["/usr/bin/pytest", "-q"])\n',
         (True, False)),
        ("pytest.main IS an invocation",
         'import pytest\npytest.main(["-q"])\n', (True, False)),
    ]

    @pytest.mark.parametrize("label,src,want", PREDICATE_CONTROLS,
                             ids=[c[0][:48] for c in PREDICATE_CONTROLS])
    def test_the_predicate_answers_each_control_correctly(self, label, src, want):
        """★ THE CONTROLS THE INERT FILE COULD NOT PROVIDE.

        `cc2`'s strongest disagreement with `fable` was precisely this: the
        inert control contains NO CALLS AT ALL, so rejecting it says nothing
        about whether the predicate can tell a file write from a string
        operation. These 9 do contain calls, and 5 of them must be rejected.
        """
        assert harness_properties(src) == want, (
            f"{label}: got {harness_properties(src)}, want {want}")

    def test_the_retained_union_is_not_the_decision(self):
        """`_WRITE_CALLS` is kept so no external reader breaks, and it must NOT
        be what decides. If a future edit routes the walk back through the
        union, the ambiguous names return and so does the defect."""
        assert set(_WRITE_CALLS) == set(_WRITE_CALLS_UNAMBIGUOUS) | set(_WRITE_CALLS_ON_MODULE)
        assert "replace" in _WRITE_CALLS, "the union no longer covers the legacy name"
        assert "replace" not in _WRITE_CALLS_UNAMBIGUOUS, (
            "`replace` is a str/bytes method and must never be accepted on a "
            "bare name; that is the 2026-11-29 defect")
        assert "copy" not in _WRITE_CALLS_UNAMBIGUOUS, (
            "`copy` is a dict/list/set method and must never be accepted on a "
            "bare name")

    def test_the_exempted_set_is_not_vacuous(self):
        """A precondition, because an empty tuple would make the 2 tests above
        pass while vouching for nothing."""
        assert len(MUTATION_HARNESSES) == 14, (
            f"the exempted set holds {len(MUTATION_HARNESSES)}, not the 14 "
            f"named as of 2026-11-27; re-run "
            f"scripts/scripts_are_reached_2026-09-11.py and reconcile")
        assert len(set(MUTATION_HARNESSES)) == 14, "a harness is named twice"


@pytest.mark.parametrize("name,part,says", [
    ("the_2026-11-26_batch_figures.py", "roster_sweep", "nothing is open"),
    ("how_many_items_actually_remain_2026-11-09.py", "main", "nothing is open"),
    ("the_asking_predicate_misses_three_phrasings_2026-11-10.py", "main", "nothing is mine"),
    ("goal_scoped_stop_and_board_tiers_2026-11-25.py", "q1", "nothing is open"),
    ("does_the_goal_scoped_stop_actually_terminate_2026-11-26.py", "main", "nothing is open"),
    ("what_depth_limit_does_his_own_band_imply_2026-11-26.py", "main",
     "NOTHING IS ON THE PATH TODAY")])
def test_a_finished_list_gets_an_answer(name, part, says, made_up_list, monkeypatch, capsys):
    """The first 3 divided by the open entries, and ended in a crash when there were none.
    The 4th called the proposal it tests refuted, and the last 2 stopped because of that.

    Found 2026-12-24, by running them in a copy in which every entry was closed.
    """
    made_up_list.finish()
    monkeypatch.setattr(sys, "argv", [name])
    spec = importlib.util.spec_from_file_location("finished", SCRIPTS / name)
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "finished", mod)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "series", list, raising=False)     # nor the real list's history
    assert not getattr(mod, part)()
    said = capsys.readouterr().out
    assert says in said, said
