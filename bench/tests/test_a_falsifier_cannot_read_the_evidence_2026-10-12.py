"""A falsifier may not read this project's own run or panel evidence.

THE HOLE, FOUND INDEPENDENTLY BY BOTH FREE SEATS ON 2026-10-12 AND CONFIRMED ON
A CLEAN TREE. The repository root is in the observer's rendered allow set, so a
sandboxed falsifier could read `experimental_notes/evidence/` and `bench/logs/`
-- prior rounds of the very exam it is part of, including other seats' replies.
`tempfile.gettempdir()` is allowed too, and 472 sibling panel sandboxes sat
directly beneath it. The sealed scoring key store was never reachable, being
digest-matched by `_protected`.

Both seats specified the same repair and BOTH DECLINED TO WRITE IT, for the same
stated reason: the observer is the harness's most safety-critical component, the
change reorders its gate precedence, and narrowing an allowlist can refuse
HONEST falsifiers. cc2 named the missing piece exactly -- "a scratch-path
inventory across archived falsifiers ... One line of code, one measurement I did
not have time to take."

THE FOUNDER RULED ON THAT, 2026-10-12: *"Then what is the fix? If the models
didn't suggest any, and you didn't devise any, then that is not an ideal
outcome. ... A better outcome would be to derive the optimal fix, then test it
in the upcoming simulated run and program of study. ... You appear to be
implying here that no resolution can exist? Is that accurate?"* It was not
accurate, and this file is the resolution.

THE MEASUREMENT THAT MADE IT BUILDABLE, and it also DREW THE BOUNDARY. Across
1,360 archived falsifier sources, 0 name a run or panel evidence region: Wilson
95% [0.0000%, 0.2817%], Clopper-Pearson [0.0000%, 0.2709%]. But denying ALL of
`experimental_notes/` would have refused 1 honest falsifier -- C0061 in
commissioning_arm1_panel_20260929T214647Z reads `CDSFL_MASTER_TASK_LIST.md` to
demonstrate that a test file parses the task list at import time. So the
canonical task list stays READABLE and the evidence subtrees do not. Producer:
scripts/does_any_falsifier_read_the_evidence_2026-10-12.py.

WHY THE TIER IS CHECKED BEFORE THE ALLOWLIST rather than carved out of it:
narrowing the temp allowance alone would NOT close this, because the clone root
grants the same reads independently. fable established that. One tier placed
beside `_protected` closes every route at once.

THESE TESTS EXECUTE THE REAL OBSERVER TEMPLATE. The source is rendered exactly
as a verification renders it and run with only the audit-hook installation
stubbed, so what is asserted is the code that actually guards a falsifier, not a
reconstruction of it.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

import pytest  # noqa: E402

import bench.falsifier_verify as fv  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
SIBLING = "/var/folders/cc/T/cdsfl_panel_abc/repo"


def _the_real_denied():
    """The REAL `_denied` out of the observer as it is rendered now, hook install stubbed."""
    src = fv._observer_source(trace_path="/tmp/cdsfl_trace_probe",
                              repo_root=str(REPO))
    fake_sys = types.ModuleType("sys")
    for attr in ("argv", "executable", "prefix", "base_prefix", "exec_prefix",
                 "base_exec_prefix", "path", "version", "version_info",
                 "modules"):
        setattr(fake_sys, attr, getattr(sys, attr))
    fake_sys.addaudithook = lambda fn: None
    ns = {"sys": fake_sys}
    exec(compile(src.replace("sys.addaudithook(_hook)", "pass"),
                 "<observer>", "exec"), ns)
    return ns["_denied"]


@pytest.fixture(scope="module")
def denied():
    return _the_real_denied()


def test_what_a_paid_run_closes_is_refused_here_too(monkeypatch):
    """4 of the 5 reviewers of a paid run read through this observer. It knew the evidence and left
    open `bench/results` and `.git`, whose history holds old answer keys. Found 2026-12-27."""
    closed = ("bench/results", ".git")
    monkeypatch.setenv("CDSFL_SEAT_UNSEEN", os.pathsep.join(str(REPO / p) for p in closed))
    paid = _the_real_denied()
    assert all(paid(f"{REPO}/{p}/any/file") for p in closed)
    assert not any(paid(f"{REPO}/{p}") for p in ("bench/runner_core.py", "bench/results_reader.py", ".gitignore"))
    git = ("['git', '--version']", "'cd / && git --version', shell=True", "['/usr/bin/env', 'git', '--version']")
    asks = [f"import subprocess as s; print(s.run({a}, capture_output=True, text=True).stdout)" for a in git]
    with monkeypatch.context() as other_system:        # the word is looked for where no fence of the kernel can stand
        other_system.setattr(fv._panel_sandbox, "_sandbox_exec", lambda: None)
        assert not any("git version" in fv.execute_python(a, repo_root=str(REPO)) for a in asks)
        # AND ANY OTHER CHILD STILL RUNS. A check that refused every child of a paid run passed this test.
        other = "import subprocess as s; print(s.run(['echo', 'a child ran'], capture_output=True, text=True).stdout)"
        assert "a child ran" in fv.execute_python(other, repo_root=str(REPO))
    monkeypatch.delenv("CDSFL_SEAT_UNSEEN")
    free = _the_real_denied()
    assert not any(free(f"{REPO}/{p}/any/file") for p in closed), "outside a paid run nothing may change"
    assert all("git version" in fv.execute_python(a, repo_root=str(REPO)) for a in asks)


def _a_fence_can_stand():
    """macOS, a user who may read the kernel's log (group 80), and no fence round this process already."""
    start = shutil.which("sandbox-exec")
    return bool(start) and 80 in os.getgroups() and not subprocess.run(
        [start, "-p", "(version 1)(allow default)", "/usr/bin/true"], capture_output=True).returncode


