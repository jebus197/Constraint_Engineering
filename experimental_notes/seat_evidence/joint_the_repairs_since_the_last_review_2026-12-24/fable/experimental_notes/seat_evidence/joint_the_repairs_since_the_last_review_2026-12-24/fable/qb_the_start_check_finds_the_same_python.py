# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b9f65687252ab195b1d4b9beeaa09c9b6daffc82542f3c7f9ae4d8b5d7824ae5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(a). The new start refusal runs the check on a repair with the environment the
seats get (R._seat_environment()), not with the one the author measured the 4 commands in.
Does `python3` under that environment still find pytest?  Imports pytest; runs no test."""
import os, pathlib, shlex, subprocess, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import experiment_11_orchestrator as O
env = {**O.seat_environment(), "PYTHONDONTWRITEBYTECODE": "1"}
gone = sorted(set(os.environ) - set(env)); changed = sorted(k for k in env if k in os.environ and env[k] != os.environ[k])
print("variables the seat environment drops:", len(gone), "| changes:", changed, "| adds:", sorted(set(env) - set(os.environ)))
probe = "import sys, pytest; print(sys.executable, sys.version_info[:3], 'pytest', pytest.__version__)"
for label, e in (("as the author measured (plain)", None), ("as the start check runs it", env)):
    r = subprocess.run(shlex.split("python3 -c") + [probe], cwd=REPO, capture_output=True, text=True, env=e)
    print(f"{label}: exit {r.returncode} {(r.stdout or r.stderr).strip()[-110:]}")
