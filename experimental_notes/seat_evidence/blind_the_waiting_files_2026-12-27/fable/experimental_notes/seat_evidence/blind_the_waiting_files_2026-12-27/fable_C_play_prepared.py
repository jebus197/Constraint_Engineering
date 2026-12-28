# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cadb1a9482f5c763f09103322f65d8dc71af9b3d75cecc2f3fbdf2ddad62fd5f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question C: play `paid_start.prepared` with a stand-in for the experiment.
Nothing is asked and nothing is paid: `run_experiment` is replaced, CLAUDE_CLI is /bin/echo,
the watch is replaced by a recorder, LOGS is a scratch folder."""
import ast, os, sys, json, pathlib, subprocess, tempfile, traceback, shutil
REPO = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import bench.reference_runner_v3 as runner
import experiment_11_orchestrator as seats
from bench import paid_start as start
from bench.tools import run_simulated_experiment as simulated

scratch = pathlib.Path(tempfile.mkdtemp(prefix="fable_paid_"))
logs = scratch / "logs"; logs.mkdir()
start.LOGS = logs
watched = []
simulated._start_cy_watchdog = lambda *a: watched.append(a)
seats.CLAUDE_CLI = "/bin/echo"
source = (REPO / "bench" / "launcher_core.py").read_text(encoding="utf-8")
cut = next(n for n in ast.parse(source).body if getattr(n, "name", "") == "dispatch_experiment")
names = {"_refuse_on_validity": lambda: None}
exec(compile(ast.Module([cut], []), "launcher_core.py", "exec"), names)

def play(experiment, **settings):
    runner.run_experiment = experiment
    exp = seats.load_default_config()
    cfg = runner.RunnerConfig(experiment_name="exp99_played", **settings)
    try:
        return ("returned", names["dispatch_experiment"](exp, "the directives", cfg), exp, cfg)
    except BaseException as e:   # noqa: BLE001 - the attack wants to see every ending
        return ("raised", e, exp, cfg)

results = {}

# 1. The experiment raises: is its own exception what comes out, and is the folder kept?
def boom(exp, d, cfg):
    pathlib.Path(cfg.panel_cwd, "left.txt").write_text("x")
    raise RuntimeError("the experiment failed")
how, what, exp, cfg = play(boom)
folder = pathlib.Path(exp.logs_dir)
results["1 exception passes through"] = (how, type(what).__name__, str(what))
results["1 reviewers folder kept"] = [p.name for p in folder.glob("reviewers_folder_*/*")]
results["1 env restored"] = "CDSFL_SEAT_UNSEEN" not in os.environ
results["1 streams restored"] = (sys.stdout is sys.__stdout__, sys.stderr is sys.__stderr__)

# 2. Something inside the run removes the variable (a seat environment scrub, a test, a helper).
def scrub(exp, d, cfg):
    os.environ.pop("CDSFL_SEAT_UNSEEN", None)
    return {"converged_at": 6}
how, what, exp, cfg = play(scrub)
results["2 variable gone during the run"] = (how, type(what).__name__, str(what)[:80])
results["2 reviewers folder still in tmp (not moved)"] = os.path.isdir(cfg.panel_cwd)
sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__

# 3. A folder with a tilde, as a person types it.
home_rel = "~/" + os.path.relpath(scratch, os.path.expanduser("~")) if str(scratch).startswith(os.path.expanduser("~")) else None
how, what, exp, cfg = play(lambda *a: {}, panel_cwd="~/CDSFL_review_targets/current")
results["3 tilde folder"] = (how, type(what).__name__, str(what)[:160])

# 4. The reviewer leaves a folder it made unwritable (chmod 555) with a file in it.
def locked(exp, d, cfg):
    p = pathlib.Path(cfg.panel_cwd, "locked"); p.mkdir(); (p / "f").write_text("x"); p.chmod(0o555)
    return {"converged_at": 6}
how, what, exp, cfg = play(locked)
results["4 unwritable folder left by the reviewer"] = (how, type(what).__name__ if how == "raised" else "ok", str(what)[:120])

# 5. The staged, read-only exam folder as panel_cwd: nothing may be written into it by the start.
staged = scratch / "staged" / "current"; staged.mkdir(parents=True); (staged / "DOC.md").write_text("exam")
staged.chmod(0o555)
def look(exp, d, cfg):
    line, fence = seats._confine_seat_command(["/bin/ls", "-a", cfg.panel_cwd], cfg.panel_cwd)
    r = subprocess.run(line, cwd=cfg.panel_cwd, capture_output=True, text=True, timeout=60)
    return {"fence": fence, "argv0": line[0], "flag": line[1] if len(line) > 1 else None, "ls": r.stdout.split(), "err": r.stderr[:200]}
how, what, exp, cfg = play(look, panel_cwd=str(staged))
results["5 staged read-only folder"] = (how, what if how == "returned" else repr(what)[:200])
results["5 staged folder still holds 1 file"] = sorted(p.name for p in staged.iterdir())
staged.chmod(0o755)

# 6. Second start in the same second, not a resume: same folder?
import datetime
how1, _, exp1, _ = play(lambda *a: {})
how2, _, exp2, _ = play(lambda *a: {})
results["6 two starts in a row share a folder"] = (str(exp1.logs_dir) == str(exp2.logs_dir))

# 7. What the record says for a run on the project's own code: settings.panel_cwd
rec = json.loads(next(pathlib.Path(exp1.logs_dir).glob("start_*.json")).read_text())
results["7 record: panel_cwd in settings"] = rec["settings"].get("panel_cwd", "")[:60]
results["7 record: reviewers"] = rec["reviewers"]
results["7 record: fence"] = rec["fence"]
results["watch started per start"] = len(watched)
for k, v in results.items():
    print(f"{k}: {v}")
