# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b6829d30cda9c630624516ab2217eb05c5a4897b7537dc6cfa8d8efb231829cf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""_at_work of bench/experiment_11_orchestrator.py with a played clock: parts of an answer arrive at the given seconds; printed is the
longest time without a line in the log, against the 20 minutes (1200 s) after which the watch of a run calls a stall."""
import os, pathlib, sys, types
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import experiment_11_orchestrator as O
now, lines = [0.0], []
O.time = types.SimpleNamespace(monotonic=lambda: now[0])
O._log = lambda s: lines.append(now[0])
for name, parts in (("a part every 30 s for 40 minutes", list(range(30, 2401, 30))),
                    ("parts at 590 s and 1250 s (2 pauses of about 10 minutes)", [590, 1250]),
                    ("parts at 599 s, 1210 s and 1800 s", [599, 1210, 1800]),
                    ("no part for 40 minutes, then the answer", [2400])):
    now[0] = 0.0; lines.clear()
    came = O._at_work("x")
    for t in parts:
        now[0] = float(t); came()
    marks = [0.0] + lines + [float(parts[-1])]
    longest = max(b - a for a, b in zip(marks, marks[1:]))
    print(f"{name}: lines at {[int(x) for x in lines]}; longest time without a line {longest:.0f} s -> {'STALL by the watch' if longest >= 1200 else 'no stall'}")
