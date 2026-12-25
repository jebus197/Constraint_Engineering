# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 27257f376b1edcac8289b6b8051567b619bed3766fde1f1566a92f25922e214c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""E: is a clocked run that is carried on treated alike whether or not its close was cut off?
Plays the test's own PLAYS driver (nothing changed): leg 1 `clock` (time is up after round 0),
then leg 2 `on` (a carry-on with the default clock), once with leg 1 left to close and once with
leg 1 cut off in its close (`_post_convergence_sweep` patched to exit 137, as the `close` play does).
usage: python3 -B <this file>      from the project folder; asks no model; about 1 minute."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path.cwd()
spec = importlib.util.spec_from_file_location(
    "resumed", REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
plays = T.PLAYS
old = 'if HOW in ("close", "halt"):'
assert plays.count(old) == 1
plays = plays.replace(old, 'if HOW in ("close", "halt", "clockcut"):').replace(
    'if HOW == "clock":', 'if HOW in ("clock", "clockcut"):').replace(
    '"close", "halt", "clock", "fewer"', '"close", "halt", "clock", "clockcut", "fewer"')
assert plays.count('"clockcut"') == 3, plays.count('"clockcut"')
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qe_clock_"))
(tmp / "driver.py").write_text(plays)
def play(folder, how):
    r = subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(REPO), str(tmp / folder), how],
                       capture_output=True, text=True, timeout=600)
    (tmp / f"{folder}_{how}.txt").write_text(r.stdout + r.stderr)
    return r.returncode
def records(folder):
    d = tmp / folder
    rep = json.loads((d / "played_report.json").read_text()) if (d / "played_report.json").is_file() else None
    sig = json.loads((d / "completion_signal.json").read_text())
    ck = json.loads((d / "checkpoint.json").read_text())
    return rep, sig, ck
for folder, first in (("uncut", "clock"), ("cut", "clockcut")):
    c1 = play(folder, first)
    rep, sig, ck = records(folder)
    print(f"{folder}: leg 1 `{first}` exit {c1}; report {'none' if rep is None else len(rep['rounds'])} round(s), "
          f"stop {(rep or {}).get('stop_reason', '-')!s:.40} | signal {sig.get('status')} {str(sig.get('reason'))[:40]}")
    c2 = play(folder, "on")
    rep, sig, ck = records(folder)
    print(f"{folder}: leg 2 `on` exit {c2}; report {len(rep['rounds'])} round(s), carried_on_at "
          f"{rep.get('carried_on_at')}, stop {str(rep.get('stop_reason'))[:60]} | signal {sig.get('status')} "
          f"{str(sig.get('reason'))[:60]} | 'WALL_CLOCK_CAP' anywhere in the report: {'WALL_CLOCK_CAP' in json.dumps(rep)}")
