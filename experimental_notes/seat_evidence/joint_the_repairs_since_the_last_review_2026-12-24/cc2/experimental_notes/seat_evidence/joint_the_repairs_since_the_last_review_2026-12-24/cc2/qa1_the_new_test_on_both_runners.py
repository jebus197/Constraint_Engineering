# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 51c2ee5f22b9007cd22022d66c735eaba2f28db98e4c3c7d71412835a1a39f59
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Executes the new test `test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt` WITHOUT
pytest: plays its 2 legs with the PLAYS text of the edited test file, then calls the test method
on what they left. Done once on the repaired runner and once with the runner of the dispatch
(sha256 cd7f796c19449b28) swapped in, and put back in a `finally`.

usage: python3 -B qa1_the_new_test_on_both_runners.py REPO ORIGINAL_RUNNER WORKDIR
"""
import ast, importlib.util, json, pathlib, shutil, subprocess, sys, types

REPO, ORIG, WORK = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
RUNNER = REPO / "bench/reference_runner_v3.py"
plays = next(n.value.value for n in ast.parse(TEST.read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("t_resume", TEST)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)


def legs(tag):
    tmp = WORK / tag; tmp.mkdir(parents=True)
    (tmp / "driver.py").write_text(plays)
    codes = []
    for how in ("halt", "on"):
        r = subprocess.run([sys.executable, "-B", str(tmp / "driver.py"), str(REPO),
                            str(tmp / "halted"), how], capture_output=True, text=True, timeout=600)
        codes.append(r.returncode)
    def record(name, file):
        return json.loads((tmp / name / file).read_text().replace(str(tmp / name), "<RUN>"))
    try:
        mod.TestACarriedOnRunIsTheSameRun().test_a_run_halted_and_cut_off_while_it_closes_keeps_its_halt(
            types.SimpleNamespace(record=record))
        verdict = "PASSES"
    except AssertionError as e:
        verdict = f"FAILS: {str(e)[:160]}"
    print(f"  {tag:10s} legs exit {codes}  new test {verdict}")
    return verdict


repaired = RUNNER.read_text()
legs("repaired")
try:
    shutil.copyfile(ORIG, RUNNER)
    legs("original")
finally:
    RUNNER.write_text(repaired)
print("runner restored:", RUNNER.read_text() == repaired)
