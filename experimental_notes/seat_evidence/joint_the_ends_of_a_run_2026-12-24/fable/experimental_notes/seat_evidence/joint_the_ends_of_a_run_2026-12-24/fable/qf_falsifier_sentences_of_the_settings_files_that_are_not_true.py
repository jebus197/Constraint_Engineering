# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ff4d1df700c61601b5e55c83623c03bc54e474d1d7c50aa1f24ad2ab2d5233d4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""FALSIFIER, QUESTION F, seat `fable` (fork), 2026-12-24: sentences of the 2 settings files that the
project itself contradicts. Reads the REAL files, runner, start script and folders; retypes nothing.

usage: python3 -B <this file> [memory settings file] [runner_core settings file]
       from the project folder; default: the 2 files in experimental_notes/data
Prints FALSIFIED and exits 1 if any sentence is contradicted; exits 0 if none is.
"""
import json
import pathlib
import re
import sys

REPO = pathlib.Path.cwd()
DATA = REPO / "experimental_notes/data"
given = [pathlib.Path(a) for a in sys.argv[1:3]]
paths = given if len(given) == 2 else [DATA / f"b20_settings_proposal_{n}.json" for n in ("memory", "runner_core")]
runner = (REPO / "bench/reference_runner_v3.py").read_text(encoding="utf-8").splitlines()
start = (REPO / "scripts/launch_the_orchestrator_run_v2_2026-11-24.sh").read_text(encoding="utf-8")


def line_of(needle, last=False):
    at = [i + 1 for i, ln in enumerate(runner) if needle in ln]
    assert at, f"the runner no longer holds {needle!r}; this falsifier must be read again"
    return max(at) if last else min(at)


wrong = []
for path in paths:
    notes = json.loads(path.read_text(encoding="utf-8"))
    status, success = notes["_status"], notes["_what_counts_as_success"]
    # 1. where the reviewers' own proposals are kept
    if "kept below experimental_notes/seat_evidence/" in status:
        held = [p for p in (REPO / "experimental_notes/seat_evidence").rglob("*")
                if p.is_file() and p.suffix != ".py" and "scratch" not in p.parts
                and "joint_the_ends_of_a_run_2026-12-24" not in p.parts      # today's copies are not theirs
                and '"test_article"' in p.read_text(encoding="utf-8", errors="replace")]
        if not held:
            wrong.append(f"{path.name} _status: says the reviewers' own are kept below "
                         f"experimental_notes/seat_evidence/, and 0 settings files lie there")
    m = re.search(r"kept below (bench/logs/\S+?/sandbox_harvest/)", status)
    if m and not list((REPO / m.group(1)).glob("*/attempt-*/files/experimental_notes/data/b20_settings_proposal_*.json")):
        wrong.append(f"{path.name} _status: no reviewer's proposal lies below {m.group(1)}")
    # 2. which files the start script wants committed
    if "while any file is uncommitted" in status and "':(exclude)bench/logs'" in start:
        wrong.append(f"{path.name} _status: says ANY uncommitted file refuses the start; the start script "
                     f"leaves bench/logs out, where every run folder lies")
    # 3. the lines of the other target
    for key, note in notes.items():
        m = key.startswith("_why") and re.search(r"bench/runner_core\.py (more than )?(\d+)\.", note)
        if m:
            real = sum(1 for _ in (REPO / "bench/runner_core.py").open(encoding="utf-8"))
            if (real <= int(m.group(2))) if m.group(1) else (real != int(m.group(2))):
                wrong.append(f"{path.name} {key}: says {m.group(0)!r}, the file has {real} lines")
    # 4. a paused run and the seal
    pause_writes = line_of("_write_report_json(partial_report, result)", last=True)
    sealed_at = line_of('result["merkle_chain"] = {')
    if ("ends or pauses by itself, its report holds every round and is sealed" in success
            and "part report" not in success and pause_writes < sealed_at):
        wrong.append(f"{path.name} _what_counts_as_success: says the report of a run that ends OR PAUSES is "
                     f"sealed; a pause writes its part report at line {pause_writes} and exits, the seal is "
                     f"made at line {sealed_at}, after the round loop")
    # 5. the round in which no seat answered
    failed_at, kept_at = line_of('result["terminated"] = problem'), line_of('result["rounds"].append(round_data)')
    if ("its report holds every round" in success and "not in the report" not in success and failed_at < kept_at):
        wrong.append(f"{path.name} _what_counts_as_success: says the report holds every round; a round in which "
                     f"no seat answered ends the run at line {failed_at}, before it is kept at line {kept_at}")
for w in wrong:
    print("FALSIFIED:", w)
if not wrong:
    print(f"clean: no sentence of {[p.name for p in paths]} is contradicted by these 5 checks")
raise SystemExit(1 if wrong else 0)
