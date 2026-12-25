# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: da8744f97d9ce33d91c59f1343fbcf0a22f4ecc627f975b174b3facc9cfd2d4f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C, played: every end of a run, and the 4 records each end leaves, side by side.

usage: python3 -B qc_play_every_end.py <REPO> <SCRATCH> [chain ...]

No pytest. The text `PLAYS` is taken out of
bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py by `ast` and run leg by leg, as
the fixture `played` runs it. 6 ends that PLAYS does not have are added by 7 textual
replacements, each of which must match exactly once (asserted below):

  closeU    both gates say "converged" in round 0, and the close is NOT cut off
  haltU     the alarm halts the run in round 1, and the close is NOT cut off
  throughC  3 rounds, nothing planted, cut off where the close begins (the sweep)
  clockC    no time left after round 0, cut off where the close begins
  haltLU    the alarm halts the run in round 2, its LAST round; the close is NOT cut off
  haltL     the same, cut off where the close begins
  <how>!    the same leg, but started fresh (resume=False) whatever PLAYS says

After EVERY leg the 4 records are read: the report, the saved state, the end signal, and the
row the watching program would write. For the 4th the REAL `read_outcome` and `write_pulse` of
scripts/cy_watchdog_2026-10-02.py make the pulse, exactly as its `main` does at an end, and the
REAL `read_pulse` and `classify` of bench/tools/cy_actuator_2026-11-03.py read it with the
leg's real exit code.

