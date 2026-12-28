# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1149d037fe10a69f7c300f76b97686035d599703bbb9f24d5c00c5e13a29c3ab
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: the recorded deliberate breaks of the 2 files I repaired, each put into a COPY of the file and
shown to the tests named for it, called without pytest. A break that no test catches would mean my repair
made a test blind. Run: python3 -B <this file>"""
import json, os, pathlib, re, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
d = json.loads((pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text(encoding="utf-8"))
scr = pathlib.Path(tempfile.mkdtemp(prefix="fable_breaks_"))
(scr / ".claude" / "hooks").mkdir(parents=True)
base = dict(os.environ, PYTHONPATH=str(REPO), HOME=str(scr), CDSFL_CY_STATE=str(scr / "state.json"),
            CDSFL_CY_PARKED=str(scr / "PARKED"), CDSFL_CY_NO_PGREP="1", CDSFL_SHADOW_LOG_DIR=str(scr))
GATE_T = "bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py"
caught = total = 0
for group, body in d.items():
    for n, (file, name, find, put, test, *_) in enumerate(body["cases"]):
        if file not in ("bench/score_exam.py", "hooks/cy_monitor_gate.py"):
            continue
        if file.startswith("hooks") and group != "each session has its own count of refusals" and "corrupt pulse" not in name:
            continue                                   # the other gate groups have test files with fixtures of their own
        text = (REPO / file).read_text(encoding="utf-8")
        assert find in text, name
        folder = scr / f"case_{total}"
        folder.mkdir()
        broken = folder / pathlib.Path(file).name
        broken.write_text(text.replace(find, put), encoding="utf-8")
        if file.endswith("score_exam.py"):
            env, args = dict(base, FABLE_PREIMPORT=str(folder)), ["bench/tests/test_score_exam.py", test]
        else:
            env, args = dict(base, FABLE_GATE=str(broken)), [GATE_T, "TestASecondSessionDoesNotRenewTheLimits", "test_a_damaged_pulse"]
        out = subprocess.run([sys.executable, "-B", str(HERE / "call_tests.py"), *args], cwd=REPO, env=env,
                             capture_output=True, text=True, timeout=600).stdout
        m = re.search(r"called (\d+), failed (\d+)", out)
        total += 1
        ok = bool(m and int(m[2]) > 0)
        caught += ok
        print(f"{'CAUGHT    ' if ok else 'NOT CAUGHT'} | {file.split('/')[-1]} | {name} | {m[0] if m else out[-120:]}")
print(f"{caught} of {total} recorded breaks of the 2 repaired files are caught by the tests called")
