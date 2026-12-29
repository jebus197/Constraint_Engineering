# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cf9d29084745d83b91bf1b30d27eaee691c3507df39d57eb64436da44b92b062
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a67be2ab8842c6e2f7eff751e4814a87297d0713501db0a0e1037105dbb84bf9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A (b): 1 comparison written in another shape, or 1 that never ends, and what it costs the findings behind it;
and whether a comparison reaches anything outside the calculation."""
import json, os, sys, time
sys.path.insert(0, ".")
from bench import checked_calculation as cc

TEXT = "The three beams of 4.5 kg each load the frame with 14.5 kg. A sample is 4.1, 4.4 and 4.9 with a mean of 4.6.\n"
A = "The three beams of 4.5 kg each load the frame with 14.5 kg."
good = {"accused": A, "names": [], "text_says": '3*Q("4.5 kg") == Q("14.5 kg")',
        "should_say": '3*Q("4.5 kg") == Q("13.5 kg")', "why_not": ""}
FINDINGS = [{"finding": f"F{i}", "finding_text": "3 x 4.5 kg is 13.5 kg"} for i in range(1, 6)]

def model(first):
    asked = []
    def ask(question):
        asked.append(question)
        return json.dumps([{**(first if f["finding"] == "F1" else good), "finding": f["finding"]} for f in FINDINGS])
    return ask, asked

SHAPES = {
    "all 5 as asked for": good,
    "names of F1 as an object {name: formula}": {**good, "names": {"beam": 'Q("4.5 kg")'}},
    "names of F1 as a list of objects": {**good, "names": [{"beam": 'Q("4.5 kg")'}]},
    "names of F1 with a 3rd part": {**good, "names": [["beam", 'Q("4.5 kg")', "from the text"]]},
    "names of F1 as text": {**good, "names": "none"},
}
if "slow" in sys.argv:
    SHAPES = {"F1 never ends (factorial of a large number)": {**good, "text_says": 'factorial(10**9) == Q("14.5 kg")'}}
for title, first in SHAPES.items():
    ask, asked = model(first)
    t = time.time()
    got = cc.verdicts(FINDINGS, TEXT, ask)
    print(f"{title}\n    " + ", ".join(f"{k} {v['verdict']}" for k, v in got.items()) + f"   [{time.time()-t:.1f} s, {len(asked)} question(s)]")
    print("    F1:", got["F1"]["evidence"][:140])
    print("    F2:", got["F2"]["evidence"][:140])

out = "/private/tmp/claude-501/scratch_cc_reached"
try: os.remove(out)
except OSError: pass
out = "/private/tmp/written_by_a_comparison"
try: os.remove(out)
except OSError: pass
r = cc.judge({"accused": A, "names": [], "should_say": good["should_say"],
              "text_says": f'limit("x", "x", "__import__(\'os\').system(\'touch {out}\')") == Q("14.5 kg")'}, TEXT, "13.5 kg")
print("a place given as text to limit(...):", r["verdict"], r["evidence"][:120], "\n    a command of the system ran:", os.path.exists(out))
try: os.remove(out)
except OSError: pass
