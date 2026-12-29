#!/usr/bin/env python3
"""When a human-review stop is WARRANTED, and why -- entry B27.

HIS DESIGN, 2026-10-11, verbatim:

    "A human review stop anywhere in the run should only be triggered if there is
    substantial evidence that a an experimental run is unlikely to converge under
    the given conditions and with the available resources. This includes all the
    factors that might influence this outcome, including mechanical errors, number
    of rounds in any given experiment, available compute resources etc."

WHAT WAS THERE BEFORE. Both call sites in `bench/reference_runner_v3.py` fired on
`cfg.hil_review` ALONE -- a flag, consulted with no evidence whatsoever. Enabling
the facility therefore halted EVERY round, which is what entry C9 established
turns 1 autonomous run into N sequential sessions and destroys the very
autonomous-convergence measurement the run exists to produce. That is why the
facility has been off in every shipped config and why 0 archived runs have ever
paused: as built it was unusable, so it was never used.

WHY A CONJUNCTION RATHER THAN A SET OF THRESHOLDS. A stop that interrupts a run
which was going to converge costs the whole measurement, so the expensive error is
a FALSE PAUSE, not a missed one -- the run ends by itself at `max_rounds` if
nothing fires. A disjunction over single signals ("gamma is low", "a seat failed")
over-fires on noise. So each clause below requires SEVERAL of the factors he named
to agree, and a single noisy signal cannot pause anything.

THE TWO CLAUSES, each a distinct way a run becomes unlikely to converge:

  STALLED_AND_OUT_OF_ROOM -- the run is making no convergence progress and does
      not have the room left to make it. Requires: past the earliest round at
      which convergence is even assessable, a substantial share of the round
      budget already spent, the convergence measure still short of its threshold,
      no meaningful improvement across the recent window, AND the observed rate of
      improvement unable to close the remaining gap in the rounds or wall clock
      that remain. This is his phrase "unlikely to converge UNDER THE GIVEN
      CONDITIONS AND WITH THE AVAILABLE RESOURCES" read literally: convergence and
      resources are one joint judgement, not two separate alarms. A run in which
      nothing critical was found has no curve, and its 0.0 is no lack of progress:
      it is not stalled (2026-12-24; what that changes, over every course of 6
      rounds: experimental_notes/evidence/archive_counts_2026-12-24/every_course.py).

  MECHANICALLY_BROKEN -- the run's findings are dominated by mechanical faults
      rather than substantive ones. More rounds cannot help a run whose output is
      mostly its own malfunction, which is the distinct case his "mechanical
      errors" names. Requires enough findings for a share to mean anything, so a
      single fault in a single finding cannot fire it.

THE THRESHOLDS ARE DEFAULTS, AND THEY ARE UNMEASURED. No run has ever paused, so
there is no archive of pauses against which to calibrate "substantial". Rather
than present a chosen number as if it were derived, every threshold is a named
field with a stated default, `thresholds_are_calibrated` is False, and
`Verdict.caveat` says so in any report that records a pause. When runs exist that
either paused or burned to `max_rounds`, the defaults can be fitted to them and
that flag flipped by measurement. Until then a reader is told the number is a
judgement.

This module DECIDES. It is called by both call sites and it returns the reasons,
so the report records WHY a stop fired and a reader can tell a principled
interruption from an arbitrary one.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

#: Fraction of the round budget that must be spent before a stall can be called.
#: Below this the run has not had a fair chance and "no progress yet" is normal.
DEFAULT_MIN_ROUND_FRACTION = 0.5

#: Improvement in the convergence measure, per round across the recent window,
#: at or below which the run counts as making no meaningful progress.
DEFAULT_STALL_EPSILON = 0.01

#: How many recent rounds the progress window spans. Fewer than 2 gammas cannot
#: show a trend at all, so this is the floor as well as the default.
DEFAULT_WINDOW = 3

#: Share of findings that must be mechanical faults before the run counts as
#: broken rather than slow, with a floor on the denominator.
DEFAULT_MECHANICAL_SHARE = 0.5
DEFAULT_MECHANICAL_MIN_FINDINGS = 6


@dataclass(frozen=True)
class Thresholds:
    """Every number this decision depends on, in one place, all overridable."""
    min_round_fraction: float = DEFAULT_MIN_ROUND_FRACTION
    stall_epsilon: float = DEFAULT_STALL_EPSILON
    window: int = DEFAULT_WINDOW
    mechanical_share: float = DEFAULT_MECHANICAL_SHARE
    mechanical_min_findings: int = DEFAULT_MECHANICAL_MIN_FINDINGS
    #: False until fitted to runs that actually paused or burned out. Never set
    #: this True from a judgement; set it from a measurement and say which.
    calibrated: bool = False


@dataclass(frozen=True)
class RunEvidence:
    """What the runner knows at a candidate stop. Every field is already to hand."""
    round_idx: int
    max_rounds: int
    gamma_critical: float
    gamma_critical_threshold: float
    earliest_round: int = 3
    #: ★ THE CRITICAL SERIES, per completed round, OLDEST FIRST -- NOT the
    #: all-findings gamma. Every recorded convergence in the archive names the
    #: critical measure: STATE_CONVERGED, CRITICAL_QUIESCENCE_CONVERGED and
    #: HARDENED_CONVERGED all decide on gamma_critical. Measured 2026-10-17:
    #: feeding the all-findings series instead produced 2 false pauses out of 28
    #: converged runs, because exp44's all-findings gamma sat flat while its
    #: critical gamma climbed 0.1803 -> 0.4316 on the way to converging at round
    #: 12. The fields carry `critical` in their names so that substitution cannot
    #: be made silently. May be shorter than round_idx after a resume; the window
    #: adapts.
    gamma_critical_history: tuple[float, ...] = ()
    mechanical_faults: int = 0
    total_findings: int = 0
    elapsed_s: float = 0.0
    wall_clock_cap_s: float = 0.0
    #: Both stop gates agreed in this round and no phase is left, so the run ends by itself.
    converged: bool = False
    #: The Claude program's own notice in this round that the plan's share is used up
    #: (`cost_ledger.plan_used_up`), or "".
    plan_used_up: str = ""
    #: The gamma gate has nothing against the run: its side is met, or nothing critical was ever
    #: found and only quiet rounds are missing. `gamma_critical` is 0.0 then too: while no
    #: critical finding has settled there is no curve, and that 0.0 is not a slope.
    gamma_side_met: bool = False

    def round_fraction(self) -> float:
        if self.max_rounds <= 0:
            return 0.0
        return min(1.0, max(0.0, self.round_idx / float(self.max_rounds)))

    def rounds_remaining(self) -> int:
        return max(0, int(self.max_rounds) - int(self.round_idx))

    def clock_fraction(self) -> Optional[float]:
        """Share of the wall-clock cap used, or None when no cap is in force."""
        if self.wall_clock_cap_s and self.wall_clock_cap_s > 0:
            return min(1.0, max(0.0, self.elapsed_s / float(self.wall_clock_cap_s)))
        return None


@dataclass(frozen=True)
class Verdict:
    """The decision, the clause that produced it, and the evidence behind it."""
    should_pause: bool
    clause: Optional[str]
    reasons: tuple[str, ...] = ()
    measured: dict = field(default_factory=dict)
    caveat: str = ""

    def as_report_fields(self) -> dict:
        """What the runner writes into the report when a stop fires or does not."""
        return {
            "hil_should_pause": self.should_pause,
            "hil_clause": self.clause,
            "hil_reasons": list(self.reasons),
            "hil_measured": dict(self.measured),
            "hil_threshold_caveat": self.caveat,
        }


UNCALIBRATED_CAVEAT = (
    "The thresholds behind this decision are DEFAULTS, not measurements: no run "
    "has ever paused, so there is no archive of pauses to calibrate 'substantial' "
    "against. Read the clause and the measured values, not the verdict alone."
)


def _progress_per_round(history: tuple[float, ...], window: int) -> Optional[float]:
    """Mean improvement per round across the last `window` rounds, or None.

    None means the question could not be asked -- fewer than 2 observations is
    not a trend of zero, and conflating the two is how a run with no history gets
    called stalled. The caller must treat None as 'unknown', never as 'stalled'.
    """
    if len(history) < 2:
        return None
    span = history[-max(2, int(window)):]
    return (span[-1] - span[0]) / float(len(span) - 1)


#: ★ THE INTERACTION SPECIFICATION, WIRED 2026-12-09 -- fr:3599a74cc1aa.
#: This module decides WHEN a human-review stop is warranted. It did not say WHAT
#: HAPPENS when one fires, so a pause produced NO DEFINED RECORD: the run halted
#: and what the human was told was whatever the session happened to say. A paused
#: run could not be reproduced and 2 paused runs could not be compared.
#:
#: The 5 elements are HIS, from his worked example of 2026-10-19, kept in his
#: sequence. The specification lives in a directive file rather than in this
#: module so he can read and amend it without touching code.
INTERACTION_SPEC = ("bench/directives/universal/"
                    "hil_interaction_spec_2026-12-09.md")
#: Element keys, in his order. A record must carry all 5; 3 and 4 are
#: alternatives and exactly 1 must have a value.
INTERACTION_ELEMENTS = (
    "onboarding_first_skipping_installed",
    "purpose_of_the_experiment",
    "which_target_to_use",
    "nature_of_the_experiment_when_no_target",
    "same_register_he_uses_now",
)
_EITHER_OR = ("which_target_to_use",
              "nature_of_the_experiment_when_no_target")


def interaction_spec_path(repo=None):
    """The specification file. Raises if it is absent, rather than returning a
    default: a pause under NO specification is the defect this closes, and a
    silent fallback would recreate it."""
    import pathlib as _p
    r = _p.Path(repo) if repo else _p.Path(__file__).resolve().parents[1]
    f = r / INTERACTION_SPEC
    if not f.is_file():
        raise FileNotFoundError(
            f"the human-in-the-loop interaction specification is missing at "
            f"{INTERACTION_SPEC}; a pause under no specification produces no "
            f"defined record, which is fr:3599a74cc1aa")
    return f


def interaction_record(verdict, round_idx, elements=None, repo=None) -> dict:
    """The record a pause MUST emit. Every element named, present or MISSING.

    ★ AN ABSENT ELEMENT IS RECORDED BY NAME, never omitted. An omitted element
    and a satisfied one must not look the same in an artefact -- this project's
    house defect, and the reason `complete` is derived here rather than assumed
    by a reader counting keys.
    """
    supplied = dict(elements or {})
    out, missing = {}, []
    for key in INTERACTION_ELEMENTS:
        val = supplied.get(key)
        if val is None or (isinstance(val, str) and not val.strip()):
            out[key] = "MISSING"
            missing.append(key)
        else:
            out[key] = val
    #: elements 3 and 4 are ALTERNATIVES: exactly 1 must be supplied.
    either = [k for k in _EITHER_OR if out[k] != "MISSING"]
    either_ok = len(either) == 1
    #: so a missing one of the pair is not counted against completeness, but
    #: having neither or both is.
    hard_missing = [k for k in missing if k not in _EITHER_OR]
    return {
        "spec": INTERACTION_SPEC,
        "spec_present": (interaction_spec_path(repo).is_file()
                         if _spec_readable(repo) else False),
        "round": round_idx,
        "verdict": verdict.clause,
        "reason": "; ".join(verdict.reasons),
        "elements": out,
        "missing_elements": hard_missing,
        "either_or_satisfied": either_ok,
        "either_or_supplied": either,
        "complete": (not hard_missing) and either_ok,
    }


def _spec_readable(repo=None) -> bool:
    try:
        interaction_spec_path(repo)
        return True
    except FileNotFoundError:
        return False


def assess(evidence: RunEvidence, thresholds: Thresholds | None = None) -> Verdict:
    """Decide whether a human-review stop is warranted. Pauses nothing by itself."""
    th = thresholds or Thresholds()
    caveat = "" if th.calibrated else UNCALIBRATED_CAVEAT

    measured = {
        "round_idx": evidence.round_idx,
        "max_rounds": evidence.max_rounds,
        "round_fraction": round(evidence.round_fraction(), 4),
        "rounds_remaining": evidence.rounds_remaining(),
        "gamma_critical": evidence.gamma_critical,
        "gamma_critical_threshold": evidence.gamma_critical_threshold,
        "mechanical_faults": evidence.mechanical_faults,
        "total_findings": evidence.total_findings,
        "converged": evidence.converged,
        "gamma_side_met": evidence.gamma_side_met,
    }
    clock = evidence.clock_fraction()
    if clock is not None:
        measured["clock_fraction"] = round(clock, 4)
    rate = _progress_per_round(evidence.gamma_critical_history, th.window)
    measured["gamma_critical_progress_per_round"] = None if rate is None else round(rate, 6)

    # ── A converged run ends by itself ────────────────────────────────────────
    # The runner asks before it acts on convergence. Until 2026-12-24 a run of 6 rounds in which
    # nothing critical was found was called stalled in the very round in which both stop gates
    # agreed, again in every round after it, and was closed as INCOMPLETE.
    if evidence.converged:
        return Verdict(
            False, None,
            reasons=("both stop gates agreed in this round, so the run ends by itself and a "
                     "pause could only interrupt it",),
            measured=measured, caveat=caveat,
        )

    # ── PLAN_USED_UP ──
    # The founder's ruling of 2026-12-29: where the plan's share runs out, the work pauses. Until
    # then a paid run went on with the reviewers that cost money, without the free ones and
    # without a single calculation. A person is asked about each reason once, and a plan can run
    # out again after it was refilled: so the round stands in the name of this one.
    if evidence.plan_used_up:
        return Verdict(
            True, f"PLAN_USED_UP_IN_ROUND_{evidence.round_idx}",
            reasons=(f"the Claude program said in the place of an answer: {evidence.plan_used_up}",
                     "the free reviewers and every calculation live on that plan, so each further "
                     "round would be paid for without them. Nothing is lost by waiting: carried on "
                     "when the share is there again, the run goes on with its next round"),
            measured=measured,
        )

    # ── MECHANICALLY_BROKEN ───────────────────────────────────────────────────
    # Checked before the stall and without the earliest-round guard: a run that is mostly
    # malfunction is broken from its first rounds, and waiting for round 3 to say
    # so spends paid dispatch on a run already known to be producing noise.
    if evidence.total_findings >= th.mechanical_min_findings:
        share = evidence.mechanical_faults / float(evidence.total_findings)
        measured["mechanical_share"] = round(share, 4)
        if share >= th.mechanical_share:
            return Verdict(
                True, "MECHANICALLY_BROKEN",
                reasons=(
                    f"{evidence.mechanical_faults} of {evidence.total_findings} findings "
                    f"are mechanical faults, {100.0 * share:.4f}%, at or above the "
                    f"{100.0 * th.mechanical_share:.4f}% share at which a run counts as "
                    f"broken rather than slow",
                    "more rounds cannot help a run whose output is mostly its own "
                    "malfunction, so the remaining round budget would be spent for nothing",
                ),
                measured=measured, caveat=caveat,
            )

    # ── Too early to assess convergence at all ────────────────────────────────
    if evidence.round_idx < evidence.earliest_round:
        return Verdict(
            False, None,
            reasons=(
                f"round {evidence.round_idx} is before round {evidence.earliest_round}, "
                f"the earliest at which the convergence measure is assessable, so there "
                f"is no evidence either way and a stop would be arbitrary",
            ),
            measured=measured, caveat=caveat,
        )

    # ── STALLED_AND_OUT_OF_ROOM ───────────────────────────────────────────────
    failed: list[str] = []
    if evidence.round_fraction() < th.min_round_fraction:
        failed.append(
            f"only {100.0 * evidence.round_fraction():.4f}% of the round budget is spent, "
            f"below the {100.0 * th.min_round_fraction:.4f}% at which a stall can be called"
        )
    if evidence.gamma_critical >= evidence.gamma_critical_threshold:
        failed.append(
            f"the convergence measure {evidence.gamma_critical:.4f} already meets its threshold "
            f"{evidence.gamma_critical_threshold:.4f}, so the run is converging, not stalling"
        )
    elif evidence.gamma_side_met:
        failed.append(
            f"the gamma gate has nothing against this run (its side is met, or nothing critical "
            f"was ever found), so the {evidence.gamma_critical:.4f} is not read as a stall"
        )
    if rate is None:
        failed.append(
            "fewer than 2 rounds of convergence history, so the rate of progress is "
            "UNKNOWN rather than zero and no stall can be established"
        )
    elif rate > th.stall_epsilon:
        failed.append(
            f"the convergence measure is improving at {rate:.6f} per round, above the "
            f"{th.stall_epsilon:.6f} below which progress counts as absent"
        )

    if not failed:
        gap = evidence.gamma_critical_threshold - evidence.gamma_critical
        remaining = evidence.rounds_remaining()
        # rate <= stall_epsilon here, so a non-positive rate never closes the gap.
        if rate is not None and rate > 0:
            needed = gap / rate
            closes_in_rounds = needed <= remaining
        else:
            needed, closes_in_rounds = float("inf"), False
        measured["rounds_needed_at_observed_rate"] = (
            None if needed == float("inf") else round(needed, 2)
        )
        clock_exhausted = clock is not None and clock >= th.min_round_fraction

        if not closes_in_rounds:
            reasons = [
                f"{100.0 * evidence.round_fraction():.4f}% of the round budget is spent "
                f"with the convergence measure at {evidence.gamma_critical:.4f} against a threshold "
                f"of {evidence.gamma_critical_threshold:.4f}",
                (f"progress is {rate:.6f} per round, at or below the {th.stall_epsilon:.6f} "
                 f"stall floor" if rate is not None else "progress is unknown"),
                (f"closing the remaining {gap:.4f} at the observed rate needs "
                 f"{needed:.2f} rounds against {remaining} remaining"
                 if needed != float("inf") else
                 f"the observed rate cannot close the remaining {gap:.4f} at all, so no "
                 f"number of remaining rounds suffices"),
            ]
            if clock_exhausted:
                reasons.append(
                    f"{100.0 * clock:.4f}% of the wall-clock cap is also spent, so the "
                    f"shortfall is in resources as well as in rounds"
                )
            return Verdict(True, "STALLED_AND_OUT_OF_ROOM",
                           reasons=tuple(reasons), measured=measured, caveat=caveat)
        failed.append(
            f"the remaining {remaining} rounds are enough to close the {gap:.4f} gap at "
            f"the observed rate ({needed:.2f} rounds needed), so the run may still converge"
        )

    return Verdict(
        False, None,
        reasons=tuple(["no clause is satisfied; a stop would not be evidence-based"] + failed),
        measured=measured, caveat=caveat,
    )
