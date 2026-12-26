# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5709a54ddf20d4246bb3c4fc4b16e04fd42c04aef3033cd442f4df10960c11bc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Each of my 3 repairs broken on purpose, as the rows I propose for deliberate_breaks: is the
break noticed by its test? Breaks the repaired copy in place, runs the test, restores it."""
import json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ROWS = json.loads((HERE / "proposed_break_rows.json").read_text())
RUN = {"bench/tools/sim_dispatch_shim.py": ["d_run_test.py", "repaired"],
       "bench/tools/orchestrator_sim.py": ["b_run_turn_tests.py", "repaired", "{t}"],
       "bench/tools/cy_actuator_2026-11-03.py": ["c_run_g6_tests.py", "repaired", "{t}"]}
for file, label, old, new, test in ROWS:
    p = HERE / "repaired" / file
    good = p.read_text(encoding="utf-8")
    assert good.count(old) == 1, (file, good.count(old))
    try:
        p.write_text(good.replace(old, new, 1), encoding="utf-8")
        args = [a.format(t=test) for a in RUN[file]]
        out = subprocess.run([sys.executable, str(HERE / args[0]), *args[1:]], capture_output=True, text=True, timeout=400).stdout
        noticed = "0 passed, 1 failed" in out
    finally:
        p.write_text(good, encoding="utf-8")
    print(f"{'NOTICED' if noticed else 'NOT NOTICED'}: {label} ({test})")
