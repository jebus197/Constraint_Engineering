# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3c836e3ea6957f58b27f9b7e8f8321f60afba870d4fc675ff16172d0252d49f5
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 3 repairs of the run that were found not to cure: what the reviewer wrote, against the 1 part that the harness kept.

usage: whole_repairs.py RUN_FOLDER COPY      (as pairs.py; COPY = a copy of the project, nothing is run in the project or in the run)
For each: the parts of the repair in the reviewer's own answer, the 1 that is stored, and the finding's own test on the file as given,
on the file with the stored part (put in by the harness's own function), and on the file with all parts put in one after the other.
The gate's own checker runs the test; behind its verdict stands the last line that the test itself wrote."""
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
finally:
    file.write_text(given); (ALONE / "_memory.py").write_text(given)
print("the file is as it was:", file.read_text() == given)
