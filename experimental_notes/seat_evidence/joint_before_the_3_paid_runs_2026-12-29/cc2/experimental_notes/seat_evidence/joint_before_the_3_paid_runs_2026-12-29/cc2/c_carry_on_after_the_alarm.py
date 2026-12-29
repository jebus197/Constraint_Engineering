# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dbb0e0ba4420d98bdf679c0ac7e322f63fd2d05c822a228d4244ad90ef9a0e8b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: what CDSFL_ARC_CARRY_ON leads to. The chain starts a run that the alarm stopped again with --resume and says
`it goes on where it stopped`. Here the real `run_experiment` does it, with the stand-ins for all reviewers out of
test_a_simulated_run_can_be_resumed_2026-11-08.py (its driver, `halt` and `on`); no Claude program and no paid service.
1. a run that the alarm of the irreducible queue halts in round 1, played to its end (its close and its report);
2. the same folder with --resume, as the chain does for CDSFL_ARC_CARRY_ON."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow_joint")
spec = importlib.util.spec_from_file_location("resumed", ROOT / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
resumed = importlib.util.module_from_spec(spec); spec.loader.exec_module(resumed)
from bench import paid_start


def play(tmp, how):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(ROOT), str(tmp / "played_20260101T000000Z"), how],
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout + r.stderr, round(time.time() - t0)


def stands(tmp):
    paid_start.LOGS = tmp
    run = tmp / "played_20260101T000000Z"
    report = json.loads((run / "played_report.json").read_text()) if (run / "played_report.json").exists() else {}
    said = json.loads((run / "completion_signal.json").read_text()) if (run / "completion_signal.json").exists() else {}
    return {"how_it_stands": paid_start.how_it_stands("played")[0], "rounds": len(report.get("rounds", [])), "halted": report.get("halted"),
            "halted_at_round": report.get("halted_at_round"), "convergence_reason": report.get("convergence_reason"),
            "status": said.get("status"), "reason": str(said.get("reason"))[:60], "carried_on_at": report.get("carried_on_at")}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="/tmp") as t:
        tmp = pathlib.Path(t).resolve()
        (tmp / "driver.py").write_text(resumed.PLAYS)
        for how, what in (("halt", "the alarm halts it in round 1; this driver also cuts it off in its close"),
                          ("on", "--resume: its close is made up for (as it should be), and now it is STOPPED"),
                          ("on", "--resume once more: this is what CDSFL_ARC_CARRY_ON does")):
            code, said, took = play(tmp, how)
            print(f"{how:5} code {code}, {took} s: {what}\n      {stands(tmp)}")
            if code not in (0, 137):
                print(said[-1500:])
