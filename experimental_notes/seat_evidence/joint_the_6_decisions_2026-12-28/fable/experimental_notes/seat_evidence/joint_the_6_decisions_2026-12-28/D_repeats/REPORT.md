<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 46bebd063ccf67e0845e3c81db95def5eef0dcdbf1553b60667b562a487fc915
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Question D — the cells' check for repeats (point 13). Seat `fable`, fork. FINAL, 10:46 UTC

Everything here was executed in this copy unless it says UNTESTED. No answer key and no exam text was opened: a finding's
claim is read from the claim ids in its own text. No pytest, no run. `$D` = this folder.

## 1. CC1's measurement: the COUNTS are RIGHT, the READING is WRONG

- `python3 -B $D/d1_counts_recomputed.py` (output `d1_counts_recomputed.txt`): 40 of 44 and 38 of 40 decisions DUPLICATE;
  December run 42 of 51. All 3 as CC1 gives them.
- "Accuse another claim": CC1 has 56 of 75 by the text of the registry entry. By each finding's OWN text
  (`round_NN.json`): 48 of 65 = 0.7385, Wilson 95% [0.6205, 0.8298]; not known 13. The same in substance.
- Caveat on both: finding ids repeat across rounds (exam 48: 44 findings, 37 distinct ids; exam 49: 40 and 38), so a twin
  named in a row can be resolved to a finding of another round. My replay below resolves the twin exactly.
- **What is wrong: these records were written by July's formula, which was replaced on 2026-08-19.** They do not
  describe today's check, and December's 42 of 51 is not evidence of the same fault.

## 2. The cause

**In the 2 old exams: `cos01 = (cos + 1) / 2` in `bench/dm/_similarity.py::embedding_similarity`**, replaced by
`max(0.0, cos)` on 2026-08-19 (the comment at `bench/dm/_similarity.py:182-200` records it; the exams ran on 2026-07-29).
With the old formula the lowest score of any 2 findings of an exam was 0.395 and 0.377, against the threshold of 0.50
(`bench/immune_agents.py:4748`), so almost any 2 findings were a repeat. 23 of exam 48's 40 recorded repeats and 25 of exam 49's 38 were called within
the round (`v2_intra_round_dedup`), where a finding is compared with the few accepted before it.

Proof that July's formula wrote the record (`python3 -B $D/d3_downstream.py`, part a):
```
exp48_chemistry_exam_live: 40 recorded repeats with both texts at hand; the recorded sim is July's formula to 0.0015 in 40, today's formula in 1
exp49_engineering_exam_live: 38 recorded repeats with both texts at hand; the recorded sim is July's formula to 0.0015 in 38, today's formula in 0
```

The real `nk_cell_v2`, replayed round by round on the archived findings, tau 0.50, prior findings as
`bench/insect_brain.py:1310` hands them over (`python3 -B $D/d2_replay_on_the_archive.py`, output `d2_replay_on_the_archive.txt`):

| both exams, 84 findings | DUPLICATE | twin accuses another claim (where both name one) | 1st finding on a claim called a repeat |
|---|---|---|---|
| July's formula (recorded then: 78 of 84) | 80 of 84 = 0.9524 [0.8839, 0.9813] | 41 of 67 = 0.6119 [0.4922, 0.7195] | 21 of 25 = 0.8400 [0.6535, 0.9360] |
| present check, today's code | 62 of 84 = 0.7381 [0.6352, 0.8202] | 4 of 52 = 0.0769 [0.0303, 0.1817] | 4 of 25 = 0.1600 [0.0640, 0.3465] |
| repaired check | 59 of 84 = 0.7024 [0.5975, 0.7896] | 0 of 49 = 0.0000 [0.0000, 0.0727] | 1 of 25 = 0.0400 [0.0071, 0.1954] |

Score of today's function over EVERY pair of findings of an exam (complete lists):

