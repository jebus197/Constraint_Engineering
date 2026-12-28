<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 555a268ac86cd29ffe875b5331bd145c9ac19b5d09b110ac712b2473bc674c73
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Experiment 52, `_pre_registration`, the amendment of 2026-12-28: 2 sentences proposed (NOT applied)

Not applied by this seat: the line is on the + side of `runner_waiting_new.patch`, and `git apply -R`
rejects the whole patch when 1 line of it differs. Apply to all 5 files alike, after the landing.

1. REPLACE `and with 4 pairs no difference can reach 5 per cent.` BY
   `and its 4 faults give 8 pairs, 2 cells against 2, in which a rise from 0.25 to 0.75 shows in 0.188
   of all cases (4 pairs, 1 cell against 1, can never reach 5 per cent).`
   Why: the 12 are counted 2 cells against 2 (24 pairs). On that footing the 4 give 8 pairs, whose
   smallest 2-sided p is 0.0078, not 0.125. `power_recomputed.py` prints both.

2. ADD after `(…counts.txt, line 11).`:
   `"Shown" is the 2-sided exact sign test at 5 per cent over the pairs (fault x pair of cells), and the
   figures hold for pairs that are independent. Each cell is 1 run: where runs of the same cell would
   differ among themselves, a difference is shown without any effect of the directives more often than
   in 5 per cent (0.185 where a cell's own rate is 0.3 or 0.7).`
   Why: the test is named nowhere in the 5 files and worked out by no program in bench/ or scripts/;
   `contrast_of_the_cells.py` holds it and prints the 0.185.
