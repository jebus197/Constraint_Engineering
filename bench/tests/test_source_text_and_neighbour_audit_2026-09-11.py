"""Task A6: two unmeasured classes, measured. Both came back better than feared.

I11 -- A SOURCE-TEXT TEST BREAKS ON AN EDIT THAT CHANGES NOTHING IT ASSERTS.
This is `execute-do-not-grep`'s converse and it is not hypothetical: it fired 4
times on 2026-09-10 and 09-11, every time on a CORRECT change, and twice on
guards written the same day they broke. Every instance was a COMMENT GROWING
under a window, an index, or a body slice.

  Census: 70 of 5026 test functions assert that a literal appears in the text of
  a Python source file -- 1.3928%, Wilson [1.1039%, 1.7559%].

  Experiment, against `bench/reference_runner_v3.py` and the 84 test files that
  name it. An inert comment APPENDED AFTER THE LAST LINE reddens **0 of 84**,
  0.0000%, Wilson [0.0000%, 4.3732%]: no test in this suite asserts on the
  runner's raw bytes. An inert comment INSERTED INSIDE A FUNCTION reddens 2 of
  84, 2.3810%, Wilson [0.6554%, 8.2714%] -- and both are LEGITIMATE, because
  `test_citation_content` and `test_experiment_run_ledger` cite the runner BY
  LINE NUMBER and noticing that lines moved is their job. Both are repaired at
  stage 0 of the pre-commit hook.

I13 -- A TEST IS GREEN BECAUSE A NEIGHBOUR CATCHES THE REGRESSION. Measured by
destroying a function outright (`return None`) and asking which of the files
naming it go red.

  First answer: 11 of 37 "claimants" survived, 29.7297%. THAT NUMBER WAS WRONG
  AND A 15-MINUTE READ OF 3 SURVIVORS REFUTED IT. All 3 were correct:
  `test_fix_complexity` asserts `"compute_rk" not in called` -- it names the
  symbol to require it is NOT called; `test_target_complexity_is_reported`
  AST-scans for CALL SITES, which emptying a function does not move; and
  `test_instrument_gaps_from_panel`'s own docstring RECORDS a prior mutation
  study of the same function.

  So "names it" is a bad proxy for "claims to cover it". Refined to files that
  actually CALL the symbol: **0 of 22 survived, 0.0000%, Wilson [0.0000%,
  14.8655%], Clopper-Pearson [0.0000%, 15.4373%]**.

  I13 IS NOT SUPPORTED OVER THIS SAMPLE, and the boundary is stated rather than
  buried: 5 functions in 1 module. The upper bound is 15%, not 0, and a wider
  sweep could still find instances. What is settled is that the alarming figure
  was an artefact of the proxy.
"""
from __future__ import annotations

import importlib.util
import pathlib
import json
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSERTION_SET = ROOT / "resources" / "SOURCE_TEXT_ASSERTION_SET.json"
CENSUS = ROOT / "scripts" / "source_text_assertions_2026-09-11.py"
FRAGILITY = ROOT / "scripts" / "source_text_fragility_2026-09-11.py"
NEIGHBOUR = ROOT / "scripts" / "neighbour_catches_it_2026-09-11.py"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


