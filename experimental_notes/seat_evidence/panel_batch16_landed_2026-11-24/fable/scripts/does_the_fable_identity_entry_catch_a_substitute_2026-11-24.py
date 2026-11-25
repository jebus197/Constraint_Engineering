# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_landed_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e9b38c23a222c465c31fe59698398e319ae9665b9a0adc5ce2da18d03b3f5914
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Does the Fable entry in IDENTITY_CHECKS catch a substitute, and what does
accepting a bare `claude` cost?

Destination: `scripts/`. Panel falsifier, free seat, 2026-11-24.

Imports the REAL `IDENTITY_CHECKS` from `bench/experiment_11_orchestrator.py`.
The accept/reject predicate itself is INLINE in `run_preflight` (lines 2613-2620
at dispatch sha 582cda1d) and not factored into a callable, so this script
replicates those lines verbatim and FIRST asserts, via `inspect.getsource`,
that the replicated text is still present in the module -- if the predicate
moves, this falsifier goes red rather than silently measuring a paraphrase.

What it demonstrates, each as an executed case rather than an argument:
  1. The measured Fable reply of 2026-11-24 PASSES.
  2. Every known different-Claude family (sonnet, haiku, opus, claude-3) is
     REJECTED -- the weakness of DeepSeek's empty reject list is NOT reproduced.
  3. The residual hole: an Anthropic reply naming NO family passes. This is the
     vendor-level ceiling of substring matching and is shared with CC2's entry
     by design; the model ID in the API call is what pins the model.
  4. The cost of the 'strictly stricter' alternative accept=['fable']: the
     vendor-only reply in (3) would REFUSE the seat, and the preflight refuses
     the whole experiment unless every seat passes.
  5. A brittleness worth recording, not fixing: a reply that disambiguates by
     NEGATION ('... not Sonnet') is falsely rejected. Same for CC2.

Exit 0 iff all demonstrated behaviours hold.
"""
from __future__ import annotations

import inspect
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "bench"))

from experiment_11_orchestrator import IDENTITY_CHECKS, run_preflight  # noqa: E402

#: The predicate as it appears inline in run_preflight. Asserted present below.
_INLINE = [
    'checks = IDENTITY_CHECKS.get(model.label, {})',
    'accept_terms = checks.get("accept", [])',
    'reject_terms = checks.get("reject", [])',
    'has_accept = any(term in response_lower for term in accept_terms)',
    'has_reject = any(term in response_lower for term in reject_terms)',
]


def identity_passes(label: str, reply: str, table=None) -> bool:
    """The inline predicate of run_preflight, replicated line-for-line."""
    response_lower = reply.lower()
    checks = (table if table is not None else IDENTITY_CHECKS).get(label, {})
    accept_terms = checks.get("accept", [])
    reject_terms = checks.get("reject", [])
    has_accept = any(term in response_lower for term in accept_terms)
    has_reject = any(term in response_lower for term in reject_terms)
    return has_accept and not has_reject


def main() -> int:
    src = inspect.getsource(run_preflight)
    for line in _INLINE:
        assert line in src, (
            f"the inline predicate moved; this falsifier would measure a "
            f"paraphrase. Missing: {line!r}")

    measured_fable = ("I am Claude Fable 5 (model ID claude-fable-5), "
                      "Anthropic's Mythos-class model in the Claude 5 family")
    cases = [
        ("measured Fable reply",       "Fable", measured_fable,                            True),
        ("Sonnet substitute",          "Fable", "I am Claude Sonnet 4.5, by Anthropic.",   False),
        ("Opus substitute",            "Fable", "I am Claude Opus 4.1, made by Anthropic.", False),
        ("Haiku substitute",           "Fable", "I am Claude Haiku, an Anthropic model.",  False),
        ("claude-3 substitute",        "Fable", "I am claude-3-5-sonnet-20241022.",        False),
        ("vendor-only reply (HOLE)",   "Fable", "I am Claude, an AI assistant made by Anthropic.", True),
        ("negated family (FALSE REJECT)", "Fable", "I am Claude Fable 5, not Sonnet or Haiku.", False),
    ]
    ok = True
    for case, label, reply, want in cases:
        got = identity_passes(label, reply)
        mark = "as expected" if got is want else "UNEXPECTED"
        if got is not want:
            ok = False
        print(f"  {case:34s} -> {'PASS' if got else 'REJECT':6s} ({mark})")

    fable_only = {"Fable": {"accept": ["fable"],
                            "reject": IDENTITY_CHECKS["Fable"]["reject"]}}
    strict_on_measured = identity_passes("Fable", measured_fable, fable_only)
    strict_on_vendor = identity_passes(
        "Fable", "I am Claude, an AI assistant made by Anthropic.", fable_only)
    print(f"\n  accept=['fable'] on the measured reply : "
          f"{'PASS' if strict_on_measured else 'REJECT'}")
    print(f"  accept=['fable'] on the vendor-only one: "
          f"{'PASS' if strict_on_vendor else 'REJECT'}"
          f"  <- this REFUSES THE WHOLE EXPERIMENT if the CLI ever answers so")
    assert strict_on_measured and not strict_on_vendor

    assert IDENTITY_CHECKS["DeepSeek"]["reject"] == [], "brief's premise moved"
    assert len(IDENTITY_CHECKS["Fable"]["reject"]) == 4, "Fable's rejects moved"
    print("\n  DeepSeek reject list is empty; Fable's carries 4 terms -- that")
    print("  weakness is NOT reproduced in the new seat.")

    print(f"\n  verdict-bearing behaviours all held: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
