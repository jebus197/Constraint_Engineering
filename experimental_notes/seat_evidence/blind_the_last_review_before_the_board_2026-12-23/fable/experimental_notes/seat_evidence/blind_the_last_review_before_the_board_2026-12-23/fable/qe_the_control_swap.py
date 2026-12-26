# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ddb411e7f341f35fc674215e0def15b15fc8bd63bd5c4275b5dd172d6afd478f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION E -- what the falsifier control's swap does, by execution.

REAL `_build_discrimination_overlay`, `_staged_run_folders`, `_retarget_falsifier` from
bench/reference_runner_v3.py, on a throwaway project and a throwaway staged-copies folder
(the module's `STAGED_TARGET_ROOT` is pointed at scratch IN THIS PROCESS only; no file of
the project and nothing under the real home is touched).

  a. 2 run folders have staged a file of the same name
  b. the staged copy DIFFERS from the project file (a seed, or a repair between 2 legs)
  c. a falsifier reads BOTH the project path and the staged path, written out in full
  d. a falsifier reaches the staged copy WITHOUT writing its folder out (`~`, Path.home())
"""
import os, pathlib, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import bench.reference_runner_v3 as R
from bench import falsifier_verify as FV

proj = pathlib.Path(tempfile.mkdtemp(prefix="fable_qe_proj_")).resolve()
staged = pathlib.Path(tempfile.mkdtemp(prefix="fable_qe_staged_")).resolve()
(proj / "bench").mkdir()
(proj / "bench/t.py").write_text("PROJECT TEXT\n")
for run, text in (("run_old", "STAGED BY AN OLDER RUN\n"), ("run_now", "STAGED NOW, AND IT DIFFERS\n")):
    (staged / run).mkdir(); (staged / run / "t.py").write_text(text)
FV.STAGED_TARGET_ROOT = str(staged)
os.environ["CDSFL_ALLOW_UNCONTAINED_OVERLAY"] = "1"      # scratch project; cp -c may not clone here

print("a. run folders seen for t.py:", R._staged_run_folders("t.py"))
ov = R._build_discrimination_overlay(proj, "bench/t.py", "CORRECTED TEXT\n")
twins = {d.name: (d / "t.py").read_text().strip() for d in sorted((ov / R._STAGED_MIRROR).iterdir())}
print("   stand-ins written in the overlay:", twins)
print("b. the staged copy the models reviewed said:", repr((staged / "run_now/t.py").read_text().strip()),
      "| the control's base text is the PROJECT file:", repr((proj / "bench/t.py").read_text().strip()))
both = (f"a = open('{proj}/bench/t.py').read()\n"
        f"b = open('{staged}/run_now/t.py').read()\n")
out, n = R._retarget_falsifier(both, proj, ov)
print(f"c. both paths written out: {n} swap(s); every read now lands in the overlay:",
      str(proj) not in out and str(staged) not in out)
exec_ns = {}
exec(out, exec_ns)
print("   the 2 reads agree:", exec_ns["a"] == exec_ns["b"], "->", repr(exec_ns["a"].strip()))
home_form = ("import os, pathlib\n"
             f"a = open('{proj}/bench/t.py').read()\n"
             f"b = (pathlib.Path(os.environ['FABLE_STAGED']) / 'run_now' / 't.py').read_text()\n")
out2, n2 = R._retarget_falsifier(home_form, proj, ov)
os.environ["FABLE_STAGED"] = str(staged)
ns2 = {}
exec(out2, ns2)
print(f"d. staged folder not written out: {n2} swap(s); project read ->", repr(ns2["a"].strip()),
      "| staged read ->", repr(ns2["b"].strip()))
mixed = ns2["a"] != ns2["b"]
print("   the falsifier now holds 2 DIFFERENT texts of 1 file in 1 arm:", mixed)
shutil.rmtree(ov, ignore_errors=True); shutil.rmtree(proj); shutil.rmtree(staged)
