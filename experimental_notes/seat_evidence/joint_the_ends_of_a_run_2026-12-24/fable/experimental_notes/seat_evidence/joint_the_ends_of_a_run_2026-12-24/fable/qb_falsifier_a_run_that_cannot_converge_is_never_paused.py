# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9a7cb6f70acb7f977e7e384ec2bccc258c19bb3efef92eb7bc9b9d35cfecbee0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: a run that can no longer converge in the rounds it has is never paused, where nothing
# critical was found. 6 seats and 6 rounds, as proposed for B20; after round 1 the allowance of
# SILENT seats is used up (the notice, exit code 1). With 2 of 6 seats left the quiet window is
# ceil(3 * 6 / 2) = 9 rounds, more than the run has.
# usage: python3 -B <this file> [--repo TREE] [--silent N]     (default: the real tree, 4 silent)
#        1 run, about 30 s, no model is asked. The run is played by the test's own PLAYS driver.
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import play

a = sys.argv[1:]
repo = pathlib.Path(a[a.index("--repo") + 1]).resolve() if "--repo" in a else play.REPO
silent = int(a[a.index("--silent") + 1]) if "--silent" in a else 4
tmp = pathlib.Path(tempfile.mkdtemp(prefix="qb_cannot_converge_"))
what = (f'WHAT = lambda seat, rnd, how: ("notice1" if rnd > 1 and seat >= {6 - silent} '
        f'else "small" if rnd < 2 else "none")')
(tmp / "standin.py").write_text((HERE / "standin_template.py").read_text().replace("#WHAT#", what))
code, said = play.play(tmp, "run", "fresh", tmp / "standin.py", seats=6, repo=repo)
assert code in (0, 42), said[-2000:]
run = tmp / "run"
pauses = sorted(p.name for p in run.glob("played_hil_r*.json"))
record = json.loads((run / (pauses[0] if pauses else "played_report.json")).read_text())
gate = [(r["round"], r["hardened_gate_telemetry"].get("n_live"), r["hardened_gate_telemetry"].get("mode"))
        for r in record["rounds"]]
needs = [play_ for play_ in gate if play_[2] == "vacuous_curve_window_unmet"]
print(f"tree: {repo}\n{silent} of 6 seats silent after round 1; exit code {code}; rounds played {len(gate)}")
print("round, seats that answered, what the gamma gate said:", gate)
print("pause records:", pauses or "none", "| end:", record.get("stop_reason") or record.get("hil_clause"))
import importlib.util
spec = importlib.util.spec_from_file_location("runner_for_the_window", repo / "bench/reference_runner_v3.py")
window = None
try:
    sys.path[:0] = [str(repo), str(repo / "bench")]
    import reference_runner_v3 as R
    window = R.required_quiet_run(3, 6, 6 - silent)
except Exception as exc:                                  # the window is for the printed line only
    print("window not worked out:", exc)
print(f"quiet rounds the gate needs with {6 - silent} of 6 seats: {window}, rounds the run has: 6")
if window is not None and window > 6:
    assert pauses, (f"FALSIFIED: the run needed {window} quiet rounds and had 6, so it could not converge "
                    f"from round 2 on; it played {len(gate)} rounds, was never paused, and ended "
                    f"{record.get('stop_reason')!r}")
    print(f"clean: the run was paused after round index {pauses[0][-7:-5]}: {record.get('hil_clause')}")
else:
    assert not pauses, f"FALSIFIED the other way: a run that could still converge was paused: {pauses}"
    print(f"clean: the window fits, the run was not paused, converged_at = {record.get('converged_at')}")