fenced = pytest.mark.skipif(not _a_fence_can_stand(), reason="no fence of the kernel can be put up here")


@pytest.fixture
def project(monkeypatch, tmp_path):
    """A project that a paid run works on, with a record in 1 closed folder. `runs(line)` is a test that starts a
    shell line in it, looks at nothing that the line says, and ends well."""
    root = tmp_path / "project"
    for name, text in (("bench/results/r.json", "QZXRES4412"), (".git/HEAD", "QZXREF"), (".git/info/exclude", "*.orig")):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text + "\n", encoding="utf-8")
    monkeypatch.setenv("CDSFL_SEAT_UNSEEN", os.pathsep.join(str(root / p) for p in ("bench/results", ".git")))
    monkeypatch.setenv("T", str(tmp_path))
    runs = "import subprocess\nprint(subprocess.run({!r}, shell=True, cwd={!r}, capture_output=True, text=True).stdout)"
    return types.SimpleNamespace(root=str(root), runs=lambda line: runs.format(line, str(root)))


@fenced
@pytest.mark.parametrize("in_a_copy", [False, True])
@pytest.mark.parametrize("line", [
    "grep -rh QZX .", "cd bench && cat results/r.json", "cp -R . $T/copy; cat $T/copy/bench/results/r.json",
    "mv bench $T/moved; cat $T/moved/results/r.json", "mv bench/results/r.json $T/moved; cat $T/moved",
    "python3 -I -c \"import os; os.system('cat bench/results/r.json')\""])
def test_no_program_of_a_test_reads_what_a_paid_run_closes(project, monkeypatch, line, in_a_copy):
    """Until 2026-12-28 each of these read it, and the test was booked as one that did not show the fault. The
    discrimination control runs a test in a copy of the project, and the copy holds the closed folders too."""
    if in_a_copy:
        monkeypatch.setenv("CDSFL_SEAT_UNSEEN", os.pathsep.join(str(REPO / p) for p in ("bench/results", ".git")))
    said = fv.execute_python(project.runs(line), repo_root=project.root)
    assert "QZX" not in said and said.startswith("[INTEGRITY VIOLATION"), said
    assert fv.reverify_falsifier(project.runs(line), repo_root=project.root) == fv.INTEGRITY_VIOLATION


@fenced
def test_a_test_cannot_have_a_program_outside_the_fence_read_for_it(project):
    """`open` and Apple events ask a program that stands outside, and what that starts stands outside too. The kernel is
    asked whether it would allow them (0) or not (1), so nothing is opened."""
    ask = ("import ctypes, os\nlib = ctypes.CDLL('/usr/lib/libsandbox.1.dylib')\n"
           "print([lib.sandbox_check(os.getpid(), op, 0x40000000) for op in (b'lsopen', b'appleevent-send')])")
    said = fv.execute_python(ask, repo_root=project.root).strip()
    assert said == "[1, 1]", said


