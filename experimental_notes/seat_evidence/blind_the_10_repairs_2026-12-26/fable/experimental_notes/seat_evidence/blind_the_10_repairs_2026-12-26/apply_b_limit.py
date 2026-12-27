# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fdeb9bae5063668f35f7286a83b0e631781e315ef19333a522e2e5437e01f190
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies the limit of repair trials per round (5 -> 10) with its measured cost.
Exact-match, once; a 2nd run changes nothing."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
f = ROOT / "bench/reference_runner_v3.py"
s = f.read_text(encoding="utf-8")
old = '''#: Fix-efficacy probes per round. The probe costs one overlay build plus up to
#: three falsifier runs; measured at 0.255 s per probe over 313 archived
#: findings, so five is about 1.3 s per round.
FIX_EFFICACY_PER_ROUND_LIMIT = 5
'''
new = '''#: Fix-efficacy probes per round. The probe costs one overlay build plus up to
#: three falsifier runs; measured at 0.255 s per probe over 313 archived
#: findings, so five is about 1.3 s per round.
#:
#: RAISED 5 -> 10, AND THE COST MEASURED IN A RUN (seat `fable`, 2026-12-26, pf:43e87097b795).
#: The figure above was taken on small roots. In the orchestrator run of 2026-12-25 a trial
#: took 5 to 17 s by its own log (median 12.5 s, 28 trials, 345 s in all), and the run filed
#: 16, 11, 12, 2, 3, 2 repairs that could be tried in its 6 rounds. At 5 a round 16 of them
#: never came to their trial; since that day an untried repair is held and moves no risk. At
#: 10 none is left, for 170 s a round at most
#: (experimental_notes/seat_evidence/blind_the_10_repairs_2026-12-26/b_limit_of_trials.py).
#: 10 is also the most that test_fix_efficacy_wiring_2026-08-30.py allows.
FIX_EFFICACY_PER_ROUND_LIMIT = 10
'''
if "RAISED 5 -> 10, AND THE COST MEASURED IN A RUN" not in s:
    assert s.count(old) == 1, s.count(old)
    f.write_text(s.replace(old, new), encoding="utf-8"); print("runner: limit raised")
else:
    print("runner: already raised")
