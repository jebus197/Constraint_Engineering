# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_partial_exit_code_2026-12-07_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a7f6cbc54907140fd8d4af90a9c1d70babf1609bd46a54f0f3388db144008e95
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A COMPLETE stitched run that holds a KNOWN-RED chunk must not exit 0.

Seat `fable`, joint round `batch_the_partial_exit_code_2026-12-07_joint`.

THE DEFECT. `run_exit_code` was repaired on 2026-12-07 so that `partial`
reaches the exit code. `red` was still THIS LEG's count, while the COMPLETE
declaration and the aggregate tail are built from `stitched_counts`, which
spans every leg at one source digest. Executed against the stamped runner
(sha256 b972bdf4a14a4c09): leg 1 pauses at red chunk 2 of 3 and exits 1; leg 2
on the UNCHANGED tree with `CDSFL_CHUNK_START=3` runs the green chunk 3, prints
`CDSFL_PARTIAL_RUN=0` and `1 failed, 2 passed`, and exits 0. `hooks/pre-commit`
honours an explicit `CDSFL_CHUNK_START` and keys the commit on that code.

THE BEHAVIOURAL TEST RUNS THE REAL `main()` over 2 legs in a scratch git
repository. Only 3 names are redirected and each is said: `REPO` (the runner
hard-codes the live tree), `OUT_OF_TREE_INPUTS` (so a concurrent memory write
cannot move the digest mid-test) and `group_rss_mib` (a sandbox may forbid
`ps`; it is the RSS sampler only and takes no part in the verdict).
"""
from __future__ import annotations

import ast
import importlib.util
import pathlib
import shutil
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"


def _load(name: str):
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        import suite_record  # noqa: F401,PLC0415  -- THIS tree's, not the live one
        spec = importlib.util.spec_from_file_location(name, RUNNER)
        mod = importlib.util.module_from_spec(spec)
        saved = sys.argv[:]
        sys.argv = [name]
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.argv = saved
    finally:
        sys.path.remove(str(REPO / "scripts"))
    return mod


class TestRedForExitIsPure:
    @pytest.fixture(scope="class")
    def runner(self):
        return _load("runner_red_for_exit")

    @pytest.mark.parametrize("leg,stitched,want", [
        (0, {"passed": 2, "failed": 1}, 1),      # the defect: banked red
        (0, {"passed": 2, "error": 3}, 3),
        (0, {"passed": 2, "errors": 2, "failed": 1}, 3),
        (0, {"passed": 9, "skipped": 4}, 0),     # green stays green
        (0, {}, 0),
        (0, None, 0),
        (5, {"passed": 1}, 5),                   # never LOWERS this leg's red
        (2, {"failed": 7}, 7),
    ])
    def test_table(self, runner, leg, stitched, want):
        assert runner.red_for_exit(leg, stitched) == want

    def test_it_never_lowers_the_legs_own_count(self, runner):
        """So no run that exited non-zero before can exit 0 because of it."""
        for leg in range(0, 4):
            for f in range(0, 4):
                for e in range(0, 4):
                    got = runner.red_for_exit(leg, {"failed": f, "error": e,
                                                    "passed": 10})
                    assert got >= leg and got >= f + e

    def test_a_green_word_is_not_counted_red(self, runner):
        assert runner.red_for_exit(
            0, {"passed": 5, "skipped": 5, "xfailed": 5, "xpassed": 5,
                "deselected": 5}) == 0


class TestMainRoutesTheStitchedRedToTheExitCode:
    def test_main_reassigns_red_through_red_for_exit(self):
        """STRUCTURAL, and its limit is stated: it sees the wiring, not the
        behaviour. The 2-leg test below is the behavioural half."""
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        main = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        hits = [a for a in ast.walk(main)
                if isinstance(a, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "red"
                        for t in a.targets)
                and isinstance(a.value, ast.Call)
                and getattr(a.value.func, "id", "") == "red_for_exit"]
        assert hits, ("main() never assigns `red = red_for_exit(...)`, so a "
                      "red banked by an earlier leg cannot reach the exit code")


@pytest.mark.skipif(not shutil.which("git") or not shutil.which("vm_stat")
                    or not pathlib.Path("/usr/bin/time").exists(),
                    reason="needs git, vm_stat and /usr/bin/time")
class TestTwoLegsEXECUTED:
    def _leg(self, monkeypatch, scratch, logs, listfile, **env):
        for k, v in {"CDSFL_CHUNK_LOGDIR": str(logs), "CDSFL_CHUNK": "1",
                     "CDSFL_CHUNK_STOP_ON_FAIL": "1", "CDSFL_HEALTHY_MAX": "1",
                     "CDSFL_CHUNK_FILES": str(listfile), **env}.items():
            monkeypatch.setenv(k, v)
        for k in ("CDSFL_CHUNK_ONLY", "CDSFL_CHUNK_LIMIT", "CDSFL_SWEEP_OK"):
            if k not in env:
                monkeypatch.delenv(k, raising=False)
        mod = _load("runner_two_legs")
        sr = sys.modules[mod.append_coverage.__module__]
        monkeypatch.setattr(sr, "REPO", scratch)
        monkeypatch.setattr(sr, "OUT_OF_TREE_INPUTS", ())
        monkeypatch.setattr(mod, "REPO", scratch)
        monkeypatch.setattr(mod, "group_rss_mib", lambda pgid: 0.0)
        rc = mod.main()
        return rc, (logs / "suite_chunked_v2.log").read_text(encoding="utf-8")

    @pytest.fixture()
    def scratch(self, tmp_path):
        repo = tmp_path / "repo"
        (repo / "t").mkdir(parents=True)
        (repo / "t" / "test_a.py").write_text("def test_a():\n    assert True\n")
        (repo / "t" / "test_b.py").write_text("def test_b():\n    assert False\n")
        (repo / "t" / "test_c.py").write_text("def test_c():\n    assert True\n")
        for cmd in (["git", "init", "-q", "."], ["git", "add", "-A"],
                    ["git", "-c", "user.name=x", "-c", "user.email=x@x",
                     "commit", "-qm", "init"]):
            subprocess.run(cmd, cwd=repo, check=True, capture_output=True)
        lst = tmp_path / "list.txt"
        lst.write_text("t/test_a.py\nt/test_b.py\nt/test_c.py\n")
        logs = tmp_path / "logs"
        logs.mkdir()
        return repo, logs, lst

    def test_a_green_leg_completing_over_a_banked_red_exits_nonzero(
            self, monkeypatch, scratch):
        repo, logs, lst = scratch
        rc1, _ = self._leg(monkeypatch, repo, logs, lst, CDSFL_CHUNK_START="1")
        assert rc1 == 1, "leg 1 pauses at the red chunk 2 and must exit 1"
        rc2, log2 = self._leg(monkeypatch, repo, logs, lst,
                              CDSFL_CHUNK_START="3")
        #: the premise, asserted so this cannot pass vacuously: leg 2 really
        #: was declared COMPLETE and really did carry the banked red.
        assert "CDSFL_PARTIAL_RUN=0" in log2, log2[-600:]
        assert "1 failed, 2 passed" in log2, log2[-600:]
        assert rc2 != 0, (
            "FALSIFIED: a run declared COMPLETE whose own aggregate reads "
            "`1 failed, 2 passed` exited 0, so hooks/pre-commit would let the "
            "commit through on a known-red chunk")

    def test_a_same_digest_stitch_that_is_all_green_still_exits_zero(
            self, monkeypatch, scratch):
        """The repair must not over-refuse: the green stitch his order of
        2026-12-06 asks for still lands."""
        repo, logs, lst = scratch
        (repo / "t" / "test_b.py").write_text("def test_b():\n    assert True\n")
        subprocess.run(["git", "commit", "-qam", "green", "--author",
                        "x <x@x>"], cwd=repo, capture_output=True,
                       env={"GIT_COMMITTER_NAME": "x",
                            "GIT_COMMITTER_EMAIL": "x@x", "PATH": "/usr/bin:/bin"})
        rc1, log1 = self._leg(monkeypatch, repo, logs, lst,
                              CDSFL_CHUNK_ONLY="1 2")
        assert rc1 == 1 and "CDSFL_PARTIAL_RUN=1" in log1
        rc2, log2 = self._leg(monkeypatch, repo, logs, lst,
                              CDSFL_CHUNK_START="3")
        assert "CDSFL_PARTIAL_RUN=0" in log2, log2[-600:]
        assert rc2 == 0, log2[-600:]
