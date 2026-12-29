"""Regression: the OpenAI tool loop must never crap out a round to a runaway
tool loop. On max_iters exhaustion (the model keeps requesting tools, e.g. stuck
retrying a bad import) the loop forces ONE final tools-LESS call so the model
returns its synthesis rather than empty text. Found 2026-06-03 while wiring the
execute_python tool into the decomposed synthesis turn; the founder's standing
rule is "don't let models crap out".
"""
from __future__ import annotations

import pytest

from bench.experiment_11_orchestrator import _run_openai_tool_loop, _strip_dsml_markup


class _Fn:
    name = "execute_python"
    arguments = '{"code": "print(1)"}'


class _TC:
    id = "tc1"
    function = _Fn()

    def model_dump(self):
        return {"id": self.id, "type": "function",
                "function": {"name": self.function.name,
                             "arguments": self.function.arguments}}


class _Msg:
    def __init__(self, content, tool_calls):
        self.content = content
        self.tool_calls = tool_calls


class _Choice:
    def __init__(self, msg):
        self.message = msg


class _Resp:
    def __init__(self, msg):
        self.choices = [_Choice(msg)]


def test_exhaustion_forces_final_tools_less_answer():
    """Model requests tools on every turn -> after max_iters the loop makes one
    tools-LESS call and returns its synthesis (non-empty), never an empty round."""
    calls = {"with_tools": 0, "without_tools": 0}

    class _Completions:
        def create(self, **kwargs):
            if "tools" in kwargs:            # a loop turn: keep requesting tools
                calls["with_tools"] += 1
                return _Resp(_Msg("", [_TC()]))
            calls["without_tools"] += 1      # the forced final turn: no tools kwarg
            return _Resp(_Msg("SYNTHESIS after exhaustion", None))

    class _Client:
        class chat:
            completions = _Completions()

    out = _run_openai_tool_loop(
        _Client(), "m", [{"role": "user", "content": "go"}],
        tools=[{"type": "function", "function": {"name": "execute_python"}}],
        tool_executor=lambda name, args: "tool output",
        max_iters=3,
    )
    assert calls["with_tools"] == 3                 # looped the full budget
    assert calls["without_tools"] == 1              # exactly one forced final call
    assert out == "SYNTHESIS after exhaustion"      # non-empty -> no crap-out


def test_normal_final_answer_makes_no_forced_call():
    """When the model answers within budget, the loop breaks and makes no extra
    forced call (the exhaustion path must not run on the happy path)."""
    calls = {"n": 0}

    class _Completions:
        def create(self, **kwargs):
            calls["n"] += 1
            return _Resp(_Msg("done", None))        # final answer immediately

    class _Client:
        class chat:
            completions = _Completions()

    out = _run_openai_tool_loop(
        _Client(), "m", [{"role": "user", "content": "go"}],
        tools=[{"type": "function", "function": {"name": "execute_python"}}],
        tool_executor=lambda name, args: "x", max_iters=6,
    )
    assert out == "done"
    assert calls["n"] == 1                          # broke on turn 1, no forced call


def test_a_final_call_that_breaks_off_is_sent_again(monkeypatch):
    """1 cut connection at the last request, or 1 refusal for too many requests, threw the answer away with every paid
    request before it, and the reviewer was asked again from the beginning (seat `cc2`, 2026-12-29)."""
    from bench import experiment_11_orchestrator as orch
    monkeypatch.setattr(orch.time, "sleep", lambda seconds: None)
    asked = []

    class _Completions:
        def create(self, **kwargs):
            asked.append("tools" in kwargs)
            if "tools" in kwargs:
                return _Resp(_Msg("", [_TC()]))
            if asked.count(False) == 1:
                raise ConnectionError("the answer stopped on its way, and no word came on why")
            return _Resp(_Msg("SYNTHESIS after exhaustion", None))

    class _Client:
        class chat:
            completions = _Completions()

    out = _run_openai_tool_loop(
        _Client(), "m", [{"role": "user", "content": "go"}],
        tools=[{"type": "function", "function": {"name": "execute_python"}}],
        tool_executor=lambda name, args: "tool output", max_iters=3,
    )
    assert out == "SYNTHESIS after exhaustion" and asked == [True] * 3 + [False] * 2


@pytest.mark.parametrize("bar", ["｜", "｜｜"])
@pytest.mark.parametrize("wrapper", ["tool_calls", "function_calls"])
def test_a_tool_call_that_came_back_as_text_is_carried_out(bar, wrapper):
    """Experiment 53, round 0, 2026-12-29: DeepSeek's last request came back as its own tool call, spelt with 1 bar.
    The loop knew 2, so the unfinished call was the whole answer, and 2 findings of that reviewer were lost."""
    b = f"{bar}DSML{bar}"
    leaked = (f'<{b}{wrapper}>\n<{b}invoke name="execute_python">\n<{b}parameter name="code" string="true">\n'
              f"# F001 FALSIFIER\nprint(6 * 7)\n</{b}parameter>\n</{b}invoke>\n</{b}{wrapper}>")
    ran, said = [], iter([leaked, "FINDING_ID: F001\nthe review"])

    class _Completions:
        def create(self, **kwargs):
            return _Resp(_Msg(next(said), None))

    class _Client:
        class chat:
            completions = _Completions()

    messages = [{"role": "user", "content": "go"}]
    out = _run_openai_tool_loop(_Client(), "m", messages, tools=[{"type": "function"}],
                                tool_executor=lambda name, args: ran.append((name, args)) or "42", max_iters=3)
    assert ran == [("execute_python", {"code": "# F001 FALSIFIER\nprint(6 * 7)"})]
    assert out == "FINDING_ID: F001\nthe review"
    assert "42" in messages[-1]["content"], "the reviewer never saw what its call gave"
    assert _strip_dsml_markup(leaked).strip() == "# F001 FALSIFIER\nprint(6 * 7)"


@pytest.mark.parametrize("more_calls", [1, 3, 99])
def test_a_call_written_as_text_after_the_budget_is_run_and_the_findings_asked_for_again(more_calls):
    """The same run, rounds 0 and 1: 6 calls, "write your COMPLETE findings", and DeepSeek wrote a 7th call instead. That
    was taken for its answer. A model that never stops ends after 4 more, and its text comes back without the marks."""
    leaked = ('<｜DSML｜tool_calls>\n<｜DSML｜invoke name="execute_python">\n<｜DSML｜parameter name="code" string="true">'
              "print(6 * 7)</｜DSML｜parameter>\n</｜DSML｜invoke>\n</｜DSML｜tool_calls>")
    asked, ran = [], []

    class _Completions:
        def create(self, **kwargs):
            asked.append([dict(m) for m in kwargs["messages"]])
            if "tools" in kwargs:
                return _Resp(_Msg("", [_TC()]))
            return _Resp(_Msg(leaked if len(asked) - 3 <= more_calls else "FINDING_ID: F001\nthe review", None))

    class _Client:
        class chat:
            completions = _Completions()

    out = _run_openai_tool_loop(_Client(), "m", [{"role": "user", "content": "go"}], tools=[{"type": "function"}],
                                tool_executor=lambda name, args: ran.append(args["code"]) or "42", max_iters=3)
    if more_calls == 99:
        assert out == "print(6 * 7)" and len(asked) == 3 + 4
        return
    assert out == "FINDING_ID: F001\nthe review"
    assert ran == ["print(1)"] * 3 + ["print(6 * 7)"] * more_calls
    assert "42" in asked[-1][-2]["content"] and "COMPLETE findings" in asked[-1][-1]["content"]
