# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e4c7fb12fcfe78123fc33aab8bdd11b116b3441a8d8eb4ec4aac1a866f639678
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(c): the watch gate played against stand-ins. Usage:

    python3 fork_Q6_gate_plays.py <path to cy_monitor_gate.py> [--limits-only]

Nothing here starts a run, a launcher or a Claude program. Every stand-in sleeps for seconds and is
killed; state, logs and (where said) the parked marker are scratch paths, so nothing is written to
~/.claude. `ps` cannot be executed inside this seat's fence (setuid), so `_is_shell` and
`_own_process_chain` take their failure arm here: a SHELL stand-in is KEPT in this copy and would be
dropped on his machine. That row is marked.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time

GATE = pathlib.Path(sys.argv[1]).resolve()
SCRATCH = pathlib.Path(tempfile.mkdtemp(prefix="fork_q6_gate_"))
(SCRATCH / "logs").mkdir()
NAME = "launch_exp42.py"


def load():
    spec = importlib.util.spec_from_file_location("gate_played", GATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def scratch_env(parked):
    """Scratch state and logs. `parked` None leaves HIS marker in force; a path overrides it."""
    os.environ["CDSFL_CY_STATE"] = str(SCRATCH / "state.json")
    os.environ["CDSFL_CY_LOGS"] = str(SCRATCH / "logs")
    os.environ.pop("CDSFL_CY_NO_PGREP", None)
    if parked is None:
        os.environ.pop("CDSFL_CY_PARKED", None)
    else:
        os.environ["CDSFL_CY_PARKED"] = parked


def seen_by_pgrep(pid, pattern=NAME, timeout=5.0):
    end_at = time.time() + timeout
    while time.time() < end_at:
        out = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True)
        if str(pid) in (out.stdout or "").split():
            return True
        time.sleep(0.1)
    return False


def end(p):
    try:
        p.kill()
    except Exception:
        pass
    try:
        p.wait(timeout=5)
    except Exception:
        pass


def hook(payload):
    r = subprocess.run([sys.executable, str(GATE)], input=json.dumps(payload), capture_output=True,
                       text=True, env=dict(os.environ), timeout=60)
    return r.returncode, (r.stderr or "").strip()


def part_parked():
    print("== A. IS IT LIVE? the hook itself, 1 stand-in naming the paid launcher alive, nothing running")
    marker = pathlib.Path.home() / ".claude" / "hooks" / ".cy_monitor_gate_PARKED"
    print(f"   his marker {marker}: {'EXISTS' if marker.exists() else 'absent'}")
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(40)", f"bench/{NAME}"])
    try:
        assert seen_by_pgrep(p.pid), "pgrep cannot see the stand-in"
        scratch_env(None)
        rc, err = hook({"session_id": "A"})
        print(f"   with his marker in force  : exit {rc}  stderr={err[:60]!r}")
        scratch_env(str(SCRATCH / "NOT_PARKED"))
        rc2, err2 = hook({"session_id": "A"})
        first = err2.splitlines()[0] if err2 else ""
        print(f"   with the marker overridden: exit {rc2}  stderr 1st line={first!r}")
        for line in err2.splitlines()[1:3]:
            print(f"      {line[:170]}")
    finally:
        end(p)
    return marker.exists(), rc, rc2


