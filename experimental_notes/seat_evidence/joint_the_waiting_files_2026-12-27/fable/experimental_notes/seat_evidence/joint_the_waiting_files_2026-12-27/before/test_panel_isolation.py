# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0d7fecce1382b94b6b889de38f8cfd06042cf0ba89e7070012a1c8cfaa6e78bf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The panel's shell-bearing routes must be confinable to a directory.

Exp 48, 2026-07-29: a routed model wrote a falsifier that opened the exam
answer key and printed the whole planted set. The key had been moved out of the
repository that morning; the config note recording where it moved to was
committed INSIDE the repository 76 minutes before the run started. The panel is
dispatched with Bash/Read/Grep/Glob and inherited the runner's cwd — this repo —
so the note was one grep away, and superseded keys were one `git show` away.

Two controls are pinned here:
  * claude_cli and codex_exec dispatches honour the configured panel cwd;
  * a missing directory RAISES instead of falling back to the repo. Failing open
    would silently reinstate the exposure, which is exactly how it went unnoticed
    the first time.
"""
from __future__ import annotations

import os
import shutil
import signal
import struct
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest

_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _root not in sys.path:
    sys.path.insert(0, _root)

import bench.experiment_11_orchestrator as orch  # noqa: E402


@pytest.fixture(autouse=True)
def _restore_panel_cwd():
    before = orch.get_panel_cwd()
    yield
    orch.set_panel_cwd(before)


class TestPanelCwd:
    def test_default_is_inherited(self):
        orch.set_panel_cwd(None)
        assert orch.get_panel_cwd() is None

    def test_missing_directory_raises_rather_than_failing_open(self):
        with pytest.raises(NotADirectoryError):
            orch.set_panel_cwd("/nonexistent/staged/targets")
        assert orch.get_panel_cwd() is None

    def test_file_path_is_refused(self, tmp_path):
        f = tmp_path / "exp50_physics.md"
        f.write_text("x", encoding="utf-8")
        with pytest.raises(NotADirectoryError):
            orch.set_panel_cwd(str(f))

    def test_resolves_and_expands(self, tmp_path):
        orch.set_panel_cwd(str(tmp_path))
        assert orch.get_panel_cwd() == str(tmp_path.resolve())

    @pytest.mark.parametrize(
        "fn,kwargs",
        [
            ("call_claude_cli", dict(model_id="opus", system_prompt=None,
                                     user_prompt="p", max_retries=1)),
            ("call_codex", dict(user_prompt="p", cdsfl_directives="d", max_retries=1)),
        ],
    )
    def test_dispatch_passes_cwd_to_subprocess(self, monkeypatch, tmp_path, fn, kwargs):
        """Both shell-bearing routes must hand the cwd to subprocess.run."""
        target = getattr(orch, fn, None)
        if target is None:
            pytest.skip(f"{fn} not present in this orchestrator revision")
        orch.set_panel_cwd(str(tmp_path))
        seen = {}

        def fake_run(cmd, **kw):
            seen.update(kw)
            return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

        monkeypatch.setattr(orch.subprocess, "run", fake_run)
        monkeypatch.setattr(orch, "CLAUDE_CLI", "/bin/true", raising=False)
        try:
            target(**kwargs)
        except Exception:  # route-specific post-processing is not under test
            pass
        assert seen.get("cwd") == str(tmp_path.resolve()), (
            f"{fn} did not confine the panel: cwd={seen.get('cwd')!r}"
        )


#: Answers instead of the Claude program and calls no model: 1 line on where it stands, whether
#: the kernel fences it (a 2nd fence cannot be put up inside a 1st) and the switches it was given;
#: or as many characters as the file `size` beside it asks for.
STAND_IN = """#!/bin/sh
cat > /dev/null
here="$(dirname "$0")"
if [ -s "$here/size" ]; then
  /usr/bin/awk -v n="$(cat "$here/size")" 'BEGIN{for(i=0;i<n;i++) printf "x"}'; exit 0
