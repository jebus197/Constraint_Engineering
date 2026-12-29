"""What every PAID start does before its first question.

WHY THIS FILE EXISTS, 2026-12-27. The simulated start grew these steps out of the faults of its own
runs. They stood in `bench/tools/run_simulated_experiment.py` and not in the runner, so no paid start
had them. Played with a stand-in for each reviewer, a paid run worked unwatched, left the record of
earlier runs open to the reviewer with a shell, began a new run when it was told to go on with one
that was not there, and wrote down neither its settings nor the code it ran on. The founder's ruling
of 2026-10-12: "We keep all the useful lessons we have learned from the simulated runs and apply them."

`launcher_core.dispatch_experiment` is the only caller. `launch_exp40.py` and the runner's own `run`
command call the runner directly and pass none of this; no experiment that waits uses them. The steps
stand in a file of their own because importing `launcher_core` loads the paid keys, which a test must
not do.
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
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LOGS = REPO / "bench" / "logs"

#: What a reviewer of a paid run may not read: what earlier runs and reviews found, and the history,
#: in which old answer keys still stand. The kernel's fence holds the Claude program to it, and since
#: 2026-12-28 the code of the others too, and every re-run of a finding's test (`panel_sandbox.ClosedFolders`).
#: THE LIMITS: where that one cannot be put up, a program that is not Python reads them through a folder
#: above (`grep -r`), and the record of the start says so; the published copy of the project and the rest
#: of this disk stay in reach. `key_access_forensics.py` looks for traces.
CLOSED = ("bench/logs", "experimental_notes/evidence", "experimental_notes/seat_evidence",
          "bench/results", ".git")
#: And beside it where the text lies OUTSIDE the project (an exam), since 2026-12-28: a note that prints which claims
#: were planted, counts, settings, and their copies on this disk (`panel_sandbox._closed_off`). In words that tell
#: nobody where a key or a text lies; by the 1st `key_access_forensics.py` knows that the project was closed.
CLOSED_TOO = ("the whole project", "the home folder but for programs", "the temporary folders", "other disks",
              "the memory database")


def _begun(name: str) -> list:
    """The folders of the runs under this very name that have kept a round, the newest last."""
    own = re.compile(re.escape(name) + r"_\d{8}T\d{6}Z")
    return sorted(d for d in LOGS.glob("*") if own.fullmatch(d.name) and (d / "checkpoint.json").is_file())


def how_it_stands(name: str) -> tuple:
    """How the newest run under this name stands, in 1 word, and its folder. `bench/arc_sequencer.sh`
    asks before every leg and after it, so that no run is paid for twice.

    NONE: no round of it is kept. BROKEN_OFF: it has not come to its end and can go on, also where nobody answered
    any more, because the credit or the allowance was used up. CONVERGED. ENDED: all its rounds or all its time
    used up, a result too (the founder, 2026-12-28). STOPPED: by an alarm or a fault.
    A run writes its verdict before the closing sweeps and its report last. So it is over when it has both,
    and the report is no older than its last round: 1 that was carried on by hand has an old report.
    """
    begun = _begun(name)
    if not begun:
        return "NONE", ""
    folder = begun[-1]
    verdict, report = folder / "completion_signal.json", folder / f"{name}_report.json"
    if not (verdict.is_file() and report.is_file()
            and report.stat().st_mtime >= (folder / "checkpoint.json").stat().st_mtime):
        return "BROKEN_OFF", folder
    said = json.loads(verdict.read_text(encoding="utf-8"))
    if said.get("status") == "CONVERGED":
        return "CONVERGED", folder
    if said.get("reason") == "all_models_failed":
        return "BROKEN_OFF", folder
    used_up = str(said.get("reason")).startswith(("ROUNDS_USED_UP", "WALL_CLOCK_CAP"))
    return "ENDED" if used_up and said.get("status") == "INCOMPLETE" else "STOPPED", folder


def run_folder(cfg) -> Path:
    """The run's own folder. A resume with nothing to go on with is refused: it began a new paid
    run without a word, and a longer name that begins like this one was taken for it."""
    if not cfg.resume:
        return LOGS / f"{cfg.experiment_name}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    begun = _begun(cfg.experiment_name)
    if not begun:
        raise SystemExit(f"REFUSED: --resume, and no folder {cfg.experiment_name}_<time> in {LOGS} "
                         "holds a checkpoint.json. Start it without --resume.")
    return begun[-1]


def _closed_to_tests(stands_in, text) -> list:
    """What a finding's test may not read where the text lies outside the project. Python has the project on its path
    and lists 2 folders for every import, so the root and `bench` stay open and all that lies in them is closed. The
    observer lets a test read the texts of other runs, iCloud's copies of the session records and the user's temporary
    folder, where this project's own tests leave copies of the exams' MANIFEST by the hundred
    (experimental_notes/evidence/the_cells_2026-12-28/fence_round_an_exam.py counts them)."""
    from bench.panel_sandbox import lying_about, users_temp
    texts, stays = Path.home() / "CDSFL_review_targets", {REPO / "bench", *REPO.parents}
    for place in (Path(stands_in).resolve(), Path(text).resolve()):
        stays |= {place, *place.parents}
    places = [*REPO.iterdir(), *(REPO / "bench").iterdir(), *(texts.iterdir() if texts.is_dir() else ()),
              Path.home() / "Library/Caches/CloudKit", users_temp(), *lying_about()]
    return [p for p in places if p.resolve() not in stays]


def _says(*command) -> str:
    """What a program prints, or why it could not be asked."""
    try:
        r = subprocess.run(command, cwd=REPO, capture_output=True, text=True, timeout=60)
        return (r.stdout or r.stderr).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return f"{type(e).__name__}: {e}"


def declared_reviewers(exp_config, cfg) -> bool:
    """Cut the list of reviewers to those the settings name, and CC2, which checks findings in every
    run. Says whether 1 of them costs money.

    Until 2026-12-28 all 6 stood in it: a run that names 1 free reviewer asked 4 paid ones as well
    whether they answer, and was refused when 1 of them did not. A name that nobody has was passed
    over without a word. And a free reviewer went on to a paid route when its own failed: its 2nd
    attempt now goes over the subscription too.
    """
    from runner_core import CC2_COPIES
    have = {m.label: m for m in exp_config.models}
    have |= {name: replace(have["CC2"], label=name, role="participant")
             for name in CC2_COPIES if "CC2" in have}
    named = list(cfg.models)
    wrong = sorted({n for n in named if n not in have or named.count(n) > 1})
    if wrong or not named:
        raise SystemExit(f"REFUSED: the settings name {named} as reviewers; unknown or named twice: "
                         f"{wrong}. There are {sorted(have)}.")
    # A reviewer that costs nothing never goes over to a route that costs money, in a paid run neither
    # (2026-12-28). A used-up subscription would have bought its answers elsewhere without a word; the run
    # goes on without it instead ("it should not block", the founder, 2026-10-07).
    asked = [replace(m, secondary_api="claude_cli", secondary_model_id="opus") if m.api == "claude_cli" else m
             for m in have.values() if m.label in named or m.label == "CC2"]
    exp_config.models = asked
    return any(m.api != "claude_cli" for m in asked)


@contextmanager
def prepared(exp_config, cfg):
    """Reviewers, folder, fence, closed archive, record, console log, record of calls and watch, in this
    order: whatever is refused is refused before anything is asked, paid or left on disk."""
    import socket

    import experiment_11_orchestrator as seats
    from bench import panel_sandbox
    from bench.cost_ledger import CALLS, meter
    from bench.paid_dispatch_authorisations import AUTHORISATIONS, authorisation_for
    from bench.tools.run_simulated_experiment import _start_cy_watchdog, _Tee, redacted_declared_config
    from live_dispatch_policy import install_paid_tripwire

    paid = declared_reviewers(exp_config, cfg)
    # "No paid dispatch can happen without my express authorisation" (the founder, 2026-10-29). The panel
    # asked this ledger, an experiment did not (pf:ee787f54d237). It names every experiment by itself.
    his_word = authorisation_for(cfg.experiment_name) or {}
    if paid and not his_word.get("founder_verbatim"):
        raise SystemExit(f"REFUSED: {cfg.experiment_name} costs money, and {AUTHORISATIONS.name} "
                         "holds no word of the founder for it.")
    # His word stands for each of them once. The chain asks how a leg stands before it starts it; a start by hand did not,
    # and without --resume it began a broken-off or a finished experiment anew (seat `cc2`, 2026-12-29).
    stands, kept = how_it_stands(cfg.experiment_name) if paid and not cfg.resume else ("NONE", "")
    if stands != "NONE":
        raise SystemExit(f"REFUSED: rounds of {cfg.experiment_name} are paid for already ({stands}): {kept}. --resume goes "
                         "on with it. To run it anew, move that folder out of bench/logs first.")
    if paid and not cfg.domain_cut_enforced:
        raise SystemExit(f"REFUSED: {cfg.experiment_name} names no severity scale (domain_cut_enforced, "
                         "severity_application). Without one a finding counts as critical from 0.7 in every subject, "
                         "and that cut is not to be used again (the founder, 2026-11-26).")
    folder = run_folder(cfg)
    text = (REPO / cfg.test_article).resolve()
    exam = not text.is_relative_to(REPO)
    # A run on the project's own code names no folder, and `confine` can fence nobody who stands inside
    # the project. So the reviewer gets an empty folder of its own and reads the project from there.
    own = "" if cfg.panel_cwd else tempfile.mkdtemp(prefix="cdsfl_paid_seat_", dir="/tmp" if exam else None)
    cfg.panel_cwd = cfg.panel_cwd or own
    with_a_shell = [m.label for m in exp_config.models if m.api == "claude_cli"]
    if own and len(with_a_shell) > 1:    # a folder each, or 1 comes upon what another wrote, in the blind round too
        for name in with_a_shell:
            (Path(own) / name).mkdir()
    temp, before = tempfile.tempdir, {
        name: os.environ.get(name) for name in ("CDSFL_SEAT_UNSEEN", "CDSFL_SEAT_TEXT", "TMPDIR", CALLS)}
    os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(str(REPO / p) for p in CLOSED)
    os.environ[CALLS] = str(folder / "calls")
    out, err, resolver = sys.stdout, sys.stderr, socket.getaddrinfo
    try:
        if exam:                 # the user's temporary folder is closed then, so the run gets one of its own
            os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(map(str, _closed_to_tests(cfg.panel_cwd, text)))
            os.environ["CDSFL_SEAT_TEXT"] = str(text)
            os.environ["TMPDIR"] = tempfile.tempdir = tempfile.mkdtemp(prefix="cdsfl_run_", dir="/tmp")
        if not paid:             # nobody costs money, so whatever reaches a paid address is a fault
            install_paid_tripwire()
        fence = seats._confine_seat_command(["claude"], cfg.panel_cwd)[1]
        if fence not in (panel_sandbox.CONFINED, panel_sandbox.CLOSED_OFF, panel_sandbox.NO_CONFINEMENT):
            raise SystemExit(f"REFUSED: the reviewer with a shell cannot be fenced in {cfg.panel_cwd}: {fence}")
        whole = fence == panel_sandbox.CLOSED_OFF
        if whole:                # tried once before anybody is paid: the text can be read, and the project cannot
            looks = seats._confine_seat_command(
                ["/bin/sh", "-c", 'head -c 1 "$0" && ! ls "$1"', str(text), str(REPO)], cfg.panel_cwd)[0]
            tried = subprocess.run(looks, cwd=cfg.panel_cwd, capture_output=True, text=True, timeout=60)
            if tried.returncode:
                raise SystemExit(f"REFUSED: the fence does not hold as it should: {tried.stderr or tried.stdout}")
        with panel_sandbox.ClosedFolders(os.environ["CDSFL_SEAT_UNSEEN"].split(os.pathsep)) as tests:
            pass                 # tried once here, and again at the start of every test
        if whole and not tests.mechanism.startswith(panel_sandbox.KERNEL_FENCE):
            raise SystemExit(f"REFUSED: no fence stands round the tests of findings, so any of them could read the "
                             f"project: {tests.mechanism}")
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
            "costs_money": paid,
            "fence": fence,
            "fence_round_the_tests": tests.mechanism,
            "closed_to_the_reviewers": CLOSED + CLOSED_TOO * whole,
            "settings": redacted_declared_config(cfg),
        }, indent=2), encoding="utf-8")
        console = folder / "console.log"
        sys.stdout, sys.stderr = _Tee(out, console), _Tee(err, console)
        print(f"{'PAID RUN' if paid else 'RUN OVER THE SUBSCRIPTION, PAID ADDRESSES CLOSED:'} "
              f"{cfg.experiment_name}\n  folder: {folder}\n  settings and commit: {record.name}\n"
              f"  reviewers' folder: {cfg.panel_cwd}\n  fence: {fence}\n"
              f"  fence round the tests of findings: {tests.mechanism}", flush=True)
        if paid:
            print(f"  the estimate the founder was given: {his_word.get('estimate_told') or 'none'}", flush=True)
        _start_cy_watchdog(folder, console, hours=cfg.wall_clock_cap_s / 3600 + 12)
        with seats.login_kept():
            yield folder
    finally:
        try:
            if (folder / "calls" / "calls.jsonl").is_file():
                print(f"  What the calls of this run have come to:\n{meter(folder / 'calls')}", flush=True)
        except Exception as e:  # noqa: BLE001 — a count may not take the place of the run's own end
            print(f"  the calls could not be counted: {type(e).__name__}: {e}", flush=True)
        sys.stdout, sys.stderr, socket.getaddrinfo = out, err, resolver
        for name, was in before.items():
            os.environ.pop(name, None)
            if was is not None:
                os.environ[name] = was
        scratch, tempfile.tempdir = tempfile.tempdir if exam else None, temp
        # Nothing a reviewer wrote is thrown away (ruling of 2026-09-17). An empty temporary folder is: every later exam
        # has to close it by name, and 1,000 of them made each test of a finding 7 s slower (measured, 2026-12-29).
        for left, name in ((own, "reviewers_folder"), (scratch, "temporary_folder")):
            if left and Path(left).name.startswith("cdsfl_"):
                wrote = left == own or any(not p.is_dir() for p in Path(left).rglob("*"))
                if wrote and folder.is_dir():
                    shutil.move(left, folder / f"{name}_{Path(left).name[-8:]}")
                elif not wrote:
                    shutil.rmtree(left)


if __name__ == "__main__":      # python3 bench/paid_start.py SETTINGS_FILE
    print(*how_it_stands(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["experiment_name"]))