class TestTheCensusDetectorSeesItsOwnWorkedExamples:
    """THE CONTROL THAT MADE THE CENSUS TRUSTWORTHY, and it failed first.

    The detector tracked only names bound DIRECTLY to `read_text()`. Built from
    3 of the 4 guards that actually broke here, the control detected 1 of 3 --
    so `51 of 5026` was a fact about the detector. A census whose instrument
    cannot see its own worked examples measures the instrument.
    """

    def _probe(self, tmp_path):
        d = tmp_path / "bench" / "tests"
        d.mkdir(parents=True)
        (d / "test_probe.py").write_text(
            "from pathlib import Path\n"
            "REPO = Path('.')\n"
            "SRC = (REPO / 'hooks' / 'pre-commit').read_text()\n"
            "\n"
            "def test_window_form():\n"
            "    src = (REPO / 'bench' / 'reference_runner_v3.py').read_text()\n"
            "    window = src[10:410]\n"
            "    assert 'literal' in window\n"
            "\n"
            "def test_body_slice_form():\n"
            "    src = (REPO / 'bench' / 'x.py').read_text()\n"
            "    body = src[src.index('def f'):]\n"
            "    assert 'literal' in body\n"
            "\n"
            "def test_module_level_form():\n"
            "    assert 'GUARDS=' in SRC\n",
            encoding="utf-8")
        return d

    def test_all_three_shapes_are_detected(self, tmp_path):
        m = _load(CENSUS, "census_probe")
        m.TESTS = self._probe(tmp_path)
        rows, total = m.survey()
        assert total == 3, total
        found = {r[1] for r in rows}
        assert found == {"test_window_form", "test_body_slice_form",
                         "test_module_level_form"}, found

    def test_a_test_that_calls_code_is_not_flagged(self, tmp_path):
        """ANTI-VACUITY. A detector that flagged everything would 'detect' the
        3 shapes above and mean nothing."""
        m = _load(CENSUS, "census_probe2")
        d = tmp_path / "bench" / "tests"
        d.mkdir(parents=True)
        (d / "test_clean.py").write_text(
            "from bench.repo_paths import is_archived_run_output\n"
            "\n"
            "def test_it_executes():\n"
            "    assert is_archived_run_output('bench/logs/x') is True\n",
            encoding="utf-8")
        m.TESTS = d
        rows, total = m.survey()
        assert total == 1 and rows == [], rows

    #: (what stands above the test, its name and arguments, its body, listed or not)
    LOOKED_UP = [
        ("a path in a constant", "RUNNER = Path('bench') / 'x.py'\n",
         "def test_it(self):\n    assert 'literal' in RUNNER.read_text()\n", True),
        ("a path in a class attribute", "class TestIt:\n    HOOK = Path('hooks/pre-commit')\n",
         "    def test_it(self):\n        assert 'literal' in self.HOOK.read_text()\n", True),
        ("a path handed in as an argument",
         "FILES = ['scripts/x.py']\n@pytest.mark.parametrize('rel', FILES)\n",
         "def test_it(rel):\n    assert 'literal' in (Path('.') / rel).read_text()\n", True),
        ("the source of a function", "",
         "def test_it():\n    assert 'literal' in inspect.getsource(len)\n", True),
        ("the parsed program", "RUNNER = Path('bench/x.py')\n",
         "def test_it():\n    tree = ast.parse(RUNNER.read_text())\n"
         "    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}\n"
         "    assert 'literal' in names\n", True),
        ("the same name holds source text in ANOTHER test",
         "def test_other():\n    out = Path('bench/x.py').read_text()\n    assert out\n",
         "def test_it():\n    out = subprocess.run(['python3', 'bench/x.py']).stdout\n"
         "    assert 'literal' in out\n", False),
        ("a program is run by its path", "RUNNER = Path('bench/x.py')\n",
         "def test_it():\n    r = subprocess.run(['python3', str(RUNNER)])\n"
         "    assert 'literal' in r.stdout\n", False),
        ("a note is read", "NOTE = Path('docs/x.md')\n",
         "def test_it():\n    assert 'literal' in NOTE.read_text()\n", False),
    ]

    @pytest.mark.parametrize(("above", "test", "listed"), [c[1:] for c in LOOKED_UP],
                             ids=[c[0] for c in LOOKED_UP])
    def test_a_name_means_what_it_means_in_that_test(self, tmp_path, above, test, listed):
        """Until 2026-12-24 a name counted in every test of its file once it had held source
        text in 1 of them, so 11 of 152 listed tests RAN a program; and the first 5 forms
        here were not seen at all."""
        m = _load(CENSUS, "census_probe3")
        (tmp_path / "test_probe.py").write_text(above + test, encoding="utf-8")
        m.TESTS = tmp_path
        rows, _ = m.survey()
        assert [r[1] for r in rows] == (["test_it"] if listed else []), rows


