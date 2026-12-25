# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bb4df56d8394a9cbefde7629e7afb869c0cb1c9d94bfc516be10ceb62fa84f75
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Call tests of a guard file by hand, WITHOUT pytest: fixtures are built here.

    python3 guard_by_hand.py actuator [path of an actuator] [-k part of a test's name]

Runs every test of TestG6TheOrchestratorDecidesWithinItsBounds that needs only the fixtures
A, sim, play, tmp_path and monkeypatch, with every parametrisation.
"""
import inspect
import itertools
import pathlib
import sys
import tempfile
import traceback

import pytest

import harness

args = sys.argv[1:]
only = args[args.index("-k") + 1] if "-k" in args else ""
path = next((a for a in args[1:] if a not in ("-k", only, "--no-ps")), None)
A, sim, T = harness.load(path)
if "--no-ps" in args:
    # `ps` is refused inside this seat's sandbox, and `end_run` and `_living` are built on it. These
    # 2 stand in for them: they end and see the 1 program by its number, not what it started.
    import os, signal, time

    def _living(pids):
        for p in pids:
            try:
                os.kill(p, 0)
                return True
            except ProcessLookupError:
                pass
        return False

    def end_run(pid, wait_s=20):
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        until = time.monotonic() + wait_s
        while time.monotonic() < until and _living([pid]):
            time.sleep(0.02)
    sim.end_run, sim._living = end_run, _living
passed = failed = 0
cls = T.TestG6TheOrchestratorDecidesWithinItsBounds
for name, fn in inspect.getmembers(cls, inspect.isfunction):
    if not name.startswith("test_") or only not in name:
        continue
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    names = [[n.strip() for n in m.args[0].split(",")] for m in marks]
    for combo in itertools.product(*[m.args[1] for m in marks]) if marks else [()]:
        given = {}
        for ns, value in zip(names, combo):
            given.update(zip(ns, value if len(ns) > 1 else (value,)))
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp).resolve()
            mp = pytest.MonkeyPatch()
            me = cls()

            def play(legs, answers=("GO ON",), hil=None, **times):
                return harness.play(A, sim, T, tmp, legs, answers, hil, **times)[:4]
            have = {"A": A, "sim": sim, "play": play, "tmp_path": tmp, "monkeypatch": mp, **given}
            want = [p for p in inspect.signature(fn).parameters if p != "self"]
            if any(w not in have for w in want):
                print(f"left out {name}: needs {[w for w in want if w not in have]}")
                continue
            try:
                import contextlib, io
                with contextlib.redirect_stdout(io.StringIO()):
                    fn(me, **{w: have[w] for w in want})
                passed += 1
            except Exception:                                       # noqa: BLE001
                failed += 1
                print(f"FAILED {name} {given or ''}: {traceback.format_exc().strip().splitlines()[-1][:200]}")
            finally:
                mp.undo()
print(f"{passed} passed, {failed} failed")
raise SystemExit(1 if failed else 0)
