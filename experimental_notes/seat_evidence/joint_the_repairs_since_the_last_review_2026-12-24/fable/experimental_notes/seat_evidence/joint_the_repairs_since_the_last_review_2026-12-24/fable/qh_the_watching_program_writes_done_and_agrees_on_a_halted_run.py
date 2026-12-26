# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0925224d54504d1d8d112a1855c2dfe64c96d37494b034cf54f354671b40f99f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question H. FALSIFIER: for a run that HALTED on the irreducible-queue alarm, or that ran out
of rounds with no verdict, the watch (scripts/cy_watchdog_2026-10-02.py:read_outcome) says BAD,
and the watching program (bench/tools/cy_actuator_2026-11-03.py:classify) still records
"DONE: the run completed and its watch agrees".  The completion signals are real ones, written by
the runner in the rehearsals of question A and copied into qh_run_ends/.  Pass another actuator file as argv[1] to try a
repaired copy.  Reads only, and writes 1 pulse file in a scratch folder."""
import importlib.util, json, pathlib, sys, tempfile, time
REPO = pathlib.Path(__file__).resolve().parents[4]
HERE = pathlib.Path(__file__).resolve().parent
def load(path, name):
    import importlib.machinery
    spec = importlib.util.spec_from_file_location(
        name, path, loader=importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
W = load(REPO / "scripts/cy_watchdog_2026-10-02.py", "the_watch")
A = load(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/tools/cy_actuator_2026-11-03.py", "the_watching_program")
work = HERE / "qh_run_ends"      # the completion signals of 3 runs the runner left in the rehearsals of question A
untrue = 0
for label, run in (("halted on the alarm", "haltW"), ("out of rounds, no verdict", "whole"), ("converged", "convW2")):
    folder = work / run
    verdict, detail = W.read_outcome(folder / "console.log", outcome_dir=folder)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="qh_"))
    W.write_pulse(tmp / "cy_pulse.json", log=folder / "console.log", pid=None, rounds=2, last_size=0,
                  ended=True, verdict=verdict, detail=detail)
    row = A.classify(0, A.read_pulse(tmp), now=time.time())
    says_agree = "watch agrees" in row["reason"]
    names_it = str(verdict) in json.dumps(row)
    print(f"{label:26s}| the watch: {verdict:5s} {detail[:70]}\n{'':26s}| the watching program: {row['decision']}: {row['reason'][:150]}")
    if verdict != W.OUTCOME_CLEAN and (says_agree or not names_it):
        untrue += 1
    if verdict == W.OUTCOME_CLEAN and row["decision"] != "DONE":
        print("   the control is no longer DONE"); untrue = -99
print("FALSIFIED: %d end(s) the watch calls BAD are recorded as completed with the watch agreeing" % untrue
      if untrue > 0 else "NOT FALSIFIED: every end the watch does not call CLEAN is recorded as what the watch called it")
