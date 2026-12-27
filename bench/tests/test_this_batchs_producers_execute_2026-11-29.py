"""THE 2026-11-29 BATCH'S PRODUCERS ARE EXECUTED, NOT MERELY COMMITTED.

★ WHY THIS FILE EXISTS. `bench/tests/test_an_unreached_producer_set_cannot_grow_2026-11-08.py`
refused this batch's board with 3 producers reached by no test:

    a_guard_rewrites_two_live_files_2026-11-27.py
    how_much_of_his_burndown_list_is_done_2026-11-27.py
    the_shrink_breaks_the_gate_cost_guard_2026-11-27.py

That refusal is correct and is the symmetric half of the additive standard: an
addition nothing reaches is not additive. Over this project's record since
2026-08-01, 11 confirmed defects were additions that did nothing against 0
confirmed removals of something needed. Re-pinning to silence the ratchet is
how a ratchet becomes a rubber stamp, so the debt is PAID here instead.

★ AND IT IS WHAT MAKES THEIR FIGURES CITABLE. `measured-rate-travels-with-its-script`
says a measured rate may be cited only if its producer is committed alongside
it. A producer nothing ever runs is a weaker thing still: it is a claim about
evidence that has never been checked to still run. The headline anchors below
are substrings of each producer's OWN stdout, so a producer that runs but stops
producing its result fails rather than passing silently.

★ WHY A NEW FILE RATHER THAN EXTENDING THE 2026-11-26 SIBLING. That file's own
comment records the lesson: a name that states a count becomes a lie the moment
the set grows. Its name states a DATE, and these producers are not of that date.
A 2nd dated file is honest; a dated file holding undated members is not.

★ THE 4th MEMBER RUNS IN `--check-anchors` MODE, DELIBERATELY.
`the_render_write_split_mutations_2026-11-29.py` INVOKES PYTEST. Running it bare
here would start a board inside a board, which entry B217 settled against and
which the 2026-11-26 sibling already refuses for `dev_board_2026-11-26.py` on
the same grounds. Its anchor-check mode runs no pytest and checks the property
that actually rots -- `a_mutation_harness_must_derive_its_anchors`, where 2 of 5
misses in an earlier harness here were the probe rather than the subject.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "scripts"

#: Measured on this machine 2026-11-29: 2.79 s, 1.21 s, 0.16 s and 0.30 s.
#: The cap is ~60x the slowest, which is well above the 3.2074x board-contention
#: allowance the 2026-11-26 sibling derives and leaves no room for a flake to
#: read as a defect.
SUBPROCESS_CAP_S = 180

#: (script name WITH its extension, argv after it, an anchor from its OWN stdout)
#: ★ FULL `.py` NAMES, because `scripts/scripts_are_reached_2026-09-11.py:281`
#: matches `pathlib.Path(s).name in t` -- a bare stem leaves a producer reading
#: as unreached the moment it is the only citation it has. The 2026-11-26
#: sibling got this right in 1 of its 3 tuples on the first attempt.
PRODUCERS = [
    ("a_guard_rewrites_two_live_files_2026-11-27.py", [],
     "A GUARD ON THE COMMIT BOARD REWRITES 2 LIVE VERSIONED FILES"),
    ("how_much_of_his_burndown_list_is_done_2026-11-27.py", [],
     "SELF-CHECK against the delivered document's own 3 tallies"),
    ("the_shrink_breaks_the_gate_cost_guard_2026-11-27.py", [],
     "DOES B256'S SHRINK BREAK THE GUARD ON THE BOARD'S OWN COST?"),
    ("the_render_write_split_mutations_2026-11-29.py", ["--check-anchors"],
     "MUTATION ANCHOR CHECK -- no pytest is run"),
    #: ★ THE BATCH'S FIGURE PRODUCER. Added in the same batch it measures, for
    #: the reason `measured-rate-validates-travels-with-its-script` gives: every
    #: number this batch states to the founder or to a panel seat is printed
    #: here, so a figure that stops reproducing fails a test rather than
    #: surviving as prose. It also carries the z3 `unsat` that is the batch's
    #: central claim, so a termination proof that breaks is a RED test.
    ("the_2026-11-29_batch_figures.py", [],
     "THE 2026-11-29 BATCH, EVERY FIGURE RE-COMPUTED"),
]

#: The 2 files entry B285 is about. Their bytes must be identical before and
#: after the whole set runs.
DERIVED = REPO / "experimental_notes" / "CDSFL_TASK_LIST_ONE_LINE.md"
ARCHIVE_GLOB = "CDSFL_TASK_LIST_SETTLED_ARCHIVE_*.md"


def _run(name: str, argv: list[str]) -> subprocess.CompletedProcess:
    target = SCRIPTS / name
    if not target.is_file():
        pytest.skip(f"not in this checkout: {name}")
    return subprocess.run([sys.executable, str(target), *argv], cwd=REPO,
                          capture_output=True, text=True,
                          timeout=SUBPROCESS_CAP_S)


#: Runs a script with every archived run left out that began after the script's own day. A
#: measurement is of its day: on 26 December 2026 a new run in the archive turned 1 of them red.
AS_OF_ITS_DAY = """
import pathlib, re, runpy, sys
script = sys.argv[1]
day = re.findall(r"20\\d\\d-\\d\\d-\\d\\d", script)[-1].replace("-", "")
def begun_by_then(find):
    def found(self, *a, **kw):
        for p in find(self, *a, **kw):
            run = re.search(r"/bench/logs/[^/]*?_(20\\d{6})T\\d{6}Z", str(p))
            if run is None or run[1] <= day:
                yield p
    return found
