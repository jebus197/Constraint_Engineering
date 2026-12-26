# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dc3b51ed56e49c1835b9b035361f3b8f493024cebebb9df73ac7d69d56a42dc7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a) and A(b): what a run says about itself after a stop, against the same run never
stopped. Plays legs of `plays_with_a_sweep_that_acts.py` (the author's PLAYS, 3 changes)
in TMP, 1 process at a time, and compares report, runner_state.json and
completion_signal.json key by key, clock readings and the Merkle chain aside, exactly as
the author's own `_differs` does.

    python3 -B <this file> TMP SCENARIO      SCENARIO in: whole pause0 pause2 sweepcut aftersweep
"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
REPO = Path.cwd()
DRIVER = Path(__file__).with_name("plays_with_a_sweep_that_acts.py")
TMP = Path(sys.argv[1]); TMP.mkdir(parents=True, exist_ok=True)
_CLOCK = re.compile(r"elapsed|time|clock|duration|stamp|seconds|_s$|_at$|_utc$")

def _differs(a, b, at=""):
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted({*a, *b}) if not _CLOCK.search(k)
                for d in (_differs(a[k], b[k], f"{at}/{k}") if k in a and k in b
                          else [f"{at}/{k} is in 1 of them only"])]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for n, (x, y) in enumerate(zip(a, b)) for d in _differs(x, y, f"{at}[{n}]")]
    return [] if a == b else [f"{at}: {str(a)[:90]} against {str(b)[:90]}"]

def play(name, how, rounds=3):
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-B", str(DRIVER), str(REPO), str(TMP / name), how],
                       capture_output=True, text=True, timeout=580,
                       env={**os.environ, "ROUNDS": str(rounds)})
    print(f"  leg {name:10s} {how:10s} exit {r.returncode}  {time.monotonic() - t:5.1f} s")
    (TMP / f"{name}_{how}.log").write_text(r.stdout + r.stderr)
    return r.returncode

def record(name, file):
    p = TMP / name / file
    return json.loads(p.read_text().replace(str(TMP / name), "<RUN>")) if p.exists() else None

def compare(name, against="whole"):
    for f in ("played_report.json", "runner_state.json", "completion_signal.json"):
        a, b = record(against, f), record(name, f)
        if a is None or b is None:
            print(f"  {f}: missing in {'whole' if a is None else name}")
            continue
        for x in (a, b):
            x.pop("merkle_chain", None)
        d = _differs(a, b)
        print(f"  {f}: {len(d)} difference(s)")
        for line in d[:25]:
            print(f"     {line}")

how = sys.argv[2]
if how == "whole":
    play("whole", "through")
elif how in ("pause0", "pause2"):
    play(how, how); play(how, "on"); compare(how)
elif how == "sweepcut":
    play(how, "sweepcut2"); play(how, "on"); compare(how)
elif how == "irqwhole":
    play(how, "through")
elif how == "irqsweepcut":
    play(how, "sweepcut2"); play(how, "on"); compare(how, against="irqwhole")
elif how == "irqlastwhole":
    play(how, "through")
elif how == "irqlastsweepcut":
    play(how, "sweepcut2"); play(how, "on"); compare(how, against="irqlastwhole")
elif how == "aftersweep":
    play(how, "aftersweep"); play(how, "on"); compare(how)