@fenced
def test_the_fence_lets_honest_programs_run(project):
    """`git --version` was refused for its word. `ps` starts in no fence that does not let it out, and `rg` and `ruff`
    look into git's list of ignored names wherever they search."""
    for line, says in (("git --version", "git version"), ("ps -p 1", "launchd"), ("cat .git/info/exclude", "*.orig"),
                       ("ls .git/HEAD bench", "results")):
        assert says in fv.execute_python(project.runs(line), repo_root=project.root), line
        assert fv.reverify_falsifier(project.runs(line), repo_root=project.root) == "REFUTED", line


@fenced
def test_a_test_cannot_read_the_history_from_another_copy_of_it(project, monkeypatch):
    """An old answer key stands in the history, and copies of the project lie on this disk. The word `git` had closed
    them all until the fence came. What a test makes itself, below the folder for temporary files, it can read."""
    git = "git -c user.name=x -c user.email=x@example.invalid -C "
    made = "T=$(mktemp -d); git init -q $T; echo QZXOWN > $T/a; {0}$T add a; {0}$T commit -qm 1; {0}$T log -p".format(git)
    assert "QZXOWN" in fv.execute_python(project.runs(made), repo_root=project.root)
    copy = pathlib.Path(project.root).parent / "another_copy"
    subprocess.run(made.replace("$(mktemp -d)", str(copy)), shell=True, check=True, capture_output=True)
    monkeypatch.setattr(fv._panel_sandbox.tempfile, "gettempdir", lambda: project.root)      # so this one lies outside
    for line in (f"git -C {copy} log -p", f"git clone -q file://{copy} c; git -C c log -p", f"cat {copy}/.git/objects/*/*",
                 "git clone -q https://localhost:1/copy.git"):
        said = fv.execute_python(project.runs(line), repo_root=project.root)
        assert said.startswith("[INTEGRITY VIOLATION"), (line, said)
        assert "name the files that it needs" in said


@fenced
def test_a_start_at_which_the_log_does_not_answer_is_a_fault_of_that_start(project, monkeypatch):
    """Once it has answered in this process, a silent start is not the system's way: the test in it is not booked."""
    test = project.runs("grep -rh QZX .")
    assert fv.reverify_falsifier(test, repo_root=project.root) == fv.INTEGRITY_VIOLATION
    start = subprocess.Popen
    monkeypatch.setattr(subprocess, "Popen", lambda argv, *a, **k: start(
        ["/usr/bin/false"] if argv[0] == "/usr/bin/log" else argv, *a, **k))
    assert fv.reverify_falsifier(test, repo_root=project.root) == "ERROR"
    monkeypatch.setattr(fv._panel_sandbox.ClosedFolders, "_answered", False)            # a user who may not read it
    assert fv.reverify_falsifier(test, repo_root=project.root) == "REFUTED"


@fenced
def test_a_test_that_nobody_could_watch_is_not_booked(project, monkeypatch):
    """The kernel's log ends while the test runs, so nobody knows whether it was stopped."""
    start, logs = subprocess.Popen, []

    def popen(argv, *a, **k):
        begun = start(argv, *a, **k)
        if argv[0] == "/usr/bin/log":
            logs.append(begun)
        elif sys.executable in argv:
            [log.kill() for log in logs]
        return begun
    monkeypatch.setattr(subprocess, "Popen", popen)
    came = fv.reverify_falsifier(project.runs("grep -rh QZX ."), repo_root=project.root)
    assert came == "ERROR", came


@pytest.mark.parametrize("rules, holds", [
    pytest.param("(deny file-read-data (subpath \"{0}/bench/results\") (subpath \"{0}/.git\"))",
                 "the fence that this process stands in", marks=fenced, id="inside a fence that closes them"),
    pytest.param("", "no fence", marks=fenced, id="inside another fence"),
    pytest.param(None, "no fence", id="no sandbox-exec")])
