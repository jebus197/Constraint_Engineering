"""The refuted termination proof must not come back into `bench/on_path.py`.

PROPOSED BY THE `cc2` SEAT in the joint round
`bench/logs/joint_the_on_path_partition_2026-11-30`, and CONFIRMED BY EXECUTION
here before adoption. Its falsifier, run against the live module, printed
FALSIFIED: `OnPath.terminated()`'s docstring still asserted that the loop is
finite because the on-path share scales the offspring mean below 1 -- the exact
claim both free seats refuted, sitting at the one place a caller reads through
`help()`. The docstring also contradicted itself, saying in consecutive
sentences that neither seat proved finiteness and that it is finite.

WHY THE CLAIM IS WRONG. The scoped process's mean is the unscoped mean times
P(child on-path | parent on-path), a CONDITIONAL OFFSPRING probability. The
share is a STOCK RATIO, on-path entries over open entries. They are different
quantities, and the stock share additionally leans toward "terminates" because
the policy under evaluation is what suppresses off-path work.

THE PATTERN LIVES HERE AND NOT IN THE SUBJECT, deliberately. A first repair
wrote the refuted sentence into the new docstring in order to quote it, and then
wrote out the refusal pattern in order to describe it -- so the module matched
its own detector twice over. A detector that spells out its own pattern matches
itself; that is why the subject names the guard and the guard holds the regex.
"""
from __future__ import annotations
import inspect
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
MODULE = REPO / "bench" / "on_path.py"

#: The refuted assertion, in the form it actually took and in the near forms a
#: future edit would most plausibly reach for. Held here so the subject can
#: describe the rule without matching it.
REFUTED = re.compile(
    r"(?:is|are|remains?)\s+finite\s+because\s+the\s+(?:on-path\s+)?share"
    r"|share\s+scales\s+the\s+offspring\s+mean\s+below\s+1"
    r"|finite\s+because\s+the\s+share",
    re.I)

#: The exact sentence that was live until 2026-11-30, kept so this guard cannot
#: pass vacuously: if the pattern stops matching THIS, the guard is broken.
THE_HISTORICAL_SENTENCE = (
    "It is finite because the share scales the offspring mean below 1; see the "
    "module docstring.")


def test_the_pattern_actually_matches_the_sentence_it_forbids():
    """ANTI-VACUITY. A guard whose pattern matches nothing passes always."""
    assert REFUTED.search(THE_HISTORICAL_SENTENCE), (
        "the refusal pattern no longer matches the sentence this guard exists "
        "to keep out, so the guard is vacuous")


def test_the_refuted_claim_is_absent_from_the_module():
    src = MODULE.read_text(encoding="utf-8")
    hits = [m.group(0) for m in REFUTED.finditer(src)]
    assert not hits, (
        "bench/on_path.py asserts the refuted termination proof again: "
        f"{hits}. The scoped mean is the unscoped mean times "
        "P(child on-path | parent on-path), not the unscoped mean times the "
        "stock share.")


def test_the_docstring_a_caller_reads_is_clean_and_informative():
    """`help()` is the surface the claim was wrong on, so check THAT, not the file."""
    from bench import on_path
    doc = inspect.getdoc(on_path.OnPath.terminated) or ""
    assert not REFUTED.search(doc), (
        "the docstring a caller reads through help() still asserts the "
        "refuted proof")
    assert "safety" in doc.lower(), (
        "the docstring must say the predicate is a SAFETY check, since that is "
        "the guarantee it actually carries")
    assert "CONDITIONAL OFFSPRING" in doc, (
        "the docstring must name the quantity that actually decides "
        "termination, or the next reader reaches for the share again")
    assert "scoped_flow" in doc, (
        "the docstring must name the estimator that bounds the scoped mean "
        "from above, so a reader knows how to read it today")


def test_the_two_quantities_are_not_equated_anywhere_in_the_module():
    """`m_on` must never be defined as `m * share`; that IS the refuted step."""
    src = MODULE.read_text(encoding="utf-8")
    bad = re.findall(r"m_on\s*=\s*m\s*\*\s*share", src, re.I)
    assert not bad, f"the module equates the scoped mean with m*share: {bad}"
