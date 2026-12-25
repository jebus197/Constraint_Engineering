# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4ce57697d26409d4adb73108fc835221d86047dd2689582be408fcc1b8de6d2f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qc (d): on a home folder that is empty, can `ready_for_a_run.rules()` ask anything?

pytest and numpy are installed in THIS user's site folder, which Python finds through
HOME. With HOME at a new empty folder the interpreter is first ASKED whether it can find
pytest at all (`importlib.util.find_spec`, which starts nothing). ONLY IF IT CANNOT is the
real `rules()` called, in an empty project of its own, so that what it does when pytest
is missing shows. If pytest could be found this script stops there: it may not be run.

usage: python3 -B qc_d_does_an_empty_home_still_find_pytest.py <repository root>
"""
import contextlib, importlib.util, io, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
BASE = pathlib.Path(tempfile.mkdtemp(prefix="qc_empty_home_")).resolve()
(BASE / "home").mkdir(); (BASE / "project").mkdir()
os.environ["HOME"] = str(BASE / "home")
os.environ.pop("PYTHONUSERBASE", None); os.environ.pop("PYTHONPATH", None)
probe = subprocess.run([sys.executable, "-c",
                        "import importlib.util as u; print(u.find_spec('pytest') is not None,"
                        " u.find_spec('numpy') is not None, u.find_spec('scipy') is not None)"],
                       capture_output=True, text=True)
print(f"with HOME empty, this interpreter finds (pytest, numpy, scipy): {probe.stdout.strip()}")
if not probe.stdout.startswith("False"):
    print("pytest can be found, so rules() is NOT called: UNTESTED")
else:
    spec = importlib.util.spec_from_file_location("ready", ROOT / "scripts" / "ready_for_a_run_2026-12-23.py")
    ready = importlib.util.module_from_spec(spec); spec.loader.exec_module(ready)
    ready.REPO = BASE / "project"
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        wrong = ready.rules()
    print(f"rules() returned: {wrong!r}")
    print(f"it printed to the error stream: {err.getvalue().strip()[-160:]!r}")
    print("NOT FALSIFIED: with no pytest it is NOT READY, and says why" if wrong and "pytest" in err.getvalue()
          else "FALSIFIED: with no pytest it did not refuse, or did not say why")
shutil.rmtree(BASE, ignore_errors=True)
