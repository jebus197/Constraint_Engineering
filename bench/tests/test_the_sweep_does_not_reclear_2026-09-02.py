"""A finding cleared by one model must not be cleared again by the next.

Fable, panel review 2026-09-02, reproduced this against the real
`_post_convergence_sweep`: on a 16-entry registry the sweep reported
`cleared: 27`.

Three faults compounded. At the sweep's scope `_TERMINAL` is
{MERGED, CLOSED, REFUTED, DUPLICATE} and does NOT contain CONFIRMED, so a
finding cleared to CONFIRMED still passed the guard. The match loop checked
status but never `_handled`. And the prompt was built once before the model
loop, so every model was handed the full residual list including everything
earlier models had already cleared -- `live` was computed and thrown away.

The consequences were not cosmetic: the falsifier was re-executed (paid model
code, run twice), the cleared count inflated, and `resolved_by_sweep` was
overwritten by whichever model happened to be dispatched last. Fable: "all 27 by
DeepSeek-SIM is unreliable -- CC2-SIM was dispatched first and may have cleared
up to 11 of them and had the credit stolen." Unrecoverable afterwards, because
sweep replies were persisted nowhere until 2026-12-28.
"""

import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bench"))

RUNNER = REPO / "bench" / "reference_runner_v3.py"


@pytest.fixture(scope="module")
def sweep_src():
    src = RUNNER.read_text(encoding="utf-8")
    i = src.index("def _post_convergence_sweep")
    j = src.index("\ndef ", i + 10)
    return src[i:j]


class TestTheGuardStopsARepeatClear:
    def test_handled_is_checked_in_the_match_loop(self, sweep_src):
        i = sweep_src.index("FALSIFIER:")
        block = sweep_src[i:i + 2600]
        assert "cid in _handled" in block, (
            "the match guard checks status only, and CONFIRMED is not terminal "
            "at this scope, so every later model re-clears the same finding")

    def test_confirmed_really_is_absent_from_this_scopes_terminal_set(self, sweep_src):
        """If this ever changes, the _handled guard becomes belt-and-braces.

        EXTENDED 2026-09-17 (task 9.1, panel round 16). The sweep's set was
        hoisted to the module constant `SWEEP_TERMINAL_STATUSES` so the study
        report reads the same set. A set literal is still read from the source;
        a name is resolved to the value the imported runner actually holds.
        """
        import ast
        import importlib
        fn = ast.parse(sweep_src).body[0]
        assigns = [n for n in ast.walk(fn) if isinstance(n, ast.Assign)
                   and any(getattr(t, "id", None) == "_TERMINAL" for t in n.targets)]
        assert assigns, "the sweep no longer defines its own _TERMINAL"
        value = assigns[0].value
        if isinstance(value, ast.Name):
            members = set(getattr(importlib.import_module("reference_runner_v3"),
                                  value.id))
        else:
            members = set(ast.literal_eval(value))
        assert "CONFIRMED" not in members, (
            "CONFIRMED is now terminal here; re-check whether the _handled "
            "guard is still the thing preventing re-clears")


def _model_loop_offset(sweep_src):
    """Where the sweep's per-model loop starts.

    ANCHORED ON THE LOOP, NOT ON WHAT IT ITERATES. This was
    `.index("for mc in exp_config.models:")` and it raised ValueError -- taking
    2 tests red -- the moment the iterable changed to `_declared_models(...)`,
    a change that altered WHICH seats are reached and nothing at all about
    WHERE the prompt is built, which is the only thing these 2 tests assert.
    A test that breaks on a behaviour-preserving edit reports a defect that
    does not exist, and its next maintainer learns to re-anchor without
    reading, which is how a real regression gets waved through."""
    m = re.search(r"^\s*for mc in .+:\s*$", sweep_src, re.MULTILINE)
    assert m, "the sweep no longer has a per-model loop"
    return m.start()


class TestThePromptReflectsWhatIsStillLive:
    def test_it_is_built_inside_the_model_loop(self, sweep_src):
        i = _model_loop_offset(sweep_src)
        after = sweep_src[i:i + 1400]
        assert "_sweep_prompt(live," in after, (
            "the prompt must be built from `live` inside the loop; built once "
            "outside it, every model is shown work already done")

    def test_it_is_not_also_built_before_the_loop(self, sweep_src):
        i = _model_loop_offset(sweep_src)
        before = sweep_src[:i]
        assert "_sweep_prompt(residuals," not in before, (
            "the pre-loop build is back; `live` is then computed and discarded")

    def test_live_is_actually_used(self, sweep_src):
        """It was computed and thrown away, which is how the defect hid."""
        assert sweep_src.count("_sweep_prompt(live,") >= 1


class TestAttributionSurvives:
    def test_a_cleared_finding_is_not_reattributed(self, sweep_src):
        """resolved_by_sweep was overwritten by whichever model went last."""
        i = sweep_src.index("resolved_by_sweep")
        block = sweep_src[max(0, i - 1200):i + 400]
        assert "cid in _handled" in block, (
            "nothing prevents a later model overwriting the attribution of a "
            "finding an earlier model cleared")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
