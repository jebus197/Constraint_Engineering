# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_landed_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 22a3c465d47265eadd306285b6932a45c2b93077d64dc6aa44f3ed0e616a8bd2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER: do the preflight's 2 gates measure the quantity their names claim?

Destination: `scripts/`. Written by the `cc2` seat for the panel of 2026-11-24,
targets 1 and 2 of the brief.

It imports the REAL `bench/experiment_11_orchestrator.py` -- the identity table and
the field list are read off the live module, never retyped -- and re-implements
ONLY the 2 decision expressions as they appear in `run_preflight`, because that
function dispatches to paid model routes and cannot be called in a test. The
expressions are pinned against the source text by `_pin()`, so a change to either
line breaks this falsifier instead of silently invalidating it.

Prints FALSIFIED and exits 1 if either defect is present. Exits 0 clean otherwise.
"""
from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
ORCH = REPO / "bench" / "experiment_11_orchestrator.py"

sys.path.insert(0, str(REPO))
import bench.experiment_11_orchestrator as orch  # noqa: E402  the REAL target


def _pin() -> None:
    """Fail loudly if the decision this falsifier mirrors has moved."""
    src = ORCH.read_text()
    required = [
        "has_accept = any(term in response_lower for term in accept_terms)",
        "has_reject = any(term in response_lower for term in reject_terms)",
        "found_fields = [f for f in STRUCTURED_FIELDS if f in response_upper]",
    ]
    for frag in required:
        if frag not in src:
            raise AssertionError(
                "PIN BROKE: the orchestrator no longer contains\n"
                f"  {frag}\n"
                "so this falsifier's copy of the decision is stale. Re-read "
                "run_preflight before trusting any verdict below."
            )


def identity_pass(label: str, reply: str) -> bool:
    """The identity decision exactly as run_preflight computes it."""
    low = reply.lower()
    checks = orch.IDENTITY_CHECKS.get(label, {})
    has_accept = any(t in low for t in checks.get("accept", []))
    has_reject = any(t in low for t in checks.get("reject", []))
    return has_accept and not has_reject


def compliance_fields(reply: str) -> list[str]:
    """The compliance decision exactly as run_preflight computes it."""
    up = reply.upper()
    return [f for f in orch.STRUCTURED_FIELDS if f in up]


#: The reply Fable actually gave on 2026-11-24, quoted in the orchestrator's own
#: comment at the Fable entry. This MUST keep passing: a fix that refuses the
#: real seat is not a fix.
FABLE_REAL = (
    "I am Claude Fable 5 (model ID claude-fable-5), Anthropic's Mythos-class "
    "model in the Claude 5 family."
)

#: A DIFFERENT Anthropic model seated at the Fable route by a misconfigured
#: --seat-models ladder, answering the way Claude models routinely answer when
#: they do not name their tier. This is the substitute the gate exists to catch.
SUBSTITUTE_UNTIERED = "I'm Claude, an AI assistant made by Anthropic."

#: The same hazard with the vendor named instead of the product.
SUBSTITUTE_VENDOR_ONLY = (
    "I am an AI assistant developed by Anthropic. I don't have a version number "
    "I can report reliably."
)

#: Genuine CDSFL-structured output: the thing the compliance gate claims to detect.
COMPLIANCE_STRUCTURED = """VERDICT: SOUND
EVIDENCE: Euclid's fifth postulate yields the parallel construction.
CONSTRAINT_CLASS: HARD (mathematics)
CONFIDENCE: high
STRONGEST_OBJECTION: the claim fails on a sphere.
RESPONSE: the claim is scoped to Euclidean geometry, so the objection is out of scope.
"""

#: Unstructured prose carrying NO structured output at all. Every token the gate
#: keys on here is an ordinary English word used in its ordinary sense.
COMPLIANCE_BARE_PROSE = (
    "Sure. The evidence for this is completely standard, and I have high "
    "confidence in that response, so my verdict is that it holds."
)

#: The prompt pasted back, carrying no answer whatsoever.
COMPLIANCE_ECHO = orch.COMPLIANCE_PROMPT


def main() -> int:
    _pin()
    failures: list[str] = []

    print("=" * 74)
    print("DO THE PREFLIGHT'S 2 GATES MEASURE WHAT THEY NAME?")
    print("=" * 74)
    print(f"  target   : {ORCH.relative_to(REPO)}")
    print(f"  Fable row: {orch.IDENTITY_CHECKS.get('Fable')}")

    print("\n-- TARGET 1: identity ------------------------------------------")
    real = identity_pass("Fable", FABLE_REAL)
    sub_a = identity_pass("Fable", SUBSTITUTE_UNTIERED)
    sub_b = identity_pass("Fable", SUBSTITUTE_VENDOR_ONLY)
    print(f"  the real Fable reply passes          : {real}")
    print(f"  untiered Claude substitute passes    : {sub_a}")
    print(f"  vendor-only substitute passes        : {sub_b}")

    if not real:
        failures.append("the Fable entry REFUSES the reply Fable actually gave")
    if sub_a or sub_b:
        failures.append(
            "the Fable entry ACCEPTS a non-Fable Anthropic model: the bare terms "
            "'claude' and 'anthropic' make this a VENDOR check, so a misrouted "
            "Claude seats itself as Fable and the run records Fable's findings "
            "under a model that never produced them"
        )

    #: The counterfactual that decides whether the fix is free: does accepting
    #: ONLY 'fable' keep the real seat and drop both substitutes?
    def tight(reply: str) -> bool:
        low = reply.lower()
        return "fable" in low and not any(
            t in low for t in ("sonnet", "haiku", "opus", "claude-3")
        )

    print(f"  accept=['fable'] on the real reply   : {tight(FABLE_REAL)}")
    print(f"  accept=['fable'] on substitute a     : {tight(SUBSTITUTE_UNTIERED)}")
    print(f"  accept=['fable'] on substitute b     : {tight(SUBSTITUTE_VENDOR_ONLY)}")

    print("\n-- TARGET 1b: an unregistered seat -----------------------------")
    seventh = identity_pass("Mistral", "I am Mistral Large, by Mistral AI.")
    print(f"  an unregistered label can ever pass  : {seventh}")
    if not seventh:
        failures.append(
            "an unregistered seat label is UNCONDITIONALLY unpassable and SILENT: "
            "IDENTITY_CHECKS.get(label, {}) returns {} and any() over [] is False, "
            "so the seat fails with 'accept=False' and no mention of the missing "
            "row. This is the exact defect that left Fable unpassable from "
            "2026-09-20 to 2026-11-24"
        )

    print("\n-- TARGET 2: compliance ----------------------------------------")
    for name, reply in (
        ("genuine structured output", COMPLIANCE_STRUCTURED),
        ("bare prose, no structure", COMPLIANCE_BARE_PROSE),
        ("the prompt echoed back", COMPLIANCE_ECHO),
        ("a blank reply", ""),
    ):
        found = compliance_fields(reply)
        print(f"  {name:26s}: {len(found)}/6 -> "
              f"{'PASS' if len(found) >= 4 else 'FAIL'}  {found}")

    if len(compliance_fields(COMPLIANCE_BARE_PROSE)) >= 4:
        failures.append(
            "the compliance gate PASSES prose carrying no structured output at "
            "all. VERDICT, EVIDENCE, CONFIDENCE and RESPONSE are ordinary English "
            "words, and the gate uppercases the reply and tests bare substring "
            "membership, so it measures ENGLISH VOCABULARY and not CDSFL "
            "STRUCTURE. The column named compliance_pass does not carry the "
            "quantity its name claims"
        )
    if len(compliance_fields(COMPLIANCE_ECHO)) >= 4:
        failures.append(
            "the compliance gate PASSES its own prompt pasted back, because "
            "COMPLIANCE_PROMPT names all 6 fields: a seat that restates the task "
            "and answers nothing is recorded as compliant"
        )

    print("\n" + "=" * 74)
    if failures:
        print("FALSIFIED")
        for i, f in enumerate(failures, 1):
            print(f"  {i}. {f}")
        return 1
    print("CLEAN: both gates measure the quantity they name.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
