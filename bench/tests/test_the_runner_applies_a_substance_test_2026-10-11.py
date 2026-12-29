"""The runner now refuses a reply that is merely non-empty, as the panels already did.

HIS RULING, 2026-10-07, given verbatim on each of 4 panel lessons: *"We should use it. Wire it
in all simulated and real runners going forward."* His reasoning: *"the panel applies a substance
test to every reply and the runner applies none. The panel refuses a reply that is merely non
empty, because an error string, a usage notice or a holding note is answering without answering
the question."*

MEASURED BEFORE WIRING, not asserted away. Across 2,582 archived runner replies the predicate
rejects 26, a proportion of 0.0101, Wilson [0.0069, 0.0147], of which **20 are EMPTY**. Exactly
1 would be rejected while carrying a finding, at 191 characters -- the holding-note case the
test exists to catch. An earlier claim that this might endanger convergence was caution standing
in for a measurement, and is withdrawn.

OPT-IN BY DESIGN. 13 of the 14 call sites sit inside `try/except`; `_arb_dispatch` is a closure
invoked indirectly and `run_preflight` deliberately accepts a 5-character reply as proof of
life. A default of True would have broken preflight outright.
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO), str(REPO / "bench")]


def _runner_core():
    import runner_core
    return runner_core


class _FakeQueue:
    def __init__(self, payload):
        self._payload = payload
    def empty(self):
        return False
    def get_nowait(self):
        return ("ok", self._payload)


class _FakeProc:
    def __init__(self, *a, **k):
        self.exitcode = 0
    def start(self):
        pass
    def join(self, *a, **k):
        pass
    def is_alive(self):
        return False
    def terminate(self):
        pass


def _dispatch_with(monkeypatch, payload: str, **kw):
    rc = _runner_core()
    import multiprocessing as mp
    monkeypatch.setattr(mp, "Queue", lambda *a, **k: _FakeQueue(payload), raising=False)
    monkeypatch.setattr(mp, "Process", _FakeProc, raising=False)
    # ★ A DECLARED ROLE, NOT None. Corrected 2026-11-01.
    #
    # This read `role=list(rc.Role)[0] if hasattr(rc, "Role") else None`, and
    # `runner_core` has no `Role` attribute, so every call here constructed a
    # seat with role None. Nothing enforced the annotation -- `role: Role` is
    # required and not Optional -- so it ran, and the seat would have matched
    # NO role-keyed predicate at all. Latent only because the substance test
    # never reads the role.
    #
    # THAT IS THE SILENT-DEFAULTING CLASS B13 IS ABOUT, found by folding back
    # the role repair on 2026-11-01: `ModelConfig.__post_init__` now resolves
    # through `canonical_role`, which raised here and made the defect visible.
    # The defensive `hasattr` is kept, resolving against the module that really
    # declares the vocabulary rather than the one that re-exports the class.
    from bench.experiment_11_orchestrator import Role as _Role
    from typing import get_args as _ga
    _role = _ga(_Role)[-1]          # "participant", the ordinary seat role
    mc = rc.ModelConfig(label="CC2", model_id="x", api="claude_cli",
                        role=_role,
                        system_prompt_path=None, max_tokens=1000, timeout=30)
    return rc.dispatch_to_model(mc, "prompt", "system", **kw)


class TestTheSubstanceTestIsAvailableAndOptIn:
    def test_the_parameter_exists_and_defaults_off(self):
        rc = _runner_core()
        sig = inspect.signature(rc.dispatch_to_model)
        p = sig.parameters.get("require_substance")
        assert p is not None, "the substance test is not reachable from the dispatch signature"
        assert p.default is False, (
            "a default of True would break run_preflight, which accepts a 5-character reply")

    def test_a_hollow_reply_is_refused_when_the_test_is_on(self, monkeypatch):
        with pytest.raises(RuntimeError) as exc:
            _dispatch_with(monkeypatch, "I cannot help with that.", require_substance=True)
        assert "answered without answering" in str(exc.value)

    def test_an_empty_reply_is_refused_when_the_test_is_on(self, monkeypatch):
        with pytest.raises(RuntimeError):
            _dispatch_with(monkeypatch, "   ", require_substance=True)

    def test_a_substantive_reply_passes(self, monkeypatch):
        body = "A genuine review. " * 60          # comfortably over the 800-char floor
        text, _elapsed = _dispatch_with(monkeypatch, body, require_substance=True)
        assert text == body

    def test_the_same_hollow_reply_passes_when_the_test_is_off(self, monkeypatch):
        """The default path must be byte-identical to the behaviour before this change."""
        text, _elapsed = _dispatch_with(monkeypatch, "I cannot help with that.")
        assert text == "I cannot help with that."


class TestItIsWiredWhereHeMeantAndNotWhereItWouldBreakThings:
    def test_the_seat_dispatch_turns_it_on(self):
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        assert src.count("require_substance=True") >= 2, (
            "the seat dispatch and its secondary fallback should both apply it")

    def test_preflight_does_not_turn_it_on(self):
        """`run_preflight` accepts `len(text.strip()) > 5` as proof of life. An 800-character
        floor there would fail every preflight, so this is the site that proves the parameter
        had to be opt-in rather than a changed default."""
        import ast
        src = (REPO / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        fn = next((n for n in ast.walk(tree)
                   if isinstance(n, ast.FunctionDef) and n.name == "run_preflight"), None)
        if fn is None:
            pytest.skip("run_preflight is not in this checkout")
        body = ast.get_source_segment(src, fn) or ""
        assert "require_substance" not in body, (
            "preflight must not apply the substance test; it would fail every proof-of-life call")


class TestTheSimulationSeamCarriesItToo:
    """THE SEAM MUST MIRROR THE PRIMITIVE, or the rehearsal cannot rehearse this.

    Wiring `require_substance` into `dispatch_to_model` on 2026-10-11 changed the
    primitive's parameter list and left `sim_dispatch_shim` behind, so
    `test_sim_seam_covers_every_dispatch_2026-08-30` went red the same evening.
    That guard exists because on 2026-08-30 a mismatched shim raised inside a bare
    `except` and read as a model returning nothing: falsifier_code reached 0 of 19
    against 23 of 39 in the real run on the same target, scipy Fisher p = 6.0e-06.
    Two call sites in `reference_runner_v3` pass `require_substance=True`, so an
    unfixed shim would have silenced the next simulated run's falsification core.
    """

    def _shim_with_reply(self, text):
        from bench.tools import sim_dispatch_shim as S
        shim = S.make_shim(timeout=5)

        class _Result:
            returncode = 0
            stdout = text
            stderr = ""

        return S, shim, _Result

    def test_a_hollow_reply_raises_when_the_gate_is_on(self):
        S, shim, Result = self._shim_with_reply("API Error: Response stalled")
        real = S.subprocess.run
        try:
            S.subprocess.run = lambda *a, **k: Result()
            with pytest.raises(RuntimeError, match="answered without answering"):
                shim(_MC(), "p", "c", require_substance=True)
        finally:
            S.subprocess.run = real

    def test_the_same_reply_passes_when_the_gate_is_off(self):
        """The default must be byte-identical to the behaviour before this existed."""
        S, shim, Result = self._shim_with_reply("API Error: Response stalled")
        real = S.subprocess.run
        try:
            S.subprocess.run = lambda *a, **k: Result()
            text, _ = shim(_MC(), "p", "c", require_substance=False)
            assert text == "API Error: Response stalled"
        finally:
            S.subprocess.run = real

    def test_a_notice_with_an_error_code_is_no_reply(self, capsys):
        """The Claude program prints its notices where an answer stands and ends with 1. Only an
        EMPTY output counted as a failure until 2026-12-24, so on every path that does not ask
        for substance, the question for a runnable test among them, a used-up allowance was a
        seat that had answered. The 2nd route asks for substance as the 1st does."""
        notice = "You've hit your limit \u00b7 resets 3am"
        S, shim, Result = self._shim_with_reply(notice)
        real = S.subprocess.run
        try:
            S.subprocess.run = lambda *a, **k: Result()
            # None, as the real 2nd way: then the runner writes the failure down. It raised past that until 2026-12-28.
            assert S.make_multiturn_shim(shim)(_MC(), "p", "c", "code", 1, "pattern", None) is None
            assert "answered without answering" in capsys.readouterr().out
            Result.returncode = 1
            with pytest.raises(RuntimeError, match=r"exit code 1\): You've hit your limit"):
                shim(_MC(), "p", "c")
        finally:
            S.subprocess.run = real

    @pytest.mark.parametrize("code", [0, 1])
    def test_a_stand_in_that_a_filter_stops_is_asked_once_more_with_an_explanation(self, code, capsys):
        """The founder's advice of 2026-12-25, for the stand-ins as for the paid reviewers: the names of our parts
        are analogies, and once that is said the question is asked again. A 2nd stop ends it."""
        from bench.experiment_11_orchestrator import WHAT_CDSFL_IS
        notice = ("API Error: Opus 5's safeguards flagged this message for a biology topic. To continue, start a new se"
                  "ssion. (https://www.anthropic.com/legal/aup)")
        whole = "FINDING_ID: F001\nSEVERITY: 0.8\nDESCRIPTION: " + "a real finding " * 20
        S, shim, Result = self._shim_with_reply(notice)
        asked, real = [], S.subprocess.run

        def run(command, input, **_):
            asked.append(input)
            got = Result()
            got.returncode, got.stdout = (0, whole) if len(asked) > stops else (code, notice)
            return got
        try:
            S.subprocess.run = run
            stops = 1
            assert shim(_MC(), "the question", "the rules", require_substance=True)[0] == whole.strip()
            assert len(asked) == 2 and asked[1] == asked[0].replace("the question", WHAT_CDSFL_IS + "the question")
            stops = 9
            asked.clear()
            with pytest.raises(Exception, match="content_filter.*API Error: .*safeguards flagged"):
                shim(_MC(), "the question", "the rules", require_substance=True)
            assert len(asked) == 2
        finally:
            S.subprocess.run = real

    def test_a_substantive_reply_is_not_rejected(self):
        S, shim, Result = self._shim_with_reply(
            "FINDING_ID: F001\nSEVERITY: 0.8\nDESCRIPTION: " + "a real finding " * 20)
        real = S.subprocess.run
        try:
            S.subprocess.run = lambda *a, **k: Result()
            text, _ = shim(_MC(), "p", "c", require_substance=True)
            assert "F001" in text
        finally:
            S.subprocess.run = real


NOTE = "I have started my review and will report when the checks have finished."
REVIEW = "FINDING_ID: F001\nSEVERITY: 0.8\nDESCRIPTION: " + "a real finding " * 60
HALF = REVIEW + "\nAPI Error: Response stalled mid-stream. The response above may be incomplete."


class TestThePaidSplitRouteIsHeldToItToo:
    """His ruling is about every reply. The stand-in of this route has had the test since
    2026-12-24; the paid route itself took a holding note, an error text and half an answer for
    a review until 2026-12-27 (pf:bfa92c01b1d4)."""

    @staticmethod
    def _runner(monkeypatch, answer):
        import decomposed_dispatch as dd
        import reference_runner_v3 as rr
        monkeypatch.setattr(rr, "decomposed_dispatch", lambda **k: dd.DecomposedResult(
            text=answer, model_id="x", api="claude_cli", chunks_delivered=1,
            total_chars_delivered=9, elapsed_s=2.0))
        from typing import get_args
        from bench.experiment_11_orchestrator import Role
        seat = rr.ModelConfig(label="CC2", model_id="x", api="claude_cli", role=get_args(Role)[-1],
                              system_prompt_path=None, max_tokens=1000, timeout=30)
        return rr, seat

    @pytest.mark.parametrize("answer,kept", [
        (REVIEW, True), ("MERGE C0011 <- CC2_F001", True), (NOTE, False), (HALF, False), ("", False)])
    def test_only_a_real_answer_comes_back(self, monkeypatch, tmp_path, answer, kept):
        rr, seat = self._runner(monkeypatch, answer)
        got = rr._multiturn_fallback(seat, "the question", "directives", "the target", 1,
                                     "pattern", tmp_path)
        assert got == ((answer, 2.0) if kept else None)
        assert len(list(tmp_path.glob("round1_cc2_*.json"))) == 1, "what came back is kept"

    def test_after_a_mere_note_the_next_route_is_asked(self, monkeypatch, tmp_path):
        rr, seat = self._runner(monkeypatch, NOTE)
        monkeypatch.setattr(rr, "should_decompose_v2", lambda *a, **k: True)
        monkeypatch.setattr(rr, "dispatch_to_model", lambda *a, **k: (REVIEW, 1.0))
        findings, text = rr._dispatch_single_model_inner(
            seat, None, "the question", "directives", "the target", 1, "fff", "software", tmp_path)
        assert text == REVIEW and [f.severity for f in findings] == [0.8]


class _MC:
    label = "CC2-SIM"
