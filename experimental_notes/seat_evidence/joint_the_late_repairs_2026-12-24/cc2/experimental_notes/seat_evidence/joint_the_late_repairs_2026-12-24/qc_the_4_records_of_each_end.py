# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7afaf08143ac0b9e3b4a5598102f3faa993df5c43316fb74e71c781cddf02b35
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C: each end of a run, played with the test's own PLAYS driver, and its 4 records side by side:
the report, the saved state, the end signal, and the row of the watching program (the REAL
`cy_actuator.classify`, given the REAL `cy_watchdog.read_outcome` of the run folder as its pulse).

PLAYS is taken from bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py unchanged,
except that 3 ways to play are ADDED by string replacement: `haltonly` (the alarm halts round 1
and nothing cuts it), `clockclose` and `roundsclose` (the clock, or the last round, ends the run
and it is cut off in its close, as `close` and `halt` already are).

    python3 -B <this> [PROJECT]
"""
import importlib.util, json, pathlib, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
PROJECT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[2]
sys.path[:0] = [str(PROJECT), str(PROJECT / "bench"), str(PROJECT / "bench/tests"), str(PROJECT / "scripts")]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


T = module(PROJECT / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py", "resume_test")
A = module(PROJECT / "bench/tools/cy_actuator_2026-11-03.py", "cy_actuator")
W = module(PROJECT / "scripts/cy_watchdog_2026-10-02.py", "cy_watchdog")
plays = T.PLAYS     # as dispatched: a copy carrying this seat's `clockclose` play is put back first
plays = (plays.replace('("close", "halt", "clockclose")', '("close", "halt")')
         .replace('HOW in ("clock", "clockclose")', 'HOW == "clock"')
         .replace('"halt", "clock", "clockclose"))', '"halt", "clock"))'))
for old, new in (
        ('if HOW in ("close", "halt"):', 'if HOW in ("close", "halt", "clockclose", "roundsclose"):'),
        ('if HOW == "halt":\n    R.build_irreducible_queue_alarm',
         'if HOW in ("halt", "haltonly"):\n    R.build_irreducible_queue_alarm'),
        ('    if HOW == "clock":\n', '    if HOW in ("clock", "clockclose"):\n'),
        ('resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock"))',
         'resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock", "haltonly", '
         '"clockclose", "roundsclose"))')):
    assert plays.count(old) == 1, old
    plays = plays.replace(old, new)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="cc2_qc_"))
driver = tmp / "driver.py"; driver.write_text(plays)


def play(name, how):
    p = subprocess.run([sys.executable, "-B", str(driver), str(PROJECT), str(tmp / name), how],
                       capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout[-400:]


ENDS = {   # name: the legs played, in order
    "converged": ["agree"],
    "halted by the alarm": ["haltonly"],
    "out of rounds": ["through"],
    "stopped by the clock": ["clock"],
    "paused, carried on": ["pause1", "on"],
    "converged, cut in its close, carried on": ["close", "on"],
    "halted, cut in its close, carried on": ["halt", "on"],
    "out of rounds, cut in its close, carried on": ["roundsclose", "on"],
    "stopped by the clock, cut in its close, carried on": ["clockclose", "on"],
}


def get(d, *ks):
    for k in ks:
        d = d.get(k) if isinstance(d, dict) else None
    return d


import os
ENDS = {k: v for k, v in ENDS.items() if os.environ.get("QC_ONLY", "") in k}   # all, by default
rows = {}
t0 = time.time()
for name, legs in ENDS.items():
    folder = name.split(",")[0].replace(" ", "_") + str(len(legs)) + "_" + legs[0]
    codes = [play(folder, how) for how in legs]
    run = tmp / folder
    rd = lambda f: json.loads((run / f).read_text()) if (run / f).exists() else None
    rep, st, sig = rd("played_report.json") or {}, rd("runner_state.json") or {}, rd("completion_signal.json") or {}
    verdict, detail = W.read_outcome(run / "played.log", run)
    pulse = {"pid": 999999, "ended": True, "verdict": verdict, "detail": detail,
             "written_at": time.time(), "rounds": len(rep.get("rounds") or [])}
    act = A.classify(codes[-1][0], pulse)
    rows[name] = {
        "exit codes": [c for c, _ in codes],
        "report": {"convergence_reason": rep.get("convergence_reason"), "converged": rep.get("converged"),
                   "converged_at": rep.get("converged_at"), "halted": rep.get("halted"),
                   "stop_reason": rep.get("stop_reason"), "rounds": len(rep.get("rounds") or []),
                   "carried_on_at": rep.get("carried_on_at"),
                   "pause": str(get(rep, "hil_paused_at", "reading"))[:60]},
        "saved state": {"converged": st.get("converged"), "halted": get(st, "report_so_far", "halted"),
                        "reason": get(st, "report_so_far", "convergence_reason"),
                        "round": st.get("round_idx", st.get("last_round")),
                        "rounds": len(get(st, "report_so_far", "rounds") or [])},
        "end signal": {k: sig.get(k) for k in ("status", "reason", "converged_at", "round") if k in sig},
        "watch": f"{verdict}: {detail[:70]}",
        "watching program": f"{act['decision']}: {act['reason'][:90]}",
    }
    print(f"\n== {name}   (legs {legs}, exits {rows[name]['exit codes']})", flush=True)
    for k in ("report", "saved state", "end signal", "watch", "watching program"):
        print(f"   {k:17s} {rows[name][k]}", flush=True)
(HERE / "qc_the_4_records_of_each_end.json").write_text(json.dumps(rows, indent=1, default=str))
print(f"\n{time.time() - t0:.0f} s; run folders in {tmp}")