class TestTheCensusIsCurrent:
    def test_the_class_has_not_grown_silently(self):
        """A RATCHET, not a pin. The count may fall freely; a RISE means a new
        source-text assertion was written and should be justified in its own
        docstring rather than arriving unnoticed.
        """
        m = _load(CENSUS, "census_live")
        rows, total = m.survey()
        assert total > 4000, f"only {total} test functions scanned"
        # 82, RAISED FROM 80 ON 2026-10-06, AND THE RAISE IS JUSTIFIED HERE BECAUSE
        # THIS RATCHET'S CONTRACT ASKS FOR THAT RATHER THAN FOR A PIN. 4 new
        # source-text assertions arrived with the POST, star-topology and
        # pre-verdict-sweep guards. 2 WERE CONVERTED TO EXECUTING CHECKS rather than
        # counted: the launcher's argv to the POST is now captured by CALLING the
        # launcher, and the recovery report's 2 labelled blocks are now asserted on
        # its printed OUTPUT, including their order, so a reader cannot meet the
        # stale answer first. Both are strictly better tests than the source matches
        # they replaced.
        #
        # THE 2 THAT REMAIN CANNOT EXECUTE, and that is a property of where they sit:
        # `test_the_gate_inputs_are_captured_at_the_real_verdict` and
        # `test_a_difference_is_logged_loudly` in
        # test_pre_verdict_sweep_shadow_2026-10-06.py both assert on the
        # pre-verdict sweep shadow, which lives inline in `run_experiment`'s main
        # round loop and cannot be reached without dispatching a whole experiment.
        # Their companion assertions in the same file DO execute: the convergence
        # gate is called twice with different unresolved-critical counts to prove the
        # shadow can detect a difference at all, and the shadow's placement in the
        # sweep's `else` branch is checked by walking the AST rather than by matching
        # text.
        # 105, RAISED FROM 98 ON 2026-10-28, AND EVERY ROW OF THE OVERSHOOT WAS READ
        # BEFORE THE PIN MOVED -- which is this ratchet's own standing condition and the
        # precedent set when it went 82 -> 98.
        #
        # 4 OF THE OVERSHOOT WERE CONVERTED RATHER THAN COUNTED, which the message below
        # asks for and which is the whole point of the ceiling. 3 were added by the
        # 2026-10-28 session itself and are now gone from this census: the route probe's
        # roster check is structural on the parsed module instead of a substring; the
        # gate-cost timeout check reads the MARK'S VALUE off the parsed decorator and
        # compares it with the global limit; and the hook's parallelism check TOKENISES
        # the command with shlex instead of asking whether "-n " appears, which the
        # form "-n4" defeated. The 4th was adjacent, in
        # test_no_ruling_is_dropped_for_being_short_2026-10-17.py: a check that
        # matched the exact expression building the harvester's anchor and now measures
        # the anchors PRODUCED -- 3 fields, an 8-character hex digest that addresses the
        # annotation's own text, and a numeric ordinal.
        #
        # THE REMAINDER, READ AND LEFT: 9 rows arrived in files added after 2026-10-12,
        # all from the 16th and 17th -- the composer fallback flag, the measured-failure
        # ceiling, 3 on the unmeasured ladder, capability keyed on identity, the ladder
        # order, and the word layer's merge rule. Each asserts on a literal that sits
        # INLINE in a long runner function rather than behind a callable, which is the
        # same structural reason the 2 rows in
        # test_pre_verdict_sweep_shadow_2026-10-06.py are
        # are recorded below as unconvertible. They are counted, not excused.
        # 98, RAISED FROM 82 ON 2026-10-12, AND ALL 16 OF THE OVERSHOOT WERE READ
        # INDIVIDUALLY FIRST. His instruction, verbatim: *"skip the archeology, or we
        # just end up like a dog chasing its own tail and never making any meaningful
        # progress. It's too late in the day. Just look at the 11 cases specifically and
        # if the tests are relevant, use them as intended and give me back my green
        # board."*
        #
        # THE 11 NEW-FILE CASES, EACH NAMED, AND EVERY ONE IS DOING REAL WORK. Several
        # are in the ONLY form available, which is the condition
        # `scripts/source_text_assertions_2026-09-11.py` sets in its own closing note:
        # "Some of these are the only check available".
        #
        #   test_it_reads_the_gates_own_K_not_a_private_copy  -- the review trigger must
        #     be PASSED the gate's own window width. A second copy of K would drift from
        #     the gate it reasons about, and a call-site ARGUMENT is not reachable by
        #     executing the callee.
        #   test_the_refuted_design_is_recorded_not_merely_avoided -- the n*-based
        #     trigger design, refuted at 4 of 5 converged runs, must stay RECORDED so it
        #     is not proposed again. A documentation property has no executable form.
        #   test_preflight_does_not_turn_it_on -- `run_preflight` must not enable the
        #     substance test. A negative about a DIFFERENT function's body.
        #   test_it_never_calls_the_gates_estimator -- walks the AST for a call to
        #     `_estimate_gamma`, the 2.3882x-to-8.1068x error the round budget exists to
        #     avoid. Structural by nature; its executable half was already converted on
        #     2026-10-12 into a moved-threshold invariance check that runs.
        #   test_the_check_calls_route_rather_than_reading_it -- that the promotion check
        #     CALLS the router instead of reading it, which is `execute-do-not-grep`
        #     asserted about another test.
        #   test_the_call_site_does_not_read_a_patchable_signature -- a MUTATION GUARD:
        #     reading `inspect` at the call site would make the cap default patchable and
        #     the guard above it vacuous.
        #   test_an_interval_is_retained_where_the_quantity_is_sampled -- the multi-rung
        #     archive share is a SAMPLE and must keep its confidence interval. A
        #     discipline about how a figure is reported.
        #   test_the_round_record_carries_the_gate_telemetry -- the per-round record must
        #     carry the gate's inputs, so a verdict can be re-derived afterwards.
        #   test_each_caller_imports_the_repaired_helper -- every caller must import the
        #     REPAIRED git-state helper rather than its own copy. This is precisely the
        #     producer-and-consumer-agree check, and the thing it guards is an import.
        #   test_the_restore_reads_the_direct_signal -- the restore must read the direct
        #     signal rather than infer it.
        #   test_the_shrink_refusal_still_protects_rows -- that repairing the ledger's
        #     citation did not weaken the row-protection refusal it sits inside.
        #
        # THE RATCHET STILL BITES. It is pinned to the MEASURED value, not above it, so
        # a 99th assertion fails this immediately -- and `test_the_baseline_is_honest`'s
        # sibling rule (a pin may not exceed the measurement) is what makes a pin-above
        # impossible to use as licence. 2 of this session's own source-text assertions
        # were CONVERTED to checks that execute rather than counted, and one of those
        # conversions immediately exposed a test-ordering fault, which is the argument
        # for converting where it is possible at all.
        #
        # ★ THE SET IS PINNED BESIDE THE COUNT, 2026-11-01, BECAUSE THE COUNT COULD
        # NOT NAME THE NEWCOMER. The census read 106 against the 105 recorded on
        # 2026-10-28 and NOTHING IN THE RECORD COULD SAY WHICH ASSERTION WAS NEW --
        # only the number had been stored, so the docstring's own advice (CONVERT the
        # new one rather than raise the ceiling) was unusable. That is exactly the
        # "pin a set, not a count" defect, found inside the instrument meant to
        # enforce this class of discipline. The count assertion is KEPT; the set is
        # ADDED beside it, and a breach now prints the newcomer by name.
        pinned = json.loads(ASSERTION_SET.read_text())
        pinned_keys = set(pinned["assertions"])
        live_keys = {f"{r[0]}::{r[1]}" for r in rows}
        added = sorted(live_keys - pinned_keys)
        gone = sorted(pinned_keys - live_keys)
        assert not added, (
            f"{len(added)} source-text assertion(s) NOT in the pinned set:\n  "
            + "\n  ".join(added)
            + "\nRe-read scripts/source_text_assertions_2026-09-11.py's docstring "
              "before adding these to resources/SOURCE_TEXT_ASSERTION_SET.json: 4 "
              "guards of this class broke on CORRECT changes in a single day. "
              "Prefer CONVERTING an assertion to one that EXECUTES over widening "
              "the set; 2 of the 4 added on 2026-10-06 were converted that way.")
        assert len(rows) <= pinned["_count"], (
            f"{len(rows)} source-text assertions against the pinned "
            f"{pinned['_count']}, and yet no unpinned key -- the set and the count "
            f"disagree, which means one of the 2 is being maintained and the other "
            f"is not.")
        if gone:  # a CONVERSION, which is the outcome the docstring asks for
            print(f"\n  {len(gone)} pinned source-text assertion(s) no longer "
                  f"present (converted or deleted):\n    " + "\n    ".join(gone)
                  + "\n  Shrink resources/SOURCE_TEXT_ASSERTION_SET.json to match.")

    def test_the_census_runs(self):
        r = subprocess.run([sys.executable, str(CENSUS)], cwd=ROOT,
                           capture_output=True, text=True, timeout=900)
        assert r.returncode == 0, r.stderr[-400:]
        assert "CENSUS, NOT A VERDICT" in r.stdout


