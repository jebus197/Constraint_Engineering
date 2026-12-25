# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 607458fdf2fa2b93656f34f6a75827cd1f0b0db2ebbdd4b2fba4d95cd06d9b97
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(c): a read-only folder that the orchestrator leaves in `keep` (`cp -R` of a read-only tree,
as the staged copies under review are) -- does it cost it its memory? Real `_turn` of
bench/tools/orchestrator_sim.py (shipped or repaired, argv[1]), a made-up Claude program, 3 turns.
FALSIFIED when what it kept in turn 2 is gone in turn 3."""
import json, os, pathlib, stat, sys, tempfile, types
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bench, bench.tools  # noqa: F401
rel = "bench/tools/orchestrator_sim.py"
src = HERE / "repaired" / rel if sys.argv[1:] == ["repaired"] else REPO / rel
sim = types.ModuleType("bench.tools.orchestrator_sim"); sim.__file__ = str(REPO / rel)
sys.modules[sim.__name__] = sim
exec(compile(src.read_text(), str(REPO / rel), "exec"), sim.__dict__)
print("orchestrator_sim from", src.relative_to(REPO))
CLAUDE = r'''
import json, os, pathlib, stat, sys
record = pathlib.Path(os.environ["PLAYED_RECORD"])
n = len(record.read_text().splitlines()) if record.exists() else 0
kept = sorted(p.name for p in pathlib.Path("keep").iterdir())
pathlib.Path("keep", f"from_call_{n}").write_text("x")
if n == 0:                                   # a copy of a read-only tree, as `cp -R` makes it
    d = pathlib.Path("keep", "copy_of_the_staged_target"); d.mkdir()
    (d / "_memory.py").write_text("x = 1\n")
    d.chmod(0o555)
with record.open("a") as fh:
    print(json.dumps({"kept": kept}), file=fh)
print(json.dumps({"type": "result", "result": "seen\n\nDECISION: GO ON\nWHY: w\nNOTE TO SELF: NONE\nFOR THE HIL: NONE"}))
'''
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    run, staged = tmp / "run", tmp / "staged"
    run.mkdir(); staged.mkdir()
    sim.R._staged_root = lambda: str(staged)
    # The fence is left out: sandbox-exec cannot be applied inside this seat's own sandbox, and
    # the copy-back under test runs in the supervising program, not behind the fence.
    sim.panel_sandbox.confine = lambda cmd, *a, **k: (cmd, "none: left out by this probe")
    (tmp / "claude").write_text(f"#!{sys.executable}\n{CLAUDE}"); (tmp / "claude").chmod(0o755)
    os.environ["PATH"] = f"{tmp}{os.pathsep}{os.environ['PATH']}"
    os.environ["PLAYED_RECORD"] = str(tmp / "calls")
    out = []
    for n in range(3):
        row = sim.ask(run, {"test_article": "a.py", "pattern": "cdsfl"}, "fable", "x", "y", (), waits=(0,))
        out.append((row["decision"], row["failure"][:300], row.get("write_protection", "")[:120]))
    print("turns:", out)
    calls = [json.loads(x) for x in (tmp / "calls").read_text().splitlines()]
    print("turns:", out)
    print("what each turn found in keep:", [c["kept"] for c in calls])
    leaked = sorted(str(p) for p in pathlib.Path(tempfile.gettempdir()).glob("cdsfl_orchestrator_*"))
    lost = "from_call_1" not in calls[2]["kept"]
    print("kept of turn 2 lost in turn 3:", lost, "| work folders left behind:", len(leaked))
    for p in list(run.rglob("*")) + [pathlib.Path(x) for x in leaked]:
        try: p.chmod(0o755)
        except OSError: pass
    for x in leaked:
        import shutil; shutil.rmtree(x, ignore_errors=True)
    print("FALSIFIED: a read-only folder in keep costs the orchestrator its memory" if lost else "held")