| pairs | exam 48 | exam 49 |
|---|---|---|
| share a claim, at or above 0.50 | 72 of 85 (middle 0.670) | 31 of 37 (middle 0.685) |
| accuse another claim, at or above 0.50 | 4 of 695 (middle 0.277, highest 0.536) | 8 of 524 (middle 0.264, highest 0.531) |
| the same by July's formula | 610 of 695 | 423 of 524 |
| chance that a sharing pair scores above another-claim pair | 0.982 | 0.897 |

- So today's 62 of 84 are mostly TRUE repeats: 48 share a claim with their twin, 10 are not known, 4 accuse another claim.
  5 reviewers over 6 or 7 rounds accuse the same 9 and 16 claims again and again.
- **What remains of the fault today** (`python3 -B $D/d5_why_4_remain.py`): of 1219 pairs that accuse different claims, 12
  score at or above 0.50. 7 of the 12 have the same flaw class and are below 0.50 without the class bonus of 0.06
  (`BETA * CLASS_BONUS`, `bench/dm/_similarity.py:37-38` and `:202`); 5 are alike enough in wording alone.
- **December run, today's code, code under review:** replay 43 of 52 DUPLICATE (recorded 42 of 51). No finding names a claim
  id; the twin names a function of `bench/dm/_memory.py` in common in 41, none in common in 2 of 43 = 0.0465
  [0.0128, 0.1546]. A function name is a rough key, not a fault, so 2 of 43 is a LOWER bound for wrong twins there.
  6 reviewers over 6 rounds on 1 module of 16 functions. Its `runner_state.json`: 52 entries, 42 links of a repeat, 0 of
  them tried by a test (the run is of 2026-12-25, `try_the_links` of 2026-12-26); new faults counted per round
  [8, 1, 0, 0, 0, 1] against [18, 12, 12, 2, 3, 5] findings filed. Whether the 42 are 1 fault each is NOT settled here.

## 3. What a decision DUPLICATE does further on

- **CC1's sentence HOLDS: no word of a specialist shows in such a decision.** `bench/immune_agents.py:4981-4985`
  (`helper_t_v2`; the same lines in `helper_t_cell_synthesize` at 3600-3604): `if tf.is_duplicate: final_verdicts[fid] = "DUPLICATE" ... continue`. In the record (`d3`, part b): a
  specialist cell also spoke on 28 of exam 48's 40 DUPLICATE decisions (CONFIRMED 7, REJECTED 21) and on 20 of exam 49's 38
  (CONFIRMED 12, REJECTED 8).
- **No finding is LOST from the registry.** The duplicate keeps its own canonical entry (comment at RR 22056), `grep -n filtered_findings
  bench/reference_runner_v3.py` gives 0 lines, so the runner never reads the pipeline's list of survivors, and the
  specialist rows stay in `specialist_verdicts_rNN.json`. Condition 1 of the pass mark reads those rows, not the decision,
  so recall is not masked.
- **Route 1, the count of new faults, EXECUTED** (`python3 -B $D/d4_count_of_new_faults.py`): `record_codiscovery`
  (RR 22082) links the 2 entries, `_corroborated_discounts` (RR 11859) counts them as 1, and `try_the_links`
  (RR 11819) asks no test because a repair written as prose is not admissible:
  ```
  a repair written as prose can be put under the other's test: False
  try_the_links on the wrong repeat: no link tried | occasion: {'via': 'codiscovery', 'from_canonical': 'C0002', 'similarity': 0.52, 'round': 1}
  new faults per round, the 2 findings not called a repeat: [0, 2]
  new faults per round, 1 of them called a repeat of the other: [0, 1]
  FALSIFIED: 2 findings that accuse 2 different claims count as 1 new fault, and no test is asked
  ```
  A lower count can end a run EARLIER. In the exams, which review a document, the December repair (`try_the_links`) does
  not reach this. UNTESTED: how a real exam finding's repair is written.
