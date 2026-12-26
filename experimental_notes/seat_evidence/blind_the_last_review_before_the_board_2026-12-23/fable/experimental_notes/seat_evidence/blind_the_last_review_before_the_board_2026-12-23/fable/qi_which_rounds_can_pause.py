# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c0bad9d103c229e9677fc7020ee096fed74b1848f5d092a34c209f3c9f2fa45f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION I -- at which rounds CAN the review gate pause a run?

REAL `bench.hil_review_trigger.assess`, asked about the run MOST favourable to a pause:
the convergence measure flat at 0.0 every round (no progress at all), far below its
threshold. If the gate does not fire on that, it fires on nothing at that round.

It then lays the wall-clock cap over the rounds, using the rule the runner applies
(a round STARTS only while elapsed <= cap; reference_runner_v3.py, top of the round loop)
for a range of seconds-per-round.
"""
import pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from bench import hil_review_trigger as T

def pause_rounds(max_rounds, mech=0, total=0, threshold=0.41, earliest=3):
    fired = []
    for r in range(max_rounds):
        hist = tuple(0.0 for _ in range(r + 1))
        v = T.assess(T.RunEvidence(round_idx=r, max_rounds=max_rounds, gamma_critical=0.0,
                                   gamma_critical_threshold=threshold, earliest_round=earliest,
                                   gamma_critical_history=hist, mechanical_faults=mech,
                                   total_findings=total, elapsed_s=0.0, wall_clock_cap_s=0.0))
        if v.should_pause:
            fired.append((r, v.clause))
    return fired

for mr in (4, 16):
    f = pause_rounds(mr)
    print(f"max_rounds {mr:2d}: a fully stalled run can pause after round index "
          f"{[r for r, _ in f] or 'NONE'} ({f[0][1] if f else '-'}); "
          f"rounds left to carry on after the FIRST possible pause: {mr - 1 - f[0][0] if f else '-'}")
print("with 8 findings, all mechanical faults (max_rounds 4):", pause_rounds(4, mech=8, total=8)[:2], "...")

print("\nrounds that START under a wall-clock cap (round k starts iff k * seconds_per_round <= cap):")
for cap in (1800, 5400):
    for spr in (300, 450, 600, 624, 845, 1200):
        started = [k for k in range(16) if k * spr <= cap]
        last = started[-1]
        for mr in (4, 16):
            first = pause_rounds(mr)[0][0]
            ran = min(last, mr - 1)
            print(f"  cap {cap:5d} s, {spr:4d} s/round, max_rounds {mr:2d}: last round run = index {ran}; "
                  f"first round that can pause on a stall = {first}; reachable: {ran >= first}")
