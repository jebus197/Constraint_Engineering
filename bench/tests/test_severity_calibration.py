"""Severity calibration — over-production bounding (gated, 2026-06-10).

A recurring failure mode: a real-but-LATENT defect (genuine, but it requires a
trigger absent from the actual usage contract) gets rated severity >= 0.7 and
perpetually re-blocks convergence / piles up in HIL. Severity calibration lowers
such an over-rated-but-genuine finding's EFFECTIVE severity just below the
critical threshold so it stops blocking — WITHOUT deleting it. The finding stays
in the registry with its original severity and the calibration reason recorded.

Criterion (conservative, principled): a finding is demoted iff it is
  (1) currently critical (severity >= 0.7), AND
  (2) a REAL defect by independent demonstration (falsifier_verdict == CONFIRMED),
      AND
  (3) explicitly flagged latent/conditional (entry["latent"] truthy), AND
  (4) NOT in a never-demote category (safety / core / security / data_loss).
Anything failing (2)-(4) is NEVER demoted.

NOTE: the mechanism is INERT without an upstream producer that tags entries
`latent`/`finding_category` — by design (fail-safe). These tests set those tags
directly to exercise the demotion path.
"""

from __future__ import annotations

import os
import sys

_project_root = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from bench.dm._types import Finding
from bench.reference_runner_v3 import (
    severity_is_proven,
    CRITICAL_SEVERITY_THRESHOLD,
    FindingRegistry,
    RunnerConfig,
    _apply_severity_calibration,
    _check_gamma_alt_convergence,
    _is_demotion_eligible,
)


def _make_finding(**kwargs) -> Finding:
    defaults = dict(
        finding_id="f1",
        model_id="CC2",
        round_idx=0,
        flaw_class=2,
        severity=0.85,  # critical: >= 0.7
        abstraction_index=0.5,
        description="Test finding",
    )
    defaults.update(kwargs)
    return Finding(**defaults)


def _cfg(**overrides) -> RunnerConfig:
    cfg = RunnerConfig(
        experiment_name="sev-calib",
        models=["CC2", "Codex", "Gemini", "DeepSeek", "ChatGPT"],
        gamma_alt_consecutive_zero_crit=3,
        gamma_alt_earliest_round=3,
    )
    for k, v in overrides.items():
        setattr(cfg, k, v)
    return cfg


def _register_critical(reg, *, fid, sev, open_round, model="CC2"):
    return reg.register(
        _make_finding(finding_id=fid, severity=sev, round_idx=open_round),
        model,
    )


def _mark(reg, cid, **flags):
    """Stamp the flags that make an entry demotion-eligible.

    UPDATED 2026-09-07, founder ruling of 2026-09-06 ("there are no votes in
    CDSFL"): a severity that cannot be recomputed from its own stated inputs may
    no longer buy a demotion, because demotion is the one place the number makes
    the gate LOOSER -- it lifts a blocking critical out of the count. These tests
    are about whether the calibration sweep FIRES, not about the proof rule, so
    the default entry now carries a severity that reproduces. A test that wants
    the unproven case passes severity_proof explicitly; the unproven behaviour is
    asserted directly in test_severity_proof_2026-09-07.py.
    """
    flags.setdefault("severity_proof",
                     {"status": "PASS", "model_rk": 0.31, "recomputed_rk": 0.31})
    reg.entries[cid].update(flags)


# ── Gate OFF — byte-identical (mutates nothing) ──────────────────────────────


class TestGateOffByteIdentical:
    def test_disabled_returns_zero_and_mutates_nothing(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="f1", sev=0.85, open_round=1)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              finding_category="performance", status="CONFIRMED")
        before = dict(reg.entries[cid])
        cfg = _cfg(severity_calibration_enabled=False)
        n = _apply_severity_calibration(reg, cfg, round_idx=6)
        assert n == 0
        assert reg.entries[cid] == before
        assert reg.entries[cid]["severity"] == 0.85
        assert "severity_calibrated" not in reg.entries[cid]

    def test_disabled_default_config_is_off(self):
        cfg = RunnerConfig(experiment_name="x", models=["CC2"])
        assert cfg.severity_calibration_enabled is False
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="f1", sev=0.9, open_round=1)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              status="CONFIRMED")
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 0
        assert reg.entries[cid]["severity"] == 0.9


# ── Eligibility criterion ────────────────────────────────────────────────────


