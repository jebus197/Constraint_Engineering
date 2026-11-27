#!/usr/bin/env python3
"""THE ORDINAL CRITICAL GATE: the cut is the DOMAIN's, never a frozen constant.

★ HIS RULING, 2026-11-26, marked frx: *"Replace it now. But make sure you replace
it with the previously agreed severity calulation and do not use the now defunct
0.7 cut again."* ("calulation" is "calculation".) He confirmed Reading A the same
day: the ordinal gate `critical_d(f) <=> c_d(f) >= theta_d` against the domain's
distinguished critical level, not the section 7.7 product formula -- which cannot
be computed, because both of its model-supplied inputs are never written and the
only confidence value collected anywhere is a model's self-estimate that his own
ruling B87 declared inadmissible.

★ WHY THE FROZEN CONSTANT WAS WRONG, MEASURED. Over 3,170 archived severities the
strictly increasing map `phi(x) = 0.6993x` -- Spearman rho exactly 1.0, every
pairwise order preserved -- destroys 1,416 of 1,416 CRITICAL calls, 1.000000,
Wilson [0.997294, 1.000000]. So 100 per cent of the gate's CRITICAL decisions were
erasable by a transformation that changes no ordering at all. z3 returns sat for
such a re-scaling against a frozen number and unsat against a cut named by a
DISTINGUISHED ELEMENT of the ordering. Entry B144 THE CRITICAL CUT OF 0.7 IS NOT A
SEVERITY MEASUREMENT.

★ AND THE ROOT OF THE CONFUSION, WHICH THIS MODULE NAMES RATHER THAN INHERITS.
The frozen 0.7 is CVSS High (7.0) divided by 10 -- CVSS's own boundary normalised
onto 0-to-1 -- then applied to every domain whether or not that domain uses CVSS.
That is why it reads as both right and wrong: it is exactly right for software and
arbitrary everywhere else. Measured by this module: the derived cut for software
is 0.70, IDENTICAL to the constant it replaces, so the orchestrator run's gate
behaviour does not change and no archived software result needs re-validating.

★ HOW A NAMED RANK BECOMES A CUT, and both routes come from the scale's own
declaration rather than from arithmetic invented here.
  1. If the named level carries a NUMERIC lower bound in the scale's own levels
     list -- CVSS "High 7.0-8.9", FMEA "7-8 high" -- that bound on the scale's own
     range is the cut.
  2. Otherwise the level's ORDINAL POSITION in the levels list is the cut, and the
     list is already ordered least-severe-first. That is what makes GHS safe
     without a special case: GHS runs INVERTED, Category 1 being the most severe,
     and its declaration lists Category 5 first for exactly this reason.

★ A DOMAIN WITH NO SCALE GETS NO CUT AND SAYS SO. 5 of 11 domains declare none
with a stated reason -- statistics, physics, mathematics, information_science and
cross_domain -- because a statistical error is epistemic until something acts on
it. `critical_cut` returns None and the REASON. A caller must refuse or escalate;
it must NOT fall back to a number, which would be the vacuous convergence this
project has already measured. That gap is his STAGE 0 runway item of 2026-11-26.
"""
from __future__ import annotations

import re
from typing import Any

#: A numeric lower bound inside a level label: "High 7.0-8.9" -> 7.0,
#: "7-8 high" -> 7.0, "Grade 3 severe..." -> no bound (the 3 is an ordinal,
#: not a position on a continuous range, and treating it as one would be the
#: unit error this module exists to end).
_LEADING_RANGE = re.compile(r"(?:^|\s)(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)(?:\s|$)")
_BARE_RANGE_HEAD = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(?:[-–]|$)")


def _severity(domain: str) -> dict[str, Any]:
    from bench.cdsfl_registry import domain_vocabulary as dv
    return dv.severity(domain)


def _matches(level_label: str, named: str) -> bool:
    """Does this levels-list entry name the declared critical level?

    Compared on the LABEL's leading token run rather than by substring, because
    "Category 1" is a substring of nothing but "Grade 1" is a substring of
    "Grade 10" in a scale that had one, and a prefix is not an identity.
    """
    lab = level_label.strip().lower()
    want = named.strip().lower()
    if lab == want:
        return True
    #: a label is "<name> <description>", so compare the first len(want) chars
    #: and require a word boundary after them
    if lab.startswith(want):
        rest = lab[len(want):]
        return rest == "" or not (rest[0].isalnum() or rest[0] == ".")
    #: FMEA declares the level as "7" and labels the band "7-8 high"
    m = _BARE_RANGE_HEAD.match(lab)
    return bool(m and m.group(1) == want)


