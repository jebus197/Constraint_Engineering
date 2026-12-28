# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1306cfc3e779989a8f400181871a176191db4d2552d52c7e3a91109621f1ca5b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6: 3 deliberate breaks of the repaired gate in scratch copies; the gate's tests must go red."""
import pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
SRC = (REPO / "hooks" / "cy_monitor_gate.py").read_text(encoding="utf-8")
TEST = REPO / "bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py"
CALL = pathlib.Path(__file__).with_name("fork_Q6_call_gate_tests.py")
BREAKS = [
    ("the paid launcher's name taken out of _RUNNER_PATTERNS",
     '("run_simulated_experiment.py", "launch_exp42.py", "pytest.*bench/tests")',
     '("run_simulated_experiment.py", "pytest.*bench/tests")', "paid_run_is_reported"),
    ("the count of a session is not looked up", "    mine = book.get(sess)\n", "    mine = None\n", "TestASecondSession"),
    ("the ceiling is read for no session", "total = session_spent(_session_of(key))", 'total = session_spent("nobody")', "TestASecondSession"),
    ("no session is ever forgotten", 'and isinstance(r.get("at"), (int, float)) and r["at"] >= limit}', 'and isinstance(r.get("at"), (int, float))}', "TestASecondSession"),
]
lost = 0
for label, old, new, only in BREAKS:
    assert SRC.count(old) == 1, label
    broken = pathlib.Path(tempfile.mkdtemp(prefix="q6_break_")) / "cy_monitor_gate.py"
    broken.write_text(SRC.replace(old, new), encoding="utf-8")
    out = subprocess.run([sys.executable, str(CALL), "--gate", str(broken), "--only", only, str(TEST)],
                         capture_output=True, text=True, timeout=300).stdout
    total = out.strip().splitlines()[-1]
    caught = " 0 failed" not in total
    lost += not caught
    print(f"{'CAUGHT' if caught else 'LOST  '} | {label} | {total}")
print(f"{len(BREAKS)} breaks, {lost} lost")
