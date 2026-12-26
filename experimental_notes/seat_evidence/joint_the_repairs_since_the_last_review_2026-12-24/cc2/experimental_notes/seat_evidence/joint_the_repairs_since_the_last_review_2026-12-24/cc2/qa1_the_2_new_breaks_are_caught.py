# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a282ad6b0276eaea2d825aa3b073d8edf7b053801f84e795def445f81c5d0a93
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Each of the 2 new rows of deliberate_breaks_2026-12-23.json, applied to the runner in place and
put back in a `finally`, must turn the new test red. Without pytest: the test's 2 legs are played
with the edited test file's PLAYS and the test method is called on what they left.

usage: python3 -B qa1_the_2_new_breaks_are_caught.py REPO WORKDIR
"""
import ast, importlib.util, json, pathlib, subprocess, sys, types

REPO, WORK = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
RUNNER = REPO / "bench/reference_runner_v3.py"
plays = next(n.value.value for n in ast.parse(TEST.read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("t_resume", TEST)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
group = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())[
    "a run halted and cut off while it closes keeps its halt"]
good = RUNNER.read_text()
caught = 0
try:
    for n, (file, label, old, new, expect) in enumerate(group["cases"]):
        assert good.count(old) == 1
        RUNNER.write_text(good.replace(old, new))
        tmp = WORK / f"break{n}"; tmp.mkdir(parents=True)
        (tmp / "driver.py").write_text(plays)
        for how in ("halt", "on"):
            subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(REPO), str(tmp / "halted"),
                            how], capture_output=True, text=True, timeout=600)
        rec = lambda name, f: json.loads((tmp / name / f).read_text())
        try:
            mod.TestACarriedOnRunIsTheSameRun().test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt(
                types.SimpleNamespace(record=rec))
            print(f"  break '{label}': NOT CAUGHT")
        except AssertionError:
            caught += 1
            r = rec("halted", "played_report.json")
            print(f"  break '{label}': CAUGHT (halted={r.get('halted')}, rounds={len(r['rounds'])})")
finally:
    RUNNER.write_text(good)
print(f"{caught} of {len(group['cases'])} caught; runner restored: {RUNNER.read_text() == good}")
