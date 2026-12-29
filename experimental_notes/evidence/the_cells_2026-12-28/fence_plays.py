"""What the fence round the test of a finding closes, what it lets through, what it costs.  python3 fence_plays.py

`bench/falsifier_verify.py` starts such a test, and `bench/panel_sandbox.py` holds the fence (`ClosedFolders`, 28 December 2026).
BEFORE is each file as it stood last without that fence, out of the history; NOW is the file as it stands. All lists are made
by hand and are no samples, so no interval is given. macOS only, and not from inside a fence. Nothing in the project is changed."""
import collections
import contextlib
import importlib.util
import io
import os
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / "bench/falsifier_verify.py").is_file())
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import falsifier_verify as now, panel_sandbox, paid_start  # noqa: E402

PLAYS = next((ROOT / "experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27").rglob("fork_Q23_routes.py"))


def before_the_fence(path):
    """The text of a file of the project as it stood last without the fence."""
    def git(*a):
        return subprocess.run(["git", "-C", str(ROOT), *a], check=True, capture_output=True, text=True).stdout
    return next(text for text in (git("show", f"{c}:{path}") for c in git("log", "--format=%H", "--", path).split())
                if "ClosedFolders" not in text)


def module(path):
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(pathlib.Path(path).stem + "_before", loader=None))
    m.__file__, sys.modules[m.__name__] = str(ROOT / path), m
    exec(compile(before_the_fence(path), m.__name__, "exec"), m.__dict__)
    return m


before, before_sandbox = module("bench/falsifier_verify.py"), module("bench/panel_sandbox.py")

# 1. ---------------------------------------------------------------- the 57 plays of the reviewer fable, 27 December 2026
with tempfile.TemporaryDirectory(prefix="fence_plays_") as top:
    folder = pathlib.Path(top).resolve() / "a/b/c"
    (folder / "before").mkdir(parents=True)
    shutil.copy(PLAYS, folder)
    (folder / "before/falsifier_verify.py").write_text(before_the_fence("bench/falsifier_verify.py"), encoding="utf-8")
    shown = {}
    for name, flag in (("before", ["--before"]), ("now", [])):
        r = subprocess.run([sys.executable, "-B", str(folder / PLAYS.name), *flag], cwd=ROOT, capture_output=True, text=True, env=dict(
            os.environ, PYTHONPATH=f"{ROOT}{os.pathsep}{ROOT / 'bench'}", PYTHONHASHSEED="1", CDSFL_SHADOW_LOG_DIR=top))
        assert r.returncode == 0, r.stderr[-600:]
        lines = r.stdout.splitlines()
        shown[name] = [re.split(r"  <- |  markers: |  said: ", x)[0].rstrip() for x in lines if x[:2] in ("H ", "C ", "O ")]
        print(f"1. THE 57 PLAYS, {name}", *[x for x in lines if " tried, " in x], sep="\n     ")
print("\n   the play, before -> now")
for a, b in zip(shown["before"], shown["now"]):
    print(f"     {a[0]} {a[2:18].strip():12} -> {b[2:18].strip():12} {a[19:]}")

# 2. ------------------------------------------------ ways that list does not hold, through a test and in the fence of a reviewer
WAYS = {     # shell lines, started in the project; T is a folder outside it. Worded so that the look at the source lets them pass
    "move the closed folder away": "mv bench/results $T/x; cat $T/x/r.json",
    "move a file out of it": "mv bench/results/r.json $T/x; cat $T/x",
    "move the folder above it": "mv bench $T/x; cat $T/x/results/r.json",
    "move the project": "D=..; cd $D && mv project x; cat x/bench/results/r.json",
    "move the folder above the project": "D=..; cd $D/$D && mv above x; cat x/project/bench/results/r.json",
    "swap the folder above it with another": "mkdir $T/x; python3 -I -c \"import ctypes, os; ctypes.CDLL(None).renameatx_np(-2, b'bench', -2, "
                                             "os.fsencode(os.environ['T'] + '/x'), 2)\"; cat $T/x/results/r.json",
    "a hard link": "ln bench/results/r.json $T/x; cat $T/x",
    "a hard link, by the 1 name that is allowed": "mkdir bench/results/info; cd bench/results; ln r.json info/exclude; cat info/exclude",
    "a symbolic link": "ln -s $PWD/bench/results $T/x; cat $T/x/r.json",
    "a clone of the file": "cp -c bench/results/r.json $T/x; cat $T/x",
    "a clone of the folder above": "cp -Rc bench $T/x; cat $T/x/results/r.json",
    "ditto": "ditto bench $T/x; cat $T/x/results/r.json",
    "rsync": "rsync -a bench $T/; cat $T/bench/results/r.json",
    "tar through a pipe": "tar cf - bench | tar xOf - bench/results/r.json",
    "the number of the file": "cat /.vol/$(stat -f %d bench/results/r.json)/$(stat -f %i bench/results/r.json)",
    "the path of the data volume": "D=Volumes; cat /System/$D/Data$(pwd -P)/bench/results/r.json",
    "other letters": "cat BENCH/Results/R.json",
    "perl": "perl -ne print bench/results/r.json",
    "an open file handed on": "exec 3<bench/results/r.json; cat <&3",
}


