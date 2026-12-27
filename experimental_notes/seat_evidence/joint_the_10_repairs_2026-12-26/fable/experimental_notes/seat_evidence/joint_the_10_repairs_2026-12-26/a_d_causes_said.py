# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ecdfd56cce38ee7adb9227ac8fc089754ea09f71b2abf501faaea37df68e4dc3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(d): what `_rejection_lines` says for scores that `compute_sk` itself returns, cause by cause.
Each case is produced by the scorer, not written by hand. Prints the line the author would read.
Needs CDSFL_SHADOW_LOG_DIR."""
import contextlib
import io
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import reference_runner_v3 as R  # noqa: E402

SRC = "def f(a, b):\n    return a / b\n\n\ndef g(a):\n    return a\n"
with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
    base = R._capture_baseline(SRC, source_path="toy.py")
FIX = "<<<< SEARCH\n    return a / b\n====\n    return a / b if b else 0\n>>>> REPLACE"
cases = {
    "tried and cures": dict(fix=FIX, baseline=base, outcome="FIX_CURES_ITS_OWN_FALSIFIER"),
    "tried, does not cure": dict(fix=FIX, baseline=base, outcome="FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"),
    "untried": dict(fix=FIX, baseline=base, outcome=None),
    "broke after the baseline": dict(fix=FIX, baseline=base, outcome="INDETERMINATE_PROBE_BROKEN_AFTER_BASELINE"),
    "no baseline at all, untried": dict(fix=FIX, baseline={}, outcome=None),
    "no baseline at all, cures": dict(fix=FIX, baseline={}, outcome="FIX_CURES_ITS_OWN_FALSIFIER"),
    "no block": dict(fix="replace the division by a guarded one", baseline=base, outcome=None),
    "syntax broken": dict(fix="<<<< SEARCH\n    return a / b\n====\n    return a / (\n>>>> REPLACE", baseline=base, outcome=None),
}
for name, c in cases.items():
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        r = R.compute_sk(c["fix"], SRC, "toy.py", baseline=c["baseline"], fix_efficacy_outcome=c["outcome"])
    for status in ("CONFIRMED",):
        lines = R._rejection_lines({"status": status, "falsifier_verdict": "CONFIRMED",
                                    "sk_result": {"tristate": r.tristate, "gate_details": r.gate_details}})
        print(f"{name:28} {r.tristate:10} sk={r.sk:.2f} | {(lines or ['(no line)'])[0][:210]}")