for name in ("glob", "rglob"):
    setattr(pathlib.Path, name, begun_by_then(getattr(pathlib.Path, name)))
sys.argv = [script]
sys.path[0] = str(pathlib.Path(script).parent)
runpy.run_path(script, run_name="__main__")
"""


def _run_as_of_its_day(name: str) -> subprocess.CompletedProcess:
    target = SCRIPTS / name
    if not target.is_file():
        pytest.skip(f"not in this checkout: {name}")
    return subprocess.run([sys.executable, "-c", AS_OF_ITS_DAY, str(target)], cwd=REPO,
                          capture_output=True, text=True, timeout=SUBPROCESS_CAP_S)


def _derived_state() -> tuple[str | None, list[str]]:
    h = (hashlib.sha256(DERIVED.read_bytes()).hexdigest()
         if DERIVED.is_file() else None)
    names = sorted(p.name for p in (REPO / "experimental_notes").glob(ARCHIVE_GLOB))
    return h, names


class TestEveryProducerRuns:
    @pytest.mark.parametrize("name,argv,anchor", PRODUCERS,
                             ids=[p[0] for p in PRODUCERS])
    def test_it_exits_zero_and_prints_its_headline(self, name, argv, anchor):
        r = _run(name, argv)
        assert r.returncode == 0, (
            f"{name} exited {r.returncode}\n"
            f"--- stdout tail ---\n{r.stdout[-1500:]}\n"
            f"--- stderr tail ---\n{r.stderr[-1500:]}")
        assert anchor in r.stdout, (
            f"{name} ran but its headline is gone, so it no longer produces "
            f"the result it is cited for.\nwanted: {anchor!r}\n"
            f"--- stdout tail ---\n{r.stdout[-1500:]}")


#: The measuring scripts of 11 to 15 December: (name, exit code, words from its own output).
#: Exit 1 is how a script reports that a claim it tested was refuted.
DECEMBER = [
    ("a_path_can_exist_and_be_invisible_2026-12-11.py", 0, "briefs naming a path that EXISTS but a sandbox CANNOT SEE"),
    ("are_the_suite_failures_a_recurring_population_2026-12-14.py", 0, "ARE THE SUITE'S FAILURES A RECURRING POPULATION?"),
    ("has_a_guard_ever_caught_anything_2026-12-15.py", 0, "HAS A GUARD EVER CAUGHT ANYTHING?"),
    ("site_b_count_reconciled_2026-12-13.py", 0, "ALL IDENTITIES HOLD"),
    ("the_negation_list_refuses_a_well_formed_brief_2026-12-12.py", 0, "current negation alternatives"),
    ("what_the_jetsam_reports_say_about_the_freeze_2026-12-15.py", 0, "ceiling the suite runner enforces on its own chunks"),
    ("what_the_unjudgeable_guards_cost_2026-12-15.py", 0, "WHAT THE UNJUDGEABLE GUARDS COST"),
    ("which_predicate_counts_what_site_b_releases_2026-12-13.py", 1, "FALSIFIED lines printed: 3"),
]
#: These 4 compared forms of the budget hook that its repair of 14 December replaced. Their
#: figures belong to that hook, so on today's they must stop, not print.
OF_AN_OLDER_HOOK = [
    "the_negation_alone_is_scoped_and_the_verb_is_not_2026-12-14.py",
    "the_negation_and_the_verb_reach_only_their_own_sentence_2026-12-13.py",
    "the_negation_scope_fix_measured_both_ways_2026-12-13.py",
    "the_scope_rules_measured_on_the_widened_hook_2026-12-14.py",
]


class TestTheMeasurementsOfDecember:
    @pytest.mark.parametrize("name,code,words", DECEMBER, ids=[p[0] for p in DECEMBER])
    def test_it_still_produces_what_it_is_cited_for(self, name, code, words):
        r = _run_as_of_its_day(name)
        assert (r.returncode, words in r.stdout) == (code, True), (r.stdout + r.stderr)[-1500:]

    @pytest.mark.parametrize("name", OF_AN_OLDER_HOOK)
    def test_a_measurement_of_a_replaced_hook_prints_no_figure(self, name):
        r = _run(name, [])
        assert r.returncode == 1 and len(r.stdout.splitlines()) <= 1, r.stdout[-1500:]

    def test_the_search_for_unstable_guards_finds_them(self):
        """The whole script runs tests on the live tree; its 2 reading halves are run here."""
        import importlib.util
        path = SCRIPTS / "does_this_guards_verdict_depend_on_the_committed_tree_2026-12-11.py"
        spec = importlib.util.spec_from_file_location("_unstable_guards", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        board = mod.board_files()
        found = {p.name for p in mod.candidates(board)}
        assert 20 <= len(found) < len(board), sorted(found)[:5]


class TestTheSetIsNotVacuous:
    """ANTI-VACUITY. An empty or shrinking set would make the class above pass
    on nothing, which is how a coverage guard stops covering."""

    def test_the_expected_members_are_present(self):
        """★ THE `or True` THAT WAS HERE FIRST ASSERTED NOTHING.
        It was written to tolerate a clone missing a script, but `A or True` is
        a tautology, which is `a_fix_can_make_sibling_tests_pass_vacuously` --
        1 red test and 2 asserting nothing. The count pin is the real content,
        and the per-file tolerance belongs in `_run`'s skip, where it already
        lives."""
        assert len(PRODUCERS) == 5, (
            "growing this set must be a deliberate 2-line change, not "
            "something a reader has to notice")
        assert len({n for n, _a, _h in PRODUCERS}) == 5, "a name repeats"

    def test_every_name_carries_its_extension(self):
        for name, _argv, _a in PRODUCERS:
            assert name.endswith(".py"), name

    def test_no_anchor_is_empty(self):
        for name, _argv, anchor in PRODUCERS:
            assert len(anchor) >= 20, (name, anchor)


class TestRunningThemDoesNotDirtyTheTree:
    """ENTRY B285, AS A PROPERTY OF THE WHOLE SET RATHER THAN OF 1 SCRIPT.

    `a_guard_can_write_to_the_live_file_it_guards`: the board executes every
    one of these, so if any of them writes a tracked file the board dirties the
    tree it is judging and the commit records bytes nobody tested. Measured
    before the repair: a bare run of the renderer changed 2 tracked files and
    minted 1 new one, at an implied 87.61 MiB of new versioned blobs per 60
    days.
    """

    def test_the_derived_files_are_byte_identical_afterwards(self):
        before = _derived_state()
        for name, argv, _a in PRODUCERS:
            _run(name, argv)
        after = _derived_state()
        assert before[0] == after[0], (
            "the 1-line task list changed while this batch's producers ran, "
            "which is entry B285 A GUARD ON THE COMMIT BOARD REWRITES 2 LIVE "
            "VERSIONED FILES")
        assert before[1] == after[1], (
            f"the settled-archive set changed: {before[1]} -> {after[1]}. A "
            f"producer minted a tracked file during a board run.")


class TestTheB20DryRunArmConfigIsLaunchable:
    """★ THE CONFIG IS CHECKED BEFORE LAUNCH DAY, NOT ON IT.

    `bench/b20_configs/b20_dry_run_arm.json` is PROPOSED and NOT LAUNCHED --
    the founder's go is required. A config nothing verifies is an addition
    nothing reaches, and the cost of discovering a broken path at launch is a
    wasted board plus a wasted run. These assertions are what make its own
    claims checkable.

    THE ARM IS THE MIDDLE OF 3 RANKED SETTINGS: `--hil-review` ON, `--act`
    WITHHELD. `scripts/are_the_two_switches_the_whole_set_2026-11-08.py`
    establishes by execution that those 2 are the WHOLE set of shut gates and
    that in this setting the actuator records a RESUME decision with evidence
    and takes 0 actions.
    """

    CFG = REPO / "bench/b20_configs/b20_dry_run_arm.json"

    def _cfg(self):
        import json
        if not self.CFG.is_file():
            pytest.skip(f"not in this checkout: {self.CFG}")
        return json.loads(self.CFG.read_text())

    def test_it_parses_and_carries_every_key_the_runner_needs(self):
        d = self._cfg()
        need = ("test_article", "models", "experiment_name", "domain",
                "max_rounds", "wall_clock_cap_s")
        missing = [k for k in need if k not in d]
        assert not missing, f"the config omits {missing}"

    def test_every_path_it_names_exists(self):
        """A path that does not resolve is a run that dies after the board."""
        d = self._cfg()
        art = REPO / d["test_article"]
        assert art.is_file(), f"test_article does not exist: {art}"
        for c in d.get("context_files", []):
            assert (REPO / c).is_file(), f"context file does not exist: {c}"

    def test_the_act_switch_is_absent_from_its_launch_command(self):
        """★ THE ASSERTION THAT MATTERS MOST. Enabling the actuator is the
        founder's ruling and his alone. A config that quietly carried `--act`
        would turn a dry run into an acting one."""
        d = self._cfg()
        cmd = d["_the_launch_command"].split("#")[0]
        assert "--act" not in cmd, (
            "the launch command carries --act, which enables the actuator to "
            "resume unattended. That is the founder's release, not this "
            "config's, and the dry-run arm is defined by its absence.")
        shell, script = cmd.split()
        assert shell == "bash" and (REPO / script).is_file(), cmd
        assert "run_simulated_experiment_sandboxed.sh" in (REPO / script).read_text(), (
            "the recorded start command must go through the sandbox copy, or the seats "
            "work in the live repository")

    def test_the_domain_cut_is_not_quietly_enforced(self):
        """`domain_cut_enforced` defaults OFF by the 2026-11-26 decision, which
        measured that enforcing it moves +4747 and -6573 CRITICAL calls on
        severities never scored on those scales. A config switching it on would
        reverse a measured decision silently."""
        d = self._cfg()
        assert d.get("domain_cut_enforced", False) is False, (
            "this config enables the domain cut, which the 2026-11-26 batch "
            "deliberately left opt-in and OFF")

    def test_its_bounds_are_finite(self):
        """His standing goal has both halves: do not cut corners, and do not
        let the work become infinite."""
        d = self._cfg()
        assert 0 < d["max_rounds"] <= 8, d["max_rounds"]
        assert 0 < d["wall_clock_cap_s"] <= 3600, d["wall_clock_cap_s"]


class TestTheBreakRunner:
    """`scripts/break_it_on_purpose_2026-12-23.py`, on a small project built here.

    Its live list of breaks is deliberately NOT asserted: a line of code that moves would
    turn this red with nothing wrong, which is the failure he asked us to stop building.
    """

    @pytest.fixture
    def small(self, tmp_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_breaks", SCRIPTS / "break_it_on_purpose_2026-12-23.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        (tmp_path / "sums.py").write_text("def add(a, b):\n    return a + b  # total\n")
        (tmp_path / "test_sums.py").write_text(
            "import pytest\nfrom sums import add\n\n\n"
            "@pytest.mark.parametrize('total', [5], ids=['2 and 3'])\n"
            "def test_it_adds(total):\n    assert add(2, 3) == total\n")
        return mod, tmp_path

    def test_it_tells_a_caught_break_from_a_missed_one_and_restores(self, small):
        mod, root = small
        before = (root / "sums.py").read_bytes()
        group = {"tests": ["test_sums.py"], "cases": [
            ["sums.py", "subtracts", "a + b", "a - b", "test_it_adds[2 and 3]"],
            ["sums.py", "only a comment", "# total", "# sum", "test_it_adds"],
            ["sums.py", "red, but not the test named", "a + b", "a * b", "test_of_something_else"]]}
        assert mod.run_group(group, root) == (1, 3)
        assert (root / "sums.py").read_bytes() == before

    def test_tests_that_were_already_red_prove_nothing(self, small):
        mod, root = small
        (root / "sums.py").write_text("def add(a, b):\n    return 0\n")
        with pytest.raises(RuntimeError, match="not green before"):
            mod.run_group({"tests": ["test_sums.py"], "cases": []}, root)

    def test_a_text_that_moved_is_named(self, small):
        mod, root = small
        cases = [["sums.py", "gone", "a - b", "", "x"], ["none.py", "no file", "a", "", "x"],
                 ["sums.py", "still there", "a + b", "", "x"]]
        lost = mod.lost_anchors({"g": {"cases": cases}}, root)
        assert [x.split(": ")[1] for x in lost] == ["gone", "no file"]


class TestATimeAloneIsNoChange:
    NAME = "render_the_task_list_as_one_line_each_2026-11-26.py"

    def test_his_short_list_keeps_its_time_until_an_entry_changes(self, tmp_path):
        def written() -> str:
            r = _run(self.NAME, ["--out-dir", str(tmp_path)])
            assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]
            return (tmp_path / DERIVED.name).read_text(encoding="utf-8")

        times = re.findall(r"^\d\d \w+ \d{4}, \d\d:\d\d .+$", first := written(), re.M)
        assert len(times) == 2
        old = first.replace(times[0], "01 May 2026, 09:00 BST.")
        (tmp_path / DERIVED.name).write_text(old, encoding="utf-8")
        assert written() == old
        (tmp_path / DERIVED.name).write_text(old.replace(" OPEN ", " DONE ", 1), encoding="utf-8")
        assert "01 May 2026" not in (now := written()) and " OPEN " in now


class TestTheCausesOfTheFailures:
    """`scripts/why_the_tests_keep_failing_2026-12-23.py`, on 8 made-up failures.

    Its real list is NOT asserted: the next failure on record would turn this red.
    """

    @pytest.fixture
    def causes(self, tmp_path, monkeypatch):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_causes", SCRIPTS / "why_the_tests_keep_failing_2026-12-23.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rows = [("STALE", "STALE", "remake")] * 5 + [("LIVE", "LIVE", "plant")] * 2
        rows += [("STALE", "LIVE", "plant")]
        data = tmp_path / "failures.json"
        data.write_text(json.dumps({
            "causes": {"STALE": "a stale file", "LIVE": "a live value"},
            "rows": [dict(zip(("reader_a", "reader_b", "cure"), r)) for r in rows]}))
        monkeypatch.setattr(mod, "DATA", data)
        monkeypatch.setattr(sys, "argv", ["causes"])
        return mod

    def test_it_counts_the_causes_and_the_repairs(self, causes, capsys):
        """The readers agree on 7 of 8; 36 of 64 by chance: (0.875 - 0.5625) / 0.4375."""
        assert causes.main() == 0
        said = " ".join(capsys.readouterr().out.split())
        for part in ("8 tests on record as failing; the 2 readers name the same cause for 7, "
                     "kappa 0.714286",
                     "5 a stale file 2 a live value 1 they differ",
                     "5 0.625000 Wilson [0.305742, 0.863156] "
                     "Clopper-Pearson [0.244863, 0.914767] remake", "3 0.375000"):
            assert part in said, said

    def test_2_routes_that_disagree_stop_it(self, causes, monkeypatch):
        monkeypatch.setattr(causes, "Z", 1.0)
        with pytest.raises(AssertionError):
            causes.main()
