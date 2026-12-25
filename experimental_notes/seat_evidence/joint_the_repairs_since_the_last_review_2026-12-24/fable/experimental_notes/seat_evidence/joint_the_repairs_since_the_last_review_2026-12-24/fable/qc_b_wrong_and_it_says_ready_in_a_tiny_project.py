# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5b1a5a7bc4bfc90614d6166f03a12cdfb0d5e42bcec90c105d5af00671ca607d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""qc (b): states in which something is wrong and `ready_for_a_run` still says in order.

A TINY PROJECT OF ITS OWN, in a new temporary folder with `git init`. The real
`scripts/ready_for_a_run_2026-12-23.py` and `scripts/precommit_gate_cost_2026-09-10.py`
are loaded by path and their own functions are called with `REPO` pointed at the tiny
project. WHERE A FUNCTION WOULD START pytest IT STARTS A STAND-IN: a 12-line module named
`pytest` placed first on PYTHONPATH, which writes down what it was asked, prints the line
it is told to print and ends with the code it is told to end with. Real pytest never
starts. What real pytest prints and ends with in each state is its documented behaviour
and is NOT executed here.

usage: python3 -B qc_b_wrong_and_it_says_ready_in_a_tiny_project.py <repository root>
"""
import contextlib, importlib.util, io, json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
BASE = pathlib.Path(tempfile.mkdtemp(prefix="qc_tiny_")).resolve()
TINY, STAND = BASE / "project", BASE / "standin"
(TINY / "scripts").mkdir(parents=True)
STAND.mkdir()
(STAND / "pytest.py").write_text(
    "import json, os, sys\n"
    "with open(os.environ['QC_ASKED'], 'w') as fh:\n"
    "    json.dump(sys.argv[1:], fh)\n"
    "print(os.environ.get('QC_SAYS', ''))\n"
    "raise SystemExit(int(os.environ.get('QC_ENDS', '0')))\n", encoding="utf-8")
ASKED = BASE / "asked.json"
os.environ.update(PYTHONPATH=str(STAND), QC_ASKED=str(ASKED), PYTHONDONTWRITEBYTECODE="1")
GIT = {**os.environ, "GIT_AUTHOR_NAME": "qc", "GIT_AUTHOR_EMAIL": "qc@invalid",
       "GIT_COMMITTER_NAME": "qc", "GIT_COMMITTER_EMAIL": "qc@invalid"}


def git(*a):
    return subprocess.run(["git", *a], cwd=TINY, env=GIT, capture_output=True, text=True)


(TINY / "scripts" / "old_tool.py").write_text("print('old')\n", encoding="utf-8")
git("init", "-q"); git("add", "-A"); git("commit", "-q", "-m", "start")


def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.REPO = TINY
    return mod


ready = load("scripts/ready_for_a_run_2026-12-23.py", "ready")
found = []


def rules(says, ends):
    os.environ.update(QC_SAYS=says, QC_ENDS=str(ends))
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        wrong = ready.rules()
    return wrong, out.getvalue().strip().splitlines(), json.loads(ASKED.read_text())


print("== b1. every asked rule SKIPPED: the stand-in prints what pytest prints then, ends 0")
wrong, said, asked = rules("48 skipped in 0.41s", 0)
print(f"   rules() returned {wrong!r}")
print(f"   it said: {said[-1].strip()}")
if not wrong and "in order" in said[-1]:
    found.append("b1")
    print("   FALSIFIED: with 0 rules passed the line reads 'in order 46 written rule(s)';"
          " only the code the run ended with is read")

print("== b2. a NEW script that breaks a rule, in a folder git cannot answer for")
(TINY / "scripts" / "new_tool.py").write_text("import sys\nprint(sys.argv)\n", encoding="utf-8")
wrong, said, asked = rules("48 passed in 9.00s", 0)
with_git = [a for a in asked if a.endswith("[new_tool.py]")]
print(f"   with git answering : {len(with_git)} test(s) asked of new_tool.py; said: {said[-1].strip()}")
shutil.move(TINY / ".git", BASE / "git_kept_aside")          # a copy with no .git, as the seats' is
wrong, said, asked = rules("46 passed in 9.00s", 0)
without = [a for a in asked if a.endswith("[new_tool.py]")]
print(f"   with no .git       : {len(without)} test(s) asked of new_tool.py; said: {said[-1].strip()}")
print(f"   contents() there   : {ready.contents()!r}")
if with_git and not without and not wrong:
    found.append("b2")
    print("   FALSIFIED: where `git status` fails, contents() is {} and a new script is never"
          " tried, and the answer is still 'in order'")
shutil.move(BASE / "git_kept_aside", TINY / ".git")

print("== b3. rebuild() in that folder: a program that WRITES a file is reported 'in order'")
(TINY / "scripts" / "writes.py").write_text(
    "import pathlib\npathlib.Path('made.txt').write_text('made again\\n')\n", encoding="utf-8")
rows = (("the made file", ("scripts/writes.py",)),)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    ready.rebuild(rows)
print(f"   with git answering : {out.getvalue().strip()}")
(TINY / "made.txt").unlink()
shutil.move(TINY / ".git", BASE / "git_kept_aside")
out = io.StringIO()
with contextlib.redirect_stdout(out):
    ready.rebuild(rows)
print(f"   with no .git       : {out.getvalue().strip()}")
shutil.move(BASE / "git_kept_aside", TINY / ".git")
if "in order" in out.getvalue():
    found.append("b3")
    print("   FALSIFIED: the same write is 'rebuilt' with git and 'in order' without")

print("== c1. the gate-cost program: pytest's collection ends with ERRORS, code 2")
cost = load("scripts/precommit_gate_cost_2026-09-10.py", "cost")
os.environ.update(QC_SAYS="371 tests collected, 2 errors in 41.07s", QC_ENDS="2")
n = cost.collected(["bench/tests/test_x.py"])
print(f"   collected() returned {n} and raised nothing")
if n == 371:
    found.append("c1")
    print("   FALSIFIED: the count of a collection that FAILED is taken as the board's count;"
          " with --write it goes into the task list's gate-cost marker and the program ends 0")

print("== d1. a changed file that cannot be read")
secret = TINY / "scripts" / "locked.py"
secret.write_text("x = 1\n", encoding="utf-8")
secret.chmod(0)
try:
    ready.contents()
    print("   contents() returned")
except Exception as exc:                                   # noqa: BLE001
    found.append("d1")
    print(f"   contents() raised {type(exc).__name__}: nothing catches it in rebuild() or rules(),"
          " so the program ends with a traceback and code 1")
secret.chmod(0o644)

print(f"\n{len(found)} of 5 states shown: {found}")
shutil.rmtree(BASE, ignore_errors=True)
