# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b1b71108fad4f45561476c0c22a9f383ae0f459a7eaaba220bdf8ae8b53fd7d2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION C(c) and C(d): run the REAL rebuild programs twice in a copy of the project.

    python3 -B qc_run_the_rebuilds_twice.py CLONE HOME

CLONE is a copy of the project with a git history of its own, outside the project.
HOME is the home folder the programs are given: a folder that does not exist (a
machine that is not his), or an empty one. The Python packages of this machine stay
reachable through PYTHONUSERBASE, so that only what a HOME holds is taken away.

The row that counts the board's tests is LEFT OUT: it starts pytest, which this
round may not run. Everything else is `ready_for_a_run.rebuild()` itself.

After each pass it prints what differs from the last commit, with a digest, so that
a 2nd pass that writes again, or writes something else, shows.
"""
import hashlib
import importlib.util
import os
import pathlib
import site
import subprocess
import sys

CLONE = pathlib.Path(sys.argv[1]).resolve()
#: QC_NO_USERBASE=1 takes the packages of the user site away as well, as on a machine
#: whose home folder is empty: only what the interpreter itself carries is left.
if os.environ.get("QC_NO_USERBASE") != "1":
    os.environ["PYTHONUSERBASE"] = site.getuserbase()
os.environ["HOME"] = sys.argv[2]
os.environ.pop("PYTEST_CURRENT_TEST", None)

spec = importlib.util.spec_from_file_location(
    "ready", CLONE / "scripts" / "ready_for_a_run_2026-12-23.py")
ready = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ready)
assert ready.REPO == CLONE
rows = tuple(r for r in ready.REBUILDS if "precommit_gate_cost" not in r[1][0])
print(f"{len(rows)} of {len(ready.REBUILDS)} rows are run; HOME={os.environ['HOME']} "
      f"(exists: {pathlib.Path(os.environ['HOME']).exists()})")


def differs():
    r = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=CLONE,
                       capture_output=True, text=True)
    out = {}
    for line in r.stdout.splitlines():
        p = CLONE / line[3:]
        out[line] = hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.is_file() else "-"
    return out


seen = {}
for n in (1, 2):
    print(f"\n===== PASS {n} =====")
    wrong = ready.rebuild(rows)
    now = differs()
    print(f"--- pass {n}: rebuild() named {len(wrong)} thing(s) not in order; "
          f"{len(now)} path(s) differ from the last commit")
    for line, digest in sorted(now.items()):
        mark = "" if seen.get(line) in (None, digest) else "   <- ANOTHER CONTENT THAN IN PASS 1"
        new = "" if n == 1 or line in seen else "   <- NEW IN PASS 2"
        print(f"      {line}  {digest}{mark}{new}")
    if n == 2 and now == seen:
        print("NOT FALSIFIED: the 2nd pass left every file as the 1st had left it")
    elif n == 2:
        print("FALSIFIED: the 2nd pass wrote something the 1st had not")
    seen = now
