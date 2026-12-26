# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e7a3251c0fdaa40865e01f5433587523bddddd032027ce4c634a1d46c800c0b6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): can a fix that adds a real fault be CLOSED by the baseline excuse?

`bench/bugzilla_loop.run_verification` now excuses a failing static tool when the
fix "added no diagnostic", comparing (rule, message) pairs parsed by `_DIAGNOSTIC`.
The ruff pattern needs a rule code (`F401`, `E402` ...). Ruff 0.15 reports Python's
compile-time syntax errors as `invalid-syntax: ...`, WITHOUT a code, so the parse
drops them. On a target whose ruff already fails for another reason (both B20
targets do), such a fix parses as "0 new" and ruff is excused; mypy and bandit do
not see these errors at all. The patched module then cannot be compiled, so it
cannot be imported, and the finding is recorded CLOSED as "verified".

Imports the REAL module and the REAL targets. Prints FALSIFIED when any fix whose
patched source fails `compile()` is closed. Controls that must hold either way:
a neutral fix closes; a fix with a parse error mypy blocks on is refused.
test_cmd is None, so no pytest runs.  Run from the repository root:
    python3 -B <this file>
"""
import sys
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bugzilla_loop as bz  # noqa: E402  the real verifier

MEM = REPO / "bench/dm/_memory.py"
CORE = REPO / "bench/runner_core.py"
LOG = 'logger = logging.getLogger("cdsfl.memory")'
CORE_LINE = next(l for l in CORE.read_text().splitlines() if l.startswith("REPO_ROOT = "))

#: Each adds 1 function whose body Python refuses to compile. Neither shape is exotic:
#: a capture pattern placed before the last case, and a repeated mapping key.
CAPTURE = '''

def _kind(value):
    match value:
        case other:
            return other
        case 1:
            return "one"
'''
DUPKEY = '''

def _shape(row):
    match row:
        case {"kind": "a", "kind": "b"}:
            return 1
    return 0
'''
GLOBAL_LATE = '''

def _late():
    print(_seen)
    global _seen
'''
PARSE_ERROR = "\n\ndef _broken(:\n    return 1\n"


def fix(old, new, hint):
    return f"<<<< SEARCH {hint}\n{old}\n==== REPLACE\n{new}\n>>>>"


def attempt(target, old, new):
    a = bz.attempt_close({"finding_id": "T", "proposed_fix": fix(old, new, target.name)}, target)
    patched = target.read_text().replace(old, new, 1)
    try:
        compile(patched, str(target), "exec")
        compiles = "compiles"
    except SyntaxError as e:
        compiles = f"DOES NOT COMPILE ({e.msg})"
    return a.closed, compiles, a.reason.replace("\n", " | ")[:150]


wrong = []
cases = (
    ("neutral fix, _memory.py (must close)", MEM, LOG, LOG + "  # neutral", True),
    ("parse error, _memory.py (must be refused)", MEM, LOG, LOG + PARSE_ERROR, False),
    ("capture before last case, _memory.py", MEM, LOG, LOG + CAPTURE, False),
    ("repeated mapping key, _memory.py", MEM, LOG, LOG + DUPKEY, False),
    ("name used before global, _memory.py", MEM, LOG, LOG + GLOBAL_LATE, False),
    ("capture before last case, runner_core.py", CORE, CORE_LINE, CORE_LINE + CAPTURE, False),
)
for label, target, old, new, should_close in cases:
    closed, compiles, why = attempt(target, old, new)
    print(f"{label:44s} closed={closed!s:5s} {compiles}\n{'':44s} {why}")
    if closed != should_close:
        wrong.append(label)

print(f"FALSIFIED: {wrong}" if wrong else "NOT FALSIFIED: no uncompilable fix closed")
