# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 977ad0515676c2177e2bf2486090b807ee5ffb0a453f45c45920b7bab032f062
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION B: the brief of the orchestrator's 1st turn and of a turn after a pause, built by the
REAL `ask`/`_turn` of bench/tools/orchestrator_sim.py with the settings of
experimental_notes/data/b20_settings_proposal_memory.json (every key that does not begin with `_`,
as the start script passes them) and a made-up Claude program that is never reached (timeout 0).
Writes the 2 briefs and the system prompt beside this script and prints what was searched for.
"""
import json, os, pathlib, re, sys, tempfile
import harness
A, sim, T = harness.load()
REPO = harness.REPO
OUT = pathlib.Path(__file__).resolve().parent
settings = {k: v for k, v in json.loads((REPO / "experimental_notes/data/b20_settings_proposal_memory.json")
                                        .read_text(encoding="utf-8")).items() if not k.startswith("_")}
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp).resolve()
    run = tmp / "repo/bench/logs/b20_memory"; run.mkdir(parents=True)
    (tmp / "claude").write_text(f"#!{sys.executable}\nimport sys; sys.exit(0)\n"); (tmp / "claude").chmod(0o755)
    os.environ["PATH"] = f"{tmp}{os.pathsep}{os.environ['PATH']}"
    sim.R._staged_root = lambda: str(tmp / "staged")
    r1 = sim.ask(run, settings, "fable", "The run has begun.", A.UNSAVED, timeout=0, waits=(0,))
    sim.add(run, "hil", {"kind": "say", "text": "I am here. Ask when you need me."})
    r2 = sim.ask(run, settings, "fable",
                 "The run has ended with exit code 42: the run paused itself for a person and can be resumed.\n"
                 "New: round_00.json.\nThe HIL has written to you: see the record.", A.STANDS, timeout=0, waits=(0,))
    home = run / "orchestrator"
    for n in (1, 2):
        text = (home / f"turn_{n:03d}_brief.md").read_text(encoding="utf-8").replace(str(tmp), "<TMP>")
        (OUT / f"B_brief_turn_{n}.md").write_text(text, encoding="utf-8")
    system = (home / "system_prompt.md").read_text(encoding="utf-8")
    (OUT / "B_system_prompt.md").write_text(system, encoding="utf-8")
    brief = (OUT / "B_brief_turn_1.md").read_text(encoding="utf-8")
    print("failure of the made-up turn (expected, timeout 0):", r1["failure"][:80])
    print("brief 1:", len(brief), "characters; system prompt:", len(system), "characters")
    for word in ("unsupervised", "mostly", "little help", "hope", "purpose_of_the_experiment", "what it settles",
                 "overlooks", "as far as you can without", "false alarm", "_what_is_recorded", "_status",
                 "Ask only what you cannot settle", "hil_interaction", "began_with", "max_resumes", "at most 3 times"):
        print(f"   {word!r:40s} brief: {brief.count(word)}   system prompt: {system.count(word)}")
    began = {"settings": settings, "model": "fable"}
    print("began_with.json would hold purpose_of_the_experiment:",
          "purpose_of_the_experiment" in json.dumps(began))
