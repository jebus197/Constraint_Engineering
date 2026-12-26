# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6d5c33ffdf338fb5d410edd41a0abfd80994f861a59c1d27af1a71966b003b1a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER. A run that pauses at its LAST round must still close when it is carried on.

Uses the author's rehearsal tool on the real runner: canned answers, no key, no model, no
network, everything written in WORK, outside the project. The stall clause is left as the
start script leaves it, so the 4-round run pauses by ITSELF after round 3 (exit 42), which at
4 rounds is the only round at which that clause can fire. It is then carried on.

Prints FALSIFIED and exits 1 if the carried-on leg does not end 0 with a final report that
holds all 4 rounds and the series the closing stage reports; exits 0 otherwise.

    python3 -B qa1_a_run_paused_at_its_last_round_is_carried_on.py WORK
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve()
REPO = HERE.parents[4]
TOOL = REPO / "experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py"
KEPT = HERE.parent / "qa1_rehearse_with_the_round_label_kept.py"
work = pathlib.Path(sys.argv[1]).resolve()
shutil.rmtree(work, ignore_errors=True)
work.mkdir(parents=True)
run = work / "paused_at_the_last_round"
env = {**os.environ, "REHEARSE_RICH": "1"}
env.pop("REHEARSE_SETTINGS", None)

first = subprocess.run([sys.executable, "-B", str(TOOL), str(run), "4"], env=env,
                       capture_output=True, text=True)
fired = [x.strip()[-45:] for x in (first.stdout + first.stderr).splitlines()
         if "FIRED ON EVIDENCE" in x]
print(f"leg 1: exit {first.returncode}; {fired[-1] if fired else 'no clause fired'}")
second = subprocess.run([sys.executable, "-B", str(KEPT), str(run), "4", "resume"],
                        env={**env, "REHEARSE_FIRST_ROUND": "3"}, capture_output=True, text=True)
said = second.stdout + second.stderr
error = next((x.strip() for x in said.splitlines() if "UnboundLocalError" in x), "")
print(f"leg 2, carried on: exit {second.returncode}{'; ' + error[:150] if error else ''}")
report = run / "rehearsal_report.json"
why = []
if first.returncode != 42:
    why.append("the run did not pause at its last round, so this proves nothing")
if second.returncode != 0:
    why.append("the carried-on leg did not end 0")
if not report.is_file():
    why.append("no final report was written")
else:
    r = json.loads(report.read_text())
    print(f"final report: {len(r.get('rounds', []))} rounds; carried_on_at "
          f"{r.get('carried_on_at')}; location_crit_series {r.get('location_crit_series')}")
    if len(r.get("rounds", [])) != 4:
        why.append("the final report does not hold 4 rounds")
    if len(r.get("location_crit_series") or []) != 4:
        why.append("the final report's location series does not cover the 4 rounds")
if why:
    print("FALSIFIED: " + "; ".join(why))
    sys.exit(1)
print("NOT FALSIFIED: paused at the last round, carried on, closed with its report")