class TestEligibilityCriterion:
    def _eligible_entry(self):
        return {
            "severity": 0.85,
            "falsifier_verdict": "CONFIRMED",
            "latent": True,
            "finding_category": "performance",
            "status": "CONFIRMED",
        }

    def test_fully_eligible(self):
        assert _is_demotion_eligible(self._eligible_entry()) is True

    def test_non_critical_not_eligible(self):
        e = self._eligible_entry(); e["severity"] = 0.5
        assert _is_demotion_eligible(e) is False

    def test_not_confirmed_not_eligible(self):
        for verdict in ("", "REFUTED", "ERROR", "UNTOOLABLE", "CHALLENGE"):
            e = self._eligible_entry(); e["falsifier_verdict"] = verdict
            assert _is_demotion_eligible(e) is False, verdict

    def test_not_latent_not_eligible(self):
        for latent in (False, None, 0, ""):
            e = self._eligible_entry(); e["latent"] = latent
            assert _is_demotion_eligible(e) is False

    def test_never_demote_categories(self):
        for cat in ("safety", "Safety", "core", "core_functionality",
                    "security", "data_loss", "DATA_LOSS"):
            e = self._eligible_entry(); e["finding_category"] = cat
            assert _is_demotion_eligible(e) is False, cat

    def test_threshold_boundary_is_critical(self):
        e = self._eligible_entry(); e["severity"] = CRITICAL_SEVERITY_THRESHOLD
        assert _is_demotion_eligible(e) is True


# ── Demotion mechanics — retained, recorded, drops out of counts ─────────────


class TestDemotionRetainsAndRecords:
    def test_real_but_latent_demoted_and_retained(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="latent_crit", sev=0.85, open_round=1)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              finding_category="performance", status="CONFIRMED")
        cfg = _cfg(severity_calibration_enabled=True, severity_calibration_floor=0.69)
        n = _apply_severity_calibration(reg, cfg, round_idx=6)
        assert n == 1
        e = reg.entries[cid]
        assert cid in reg.entries
        assert e["severity"] == 0.69 and e["severity"] < CRITICAL_SEVERITY_THRESHOLD
        assert e["severity_calibrated"] is True
        assert e["severity_original"] == 0.85
        assert "LATENT" in e["calibration_reason"]
        assert e["calibration_round"] == 6

    def test_a_proven_demotion_retains_the_finding_and_clears_the_fail_safe(self):
        """CONTRACT CHANGED 2026-09-06, founder ruling 23.

        The retention half of this test is unchanged and still matters: a demoted
        finding is KEPT, with its original severity and a reason recorded. What
        changed is the second half. Demoting a number no longer clears the A4
        block, because A4 no longer reads that number. A verdict from a tool does.

        Note what this entry looks like: it carries falsifier_verdict CONFIRMED but
        no falsifier_code, so no tool ever actually ran on it. Under the old rule a
        severity demotion was enough to let the loop close around it. That is the
        gap ruling 23 shuts.
        """
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="latent_crit", sev=0.9, open_round=4)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              finding_category="robustness", status="UNCONFIRMED")
        assert reg.unverified_critical_count() == 1
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 1
        # RESTORED 2026-10-06. This asserted == 1 ("the model vote is back") under
        # the 2026-09-06 removal the founder rejected the same day and has now
        # rejected again. A PROVEN demotion is not a vote: `_apply_severity_
        # calibration` will not demote an entry whose severity carries no worked
        # proof, so reaching this line at all means the number reproduced from the
        # model's own stated inputs. `test_an_unproven_demotion_cannot_clear_the_
        # fail_safe` holds the other half.
        assert reg.unverified_critical_count() == 0, (
            "a PROVEN sub-critical demotion did not clear the A4 fail-safe, so the "
            "severity test is not reaching the counter")
        assert cid in reg.entries          # retention is unchanged
        assert reg.entries[cid]["severity_original"] == 0.9

    def test_idempotent_re_sweep_does_not_double_lower(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="latent_crit", sev=0.85, open_round=1)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              finding_category="performance", status="CONFIRMED")
        cfg = _cfg(severity_calibration_enabled=True)
        n1 = _apply_severity_calibration(reg, cfg, round_idx=6)
        sev1 = reg.entries[cid]["severity"]
        n2 = _apply_severity_calibration(reg, cfg, round_idx=7)
        assert n1 == 1 and n2 == 0
        assert reg.entries[cid]["severity"] == sev1
        assert reg.entries[cid]["severity_original"] == 0.85

    def test_floor_clamped_below_threshold_even_if_misconfigured(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="latent_crit", sev=0.95, open_round=1)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              status="CONFIRMED")
        cfg = _cfg(severity_calibration_enabled=True, severity_calibration_floor=0.80)
        _apply_severity_calibration(reg, cfg, round_idx=6)
        assert reg.entries[cid]["severity"] < CRITICAL_SEVERITY_THRESHOLD


# ── Safety / core / unproven are NOT demoted ─────────────────────────────────