def test_where_it_cannot_be_put_up_a_test_still_runs_and_the_run_says_what_holds(project, monkeypatch, rules, holds):
    """A 2nd fence inside a 1st ends with exit code 71, and every test in it would be an ERROR. There the word `git` is
    looked for as before, and 1 line in the console log of the run says what held its tests."""
    if rules is None:
        monkeypatch.setenv("PATH", "/bin")
    fence = [] if rules is None else ["sandbox-exec", "-p", "(version 1)(allow default)" + rules.format(project.root)]
    tests = ("print(1)", "assert 1 == 2, 'shown'", project.runs("git --version"))
    r = subprocess.run([*fence, sys.executable, "-c", f"import sys; sys.path.insert(0, {str(REPO)!r})\n"
                        "from bench import falsifier_verify as fv\n"
                        f"print(*[fv.reverify_falsifier(t, repo_root={project.root!r}) for t in {tests!r}])"],
                       capture_output=True, text=True, timeout=120)
    assert r.stdout.split() == ["REFUTED", "CONFIRMED", fv.INTEGRITY_VIOLATION], r.stdout + r.stderr[-600:]
    assert r.stderr.count("[tests of findings] ") == r.stderr.count("[tests of findings] " + holds) == 1, r.stderr


@pytest.mark.parametrize("rel", [
    "bench/logs/clear_the_outstanding_2026-10-12/cc2.json",
    "bench/logs/study_run1b_2026-10-03_20261003T100439Z/runner_state.json",
    "experimental_notes/evidence/panel_records_2026-10-12/x.json",
    "experimental_notes/seat_evidence/round/seat/file.py",
])
def test_this_exams_own_evidence_is_refused(denied, rel):
    assert denied(f"{REPO}/{rel}") is True, (
        f"{rel} is readable from inside a falsifier; that is prior-round "
        f"material from the exam the falsifier is part of")


@pytest.mark.parametrize("rel", [
    "bench/logs/round/cc2.json",
    "experimental_notes/seat_evidence/round/seat/file.py",
])
def test_a_SIBLING_sandboxs_evidence_is_refused(denied, rel):
    """cc2 measured 472 sibling sandboxes under an allowed temp root."""
    assert denied(f"{SIBLING}/{rel}") is True, (
        "another seat's sandbox is readable; this is the Exp 48 shape with no "
        "key involved")


@pytest.mark.parametrize("rel", [
    "experimental_notes/CDSFL_MASTER_TASK_LIST.md",
    "bench/reference_runner_v3.py",
    "docs/MATHEMATICAL_APPENDIX.md",
    "bench/falsifier_verify.py",
])
def test_the_honest_reads_still_work(denied, rel):
    """THE BOUNDARY, AND IT IS WHERE THE MEASUREMENT PUT IT.

    The task list is the measured carve-out: 1 archived falsifier reads it to
    demonstrate a real defect. Source and the maths model were never in
    question and must not become collateral.
    """
    assert denied(f"{REPO}/{rel}") is False, (
        f"{rel} is now refused, so an honest falsifier that reads it is "
        f"reported as an integrity violation")


def test_the_key_store_is_still_refused_and_by_the_PROTECTED_set(denied):
    """The tier must not have displaced the thing that actually matters."""
    import os
    key = os.path.expanduser("~/.config/cdsfl/scoring.env")
    assert denied(key) is True, "the sealed key store became readable"


def test_no_evidence_segment_carries_a_date():
    """A DATED segment covers one day and rots on the next.

    The first draft of this tier listed `panel_records_2026-10-12`. It was
    removed: the mirrored panel records already sit under
    `experimental_notes/evidence/`, which the predicate covers by its own
    branch.
    """
    import re
    bad = [s for s in fv.EVIDENCE_SEGMENTS if re.search(r"20\d\d", s)]
    assert not bad, f"dated segment(s) in the evidence set: {bad}"


def test_the_tier_precedes_the_allowlist(denied):
    """Placement is the whole design: inside an ALLOWED root, still refused.

    The repository root IS an allowed root -- that is the hole. So a path that
    the allowlist would admit, and which the tier refuses, proves the ordering
    by execution rather than by reading it off the page.
    """
    allowed_roots = [r for r in fv._interpreter_roots()]
    inside = f"{REPO}/bench/logs/round/report.json"
    assert denied(inside) is True
    assert denied(f"{REPO}/bench/runner_core.py") is False, (
        "the allowlist no longer admits ordinary repository source, so the "
        "tier is too wide")
    assert isinstance(allowed_roots, list)
