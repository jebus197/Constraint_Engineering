# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f42cf5f357f87ffa988f6add1187172486bfb6be72399ec95d475b8f3a563b9c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Runs the new test of the repaired actuator test file, without pytest, against the shipped and
the repaired orchestrator_sim. The fence is left out (it cannot start inside the seat's sandbox)."""
import importlib.util, json, os, pathlib, sys, tempfile
E = pathlib.Path(__file__).resolve().parent; REPO = E.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bench.panel_sandbox, bench.tools.sim_dispatch_shim, experiment_11_orchestrator  # noqa
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m
t = load("tests_under_test", E / "repaired/bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py")
for which, path in (("shipped", REPO / "bench/tools/orchestrator_sim.py"),
                    ("repaired", E / "repaired/bench/tools/orchestrator_sim.py")):
    sim = load(f"orch_{which}", path)
    sim.panel_sandbox.confine = lambda cmd, root, work, keep_off: (cmd, "none: left out")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f"fable_b2_{which}_"))
    run, original = tmp / "run", tmp / "original"; run.mkdir(); original.mkdir()
    (tmp / "claude").write_text(f"#!{sys.executable}\n{t.CLAUDE}"); (tmp / "claude").chmod(0o755)
    os.environ.update(PATH=f"{tmp}{os.pathsep}{os.environ['PATH']}", PLAYED_RECORD=str(tmp / "calls"),
                      PLAYED_TREES=json.dumps([str(original)]))
    def turn(*answers, happened="New: round_01.json.", **more):
        (tmp / "calls").unlink(missing_ok=True)
        os.environ["PLAYED_ANSWERS"] = json.dumps(answers)
        row = sim.ask(run, {"test_article": "a.py", "pattern": "cdsfl"}, "fable", happened,
                      "what the 2 words do", (original,), **{"waits": (0, 0), **more})
        return row, [json.loads(x) for x in (tmp / "calls").read_text().splitlines()]
    turn.run = run
    cls = t.TestATurnOfTheOrchestrator
    for name in ("test_it_looks_decides_and_remembers_by_its_record", "test_a_link_it_kept_does_not_cost_the_next_turn"):
        for p in (run / "orchestrator").glob("*") if (run / "orchestrator").exists() else []:
            pass
        import shutil; shutil.rmtree(run / "orchestrator", ignore_errors=True)
        try:
            fn = getattr(cls, name)
            (fn(cls(), sim, turn, tmp) if "link" in name else fn(cls(), sim, turn)); print(which, name, "PASSED")
        except AssertionError as exc:
            print(which, name, "FAILED:", str(exc)[:150])
