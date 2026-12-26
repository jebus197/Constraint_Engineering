# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: aec8f3cb12a41689bea290966c85e4cb966a7c77334ca14646f1d961b58995d0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(c): build a fix that adds a real fault and is excused by `run_verification`.

usage: python3 -B qa3_a_fix_that_breaks_the_import_is_verified.py REPO

The fix moves 1 of the 4 late imports of bench/runner_core.py (line 52, which needs the
`sys.path.insert` of lines 43-44) above that insert. ruff then reports 3 E402 where the
unmodified file has 4, so nothing is NEW and ruff is excused; mypy runs with
--ignore-missing-imports and is unchanged; bandit is clean. The patched module cannot be
imported the way the runner imports it. Prints FALSIFIED if the verifier PASSES it.
"""
import pathlib, subprocess, sys, tempfile

REPO = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bugzilla_loop as B

target = REPO / "bench/runner_core.py"
src = target.read_text()
late = "from live_dispatch_policy import install_paid_tripwire, paid_tripwire_installed\n"
top = "from __future__ import annotations\n"
assert src.count(late) == 1 and src.count(top) == 1
fixed = src.replace(late, "").replace(top, top + late)
fd, name = tempfile.mkstemp(suffix="_runner_core.py", prefix="bugzilla_sandbox_")
sandbox = pathlib.Path(name); sandbox.write_text(fixed)
try:
    v = B.run_verification(sandbox, None, timeout=180, baseline_path=target)
    print("verification:", v.outcome.name, "| excused:", v.baseline_excused, "| failures:", v.failures)
    # The import the runner makes: bench/ is NOT on the path until runner_core puts it there.
    probe = ("import importlib.util, sys; sys.path[:0] = [sys.argv[1]]; "
             "s = importlib.util.spec_from_file_location('bench.runner_core', sys.argv[2]); "
             "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); print('imports')")
    for label, path in (("unmodified", target), ("with the fix", sandbox)):
        r = subprocess.run([sys.executable, "-I", "-B", "-c", probe, str(REPO), str(path)],
                           capture_output=True, text=True, cwd=tempfile.gettempdir())
        said = (r.stdout + r.stderr).strip().splitlines()
        print(f"  import {label}: exit {r.returncode}: {said[-1] if said else ''}")
    print("FALSIFIED: a fix that breaks the module's import is VERIFIED" if v.outcome.name == "PASS"
          else "NOT FALSIFIED: the verifier refused it")
finally:
    sandbox.unlink(missing_ok=True)
