# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 96d55cf55677fc1a0d1f2b59d10c22f79086f92d87fa3ee9e42aa545c6a3ca63
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""What every PAID start does before its first question.

WHY THIS FILE EXISTS, 2026-12-27. The simulated start grew these steps out of the faults of its own
runs. They stood in `bench/tools/run_simulated_experiment.py` and not in the runner, so no paid start
had them. Played with a stand-in for each reviewer, a paid run worked unwatched, left the record of
earlier runs open to the reviewer with a shell, began a new run when it was told to go on with one
that was not there, and wrote down neither its settings nor the code it ran on. The founder's ruling
of 2026-10-12: "We keep all the useful lessons we have learned from the simulated runs and apply them."

`launcher_core.dispatch_experiment` is the only caller, and every paid launcher goes through it. The
steps stand in a file of their own because importing `launcher_core` loads the paid keys, which a test
must not do.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LOGS = REPO / "bench" / "logs"

#: What a reviewer of a paid run may not read: what earlier runs and reviews found, and the history,
#: in which old answer keys still stand. The kernel's fence holds the Claude program to it; the observer
#: in `falsifier_verify` holds the others' own code to it, and every re-run of a finding's test. THE LIMIT:
#: the published copy of the project and the rest of this disk stay in reach. `key_access_forensics.py`
#: looks for traces.
CLOSED = ("bench/logs", "experimental_notes/evidence", "experimental_notes/seat_evidence",
          "bench/results", ".git")


def run_folder(cfg) -> Path:
    """The run's own folder. A resume with nothing to go on with is refused: it began a new paid
    run without a word, and a longer name that begins like this one was taken for it."""
    if not cfg.resume:
        return LOGS / f"{cfg.experiment_name}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    own = re.compile(re.escape(cfg.experiment_name) + r"_\d{8}T\d{6}Z")
    begun = sorted(d for d in LOGS.glob("*") if own.fullmatch(d.name) and (d / "checkpoint.json").is_file())
    if not begun:
        raise SystemExit(f"REFUSED: --resume, and no folder {cfg.experiment_name}_<time> in {LOGS} "
                         "holds a checkpoint.json. Start it without --resume.")
    return begun[-1]


def _says(*command) -> str:
    """What a program prints, or why it could not be asked."""
    try:
        r = subprocess.run(command, cwd=REPO, capture_output=True, text=True, timeout=60)
        return (r.stdout or r.stderr).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return f"{type(e).__name__}: {e}"


@contextmanager
def prepared(exp_config, cfg):
    """Folder, fence, closed archive, record, console log and watch, in this order: whatever is
    refused is refused before anything is asked, paid or left on disk."""
    import experiment_11_orchestrator as seats
    from bench import panel_sandbox
    from bench.tools.run_simulated_experiment import _start_cy_watchdog, _Tee, redacted_declared_config

    folder = run_folder(cfg)
    # A run on the project's own code names no folder, and `confine` can fence nobody who stands inside
    # the project. So the reviewer gets an empty folder of its own and reads the project from there.
    own = "" if cfg.panel_cwd else tempfile.mkdtemp(prefix="cdsfl_paid_seat_")
    cfg.panel_cwd = cfg.panel_cwd or own
    before = os.environ.get("CDSFL_SEAT_UNSEEN")
    os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(str(REPO / p) for p in CLOSED)
    out, err = sys.stdout, sys.stderr
    try:
        fence = seats._confine_seat_command(["claude"], cfg.panel_cwd)[1]
        if fence not in (panel_sandbox.CONFINED, panel_sandbox.NO_CONFINEMENT):
            raise SystemExit(f"REFUSED: the reviewer with a shell cannot be fenced in {cfg.panel_cwd}: {fence}")
        now = datetime.now(timezone.utc)
        folder.mkdir(parents=True, exist_ok=True)
        exp_config.logs_dir = folder
        record = folder / f"start_{now:%Y%m%dT%H%M%SZ}.json"
        record.write_text(json.dumps({
            "started_utc": now.isoformat(timespec="seconds"),
            "command": sys.argv,
            "commit": _says("git", "rev-parse", "HEAD"),
            "changed_files": _says("git", "status", "--porcelain").splitlines(),
            "claude_program": _says(seats.CLAUDE_CLI or "claude", "--version"),
            "reviewers": {m.label: f"{m.api} {m.model_id}" for m in exp_config.models
                          if m.label in cfg.models},
            "fence": fence,
            "closed_to_the_reviewers": CLOSED,
            "settings": redacted_declared_config(cfg),
        }, indent=2), encoding="utf-8")
        console = folder / "console.log"
        sys.stdout, sys.stderr = _Tee(out, console), _Tee(err, console)
        print(f"PAID RUN {cfg.experiment_name}\n  folder: {folder}\n  settings and commit: {record.name}\n"
              f"  reviewers' folder: {cfg.panel_cwd}\n  fence: {fence}", flush=True)
        _start_cy_watchdog(folder, console)
        yield folder
    finally:
        sys.stdout, sys.stderr = out, err
        os.environ.pop("CDSFL_SEAT_UNSEEN", None)
        if before is not None:
            os.environ["CDSFL_SEAT_UNSEEN"] = before
        if own and folder.is_dir():      # nothing a reviewer wrote is thrown away (ruling of 2026-09-17)
            shutil.move(own, folder / f"reviewers_folder_{Path(own).name[-8:]}")
