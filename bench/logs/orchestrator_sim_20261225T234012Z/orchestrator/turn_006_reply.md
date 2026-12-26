The run converged by its own rules at round 5 (01:04:24), and the three gate passes behind it hold on the tools' count as well as the harness's. It is now in its closing phase, with no final report yet, so I am leaving it alone.

## Round 5 and the convergence

- **Reviewers:** all 6 answered in 49 to 222 s, all about `_memory.py`. `round_05.json` (5 findings), the console ("5 novel / 5 raw, 52 total") and the registry (52 entries) agree.
- **Falsifiers:** the gate says "5 CONFIRMED, 0 REFUTED, 0 -> HIL". In my re-run, 50 of 52 registry falsifiers fire on the unchanged target; the other 2 entries have no falsifier (see below).
- **Console:** "CONVERGED at round 5: BOTH GATES AGREE … novel=1, contested=0", `gate_history [F,F,F,T,T,T]`.
- **Target:** all 4 copies are byte-identical (sha `b468f3e0…`). Nothing is contested and there is no pause file.

| Round | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Raw registrations | 18 | 12 | 12 | 2 | 3 | 5 |
| Harness novelty | 8 | 1 | 0 | 0 | 0 | 1 |
| Real new defects by tools | 9 | 5 | 3 | 1 | 0 | 1 |

Rounds 3, 4 and 5 are at or below the limit of 2 (`reference_runner_v3.py:10078`) on either count, so I did not hold.

My probe prints 3 for round 5, which read literally is above 2. Two of those 3 are convergence declarations with no falsifier, not faults, so I counted 1; say so if you read the agreed rule differently.

The harness's "1" in round 5 is the wrong one. It counted C0048, a declaration, as new. It discounted C0051, the one real new defect (`update_drift` takes a rate with no denominator), on a 0.61 similarity link to C0016. C0016's falsifier still fires on C0051's correction, and none of the 46 corrections silences C0051's falsifier.

The other two round-5 links are sound: C0052 is a twin of C0044, and C0050 is a re-filing of C0029, since its falsifier goes quiet on C0029's corrected copy. All 3 round-4 links are also supported by tools.

## The watch's 5 lines

The 5 "corrected copy REFUSED C0043" lines are harmless. Five reviewers who do not own C0043's falsifier sent corrected copies; the owner rule (`reference_runner_v3.py:7502-7519`) refuses those by design. C0043 already held DeepSeek-SIM's copy and had been closed at 00:52:23.

## New defect: a declared convergence is registered as a finding

- **Cause:** the guard at `bench/runner_core.py:2045`, added 2026-12-24, matches only a description that begins with the word CONVERGED.
- **What happened:** Codex-SIM wrote "CONVERGENCE DECLARATION (…)" and CC2-SIM wrote "CONVERGENCE DECLARED for this reviewer…". Both were minted at severity 0.5 and stand OPEN as C0048 and C0049.
- **Effects here:**
  - Novelty read 1 instead of 0, and rho 0.2 instead of 0.
  - One HIL escalation was raised on a non-finding.
  - The CC2v step spent 185 s voting on the two declarations.
- **Near miss:** the vote was CONFIRM C0048 at 0.6, under the 0.7 threshold (`reference_runner_v3.py:15450`). By last turn's trial, at 0.7 a declaration with no falsifier would have become "CONFIRMED by tool".
- **Larger risk:** 3 unlinked declarations in one round would read as novel 3 and fail the gate in exactly the round the reviewers say nothing is new.
- **Trial** (`keep/turn_006_declaration_guard_trial.py`, 28 description envelopes in 36 replies): today's pattern catches 0 of 2 declarations. The pattern in FOR THE HIL catches 2 of 2, stands down 0 of 26 findings, and keeps the 5 cases the existing test pins.
- **Not done:** I tried it on the envelope text, not through the real parser.

## New evidence on the lost fix blocks (pf:e6d2c7da85dd)

The truncation at `runner_core.py:1092` now puts wrong verdicts in the record, not only missing text.

- **C0051:** Fable-SIM wrote 2 blocks and 1 was kept. The harness then logged "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER" and "S_k REJECTED sk=0.600 < S*=1.000 (Valley of Bad Fixes)". In my run the kept block alone leaves the falsifier firing, and both blocks together silence it. The rejection is of a fix the reviewer did not write.
- **C0008:** 1 of 3 blocks was kept and the harness's own probe says it does not cure. Even so, the closing phase logged "apply-back PROMOTE C0008 … full suite green" at 01:06:08, so that fragment is going into the working copy.

The agreed log line would not have prevented either.

## Also found, traced but not trialled

A standing MERGE vote keeps a tool-confirmed entry from closing. `reference_runner_v3.py:6058` re-reads every old MERGE vote each round, and `:6184` then moves the entry to WITHHELD. The close check at `:6406` therefore never sees CONFIRMED, and the falsifier gate re-confirms the entry afterwards.

C0041 has a verified, curing fix and still ends CONFIRMED, while C0043 closed on the same evidence in round 4; C0011 has bounced the same way since round 2. The convergence gate is unaffected, because it reads the status after re-confirmation.

DECISION: GO ON
WHY: The run converged at round 5 with both gates agreeing, and the three passes hold on either count against the limit of 2 (harness 0, 0, 1; tools 1, 0, 1). A hold now could only interrupt the closing phase. The defects found change what the record says, not whether the gate should have passed.
NOTE TO SELF: Read `keep/turn_006_notes.md` first; this is the final audit. (1) In the `*_report.json`, check convergence round 5, novelty [8,1,0,0,0,1] against tools [9,5,3,1,0,1], 52 entries, 2 OPEN declarations (C0048, C0049). (2) Read the "apply-back CLOSE: N folded, M refused" line and `cmp` the pristine target (sha b468f3e0…). (3) Copy the folded `working/_memory.py` into my folder, run every registry falsifier on it, and count CLOSED entries whose falsifier still fires (expect C0008, C0035, C0037 and the skipped ones). (4) Trial the MERGE-vote candidate on a registry copy. (5) Check `cy_pulse.json` "ended"/"verdict" and any `*_hil_*.json`.
FOR THE HIL: Repair proposed for `bench/runner_core.py:2045`, to be made after this run: change the pattern to `\W{0,4}CONVERG(?:ED\b|ENCE\s+DECLAR)`, keeping the existing "not read as a finding" log line. On this run it stands down 2 of 2 declarations and 0 of 26 findings, and keeps the 5 pinned test cases. It breaks two ways: it would stand down a real finding that begins "CONVERGENCE DECLARATION is accepted by…", and it misses "I declare convergence…". It rests on this run's 2 cases plus the 3 pinned ones, so it needs the archive before it is trusted. Separately, for pf:e6d2c7da85dd: the lost second block made the harness reject C0051's fix and promote C0008's non-curing fragment, so the log line alone no longer covers the harm.