class TestNeverDemoted:
    def test_safety_finding_not_demoted(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="safety_crit", sev=0.9, open_round=4)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              finding_category="safety", status="UNCONFIRMED")
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 0
        assert reg.entries[cid]["severity"] == 0.9
        assert reg.unverified_critical_count() == 1

    def test_unconfirmed_latent_critical_not_demoted(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="unproven", sev=0.9, open_round=4)
        _mark(reg, cid, falsifier_verdict="REFUTED", latent=True,
              finding_category="performance", status="UNCONFIRMED")
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 0
        assert reg.entries[cid]["severity"] == 0.9

    def test_terminal_entries_skipped(self):
        reg = FindingRegistry()
        for i, st in enumerate(("MERGED", "CLOSED", "DUPLICATE", "REFUTED")):
            cid = _register_critical(reg, fid=f"term{i}", sev=0.9, open_round=1)
            _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
                  finding_category="performance", status=st)
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 0
        for e in reg.entries.values():
            assert e["severity"] == 0.9


# ── End-to-end: demotion unblocks the gate the registry would have A4-blocked ─


class TestEndToEndUnblocksConvergence:
    def _registry_blocked_by_one_latent_critical(self):
        reg = FindingRegistry()
        cid = _register_critical(reg, fid="latent_blocker", sev=0.8, open_round=1)
        _mark(reg, cid, falsifier_verdict="CONFIRMED", latent=True,
              finding_category="performance", status="UNCONFIRMED")
        return reg, cid

    def test_before_calibration_gate_is_a4_blocked(self):
        reg, _cid = self._registry_blocked_by_one_latent_critical()
        cfg = _cfg()
        assert reg.unverified_critical_count() == 1
        converged, reason = _check_gamma_alt_convergence(
            round_idx=6, gamma=0.20, novel_critical_history=[2, 0, 0, 0, 0, 0, 0],
            cfg=cfg, unresolved_critical=reg.unverified_critical_count(),
            gamma_critical=0.61,
        )
        assert converged is False
        assert "A4 BLOCK" in reason

    def test_calibration_unblocks_convergence_when_the_severity_is_PROVEN(self):
        """CONTRACT RESTORED 2026-10-06 ON THE FOUNDER'S RULING.

        THE HISTORY MATTERS, BECAUSE THIS TEST ENCODED A REJECTED RULING FOR A
        MONTH. The severity test was removed from `unverified_critical_count` in
        commit 6c10fe4 on 2026-09-06 16:21:48 under "founder ruling 23", and this
        test was rewritten the same day to assert the post-removal behaviour. The
        founder REJECTED that removal at 22:15 THAT SAME DAY. He re-rejected it on
        2026-10-06: *"This is now at least the 3rd or 4th time I have rejected this
        change. This change is rejected. You should fix it."*

        THE OBJECTION THIS TEST CARRIED WAS REAL AND IS NOW ANSWERED BY MECHANISM,
        NOT BY OVERRULING IT. Its wording was that calibration is "a MODEL adjusting
        a MODEL's number in order to open a gate ... the same vote ruling 23
        abolished, one level down", and `no-model-voting` is a standing project
        rule. The answer is that BOTH sides now gate on `severity_is_proven`:
        `_apply_severity_calibration` refuses to demote an entry whose severity
        carries no worked proof that reproduces, and the restored test in
        `unverified_critical_count` exempts a sub-critical only when its severity is
        proven. Measured by execution against this file's own fixture: with a proof
        (status PASS, model_rk 0.31 recomputed 0.31) the demotion runs and A4 goes
        1 -> 0; with the proof stripped, 0 are demoted, severity stays 0.80 and A4
        stays 1. A model cannot open the gate by asserting a number. It can open it
        by DEMONSTRATING one, which is the repair the founder specified when he
        rejected the removal ("worked proofs instead").

        `test_an_unproven_demotion_cannot_clear_the_fail_safe` below holds that
        distinction directly, so the property this test used to protect is still
        protected — by the test that actually measures it.
        """
        reg, cid = self._registry_blocked_by_one_latent_critical()
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 1
        assert reg.entries[cid]["severity_calibrated"] is True
        assert reg.entries[cid]["severity_original"] == 0.8
        # The demotion happened on a PROVEN severity, so it DOES clear the
        # fail-safe. That is the restored contract.
        assert reg.unverified_critical_count() == 0, (
            "a PROVEN severity demotion did not clear the A4 block")

    def test_an_already_subcritical_unproven_finding_still_blocks(self):
        """THE COUNTER-LEVEL ANTI-VOTE PROPERTY, and the first version of this
        file did not test it.

        Mutation-checked and FOUND WANTING: replacing `severity_is_proven(e)` with
        a bare `_sev < CRITICAL_SEVERITY_THRESHOLD` — which reopens exactly the
        model-vote hole the old contract feared — left all 19 tests GREEN. The
        reason is that `_apply_severity_calibration` refuses to demote an unproven
        entry, so no test reached the counter with a sub-critical UNPROVEN finding.
        A finding can arrive that way without calibration touching it: the model
        simply states 0.45 and never proves it.

        So this goes straight at the counter: a sub-critical severity that the
        model merely ASSERTED must keep blocking, and only a severity it
        DEMONSTRATED may stop blocking.
        """
        reg = FindingRegistry()
        base = {
            "canonical_id": "C0001", "status": "UNCONFIRMED", "severity": 0.45,
            "verified": False, "verdicts": [], "description": "asserted, not proven",
            "source_model": "SIM", "proposed_fix": "", "open_since_round": 0,
            "last_status_change_round": 0, "computed_evidence": [],
            "routing_history": [], "falsifier_code": "", "falsifier_verdict": "",
        }
        reg.entries = {"C0001": dict(base)}
        assert severity_is_proven(reg.entries["C0001"]) is False
        assert reg.unverified_critical_count() == 1, (
            "a sub-critical severity the model only ASSERTED stopped blocking — "
            "the gate is reading the raw float, so a model can open it by naming "
            "a number it never computed")

        proven = dict(base)
        proven["severity_proof"] = {"status": "PASS", "model_rk": 0.31,
                                    "recomputed_rk": 0.31}
        reg.entries = {"C0001": proven}
        assert severity_is_proven(reg.entries["C0001"]) is True
        assert reg.unverified_critical_count() == 0, (
            "a PROVEN sub-critical still blocks, so the restored severity test is "
            "not reaching the counter at all")

    def test_an_unproven_demotion_cannot_clear_the_fail_safe(self):
        """THE HALF THE OLD CONTRACT WAS PROTECTING, held directly.

        `no-model-voting` is a standing project rule, and the test this replaced
        feared the restored severity path reopens it. It does not, and the reason is
        mechanical rather than argued: `_apply_severity_calibration` refuses to
        demote an entry whose severity carries no worked proof. Strip the proof and
        nothing moves — no demotion, no change in severity, no change in the count.
        """
        reg, cid = self._registry_blocked_by_one_latent_critical()
        reg.entries[cid].pop("severity_proof", None)
        reg.entries[cid]["severity_proof_history"] = []
        assert severity_is_proven(reg.entries[cid]) is False, (
            "the fixture still proves its severity, so this test asserts nothing")
        before = reg.unverified_critical_count()
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 0, (
            "an UNPROVEN severity was demoted — a model opened the gate by "
            "asserting a number, which is the vote this rule forbids")
        assert reg.entries[cid]["severity"] == 0.8
        assert reg.unverified_critical_count() == before == 1

    def test_a_tool_verdict_clears_what_calibration_cannot(self):
        reg, cid = self._registry_blocked_by_one_latent_critical()
        reg.entries[cid]["falsifier_code"] = "assert True"
        reg.entries[cid]["falsifier_verdict"] = "CONFIRMED"
        assert reg.unverified_critical_count() == 0

    def _retired_after_calibration_gate_converges(self):
        reg, cid = self._registry_blocked_by_one_latent_critical()
        cfg = _cfg(severity_calibration_enabled=True)
        assert _apply_severity_calibration(reg, cfg, round_idx=6) == 1
        assert reg.unverified_critical_count() == 0
        assert reg.entries[cid]["severity_calibrated"] is True
        assert reg.entries[cid]["severity_original"] == 0.8
        converged, reason = _check_gamma_alt_convergence(
            round_idx=6, gamma=0.20, novel_critical_history=[2, 0, 0, 0, 0, 0, 0],
            cfg=cfg, unresolved_critical=reg.unverified_critical_count(),
            gamma_critical=0.61,
        )
        assert converged is True
        assert "CRITICAL_QUIESCENCE_CONVERGED" in reason


