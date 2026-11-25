"""A PARSEABLE line that is not an OBJECT must not fail a seat.

DRAFTED 2026-11-24; destination `bench/tests/`. Guards entry B272 and the repair
of `bench/experiment_11_orchestrator.py:_stream_json_line`.

★ WHY IT EXISTS, AND IT WAS FOUND LIVE RATHER THAN BY READING. During the joint
panel round on batch 16, cc2's attempt 1 failed after 166.7 seconds with
`'str' object has no attribute 'get'`, having already made 10 tool calls at 124
seconds. `json.loads` returns a dict only for a JSON OBJECT; a bare JSON string,
array or number parses fine and is not a dict, so `rec.get("message")` raised.

IT BIT TWICE AND THE QUIET BITE IS THE WORSE ONE. Inside `_drain_out` the loop
is wrapped in `except Exception: pass`, so the exception killed the drain thread
and the seat's remaining output was simply lost with nothing recording why. In
`_parse_stream_json` it propagated and failed the attempt, which is the symptom
that was visible. A PARSE FAULT MUST NEVER BE RECORDED AGAINST A MODEL.

★ WHAT IS PINNED HERE IS RECOVERY, NOT SILENCE. A fix that merely stopped
raising would still be wrong if the capture after the bad line were discarded.
So the central test feeds a bad line BETWEEN 2 good ones and asserts both good
ones survive it. A version of the repair that bailed out of the whole capture
passes every "does not raise" test and fails that one.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ORCH = ROOT / "bench" / "experiment_11_orchestrator.py"


@pytest.fixture(scope="module")
def orch():
    if not ORCH.is_file():
        pytest.fail(f"the dispatcher is missing: {ORCH}")
    b = str(ROOT / "bench")
    if b not in sys.path:
        sys.path.insert(0, b)
    spec = importlib.util.spec_from_file_location("orch_stream_guard", ORCH)
    m = importlib.util.module_from_spec(spec)
    sys.modules["orch_stream_guard"] = m
    spec.loader.exec_module(m)
    return m


def _good_tool_line(name="Bash", cmd="ls"):
    return json.dumps({"type": "assistant",
                       "message": {"content": [
                           {"type": "tool_use", "name": name, "input": {"command": cmd}}]}})


def _good_text_line(text="the answer"):
    return json.dumps({"type": "assistant",
                       "message": {"content": [{"type": "text", "text": text}]}})


#: Every one of these is VALID JSON and none of them is an object. Each was
#: capable of raising AttributeError before the repair.
NON_OBJECT_LINES = [
    json.dumps("a bare string"),
    json.dumps(["an", "array"]),
    json.dumps(42),
    json.dumps(3.5),
    json.dumps(True),
    json.dumps(None),
]


class TestANonObjectLineIsSkippedRatherThanFatal:
    @pytest.mark.parametrize("line", NON_OBJECT_LINES,
                             ids=lambda s: s[:14])
    def test_it_returns_nothing_instead_of_raising(self, orch, line):
        final, calls = orch._stream_json_line(line)
        assert final is None, f"a non-object line yielded final text {final!r}"
        assert calls == [], f"a non-object line yielded calls {calls!r}"

    def test_an_unparseable_line_still_behaves_the_same_way(self, orch):
        """The pre-existing ValueError branch must be untouched: a readable
        non-object and an unreadable line are the same class of input."""
        assert orch._stream_json_line("{not json at all") == (None, [])
        assert orch._stream_json_line("") == (None, [])
        assert orch._stream_json_line("   ") == (None, [])


class TestTheRestOfTheCaptureSURVIVES:
    """★ THE TEST THAT DISTINGUISHES A FIX FROM A SILENCER."""

    def test_a_bad_line_between_two_good_ones_loses_neither(self, orch):
        raw = "\n".join([
            _good_tool_line("Read", "a.py"),
            json.dumps("a bare string in the middle of the stream"),
            _good_tool_line("Grep", "pattern"),
            _good_text_line("the final answer"),
        ])
        final, calls = orch._parse_stream_json(raw)
        assert final == "the final answer", (
            f"the final text did not survive a bad line; got {final!r}. A repair "
            f"that abandons the capture passes every does-not-raise test and "
            f"fails here")
        assert [c["name"] for c in calls] == ["Read", "Grep"], (
            f"tool calls were lost around the bad line: {[c.get('name') for c in calls]}")

    def test_every_non_object_shape_is_survivable_in_a_stream(self, orch):
        for bad in NON_OBJECT_LINES:
            raw = "\n".join([_good_tool_line("Bash", "echo 1"), bad,
                             _good_text_line("done")])
            final, calls = orch._parse_stream_json(raw)
            assert final == "done", f"final text lost after {bad[:20]!r}"
            assert len(calls) == 1, f"the call was lost after {bad[:20]!r}"


class TestTheHappyPathStillWorks:
    """ANTI-VACUITY. A `_stream_json_line` that returned (None, []) for
    EVERYTHING would pass every test above."""

    def test_a_tool_use_block_is_still_read(self, orch):
        final, calls = orch._stream_json_line(_good_tool_line("Bash", "ls -la"))
        assert final is None
        assert len(calls) == 1 and calls[0]["name"] == "Bash"
        assert "ls -la" in calls[0]["input_preview"]

    def test_assistant_text_is_still_read(self, orch):
        final, calls = orch._stream_json_line(_good_text_line("hello"))
        assert final == "hello" and calls == []

    def test_a_result_record_is_still_read(self, orch):
        line = json.dumps({"type": "result", "result": "the result string"})
        final, calls = orch._stream_json_line(line)
        assert final == "the result string", (
            "the result branch stopped working; a bare-string RESULT record is an "
            "object and must still be read")
        assert calls == []

    def test_the_input_preview_is_bounded(self, orch):
        line = _good_tool_line("Bash", "x" * 5000)
        _, calls = orch._stream_json_line(line)
        assert len(calls[0]["input_preview"]) <= 400, (
            "the preview bound was removed; an unbounded preview puts a whole "
            "tool input into the archive")


#: ★★★ THE SHAPES THE FIRST REPAIR MISSED, AND THEY ARE THE ONES THAT BIT.
#: Every record below is a JSON OBJECT, so the top-level `isinstance(rec, dict)`
#: guard admits all of them. The defect lives one level in: `(rec.get("message")
#: or {})` rescues only a FALSY message, so a non-empty STRING passes through it
#: and `.get("content")` raises the identical AttributeError. Captured live on
#: 2026-11-24 at 23:14:11 -- `args types: ['str']`, the caret on the SECOND
#: `.get`. The first guard fed only top-level non-objects, went green, and the
#: defect stayed live through 6 failed seat attempts: THE PASSING INPUT COULD
#: NOT TEST THE DEFENCE.
INNER_SHAPES = [
    ("message is a non-empty STRING", {"type": "assistant", "message": "a string"}),
    ("message is a LIST", {"type": "assistant", "message": [1, 2]}),
    ("message is a NUMBER", {"type": "assistant", "message": 7}),
    ("message is TRUE", {"type": "assistant", "message": True}),
    ("content is a STRING", {"type": "assistant", "message": {"content": "text"}}),
    ("content is a DICT", {"type": "assistant", "message": {"content": {"a": 1}}}),
    ("content is a NUMBER", {"type": "assistant", "message": {"content": 3}}),
]


class TestTheInnerValuesAreGuardedToo:
    @pytest.mark.parametrize("label,rec", INNER_SHAPES, ids=[s for s, _ in INNER_SHAPES])
    def test_it_returns_nothing_instead_of_raising(self, orch, label, rec):
        final, calls = orch._stream_json_line(json.dumps(rec))
        assert final is None, f"{label}: yielded final text {final!r}"
        assert calls == [], f"{label}: yielded calls {calls!r}"

    def test_a_string_content_does_not_iterate_character_by_character(self, orch):
        """★ WHY `content` IS COERCED AND NOT MERELY TRUTH-TESTED. A string
        `content` would NOT raise -- it would iterate one CHARACTER at a time,
        each character failing the `isinstance(blk, dict)` test, so the function
        would return a silently empty answer that looks identical to a line with
        no blocks. A wrong answer with no error is worse than a crash, so this
        pins the coercion rather than the absence of an exception.

        ★ AND IT IS HONESTLY NOT A MUTATION DETECTOR, WHICH IS RECORDED HERE
        RATHER THAN LEFT TO BE DISCOVERED. Reverting the inner guard leaves this
        test GREEN, because iterating a string yields characters, every one of
        which fails the `isinstance(blk, dict)` test, so the unguarded
        expression returns the same `(None, [])` by accident. Measured: of the
        11 tests added in this class, 6 go red on that reversion and this is one
        of the 5 that do not. It stands as a pinned invariant, not as evidence
        the guard is reached."""
        line = json.dumps({"type": "assistant",
                           "message": {"content": "VERDICT: SOUND"}})
        final, calls = orch._stream_json_line(line)
        assert (final, calls) == (None, []), (
            f"a string content produced {(final, calls)!r}; it must be refused "
            f"as a shape, not walked through as a sequence")

    def test_the_result_branch_still_reads_an_object_record(self, orch):
        """ANTI-VACUITY for this class: the record is an object whose `message`
        is absent entirely, and the `result` branch must still work."""
        line = json.dumps({"type": "result", "result": "answer"})
        assert orch._stream_json_line(line) == ("answer", [])

    def test_a_good_record_beside_a_bad_inner_shape_survives_in_a_stream(self, orch):
        """The recovery property, at the inner level: a record whose `message` is
        a string must not cost the capture its real content."""
        raw = "\n".join([
            _good_tool_line("Read", "x.py"),
            json.dumps({"type": "assistant", "message": "a string"}),
            json.dumps({"type": "assistant", "message": {"content": "prose"}}),
            _good_text_line("the answer"),
        ])
        final, calls = orch._parse_stream_json(raw)
        assert final == "the answer", f"final text lost; got {final!r}"
        assert [c["name"] for c in calls] == ["Read"], (
            f"the tool call was lost: {[c.get('name') for c in calls]}")
