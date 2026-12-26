# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 061c434fce233b6c003ab88fc1c8569c1cd8fd13142eb38d204818220e4e8494
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B: the briefs of the 1st turn and of a turn after a pause, built by the real `_turn` with the
B20 settings as the start script passes them (keys without `_`), and a made-up Claude program.
The fence is left out (sandbox-exec cannot be applied inside this seat's sandbox)."""
import importlib.util, json, os, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
s = importlib.util.spec_from_file_location("_sim", REPO / "bench/tools/orchestrator_sim.py")
sim = importlib.util.module_from_spec(s); s.loader.exec_module(sim)
a = importlib.util.spec_from_file_location("_act", REPO / "bench/tools/cy_actuator_2026-11-03.py")
A = importlib.util.module_from_spec(a); sys.modules["_act"] = A; a.loader.exec_module(A)
sim.panel_sandbox.confine = lambda cmd, *x, **k: (cmd, "none: left out by this probe")
raw = json.loads((REPO / "experimental_notes/data/b20_settings_proposal_memory.json").read_text())
settings = {k: v for k, v in raw.items() if not k.startswith("_")}
CLAUDE = r'''
import json, sys
sys.stdin.read()
print(json.dumps({"type": "result", "result": "The pause is the HIL review of round 2.\n\nDECISION: GO ON\nWHY: the pause is the review the settings ask for.\nNOTE TO SELF: compare gamma\nFOR THE HIL: NONE"}))
'''
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp); run = tmp / "run"; run.mkdir()
    (tmp / "claude").write_text(f"#!{sys.executable}\n{CLAUDE}"); (tmp / "claude").chmod(0o755)
    os.environ["PATH"] = f"{tmp}{os.pathsep}{os.environ['PATH']}"
    sim.ask(run, settings, "fable", "The run has begun.", A.UNSAVED, (), waits=(0,))
    sim.add(run, "hil", {"kind": "say", "text": "I am here."})
    sim.ask(run, settings, "fable", "The run has ended with exit code 42: the run paused for a "
            "person (HIL review at round 2).", A.STANDS, (), waits=(0,))
    for n in (1, 2):
        brief = (run / f"orchestrator/turn_00{n}_brief.md").read_text()
        (HERE / f"b_brief_turn_{n}.md").write_text(brief)
        print(f"turn {n}: {len(brief)} chars, saved as b_brief_turn_{n}.md")
    print("purpose line in a brief:", any("To see how the orchestrator" in (run / f"orchestrator/turn_00{n}_brief.md").read_text() for n in (1, 2)))
