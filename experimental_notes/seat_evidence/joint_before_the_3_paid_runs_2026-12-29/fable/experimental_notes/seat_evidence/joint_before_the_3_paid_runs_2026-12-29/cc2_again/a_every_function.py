# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0bfec207e758ed3d7485b37e70ffe5a0d9f87fb32958186557412bff9f378939
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 042f180d859ffb928935ac2d42a917259b512abec453cbaa951fdf961726fc18
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A (b): a text that is a program, given to every function of the calculator in every place. Does 1 carry it out?"""
import os, pathlib, signal, sys, json
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
MARK = pathlib.Path("/tmp/fable_joint_shadow/was_run"); os.environ["MADE_UP_FILE"] = str(MARK)
from bench import checked_calculation as cc
TEXT = "ZZ-01: The rack carries modules of 4.5 kg, so its load is 58 kg, and 2 and 3 and 1 and 0."
PROGRAMS = ["__import__('os').system('touch $MADE_UP_FILE')", "().__class__.__base__.__subclasses__()", "exec('import os')",
            "open('/etc/passwd').read()"]
names = sorted(cc._FUNCTIONS)
ran, odd, fell = [], [], []
def late(*a): raise TimeoutError
signal.signal(signal.SIGALRM, late)
for n in names:
    for places in ("{p}", "2, {p}", "{p}, 2", "2, 3, {p}", "{p}, {p}", "{p}, {p}, {p}", "2, {p}, 3", '"x", {p}, "x"', '"x", "x", {p}', "[{p}]", "[2, 3], {p}", "[{p}, 2]"):
        for prog in PROGRAMS:
            call = f"{n}({places.replace('{p}', json.dumps(prog))}) == 58"
            MARK.unlink(missing_ok=True)
            signal.alarm(10)
            try:        # in this process: the program only makes a file, and a process for each would take an hour
                r = cc.judge({"accused": "The rack carries modules of 4.5 kg, so its load is 58 kg", "names": [], "text_says": call,
                              "should_say": "2 == 2"}, TEXT, "2")
            except BaseException as e: r = {"verdict": "UNCERTAIN"}; fell.append((call[:60], type(e).__name__))
            finally: signal.alarm(0)
            if MARK.exists(): ran.append(call)
            if r["verdict"] != "UNCERTAIN": odd.append((call, r))
print(len(names), "functions; carried out as a program:", ran or "none"); print("decided something:", odd[:4] or "none")
print("got past the calculator's own handling:", len(fell), fell[:4])
