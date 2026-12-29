# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 901abe1c5dcf0b514ccf56dee23e4e6422e5628402dcf8f49d42e871ef6e430d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 970987e31ddf76b0e82391ce80557b3f04715d1bee1d0339b5b3fef53e6ad97e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E: made-up run folders, and how `how_it_stands` sees them. Nothing is started."""
import json, os, pathlib, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
from bench import paid_start as ps
N = "exp99_widget"
def play(title, runs):
    with tempfile.TemporaryDirectory() as t:
        ps.LOGS = pathlib.Path(t)
        for stamp, files in runs.items():
            f = ps.LOGS / f"{N}_{stamp}"; f.mkdir()
            for i, (name, said) in enumerate(files):
                p = f / name; p.write_text(said if isinstance(said, str) else json.dumps(said)); os.utime(p, (1e9 + i, 1e9 + i))
        try: s, folder = ps.how_it_stands(N); print(f"{title}: {s} {str(folder)[-16:]}")
        except BaseException as e: print(f"{title}: RAISED {type(e).__name__}: {str(e)[:120]}")
cp, rep = ("checkpoint.json", {"completed_round": 3}), (f"{N}_report.json", {})
def end(s, r=""): return ("completion_signal.json", {"status": s, "reason": r})
A, B = "20270101T000000Z", "20270102T000000Z"
play("nothing", {})
play("a folder without a checkpoint", {A: [("start_1.json", {})]})
play("killed in a round", {A: [cp]})
play("converged, killed in the closing sweeps", {A: [cp, end("CONVERGED")]})
play("converged", {A: [cp, end("CONVERGED"), rep]})
play("rounds used up", {A: [cp, end("INCOMPLETE", "ROUNDS_USED_UP: 16 of 16"), rep]})
play("72 hours used up", {A: [cp, end("INCOMPLETE", "WALL_CLOCK_CAP: 72 h"), rep]})
play("nobody answered", {A: [cp, end("INCOMPLETE", "all_models_failed"), rep]})
play("an alarm", {A: [cp, end("HALTED", "alarm"), rep]})
play("finished, and carried on by hand, killed", {A: [rep, end("INCOMPLETE", "ROUNDS_USED_UP"), cp]})
play("a verdict cut in half", {A: [cp, ("completion_signal.json", '{"status": "CONV'), rep]})
play("a checkpoint cut in half", {A: [("checkpoint.json", '{"completed_ro')]})
play("a finished one, then a newer start killed before its 1st round", {A: [cp, end("CONVERGED"), rep], B: [("start_1.json", {})]})
play("a finished one, then a newer broken one", {A: [cp, end("CONVERGED"), rep], B: [cp]})
play("another run with a longer name", {"live_" + A: [cp, end("CONVERGED"), rep]})
