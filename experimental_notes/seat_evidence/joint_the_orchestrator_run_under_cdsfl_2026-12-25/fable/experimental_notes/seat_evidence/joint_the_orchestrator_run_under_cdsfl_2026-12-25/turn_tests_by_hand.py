# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ba2092528d687d9e5e79bd16bd622eaaab0eb1bf57b4936727bead61882cad99
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The tests of TestATurnOfTheOrchestrator, called by hand WITHOUT pytest, with the real `ask` and
the made-up Claude program of the guard file. THE FENCE IS LEFT OUT (sandbox-exec cannot be applied
inside this seat's sandbox), so the tests about write protection are not run here.

    python3 turn_tests_by_hand.py [path of an orchestrator_sim to test] [-k part of a name]
"""
import contextlib, inspect, io, pathlib, sys, tempfile, traceback
import pytest
import harness

args = sys.argv[1:]
only = args[args.index("-k") + 1] if "-k" in args else ""
path = next((a for a in args if a not in ("-k", only)), None)
A, sim, T = harness.load(sim_path=path)
sim.panel_sandbox.confine = lambda cmd, *a, **k: (list(cmd), "none: left out in the seat's sandbox")
cls = T.TestATurnOfTheOrchestrator
fixture = cls.__dict__["turn"]
make = getattr(fixture, "_get_wrapped_function", lambda: getattr(fixture, "__wrapped__", fixture))()
passed = failed = 0
for name, fn in inspect.getmembers(cls, inspect.isfunction):
    if not name.startswith("test_") or only not in name or "write" in name and "tree" in name:
        continue
    want = [p for p in inspect.signature(fn).parameters if p != "self"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp).resolve()
        mp, me = pytest.MonkeyPatch(), cls()
        have = {"sim": sim, "tmp_path": tmp, "monkeypatch": mp}
        have["turn"] = make(me, sim, tmp, mp)
        if any(w not in have for w in want):
            print(f"left out {name}: needs {[w for w in want if w not in have]}")
            mp.undo()
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn(me, **{w: have[w] for w in want})
            passed += 1
            print(f"passed {name}")
        except Exception:                                       # noqa: BLE001
            failed += 1
            print(f"FAILED {name}: {traceback.format_exc().strip().splitlines()[-1][:220]}")
        finally:
            mp.undo()
            import os
            for d, subs, _ in os.walk(tmp):
                for s in subs:
                    if not os.path.islink(os.path.join(d, s)):
                        os.chmod(os.path.join(d, s), 0o700)
print(f"{passed} passed, {failed} failed")
