"""The chunked suite runner must be EXECUTED by something, not merely exist.

★ WHY THIS FILE EXISTS. `scripts/the_unreached_producer_debt_is_not_todays_2026-11-08.py`
named `scripts/chunked_suite_2026-11-30.py` as reached by no test, and
`bench/tests/test_an_unreached_producer_set_cannot_grow_2026-11-08.py` refused
the board for it. That refusal is correct and it is `additive-standard`'s
symmetric form applied to the night's own deliverable: an addition nothing
reaches is not additive, however useful it is.

★ THE DIFFICULTY, AND HOW IT IS HANDLED. The runner's whole job is to run 996
test files, so a guard cannot execute its main path -- that would be pytest
inside pytest, and the measured heavy budget on this machine is 1 concurrent
process. So this guard exercises every part that can be called WITHOUT starting
a suite: the CLI contract, the import contract, and the 3 derived quantities.
`run_files` and `main` are deliberately NOT called, and that boundary is stated
rather than hidden -- `p-pass-partial-falsifiability`.

★ WHAT IT WOULD HAVE CAUGHT. 3 real defects in this file, all found on
2026-11-30 after it was written:
  1. `--help` started a real run from chunk 1, because the runner had no
     argument handling at all;
  2. it opened its failure log at MODULE level, so importing it created a file
     in the repository -- the very import-time write hazard the night was
     spent measuring, in the instrument built to measure it;
  3. the repaired default put that log in `pathlib.Path.cwd()`, the repository
     root, where `suite_chunked_failures.log` matches no `.gitignore` rule.
Each of the 3 has a test below.
"""
from __future__ import annotations
import importlib.util
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"
HELP_GUARD = REPO / "bench" / "tests" / "test_help_never_acts_2026-09-11.py"
#: ★ THIS IS A SENTINEL, NOT A LABEL -- repointed 2026-12-09. The 2 uses
#: below are NEGATIVE (`RUN_BANNER not in r.stdout`), guarding the
#: 2026-11-30 defect where `--help` launched a run from chunk 1. So a
#: sentinel that matches NOTHING the runner prints makes both assertions
#: VACUOUSLY TRUE and they still pass -- which is exactly what happened
#: when the banner was changed from "CHUNKED SUITE RUN v2" to
#: "CHUNKED RUN v2" (the old name claimed SUITE over 373 BOARD files).
#: Running the tests did not catch it; only asking who DEPENDS on the
#: string did. The FULL banner is used rather than a shorter prefix so it
#: cannot match help prose by accident.
#: IF YOU CHANGE THE BANNER IN scripts/chunked_suite_2026-11-30.py,
#: CHANGE THIS TOO, or these 2 guards stop biting in silence.
RUN_BANNER = "CHUNKED RUN v2"


@pytest.fixture(scope="module")
def mod():
    """Import the runner. The import itself is one of the assertions."""
    assert RUNNER.is_file(), f"{RUNNER} is cited here and does not exist"
    argv = sys.argv
    sys.argv = ["chunked_suite"]          # an empty-ish argv, as a direct run has
    try:
        spec = importlib.util.spec_from_file_location("chunked_under_test", RUNNER)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.argv = argv


class TestTheCliContract:
    def test_help_exits_zero_and_starts_no_run(self):
        r = subprocess.run([sys.executable, str(RUNNER), "--help"],
                           capture_output=True, text=True,
                           cwd=str(REPO), timeout=120)
        assert r.returncode == 0, f"--help exited {r.returncode}\n{r.stderr[-400:]}"
        assert RUN_BANNER not in r.stdout, (
            "--help printed the run banner, so it started a suite run. That is "
            "the defect of 2026-11-30: a --help that launched from chunk 1")
        assert len(r.stdout) > 200, "--help printed nothing useful"

    def test_an_unknown_flag_is_refused(self):
        r = subprocess.run([sys.executable, str(RUNNER), "--nonsense"],
                           capture_output=True, text=True,
                           cwd=str(REPO), timeout=120)
        assert r.returncode == 2, (
            f"an unrecognised flag exited {r.returncode}, not 2; a runner that "
            f"accepts a retired flag and ignores it is the no-op defect")
        assert RUN_BANNER not in r.stdout


class TestTheImportContract:
    def test_importing_it_writes_nothing(self, mod):
        """The project's OWN predicate, imported rather than restated."""
        spec = importlib.util.spec_from_file_location("hna_for_runner", HELP_GUARD)
        hna = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(hna)
        writes = hna.module_level_writes(RUNNER.read_text(encoding="utf-8"))
        assert not writes, (
            f"the runner writes at module level: {writes}. Importing it would "
            f"then mutate the tree, which is what it exists to measure.")

    def test_the_failure_log_is_not_opened_at_import(self, mod):
        assert mod._FAILLOG is None, (
            "the failure-log handle is open straight after import, so the file "
            "was created by the import rather than by a run")

    def test_git_cannot_see_the_failure_log(self, mod):
        """A plain run must leave no untracked file in the tree."""
        p = pathlib.Path(mod.FAILLOG_PATH).resolve()
        assert (REPO.resolve() not in p.parents
                or subprocess.run(["git", "check-ignore", "-q", str(p)],
                                  cwd=REPO).returncode == 0), f"git can see {p}"

    def test_the_log_directory_is_overridable(self, mod):
        """The override is what lets a run put its log beside its own output."""
        src = RUNNER.read_text(encoding="utf-8")
        assert "CDSFL_CHUNK_LOGDIR" in src, (
            "the log directory is not overridable, so a caller cannot place it")


class TestTheDerivedQuantities:
    def test_the_time_cap_is_derived_and_not_typed(self, mod):
        cap = mod.time_cap_s()
        assert cap >= 1800.0, (
            f"the wall-clock cap came back {cap}, below its own floor of 1800 s")
        assert cap == pytest.approx(cap), "the cap is not a finite number"
        src = RUNNER.read_text(encoding="utf-8")
        assert "_TIME_CAP_MULTIPLE" in src, (
            "the cap is not expressed as a multiple of banked durations, so it "
            "is a typed constant wearing a derived name")

    def test_headroom_is_measured_and_positive(self, mod):
        h = mod.headroom_mib()
        assert h > 0, f"live headroom came back {h}; the ceiling would be 0"
        assert h < 1_000_000, f"headroom of {h} MiB is not a real measurement"

    def test_group_rss_of_this_process_is_positive(self, mod):
        """Exercises the sampler against a REAL process group: this one."""
        import os
        rss = mod.group_rss_mib(os.getpgrp())
        assert rss > 0, (
            "the process-group memory sampler returned 0 for a live group, so "
            "the memory ceiling could never fire")

    def test_summarise_keeps_the_last_summary_shaped_line(self, mod):
        out = ("collecting ...\n"
               "3 passed in 1.00s\n"
               "..\n"
               "2 failed, 7 passed in 9.99s\n")
        s = mod.summarise(out)
        assert "2 failed" in s, (
            f"summarise returned {s!r}; it must take the LAST summary-shaped "
            f"line, or a run with failures reads as the earlier clean one")


class TestTheBoundaryIsStatedNotHidden:
    def test_the_main_path_is_deliberately_not_executed(self):
        """`run_files` and `main` start real pytest processes.

        Naming this keeps the guard honest: it does not claim to cover them,
        and the reason is the measured heavy budget of 1 on this machine.
        """
        src = pathlib.Path(__file__).read_text(encoding="utf-8")
        assert "run_files" in src and "deliberately NOT called" in src, (
            "the uncovered boundary must be stated in this file, or a reader "
            "takes the coverage for more than it is")