def critical_cut(domain: str) -> tuple[float | None, str]:
    """The domain's critical level as a cut on 0-to-1, with its PROVENANCE.

    Returns `(cut, provenance)` where `cut` is None when the domain declares no
    consequence scale. The provenance string is returned ALWAYS and is meant to
    be recorded beside any decision the cut makes: a cut whose origin is not
    recorded is indistinguishable from a frozen constant, which is the defect
    this module replaces.
    """
    try:
        sev = _severity(domain)
    except Exception as exc:                                   # noqa: BLE001
        return None, f"the domain vocabulary could not be read for {domain!r}: {exc}"
    scale = (sev.get("scale") or "").strip()
    named = (sev.get("critical_level") or "").strip()
    levels = [str(x) for x in (sev.get("levels") or [])]

    if not scale or scale.lower() in ("none", "composed"):
        why = sev.get("reason") or (
            "this domain declares no consequence scale; the consequence belongs "
            "to the application the work is used in")
        return None, (f"{domain}: NO CUT. {why} "
                      f"inherits_from_application="
                      f"{bool(sev.get('inherits_from_application'))}")
    if not named:
        return None, (f"{domain}: scale {scale!r} is declared but names no "
                      f"critical level, so no cut can be derived")
    if not levels:
        return None, (f"{domain}: scale {scale!r} names critical level {named!r} "
                      f"but declares no levels list, so neither route to a cut exists")

    idx = next((i for i, lab in enumerate(levels) if _matches(lab, named)), None)
    if idx is None:
        return None, (f"{domain}: critical level {named!r} matches none of the "
                      f"{len(levels)} declared levels {levels!r}")

    #: ROUTE 1 -- a numeric lower bound on the scale's own range.
    bounds = []
    for lab in levels:
        m = _LEADING_RANGE.search(lab) or _BARE_RANGE_HEAD.match(lab.strip())
        bounds.append(float(m.group(1)) if m else None)
    if bounds[idx] is not None and any(b is not None for b in bounds):
        tops = [float(x) for lab in levels
                for x in _LEADING_RANGE.findall(lab)[0][1:2]] if False else []
        #: the scale's maximum is the largest number appearing in any label
        nums = [float(n) for lab in levels
                for n in re.findall(r"\d+(?:\.\d+)?", lab)]
        top = max(nums) if nums else None
        if top and top > 0:
            cut = bounds[idx] / top
            return cut, (f"{domain}: {scale}, critical level {named!r} begins at "
                         f"{bounds[idx]:g} on a scale topping out at {top:g}, so the "
                         f"cut is {cut:.4f}. ROUTE: numeric lower bound on the "
                         f"scale's own range.")

    #: ROUTE 2 -- the ordinal position, on a list ordered least-severe-first.
    cut = (idx + 1) / len(levels)
    return cut, (f"{domain}: {scale}, critical level {named!r} is position "
                 f"{idx + 1} of {len(levels)} in the scale's own levels list, "
                 f"ordered least severe first, so the cut is {cut:.4f}. ROUTE: "
                 f"ordinal position, which is what keeps an INVERTED scale such "
                 f"as GHS correct without a special case.")


def is_critical(severity: float | None, domain: str) -> tuple[bool | None, str]:
    """Is this finding critical in THIS domain? None means it cannot be decided.

    ★ NONE IS NOT FALSE, and conflating the 2 is the failure that matters. A
    domain with no declared scale cannot decide, and a caller that reads None as
    "not critical" converges having decided nothing -- which is precisely the
    vacuous convergence measured in this project. Every caller must branch on
    all 3 outcomes.
    """
    cut, prov = critical_cut(domain)
    if cut is None:
        return None, prov
    if severity is None:
        return None, (f"{prov} BUT the finding carries no severity at all, so "
                      f"the comparison has no left-hand side.")
    #: ★ A SEVERITY THAT IS NOT A NUMBER IN [0, 1] CANNOT BE DECIDED EITHER, and
    #: this returned a BOOLEAN for every such input until 2026-11-26. Reported by
    #: the free `fable` seat for NaN, and found worse on execution: `nan` gave
    #: False, while `inf` and `2.0` both gave **True**, so a malformed severity
    #: above the scale was silently called CRITICAL. NaN is the sharper case
    #: because every comparison against it is False, so a missing measurement
    #: rendered as "not critical" -- the exact None-read-as-False conflation this
    #: function's own docstring was written to forbid, present in its last line.
    try:
        value = float(severity)
    except (TypeError, ValueError):
        return None, (f"{prov} BUT the severity {severity!r} is not a number, "
                      f"so there is nothing to compare.")
    if value != value:                                         # NaN
        return None, (f"{prov} BUT the severity is NaN, and every comparison "
                      f"against NaN is False -- so a missing measurement would "
                      f"render as 'not critical' rather than as undecided.")
    if not (0.0 <= value <= 1.0):
        return None, (f"{prov} BUT the severity {value} lies outside [0, 1], so "
                      f"it was never scored on this scale and comparing it "
                      f"against the cut would answer a different question.")
    return (value >= cut), prov
