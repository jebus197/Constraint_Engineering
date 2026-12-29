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

import math
import re
from functools import lru_cache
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


def level_codes(domain: str) -> list[tuple[float, str]]:
    """Every level of the domain's scale as (code on 0-to-1, label), least severe first; [] where it declares none.

    By the 2 routes named at the top of this module. `critical_cut` takes its cut from here and the question of a run
    prints these codes, so what a reviewer is told and what the gate compares cannot differ.
    """
    labels = [str(x) for x in (_severity(domain).get("levels") or [])]
    if any(_LEADING_RANGE.search(lab) or _BARE_RANGE_HEAD.match(lab) for lab in labels):
        nums = [[float(n) for n in re.findall(r"\d+(?:\.\d+)?", lab)] for lab in labels]
        top = max(n for level in nums for n in level)
        return [(level[0] / top, lab) for level, lab in zip(nums, labels)]
    return [((i + 1) / len(labels), lab) for i, lab in enumerate(labels)]


def written(level: tuple[float, str]) -> str:
    """A level as a question shows it and an answer gives it back: "0.7 (7-8 high)"."""
    return f"{level[0]:.2f}".rstrip("0").ljust(3, "0") + f" ({level[1]})"


def _level_name(label: str) -> str:
    """The words that name a level: "grade 3", "category 2", else the label without its numbers ("high")."""
    head = re.match(r"[A-Za-z]+ \d+(?=\s|$)", label)
    return (head.group() if head else re.sub(r"[\d.–-]+", " ", label).strip()).lower()


@lru_cache(maxsize=None)
def _levels_elsewhere(domain: str) -> tuple[str, str]:
    """2 patterns for a level of another declared scale that goes by a word and a number: "Grade 3-4", then "3 (CTCAE)"."""
    from bench.cdsfl_registry import domain_vocabulary as dv
    names = set()
    for d in dv.domains():
        scale = str(_severity(d).get("scale"))
        if scale != _severity(domain).get("scale"):
            for _, label in level_codes(d):
                if head := re.match(r"([a-z]+) \d+$", _level_name(label)):
                    names |= {head.group(1), scale.split()[0].lower()}
    name = f"(?:{'|'.join(sorted(names)) or '(?!)'})s?"
    number = r"\d+(?:\s?(?:[-–/]|or|to|and)\s?\d+)?\b(?!\.\d)"
    return (rf"\b{name}\b(?: v?\d+\.\d+)?\W{{0,2}}(?:{name}\W{{0,2}})?{number}", rf"(?<![\w.]){number}\W{{0,2}}{name}\b")


def read_level(words: str, domain: str) -> tuple[float, str] | None:
    """The level of the domain's scale that a stated severity means, as (code, label); None where it means none.

    Understood are the code of the question ("0.7"), a level's name ("Grade 3", "high") and a number of the scale itself
    ("8" on FMEA). Where name and number disagree the graver counts: too grave costs a look, too mild hides a fault.
    """
    codes = level_codes(domain)
    #: "Grade 3 (CTCAE v6.0)" is critical there, and no 3 of FMEA. The rules for exam 51 name that scale, its question FMEA.
    said = " ".join((words or "").lower().split())
    for elsewhere in _levels_elsewhere(domain):
        said = re.sub(elsewhere, " ", said)
    scale = str(_severity(domain).get("scale") or "").lower()
    #: the numbers in the scale's own name are no severity: "CVSS v4.0", "Rev. 11, 2025", "severity 1-10"
    for own in [scale, *re.findall(r"v?\d+(?:\.\d+|-\d+|st|nd)?", scale)]:
        said = said.replace(own, " ") if own else said
        if own.startswith("v"):
            said = re.sub(rf"\b{scale.split()[0]}[\s:]*{re.escape(own[1:])}", " ", said)
    meant = []
    for level in codes:
        name = rf"(?<!\w){re.escape(_level_name(level[1]))}(?!\w)"
        if re.search(name, said):
            meant.append(level)
            said = re.sub(name, " ", said)
    number = re.search(r"(?<![\w.])\d+(?:\.\d+)?", said)
    value = float(number.group()) if number else None
    if value is not None and value <= 1 and not (value == 1 and meant):
        meant += [c for c in codes if c[0] <= value + 1e-9][-1:]
    elif value is not None and value > 1:       # a number of the scale itself: inside a range, or the 3 of "Grade 3"
        spans = [([float(n) for n in re.findall(r"\d+(?:\.\d+)?", c[1])] or [math.inf], c) for c in codes]
        meant += [c for low, c in spans if value == low[0] or low[0] <= value <= low[-1]]
    return max(meant) if meant else None


