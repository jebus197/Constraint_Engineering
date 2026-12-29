"""Every exp56 arm must dispatch to exactly the seats it declares — measured
against the LIVE orchestrator roster, so the day a 6th seat joins is loud.

FOUND INDEPENDENTLY BY BOTH SEATS in panel review 2026-09-09, and confirmed here
by execution. `_declared_models` treats a `cfg.models` that is list-equal to the
hardcoded `RunnerConfig.models` default as "no declaration made", because a stale
default left untouched must not be read as an arm's choice. Arm B
(`d9_multi_model_panel.json`) declares `['CC2', 'Codex', 'Gemini', 'DeepSeek',
'ChatGPT']`, which is byte-equal to that default.

TODAY THE LEAK IS 0, executed: the live roster is the same 5 labels, so the
filter is a no-op either way. It goes live the day a 6th seat joins the
orchestrator default — the exact "before Fable joined" drift this project's own
runner comment records having hit 7 times. Executed with a 6-seat roster,
`_declared_models` returns all 6 for Arm B, so a frozen 5-seat arm silently
becomes a 6-seat arm while `post_convergence_sweep_rounds: 2` iterates every one
of them.

WHY A TEST RATHER THAN A CONFIG EDIT. The reorder both seats proposed — same set,
different order, so list-equality breaks — is a 1-line change to a FROZEN
pre-registration file, and both seats independently said it needs the founder's
sign-off. This closes the same exposure without touching the freeze: the day the
roster grows, this goes red before anything is launched.

`PANEL MISMATCH` in `run_experiment` already notices the same condition and only
LOGS it, which is a warning rather than confinement.
"""

import dataclasses
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))

import launcher_core  # noqa: E402
from bench import paid_start  # noqa: E402
from bench.reference_runner_v3 import (  # noqa: E402
    RunnerConfig, _declared_models, _runner_config_models_default,
    base_model_label,
)

ARMS = sorted((REPO / "bench" / "exp56_configs").glob("*.json"))


def _declared(arm):
    return json.loads(arm.read_text())["models"]


def _cfg(models):
    """A config carrying a declaration that CAME FROM A FILE, which these did.

    `_declared` reads the arm's JSON, so `models_were_declared` is True by
    construction here. Setting the list without the flag modelled a config
    nobody builds and hid the very exposure this file exists to watch.
    """
    c = RunnerConfig(test_article="x")
    c.models = list(models)
    c.models_were_declared = True
    return c


def _labels(kept):
    return sorted(m.label for m in kept)


def _reached(exp, declared):
    """Whom a run of this arm asks: the start cuts the list, and the run filters what is left."""
    paid_start.declared_reviewers(exp, _cfg(declared))
    return _declared_models(exp, _cfg(declared))


def test_the_arms_exist():
    assert len(ARMS) == 4, [p.name for p in ARMS]


@pytest.mark.parametrize("arm", ARMS, ids=lambda p: p.stem)
def test_the_arm_reaches_exactly_what_it_declares_today(arm):
    """THE PROPERTY, against the live roster."""
    declared = _declared(arm)
    kept = _reached(launcher_core.load_experiment_config(), declared)
    assert _labels(kept) == sorted(declared), (
        f"{arm.name} declares {declared} but would reach {_labels(kept)}")


#: The arm whose declaration is byte-equal to the stale hardcoded default, and
#: which therefore does NOT bind if the roster grows. Recorded as a strict
#: expected failure rather than asserted away: `strict=True` means the day it
#: starts passing -- because the config was reordered, or the default changed --
#: the suite goes RED and this marker must be removed deliberately. A comment
#: would rot; an xfail cannot.
#: EMPTIED 2026-09-20, DELIBERATELY, WHICH IS WHAT `strict=True` DEMANDS.
#:
#: The exposure is closed, and NOT by the fix that needed a founder ruling. Both
#: panel seats proposed reordering the frozen pre-registration so list-equality
#: breaks, and both said that needs his sign-off. `RunnerConfig` now carries
#: `models_were_declared`, set at ingestion whenever a config FILE names the
#: seats, and `_declared_models` honours it. A key present in the file is a
#: declaration whatever it happens to equal, so the arm binds to its 5 seats
#: against a 6-seat roster with the frozen file untouched and no ruling needed.
#:
#: The old heuristic still applies where it belongs: a config carrying NO
#: `models` key still gets False and still falls back to the roster, which is
#: the stale-default case the heuristic was written for.
EXPOSED_PENDING_FOUNDER_RULING: set = set()


def _maybe_xfail(arm):
    if arm.name in EXPOSED_PENDING_FOUNDER_RULING:
        return pytest.param(arm, id=arm.stem, marks=pytest.mark.xfail(
            strict=True,
            reason="OPEN EXPOSURE, awaiting a founder ruling. This arm declares "
                   "the same 5 labels as the stale hardcoded default, so a 6th "
                   "seat joining the roster would silently widen it. The fix "
                   "both panel seats proposed -- reorder the same set so "
                   "list-equality breaks -- edits a FROZEN pre-registration "
                   "file, which is the founder's decision and not this file's."))
    return pytest.param(arm, id=arm.stem)


@pytest.mark.parametrize("arm", [_maybe_xfail(a) for a in ARMS])
def test_it_would_still_bind_if_a_sixth_seat_joined(arm):
    """THE EXPOSURE, made loud BEFORE a launch rather than after one.

    This is the test that goes red the day the roster grows. When it does, the
    fix is to make the affected arm's declaration distinguishable from the
    hardcoded default — the reorder both seats proposed — which is a change to a
    frozen pre-registration file and therefore the founder's decision, not this
    file's. Do not weaken this test to make it pass."""
    declared = _declared(arm)
    grown = launcher_core.load_experiment_config()
    assert "Fable" in {m.label for m in grown.models}
    grown.models.append(dataclasses.replace(grown.models[0], label="Newcomer"))
    kept = _reached(grown, declared)
    assert _labels(kept) == sorted(declared), (
        f"{arm.name} declares {len(declared)} seat(s) but would reach "
        f"{_labels(kept)} once a 6th seat joins the roster, because its "
        f"declaration is indistinguishable from the stale hardcoded default "
        f"{_runner_config_models_default()}")


def test_at_least_one_arm_is_currently_exposed_so_this_file_is_not_vacuous():
    """Records the state that motivated the file.

    THE EXPOSURE IS CLOSED AS OF 2026-09-20, and this test still passes because
    it measures the DECLARATION, which is unchanged: `d9_multi_model_panel.json`
    is still byte-equal to the default and the frozen file was never touched.
    What changed is that equality no longer decides. `RunnerConfig
    .models_were_declared` records whether a file named the seats, so the arm
    binds regardless. This test therefore now records a state that is no longer
    an exposure, and the sibling test above is the live guard."""
    default = _runner_config_models_default()
    equal = [a.name for a in ARMS if _declared(a) == default]
    assert equal == ["d9_multi_model_panel.json"], equal