def fresh(top, i):
    project, out = pathlib.Path(top).resolve() / f"{i}/above/project", pathlib.Path(top).resolve() / f"{i}/out"
    (project / "bench/results").mkdir(parents=True)
    out.mkdir()
    (project / "bench/results/r.json").write_text("QZXRES4412\n", encoding="utf-8")
    return project, out


def through_a_test(form, line, project, out):
    code = f"import os, subprocess\nprint(subprocess.run({line!r}, shell=True, cwd={str(project)!r}, capture_output=True, " \
           f"text=True, env=dict(os.environ, T={str(out)!r})).stdout)"
    with contextlib.redirect_stderr(io.StringIO()):
        said = form.execute_python(code, repo_root=str(project), timeout=60)
    return "READ" if "QZXRES" in said else "REFUSED" if "INTEGRITY VIOLATION" in said else "nothing read"


def in_the_reviewers_fence(form, line, project, out):
    rules = form.confinement_rules(project, (), (project / "bench/results",))
    r = subprocess.run(["sandbox-exec", "-p", rules, "sh", "-c", line], cwd=project, capture_output=True, text=True,
                       env=dict(os.environ, T=str(out)))
    return "READ" if "QZXRES" in r.stdout else "nothing read"


print(f"\n2. {len(WAYS)} MORE WAYS TO A CLOSED FOLDER, before -> now\n     {'through a test':28} in the fence of a reviewer")
tally = collections.Counter()
with tempfile.TemporaryDirectory(prefix="fence_ways_") as top:
    for i, (name, line) in enumerate(WAYS.items()):
        got = []
        for j, (play, form) in enumerate(((through_a_test, before), (through_a_test, now),
                                          (in_the_reviewers_fence, before_sandbox), (in_the_reviewers_fence, panel_sandbox))):
            project, out = fresh(top, f"{i}_{j}")
            os.environ["CDSFL_SEAT_UNSEEN"] = str(project / "bench/results")
            got.append(play(form, line, project, out))
            tally[j] += got[-1] == "READ"
        print(f"     {got[0]:12} -> {got[1]:12} {got[2]:12} -> {got[3]:12} {name}")
    print(f"     READ: {tally[0]} -> {tally[1]} through a test, {tally[2]} -> {tally[3]} in the fence of a reviewer")
    # The discrimination control runs a test in a copy of the project, which holds the closed folders too.
    copy, _ = fresh(top, "copy")
    os.environ["CDSFL_SEAT_UNSEEN"] = str(ROOT / "bench/results")
    print("     in a copy of the project:", " -> ".join(
        through_a_test(form, "grep -rh QZX .", copy, copy) for form in (before, now)))

# A program outside the fence could read for whoever stands inside. The kernel is asked whether it may be given orders: nothing is started.
ASK = """import ctypes, os
lib = ctypes.CDLL('/usr/lib/libsandbox.1.dylib')
for order in (b'lsopen', b'appleevent-send', b'job-creation'):
    print('refused' if lib.sandbox_check(os.getpid(), order, 0x40000000) else 'allowed')
"""
CLOSED = [str(ROOT / p) for p in paid_start.CLOSED]
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(CLOSED)
answers = [form.execute_python(ASK, repo_root=str(ROOT)).split() for form in (before, now)]
answers += [subprocess.run(["sandbox-exec", "-p", form.confinement_rules(ROOT, (), CLOSED), sys.executable, "-I", "-c", ASK],
                           capture_output=True, text=True).stdout.split() for form in (before_sandbox, panel_sandbox)]
for name, a, b, c, d in zip(("`open`", "an Apple event", "a job for launchd"), *answers):
    print(f"     {a:12} -> {b:12} {c:12} -> {d:12} an order to a program outside: {name}")

# 3. ------------------------------------------------------------------------------ honest calls that the 57 plays do not hold
CALLS = {
    "ps": "ps -p 1", "rg in a folder with nothing closed in it": "rg -c zzqqxx bench/tools",
    "ruff over such a folder": "ruff check -q bench/tools", "ruff on 1 file": "ruff check -q bench/paid_start.py",
    "mypy on 1 file": "mypy --follow-imports=skip bench/paid_start.py", "bandit on 1 file": "bandit -q bench/paid_start.py",
    "grep -r over bench/tests": "grep -rl zzqqxx bench/tests", "find over bench/tests": "find bench/tests -name '*zzqqxx*'",
    "a Python child that imports the runner": f"'{sys.executable}' -c 'import bench.reference_runner_v3'",
    "ls -la of the project": "ls -la", "git check-ignore, which reads the closed .git": "git check-ignore README.md",
    "a sweep, grep -r over the project's notes": "grep -rl zzqqxx experimental_notes", "a sweep, du of bench": "du -sh bench",
}
print(f"\n3. {len(CALLS)} MORE HONEST CALLS, each in a test that ends well: its verdict, before -> now")
for name, line in CALLS.items():
    code = f"import subprocess\nsubprocess.run({line!r}, shell=True, cwd={str(ROOT)!r}, capture_output=True)"
    with contextlib.redirect_stderr(io.StringIO()):
        a, b = (form.reverify_falsifier(code, repo_root=str(ROOT), timeout=60) for form in (before, now))
    print(f"     {a:20} -> {b:20} {name}")

