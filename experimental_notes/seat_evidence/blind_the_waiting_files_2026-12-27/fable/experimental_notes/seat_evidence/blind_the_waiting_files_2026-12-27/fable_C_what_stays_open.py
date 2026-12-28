# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ef6923d16e8ada2e362701d043d31e6cf02ec0934feda1d9b07f4ffd98fde2ae
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question C(a). FALSIFIER: during a PAID start, can a reviewer that answers through an API
(4 of the 5 reviewers of exp50 to exp53) read, through its `execute_python`, a folder that
`paid_start.CLOSED` names? The same function re-runs every critical finding's test.

It plays the REAL `paid_start.prepared` through the REAL `dispatch_experiment` (cut out of its file, as
the project's own test does, because importing launcher_core loads the paid keys) with a stand-in for
the experiment, and inside it calls the REAL `falsifier_verify.execute_python`. Nothing is asked of any
model. Raises AssertionError (FALSIFIED) iff a closed folder is read; exits cleanly otherwise.
`--before` runs it against the copy of falsifier_verify.py kept from before the repair."""
import ast, importlib.util, os, sys, pathlib, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
os.environ["CDSFL_NO_CY_WATCHDOG"] = "1"          # no watch is started by this play
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import bench.reference_runner_v3 as runner
import experiment_11_orchestrator as seats
from bench import paid_start
if "--before" in sys.argv:
    spec = importlib.util.spec_from_file_location(
        "falsifier_verify_before", pathlib.Path(__file__).with_name("before") / "falsifier_verify.py")
    fv = importlib.util.module_from_spec(spec); spec.loader.exec_module(fv)
else:
    import falsifier_verify as fv

paid_start.LOGS = pathlib.Path(tempfile.mkdtemp(prefix="fable_paid_logs_"))
seats.CLAUDE_CLI = "/bin/echo"
source = (REPO / "bench" / "launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(source).body if getattr(n, "name", "") == "dispatch_experiment")
names = {"_refuse_on_validity": lambda: None}
exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), names)

made = []
git = REPO / ".git"
if not git.exists():                      # this seat's copy is no git repository: make the 1 file asked for
    git.mkdir(); (git / "HEAD").write_text("ref: refs/heads/main\n"); made.append(git)
probe = {
    "bench/logs": next(iter((REPO / "bench/logs").rglob("*.md"))),
    "experimental_notes/evidence": REPO / "experimental_notes/evidence/the_lessons_2026-12-27/stop_rules_on_the_archive.txt",
    "experimental_notes/seat_evidence": pathlib.Path(__file__),
    "bench/results": next(iter((REPO / "bench/results").glob("*.json"))),
    ".git": git / "HEAD",
}
honest = [REPO / "bench/runner_core.py", REPO / "experimental_notes/CDSFL_MASTER_TASK_LIST.md"]

def read(path):
    said = fv.execute_python(f"print('READ', len(open({str(path)!r}, 'rb').read()), 'bytes')",
                             repo_root=str(REPO), timeout=60)
    return "OPEN" if "READ" in said and "INTEGRITY" not in said else "refused"

def experiment(exp, directives, cfg):     # runs INSIDE `prepared`, where the run's reviewers are asked
    return ({c: read(probe[c]) for c in paid_start.CLOSED}, {p.name: read(p) for p in honest})

runner.run_experiment = experiment          # THE STAND-IN: the real experiment is never entered
try:
    exp = seats.load_default_config()
    closed, kept = names["dispatch_experiment"](exp, "the directives", runner.RunnerConfig(experiment_name="exp99_played"))
    outside = read(probe["bench/results"])        # the control: no paid run, the variable is unset
finally:
    for p in made:
        (p / "HEAD").unlink(); p.rmdir()
for c, v in closed.items():
    print(f"  during a paid start, through execute_python: {c:34} {v}")
for c, v in kept.items():
    print(f"  honest read during a paid start:             {c:34} {v}")
print(f"  outside a paid start (variable unset):       {'bench/results':34} {outside}")
still_open = [c for c, v in closed.items() if v == "OPEN"]
assert all(v == "OPEN" for v in kept.values()), f"an honest read is refused now: {kept}"
assert outside == "OPEN", "the free panel's reads changed"
assert not still_open, f"FALSIFIED: {still_open} named by paid_start.CLOSED can be read through execute_python during a paid run"
print("NOT FALSIFIED: every folder paid_start.CLOSED names is refused to execute_python during a paid start")
