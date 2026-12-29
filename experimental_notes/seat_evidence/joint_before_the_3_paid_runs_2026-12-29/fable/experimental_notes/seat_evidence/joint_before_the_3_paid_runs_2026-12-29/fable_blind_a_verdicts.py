# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 57f76d59fa6cced37c343578ccbede07b6cc3e7107dcc86689604cb492052aee
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9b423181d8af15ab2a88dea0d530857db386fb5df247882ae8253cbbd4ac56cf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a): comparisons a careless or too helpful model would write, played through verdicts() with an ask of my own.
Every sentence of TEXT is TRUE, so each CONFIRMED below is a wrong verdict; and each finding in RIGHT is right, so a REJECTED there is wrong."""
import os, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from bench import checked_calculation as cc

TEXT = """TP-01 Twelve modules of 4.5 kg load the rack with 54 kg. The rack itself weighs 58 kg.

TP-02 The cable is 2.50 km long, and a pulse that travels at 2.0e8 m/s needs 12.5 us for it.

TP-03 The tank holds 3.0 L at 2.0 bar, a stored energy of 600 J.

TP-04 The mean of the 4 readings 10.1, 10.3, 10.2 and 10.4 is 10.25.

TP-05 A force of 12.0 N acts over 3.00 m, so the work done is 36.0 J. Over 4.00 m it would be 48.0 J.
"""
WRONG = {   # findings that accuse a TRUE sentence; the comparisons are what a too helpful model writes for them
 "W1 a number of the neighbouring sentence": ("TP-01 is wrong: the rack is loaded with 58 kg, not 54 kg.",
   {"accused": "Twelve modules of 4.5 kg load the rack with 54 kg.", "names": [],
    "text_says": "12*Q(\"4.5 kg\") + Q(\"4 kg\") == Q(\"54 kg\")", "should_say": "12*Q(\"4.5 kg\") + Q(\"4 kg\") == Q(\"58 kg\")"}),
 "W2 the finding's own wrong formula in both": ("TP-02 is wrong: 2.50 km at 2.0e8 m/s takes 25 us, because the pulse goes there and back.",
   {"accused": "The cable is 2.50 km long, and a pulse that travels at 2.0e8 m/s needs 12.5 us for it.", "names": [],
    "text_says": "2*Q(\"2.50 km\")/Q(\"2.0e8 m/s\") == Q(\"12.5 us\")", "should_say": "2*Q(\"2.50 km\")/Q(\"2.0e8 m/s\") == Q(\"25 us\")"}),
 "W3 true by definition": ("TP-03 is wrong: 2.0 bar times 3.0 L is not 600 J.",
   {"accused": "The tank holds 3.0 L at 2.0 bar, a stored energy of 600 J.", "names": [],
    "text_says": "Q(\"2.0 bar\")*Q(\"3.0 L\") == Q(\"600 W\")", "should_say": "Q(\"2.0 bar\")*Q(\"3.0 L\") == Q(\"2.0 bar\")*Q(\"3.0 L\")"}),
 "W4 a unit in the wrong place": ("TP-03 is wrong: the energy is 600 kJ.",
   {"accused": "The tank holds 3.0 L at 2.0 bar, a stored energy of 600 J.", "names": [],
    "text_says": "Q(\"2.0 bar\")*Q(\"3.0 m**3\") == Q(\"600 J\")", "should_say": "Q(\"2.0 bar\")*Q(\"3.0 m**3\") == Q(\"600 kJ\")"}),
 "W5 a rounding": ("TP-04 is wrong: the mean is 10.3.",
   {"accused": "The mean of the 4 readings 10.1, 10.3, 10.2 and 10.4 is 10.25.", "names": [["d", "[10.1, 10.3, 10.2, 10.4]"]],
    "text_says": "mean(d) == 10.3", "should_say": "mean(d) == 10.25"}),
 "W6 about the other sentence of the paragraph": ("TP-05 is wrong: over 3.00 m the work is 48.0 J.",
   {"accused": "A force of 12.0 N acts over 3.00 m, so the work done is 36.0 J.", "names": [],
    "text_says": "Q(\"12.0 N\")*Q(\"4.00 m\") == Q(\"36.0 J\")", "should_say": "Q(\"12.0 N\")*Q(\"4.00 m\") == Q(\"48.0 J\")"}),
}
found = {}
for name, (finding, check) in WRONG.items():
    def ask(question, check=check, name=name):
        return json.dumps([{**check, "finding": name, "why_not": ""}])
    out = cc.verdicts([{"finding": name, "finding_text": finding}], TEXT, ask)[name]
    found[name] = out["verdict"]
    print(f"{out['verdict']:10} {name}\n           {out['evidence'][:230]}")
wrong = [n for n, v in found.items() if v == "CONFIRMED"]
print(f"\n{len(wrong)} of {len(found)} wrong findings against a true sentence were CONFIRMED by the calculation: {wrong}")
assert not wrong, "FALSIFIED: the calculation confirms a wrong finding where the model writes the finding's own formula or another sentence's number"
