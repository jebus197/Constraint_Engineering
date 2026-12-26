# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b24145cb8c059eac9f358bd5454119a543bb235db5a99b053e721c14e7c262bc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER (C a/d): does ready_for_a_run say NOT READY when the Desktop writer refuses CORRECTLY
(its own exit 0) in a fresh clone? Runs the REAL rebuild() and main() of the dispatched script.
usage: python3 qc_a_correct_refusal_makes_it_not_ready.py REPO"""
import importlib.util, pathlib, subprocess, sys
repo = pathlib.Path(sys.argv[1]); here = pathlib.Path(__file__).resolve().parent
standin = here / "qc_stand_in_sync_in_a_fresh_clone.py"
r = subprocess.run([sys.executable, str(standin), str(repo)], capture_output=True, text=True)
print("the writer alone: exit", r.returncode, "|", r.stdout.strip()[:150])
spec = importlib.util.spec_from_file_location("ready", repo / "scripts" / "ready_for_a_run_2026-12-23.py")
ready = importlib.util.module_from_spec(spec); spec.loader.exec_module(ready)
row = (("the copies on his Desktop", (str(standin), str(repo))),)
wrong = ready.rebuild(row)
ready.REBUILDS = row; ready.rebuild.__defaults__ = (row,)
code = ready.main(["--rebuild"])
print("rebuild():", wrong, "| main --rebuild:", code)
if r.returncode == 0 and code == 1:
    print("FALSIFIED: a refusal its writer ends with 0 makes ready_for_a_run NOT READY, and "
          "chunked_suite/chunked_board then refuse to start with nothing wrong")
