# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 56ca3c58f1ae66de35847d60920e1a5e5df6e5e7b1a50852e3b632970873580a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION A (c). The repaired triage script on its 2 paths, in a copy without history.
Path 1: as it is here -> it must end with an error, print NO figure, and say why.
Path 2: with a stand-in for `git` on PATH that hands it a MADE-UP record of 16 failing
files, 5 of them among the 22 -> its own arithmetic must give 5 of 16 = 0.312500 and
Wilson [0.141646, 0.555956], the figures the brief publishes. Path 2 shows that the
script's reckoning is intact; it does NOT show that the record of 23 November holds
those 16 files (that needs the project's history, which this copy has not).

usage: python3 -B triage_script_both_paths.py <tree>
"""
import json, os, pathlib, shutil, stat, subprocess, sys, tempfile
TREE = pathlib.Path(sys.argv[1]).resolve()
S = TREE / "scripts/my_triage_covered_a_third_of_the_failing_files_2026-11-30.py"
r = subprocess.run([sys.executable, "-B", str(S)], capture_output=True, text=True, cwd=TREE)
print("PATH 1, no history: exit", r.returncode, "| a figure on stdout:", " of " in r.stdout, "| says why:", "CANNOT MEASURE HERE" in r.stderr)
print("   ", r.stderr.strip().splitlines()[-1][:150])
ok1 = r.returncode != 0 and " of " not in r.stdout and "history" in r.stderr

shared = ["bench/tests/test_additive_standard_2026-09-07.py::a", "bench/tests/test_help_never_acts_2026-09-11.py::b",
          "bench/tests/test_help_writers_rate_2026-09-17.py::c", "bench/tests/test_fresh_clone_is_actually_run_2026-09-11.py::d",
          "bench/tests/test_footline_is_read_from_the_footline_2026-09-17.py::e"]
other = [f"bench/tests/test_made_up_{i:02d}.py::t" for i in range(11)]
rec = {"commit": "made-up", "when": "2026-11-23T00:00:00+00:00", "exit_code": 1, "failed": 19, "errors": 0, "passed": 18400,
       "seconds": 9000.0, "failed_tests": shared + other + [shared[0] + "2", other[0] + "2", other[1] + "2"]}
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_git_"))
try:
    (tmp / "record.json").write_text(json.dumps(rec))
    g = tmp / "git"
    g.write_text(f"#!/bin/sh\ncat '{tmp / 'record.json'}'\n")
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    r2 = subprocess.run([sys.executable, "-B", str(S)], capture_output=True, text=True, cwd=TREE,
                        env={**os.environ, "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}"})
finally:
    shutil.rmtree(tmp, ignore_errors=True)
want = ["5 of 16 = 0.312500", "Wilson        [0.141646, 0.555956]"]
print("PATH 2, a made-up record of 16 files with 5 shared: exit", r2.returncode, "|", [w in r2.stdout for w in want])
for l in r2.stdout.splitlines():
    if " of 16" in l or "Wilson" in l or "Clopper" in l:
        print("   ", l.strip())
assert ok1 and r2.returncode == 0 and all(w in r2.stdout for w in want), "the script's 2 paths are not as claimed"
print("both paths as claimed")
