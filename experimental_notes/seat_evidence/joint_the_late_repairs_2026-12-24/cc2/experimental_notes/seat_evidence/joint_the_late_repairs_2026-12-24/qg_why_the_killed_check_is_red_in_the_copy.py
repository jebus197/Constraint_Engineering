# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3b35b30adb56a40e04c225505822d2001e8023659a877eb29e4535b0358d925e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Item 42: why `test_a_killed_commit_check_is_not_written_down_as_a_pass` is red in the copy
that scripts/break_it_on_purpose_2026-12-23.py makes, and green in the project. Makes the copy
exactly as qg_item42_run_the_breaks_without_pytest.py does and calls the test with its traceback.
"""
import importlib.util, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("bop", REPO / "scripts/break_it_on_purpose_2026-12-23.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
print("NOT_COPIED:", sorted(B.NOT_COPIED))
base = pathlib.Path(tempfile.mkdtemp(prefix="cc2_why_"))
try:
    root = base / REPO.name; root.mkdir()
    for entry in REPO.iterdir():
        if entry.name not in B.NOT_COPIED:
            subprocess.run(["cp", "-Rc", str(entry), str(root / entry.name)], check=True)
    for t in (root / "bench" / "tests").glob("test_*.py"):
        text = t.read_text(encoding="utf-8")
        if B.LIVE_HOOKS in text:
            t.write_text(text.replace(B.LIVE_HOOKS, B.COPIED_HOOKS), encoding="utf-8")
    p = subprocess.run([sys.executable, "-B", str(HERE / "call_test_functions.py"),
                        "bench/tests/test_cy_is_mechanical_2026-12-01.py", *(sys.argv[1:] or ["test_a_killed_commit_check"])],
                       cwd=root, capture_output=True, text=True, timeout=300)
    print(p.stdout[-3000:]); print(p.stderr[-1500:])
    print("hooks/pre-commit identical:", (root / "hooks/pre-commit").read_bytes() == (REPO / "hooks/pre-commit").read_bytes())
finally:
    shutil.rmtree(base, ignore_errors=True)
