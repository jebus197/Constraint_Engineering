# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 69145ce32f3134247bbfc546d40d7e4a1958b2856545f61ed7a88a5f8752569b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question B: the REAL `conduct` of bench/tools/cy_actuator_2026-11-03.py, with a made-up
orchestrator and a made-up child, in orders the guard file does not play.

  python3 B_conduct_orders.py [actuator]   prints what happened in each order; with a path, that
                                           actuator is driven instead of the repository's
Each order ends with FALSIFIED when the fault it looks for is there, and with `held` otherwise.
"""
import importlib.util, json, pathlib, sys, tempfile, time, threading, os

# A copy kept as `.py.txt` beside these scripts has no loader of its own: give it the one of a source file.
import importlib.machinery as _machinery
_spec_of = importlib.util.spec_from_file_location
importlib.util.spec_from_file_location = lambda name, path, **kw: _spec_of(
    name, path, **{"loader": _machinery.SourceFileLoader(name, str(path)), **kw})

REPO = pathlib.Path(__file__).resolve().parents[3]
for p in (str(REPO), str(REPO / "bench"), str(REPO / "bench" / "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

A = load("_actuator_b", sys.argv[1] if len(sys.argv) > 1 else "bench/tools/cy_actuator_2026-11-03.py")
SIM = load("_orch_b", "bench/tools/orchestrator_sim.py")

PLAY = r'''
import json, os, pathlib, sys, time
here = pathlib.Path(sys.argv[1])
calls = here / "calls.jsonl"
n = len(calls.read_text().splitlines()) if calls.exists() else 0
with calls.open("a") as fh:
    fh.write(json.dumps(sys.argv[2:]) + "\n")
(here / "cy_pulse.json").write_text(json.dumps(
    {"pid": os.getpid(), "written_at": time.time(), "ended": True, "verdict": "CLEAN"}))
legs = json.loads((here / "legs.json").read_text())
for what, value in legs[min(n, len(legs) - 1)]:
    if what == "sleep":
        time.sleep(value)
    elif what == "exit":
        sys.exit(value)
'''

class Scripted:
    def __init__(self, answers):
        self.own, self.rows, self.add = SIM.own, SIM.rows, SIM.add
        self.answers, self.told, self.meant, self.legs = answers, [], [], 0
    def end_run(self, pid):
        # `ps` is refused inside this seat's own fence, so the real end_run cannot be played
        # here: the child of these orders starts nothing, and SIGTERM to it alone is the same.
        import signal
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    def started(self, pid):
        self.legs += 1
        assert self.legs < 8, "the run is started again and again"
        return "then"
    def ask(self, folder, settings, model, happened, meaning, keep_off):
        self.told.append(happened); self.meant.append(meaning)
        n = len(self.told)
        assert n < 12, "the orchestrator is asked again and again"
        return self.add(folder, "decisions", {
            "turn": n, "decision": self.answers[min(n, len(self.answers)) - 1], "why": "seen",
            "for_the_hil": "", "failure": "", "seconds": 0, "commands_it_ran": 0})

def play(legs, answers, during=None, **times):
    here = pathlib.Path(tempfile.mkdtemp(prefix="b_conduct_"))
    (here / "legs.json").write_text(json.dumps(legs)); (here / "play.py").write_text(PLAY)
    orch = Scripted(answers)
    if during:
        threading.Thread(target=during, args=(here, orch), daemon=True).start()
    began = time.monotonic()
    code = A.conduct([sys.executable, str(here / "play.py"), str(here)], here, here, orch, "fable",
                     **{"look_s": 0.1, "alerts_s": 0, "quiet_s": 60, "hil_s": 1.5, "settle_s": 0, **times})
    calls = [json.loads(x) for x in (here / "calls.jsonl").read_text().splitlines()]
    return code, calls, orch, round(time.monotonic() - began, 1), here

out = {}

# ORDER 1. The run fails. The HIL sees it and writes at once, while the loop still waits for the
# watch to settle (up to 180 s on the real route; 1 s here). The orchestrator reads the word in
# the turn about the end and says GO ON. Is the run carried on?
class Pulse:
    """settled_pulse waits while the pulse says the run has not ended: play that wait."""
def hil_writes_in_the_settle_wait(here, orch):
    while not (here / "calls.jsonl").exists():
        time.sleep(0.02)
    time.sleep(0.6)                      # the child has exited 1 by now; conduct is in settled_pulse
    SIM.add(here, "hil", {"kind": "say", "text": "I saw it fail. It was the allowance; carry on."})

legs = [[("sleep", 0.3), ("exit", 1)], [("exit", 0)]]
# the pulse must not read `ended`, or settled_pulse returns at once: the child writes ended=True, so
# replace PLAY's pulse for this order by one that never ends
PLAY_KEPT = PLAY
PLAY = PLAY.replace('"ended": True', '"ended": False')
code, calls, orch, took, here = play(legs, ("GO ON",), hil_writes_in_the_settle_wait, settle_s=1.2)
PLAY = PLAY_KEPT
print("ORDER 1  a word of the HIL between the failure and the turn about it")
print("   exit code", code, "| legs started", len(calls), "| turns", len(orch.told), "| took", took, "s")
for t, m in zip(orch.told, orch.meant):
    print("   told:", t.replace("\n", " / ")[:110], "|| meaning:", m[:60])
words = SIM.rows(here, "hil")
lost = len(words) == 1 and len(calls) == 1 and orch.told[-1].count("The HIL has written") == 1
print("   the HIL wrote", len(words), "word(s); the orchestrator said GO ON after reading it; carried on:", len(calls) > 1)
print("   ->", "FALSIFIED: the word was read, GO ON was said, and the run was left standing until the wait ran out" if lost else "held")
out["order1"] = lost

# ORDER 2. The orchestrator says HOLD in its 1st turn, before the run has written a checkpoint.
# The HIL answers, the orchestrator says GO ON. With what is the run started again?
def hil_answers_the_hold(here, orch):
    while len(orch.told) < 1 or not (here / "actuator_decisions.jsonl").exists():
        time.sleep(0.02)
    time.sleep(0.3)
    SIM.add(here, "hil", {"kind": "say", "text": "Understood. Go on."})
code, calls, orch, took, here = play([[("sleep", 20)], [("exit", 0)]], ("HOLD", "GO ON"), hil_answers_the_hold)
print("ORDER 2  HOLD before the first checkpoint")
print("   exit code", code, "| legs", calls, "| checkpoint.json there:", (here / "checkpoint.json").exists())
told_the_truth = "no checkpoint yet" in orch.meant[0]
print("   the 2nd leg is started with --resume and no checkpoint is there:", len(calls) > 1 and "--resume" in calls[1],
      "(the real run program refuses that with exit 2: run_simulated_experiment.py, `--resume, and there is no checkpoint.json`)")
print("   what its 1st turn was told the 2 words do:", orch.meant[0])
bad = not told_the_truth
print("   ->", "FALSIFIED: it said HOLD having been told that the run would stand at its last checkpoint, and there is none" if bad else "held: it was told what HOLD costs before a checkpoint exists")
out["order2"] = bad
print(json.dumps(out))
sys.exit(1 if any(out.values()) else 0)
