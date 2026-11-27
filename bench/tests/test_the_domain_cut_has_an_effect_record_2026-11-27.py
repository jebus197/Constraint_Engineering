"""THE DOMAIN CUT MUST BE WITNESSED BY AN EFFECT RECORD, NOT BY ITS SWITCH.

WHY THIS EXISTS, AND IT IS A CONSEQUENCE OF THE FIX THE NIGHT BEFORE. Entry
B279 made `domain_cut_enforced` a real `RunnerConfig` field, closing a dead
switch the free `cc2` seat found. The closing 362-guard board then refused the
batch: `bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py` requires
EVERY boolean config field to carry a reasoned MODE or CHOICE judgement, and
requires the classifier's MODE set to EQUAL the detector's `MODES`. So adding
the field three steps away broke a guard that had nothing to do with it --
`a_new_entry_fails_33_guards_away`, for the 2nd time in 2 nights.

THE FORK, AND WHY THE EXPENSIVE SIDE WAS TAKEN. `CHOICE` needs one line of
prose and nothing else. `MODE` forces an entry in
`bench/runner_mode_detection.py:MODES`, a soundness annotation checked against
the runner's own syntax tree, and -- because
`test_the_unsound_set_is_named_and_not_silently_empty` pins the unsound set as
EMPTY -- a real effect record the runner writes. CHOICE was refused because it
is FALSE. The classifier's own definition of CHOICE is that "there is no fact
in the run that could contradict it", and the run records the 3 cuts it
resolved, so `cut_live == cut_domain` contradicts a declared False outright.
Worse, CHOICE asserts there is nothing to detect, and the thing to detect is
precisely the silent downgrade the field was added to prevent: a chemistry run
with enforcement off uses 0.7 where the domain declares 0.8. Taking the cheap
side would have re-created the dead switch under a label saying no detector was
owed -- `an_entrys_options_are_ranked_and_the_lower_one_costs`.

WHAT IS PROVED RATHER THAN ASSUMED. The straddle predicate
`(s >= lo) != (s >= hi)` is equivalent to `lo <= s < hi` for all `lo <= hi`: z3
returns UNSAT for a counterexample, UNSAT for a straddle at `lo == hi`, and SAT
at `lo < hi`, and an exact-rational sweep of 4,913 triples in SymPy returns 0
disagreements. The `lo == hi` result is load-bearing: it is WHY the detector
answers UNDECIDABLE when the 2 cuts coincide. Nothing could straddle, so no
observation could distinguish enforcement from its absence. `software` is the
default domain and resolves to 0.7, so every software run is that case -- which
makes the UNDECIDABLE branch the common path, not an edge, and a test that only
exercised a differing domain would miss it.

THE BOUNDARY, STATED. `_domain_cut_effect` is EXTRACTED so this file can CALL
it, on the explicit precedent of `_severity_spec_effect` -- 6 inline lines that
had NEVER ONCE COMPUTED because they iterated a dict and got strings, with the
exception swallowed into the report. The 4-line WRITE SITE inside
`run_experiment` cannot be reached without a live dispatch, so its correctness
is established here by EXECUTING THE SAME EXPRESSIONS IN THE SAME ORDER --
`wire_module_mirrors`, then the 2 `_resolve_run_cut` calls, then the module
threshold -- and feeding the result through the real detector. That compares
producer and consumer by execution rather than by reading either one.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from bench.runner_mode_detection import (  # noqa: E402
    AGREE, MODES, SOUND, UNDECIDABLE, disagreements, reconcile,
)

#: A domain whose declared cut must DIFFER from the default, or everything
#: below is vacuous. Asserted, never assumed.
DIVERGENT_DOMAIN = "chemistry"


@pytest.fixture(scope="module")
def runner():
    import bench.reference_runner_v3 as r
    return r


@pytest.fixture
def threshold_restored(runner):
    """Capture and restore the REAL value, in teardown.

    `wire_module_mirrors` assigns module globals, so a test that calls it leaks
    into the rest of the session. Restoring by calling it again with a fresh
    config is itself a mutation and assumes the default still yields what the
    session started with -- `a_restore_is_itself_a_mutation`.
    """
    before = (runner.CRITICAL_SEVERITY_THRESHOLD,
              runner.CRITICAL_SEVERITY_PROVENANCE)
    yield before[0]
    (runner.CRITICAL_SEVERITY_THRESHOLD,
     runner.CRITICAL_SEVERITY_PROVENANCE) = before


# ── Preconditions: refuse to run vacuously ───────────────────────────────────

def test_the_chosen_domain_really_diverges_from_the_default(runner):
    """Without this, every assertion below passes for the wrong reason."""
    dom, _, declared = runner._resolve_run_cut(DIVERGENT_DOMAIN)
    dflt, _, _ = runner._resolve_run_cut(runner.DEFAULT_SEVERITY_DOMAIN)
    assert declared is True, (
        f"{DIVERGENT_DOMAIN!r} no longer DECLARES a cut, so this file tests a "
        f"fallback rather than enforcement -- pick another domain")
    assert dom != dflt, (
        f"{DIVERGENT_DOMAIN!r} resolves to {dom} and the default domain "
        f"{runner.DEFAULT_SEVERITY_DOMAIN!r} to {dflt}. With the cuts equal "
        f"NOTHING can straddle (z3: unsat at lo == hi), so enforcement is "
        f"undetectable and this whole file would assert nothing")


def test_the_mode_is_registered_as_sound_with_an_effect_artefact():
    got = [m for m in MODES if m.name == "domain_cut_enforced"]
    assert got, "domain_cut_enforced is not in MODES -- the detector is unwired"
    m = got[0]
    assert m.soundness == SOUND, f"annotated {m.soundness}, expected SOUND"
    assert m.artefact == "mode_effects", (
        f"artefact is {m.artefact!r}; it must be the effect record, never the "
        f"restated flag `critical_severity_domain_cut_enforced`")


# ── The producer, CALLED ─────────────────────────────────────────────────────

class TestTheEffectRecordIsComputed:

    def test_the_straddle_count_is_the_half_open_interval(self, runner):
        """Severities either side of, and between, the 2 cuts.

        0.65 is below both, 0.85 is above both, 0.70 and 0.75 lie in [0.7, 0.8)
        and so are CRITICAL under the default and not under the domain cut.
        """
        entries = [{"severity": s} for s in (0.65, 0.70, 0.75, 0.85)]
        got = runner._domain_cut_effect(entries, 0.8, 0.8, 0.7)
        assert got["scored_findings"] == 4
        assert got["straddling_findings"] == 2, (
            f"expected the 2 severities in [0.7, 0.8) to straddle, got {got}")
        assert got["cut_live"] == 0.8
        assert got["cut_domain"] == 0.8
        assert got["cut_default"] == 0.7

    def test_the_cut_order_does_not_matter(self, runner):
        """`sorted` makes the interval well-formed either way round."""
        a = runner._domain_cut_effect([{"severity": 0.75}], 0.8, 0.8, 0.7)
        b = runner._domain_cut_effect([{"severity": 0.75}], 0.7, 0.7, 0.8)
        assert a["straddling_findings"] == b["straddling_findings"] == 1

    def test_coincident_cuts_straddle_nothing(self, runner):
        """The z3 result, executed: at lo == hi no finding can straddle."""
        entries = [{"severity": s} for s in (0.0, 0.5, 0.7, 0.9, 1.0)]
        got = runner._domain_cut_effect(entries, 0.7, 0.7, 0.7)
        assert got["straddling_findings"] == 0
        assert got["scored_findings"] == 5

    def test_either_container_shape_is_accepted(self, runner):
        """A dict keyed by finding id is what broke `_severity_spec_effect`."""
        rows = [{"severity": 0.75}, {"severity": 0.65}]
        as_list = runner._domain_cut_effect(rows, 0.8, 0.8, 0.7)
        as_dict = runner._domain_cut_effect({"f1": rows[0], "f2": rows[1]},
                                            0.8, 0.8, 0.7)
        assert as_list == as_dict, (
            f"the dict shape gave {as_dict} and the sequence {as_list}; an "
            f"assumption about this shape is exactly what made the sibling "
            f"effect function raise on every run of its existence")

    def test_an_unscorable_entry_is_skipped_not_counted_as_zero(self, runner):
        """A severity that could not be computed is not a severity of 0.0."""
        got = runner._domain_cut_effect(
            [{"severity": 0.75}, {"severity": "not a number"}, "a bare string"],
            0.8, 0.8, 0.7)
        assert got["scored_findings"] == 1, (
            f"expected only the scorable entry to count, got {got}")
        assert got["straddling_findings"] == 1

    def test_it_calls_rather_than_reads_the_asserted_number(self, runner):
        """The gate decides on `effective_severity`, not `entry["severity"]`.

        With the specification ON a REFUTED finding is annihilated, so its
        effective severity is 0.0 while its stored field still reads 0.75.
        Reading the stored field would count a straddle the gate never saw.
        """
        entry = {"severity": 0.75, "falsifier_verdict": "REFUTED"}
        before = runner._SEVERITY_SPEC["on"]
        try:
            runner._SEVERITY_SPEC["on"] = True
            if runner.effective_severity(entry) != 0.0:
                pytest.skip("the specification no longer annihilates a refuted "
                            "finding; this test's premise has moved")
            got = runner._domain_cut_effect([entry], 0.8, 0.8, 0.7)
            assert got["straddling_findings"] == 0, (
                f"the stored 0.75 straddles [0.7, 0.8) but its EFFECTIVE "
                f"severity is 0.0, which does not. Got {got} -- the function is "
                f"reading the asserted number instead of calling")
        finally:
            runner._SEVERITY_SPEC["on"] = before


# ── The consumer, CALLED, in every direction ─────────────────────────────────

def _report(declared, live, dom, dflt, strad=1, **extra):
    rec = {"cut_live": live, "cut_domain": dom, "cut_default": dflt,
           "scored_findings": 3, "straddling_findings": strad}
    rec.update(extra)
    return {"_declared_config": {"domain_cut_enforced": declared},
            "mode_effects": {"domain_cut_enforced": rec}}


def _verdict(report):
    got = [f for f in reconcile(report) if f.mode == "domain_cut_enforced"]
    assert got, "the detector returned no finding for domain_cut_enforced"
    return got[0]


class TestTheDetectorIsTotalAndHonest:

    def test_enforced_and_declared_agree(self):
        assert _verdict(_report(True, 0.8, 0.8, 0.7)).verdict == AGREE

    def test_not_enforced_and_not_declared_agree(self):
        assert _verdict(_report(False, 0.7, 0.8, 0.7)).verdict == AGREE

    def test_a_declared_mode_that_did_not_decide_is_a_disagreement(self):
        r = _report(True, 0.7, 0.8, 0.7)
        f = _verdict(r)
        assert f.operating is False and f.verdict != AGREE
        assert [d.mode for d in disagreements(reconcile(r))] == ["domain_cut_enforced"]

    def test_an_undeclared_mode_that_did_decide_is_a_disagreement(self):
        r = _report(False, 0.8, 0.8, 0.7)
        f = _verdict(r)
        assert f.operating is True and f.verdict != AGREE
        assert [d.mode for d in disagreements(reconcile(r))] == ["domain_cut_enforced"]

    @pytest.mark.parametrize("name,report", [
        ("coincident cuts", _report(True, 0.7, 0.7, 0.7, strad=0)),
        ("a recorded error", {"_declared_config": {"domain_cut_enforced": True},
                              "mode_effects": {"domain_cut_enforced": {
                                  "error": "TypeError: x"}}}),
        ("the cut-less initial shape",
         {"_declared_config": {"domain_cut_enforced": True},
          "mode_effects": {"domain_cut_enforced": {"scored_findings": 0,
                                                   "straddling_findings": 0}}}),
        ("no record at all", {"_declared_config": {"domain_cut_enforced": True},
                              "mode_effects": {}}),
        ("a non-dict record", {"_declared_config": {"domain_cut_enforced": True},
                               "mode_effects": {"domain_cut_enforced": 1}}),
        ("an unparseable cut", _report(True, "high", 0.8, 0.7)),
        # ★ ERROR **AND** VALID CUTS TOGETHER. Without this case the `error`
        # check is UNREACHABLE: the runner writes the error onto the initial
        # cut-less slot, so a `KeyError` on `cut_live` already answers None and
        # deleting the check leaves every test green. The mutation harness
        # found exactly that. A report can still carry both -- merged,
        # hand-assembled, or written by a future site that updates the slot in
        # place -- and reading cuts out of a record flagged as failed would
        # report a measurement from a computation that did not finish.
        ("an error BESIDE valid cuts",
         _report(True, 0.8, 0.8, 0.7, error="TypeError: entries was a str")),
    ])
    def test_what_cannot_be_witnessed_is_undecidable(self, name, report):
        f = _verdict(report)
        assert f.verdict == UNDECIDABLE, (
            f"{name} gave {f.verdict}; a record that could not be computed must "
            f"not read as a measurement")
        assert disagreements(reconcile(report)) == [], (
            f"{name} manufactured a disagreement")

    def test_the_detector_never_reads_the_restated_flag(self):
        """The circular key may contradict the record without being believed.

        `critical_severity_domain_cut_enforced` is `bool(getattr(cfg, ...))` --
        a copy of the switch. It is left in the report ON PURPOSE, because B32
        keeps the declaration and the effect apart, so the detector must ignore
        it even when it is the only thing agreeing with the declaration.
        """
        r = _report(True, 0.7, 0.8, 0.7)
        r["critical_severity_domain_cut_enforced"] = True
        f = _verdict(r)
        assert f.operating is False, (
            "the detector believed the restated flag over the recorded cuts, "
            "which is the CIRCULAR defect wearing a SOUND label")


# ── Producer and consumer, compared by EXECUTION ─────────────────────────────

class TestTheWriteSiteIsCorrectByExecution:
    """The 4 lines inside `run_experiment` cannot be reached without a live
    dispatch, so the SAME expressions are executed here in the SAME order and
    the result is fed through the real detector. `execute-do-not-grep`: a guard
    asserting on that block's source text could not detect that the producer
    and the consumer disagree, because each is individually well-formed."""

    def _simulate(self, runner, cfg):
        """Exactly what the write site does, with the same calls."""
        runner.wire_module_mirrors(cfg)
        dom, _, _ = runner._resolve_run_cut(getattr(cfg, "domain", "") or "")
        dflt, _, _ = runner._resolve_run_cut(runner.DEFAULT_SEVERITY_DOMAIN)
        return runner._domain_cut_effect(
            [{"severity": 0.75}], runner.CRITICAL_SEVERITY_THRESHOLD, dom, dflt)

    def test_an_enforced_run_is_detected_as_operating(self, runner,
                                                      threshold_restored):
        cfg = runner.RunnerConfig(domain=DIVERGENT_DOMAIN,
                                  domain_cut_enforced=True)
        rec = self._simulate(runner, cfg)
        report = {"_declared_config": {"domain_cut_enforced": True},
                  "mode_effects": {"domain_cut_enforced": rec}}
        f = _verdict(report)
        assert rec["cut_live"] == rec["cut_domain"], rec
        assert f.verdict == AGREE, (
            f"a REAL enforced config produced {rec} and the detector said "
            f"{f.verdict}; the producer and the consumer disagree")

    def test_an_unenforced_run_is_detected_as_not_operating(self, runner,
                                                            threshold_restored):
        cfg = runner.RunnerConfig(domain=DIVERGENT_DOMAIN)
        rec = self._simulate(runner, cfg)
        report = {"_declared_config": {"domain_cut_enforced": False},
                  "mode_effects": {"domain_cut_enforced": rec}}
        f = _verdict(report)
        assert rec["cut_live"] == rec["cut_default"] != rec["cut_domain"], rec
        assert f.verdict == AGREE, (
            f"a REAL default config produced {rec} and the detector said "
            f"{f.verdict}")

    def test_the_default_domain_is_honestly_undecidable(self, runner,
                                                        threshold_restored):
        """The common case, and the one a differing-domain test would miss."""
        cfg = runner.RunnerConfig(domain=runner.DEFAULT_SEVERITY_DOMAIN,
                                  domain_cut_enforced=True)
        rec = self._simulate(runner, cfg)
        report = {"_declared_config": {"domain_cut_enforced": True},
                  "mode_effects": {"domain_cut_enforced": rec}}
        assert rec["cut_domain"] == rec["cut_default"], rec
        assert _verdict(report).verdict == UNDECIDABLE, (
            "a run on the default domain was reported as witnessed; the 2 cuts "
            "coincide, so nothing could straddle and nothing was observed")
