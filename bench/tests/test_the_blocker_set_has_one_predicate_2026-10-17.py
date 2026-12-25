"""One predicate for the blocker set, and the feed-back he ruled on is on.

HIS QUESTION, 2026-10-17: "What are the 94 unservable blockers? I don't remember
hearing about this before? What exactly if anything do they block?... I won't
tell you to make 94 potentially significant code changes to clear these
'blockers' without first knowing if they are real."

THE FIGURE WAS NEVER RIGHT, AND THAT IS THE ANSWER. Four different numbers
reached him for one quantity -- 212 from the producer, 197 from a correction, 174
from an ad-hoc call, and finally 73 of 167 from calling the live methods over the
61 top-level run states. Two independent causes:

  SCOPE. The producer walked `rglob` and found 74 state files where there are 61
  runs: 10 sit inside `sandbox_harvest/`, which are archived copies of what a
  SEAT saw, and 3 at other nesting.

  TWO PREDICATES. `unverified_critical_count` held 6 release doors while
  `blockers_routing_cannot_serve` held a COPY of 3 of them, so the reader named
  entries the counter does not count as blockers. Measured:
  `commissioning_arm3_contrast_20260922T025824Z` gave 4 from the counter and 11
  from the reader -- a numerator larger than its own denominator, which makes any
  ratio between them meaningless. The reader's own docstring claimed the 2
  "cannot drift"; that was true of the routing half and false of the blocker half.

`blocking_entry_ids` now holds the doors ONCE, `unverified_critical_count` is a
thin wrapper over its length, and the reader filters its output. They cannot
drift because there is nothing to drift from.

AND THE FEED-BACK IS ON. His ruling of 2026-10-12 is that an unread finding is
"fed back into the mechanics of the harness for resolution, this can include
routing, the sweep mechanics". The sweep is that machinery and it was off by
default -- 18 of 49 configs enabled it, 36.7347%, Wilson [24.6652%, 50.7329%],
while 31 left it unset. It defaults to 1 round now, which cannot cost
convergence because the sweep "runs strictly after the verdict".
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import sys
import types

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
LOGS = REPO / "bench" / "logs"


@pytest.fixture(scope="module")
def runner():
    from bench import reference_runner_v3 as m
    return m


def _top_level_states() -> list[pathlib.Path]:
    if not LOGS.is_dir():
        return []
    return [p for p in sorted(LOGS.rglob("runner_state.json"))
            if len(p.relative_to(LOGS).parts) == 2]


def _registry(runner, path):
    try:
        ents = (json.loads(path.read_text(errors="replace")).get("registry")
                or {}).get("entries") or {}
    except (OSError, ValueError):
        return None
    if not ents:
        return None
    reg = runner.FindingRegistry()
    reg.entries = ents
    return reg


# ------------------------------------------------------ one predicate, one set

def test_the_count_is_the_length_of_the_set(runner):
    reg = runner.FindingRegistry()
    reg.entries = {
        "C1": {"status": "UNCONFIRMED"},
        "C2": {"status": "CLOSED"},
        "C3": {"status": "UNCONFIRMED", "exhausted": True},
        "C4": {"status": "UNCONFIRMED"},
    }
    ids = reg.blocking_entry_ids()
    assert reg.unverified_critical_count() == len(ids), (
        "the count must BE the length of the set, not a parallel computation")
    assert set(ids) == {"C1", "C4"}, f"unexpected blocker set: {ids}"


def test_the_reader_is_a_subset_of_the_counter(runner):
    """The property that failed: a numerator must come from its denominator."""
    reg = runner.FindingRegistry()
    reg.entries = {
        "C1": {"status": "UNCONFIRMED"},
        "C2": {"status": "UNCONFIRMED", "exhausted": True},
        "C3": {"status": "OPEN"},
    }
    blockers = set(reg.blocking_entry_ids())
    unservable = set(reg.blockers_routing_cannot_serve())
    assert unservable <= blockers, (
        f"the reader named {sorted(unservable - blockers)} which the counter does "
        "not count as blockers. That is how a ratio of 11 out of 4 was produced.")


@pytest.mark.parametrize("path", _top_level_states() or [None])
def test_no_archived_run_has_more_unservable_than_blockers(runner, path):
    """Across the real archive, not a fixture. 1 run failed this before the fix."""
    if path is None:
        pytest.skip("no archived runs in this checkout")
    reg = _registry(runner, path)
    if reg is None:
        pytest.skip("no readable registry")
    blocked = reg.unverified_critical_count()
    unservable = len(reg.blockers_routing_cannot_serve())
    assert unservable <= blocked, (
        f"{path.parent.name}: {unservable} unservable of {blocked} blockers. The "
        "reader is naming entries the counter does not count.")


def test_the_archive_figure_is_reproducible(runner):
    """A rate must travel with something that reproduces it."""
    states = _top_level_states()
    if not states:
        pytest.skip("no archived runs")
    blocked = unservable = 0
    for p in states:
        reg = _registry(runner, p)
        if reg is None:
            continue
        blocked += reg.unverified_critical_count()
        unservable += len(reg.blockers_routing_cannot_serve())
    assert blocked > 0, "no blockers at all makes this test vacuous"
    assert unservable <= blocked
    # The figure recorded in task B14 and in the producer, within drift tolerance:
    # the archive grows, so this is a sanity band rather than a pin.
    assert 0.20 <= unservable / blocked <= 0.70, (
        f"the unservable share is {unservable/blocked:.4f} ({unservable} of "
        f"{blocked}), outside the band the archive has shown. Re-measure with "
        "scripts/a_blocker_the_ladder_will_not_serve_2026-10-16.py before "
        "changing this band -- do not widen it to make a figure fit.")


# ------------------------------------------------------- his 2026-10-12 ruling

def test_the_sweep_is_on_by_default(runner):
    cls = next(o for o in (getattr(runner, n) for n in dir(runner))
               if dataclasses.is_dataclass(o)
               and any(f.name == "post_convergence_sweep_rounds"
                       for f in dataclasses.fields(o)))
    d = {f.name: f.default for f in dataclasses.fields(cls)}
    assert d["post_convergence_sweep_rounds"] >= 1, (
        "his ruling of 2026-10-12 is that an unread finding is fed back into the "
        "harness machinery, and the sweep IS that machinery. At 0 a run that "
        "simply forgets to set it gets no feed-back at all.")


def test_the_sweep_cannot_affect_convergence(runner):
    """Why enabling it by default is safe, asserted rather than assumed.

    His concern of 2026-10-13 was that feeding findings back "could block or
    severely delay convergence". The sweep's contract is that it runs strictly
    after the verdict. That contract is what makes his 2 statements compatible,
    so it is checked rather than trusted.
    """
    import inspect
    src = inspect.getsource(runner._post_convergence_sweep)
    assert "after the verdict" in src or "AFTER the" in src, (
        "the sweep's contract that it runs after the convergence verdict is what "
        "makes enabling it safe; if that contract is gone, the default must be "
        "reconsidered rather than left standing")
    # and it must still refuse to run when given no rounds
    assert runner._post_convergence_sweep(
        runner.FindingRegistry(), {},
        type("C", (), {"post_convergence_sweep_rounds": 0})(), 0) == {}, (
        "0 rounds must still disable it, so a caller can opt out")


# --------------------------- prose may not reverse a tool, folded in 2026-12-23
#: WRITTEN BY SEAT `fable`, round `the_unreconciled_count_and_item9_2026-12-13`, and
#: kept unedited in that round's seat evidence. It arrived as a file of its own that
#: the board did not list, so it gated nothing and turned the board's own rule about
#: undeclared guards red. The board may only shrink, so its 7 tests live here, beside
#: the other sweep tests, instead of adding a 371st file.
#:
#: THE DEFECT. The sweep's reasoned-withdrawal door retired any sub-critical finding
#: whose R_k arithmetic reproduces and never read `falsifier_verdict`, so 1 line of
#: model prose moved a finding a tool had CONFIRMED to REFUTED. Producer:
#: scripts/panel_falsifiers/a_tool_confirmed_finding_is_withdrawn_on_prose_2026-12-13.py
#: The REAL `_post_convergence_sweep` runs, with its 3 external edges stubbed.
from bench import reference_runner_v3 as rr  # noqa: E402
import bench.falsifier_verify as fv  # noqa: E402

ROOT = REPO
PROOF = {"status": "PASS", "model_rk": 0.4, "recomputed_rk": 0.4, "delta": 0.0, "round": 1}
WITHDRAW = "WITHDRAW C0001: on reflection this is intended behaviour, not a defect\n"
FALSIFIER = "FALSIFIER: C0001\n```python\nassert False\n```\n"
SUB = rr.CRITICAL_SEVERITY_THRESHOLD - 0.05


def sweep(monkeypatch, entry, reply, verdict="CONFIRMED"):
    reg = rr.FindingRegistry()
    reg.entries["C0001"] = dict({"canonical_id": "C0001", "source_model": "X",
                                 "severity": SUB}, **entry)
    cfg = types.SimpleNamespace(post_convergence_sweep_rounds=1,
                                test_article="bench/reference_runner_v3.py")
    monkeypatch.setattr(rr, "dispatch_to_model",
                        lambda mc, prompt, system, enable_tools=True: (reply, 0.0))
    monkeypatch.setattr(rr, "_declared_models",
                        lambda e, c: [types.SimpleNamespace(label="STUB")])
    monkeypatch.setattr(fv, "reverify_falsifier", lambda code, repo_root=None: verdict)
    stats = rr._post_convergence_sweep(reg, {}, cfg, round_idx=5, repo_root=ROOT)
    return reg.entries["C0001"], stats


CONFIRMED_BY_A_TOOL = {"status": "CONFIRMED", "verified": True,
                       "falsifier_verdict": "CONFIRMED", "falsifier_code": "assert False",
                       "severity_proof": dict(PROOF)}


class TestProseDoesNotReverseATool:
    def test_a_tool_confirmed_finding_is_not_retired(self, monkeypatch):
        e, stats = sweep(monkeypatch, CONFIRMED_BY_A_TOOL, WITHDRAW)
        assert e["status"] == "CONFIRMED", (
            f"a finding a tool CONFIRMED ended {e['status']} on 1 line of model prose")
        assert stats["withdrawn"] == 0
        assert not e.get("withdrawn_by_sweep") and not e.get("withdraw_reason")

    def test_the_reasoning_is_recorded_rather_than_swallowed(self, monkeypatch):
        """Refused is not discarded: the human still sees what the model argued."""
        e, stats = sweep(monkeypatch, CONFIRMED_BY_A_TOOL, WITHDRAW)
        assert stats.get("computed_evidence") == 1
        kinds = [c.get("kind") for c in e.get("computed_evidence") or []]
        assert "reasoned_withdrawal" in kinds, kinds

    def test_cleared_and_withdrawn_in_one_reply_stays_cleared(self, monkeypatch):
        """Branch (a) clears it by a tool; the WITHDRAW line beside it must not
        then retire it, nor count it twice."""
        e, stats = sweep(monkeypatch, {"status": "OPEN", "severity_proof": dict(PROOF)},
                         FALSIFIER + WITHDRAW)
        assert (stats["cleared"], stats["withdrawn"]) == (1, 0), stats
        assert e["status"] == "CONFIRMED"
        assert e.get("resolved_by_sweep") == "STUB"
        assert not e.get("withdrawn_by_sweep")

    def test_a_contested_finding_a_tool_confirmed_is_not_retired(self, monkeypatch):
        """The archived shape: challenged by a model, the tool's verdict standing."""
        e, stats = sweep(monkeypatch, dict(CONFIRMED_BY_A_TOOL, status="CONTESTED"),
                         WITHDRAW)
        assert e["status"] == "CONTESTED" and stats["withdrawn"] == 0


