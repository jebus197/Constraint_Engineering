# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5981a95a9caebc291864655eda94b98fb0684f01d15a12fd922baeba0bb55bbc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(a): forms of test that can only say yes, read by the real `cannot_say_no`.

Each form is run for real by the real `_read_verdict` too, on both of its paths, so the
claim "it can only say yes" is shown and not argued. Prints FALSIFIED for each form that
can only say yes and is NOT sent back.
"""
import os, sys, subprocess, tempfile, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from falsifier_verify import cannot_say_no, _read_verdict

FORMS = {
 "branch form inside main()": """
def main():
    x = DEFECT
    if x == 1:
        print("FALSIFIED: the defect shows")
    else:
        raise AssertionError("not as described")
main()
""",
 "branch form under __main__": """
x = DEFECT
if __name__ == "__main__":
    if x == 1:
        print("FALSIFIED: the defect shows")
    else:
        assert False, "not as described"
""",
 "top-level branch form (control, already caught)": """
x = DEFECT
if x == 1:
    print("FALSIFIED: the defect shows")
else:
    raise AssertionError("not as described")
""",
}
for name, code in FORMS.items():
    verdicts = []
    for defect in (1, 0):
        src = code.replace("DEFECT", str(defect))
        r = subprocess.run([sys.executable, "-c", src], capture_output=True, text=True, timeout=30)
        verdicts.append(_read_verdict(r.stdout, r.stderr, r.returncode, src, ""))
    sent_back = cannot_say_no(code.replace("DEFECT", "1"))
    print(f"{name}: verdict with defect={verdicts[0]}, without={verdicts[1]}; "
          f"sent back: {bool(sent_back)}")
    if verdicts == ["CONFIRMED", "CONFIRMED"] and not sent_back:
        print(f"FALSIFIED: '{name}' can only say yes and still counts as proof")