def part_kinds(gate):
    print("== B. WHAT COUNTS AS A RUN (marker overridden; `runner_processes()` of the gate itself)")
    scratch_env(str(SCRATCH / "NOT_PARKED"))
    own = SCRATCH / "own"
    own.mkdir()
    (own / NAME).write_text("import time\ntime.sleep(40)\n")
    (own / "notes_launch_exp42.py.txt").write_text("a note\n")
    py = sys.executable
    nap = "import time; time.sleep(40)"
    kinds = [
        # label, argv, names the launcher?, stdin pipe?
        ("python naming the launcher as an argument", [py, "-c", nap, f"bench/{NAME}"], True, False),
        ("tail -f on a file of that name", ["/usr/bin/tail", "-f", str(own / NAME)], True, False),
        ("cat of a note whose name holds the launcher's (then stdin)", ["/bin/cat", str(own / "notes_launch_exp42.py.txt"), "-"], True, True),
        ("grep FOR the name, reading stdin", ["/usr/bin/grep", NAME], True, True),
        ("own script named launch_exp42.py --dry-run (sleeps)", [py, str(own / NAME), "--dry-run"], True, False),
        ("a name the regex dot lets through: launch_exp42Xpy", [py, "-c", nap, "launch_exp42Xpy"], True, False),
        ("stopped (SIGSTOP) python naming the launcher", [py, "-c", nap, f"bench/{NAME}"], True, False),
        ("SHELL naming the launcher [ps is refused in this fence]", ["/bin/sh", "-c", f"sleep 40; true # {NAME}"], True, False),
        ("editor-shaped stand-in on bench/reference_runner_v3.py", [py, "-c", nap, "bench/reference_runner_v3.py"], False, False),
        ("py_compile-shaped stand-in on bench/reference_runner_v3.py", [py, "-c", nap, "-m", "py_compile", "bench/reference_runner_v3.py"], False, False),
    ]
    refused = named = 0
    for label, argv, names, pipe in kinds:
        p = subprocess.Popen(argv, stdin=subprocess.PIPE if pipe else subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if "SIGSTOP" in label:
                os.kill(p.pid, signal.SIGSTOP)
            visible = seen_by_pgrep(p.pid, NAME, timeout=3.0 if names else 1.0)
            reported = str(p.pid) in gate.runner_processes()
            if names:
                named += 1
                refused += reported
            print(f"   {'REPORTED AS A RUN' if reported else 'not reported     '} | pgrep sees it: {visible!s:5} | {label}")
        finally:
            if "SIGSTOP" in label:
                try:
                    os.kill(p.pid, signal.SIGCONT)
                except Exception:
                    pass
            end(p)
            for child in subprocess.run(["pgrep", "-P", str(p.pid)], capture_output=True, text=True).stdout.split():
                try:
                    os.kill(int(child), signal.SIGKILL)
                except Exception:
                    pass
    z = subprocess.Popen([py, "-c", "pass", f"bench/{NAME}"])
    time.sleep(1.0)
    reported = str(z.pid) in gate.runner_processes()
    print(f"   {'REPORTED AS A RUN' if reported else 'not reported     '} | zombie (exited, not reaped) naming the launcher")
    z.wait()
    scratch_env(str(SCRATCH / "NOT_PARKED"))
    code = ("import subprocess,sys,json;"
            "r=subprocess.run([sys.executable,sys.argv[1]],input=json.dumps({'session_id':'A'}),"
            "capture_output=True,text=True);print(r.returncode)")
    r = subprocess.run([py, "-c", code, str(GATE), f"a brief that names bench/{NAME}"],
                       capture_output=True, text=True, timeout=60)
    print(f"   hook started BELOW a process naming the launcher: exit {r.stdout.strip()} "
          "(0 = its own ancestor is not taken for a run)")
    print(f"   -> {refused} of {named} stand-ins that merely NAME the launcher are reported as a run "
          "(complete list above, no interval)")
    return refused, named


def play(gate, sessions, stops, churn=False):
    """`stops` Stop events per session, the sessions strictly taking turns. Refusals per session."""
    os.environ["CDSFL_CY_STATE"] = str(SCRATCH / f"state_{time.time_ns()}.json")
    out = {s: 0 for s in sessions}
    for i in range(stops):
        for s in sessions:
            pids = [str(50000 + i)] if churn else ["4242"]        # churn: a disjoint set every time
            refuse, used, total = gate.decide({"session_id": s}, [], [], pids)
            out[s] += bool(refuse)
    return out


def part_limits(gate):
    print("== C. ITS OWN LIMIT: MAX_REFUSALS", gate.MAX_REFUSALS, "per activity,",
          gate.MAX_REFUSALS_PER_SESSION, "per session; 400 Stop events per session, 1 false 'run' throughout")
    rows = [
        ("1 session, the same observation", ["A"], False),
        ("1 session, a disjoint observation every time", ["A"], True),
        ("2 sessions taking turns, the same observation", ["A", "B"], False),
        ("2 sessions taking turns, disjoint every time", ["A", "B"], True),
        ("3 sessions taking turns, the same observation", ["A", "B", "C"], False),
    ]
    worst = 0
    for label, sessions, churn in rows:
        got = play(gate, sessions, 400, churn)
        worst = max(worst, max(got.values()))
        print(f"   {label:48} refusals per session: {got}")
    return worst


if __name__ == "__main__":
    gate = load()
    print(f"gate under play: {GATE}")
    if "--limits-only" not in sys.argv:
        part_parked()
        part_kinds(gate)
    worst = part_limits(gate)
    left = subprocess.run(["pgrep", "-f", NAME], capture_output=True, text=True).stdout.split()
    print(f"== stand-ins still alive that name the launcher: {left}")
    assert worst <= gate.MAX_REFUSALS_PER_SESSION, (
        f"FALSIFIED: 1 session was refused {worst} times of 400, above the gate's own ceiling of "
        f"{gate.MAX_REFUSALS_PER_SESSION} per session: with a 2nd session taking turns neither limit binds")
    print(f"NOT FALSIFIED: no session was refused more than {gate.MAX_REFUSALS_PER_SESSION} times")
