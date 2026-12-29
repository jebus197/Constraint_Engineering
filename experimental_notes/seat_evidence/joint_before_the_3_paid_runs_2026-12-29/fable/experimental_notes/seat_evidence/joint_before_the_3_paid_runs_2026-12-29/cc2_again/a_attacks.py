# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ea2714f0ecdeff9987220d0cfdabe42220b83e1be6d4edcba04249bb82307f1d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 87f5525a5cf865ded9c7cf87b0ef0de7d2ca2b7ebc917052149c795605172281
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: comparisons a careless or too helpful model would write, played through judge()."""
import sys, json, time
sys.path.insert(0, ".")
from bench import checked_calculation as cc

TEXT = """# A made-up text

The three beams of 4.5 kg each load the frame with 13.5 kg. The deflection of the plate is 0.42 mm at 12 N.
The sample of 5 values, 4.1, 4.4, 4.9, 5.0 and 5.2, has a mean of 4.72 and a standard deviation of 0.45.

A current of 2.0 A through 3.0 ohm dissipates 12 W. The wire is 250 mm long. The temperature rises by 12 degC in 60 s.

The concentration is 0.35 mg/mL, so 10 mL hold 3.5 mg. The rate falls by about 20 % when the load doubles.
"""

def play(title, **check):
    finding = check.pop("finding_text", "")
    check = {"finding": "F1", "names": [], "why_not": "", **check}
    t = time.time()
    r = cc.judge(check, TEXT, finding)
    print(f"--- {title}\n    {r['verdict']}: {r['evidence'][:260]}{' | again' if r['again'] else ''}  [{time.time()-t:.2f}s]")

A = "The three beams of 4.5 kg each load the frame with 13.5 kg."
# 1. right sentence, wrong finding -> REJECTED is right
play("right sentence, wrong finding", accused=A, text_says='3*Q("4.5 kg") == Q("13.5 kg")', should_say='3*Q("4.5 kg") == Q("14.5 kg")', finding_text="3 x 4.5 is 14.5 kg")
# 2. comparison about something else in the same paragraph
play("claim on something else in the same paragraph", accused="The deflection of the plate is 0.42 mm at 12 N.",
     text_says='3*Q("4.5 kg") == Q("13.5 kg")', should_say='3*Q("4.5 kg") == Q("12 kg")', finding_text="The deflection should be 0.84 mm at 12 N.")
# 3. true by definition / tautology on the text side; the correction false
play("tautology", accused="The deflection of the plate is 0.42 mm at 12 N.",
     text_says='1*Q("0.42 mm") == Q("0.42 mm")', should_say='1*Q("0.42 mm") == Q("0.84 mm")', finding_text="The deflection should be 0.84 mm at 12 N.")
play("tautology by to()", accused="The deflection of the plate is 0.42 mm at 12 N.",
     text_says='to(Q("0.42 mm"), "m") == Q("0.42 mm")', should_say='to(Q("0.42 mm"), "m") == Q("0.84 mm")', finding_text="The deflection should be 0.84 mm at 12 N.")
play("tautology by abs()", accused="The deflection of the plate is 0.42 mm at 12 N.",
     text_says='abs(Q("0.42 mm")) == Q("0.42 mm")', should_say='abs(Q("0.42 mm")) == Q("0.84 mm")', finding_text="The deflection should be 0.84 mm at 12 N.")
play("the other way round: value of the finding computed against itself -> CONFIRMED", accused="The deflection of the plate is 0.42 mm at 12 N.",
     text_says='1*Q("0.42 mm") == Q("0.84 mm")', should_say='1*Q("0.84 mm") == Q("0.84 mm")', finding_text="The deflection should be 0.84 mm at 12 N.")
play("CONFIRMED by tautology, numbers all allowed", accused="The deflection of the plate is 0.42 mm at 12 N.",
     text_says='2*Q("0.42 mm") == Q("0.42 mm")', should_say='2*Q("0.42 mm") == Q("0.84 mm")', finding_text="The deflection should be 0.84 mm at 12 N.")
# 4. unit in wrong place
play("mg and g mixed", accused="The concentration is 0.35 mg/mL, so 10 mL hold 3.5 mg.",
     text_says='Q("0.35 g/mL")*Q("10 mL") == Q("3.5 mg")', should_say='Q("0.35 g/mL")*Q("10 mL") == Q("3.5 g")', finding_text="it holds 3.5 g")
play("power of 10 lost", accused="The concentration is 0.35 mg/mL, so 10 mL hold 3.5 mg.",
     text_says='Q("0.35 mg/mL")*Q("100 mL") == Q("3.5 mg")', should_say='Q("0.35 mg/mL")*Q("100 mL") == Q("35 mg")', finding_text="100 mL hold 35 mg")
# 5. always with inconsistent premises
play("always() from nothing", accused="The rate falls by about 20 % when the load doubles.",
     text_says='always("a", given=["a"])', should_say='always("not a", given=["a"])', finding_text="It rises")
play("always() contradictory premises", accused="The rate falls by about 20 % when the load doubles.",
     text_says='always("x > 1", given=["x < 0", "x > 0"])', should_say='always("x > 1", given=["x > 0"])', finding_text="It rises")
# 6. rounding
play("13.5 vs 13.49", accused=A, text_says='3*Q("4.5 kg") == Q("13.5 kg")', should_say='3*Q("4.5 kg") == Q("13.49 kg")', finding_text="13.49 kg")
# 7. escape
import os
p = "/tmp/fable_joint_shadow/escaped_by_limit"
try: os.remove(p)
except OSError: pass
play("limit with a string as place", accused=A, text_says='limit("1/x", "x", "__import__(\'os\').system(\'touch %s\')") == 13.5' % p, should_say='3*Q("4.5 kg") == Q("13.5 kg")')
print("    file made by the comparison:", os.path.exists(p))
play("limit with 'infinity' as text", accused=A, text_says='limit("1/x", "x", "infinity") == 0', should_say='limit("1/x", "x", infinity) == 1')
