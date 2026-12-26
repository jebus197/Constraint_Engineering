# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 34adca8ab3fa76b94f2f5426362d04d4b2b29c1e78c29a63611c9c0925da19ec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(c). FALSIFIER: a fix that leaves bench/dm/_memory.py impossible to import
is passed by bench/bugzilla_loop.py:run_verification, because ruff's exit 1 is excused on
the target's own F401 and the line ruff prints for the new fault carries no rule code.
Pass another bugzilla_loop.py as argv[1] to try a repaired copy.  Writes only in a
scratch folder.  No test command is given: `run_verification` runs it on the UNMODIFIED
target, so it could not notice either."""
import importlib.util, pathlib, py_compile, shutil, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "bench"))
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/bugzilla_loop.py"
spec = importlib.util.spec_from_file_location("bugzilla_loop_under_test", src)
B = importlib.util.module_from_spec(spec); sys.modules[spec.name] = B; spec.loader.exec_module(B)
target = REPO / "bench/dm/_memory.py"
FAULTS = {"assignment to __debug__": "\n\n__debug__ = False\n",
          "global declared after use": "\n\ndef _qa_added():\n    print(_qa_name)\n    global _qa_name\n",
          "nothing added (the control)": ""}
excused = 0
for label, tail in FAULTS.items():
    work = pathlib.Path(tempfile.mkdtemp(prefix="qa_c_"))
    try:
        fixed = work / target.name
        fixed.write_text(target.read_text() + tail)
        try:
            py_compile.compile(str(fixed), doraise=True, cfile=str(work / "x.pyc")); ok = True
        except py_compile.PyCompileError:
            ok = False
        v = B.run_verification(fixed, None, baseline_path=target)
        print(f"{label}: compiles={ok} outcome={v.outcome.name} excused={v.baseline_excused} "
              f"failures={[f[:90] for f in v.failures]}")
        if not ok and v.outcome.name == "PASS":
            excused += 1
        if ok and v.outcome.name != "PASS":
            print("   the control is refused: the check now refuses a healthy fix"); excused = -99
    finally:
        shutil.rmtree(work, ignore_errors=True)
print("FALSIFIED: %d fix(es) that cannot be imported were passed as verified" % excused
      if excused > 0 else "NOT FALSIFIED: no fix that cannot be imported was passed")
