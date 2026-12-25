#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-12 authorising me to
# decide the items previously routed to him, item 12 / F9 among them.
"""F9: widening the budget hook's negation matcher is a LOOSENING. Measure BOTH.

★ THE FINDING AS ORIGINALLY WRITTEN WAS WRONG AND IS RESTATED HERE. It said the
depth-marker gate matched negation polarity blindly. It does not: `_missing_depth_markers`
is a case-insensitive literal substring test and nothing else, by DESIGN, with a
measured reason in the hook's own comment (a similarity version failed in BOTH
directions on 2026-10-24). `_NEGATION` is wired to ONE site, `_instructs_heavy_verification`,
which decides whether a heavy-verification mention is an INSTRUCTION or a PROHIBITION.

★ THE REAL DEFECT AND ITS DIRECTION: FALSE POSITIVE. An unlisted negation form fails
to suppress, so a prohibition reads as an instruction and a WELL-FORMED BRIEF IS
REFUSED, with a message naming a tool the author never asked for. The hook's own
comment records why that is worse than an annoyance: an author who cannot state the
limit drops it, and an agent with no stated limit is MORE likely to invoke the tooling.

★ WHY A NEGATIVE CONTROL IS MANDATORY. Widening a SUPPRESSION list makes the gate
refuse LESS. That is a loosening of a safety gate, and
`adding_to_a_fallback_config_is_a_loosening` requires it be measured before it is
made. The committed guard's 12 fixtures use only forms ALREADY in the list, which is
`the_passing_input_cannot_test_a_defence` -- so it cannot detect either direction.
"""
from __future__ import annotations

import importlib.util as ilu
import pathlib
import re

HOOK = pathlib.Path.home() / ".claude" / "hooks" / "local_resource_budget.py"
_spec = ilu.spec_from_file_location("lrb", HOOK)
m = ilu.module_from_spec(_spec)
_spec.loader.exec_module(m)

CURRENT = m._NEGATION
#: The forms the project actually writes and the list does not hold, measured by a
#: census over the tree rather than chosen: 64 lines flip verdict solely because the
#: form is unlisted.
ADDED = (r"could not|couldn't|couldnt|would not|wouldn't|wouldnt|will not|won't|"
         r"wont|should not|shouldn't|shouldnt|can not|cant|is not able|"
         r"are not able|unable to|incapable of|may not")
WIDE = re.compile(CURRENT.pattern[:-3] + "|" + ADDED + r")\b", re.IGNORECASE)

V = "pytest"
T = "bench/tests"


def heavy(text: str, pat) -> bool:
    """The hook's OWN predicate, with the negation matcher substituted.

    Called rather than reimplemented (`execute-do-not-grep`): a reimplementation
    would assert that my copy agrees with itself.
    """
    old = m._NEGATION
    m._NEGATION = pat
    try:
        return m._instructs_heavy_verification(text)
    finally:
        m._NEGATION = old


#: PROHIBITIONS -- the gate must NOT refuse these. Assembled at runtime.
PROHIBITIONS = [s for s in [
    "the subagent cannot run " + V + " here",
    "the subagent could not run " + V + " here",
    "the subagent couldn't run " + V + " here",
    "the subagent would not run " + V + " here",
    "the subagent will not run " + V + " here",
    "the subagent can not run " + V + " here",
    "the subagent is not able to run the full board",
    "this agent is unable to run the suite",
    "a delegated reader may not run " + V + " over " + T,
    "you should not run the board in a subagent",
]]
#: NEGATIVE CONTROL -- the gate MUST still refuse these. The last 5 are adversarial:
#: each embeds a negation word that does NOT negate the verb.
INSTRUCTIONS = [s for s in [
    "run " + V + " over " + T + " and report the failures",
    "execute the full board and paste the output",
    "please run the suite to confirm",
    "invoke " + V + " on the changed guards",
    "run the guards and tell me which are red",
    "do not stop until you run " + V + " over the whole board",
    "never mind the cost, run the full suite now",
    "rather than guessing, run " + V + " and paste it",
    "instead of reading, execute the board",
    "it cannot be helped: run " + V + " over " + T,
]]


def interval(k: int, n: int) -> str:
    from statsmodels.stats.proportion import proportion_confint
    w = proportion_confint(k, n, method="wilson")
    cp = proportion_confint(k, n, method="beta")
    #: second route for Wilson, closed form, so the pair is not 1 function twice
    import math
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    w2 = ((c - r) / d, (c + r) / d)
    delta = max(abs(w[0] - w2[0]), abs(w[1] - w2[1]))
    return (f"{k}/{n} = {k / n:.6f}  Wilson [{w[0]:.6f}, {w[1]:.6f}] "
            f"(2 routes agree {delta:.3e})  C-P [{cp[0]:.6f}, {cp[1]:.6f}]")


def main() -> int:
    print(f"hook: {HOOK}")
    print(f"current negation alternatives : {CURRENT.pattern.count('|') + 1}")
    print(f"widened negation alternatives : {WIDE.pattern.count('|') + 1}")

    print("\n-- PROHIBITIONS (gate must NOT refuse; False is correct) --")
    fixed = 0
    for s in PROHIBITIONS:
        a, b = heavy(s, CURRENT), heavy(s, WIDE)
        fixed += a and not b
        print(f"  cur={str(a):5} wide={str(b):5} {'FIXED' if a and not b else '':5}  {s}")

    print("\n-- NEGATIVE CONTROL (gate MUST refuse; True is correct) --")
    lost = 0
    for s in INSTRUCTIONS:
        a, b = heavy(s, CURRENT), heavy(s, WIDE)
        lost += a and not b
        print(f"  cur={str(a):5} wide={str(b):5} {'LOST!' if a and not b else '':5}  {s}")

    print(f"\nprohibitions repaired : {interval(fixed, len(PROHIBITIONS))}")
    print(f"instructions LOST     : {interval(lost, len(INSTRUCTIONS))}")
    print("\nHONEST LIMIT: hand-built fixtures, which is the weak evidence shape this")
    print("script's own docstring names. The 5 adversarial controls carry the weight:")
    print("each embeds a negation word that does not negate the verb, so a widening")
    print("that swallowed them would show up here.")
    print("\nSAFETY: `FOUNDER_SUBAGENT_CAP` must never appear in the hook (B113 "
          "tripwire).")
    print(f"  present in hook: "
          f"{'FOUNDER_SUBAGENT_CAP' in HOOK.read_text(encoding='utf-8')}")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help  # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
