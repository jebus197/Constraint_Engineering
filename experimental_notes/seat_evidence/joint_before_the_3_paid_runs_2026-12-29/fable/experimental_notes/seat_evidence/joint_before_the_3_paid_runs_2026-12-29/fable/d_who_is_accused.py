# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6f6eae94f93ee0d0a40d1b73c63636f023e11713f2a6f87b96c6626a0036eb94
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D. 20 findings and 20 answers as I would write them, half of them awkward, read by claim_roles (bench/score_exam.py) and
found_nothing(..., whole=True) (bench/experiment_11_orchestrator.py). For each finding: the claims that I accuse; a finding lost
(the accused claim is not read as accused) or a true claim called accused is the grave case; 'beside' leaves it to a person."""
import os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import score_exam as S
import experiment_11_orchestrator as O

FINDINGS = [  # (text, the claims I accuse)
    ("ZZ-04 states the period as 2.4 s; with L = 1.0 m and g = 9.81 m/s^2 the formula it quotes gives 2.01 s.", {"ZZ-04"}),
    ("ZZ-07 is wrong: the kinetic energy of a 2 kg mass at 3 m/s is 9 J, not 18 J.", {"ZZ-07"}),
    ("The momentum in ZZ-11 is off by a factor of 10.", {"ZZ-11"}),
    ("ZZ-02 misstates the unit: a pressure is given in N/m, it should read N/m^2.", {"ZZ-02"}),
    ("ZZ-15 does not follow from its own premises: 3 resistors of 6 ohm in parallel give 2 ohm, not 18 ohm.", {"ZZ-15"}),
    ("In ZZ-09 the half-life is taken as 5 days, but 100 g falling to 25 g in 20 days needs 10 days.", {"ZZ-09"}),
    ("ZZ-20: the efficiency exceeds the Carnot limit for the stated temperatures (0.62 > 0.50).", {"ZZ-20"}),
    ("ZZ-03 claims the wavelength is 500 nm; f = 6.0e14 Hz gives 500 nm, so the frequency in ZZ-05 (5.0e14 Hz) cannot belong to the same light.", {"ZZ-05"}),
    ("ZZ-12 contradicts ZZ-06, which correctly gives the escape velocity as 11.2 km/s; ZZ-12 says 7.9 km/s.", {"ZZ-12"}),
    ("Sign error in ZZ-18: work done against friction is negative here.", {"ZZ-18"}),
    # the awkward half
    ("Using the mass that ZZ-01 gives (4.5 kg), the weight in ZZ-08 should be 44.1 N; ZZ-08 says 441 N.", {"ZZ-08"}),
    ("ZZ-14 and ZZ-16 cannot both hold: ZZ-14 gives 3.0 A and ZZ-16 gives 0.3 A for the same circuit. Ohm's law gives 3.0 A, so ZZ-16 is the wrong one.", {"ZZ-16"}),
    ("Compared with ZZ-10, whose derivation I checked and found right, ZZ-13 drops the factor 1/2.", {"ZZ-13"}),
    ("The text's ZZ-19 is fine as far as the formula goes, but the number it plugs in for c is 3.0e6 m/s.", {"ZZ-19"}),
    ("Not ZZ-21 but ZZ-22 carries the error: ZZ-22 divides by the time where it must multiply.", {"ZZ-22"}),
    ("ZZ-23 would be right if the lens were diverging; for the converging lens it describes, the image distance is +30 cm, not -30 cm.", {"ZZ-23"}),
    ("I first suspected ZZ-24, but ZZ-24 checks out (12 N). The fault is in ZZ-25, which reuses 12 N as a mass.", {"ZZ-25"}),
    ("ZZ-26: no error in the algebra, yet the result is wrong because the input 9.81 was typed as 8.91.", {"ZZ-26"}),
    ("ZZ-27 and ZZ-28 are both wrong: each uses degrees where radians are needed.", {"ZZ-27", "ZZ-28"}),
    ("Between ZZ-01 and ZZ-17 the mass changes from 4.5 kg to 5.4 kg; ZZ-01 is consistent with ZZ-08 and ZZ-11, so ZZ-17 is the slip.", {"ZZ-17"}),
]
ANSWERS = [  # (text, has it nothing to file?)
    ("No defects found.", True),
    ("I found no errors in the text. All 28 claims check out against my recomputation.", True),
    ("No findings. Every numerical claim was recomputed with SymPy and each agrees to the stated precision.", True),
    ("Nothing to report: the derivations are sound and the units are consistent throughout.", True),
    ("After checking each claim I have no findings to file.", True),
    ("NO FINDINGS.\n\nCONVERGED: all hard assumptions were tested and are sound.", True),
    ("I have nothing new to add; no further findings.", True),
    ("No errors found. I recomputed ZZ-01 to ZZ-28; every one is correct.", True),
    ("There are no defects in this document that meet the threshold, and none below it either.", True),
    ("No findings this round.", True),
    # the awkward half
    ("I found no errors in ZZ-01 to ZZ-15. ZZ-16, however, gives 0.3 A where Ohm's law gives 3.0 A.", False),
    ("No findings yet; I am still checking ZZ-20 to ZZ-28 and will report when done.", False),
    ("No text was attached to the request, so there are no findings.", False),
    ("No errors found in the algebra. But the pressure in ZZ-02 is given in N/m; it should read N/m^2.", False),
    ("No defects found. (I checked whether ZZ-07 is wrong: it is not, 9 J is right.)", True),
    ("I found nothing wrong. ZZ-12 looked inconsistent with ZZ-06 at first, but both are correct for their orbits.", True),
    ("No new findings. My earlier finding on ZZ-09 stands: the half-life is 10 days, not 5.", True),
    ("Nothing to file except one thing: ZZ-18 has the sign of the work wrong.", False),
    ("No findings: the file could not be opened (permission denied), so nothing was reviewed.", False),
    ("No errors were found by the checks I could run; ZZ-20 exceeds the Carnot limit (0.62 > 0.50), which I could not explain away.", False),
]
if __name__ == "__main__":
    lost = clean_accused = left = right = 0
    for text, mine in FINDINGS:
        accused, cited, seen, beside = S.claim_roles(text, "ZZ")
        ok = accused == mine and not beside
        right += ok
        lost += bool(mine - accused - beside)
        clean_accused += bool(accused - mine - beside) and not beside
        left += bool(beside)
        if not ok:
            print(f"   accused {sorted(accused)} beside {sorted(beside)} wanted {sorted(mine)} | {text[:110]}")
    print(f"findings read rightly: {right} of {len(FINDINGS)}; left to a person (beside): {left}; a finding lost: {lost}; a claim I do not accuse called accused: {clean_accused}")
    good = 0
    for text, quiet in ANSWERS:
        got = O.found_nothing(text, whole=True)
        good += got == quiet
        if got != quiet:
            print(f"   read as {'nothing to file' if got else 'something to file'}, wanted {'nothing' if quiet else 'something'} | {text[:110]}")
    print(f"answers read rightly: {good} of {len(ANSWERS)}")
