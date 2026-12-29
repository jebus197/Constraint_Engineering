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

import json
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

#: Reports as the Claude program does, line by line: it prints the file `says_1` beside it when it is asked for the
#: 1st time, `says_2` the 2nd time, and ends with the number in `code_1`, `code_2` (0 without one). It keeps what it was
#: asked and which names of the run's record of calls it could see.
REPORTS = """#!/bin/sh
here="$(dirname "$0")"
n=$(($(ls "$here" | grep -c '^question_') + 1))
cat > "$here/question_$n"
env | grep CDSFL_CALL >> "$here/seen"
echo "$ANTHROPIC_DEFAULT_OPUS_MODEL" > "$here/opus_is"
cat "$here/says_$n"
exit "$(cat "$here/code_$n" 2>/dev/null || echo 0)"
"""
STOPPED = "API Error: this model's safeguards flagged this message (https://www.anthropic.com/legal/aup)."
REMARK = "I will first calculate the 3 sums of section 2, and only then write my findings down."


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

    @pytest.mark.parametrize("said, code, why", [
        ("the connection broke", 1, "part 2 of 3 could not be handed over"), (STOPPED, 1, "content_filter"),
        (STOPPED, 0, "content_filter")])
    def test_a_part_that_did_not_arrive_ends_the_question(self, seat, monkeypatch, said, code, why):
        """The rest was asked all the same, and a review of half the text was filed as a review of the text."""
        import decomposed_dispatch as parts
        monkeypatch.setattr(parts, "CLAUDE_CLI", str(seat.program))
        seat.program.write_text(REPORTS, encoding="utf-8")
        for n, (words, end) in enumerate((("WAITING", 0), (said, code), ("a review", 0)), 1):
            seat.program.with_name(f"says_{n}").write_text(words)
            seat.program.with_name(f"code_{n}").write_text(str(end))
        seat.own.set_panel_cwd(str(seat.folder))
        with pytest.raises(Exception, match=why):
            parts.decomposed_dispatch(
                api="claude_cli", model_id="opus", system_prompt="SYS", cdsfl_directives="SYS",
                chunks=[parts.DecomposedChunk(content=c, label=c) for c in "ab"],
                final_instruction="review", max_tokens=1000, timeout=60, enable_tools=True)
        assert len(list(seat.program.parent.glob("question_*"))) == 2

    @pytest.fixture
    def reports(self, seat, monkeypatch, tmp_path):
        """`reports((text, exit code), …)`: what the program prints and ends with, 1 pair for each time it is asked:
        a remark, a command, and the closing line, which holds the answer (none for None). As JavaScript writes it."""
        there, calls = seat.program.parent, tmp_path / "calls"
        seat.program.write_text(REPORTS, encoding="utf-8")
        monkeypatch.setenv("CDSFL_CALLS", str(calls))

        def say(*pairs):
            for n, (text, code) in enumerate(pairs, 1):
                command = {"type": "tool_use", "name": "Bash", "input": {"command": "python3 -c 'print(6 * 7)'"}}
                closing = [{"type": "result", "result": text}] if text is not None else []
                (there / f"says_{n}").write_text("\n".join(json.dumps(line, ensure_ascii=False) for line in (
                    {"type": "system", "subtype": "init", "model": "asked for"},
                    {"type": "assistant", "message": {"model": "made-up-5-6", "content": [
                        {"type": "text", "text": REMARK}, command]}},
                    {"type": "assistant", "message": {"model": "<synthetic>", "content": "a notice"}}, *closing)))
                (there / f"code_{n}").write_text(str(code))
        say.lines = lambda: [json.loads(line) for line in (calls / "calls.jsonl").read_text().splitlines()]
        say.text = lambda name: (calls / "texts" / name).read_text(encoding="utf-8")
        say.asked = lambda: [p.read_text(encoding="utf-8") for p in
                             (there / f"question_{n}" for n in range(1, 9)) if p.is_file()]
        say.seen, say.calls = there / "seen", calls
        return say

    def test_a_run_keeps_what_was_asked_done_and_said(self, seat, reports):
        """A run kept the reviews and nothing else: no question, no command, no answer that it had refused."""
        reports(("the whole review", 0))
        assert seat.ask()[0] == "the whole review"
        asked, stream, said, answered = reports.lines()
        assert [asked["what"], said["what"], answered["what"]] == ["asked", "said", "answered"]
        assert REMARK in reports.text(stream["said"]) and "print(6 * 7)" in reports.text(stream["said"])
        assert (asked["by"], asked["route"], asked["call"]) == ("CC2", "claude_cli", said["call"])
        # The settings say `opus`. The program takes that for the newest Opus that it knew when it was built: 5.5, when
        # 5.6 was out (2026-12-29). So the harness names the one it means, and the record the one that answered.
        assert (asked["model"], stream["answered_by"]) == ("opus", "made-up-5-6")
        assert (reports.seen.parent / "opus_is").read_text() == "claude-opus-5-6\n"
        from bench.cost_ledger import meter
        assert "; answered by made-up-5-6" in meter(reports.calls)
        with (reports.calls / "calls.jsonl").open("a", encoding="utf-8") as record:     # a 2nd answer, with a helper's words
            record.write(json.dumps({**stream, "answered_by": "made-up-5-6, made-up-helper"}) + "\n")
        assert meter(reports.calls).splitlines()[0].endswith("; answered by made-up-5-6, made-up-helper"), "each of them once"
        assert [reports.text(n) for n in (asked["question"], asked["instructions"], said["text"])] == [
            "q", "SYS", "the whole review"]
        commands = json.loads((reports.calls / f"commands_{asked['call']}.json").read_text())
        assert [c["name"] for c in commands["calls"]] == ["Bash"]
        assert not reports.seen.read_text(), "the reviewer was told where the run keeps its record"

    def test_an_answer_refused_as_hollow_is_kept_too(self, seat, reports):
        reports(("I will report when the checks have finished.", 0))
        with pytest.raises(Exception, match="no verdict marker"):
            seat.ask(require_substance=True)
        lines = reports.lines()
        assert [line["what"] for line in lines] == ["asked", "stream", "said", "failed"]
        assert reports.text(lines[2]["text"]) == "I will report when the checks have finished."
        assert "no verdict marker" in lines[3]["error"]

    def test_only_the_closing_line_holds_the_answer(self, seat, reports):
        """A remark on the way was taken for the review: where the answer held a character that Python takes for the end
        of a line and JSON does not, and where the program ended without a closing line."""
        whole = "the whole\u2028review\u2029and\x85its end"
        reports((whole, 0), (None, 0))
        assert seat.ask()[0] == whole
        with pytest.raises(seat.own.CircuitBreakerTripped) as nothing:
            seat.ask()
        assert nothing.value.condition == "empty_response"

    def test_a_review_that_quotes_a_filter_is_not_stopped_by_one(self, seat, reports):
        """An honest review of these very lines was thrown away and asked for again; and behind such a review a used-up
        subscription was taken for a filter, so that nobody asked over the 2nd route."""
        review = f"F001: content_filter and\n{STOPPED}\n\nare taken for a notice wherever they stand."
        reports((review, 0), ("F001: content_filter is taken for a notice.\nYou have reached your usage limit.", 1))
        assert seat.ask()[0] == review
        with pytest.raises(RuntimeError, match="usage limit"):
            seat.ask()
        assert reports.asked() == ["q", "q"]

    def test_a_request_within_its_own_time_is_not_cut_off_from_outside(self, seat, reports):
        """The limit from outside counts from the question. A question of 3 requests, each within its time, was ended
        in the middle of a paid answer. The control stands below: without a sign of work it ends at the limit."""
        reports(("the whole review", 0))
        seat.program.write_text(REPORTS.replace('cat "$here/says', 'sleep 5\ncat "$here/says'), encoding="utf-8")
        assert seat.ask(wall_clock_limit=5)[0] == "the whole review"

    def test_without_the_name_of_a_folder_nothing_is_written(self, seat, reports, monkeypatch):
        """The control: the free panel and every other caller."""
        monkeypatch.delenv("CDSFL_CALLS")
        monkeypatch.chdir(reports.calls.parent)         # where a folder of its own choosing would lie
        reports(("the whole review", 0))
        seat.program.write_text("#!/bin/sh\ncat > /dev/null\necho the whole review\n", encoding="utf-8")
        assert seat.ask()[0] == "the whole review" and not reports.calls.exists()

    def test_the_words_of_a_program_that_gives_up_are_reported(self, seat, reports):
        """It prints them where its answer would stand. 14 times in the archive a used-up subscription was written
        down as "claude CLI returned 1: " with nothing behind it."""
        reports(("You have reached your usage limit until 3am.", 1))
        with pytest.raises(RuntimeError, match="claude CLI returned 1: You have reached your usage limit until 3am"):
            seat.ask()

    @pytest.mark.parametrize("code", [0, 1])
    def test_a_question_the_filter_stops_is_explained_once(self, seat, reports, code):
        """The founder, 2026-12-25 and 2026-12-28: explain that the names of our parts are analogies. Once, openly."""
        reports((STOPPED, code), ("the whole review", 0))
        assert seat.ask()[0] == "the whole review"
        assert reports.asked() == ["q", seat.own.WHAT_CDSFL_IS + "q"]
        # What it did before it was stopped is kept too, beside what it did the 2nd time.
        assert ["print(6 * 7)" in reports.text(line["said"]) for line in reports.lines() if line["what"] == "stream"] == [
            True, True]

    def test_stopped_twice_it_is_a_failed_call(self, seat, reports):
        reports((STOPPED, 1), (STOPPED, 1), ("never asked for", 0))
        with pytest.raises(seat.own.CircuitBreakerTripped) as stopped:
            seat.ask()
        assert stopped.value.condition == "content_filter" and len(reports.asked()) == 2

    def test_the_questions_beside_the_review_are_explained_once_too(self, seat, reports, monkeypatch):
        import bench.immune_agents as parts
        reports((STOPPED, 1), ("confirmed", 0))
        named = seat.program.with_name("stand_in")       # this process may start nothing called `claude`
        shutil.copy(seat.program, named)
        monkeypatch.setattr(parts, "_get_claude_cli", lambda: str(named))
        assert "confirmed" in parts._ask_claude("is it right?", 30).stdout
        assert reports.asked() == ["is it right?", seat.own.WHAT_CDSFL_IS + "is it right?"]
        assert [(line["what"], line["ended"]) for line in reports.lines()] == [("cell", 1), ("cell", 0)]
        named.write_text("#!/bin/sh\nexec sleep 30\n", encoding="utf-8")
        with pytest.raises(subprocess.TimeoutExpired):
            parts._ask_claude("is it right?", 1)
        assert "TimeoutExpired" in reports.lines()[-1]["error"], "a question past its time left no line"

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