# ─────────────────────────────────────────────────────────────────────────────
# ★ HOW MANY ARCHIVED ENTRIES THIS DOOR ACTUALLY REACHES. Added 2026-12-12.
#
# MATERIAL-IMPACT: DIRECTED -- his ruling of 2026-12-12 on entry B143 THE
# APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED, recommendation R1.
#
# ★ WHY IT IS HERE, AND IT IS A CORRECTION OF MY OWN REPORT TO HIM. R1 proposes
# repointing `severity_is_proven` so the proof must be ABOUT the number it
# licenses. I put a SPLIT to him -- repoint this demotion door first because it
# "loses 133 of 133 = 1.000000 and so admits nothing that was ever right" -- and
# he approved it. The figure was a partition by SEVERITY BAND mislabelled as a
# partition by DOOR, and the arithmetic closed (133 + 422 = 555) which is exactly
# why it read as sound.
#
# THE TRUTH, measured by CALLING `_is_demotion_eligible` rather than
# reconstructing its 4 conditions: over the 652 archived PASS/WARN entries,
# severity at or above the cut holds for 133, `falsifier_verdict == CONFIRMED`
# for 485, and `latent` for 8 -- the conjunction for 0. This door's archived
# population is 0, which is this file's own opening NOTE ("the mechanism is INERT
# without an upstream producer that tags entries latent") turned into a number.
#
# AND THE 133 IS A NO-OP POPULATION RATHER THAN A FREE WIN: for an entry at or
# above the cut, the release door's branch requires `_sev < CUT` and the
# withdrawal door's first disjunct is `severity >= CUT`, so both decide
# identically whether the proof holds or not.
#
# SO R1 REDUCES TO 1 DECISION OVER THE 519 SUB-CRITICAL ENTRIES, of which 422
# lose the licence -- and that half is still his. Nothing was repointed.
#
# Producer: `scripts/which_door_does_the_proof_licence_2026-12-12.py`, EXECUTED
# below rather than merely named, because a mention is not a run.
# ─────────────────────────────────────────────────────────────────────────────

