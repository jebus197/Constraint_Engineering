# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d152d927b995d7759736a320a369502a974cb138fccbbcaffc76e3089d0e4e86
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E, 2nd part: does every other calculation of the round get its verdict? The program that calculates is the real one;
in front of it stands a wrapper in which a check marked `!hang`, `!die`, `!noise` or `!grow` does that."""
import json, pathlib, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import checked_calculation as cc
TEXT = "The three beams of 4.5 kg each load the frame with 14.5 kg.\n"
good = {"accused": TEXT.strip(), "names": [], "text_says": '3*Q("4.5 kg") == Q("14.5 kg")', "should_say": '3*Q("4.5 kg") == Q("13.5 kg")',
        "why_not": "", "finding_text": "3 x 4.5 kg is 13.5 kg"}
wrapper = pathlib.Path(tempfile.mkdtemp()) / "w.py"
wrapper.write_text(f'''
import json, os, signal, sys, time
sys.path[:0] = [{str(ROOT)!r}, {str(ROOT / "bench")!r}]
from bench import checked_calculation as cc
real = cc.judge
def judge(check, text, finding):
    do = check.get("do", "")
    if do == "hang":                                  # a calculation in C hears no alarm
        signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGALRM]); time.sleep(3600)
    if do == "slow": time.sleep(3600)
    if do == "die": os._exit(9)
    if do == "noise": print("a library says something"); print('{{"half": ')
    if do == "raise": raise RuntimeError("a fault nobody met")
    return real(check, text, finding)
cc.judge = judge
sys.exit(cc._main())
''')
cc.__file__ = str(wrapper)
for title, plan in (("each fault once, 6 good ones between", ["", "hang", "", "die", "", "raise", "", "noise", "", ""]),
                    ("1 slow one that hears the alarm", ["", "slow", "", ""]),
                    ("3 that hang", ["", "hang", "hang", "", "hang", "", ""])):
    t = time.time(); got = cc.judge_all([dict(good, do=d) for d in plan], TEXT, seconds=6 if "slow" not in plan else 30)
    print(f"{title} [{time.time() - t:.0f} s]")
    for d, g in zip(plan, got): print(f"    {d or 'good':6} {g['verdict']:10} {g['evidence'][:80]}")
    assert len(got) == len(plan)
