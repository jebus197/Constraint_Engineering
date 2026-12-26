"""The 3 repairs of the run that were found not to cure: what the reviewer wrote, against the 1 part that the harness kept.

usage: whole_repairs.py RUN_FOLDER COPY      (as pairs.py; COPY = a copy of the project, nothing is run in the project or in the run)
For each: the parts of the repair in the reviewer's own answer, the 1 that is stored, and the finding's own test on the file as given,
on the file with the stored part (put in by the harness's own function), and on the file with all parts put in one after the other.
The gate's own checker runs the test; behind its verdict stands the last line that the test itself wrote.
For C0051 a silent test is not enough, because it only compares 2 run lengths with each other. So the false alarms themselves are
counted there: 101 series without any drift, 300 steps each, with 1 and with 200 findings per step (after a check by the reviewer cc2)."""
import json, os, pathlib, re, subprocess, sys
os.environ["CDSFL_SHADOW_LOG_DIR"] = os.environ.get("CDSFL_SHADOW_LOG_DIR") or "/private/tmp"
RUN, COPY = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from recheck_findings import ALONE, TARGET, entries, fv, here  # noqa: E402
sys.path[:0] = [str(COPY / "bench"), str(COPY)]
from endocrine import _apply_fix_to_source  # noqa: E402
PART = re.compile(r"<{4,}[^\n]*\n(.*?)\n={4,}[^\n]*\n(.*?)\n?>{4,}[^\n]*", re.S)
ANSWERS = {"C0008": ("r0_cc2-sim_20261225T234610Z.json", [1, 2, 3]),            # the places of its parts among all parts of the answer,
           "C0029": ("r1_chatgpt-sim_20261226T000438Z.json", [0, 1]),           # read off the answer: between its own head and the next one
           "C0051": ("r5_fable-sim_20261226T005912Z.json", [0, 1])}
file = COPY / TARGET; given = file.read_text(); e = {x["canonical_id"]: x for x in entries(RUN)}


def says(i, text):
    file.write_text(text); (ALONE / "_memory.py").write_text(text); code = here(e[i]["falsifier_code"])
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, cwd=ALONE, timeout=300, env={**os.environ, "PYTHONPATH": str(COPY)})
    last = ((r.stderr.strip() if r.returncode else r.stdout.strip()).splitlines() or ["(nothing)"])[-1]
    return f"{fv.reverify_falsifier(code, repo_root=str(COPY), cwd=str(COPY))} ({last[:70]})"


def false_alarms(text):
    """How many of 101 series without drift raise an alarm within 300 steps, with 1 and with 200 findings per step."""
    (ALONE / "_memory.py").write_text(text)
    code = """
import importlib.util, inspect, logging, random, sys
logging.disable(logging.CRITICAL)
s = importlib.util.spec_from_file_location("_memory", "_memory.py"); M = importlib.util.module_from_spec(s); sys.modules["_memory"] = M; s.loader.exec_module(M)
takes_n = "n_obs" in inspect.signature(M.ImmuneMemory.update_drift).parameters
for n in (1, 200):
    rng = random.Random(4711); k = 0
    for _ in range(101):
        m = M.ImmuneMemory(drift_threshold=2.0)
        k += any(m.update_drift(7, sum(rng.random() < 0.5 for _ in range(n)) / n, **({"n_obs": n} if takes_n else {})) for _ in range(300))
    print(f"{k} of 101 with {n}", end="; ")
"""
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, cwd=ALONE, timeout=600, env={**os.environ, "PYTHONPATH": str(COPY)})
    assert r.returncode == 0, r.stderr[-400:]
    return r.stdout.strip("; ")


def put_in(text, parts):
    for old, new in parts:
        assert text.count(old) == 1, (text.count(old), old[:80])
        text = text.replace(old, new)
    return text


try:
    for i, (name, places) in ANSWERS.items():
        written = [PART.findall(json.loads((RUN / name).read_text())["response"])[n] for n in places]
        stored = PART.findall(e[i]["proposed_fix"])
        assert len(stored) == 1 and stored[0][0].strip() == written[0][0].strip(), i
        print(f"{i} ({e[i]['source_model']}): parts written {len(written)}, stored {len(stored)}. Its own test (CONFIRMED = the fault is there):")
        print("   on the file as given:", says(i, given))
        print("   with the stored part:", says(i, _apply_fix_to_source(given, e[i]["proposed_fix"])))
        print("   with all parts:", says(i, put_in(given, written)))
        if i == "C0051":
            print("   false alarms, as given:", false_alarms(given), "| with the stored part:", false_alarms(_apply_fix_to_source(given, e[i]["proposed_fix"])),
                  "| with all parts:", false_alarms(put_in(given, written)))
finally:
    file.write_text(given); (ALONE / "_memory.py").write_text(given)
print("the file is as it was:", file.read_text() == given)