def _door_producer():
    import importlib.util as _ilu
    import pathlib as _pl
    repo = _pl.Path(__file__).resolve().parents[2]
    path = repo / "scripts" / "which_door_does_the_proof_licence_2026-12-12.py"
    assert path.is_file(), f"the door producer is missing: {path}"
    spec = _ilu.spec_from_file_location("door_prod_2026_12_12", path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestWhichEntriesThisDoorReaches:
    """The demotion door's reach, EXECUTED over the archive, not asserted."""

    def test_the_producer_runs_and_its_help_costs_nothing(self):
        """★ `--help` MUST NOT RUN THE PAYLOAD. This project burned 5 minutes and
        12 processes on a fork bomb caused by exactly that, on 2026-12-12."""
        import subprocess
        import sys as _s
        import pathlib as _pl
        repo = _pl.Path(__file__).resolve().parents[2]
        r = subprocess.run(
            [_s.executable, str(repo / "scripts" / "which_door_does_the_proof_licence_2026-12-12.py"),
             "--help"], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, f"--help exited {r.returncode}: {r.stderr[-300:]}"
        assert "usage" in r.stdout.lower(), r.stdout[:200]
        assert "archived entries with a PASS/WARN" not in r.stdout, (
            "--help ran the measurement; a help flag must not execute the payload")

    def test_the_demotion_door_reaches_nothing_in_the_archive(self):
        """CALLED, not reconstructed: the live eligibility predicate over the archive.

        A FLOOR of 0 rather than an exact pin on the conjunction's inputs, because
        the archive GROWS -- an exact pin on 652 or on 8 would fail with the next
        run, which is the drift this project has fixed repeatedly. What is pinned
        is the STRUCTURAL claim: this door reaches 0 archived entries, so
        repointing it alone changes 0 archived decisions.
        """
        from bench.reference_runner_v3 import _is_demotion_eligible
        prod = _door_producer()
        rows = prod.archived_entries()
        if not rows:
            import pytest as _pt
            _pt.skip("no archived R_k proofs on this machine")
        terminal = {"MERGED", "CLOSED", "DUPLICATE", "REFUTED"}
        eligible = [e for e in rows
                    if e.get("status") not in terminal and _is_demotion_eligible(e)]
        assert len(eligible) == 0, (
            f"{len(eligible)} archived entries are now demotion-eligible, where 0 "
            f"were on 2026-12-12. That is a CHANGE IN THE WORLD, not a broken "
            f"test: an upstream tagger now sets `latent`, so R1's demotion half "
            f"has acquired a population and the split put to him on 2026-12-12 "
            f"must be re-measured before it is decided.")

    def test_the_proof_is_not_even_read_for_a_critical_entry(self):
        """★ THE NO-OP PROPERTY, driven at both doors rather than read off the source.

        This is the half that refuted my own recommendation, so it is pinned: if
        it ever stops holding, the 133 stops being a no-op population and the
        split becomes a real choice again.
        """
        from bench.reference_runner_v3 import (CRITICAL_SEVERITY_THRESHOLD as CUT,
                                               effective_severity, severity_is_proven)

        def _e(sev, proven):
            e = {"severity": sev, "falsifier_code": "x", "falsifier_verdict": "CONFIRMED"}
            if proven:
                e["severity_proof"] = {"status": "PASS", "recomputed_rk": 0.1}
            return e

        crit = CUT + 0.2
        # SITE A, the release branch's own condition
        a_proven = effective_severity(_e(crit, True)) < CUT and severity_is_proven(_e(crit, True))
        a_unproven = effective_severity(_e(crit, False)) < CUT and severity_is_proven(_e(crit, False))
        assert a_proven == a_unproven is False, (
            "the release branch now distinguishes a proven from an unproven CRITICAL "
            "entry; the 133 is no longer a no-op population")
        # SITE B, the withdrawal block's own condition
        b_proven = (crit >= CUT or not severity_is_proven(_e(crit, True)))
        b_unproven = (crit >= CUT or not severity_is_proven(_e(crit, False)))
        assert b_proven is b_unproven is True, (
            "the withdrawal door now distinguishes a proven from an unproven "
            "CRITICAL entry; the 133 is no longer a no-op population")
        # ANTI-VACUITY: the proof MUST matter for a SUB-critical entry, or this
        # test would pass against a predicate that reads nothing at all.
        sub = CUT - 0.2
        s_proven = effective_severity(_e(sub, True)) < CUT and severity_is_proven(_e(sub, True))
        s_unproven = effective_severity(_e(sub, False)) < CUT and severity_is_proven(_e(sub, False))
        assert s_proven is True and s_unproven is False, (
            "the proof does not decide for a SUB-CRITICAL entry either, so this "
            "test is vacuous and the whole R1 measurement rests on nothing")

    def test_the_enclosing_gate_is_off_by_default(self):
        """Separately from the empty population: the sweep cannot fire at all today.

        `_apply_severity_calibration` returns 0 and mutates nothing unless
        `cfg.severity_calibration_enabled`. Pinned because the 2 reasons the
        repoint would move 0 decisions are INDEPENDENT, and a reader who fixes
        only one of them would wrongly conclude the door is now live.
        """
        from bench.reference_runner_v3 import RunnerConfig
        cfg = RunnerConfig()
        assert getattr(cfg, "severity_calibration_enabled", None) is False, (
            "the calibration sweep now defaults ON; R1's demotion half can fire, "
            "so the 2026-12-12 split must be re-measured before it is decided")


# ─────────────────────────────────────────────────────────────────────────────
# ★ THE LICENCE IS INERT FOR MOST ENTRIES IT REACHES. Added 2026-12-12.
#
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-12 authorising rg and a
# free panel to settle B143 THE APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED.
#
# ★ WHY IT IS HERE. Every figure put to him until 2026-12-12 counted entries whose
# PROVEN STATUS would flip under R1 -- 555 of 652, then 422 of 519. Neither is the
# number of DECISIONS that change, because at the release door the licence is
# conjoined with a falsifier condition that can make it redundant: an entry whose
# falsifier already resolved CONFIRMED does not block whether the proof holds or
# not. Measured: 126 of 519, so 296 of the 422 lose nothing at all.
#
# Producer: `scripts/does_the_proof_licence_change_any_outcome_2026-12-12.py`,
# EXECUTED below rather than named, because a mention is not a run.
# ─────────────────────────────────────────────────────────────────────────────

def _outcome_producer():
    import importlib.util as _ilu
    import pathlib as _pl
    repo = _pl.Path(__file__).resolve().parents[2]
    path = repo / "scripts" / "does_the_proof_licence_change_any_outcome_2026-12-12.py"
    assert path.is_file(), f"the outcome producer is missing: {path}"
    spec = _ilu.spec_from_file_location("outcome_prod_2026_12_12", path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestTheLicenceIsInertForMostEntries:
    """R1's consequential reach, EXECUTED over the archive."""

    def test_the_producer_runs_and_its_help_costs_nothing(self):
        import pathlib as _pl
        import subprocess
        import sys as _s
        repo = _pl.Path(__file__).resolve().parents[2]
        r = subprocess.run(
            [_s.executable,
             str(repo / "scripts"
                 / "does_the_proof_licence_change_any_outcome_2026-12-12.py"),
             "--help"], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, f"--help exited {r.returncode}: {r.stderr[-300:]}"
        assert "usage" in r.stdout.lower(), r.stdout[:200]
        assert "DECISION ACTUALLY FLIPS" not in r.stdout, (
            "--help ran the measurement; a help flag must not execute the payload")

    def test_the_flipping_set_is_a_strict_subset_of_the_losing_set(self):
        """The STRUCTURAL claim, not the counts: a flip needs the falsifier open.

        Pinned as a SUBSET relation rather than as 126 or 422, because the archive
        grows and an exact pin would fail with the next run -- the drift this
        project has repaired repeatedly. What must not change is that losing the
        licence and losing the DECISION are different populations.
        """
        from bench.reference_runner_v3 import (CRITICAL_SEVERITY_THRESHOLD as CUT,
                                               _FALSIFIER_RESOLVED_VERDICTS,
                                               effective_severity)
        prod = _door_producer()
        rows = prod.archived_entries()
        if not rows:
            import pytest as _pt
            _pt.skip("no archived R_k proofs on this machine")
        tol = prod.TOL
        loses, flips = set(), set()
        for i, e in enumerate(rows):
            gated = effective_severity(e)
            if not (gated < CUT):
                continue
            if abs(gated - e["_rk"]) > tol:
                loses.add(i)
                fc = (e.get("falsifier_code") or "").strip()
                fv = (e.get("falsifier_verdict") or "").strip().upper()
                if (not fc) or fv not in _FALSIFIER_RESOLVED_VERDICTS:
                    flips.add(i)
        assert flips <= loses, (
            "an entry whose DECISION flips but whose licence does not change is "
            "impossible under a conjunctive repoint; the predicate has moved")
        assert len(flips) < len(loses), (
            f"flips {len(flips)} == loses {len(loses)}: the falsifier conjunct no "
            f"longer makes any licence inert, so R1's consequential reach now "
            f"equals its licence reach. The figure put to him (126 of 519 against "
            f"422 losing) must be re-measured before R1 is decided.")

    def test_the_gate_number_and_the_asserted_number_agree_by_default(self):
        """Why R1 must NAME which number it compares.

        With the section 7.7 specification OFF -- the default -- the release door's
        `effective_severity` returns the asserted float, so comparing against
        either gives the same answer. With it ON the door reads `severity * V` and
        the proof is about NEITHER number. If this ever fails, R1's comparison
        target is no longer well defined by "the number the gate reads".
        """
        from bench.reference_runner_v3 import effective_severity
        prod = _door_producer()
        rows = prod.archived_entries()
        if not rows:
            import pytest as _pt
            _pt.skip("no archived R_k proofs on this machine")
        assert all(effective_severity(e) == e["_sev"] for e in rows), (
            "the section 7.7 specification is ON, so the release door no longer "
            "reads the asserted float; R1 must state which number it compares")


# ─────────────────────────────────────────────────────────────────────────────
# ★ THE LIVE-READER PRODUCER, AND ITS SELF-CHECK. Added 2026-12-13.
#
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-13, "y to all three,
# proceed", on repairing the measuring script for entry B143 THE APPENDIX'S
# SEVERITY FORMULA CANNOT BE COMPUTED.
#
# ★ WHY IT NEEDED A GUARD AT ALL. On 2026-12-13 part P1 renamed the proof
# predicate and repointed the gate's call site at the new name. The seat's
# producer went on substituting the OLD name, so it no longer reached the gate
# and reported 0 difference for every variant -- silently, in the direction that
# flatters the decision it exists to test. The figures had already been taken,
# so nothing was concluded wrongly; an hour later they would have been.
#
# The landed producer therefore REFUSES unless substituting its symbol actually
# moves the gate's answer. This asserts that refusal happens, because a guard
# that only checks the happy path cannot see a probe stop working.
# ─────────────────────────────────────────────────────────────────────────────

def _live_reader_producer():
    import importlib.util as _ilu
    import pathlib as _pl
    repo = _pl.Path(__file__).resolve().parents[2]
    path = repo / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py"
    assert path.is_file(), f"the live-reader producer is missing: {path}"
    spec = _ilu.spec_from_file_location("live_reader_2026_12_12", path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestTheLiveReaderProducerCannotMeasureNothing:
    """The producer's self-check, EXECUTED rather than described."""

    def test_the_producer_runs_and_its_help_costs_nothing(self):
        import pathlib as _pl
        import subprocess
        import sys as _s
        repo = _pl.Path(__file__).resolve().parents[2]
        r = subprocess.run(
            [_s.executable,
             str(repo / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py"),
             "--help"], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, f"--help exited {r.returncode}: {r.stderr[-300:]}"
        assert "usage" in r.stdout.lower(), r.stdout[:200]
        assert "archived registries" not in r.stdout, (
            "--help ran the measurement; a help flag must not execute the payload")

    def test_it_names_the_symbol_the_gate_ACTUALLY_calls(self):
        """`GATE_PREDICATE` must be a real attribute the gate reads.

        Driven, not read: the producer's constant is looked up on the runner
        module. If P1 is ever reverted or renamed again, this fails here rather
        than silently turning the producer into a no-op.
        """
        import bench.reference_runner_v3 as rr
        m = _live_reader_producer()
        assert callable(getattr(rr, m.GATE_PREDICATE, None)), (
            f"the producer substitutes `{m.GATE_PREDICATE}`, which is not a "
            f"callable on the runner module")

    def test_the_self_check_REFUSES_a_symbol_the_gate_does_not_read(self):
        """★ THE MUTATION THAT MATTERS: point it at the alias and it must refuse.

        `severity_is_proven` is a real, working function and the gate does NOT
        call it -- it delegates to the honest name. That is exactly the state
        that produced the silent 0 on 2026-12-13.
        """
        import pytest as _pt
        m = _live_reader_producer()
        if not m.distinct_registries():
            _pt.skip("no archived registries on this machine")
        m.GATE_PREDICATE = "severity_is_proven"
        with _pt.raises(SystemExit) as exc:
            m.measure(0.05)
        assert "REFUSING TO MEASURE" in str(exc.value), (
            f"the producer measured against a symbol the gate does not read: "
            f"{exc.value}")

    def test_the_self_check_PASSES_on_the_real_symbol_and_the_probe_moves(self):
        """And it must NOT refuse the correct symbol -- a guard that always
        refuses tests nothing either."""
        import pytest as _pt
        m = _live_reader_producer()
        regs = m.distinct_registries()
        if not regs:
            _pt.skip("no archived registries on this machine")
        import bench.reference_runner_v3 as rr
        ok, why = m.patch_reaches_the_gate(rr, regs)
        assert ok is True, f"the probe does not move the gate: {why}"
        assert "changes the blocker set in" in why, why


# ─────────────────────────────────────────────────────────────────────────────
# ★ P3 IS REACHED. Added 2026-12-13, and it is a correction of my own report.
#
# MATERIAL-IMPACT: DIRECTED.
#
# I landed `FindingRegistry.released_on_rk_proof` on 2026-12-13 and told him it
# was "applied and verified". It had 0 call sites and 0 committed tests. The
# `fable` seat caught it in the joint round and wrote a falsifier named for the
# defect; that falsifier returns FALSIFIED against the unwired tree and I
# confirmed it independently by AST before repairing.
#
# THIS IS THE GUARD THAT MAKES THE CLAIM TRUE RATHER THAN ASSERTED. It pins the
# 2 halves separately, because the defect had exactly 2 halves: a reader nobody
# called, and a reader no test named.
# ─────────────────────────────────────────────────────────────────────────────

class TestTheRkProofReleaseIsActuallyReported:
    """P3's reader: CALLED by the run, and EXECUTED by this test."""

    def test_the_round_loop_CALLS_the_reader(self):
        """★ THE HALF THAT WAS MISSING. An AST call-site count, not a grep: a
        substring is not a call, and this project has that on record."""
        import ast
        import pathlib as _pl
        repo = _pl.Path(__file__).resolve().parents[2]
        src = (repo / "bench" / "reference_runner_v3.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        calls = [n for n in ast.walk(tree)
                 if isinstance(n, ast.Call)
                 and getattr(n.func, "attr", "") == "released_on_rk_proof"]
        assert calls, (
            "`released_on_rk_proof` is called by nothing, so the R_k-proof "
            "release is silent in every round again. That is the exact defect "
            "of 2026-12-13: an addition nothing reaches.")

    def test_the_reader_RETURNS_the_entries_the_gate_dropped(self):
        """And it must not be vacuous: on a registry where the door fires, it
        names what the blocker count dropped."""
        from bench.reference_runner_v3 import (CRITICAL_SEVERITY_THRESHOLD as CUT,
                                               FindingRegistry)
        reg = FindingRegistry.__new__(FindingRegistry)
        reg.__dict__.update({"entries": {
            "C0001": {"status": "UNCONFIRMED", "severity": CUT - 0.2,
                      "severity_proof": {"status": "PASS", "recomputed_rk": 0.3},
                      "falsifier_code": "", "falsifier_verdict": ""},
            "C0002": {"status": "UNCONFIRMED", "severity": CUT + 0.2,
                      "severity_proof": {"status": "PASS", "recomputed_rk": 0.3},
                      "falsifier_code": "", "falsifier_verdict": ""},
        }})
        released = reg.released_on_rk_proof()
        assert "C0001" in released, (
            f"the sub-critical proven entry was dropped by the gate and is NOT "
            f"named by the reader: {released}")
        assert "C0002" not in released, (
            "a CRITICAL entry was named: it never held this licence, so naming "
            "it would over-report")

    def test_the_reader_CHANGES_NO_BLOCKER_DECISION(self):
        """P3 reports; it must never gate. If this fails, P3 has grown teeth."""
        from bench.reference_runner_v3 import (CRITICAL_SEVERITY_THRESHOLD as CUT,
                                               FindingRegistry)
        payload = {"entries": {
            "C0001": {"status": "UNCONFIRMED", "severity": CUT - 0.2,
                      "severity_proof": {"status": "PASS", "recomputed_rk": 0.3},
                      "falsifier_code": "", "falsifier_verdict": ""},
        }}
        a = FindingRegistry.__new__(FindingRegistry); a.__dict__.update(payload)
        before = list(a.blocking_entry_ids())
        a.released_on_rk_proof()
        after = list(a.blocking_entry_ids())
        assert before == after, (
            f"calling the reader changed the blocker set: {before} -> {after}")
