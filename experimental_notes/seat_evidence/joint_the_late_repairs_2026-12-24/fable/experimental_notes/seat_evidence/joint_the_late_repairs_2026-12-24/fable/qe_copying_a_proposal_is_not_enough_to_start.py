# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 722869256a969bc99f250cc00967595e696488e66f62669cf61a17d524a0aa3b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION E, seat `fable` fork C: each proposal says "To use it, copy it to
experimental_notes/data/b20_run_settings.json, the only file the start script reads."
Played in the made-up project of bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py
(its own `Project`: the REAL start script, a stand-in for the launcher, a repository of its own).
The real project is not started.

usage: python3 -B <this file> <project folder>
"""
import importlib.util
import json
import pathlib
import sys
import tempfile

PROJECT = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(PROJECT), str(PROJECT / "bench"), str(PROJECT / "bench" / "tests")]
spec = importlib.util.spec_from_file_location(
    "resumed", PROJECT / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py")
T = importlib.util.module_from_spec(spec)
sys.modules["resumed"] = T
spec.loader.exec_module(T)

worst = 0
for proposal in T.PROPOSALS:
    settings = json.loads(proposal.read_text())
    with tempfile.TemporaryDirectory(prefix="qe_copy_") as tmp:
        p = T.Project(pathlib.Path(tmp))
        p.write({"experimental_notes/data/b20_run_settings.json": json.dumps(settings)})   # copied, as the file says
        r = p.run(T.START, FAKE_REFUSAL="NOT ALLOWED")
        copied = (r.returncode, (r.stderr.strip().splitlines() or ["(nothing)"])[0][:110])
        p.commit()                                                                          # and committed
        r = p.run(T.START, FAKE_REFUSAL="NOT ALLOWED")
        committed = (r.returncode, (r.stderr.strip().splitlines() or ["(nothing)"])[-1][:110])
    print(f"{proposal.name}\n    copied only:          exit {copied[0]}: {copied[1]}\n"
          f"    copied and committed: exit {committed[0]}: {committed[1]}")
    worst += "dirty" in copied[1]
if worst:
    print(f"FALSIFIED: for {worst} of {len(T.PROPOSALS)} proposals, copying the file as its own sentence says "
          f"does not start the run: the start refuses until the copy is committed")
    raise SystemExit(1)
print("NOT FALSIFIED")
