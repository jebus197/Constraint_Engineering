# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: df8f883138a42feb68e1ee96373d5534dfc91ade0830b24bb8e5933e27e3112f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Where 2 rehearsed runs differ: report, saved state, end signal. The author's own rule for
"the same" is used (`_differs` of the test file: clock readings aside, the chain's seal aside).

    python3 -B qa_compare.py RUN_A RUN_B [name_of_experiment]
"""
import json, pathlib, re, sys
A, B = (pathlib.Path(x) for x in sys.argv[1:3])
NAME = sys.argv[3] if len(sys.argv) > 3 else "played"
_CLOCK = re.compile(r"elapsed|time|clock|duration|stamp|seconds|_s$|_at$|_utc$")


def _differs(a, b, at=""):
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted({*a, *b}) if not _CLOCK.search(k)
                for d in (_differs(a[k], b[k], f"{at}/{k}") if k in a and k in b
                          else [f"{at}/{k} is in {'A' if k in a else 'B'} only"])]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for n, (x, y) in enumerate(zip(a, b)) for d in _differs(x, y, f"{at}[{n}]")]
    return [] if a == b else [f"{at}: {str(a)[:110]!r} against {str(b)[:110]!r}"]


def record(run, file):
    text = (run / file).read_text()
    for form in {str(run.resolve()), str(run), str(run.resolve()).replace("/private/var/", "/var/")}:
        text = text.replace(form, "<RUN>")
    return json.loads(text)


total = 0
for file in ("runner_state.json", f"{NAME}_report.json", "completion_signal.json"):
    if not ((A / file).exists() and (B / file).exists()):
        print(f"{file}: in {'A' if (A / file).exists() else 'B' if (B / file).exists() else 'neither'} only")
        total += 1
        continue
    a, b = record(A, file), record(B, file)
    for r in (a, b):
        r.pop("merkle_chain", None)
    d = _differs(a, b)
    total += len(d)
    print(f"{file}: {len(d)} difference(s)")
    for line in d[:60]:
        print("    ", line)
print("FALSIFIED: the carried-on run is not the same run" if total else "NOT FALSIFIED: the same")
sys.exit(1 if total else 0)
