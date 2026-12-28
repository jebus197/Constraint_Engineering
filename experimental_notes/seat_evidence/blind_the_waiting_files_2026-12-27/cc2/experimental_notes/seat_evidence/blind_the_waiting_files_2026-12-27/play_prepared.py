# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 693b5039b1476d12ef0849f2bcb75a7c8d20c2dfb3f4d2dcaec64c0b0d699175
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""cc2, 2026-12-27. Plays bench/paid_start.prepared with a stand-in experiment (no run, no model, no watch).
Fake experiment name so no real experiment's folder appears in bench/logs; /bin/echo stands in for the
Claude program. Checks: refusal of a bare --resume, the prefix name, the record, the unseen list during
and after, the fence on the reviewer's own folder, and what an exception inside the block leaves."""
import os, sys, json, shutil, types
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [REPO, os.path.join(REPO, "bench")]
os.environ["CDSFL_NO_CY_WATCHDOG"] = "1"
import experiment_11_orchestrator as seats
seats.CLAUDE_CLI = "/bin/echo"
from bench import paid_start as P
import reference_runner_v3 as R

NAME = "cc2_standin_paid_start"
def cfg(**kw):
    c = R.RunnerConfig(experiment_name=NAME, models=["CC2"], panel_cwd="", resume=False)
    for k, v in kw.items(): setattr(c, k, v)
    return c
exp = types.SimpleNamespace(models=[types.SimpleNamespace(label="CC2", api="claude_cli", model_id="opus")], logs_dir=None)
made = []
try:
    # 1. --resume with nothing to go on with
    try:
        P.run_folder(cfg(resume=True)); print("resume, nothing there: NOT refused  <-- FALSIFIED")
    except SystemExit as e:
        print("resume, nothing there: refused:", str(e)[:70])
    # 2. a longer name that begins alike, with a checkpoint
    longer = P.LOGS / f"{NAME}_extra_20270101T000000Z"; longer.mkdir(parents=True); (longer/"checkpoint.json").write_text("{}"); made.append(longer)
    try:
        print("resume, only a longer name:", P.run_folder(cfg(resume=True)).name, " <-- FALSIFIED")
    except SystemExit:
        print("resume, only a longer name: refused")
    # 3. a normal start, then an exception inside the block
    before = os.environ.get("CDSFL_SEAT_UNSEEN")
    c = cfg()
    try:
        with P.prepared(exp, c) as folder:
            made.append(folder)
            inside = os.environ.get("CDSFL_SEAT_UNSEEN", "")
            own = c.panel_cwd
            print("folder:", folder.name, "| reviewers' folder outside the repo:", not own.startswith(REPO))
            print("unseen inside:", [os.path.relpath(p, REPO) for p in inside.split(os.pathsep)])
            (__import__("pathlib").Path(own) / "seat_note.txt").write_text("written by the seat")
            raise RuntimeError("stand-in run crashed")
    except RuntimeError as e:
        print("exception came through:", e)
    print("unseen after:", os.environ.get("CDSFL_SEAT_UNSEEN"), "| was before:", before)
    rec = json.loads(next(folder.glob("start_*.json")).read_text())
    print("record keys:", sorted(rec)); print("fence:", rec["fence"]); print("reviewers:", rec["reviewers"])
    print("console.log lines:", len((folder/"console.log").read_text().splitlines()))
    moved = list(folder.glob("reviewers_folder_*"))
    print("reviewer's folder kept:", [m.name for m in moved], "note kept:", bool(moved and (moved[0]/"seat_note.txt").is_file()),
          "| temp gone:", not os.path.exists(own))
    print("sys.stdout restored:", sys.stdout is sys.__stdout__)
finally:
    for m in made: shutil.rmtree(m, ignore_errors=True)
