"""Where did the Claude reviewer of a paid run work, by the code of 15 August 2026, and what do the 4 archived runs show?

The settings files of the experiments 48, 49 and 53 name a folder outside the project for the reviewers (`panel_cwd`).
Commit 043a0a87 is the oldest stored code that knows the setting. This program unpacks that code into a temporary folder,
puts a stand-in in the place of the `claude` program that says where it was started, and asks it as a paid run asked. Then
it counts the stored findings that name the project's folder or an answer key. It asks no model, reads no key and changes
nothing in the project. About 5 seconds.   python3 -B folder_in_august.py"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
CODE = "043a0a87"
RUNS = ("exp48_chemistry_exam_live_20260729T044134Z", "exp49_engineering_exam_live_20260729T062320Z",
        "exp53_control_zero_live_20260729T222431Z", "exp53_control_zero_live_20260801T005649Z")
ASK = '''
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/bench"]
from bench import experiment_11_orchestrator, runner_core
if __name__ == "__main__":
    m = sys.modules[runner_core.dispatch.__module__]
    seat = next(x for x in m.load_default_config().models if x.label == "CC2")
    m.set_panel_cwd(sys.argv[1])
    print("SAYS", m.get_panel_cwd())
    print("PAID", runner_core.dispatch_to_model(seat, "a question", "a system text")[0])
    print("HERE", m.dispatch(seat, "a question", "a system text"))
'''


def by_the_code_of_august() -> None:
    names = [line.split("\t")[1] for line in subprocess.run(
        ["git", "ls-tree", "-r", CODE, "bench"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()]
    names = [n for n in names if n.endswith(".py") and not n.startswith(("bench/logs", "bench/tests", "bench/results"))]
    with tempfile.TemporaryDirectory() as t:
        top = pathlib.Path(t).resolve()
        project, folder, programs = top / "project", top / "folder", top / "programs"
        for d in (project, folder, programs):
            d.mkdir()
        tar = subprocess.run(["git", "archive", CODE, *names, "bench/directives"], cwd=ROOT, capture_output=True, check=True)
        subprocess.run(["tar", "-xf", "-", "-C", str(project)], input=tar.stdout, check=True)
        stand_in = programs / "claude"
        stand_in.write_text('#!/bin/sh\ncat > /dev/null\npwd -P\n')
        stand_in.chmod(0o755)
        (project / "ask.py").write_text(ASK)
        # A clean environment: no key, no setting of today.
        env = {"HOME": str(top), "PATH": f"{programs}:/usr/bin:/bin", "PYTHONPATH": os.pathsep.join(p for p in sys.path if p)}
        out = subprocess.run([sys.executable, "-B", "ask.py", str(folder)], cwd=project, env=env,
                             capture_output=True, text=True, timeout=100)
        said = dict(re.findall(r"^(SAYS|PAID|HERE) (\S+)", out.stdout, re.M))
        assert len(said) == 3, out.stderr[-600:]
        name = {str(project): "the project's folder", str(folder): "the reviewers' folder"}
        print(f"By the code of commit {CODE}, with the reviewers' folder set:")
        print("  the runner's own process holds           ", name[said["SAYS"]])
        print("  the reviewer, asked as a paid run asks, in", name[said["PAID"]])
        print("  the reviewer, asked in that process, in   ", name[said["HERE"]])


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, (dict, list)):
        for v in (x.values() if isinstance(x, dict) else x):
            yield from strings(v)


def in_the_archive() -> None:
    place = re.compile(r"Constraint_Engineering|(?<![\w/])(?:bench|scripts|docs|resources|experimental_notes)/"
                       r"|\bgit (?:log|show|grep|diff|cat-file)\b")
    key = re.compile(r"answer[_ -]?key|planted_false", re.I)
    print("Stored findings that name the project's folder, a git command or an answer key, their tests included:")
    for run in RUNS:
        entries = json.loads((ROOT / "bench/logs" / run / "runner_state.json").read_text())["registry"]["entries"]
        named = [c for c, e in entries.items() if any(place.search(s) for s in strings(e))]
        keys = [c for c, e in entries.items() if any(key.search(s) for s in strings(e))]
        by = sorted({str(entries[c].get("resolved_by_routing")) for c in named})
        print(f"  {run}: {len(named)} of {len(entries)}" + (f", their tests written by {', '.join(by)}" if by else "")
              + f"; a key: {len(keys)}")


if __name__ == "__main__":
    by_the_code_of_august()
    in_the_archive()
