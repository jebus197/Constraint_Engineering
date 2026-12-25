# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e0a08acc814d7a90a75d07c19edeb10b9390d39a480d6609322d3b7586e10c8e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: an end the run's OWN signal calls INCOMPLETE, logged as "DONE ... its watch agrees".

usage: python3 -B qc_a_stalled_run_is_recorded_as_done_and_agreed.py <REPO>

Every archived completion_signal.json below bench/logs is given, unchanged, to the REAL
`read_outcome` of scripts/cy_watchdog_2026-10-02.py; the REAL `write_pulse` makes the pulse and
the REAL `classify` of bench/tools/cy_actuator_2026-11-03.py reads it with exit code 0, which
is what a run that returns from `run_experiment` exits with. Nothing is retyped.

FALSIFIED if any run whose own signal says a status other than CONVERGED is logged DONE.
Then the same for 1 made-up folder that holds the signal a stall stop writes today
(`signal_complete`: status INCOMPLETE; reason = the text `_check_stall_convergence` returns).
"""
import collections
import importlib.util
import json
import pathlib
import sys
import tempfile

REPO = pathlib.Path(sys.argv[1]).resolve()


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


W = _load(REPO / "scripts/cy_watchdog_2026-10-02.py", "cy_watchdog")
A = _load(REPO / "bench/tools/cy_actuator_2026-11-03.py", "cy_actuator")
DEAD = 2 ** 22 + 12345                                   # no such process


def row_for(folder: pathlib.Path):
    with tempfile.TemporaryDirectory() as tmp:
        log = pathlib.Path(tmp) / "console.log"
        verdict, detail = W.read_outcome(log, folder)
        pulse = pathlib.Path(tmp) / W.PULSE_NAME
        W.write_pulse(pulse, log=log, pid=DEAD, rounds=0, last_size=0, ended=True,
                      verdict=verdict, detail=detail)
        return verdict, A.classify(0, A.read_pulse(pathlib.Path(tmp)))


seen, wrong = collections.Counter(), []
signals = sorted((REPO / "bench" / "logs").glob("*/completion_signal.json"))
for sig in signals:
    try:
        s = json.loads(sig.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(s, dict) or sig.parent.is_symlink():
        continue
    verdict, row = row_for(sig.parent)
    status = s.get("status")
    seen[status, verdict, row["decision"]] += 1
    if status != "CONVERGED" and row["decision"] == "DONE":
        wrong.append((sig.parent.name, status, str(s.get("reason"))[:90], row["reason"]))
print(f"{sum(seen.values())} archived end signals, by (the run's own status, the watch, the row):")
for k, n in sorted(seen.items(), key=lambda kv: -kv[1]):
    print(f"  {n:4d}  {k}")
print(f"\nruns whose own signal does NOT say CONVERGED and that are logged DONE: {len(wrong)}")
for name, status, reason, said in wrong[:12]:
    print(f"  {name[:46]:46s} {status} | {reason}\n      -> DONE: {said}")

# the signal a stall stop writes today, word for word from the 2 functions that write it
with tempfile.TemporaryDirectory() as tmp:
    folder = pathlib.Path(tmp)
    reason = "STALL_CONVERGED: open_ch=3 static 3r, contested=1 static 3r, gamma=0.512 >= 0.5"
    (folder / "completion_signal.json").write_text(json.dumps(
        {"status": "INCOMPLETE", "reason": reason, "total_rounds": 5, "total_findings": 12}))
    verdict, row = row_for(folder)
    print(f"\na stall stop today: status INCOMPLETE, reason {reason!r}")
    print(f"  the watch: {verdict} | the row: {row['decision']}: {row['reason']}")
    made_up = row["decision"] == "DONE"
print()
print("FALSIFIED: an end the run itself calls INCOMPLETE is logged as DONE, 'the run completed "
      "and its watch agrees'" if (wrong or made_up) else
      "NOT FALSIFIED: no end the run itself calls other than CONVERGED is logged DONE")
