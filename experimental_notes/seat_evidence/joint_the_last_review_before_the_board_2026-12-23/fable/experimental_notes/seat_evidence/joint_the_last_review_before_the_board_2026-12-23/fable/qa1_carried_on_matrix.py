# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 93ccc23806b3749038648efbc075b94160ee2b502ae47b259bb90c9d0d513f84
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION A1. Is a carried-on run the same run as one that was never stopped?

Drives `experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py` (canned answers,
no key, no model, no network) through a list of ways of stopping a run, carries each on to
its end, and compares it with the same run played straight through, using the author's own
`compare_runs.py`. 1 process at a time. Everything is written OUTSIDE the project, in WORK.

    python3 -B qa1_carried_on_matrix.py WORK [GROUP ...]

A leg is the list of words given to the rehearsal tool after the folder and the rounds; every
leg but the first also gets `resume`. The last leg must end with exit 0.
"""
import json
import os
import pathlib
import subprocess
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[4]
TOOLS = REPO / "experimental_notes/evidence/rehearsal_2026-12-23"
WORK = pathlib.Path(sys.argv[1]).resolve()
WORK.mkdir(parents=True, exist_ok=True)

#: The stall clause would pause every whole run at its last round, so it is put out of reach
#: in BOTH runs of every pair; the rehearsed `pause=K` still fires.
NO_STALL = {"gamma_alt_earliest_round": 99}

#: group -> (environment, rounds, settings, {name: legs})
GROUPS = {
    "rich": ({"REHEARSE_RICH": "1"}, 4, NO_STALL, {
        "pause0": [["pause=0"], []],
        "pause1": [["pause=1"], []],
        "pause3": [["pause=3"], []],
        "cut0": [["stop=0"], []],
        "cut1": [["stop=1"], []],
        "cut3": [["stop=3"], []],
        "quit1": [["quit=1"], []],
        "quit3": [["quit=3"], []],
        "cut1_then_pause2": [["stop=1"], ["pause=2"], []],
        "cut1_twice": [["stop=1"], ["stop=1"], []],
        "cut1_then_quit1": [["stop=1"], ["quit=1"], []],
        "pause1_then_cut2": [["pause=1"], ["stop=2"], []],
    }),
    "default": ({}, 3, NO_STALL, {
        "pause1": [["pause=1"], []],
        "cut1": [["stop=1"], []],
    }),
    "relay": ({"REHEARSE_RICH": "1"}, 3, {**NO_STALL, "topology": "relay"}, {
        "pause1": [["pause=1"], []],
        "cut1": [["stop=1"], []],
        "quit1": [["quit=1"], []],
    }),
    "burst": ({"REHEARSE_RICH": "1"}, 4, {**NO_STALL, "burst_mode": "on"}, {
        "cut1": [["stop=1"], []],
        "cut2": [["stop=2"], []],
    }),
    # The stall clause LEFT IN REACH, as the start script leaves it: the whole run pauses by
    # itself at its last round (exit 42) and is then carried on. There is no whole run that
    # ends 0 to compare with, so the group's `whole` is the paused run and is expected 42.
    "natural": ({"REHEARSE_RICH": "1"}, 4, {}, {}),
}


def play(folder, rounds, env, settings, words):
    full = {**os.environ, **env, "REHEARSE_SETTINGS": json.dumps(settings)}
    r = subprocess.run([sys.executable, "-B", str(TOOLS / "rehearse_pause.py"), str(folder),
                        str(rounds), *words], env=full, capture_output=True, text=True)
    with open(f"{folder}.out", "a") as fh:
        fh.write(f"\n===== LEG {words} -> exit {r.returncode}\n{r.stdout}\n{r.stderr}")
    return r.returncode


def compare(a, b):
    r = subprocess.run([sys.executable, "-B", str(TOOLS / "compare_runs.py"), str(a), str(b)],
                       capture_output=True, text=True)
    return r.stdout + r.stderr


results = {}
for group in sys.argv[2:] or list(GROUPS):
    env, rounds, settings, cases = GROUPS[group]
    whole = WORK / f"{group}_whole"
    t0 = time.time()
    code = play(whole, rounds, env, settings, [])
    print(f"[{group}] whole: exit {code} in {time.time() - t0:.0f} s", flush=True)
    if code != 0:
        results[f"{group}/whole"] = f"DID NOT FINISH: exit {code}"
        continue
    for name, legs in cases.items():
        if os.environ.get("QA1_CASES") and name not in os.environ["QA1_CASES"].split(","):
            continue
        folder, codes = WORK / f"{group}_{name}", []
        for n, words in enumerate(legs):
            codes.append(play(folder, rounds, env, settings, words + (["resume"] if n else [])))
            if n == len(legs) - 1 or codes[-1] == 0:
                break
        said = compare(whole, folder) if codes[-1] == 0 else "(the last leg did not finish)"
        results[f"{group}/{name}"] = {"exit_codes": codes, "compared": said}
        lines = [x for x in said.splitlines() if x.strip()]
        head = [x for x in lines if not x.startswith("   ")]
        print(f"[{group}] {name}: exits {codes}", flush=True)
        for x in head:
            print(f"      {x}", flush=True)
(WORK / "matrix_results.json").write_text(json.dumps(results, indent=1))
print("DONE", flush=True)