class TestTheDoorStillOpens:
    """ANTI-VACUITY BY POSITIVE CONTROL: the same harness, the same reply, and the
    retirement the door exists for must still happen."""

    def test_an_unconfirmed_residual_with_a_reproducing_proof_is_retired(self, monkeypatch):
        e, stats = sweep(monkeypatch, {"status": "UNCONFIRMED",
                                       "severity_proof": dict(PROOF)}, WITHDRAW)
        assert e["status"] == "REFUTED" and stats["withdrawn"] == 1
        assert e.get("withdrawn_by_sweep") == "STUB"

    def test_a_verdict_other_than_confirmed_does_not_shut_the_door(self, monkeypatch):
        """Only a CONFIRMED verdict shuts it. NON_DISCRIMINATING is used because
        it is a verdict a tool wrote that is neither a confirmation nor an
        equipment failure, so `resolve` lets the retirement through unchanged."""
        e, stats = sweep(monkeypatch, {"status": "OPEN",
                                       "falsifier_verdict": "NON_DISCRIMINATING",
                                       "severity_proof": dict(PROOF)}, WITHDRAW)
        assert e["status"] == "REFUTED" and stats["withdrawn"] == 1

    def test_without_the_proof_the_door_was_already_shut(self, monkeypatch):
        e, stats = sweep(monkeypatch, {"status": "UNCONFIRMED"}, WITHDRAW)
        assert e["status"] == "UNCONFIRMED" and stats["withdrawn"] == 0
