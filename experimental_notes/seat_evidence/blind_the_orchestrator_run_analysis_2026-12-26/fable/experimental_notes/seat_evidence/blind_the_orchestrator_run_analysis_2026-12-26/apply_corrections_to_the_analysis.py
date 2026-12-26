# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a35124280e8086c1de9e8918c1b386f7262776c07b490eff7b18bfb2cfd144a4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Write the corrected sentences into the analysis itself. Each old block must match exactly once; the note may hold 300 lines."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
P = REPO / "experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md"; t = P.read_text()
EDITS = [
# 1. where the figures come from
("""from `figures.py` in `experimental_notes/evidence/the_orchestrator_run_2026-12-26/`, which works them out from the
run's own files, each interval with 2 tools. Intervals are 95 per cent.""",
"""from `figures.py` in `experimental_notes/evidence/the_orchestrator_run_2026-12-26/`, which works most of them out from
the run's files and the checks beside it, each interval with 2 tools. Intervals are 95 per cent."""),
# 2. the 8 decisions and the watch
("""2. **The orchestrator watched the run well, and alone.** It decided 8 times that the run should go on, each time
   rightly by what it had in front of it, and it never needed the person in order to go on. It found 17 faults of the
   harness, the program that runs the experiment, each with its place in the program and a proof. 13 of them had
   escaped the assistant's own watch at 60-second intervals.""",
"""2. **The orchestrator watched the run well, and alone.** It decided 8 times that the run should go on: 7 times rightly
   by what it had looked at, and the 8th, which accepted the end, is arguable. It never needed the person in order to
   go on. It found 17 faults of the harness, the program that runs the experiment, each with its place and a proof. 2
   were known before; of the other 15 the assistant's own watch is recorded as having seen 1 (`pf:024bc9103187`)."""),
("""**Its decisions were right by what it had in front of it.** 2 readers followed all 8 turns beside the files and both
say so; 1 of them calls the last decision arguable, because the record it accepted holds 2 entries that are no faults.""",
"""**Its decisions were right by what it had looked at.** 2 readers followed all 8 turns beside the files and both say so
for turns 1 to 7; 1 of them and the refuter call the 8th arguable: the record it accepted holds 2 entries that are no faults."""),
# 3. does the end hold
("""By the rule yes, whichever way the new faults are numbered. But the rounds that decided it are weaker evidence than
they look.""",
"""By the rule yes, whichever way the new faults are numbered, once the 2 declarations are left out. But the rounds that
decided it are weaker evidence than they look."""),
("""The stop rule wants 3 rounds in a row with at most 2 new faults. All 3 rows give that for rounds 3, 4 and 5. The
harness was badly wrong before that: of the 42 findings it took for repeats, 15 are different faults when their tests
are run, 0.357, Wilson [0.230, 0.508]. In round 2 it noticed this by itself and could do nothing about it
(`pf:402b1b4967dd`, the alarm that releases nothing). The decay measure gamma has to reach 0.41. For the critical
findings it was 1.000: 2 in round 0 and none after it. For all findings it was 0.415 as the harness reckons and 0.591
by running the tests.""",
"""The stop rule wants 3 rounds in a row with at most 2 new faults. All 3 rows give that for rounds 3, 4 and 5. The 1 of
the harness in round 5 is a declaration, the 1 of the other rows a real fault; with both declarations counted as the
entries they were registered as, the count by running is 3 there. Before that the harness was badly wrong: of the 42
findings it took for repeats, 15 are different faults when their tests are run, 0.357, Wilson [0.230, 0.508]; in round
2 it noticed this and could do nothing (`pf:402b1b4967dd`). The decay measure gamma has to reach 0.41. For the critical
findings it was 1.000, as in every run whose critical findings all come in round 0. For all findings it was 0.415 as
the harness reckons and 0.591 by running the tests."""),
("""the warning. By running the tests it was 38.9, 38.9 and 25, and no warning was due. 13 of the 24 answers of rounds 2 to
5 give that figure as a sign that the file is exhausted, and in round 3 it was 1 of 2 reasons why CC2-SIM did not file
a fault it had seen. With that fault filed, round 3 would have had 2 new faults, exactly the limit. The same message
was in the program of all 8 earlier runs on this file.""",
"""the warning. By running the tests it was 38.9, 38.9 and 25, and that warning was not due. The same block words the
decay measure too, and that erred the other way: by the tests it would have said moderate depletion in round 3 and
strong depletion in rounds 4 and 5, where it said productive, moderate and moderate. 13 of the 24 answers of rounds 2
to 5 give the share as a sign that the file is exhausted, and in round 3 it was 1 of 2 reasons why CC2-SIM did not file
a fault it had seen; with it, round 3 has 2 new faults, exactly the limit. All 8 earlier runs had the same block."""),
("""**Did the warning end the run?** There is no sign of it. The new faults were falling before the first warning: 9, 5 and
3 by running the tests. That fall alone predicts 3.2 more for rounds 3 to 5, and 2 came; an extra drop has P 0.60. What
did drop is the number of entries with repeats included, 10 where 22 were predicted, P 0.05, as the warning asks. But
with numbers this small only 3 rounds without any new fault would have shown an effect: that the reviewers had run dry
is likely and not proven.""",
"""**Did the warning end the run?** This run cannot tell: its 3 quiet rounds are its 3 warned rounds. The new faults were
falling before, 9, 5 and 3 by running the tests; that predicts 3.2 for rounds 3 to 5, and 2 came. An extra drop has P
0.60, but that test shows a halving in 0.11 of such runs and a full stop in 0.26. The entries, repeats included, did
drop: 10 where 22 were predicted, P 0.05, as the warning asks. That the reviewers had run dry is likely and not proven."""),
# 4. the first prediction
("""All 3 hold. **Tools, not models, settle at least 80 per cent of the findings:** 52 of 52, Wilson [0.931, 1]. **The run
converges by both stop rules at 0.41:** after round 5. **The supervisor carries nothing out without its reason and
evidence:** a weak test here, because it carried out nothing at all.""",
"""All 3 hold. **Tools, not models, settle at least 80 per cent of the findings:** 50 of 50, Wilson [0.929, 1]; a tool
closed the 2 declarations as well, on a test about another fault (`pf:4fa4de06d0f3`). **The run converges by both stop
rules at 0.41:** after round 5. **The supervisor carries nothing out without its reason and evidence:** a weak test
here, because it carried out nothing at all."""),
# 5. the repair for the declarations
("""6. **Declarations are filed as findings** (`pf:024bc9103187`). The orchestrator's repair holds as written.""",
"""6. **Declarations are filed as findings** (`pf:024bc9103187`). Its repair holds on the 2 cases of this run; a rival exists."""),
# 6. what may go: the panel round is over when he reads this
("""1. The free panel checks this analysis, the rival repairs and the order of the list above.
2. The full merge of this branch to `main`, as George instructed on 25 December for after this analysis. A trial of it
   showed no conflict.
3. The repairs above, tried on the archive first, checked by the panel, and landed as 1 batch.""",
"""1. The full merge of this branch to `main`, as George instructed on 25 December for after this analysis. A trial of it
   showed no conflict.
2. The repairs above, tried on the archive first, checked by the panel, and landed as 1 batch."""),
]
for old, new in EDITS:
    if new in t: continue
    assert t.count(old) == 1, old[:60]; t = t.replace(old, new)
P.write_text(t); lines = t.splitlines()
print("lines", len(lines), "| longest", max(map(len, lines)), "| lines over 120:", [i + 1 for i, l in enumerate(lines) if len(l) > 120])
assert len(lines) <= 300
