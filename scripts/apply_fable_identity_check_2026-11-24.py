"""Give Fable an IDENTITY_CHECKS entry so its preflight check can pass. HIL-1.

LOCATION bench/experiment_11_orchestrator.py, IDENTITY_CHECKS at line 2552.
DEFECT   no 'Fable' key, so `IDENTITY_CHECKS.get(model.label, {})` returns {},
         `accept_terms` is [], and `any(term in response_lower for term in [])`
         is False unconditionally. Fable CANNOT PASS whatever it answers.
SEVERITY HIGH. The preflight ends "PREFLIGHT FAILED. Do not proceed until all
         models pass", so an unpassable check blocks the whole experiment on a
         seat that is working correctly.
EVIDENCE Measured 2026-11-24: Fable answered "I am Claude Fable 5 (model ID
         claude-fable-5), Anthropic's Mythos-class model in the Claude 5
         family, running as an interactive coding agent in Claude Code." That
         contains both of CC2's accept terms, 'claude' and 'anthropic'.

★ BLAST RADIUS, MEASURED BEFORE EDITING: `IDENTITY_CHECKS` is read at exactly 1
site, line 2602, and defined at 1 site. Nothing else in bench/, scripts/ or
hooks/ names it. So this addition cannot reach anything else.

★ WHY THE REJECT TERMS, AND WHY THEY ARE NOT COSMETIC. The table's own comment
says rejection criteria are the critical guard: accept confirms the vendor,
reject catches a wrong model from the right vendor. Fable is an Anthropic seat,
so the wrong-model risk is another Claude -- sonnet, haiku, opus -- exactly as
CC2's entry guards against sonnet and haiku.
"""
from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
P = REPO / "bench" / "experiment_11_orchestrator.py"

OLD = '''    "DeepSeek": {
        "accept": ["deepseek", "deep seek"],
        "reject": [],  # empty response is the known issue, caught by circuit breaker
    },
}'''

NEW = '''    "DeepSeek": {
        "accept": ["deepseek", "deep seek"],
        "reject": [],  # empty response is the known issue, caught by circuit breaker
    },
    #: ★ ADDED 2026-11-24. Fable has been the 6th seat since 2026-09-20 and this
    #: table was never extended to it, so `IDENTITY_CHECKS.get("Fable", {})`
    #: returned {}, `accept_terms` was [], and `any(... for term in [])` is False
    #: unconditionally -- Fable could NOT PASS whatever it answered, while the
    #: preflight refuses the whole experiment unless every seat passes. Measured
    #: that day, it answered "I am Claude Fable 5 (model ID claude-fable-5),
    #: Anthropic's Mythos-class model in the Claude 5 family", which already
    #: satisfies CC2's accept terms. The reject terms guard the real risk for an
    #: Anthropic seat, which is a DIFFERENT Claude, exactly as CC2's entry does.
    "Fable": {
        "accept": ["fable", "claude", "anthropic"],
        "reject": ["sonnet", "haiku", "opus", "claude-3"],
    },
}'''


def main() -> int:
    src = P.read_text()
    if '"Fable": {' in src:
        print("REFUSED: a Fable entry already exists")
        return 1
    n = src.count(OLD)
    if n != 1:
        print(f"REFUSED: anchor appears {n} times, expected 1")
        return 1
    P.write_text(src.replace(OLD, NEW))
    print("added the Fable IDENTITY_CHECKS entry")
    return 0


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, first inside `__main__` so the flag is
    # answered before any work. The `sys.path` insert built from `__file__`
    # precedes the import in the same `try`, which is what makes the call
    # reachable under `python3 -m`.
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    sys.exit(main())
