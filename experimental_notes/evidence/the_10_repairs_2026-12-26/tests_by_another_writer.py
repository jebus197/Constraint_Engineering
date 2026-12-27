"""A finding settled by a test that ANOTHER writer brought: has any tool seen that test fall silent once the fault is repaired? (joint round of 26 December 2026)

2 tools ask that question: the control on the corrected copy a reviewer sent along, and the trial of the finding's own repair. The run closes such a
finding before the control looks at it, so only the trial has answered.
1. In the archived runs, each counted once: how many such findings, how many with a corrected copy, how often the control said nothing of the test in force.
2. In the orchestrator run played again (the_run_again_record.json): the control is asked now, beside what the trial had said. The surroundings are those of
the replay: a small copy of the project, and a home folder that holds the staged copy of the reviewed file, because 3 of these tests open that one.
Run from the project folder; about 1 minute. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from registers import ROOT, registers  # noqa: E402

NAME, TARGET = "orchestrator_sim_20261225T234012Z", "bench/dm/_memory.py"
T = pathlib.Path(tempfile.mkdtemp(prefix="another_writer_")).resolve()
OWN, CODE = T / "own", T / "code"
os.environ.update(HOME=str(OWN), CDSFL_SHADOW_LOG_DIR=str(T))
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
with contextlib.redirect_stderr(io.StringIO()):
    import reference_runner_v3 as rr


def archive():
    n, runs = collections.Counter(), set()
    for path, _, entries in registers():
        for e in entries.values():
            if not e.get("resolved_by_routing"):
                continue
            n["settled by another writer's test"] += 1
            runs.add(path.parent.name)
            if e.get("corrected_copy"):
                n["with a corrected copy"] += 1
                d = e.get("discrimination") or {}
                same = d.get("falsifier_sha") == rr._disc_sha((e.get("falsifier_code") or "").strip())
                n["the control never asked" if not d.get("outcome") else "its answer is about this test" if same else "its answer is about the test before"] += 1
    print("archived runs:", len(runs), dict(n))


def replay():
    shutil.copytree(ROOT / "bench", CODE / "bench", ignore=lambda d, names: {
        x for x in names if x == "__pycache__" or (d == str(ROOT / "bench") and x in ("logs", "logs_quarantine", "results", "tests"))})
    staged = OWN / "CDSFL_review_targets" / NAME
    staged.mkdir(parents=True)
    shutil.copy(ROOT / TARGET, staged)
    for c, e in json.loads((HERE / "the_run_again_record.json").read_text())["entries"].items():
        if "code" not in e:
            continue
        case = {"falsifier_code": e["code"].replace("FOLDER", str(T)), "corrected_copy": e["corrected_copy"], "falsifier_verdict": "CONFIRMED"}
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            r = rr.run_discrimination_control(case, repo_root=str(CODE), target_rel=TARGET)
        print(f"{c} ({e['severity']}) control: {r['outcome']} ({r['baseline_verdict'] or '-'} -> {r['corrected_verdict'] or '-'}) | trial of its repair: {e['trial']}")


if __name__ == "__main__":
    try:
        archive()
        replay()
    finally:
        shutil.rmtree(T)