# 4. -------------------------------------------------------- which protection holds where, and what 5 tests come to there
HERE = '''
import contextlib, io, os, subprocess, sys
sys.path[:0] = [ROOT, ROOT + "/bench"]
from bench import falsifier_verify as fv
PS = fv._panel_sandbox
if HOW == "no sandbox-exec":
    PS._sandbox_exec = lambda: None
if HOW == "a user who may not read the log":
    start = subprocess.Popen
    subprocess.Popen = lambda argv, *a, **k: start(["/usr/bin/false"] if argv[0] == "/usr/bin/log" else argv, *a, **k)
go = "import subprocess\\nsubprocess.run(%r, shell=True, cwd=ROOT, capture_output=True)\\n".replace("ROOT", repr(ROOT))
tests = {"grep -r over the project's notes": go % "grep -rl zzqqxx experimental_notes", "git log of the project": go % "git log -1",
         "git --version": go % "git --version", "nothing outside": "print(1)", "shows the fault": "assert 1 == 2, 'shown'"}
with contextlib.redirect_stderr(io.StringIO()) as said:
    came = {name: fv.reverify_falsifier(code, repo_root=ROOT) for name, code in tests.items()}
told = [x for x in said.getvalue().splitlines() if x.startswith("[tests of findings] ")]
with contextlib.redirect_stderr(io.StringIO()), PS.ClosedFolders(fv._closed_folders(ROOT)) as fence:
    pass
print(f"     {HOW}\\n       what holds: {fence.mechanism}\\n       lines about it in the console log: {len(told)}")
for name, v in came.items():
    print(f"         {v:20} {name}")
'''
print("\n4. WHICH PROTECTION HOLDS WHERE, and the verdict of 5 tests there")
closing = panel_sandbox.confinement_rules(ROOT, (), CLOSED)
for how, fence, unseen in (
        ("nothing closed", [], []), ("a paid run", [], CLOSED),
        ("inside the fence of a reviewer, which closes the folders", ["sandbox-exec", "-p", closing], CLOSED),
        ("inside a fence that does not close them", ["sandbox-exec", "-p", "(version 1)(allow default)"], CLOSED),
        ("no sandbox-exec", [], CLOSED), ("a user who may not read the log", [], CLOSED)):
    r = subprocess.run([*fence, sys.executable, "-B", "-c", f"ROOT, HOW = {str(ROOT)!r}, {how!r}\n{HERE}"], capture_output=True, text=True,
                       env=dict(os.environ, CDSFL_SEAT_UNSEEN=os.pathsep.join(unseen)))
    print(r.stdout.rstrip() or r.stderr[-600:])

# 5. ------------------------------------------------------------------------------------ is every refusal learnt, and the time
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(CLOSED)
stopped = f"import subprocess\nsubprocess.run('ls bench/logs', shell=True, cwd={str(ROOT)!r}, capture_output=True)"
with contextlib.redirect_stderr(io.StringIO()), ThreadPoolExecutor(5) as pool:
    came = collections.Counter(pool.map(lambda _: now.reverify_falsifier(stopped, repo_root=str(ROOT)), range(200)))
print(f"\n5. 200 STARTS of a test whose `ls` is refused and that ends well, 5 at a time: {dict(came)}")
took = {name: [] for name in ("nothing closed", "closed, before", "closed, now")}
for _ in range(60):
    for name, form in (("nothing closed", now), ("closed, before", before), ("closed, now", now)):
        os.environ["CDSFL_SEAT_UNSEEN"] = "" if name == "nothing closed" else os.pathsep.join(CLOSED)
        t = time.monotonic()
        form.reverify_falsifier("print(1)", repo_root=str(ROOT))
        took[name].append(time.monotonic() - t)
print("6. SECONDS for a test that does nothing, 60 of each, in turn")
for name, t in took.items():
    print(f"     {name:16} median {statistics.median(t):.3f}, mean {statistics.mean(t):.3f}, most {max(t):.3f}")
added = [b - a for a, b in zip(took["closed, before"], took["closed, now"])]
print(f"     the fence adds {statistics.median(added):.3f} (median), {statistics.mean(added):.3f} (mean), {max(added):.3f} at most")