#: Arguments that make each script mutate `mod.py` in a scratch repository.
_SCRIPT_ARGS = {
    FRAGILITY.name: ["--target", "mod.py", "--mode", "eof"],
    NEIGHBOUR.name: ["--module", "mod.py", "--symbol", "f"],
}
_COMMITTED_MOD = "def f():\n    return 1\n"
_UNCOMMITTED_LINE = "# UNCOMMITTED WORK the refusal exists to protect\n"


def _git_env():
    """The parent environment minus GIT_*: under the pre-commit hook GIT_INDEX_FILE
    and GIT_DIR point at the REAL repository, and a scratch `git` must not use them."""
    import os
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _scratch_repo(tmp_path, script):
    """A git repository holding a copy of `script` (so its REPO is this tree), a
    committed `mod.py` and 1 committed test file that names and calls it."""
    import shutil
    if shutil.which("git") is None:
        pytest.skip("git is not on PATH")
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "bench" / "tests").mkdir(parents=True)
    copy = repo / "scripts" / script.name
    shutil.copy(script, copy)
    (repo / "mod.py").write_text(_COMMITTED_MOD, encoding="utf-8")
    (repo / "bench" / "tests" / "test_x.py").write_text(
        "# covers mod.py\nimport sys, pathlib\n"
        "sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))\n"
        "from mod import f\n\n\ndef test_f():\n    assert f() == 1\n",
        encoding="utf-8")
    # Loading the copy in-process writes scripts/__pycache__/, which would make
    # the tree dirty and turn every run into a refusal.
    (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    env = _git_env()
    for args in (["init", "-q"], ["add", "-A"],
                 ["-c", "user.name=t", "-c", "user.email=t@example.invalid",
                  "-c", "commit.gpgsign=false", "commit", "-q", "--no-verify",
                  "-m", "base"]):
        r = subprocess.run(["git", *args], cwd=repo, env=env,
                           capture_output=True, text=True)
        assert r.returncode == 0, f"git {args} -> {r.returncode}\n{r.stderr}"
    return repo, copy


class TestTheExperimentsRefuseToRunUnsafely:
    """Both scripts mutate a TRACKED file and revert with `git checkout --`.

    EXECUTED, not read (panel round 16, 2026-09-17). The test this replaces
    asserted that `REFUSING`, `git checkout` and `finally:` appear in each
    script's text, inside the file whose subject is that such assertions do not
    test behaviour. A copy of either script with its first `tree_is_clean()`
    check disabled kept all 3 strings, passed, and then destroyed an
    uncommitted edit. Both properties are now run: the refusal on a dirty tree,
    and the revert when the mutated run raises."""

    @pytest.mark.parametrize("script", [FRAGILITY, NEIGHBOUR], ids=lambda p: p.stem)
    def test_a_dirty_tree_is_refused(self, script, tmp_path):
        repo, copy = _scratch_repo(tmp_path, script)
        (repo / "mod.py").write_text(_COMMITTED_MOD + _UNCOMMITTED_LINE,
                                     encoding="utf-8")
        r = subprocess.run([sys.executable, str(copy), *_SCRIPT_ARGS[script.name]],
                           cwd=repo, env=_git_env(), capture_output=True,
                           text=True, timeout=300)
        survived = _UNCOMMITTED_LINE in (repo / "mod.py").read_text(encoding="utf-8")
        assert survived, (
            f"{script.name} ran on a dirty tree and its `git checkout --` revert "
            f"destroyed uncommitted work (exit {r.returncode})")
        assert r.returncode == 2 and "REFUSING" in r.stderr, (
            f"{script.name} did not refuse a dirty tree: exit {r.returncode}\n"
            f"{r.stderr[-2000:]}")

    @pytest.mark.parametrize("script", [FRAGILITY, NEIGHBOUR], ids=lambda p: p.stem)
    def test_the_revert_runs_when_the_mutated_run_raises(self, script, tmp_path,
                                                         monkeypatch):
        """The `finally`, executed: the 2nd test run (the one made while the
        target is mutated) raises, and the target must still be restored."""
        repo, copy = _scratch_repo(tmp_path, script)
        for k in [k for k in __import__("os").environ if k.startswith("GIT_")]:
            monkeypatch.delenv(k)
        m = _load(copy, f"revert_{script.stem}")
        assert m.REPO == repo, f"the copy resolved REPO to {m.REPO}, not the scratch tree"
        calls = []

        def run(paths, timeout=3600):
            calls.append(list(paths))
            if len(calls) == 2:
                assert (repo / "mod.py").read_text(encoding="utf-8") != _COMMITTED_MOD, (
                    "the 2nd run was reached with the target unmutated")
                raise RuntimeError("injected failure during the mutated run")
            return (0, []) if script == FRAGILITY else []

        monkeypatch.setattr(m, "run", run)
        monkeypatch.setattr(sys, "argv", [str(copy), *_SCRIPT_ARGS[script.name]])
        with pytest.raises(RuntimeError, match="injected failure"):
            m.main()
        assert len(calls) == 2, f"the run was not reached as expected: {calls}"
        assert (repo / "mod.py").read_text(encoding="utf-8") == _COMMITTED_MOD, (
            f"{script.name} left the target mutated after an exception mid-run")

    def test_the_neighbour_script_separates_naming_from_calling(self):
        """The refinement that moved the headline from 29.7297% to 0.0000%."""
        m = _load(NEIGHBOUR, "neighbour_live")
        assert m.calls_it("bench/tests/test_fix_complexity.py", "compute_rk") is False, (
            "test_fix_complexity asserts compute_rk is NOT called; counting it "
            "as a coverage claim is what produced the wrong figure")
        assert m.claimants("compute_rk"), "nothing names compute_rk at all"


class TestTheFindingsAreRecordedWhereAReaderWillLook:
    def test_the_task_list_entry_carries_both_figures(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import task_list_markers as tlm
        lines = (ROOT / "experimental_notes"
                 / "CDSFL_MASTER_TASK_LIST.md").read_text().splitlines()
        es = sorted(tlm.parse_entries(), key=lambda e: e.line_no)
        for k, e in enumerate(es):
            if e.ident == "A6":
                end = tlm.body_bounds(lines, [e.line_no - 1 for e in es], k)[1]
                block = "\n".join(lines[e.line_no - 1:end])
                assert "0 of 84" in block, "the I11 result is not on the entry"
                assert "0 of 22" in block, "the I13 result is not on the entry"
                assert "29.7297%" in block, (
                    "the entry no longer records the figure that was WRONG, so "
                    "the correction it carries has lost its subject")
                return
        raise AssertionError("entry A6 is gone from the task list")
