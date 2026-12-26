# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8c891cea0c2bab626f989a96d47d26c8873973849b4466596345e37b59b90331
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION G. Would the start route accept a settings file? Checked with the route's own code.

1. The start script's key check is LIFTED from the script (the Python between `<<'PY'` and
   `PY`) and run on the file, not retyped.
2. The launcher's 2 refusals are asked of the real modules: a key that is not a field of
   `RunnerConfig`, and `apply_back_command_fits_timeout` on the `test_cmd`.
3. Every file the settings name exists, and every test file named imports the target.
Neither start script, nor the launcher, nor pytest is run.

    python3 -B qg_the_settings_files_are_accepted.py FILE [FILE ...]      exit 1 if any is refused
"""
import dataclasses
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
os.chdir(REPO)
for name in [n for n in os.environ if n.endswith("_API_KEY")]:
    del os.environ[name]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R  # noqa: E402

START = (REPO / "scripts/launch_the_orchestrator_run_v2_2026-11-24.sh").read_text()
KEY_CHECK = re.search(r"<<'PY'\n(import json, sys\n.*?)\nPY\n", START, re.S).group(1)
FIELDS = {f.name for f in dataclasses.fields(R.RunnerConfig)}
refused = 0
for arg in sys.argv[1:]:
    why = []
    r = subprocess.run([sys.executable, "-", arg], input=KEY_CHECK, capture_output=True, text=True)
    if r.returncode != 0:
        why.append(f"the start script's key check: {r.stderr.strip()[:200]}")
    s = {k: v for k, v in json.load(open(arg)).items() if not k.startswith("_")}
    unknown = sorted(set(s) - FIELDS)
    if unknown:
        why.append(f"the launcher: --settings names what the runner does not have: {unknown}")
    fits, said = R.apply_back_command_fits_timeout(s.get("test_cmd"))
    if not fits:
        why.append(f"the launcher: {said[:150]}")
    target = s.get("test_article", "")
    for rel in [target, *s.get("context_files", [])]:
        if not (REPO / rel).is_file():
            why.append(f"{rel} is not a file")
    tests = [w for w in shlex.split(s.get("test_cmd") or "") if w.endswith(".py")]
    if not tests:
        why.append("test_cmd names no test file")
    module = target[:-3].replace("/", ".")
    for t in tests:
        if not (REPO / t).is_file():
            why.append(f"{t} is not a file")
        elif module.split(".")[-1] not in (REPO / t).read_text():
            why.append(f"{t} never names {module}")
    if s.get("extension_cap") != s.get("max_rounds"):
        why.append("extension_cap differs from max_rounds")
    refused += bool(why)
    print(f"{'REFUSED ' if why else 'ACCEPTED'} {arg}")
    for w in why:
        print(f"    {w}")
    if not why:
        print(f"    target {target}; {s['max_rounds']} rounds; cap {s.get('wall_clock_cap_s')} s; "
              f"burst {s.get('burst_mode')}; {len(tests)} test file(s); "
              f"hil_interaction {sorted(s['hil_interaction'])}")
sys.exit(1 if refused else 0)
