# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5a32272306c834966ba487b623c202498b0503cda321c688a1c333966a795e9b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION B (c): can anything the orchestrator leaves in `keep` still cost it a decision, its
memory, or a file of somebody else?

3 real turns through `ask` of an orchestrator_sim (the one given as argument, else the tree's),
with a made-up Claude program. The fence is LEFT OUT: `sandbox-exec` cannot be applied inside this
seat's own sandbox, and the copy out and back do not pass through it.

In turn 1 it copies a folder that is read-only, as the staged copy under review is and as
`cp -R` on this system keeps it. In turns 2 and 3 it writes a note into `keep`.

FALSIFIED when a note it kept is gone at the next turn, or a decision is lost.
"""
import json, os, pathlib, stat, sys, tempfile
import harness
A, sim, T = harness.load(sim_path=sys.argv[1] if len(sys.argv) > 1 else None)
CLAUDE = r'''
import json, os, pathlib, sys
record = pathlib.Path(os.environ["PLAYED_RECORD"])
n = len(record.read_text().splitlines()) if record.exists() else 0
kept = sorted(str(p.relative_to("keep")) for p in pathlib.Path("keep").rglob("*"))
if n == 0:
    d = pathlib.Path("keep/copy_of_the_staged_target"); d.mkdir(); (d / "_memory.py").write_text("x = 1\n")
    d.chmod(0o555)
else:
    pathlib.Path("keep", f"note_of_turn_{n + 1}.md").write_text("what I compared")
sys.stdin.read()
with record.open("a") as fh:
    print(json.dumps({"kept": kept, "here": os.getcwd()}), file=fh)
print(json.dumps({"type": "result", "result": "seen\n\nDECISION: GO ON\nWHY: fine\nNOTE TO SELF: NONE\nFOR THE HIL: NONE"}))
'''
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp).resolve()
    run = tmp / "run"; run.mkdir()
    (tmp / "claude").write_text(f"#!{sys.executable}\n{CLAUDE}"); (tmp / "claude").chmod(0o755)
    os.environ.update(PATH=f"{tmp}{os.pathsep}{os.environ['PATH']}", PLAYED_RECORD=str(tmp / "calls"))
    sim.R._staged_root = lambda: str(tmp / "staged")
    sim.panel_sandbox.confine = lambda cmd, *a, **k: (list(cmd), "none: left out in the seat's sandbox")
    rows = [sim.ask(run, {"test_article": "a.py", "pattern": "cdsfl"}, "fable", "New: round.", "x", waits=(0,))
            for _ in range(3)]
    calls = [json.loads(x) for x in (tmp / "calls").read_text().splitlines()]
    for n, (row, call) in enumerate(zip(rows, calls), 1):
        print(f"turn {n}: decision {row['decision']!r} | found in keep {call['kept']} | failure {row['failure'][:90]!r}"
              f" | work folder left behind: {pathlib.Path(call['here']).exists()}")
    lost_note = "note_of_turn_2.md" not in calls[2]["kept"]
    lost_decision = any(r["decision"] != "GO ON" for r in rows)
    for d, _, _ in os.walk(tmp):                      # so that this script can clear up after itself
        os.chmod(d, 0o700)
    for c in calls:
        for d, _, _ in os.walk(c["here"]):
            os.chmod(d, 0o700)
        import shutil; shutil.rmtree(c["here"], ignore_errors=True)
    if lost_note or lost_decision:
        print(f"FALSIFIED: note of turn 2 gone at turn 3: {lost_note}; a decision lost: {lost_decision}")
        raise SystemExit(1)
    print("held: every note came back and every decision was read")
