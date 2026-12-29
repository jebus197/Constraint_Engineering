# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c17a6a52abb2bdb674c5ba583226f3984bea68e261b74f30fdb4796d345c8387
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""E(a): how_it_stands with stand-in run folders, and what bench/arc_sequencer.sh does with each word."""
import os, sys, json, time, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import paid_start

NAME = "exp50_physics_exam_live"
def folder(logs: Path, stamp: str, *, checkpoint=True, signal=None, report=True, report_older=False, pause=None) -> Path:
    d = logs / f"{NAME}_{stamp}"; d.mkdir(parents=True)
    now = time.time()
    if report:
        (d / f"{NAME}_report.json").write_text("{}"); os.utime(d / f"{NAME}_report.json", (now - (60 if report_older else 0),) * 2)
    if checkpoint:
        (d / "checkpoint.json").write_text("{}"); os.utime(d / "checkpoint.json", (now - 30,) * 2)
    if signal is not None:
        (d / "completion_signal.json").write_text(json.dumps(signal))
    if pause is not None:
        (d / f"{NAME}_hil_r{pause:02d}.json").write_text(json.dumps({"hil_paused_at_round": pause, "hil_clause": "B27-curve"}))
    return d

CHAIN = {"NONE": "starts the leg", "BROKEN_OFF": "carries it on with --resume", "CONVERGED": "passes it over, goes on",
         "ENDED": "passes it over, goes on", "STOPPED": "halts every time: 'To run it anew, move that folder out of bench/logs first'"}
cases = {
 "no folder": dict(make=False),
 "killed in a round (no verdict, no report)": dict(report=False),
 "paused for a person, exit 42 (a record of the pause, no verdict)": dict(report=False, pause=8),
 "converged": dict(signal={"status": "CONVERGED", "reason": "BOTH GATES AGREE"}),
 "converged, cut off in its close (verdict, old report of a pause)": dict(signal={"status": "CONVERGED", "reason": "x"}, report_older=True),
 "all rounds used up": dict(signal={"status": "INCOMPLETE", "reason": "ROUNDS_USED_UP: all 16 rounds allowed were played and the 2 stop gates never agreed"}),
 "the 72 hours used up": dict(signal={"status": "INCOMPLETE", "reason": "WALL_CLOCK_CAP: 259300 s had passed, of 259200 s allowed, before round 9 could start"}),
 "nobody answered any more": dict(signal={"status": "INCOMPLETE", "reason": "all_models_failed"}),
 "the alarm of the irreducible queue": dict(signal={"status": "INCOMPLETE", "reason": "HALTED_IRREDUCIBLE_QUEUE_ALARM"}),
 "a stall the detector ended": dict(signal={"status": "INCOMPLETE", "reason": "STALL: contested for 3 rounds"}),
 "no reason recorded": dict(signal={"status": "INCOMPLETE", "reason": "UNRECORDED_STOP (the round loop exited by a path that names no reason; see the run log)"}),
 "a signal that is not JSON (cut off while written)": dict(signal=None, raw="{\"status\": \"CONV"),
}
for title, kw in cases.items():
    with tempfile.TemporaryDirectory() as t:
        paid_start.LOGS = Path(t)
        raw = kw.pop("raw", None)
        if kw.pop("make", True):
            d = folder(Path(t), "20261229T070000Z", **kw)
            if raw is not None:
                (d / "completion_signal.json").write_text(raw)
        try:
            word = paid_start.how_it_stands(NAME)[0]
        except Exception as e:
            word = f"RAISES {type(e).__name__}: {str(e)[:60]}"
        print(f"{title:66} -> {word:11} | the chain {CHAIN.get(word, 'halts: has not come to its end (bench/paid_start.py gives no answer)')}")