fi
fence=fenced
/usr/bin/sandbox-exec -p "(version 1)(allow default)" /usr/bin/true 2>/dev/null && fence=OPEN
printf '%s|%s|' "$fence" "$(pwd)" >> "$here/calls"
for a in "$@"; do printf '<%s>' "$a" >> "$here/calls"; done
echo >> "$here/calls"
echo "WAITING $fence|$(pwd)"
"""
FENCE = "fenced"


@pytest.mark.skipif(shutil.which("sandbox-exec") is None, reason="without sandbox-exec the stand-in is started "
                    "by its bare name, which the tests' own guard against real calls refuses")
class TestWhereThePaidClaudeSeatReallyWorks:
    """A PAID RUN ASKS FROM A PROCESS OF ITS OWN, and that process started without the folder:
    found 2026-12-27, by asking a stand-in for the program where it stood. The seat worked in the
    live repository, not fenced, while the report named the staged folder. The tests above
    passed throughout, because they call the route in the process that had set the folder."""

    @pytest.fixture
    def seat(self, monkeypatch, tmp_path):
        program = tmp_path / "bin" / "claude"
        program.parent.mkdir()
        program.write_text(STAND_IN, encoding="utf-8")
        program.chmod(0o755)
        monkeypatch.setenv("PATH", f"{program.parent}{os.pathsep}{os.environ['PATH']}")
        monkeypatch.syspath_prepend(os.path.join(_root, "bench"))
        import experiment_11_orchestrator as own           # the copy of it that the runner uses
        import runner_core as core
        folder = tmp_path / "staged"
        folder.mkdir()
        before = own.get_panel_cwd()
        yield SimpleNamespace(core=core, own=own, folder=folder.resolve(), program=program,
                              ask=lambda **kw: core.dispatch_to_model(core.ModelConfig(
                                  label="CC2", model_id="opus", api="claude_cli", role="participant",
                                  system_prompt_path="", timeout=60, max_retries=1), "q", "SYS", **kw))
        own.set_panel_cwd(before)

    @pytest.mark.parametrize("thread", ["main", "of its own"])
    def test_it_works_in_the_folder_of_the_run_and_is_fenced(self, seat, thread):
        def ask():
            seat.own.set_panel_cwd(str(seat.folder))
            return seat.ask()[0]
        if thread == "main":
            said = ask()
        else:
            with ThreadPoolExecutor(1) as pool:
                said = pool.submit(ask).result()
        assert said == f"WAITING {FENCE}|{seat.folder}"

    def test_so_does_every_turn_of_a_question_handed_over_in_parts(self, seat, monkeypatch):
        """The way out after a failed call, and the first way of a cell of experiment 52. It had
        neither the folder nor the fence, and read the operator's private instructions."""
        import decomposed_dispatch as parts
        monkeypatch.setattr(parts, "CLAUDE_CLI", str(seat.program))
        seat.own.set_panel_cwd(str(seat.folder))
        parts.decomposed_dispatch(
            api="claude_cli", model_id="opus", system_prompt="SYS", cdsfl_directives="SYS",
            chunks=[parts.DecomposedChunk(content=c, label=c) for c in "ab"],
            final_instruction="review", max_tokens=1000, timeout=60, enable_tools=True)
        turns = [line.split("|") for line in (seat.program.parent / "calls").read_text().splitlines()]
        assert [t[:2] for t in turns] == [[FENCE, str(seat.folder)]] * 3
        assert ["<--setting-sources><>" in t[2] for t in turns] == [True] * 3
        first, second, last = (t[2] for t in turns)
        assert "<--system-prompt><SYS>" in first and "<--resume>" in second and "<Bash>" in last

    def test_a_folder_that_is_gone_is_a_failed_call(self, seat):
        """Never a call from the live repository instead."""
        seat.own.set_panel_cwd(str(seat.folder))
        seat.folder.rmdir()
        with pytest.raises(NotADirectoryError):
            seat.ask()
        assert not (seat.program.parent / "calls").exists()

    def test_with_no_folder_set_it_works_where_the_run_does(self, seat):
        """The control: a code experiment names no folder, and nothing changes for it."""
        seat.own.set_panel_cwd(None)
        assert seat.ask()[0].endswith("|" + os.getcwd())

    def test_a_long_answer_comes_back_whole_and_at_once(self, seat):
        """A pipe holds 65,536 bytes: 1 more, and the answer was lost after the whole limit."""
        (seat.program.parent / "size").write_text("300000")
        text, took = seat.ask(wall_clock_limit=20)
        assert (len(text), took < 15) == (300000, True), (len(text), took)

    def test_a_process_that_dies_without_an_answer_is_reported_at_once(self, seat):
        class Deadly(str):
            def __reduce__(self):                 # what the new process unpacks ends it
                return os._exit, (3,)
        took = time.monotonic()
        with pytest.raises(RuntimeError, match=r"exited without result \(exit code 3\)"):
            seat.core.dispatch_to_model(seat.core.ModelConfig(
                label="CC2", model_id="opus", api="claude_cli", role="participant",
                system_prompt_path="", timeout=60, max_retries=1), Deadly("q"), "SYS")
        assert time.monotonic() - took < 45

    def test_an_answer_that_never_comes_is_ended_at_the_limit(self, seat):
        seat.program.write_text("#!/bin/sh\nexec sleep 600\n", encoding="utf-8")
        with pytest.raises(TimeoutError, match="exceeded wall-clock limit"):
            seat.ask(wall_clock_limit=4)