def counted_severity(words: str, domain: str) -> float | None:
    """The number a stated severity counts as on the domain's scale; None where its words mean no level of it.

    A decimal between 0 and 1 is what the question's codes are, and stays, unless its words name a graver level.
    """
    level = read_level(words, domain)
    code = re.match(r"\W*?([01]?\.\d+)(?![.\d])", words or "")
    if code and float(code.group(1)) <= 1:
        return max(float(code.group(1)), level[0] if level else 0.0)
    return level[0] if level else None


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

    cut, label = level_codes(domain)[idx]
    bound = _LEADING_RANGE.search(label) or _BARE_RANGE_HEAD.match(label.strip())
    #: ROUTE 1 -- a numeric lower bound on the scale's own range.
    if bound:
        begins = float(bound.group(1))
        return cut, (f"{domain}: {scale}, critical level {named!r} begins at "
                     f"{begins:g} on a scale topping out at {begins / cut:g}, so the "
                     f"cut is {cut:.4f}. ROUTE: numeric lower bound on the "
                     f"scale's own range.")
    #: ROUTE 2 -- the ordinal position, on a list ordered least-severe-first.
    return cut, (f"{domain}: {scale}, critical level {named!r} is position "
                 f"{idx + 1} of {len(levels)} in the scale's own levels list, "
                 f"ordered least severe first, so the cut is {cut:.4f}. ROUTE: "
                 f"ordinal position, which is what keeps an INVERTED scale such "
                 f"as GHS correct without a special case.")


def worked_out(output: str, filed: float, domain: str, stated: bool = True) -> dict[str, Any]:
    """What a finding's own test, run by the harness, printed on its severity, against the level its author filed.

    `proven` = it works out the level that was filed, and a milder one for the right value; `differs` = it works out
    another level, and the graver of the 2 counts, so that this proof can raise a severity and never lower it;
    `asserted` = it prints no such level, or 1 that does not hang on the quantity in dispute.
    Where the author `stated` none, `filed` is only what counts until a level is worked out, and the 1 worked out takes its
    place, a milder one too: a slight fault stayed critical against its own test (seat `cc2`, 2026-12-29).
    """
    def said(label: str) -> tuple[float, str] | None:
        lines = re.findall(rf"(?m)^\W*{label}\W*[:=](.*)$", output or "")
        return read_level(lines[-1], domain) if lines else None
    stands, right = said("SEVERITY_AS_IT_STANDS"), said("SEVERITY_IF_RIGHT")
    mildest = level_codes(domain)[0]
    if stands is None or right is None or (right[0] >= stands[0] and stands != mildest):
        return {"state": "asserted", "severity": filed,
                "why": "its test prints no level of the scale" if stands is None else
                       "its test prints no level for the right value" if right is None else
                       "its test works out no milder level for the right value"}
    if not stated:
        return {"state": "proven", "severity": stands[0],
                "why": f"{written(stands)}, and {written(right)} with the right value; its author filed none"}
    if stands == read_level(f"{filed:.4f}", domain):
        return {"state": "proven", "severity": filed, "why": f"{written(stands)}, and {written(right)} with the right value"}
    return {"state": "differs", "severity": max(stands[0], filed),
            "why": f"its test works out {written(stands)}, its author filed {filed:g}: the graver counts"}


def scale_domain(subject: str, application: str = "") -> str:
    """The domain whose scale judges a run's findings: the application its settings name, else the subject itself.

    An application is named where the subject declares no scale (physics), and where its own does not describe the text
    (CVSS and software that no attacker reaches, `software_general.txt`). ValueError where nothing declares one: such a
    run would compare its findings with a level that nobody named (B279).
    """
    from bench.cdsfl_registry import domain_vocabulary as dv
    found = dv.consequence_domain(application or subject)
    if not found["resolved"]:
        raise ValueError(f"no severity scale for this run: {found['why']}. Name the domain the text serves in the "
                         f"setting severity_application")
    return found["consequence"]


def severity_field(domain: str, inherited: bool = False) -> str:
    """What a question asks under SEVERITY: 1 level of the run's scale, by the codes the gate compares."""
    cut, _ = critical_cut(domain)
    lines = [f"    {written(level)}" + (": CRITICAL from here on" if level[0] == cut else "")
             for level in level_codes(domain)]
    of = f" (that of {domain}, the domain this text serves)" if inherited else ""
    #: The rules of a field may name that field's scale: in exam 51 they say "critical at Grade 3" (seat `cc2`, 2026-12-29).
    counts = "    Where your instructions name the scale of another field, the one here counts.\n" if inherited else ""
    return (f"how bad it is if somebody acts on the target as it stands. 1 level of this run's scale, "
            f"{_severity(domain)['scale']}{of}, and no other number:\n" + "\n".join(lines) + "\n" + counts +
            f"    Written for example as SEVERITY: {example_level(domain)}.\n")


def example_level(domain: str) -> str:
    """The level that an example shows: the last one below the critical, so that no example calls for a grave one."""
    cut, _ = critical_cut(domain)
    return written([level for level in level_codes(domain) if level[0] < cut][-1])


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
