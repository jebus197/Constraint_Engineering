"""Would a fence of macOS itself around a finding's test close what the word check leaves open?  python3 fence_around_a_test.py

A paid run closes the history and the records of earlier runs. `bench/falsifier_verify.py` holds the test of a finding
to that: it watches Python and looks for the word `git` in what other programs are handed. The program `fork_Q23_routes.py`
of the reviewer fable (joint round of 27 December 2026) plays 42 ways to read the closed folders and 15 honest calls.
Here it is run twice: as the project stands, and with a copy that starts the test under `sandbox-exec`, the closed
folders unreadable, and looks for no word. That copy is the recipe for the repair. The 57 plays are a list made by hand
and no sample, so no interval is given. Nothing in the project is changed. macOS only, and not from inside a fence: a 2nd
one cannot be put up there."""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve()
REPO = next(p for p in HERE.parents if (p / "bench/falsifier_verify.py").is_file())
PLAYS = next((REPO / "experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27").rglob("fork_Q23_routes.py"))
START = "[sys.executable, fh.name]"
FENCE = '''

def _fence():
    unseen = [p for p in os.environ.get("CDSFL_SEAT_UNSEEN", "").split(os.pathsep) if p]
    if not unseen or not shutil.which("sandbox-exec"):
        return []
    return ["sandbox-exec", "-p", "\\n".join(["(version 1)", "(allow default)", *(
        f'(deny file-read* (subpath "{os.path.realpath(p)}"))' for p in unseen)])]
'''


def with_the_fence(text):
    """The project's file with 2 changes: the fence before the program of a test, and no look at words."""
    a = text.index("\ndef execute_python(")
    b = text.index(START, a)
    text = text[:a] + FENCE + "\n" + text[a:b] + START.replace("[", "[*_fence(), ", 1) + text[b + len(START):]
    look = "def _reads_closed_history(text):\n"
    assert text.count(look) == 1, "the word check has another form now"
    return text.replace(look, look + "    return False\n")


def play(where, *flag):
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(REPO), str(REPO / "bench")]), PYTHONHASHSEED="1",
               CDSFL_SHADOW_LOG_DIR=str(where.parents[2]))
    r = subprocess.run([sys.executable, "-B", str(where / PLAYS.name), *flag], cwd=REPO, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-600:]
    lines = r.stdout.splitlines()
    what = [re.split(r"  <- |  markers: ", x)[0].rstrip() for x in lines if x[:2] in ("H ", "C ", "O ")]     # no paths of this disk
    return what, [x for x in lines if " tried, " in x]


with tempfile.TemporaryDirectory(prefix="fence_trial_") as top:
    folder = pathlib.Path(top).resolve() / "a/b/c"
    (folder / "before").mkdir(parents=True)
    shutil.copy(PLAYS, folder)
    (folder / "before/falsifier_verify.py").write_text(
        with_the_fence((REPO / "bench/falsifier_verify.py").read_text(encoding="utf-8")), encoding="utf-8")
    is_, now = play(folder)
    fenced, then = play(folder, "--before")
print("AS THE PROJECT STANDS", *now, "WITH THE FENCE, AND NO LOOK AT WORDS", *then, sep="\n  ")
print("\nthe play, as it is -> with the fence")
for a, b in zip(is_, fenced):
    print(f"  {a[0]} {a[2:18].strip():14} -> {b[2:18].strip():14} {a[19:]}")