def test_a_process_killed_while_it_writes_its_answer_is_a_failed_call(monkeypatch):
    """It left the run reading for ever: 15 s into a limit of 6 s, and no end in sight.
    Forked, so that the stand-in for the work reaches the new process."""
    import multiprocessing
    monkeypatch.syspath_prepend(os.path.join(_root, "bench"))
    import runner_core as core
    fork = multiprocessing.get_context("fork")
    monkeypatch.setattr(multiprocessing, "Process", fork.Process)
    monkeypatch.setattr(multiprocessing, "Queue", fork.Queue)

    def killed_while_writing(model, question, directives, queue, *rest):
        os.write(queue._writer.fileno(), struct.pack("!i", 10_000_000) + b"x" * 1000)
        os.kill(os.getpid(), signal.SIGKILL)

    def ask():
        try:
            core.dispatch_to_model(core.ModelConfig(
                label="CC2", model_id="opus", api="claude_cli", role="participant",
                system_prompt_path="", timeout=60, max_retries=1), "q", "SYS", wall_clock_limit=6)
        except Exception as ended:
            said.append(ended)
    monkeypatch.setattr(core, "_dispatch_worker", killed_while_writing)
    said = []
    asking = threading.Thread(target=ask, daemon=True)
    asking.start()
    asking.join(20)
    assert not asking.is_alive(), "still reading 20 s into a limit of 6 s"
    assert "exited without result (exit code -9)" in str(said), said


class TestExamConfigsAreConfined:
    """Every exam config must confine the panel; code configs must not."""

    def test_exam_configs_set_panel_cwd_outside_the_repo(self):
        import glob
        import json
        from pathlib import Path

        repo = Path(_root)
        missing = []
        for pattern in ("bench/exp4[89]_configs/*exam*.json",
                        "bench/exp5[0-3]_configs/*.json"):
            for path in glob.glob(str(repo / pattern)):
                cfg = json.loads(Path(path).read_text(encoding="utf-8"))
                cwd = cfg.get("panel_cwd", "")
                if not cwd:
                    missing.append(f"{Path(path).name}: panel_cwd unset")
                    continue
                resolved = Path(cwd).expanduser().resolve()
                if repo.resolve() in resolved.parents or resolved == repo.resolve():
                    missing.append(f"{Path(path).name}: panel_cwd inside the repo ({cwd})")
        assert not missing, "EXAM PANEL NOT CONFINED:\n  " + "\n  ".join(missing)

    def test_confinement_survives_a_resume(self):
        """A resumed run that loses confinement silently reinstates the exposure.

        Config keys being dropped on one path but not another is the failure class
        that has now bitten this project five times, and a resume is a third path
        through the same seam.
        """
        import glob
        import json
        from pathlib import Path

        from bench.launcher_core import build_runner_config_from_dict

        checked = 0
        for pattern in ("bench/exp4[89]_configs/*exam*.json", "bench/exp5[0-3]_configs/*.json"):
            for path in glob.glob(str(Path(_root) / pattern)):
                cfg = json.loads(Path(path).read_text(encoding="utf-8"))
                want = cfg.get("panel_cwd", "")
                for resume in (False, True):
                    got = build_runner_config_from_dict(
                        dict(cfg), SimpleNamespace(resume=resume)).panel_cwd
                    assert got == want, (
                        f"{Path(path).name}: panel_cwd lost with resume={resume} "
                        f"({got!r} != {want!r})")
                checked += 1
        assert checked, "no exam configs found to check"