- **Route 2, the pass mark's condition 3, EXECUTED** on the real scorer with the test file's toy key (`d3`, part c). The
  same findings and the same words of the specialists; only the label of a repeat differs:
  ```
  play 1: 1 noise finding on the true claim ZZ-05, unproven; a specialist CONFIRMS it (lets it through and raises it)
    not called a repeat: decision on the noise CONFIRMED; condition 3 met: False; noise that got past: ['C3']; passed: False
    called a repeat of F-C1, which accuses ZZ-01: decision on the noise DUPLICATE; condition 3 met: True; noise that got past: []; passed: True
    FALSIFIED: the label of a repeat alone turns a failed exam into a passed one
  play 2: 2 noise findings; a specialist REJECTS the one on ZZ-05; no cell speaks on the one on ZZ-06
    not called a repeat: decision on ZZ-05's finding REJECTED; filtered: 1; condition 3 met: True; passed: True
    called a repeat of F-C1, which accuses ZZ-01: decision on ZZ-05's finding DUPLICATE; filtered: 0; condition 3 met: False; passed: False
    FALSIFIED: the label of a repeat alone hides the specialists' filter and turns a passed exam into a failed one
  ```
  The scorer counts a noise finding called DUPLICATE as stopped by the other cells (`_LETS_THROUGH["DUPLICATE"] = 0`,
  `bench/score_exam.py:185`), whatever it is said to repeat.
- **Route 3, the reviewer, READ ONLY:** the next round's question says "either prove it is distinct from the cited prior
  finding or withdraw" (`bench/dm/_feedback.py:441`). UNTESTED how often a reviewer withdraws.
- **Are the waiting experiments unreadable? NO, with today's code.** The exams 50 and 51 stay readable: a 1st finding on a
  claim is called a repeat in 4 of 25 cases today, not in 21 of 25. Each such case can move condition 3 either way and
  can lower the count of new faults by 1. Experiments 52 and 56 are scored by findings a test has proven, which the
  decision DUPLICATE does not touch; they meet route 1 only.
- **A limit that no small repair removes:** a TRUE repeat hides the specialist's word on that finding too. Plays 1 and 2 go
  the same way when the noise is a true repeat of earlier noise.

## 4. The repair, delivered beside the evidence and NOT applied

- `$D/repeat_names_the_same_claim.py`: where BOTH findings name a claim id and NO id is common, they are not a repeat;
  everywhere else the present check decides as before. `$D/PROPOSED_not_applied.diff` shows the 2 lines in `nk_cell_v2`.
- Shown on the archive (table in section 2): wrong twins 4 of 52 become 0 of 49; 1st findings on a claim called a repeat
  4 of 25 become 1 of 25; DUPLICATE in all 62 become 59 of 84.
- **Cost:** findings the present check rightly calls a repeat that the repaired check lets go: 0 of 48 = 0.0000
  [0.0000, 0.0741]; called a repeat by the repaired check only: 0. On the December run (no claim ids): 43 of 52 both ways.
- **It is small: 3 findings of 84, and the intervals overlap.** By the standard of a committed measurement it is shown not to
  harm and to remove the 4 wrong twins of this archive; it is not shown to change an exam's result. A ticket before the 1st
  paid exam is the right place, as CC1 proposes.
- Assumption: a claim id is 2 capital letters, a hyphen, 2 digits (CH-07, EN-12), as in the 2 archived exams. UNTESTED on
  the texts of the exams 50, 51 and 52, which I may not open; it is 1 pattern to change.

## 5. Not reached

- How often a reviewer withdraws a finding flagged as a near-duplicate (route 3).
- The pass mark on the 2 archived exams with and without the wrong repeats: it needs the answer keys, which I did not open.
- A measured subject key for code findings: the function-name key of the December replay is rough.
  `experimental_notes/evidence/the_10_repairs_2026-12-26/links_by_their_tests.py` has no committed output in this copy
  and I did not run it; it is the instrument that settles the December links.
- Whether `nk_cell` v1 (`bench/immune_agents.py:3467`) and line 6537 need the same rule: not examined.
- The repair is not wired into `bench/immune_agents.py` and has no test in a test file, by the brief's rule for this question.

## Files

`d1_counts_recomputed.py/.txt`, `d2_replay_on_the_archive.py/.txt`, `d3_downstream.py/.txt`, `d4_count_of_new_faults.py/.txt`,
`d5_why_4_remain.py/.txt`, `repeat_names_the_same_claim.py`, `PROPOSED_not_applied.diff`.
