# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e0a2635eae3698794d838c8278d2601a7a90008155e8a3b0277d6346e023ed5b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Re-run of the other seat's finding 2, seat cc2: with CDSFL_SEAT_UNSEEN naming a project's `.git` and
`bench/results` (as `paid_start.prepared` sets it), the REAL `execute_python` refuses a read of each, still
allows an honest read of the project, and allows both reads when the variable is unset."""
import os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import falsifier_verify as fv
proj = pathlib.Path(tempfile.mkdtemp(prefix="cc2_f2_"))
(proj / "bench" / "results").mkdir(parents=True)
(proj / "bench" / "results" / "r.json").write_text("RESULT_MARKER")
(proj / "bench" / "runner_core.py").write_text("HONEST_MARKER")
subprocess.run(["git", "init", "-q", str(proj)], check=True)
reads = {p: f"print(open({str(proj / p)!r}).read())" for p in (".git/HEAD", "bench/results/r.json", "bench/runner_core.py")}
SEEN = {".git/HEAD": "ref: refs/heads", "bench/results/r.json": "RESULT_MARKER", "bench/runner_core.py": "HONEST_MARKER"}
def play():            # decided by the file's own content in the output, not by a refusal text
    return {p: ("read" if SEEN[p] in fv.execute_python(c, repo_root=str(proj), timeout=60) else "REFUSED")
            for p, c in reads.items()}
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join([str(proj / ".git"), str(proj / "bench" / "results")])
paid = play()
os.environ.pop("CDSFL_SEAT_UNSEEN")
free = play()
print("paid start:", paid)
print("unset     :", free)
ok = paid == {".git/HEAD": "REFUSED", "bench/results/r.json": "REFUSED", "bench/runner_core.py": "read"} and set(free.values()) == {"read"}
print("HOLDS" if ok else "FALSIFIED: the closed folders are not closed as stated")