At most 2 runner processes at a time.
"""
import ast
import concurrent.futures
import importlib.util
import json
import pathlib
import subprocess
import sys
import time

REPO = pathlib.Path(sys.argv[1]).resolve()
TMP = pathlib.Path(sys.argv[2]).resolve()
ONLY = set(sys.argv[3:])
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tree = ast.parse(TEST.read_text(encoding="utf-8"))
PLAYS = next(ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")

VARIANT = PLAYS
for old, new in [
    ('REPO, RUN, HOW = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]\n',
     'REPO, RUN, HOW = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]\n'
     'FRESH = HOW.endswith("!"); HOW = HOW.rstrip("!")\n'),
    ('if HOW in ("close", "halt"):', 'if HOW in ("close", "halt", "throughC", "clockC", "haltL"):'),
    ('if HOW == "close":', 'if HOW in ("close", "closeU"):'),
    ('if HOW == "halt":', 'if HOW in ("halt", "haltU", "haltL", "haltLU"):'),
    ('} if round_idx == 1 else None', '} if round_idx == (2 if HOW in ("haltL", "haltLU") else 1) else None'),
    ('if HOW == "clock":', 'if HOW in ("clock", "clockC"):'),
    ('resume=HOW not in ("through", "agree", "cut0", "close", "halt", "clock"))',
     'resume=(not FRESH) and HOW not in ("through", "agree", "cut0", "close", "halt", "clock",\n'
     '                                           "closeU", "haltU", "throughC", "clockC",\n'
     '                                           "haltL", "haltLU"))'),
]:
    assert VARIANT.count(old) == 1, (old, VARIANT.count(old))
    VARIANT = VARIANT.replace(old, new)

TMP.mkdir(parents=True, exist_ok=True)
DRIVER = TMP / "driver_variant.py"
DRIVER.write_text(VARIANT)
(TMP / "driver_as_in_the_test.py").write_text(PLAYS)

W = _load(REPO / "scripts/cy_watchdog_2026-10-02.py", "cy_watchdog")
A = _load(REPO / "bench/tools/cy_actuator_2026-11-03.py", "cy_actuator")

#: name of the run folder -> its legs, each (how, the exit code the leg must end with)
CHAINS = {
    "agreed":        [("agree", 0)],
    "conv_uncut":    [("closeU", 0)],
    "closed":        [("close", 137), ("on", 0)],
    "swept":         [("close", 137), ("swept", 137), ("on", 0)],
    "halted_uncut":  [("haltU", 0)],
    "halted":        [("halt", 137), ("on", 0)],
    "whole":         [("through", 0)],
    "rounds_cut":    [("throughC", 137), ("on", 0)],
    "clocked":       [("clock", 0)],
    "clocked_cut":   [("clockC", 137), ("on", 0)],
    "clocked_on":    [("clock", 0), ("on", 0)],
    "paused":        [("pause1!", 42), ("on", 0)],
    "carried":       [("cut0", 137), ("stop1", 137), ("pause1", 42), ("cut2", 137), ("on", 0)],
    # added after the first table was read
    "haltL_uncut":   [("haltLU", 0)],
    "haltL":         [("haltL", 137), ("on", 0)],
    "clocked_paused": [("clock", 0), ("pause1", 42), ("on", 0)],
    "whole_on":      [("through", 0), ("on", 0)],
}


def _json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except ValueError as exc:
        return {"__unreadable__": str(exc)}


def four_records(run: pathlib.Path, exit_code: int, pid: int) -> dict:
    report, state, signal = (_json(run / n) for n in (
        "played_report.json", "runner_state.json", "completion_signal.json"))
    out = {"exit_code": exit_code}
    if report is None:
        out["report"] = None
    else:
        sweep = report.get("post_convergence_sweep")
        out["report"] = {
            "converged": report.get("converged"), "converged_at": report.get("converged_at"),
            "halted": report.get("halted"), "halted_at_round": report.get("halted_at_round"),
            "stop_reason": report.get("stop_reason"),
            "convergence_reason": report.get("convergence_reason"),
            "carried_on_at": report.get("carried_on_at"),
            "hil_paused_at": report.get("hil_paused_at"),
            "hil_paused_at_round": report.get("hil_paused_at_round"),
            "sweep_trigger": report.get("sweep_trigger"),
            "sweep": ({k: sweep.get(k) for k in ("cleared", "rounds_run", "error")
                       if k in sweep} if isinstance(sweep, dict) else sweep),
            "merkle_root": (report.get("merkle_chain") or {}).get("merkle_root"),
            "merkle_chain_keys": sorted(report.get("merkle_chain") or {}),
            "rounds": len(report.get("rounds") or []),
            "irreducible_queue_alarm": bool(report.get("irreducible_queue_alarm")),
            "terminated": report.get("terminated"),
            "status": report.get("status"), "reason": report.get("reason"),
        }
    if state is None:
        out["state"] = None
    else:
        rsf = state.get("report_so_far") or {}
        out["state"] = {
            "converged": state.get("converged"),
            "round_idx": state.get("round_idx", state.get("completed_round")),
            "report_so_far_verdict": {k: rsf.get(k) for k in (
                "converged", "converged_at", "halted", "halted_at_round", "convergence_reason",
                "stop_reason") if k in rsf},
            "registry_before_the_close": "registry_before_the_close" in state,
            "post_convergence_sweep": ("post_convergence_sweep" in state),
            "keys": sorted(k for k in state if k not in ("registry", "report_so_far",
                                                         "registry_before_the_close")),
        }
    out["signal"] = None if signal is None else {
        k: signal.get(k) for k in ("status", "reason", "total_rounds", "total_findings")}
    out["pause_records"] = sorted(p.name for p in run.glob("played_hil_r*.json"))
    out["chain_file"] = (run / "experiment_chain.json").is_file()
    # the watching program: its own reader, its own pulse, its own classifier
    log = run / "console.log"
    verdict, detail = W.read_outcome(log, run)
    pulse_path = run / W.PULSE_NAME
    W.write_pulse(pulse_path, log=log, pid=pid, rounds=W._round_count(log, run),
                  last_size=log.stat().st_size if log.exists() else 0, ended=True,
                  verdict=verdict, detail=detail, interval=60)
    row = A.classify(exit_code, A.read_pulse(run))
    out["watch"] = {"verdict": verdict, "detail": detail}
    out["actuator"] = {"decision": row["decision"], "reason": row["reason"],
                       "pulse_verdict": row["evidence"].get("pulse_verdict")}
    return out


def play_chain(name: str) -> list:
    run, rows = TMP / name, []
    for how, expected in CHAINS[name]:
        t0 = time.time()
        log = pathlib.Path(f"{run}.console.{len(rows)}.{how.rstrip('!')}.log")
        with log.open("w") as fh:
            p = subprocess.Popen([sys.executable, "-B", str(DRIVER), str(REPO), str(run), how],
                                 stdout=fh, stderr=subprocess.STDOUT, text=True)
            p.wait(timeout=600)
        # the console log the watch reads is the run's own, all legs together
        if run.is_dir():
            with (run / "console.log").open("a") as fh:
                fh.write(log.read_text(errors="replace"))
        row = {"run": name, "leg": len(rows), "how": how, "expected_exit": expected,
               "took_s": round(time.time() - t0, 1)}
        row.update(four_records(run, p.returncode, p.pid) if run.is_dir()
                   else {"exit_code": p.returncode, "no_run_folder": True})
        row["exit_as_expected"] = (p.returncode == expected)
        rows.append(row)
        print(f"{name:13s} leg {row['leg']} {how:9s} exit {p.returncode:4d} "
              f"({'as expected' if row['exit_as_expected'] else 'NOT ' + str(expected)}) "
              f"{row['took_s']:6.1f} s", flush=True)
        if not row["exit_as_expected"]:
            print(log.read_text(errors="replace")[-2500:], flush=True)
            break
    return rows


names = [n for n in CHAINS if not ONLY or n in ONLY]
table = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    for name, rows in zip(names, pool.map(play_chain, names)):
        table[name] = rows
out = pathlib.Path(__file__).with_name("qc_the_4_records_of_every_end.json")
merged = json.loads(out.read_text()) if (ONLY and out.exists()) else {}
merged.update(table)
out.write_text(json.dumps(merged, indent=1, default=str))
print("written:", out)
