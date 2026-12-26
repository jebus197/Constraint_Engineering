Round 0 is sound where it counts, and the run is alive in round 1. Two harness defects turned up; neither blocks convergence and neither has lost anything that cannot be recovered from the reply files.

## What I checked

- **Every reviewer answered, about the file.** Six `r0_*` replies took 121 to 567 seconds against a 900-second limit, and all discuss `_memory.py`. They carry 2+3+3+2+5+3 = 18 findings, which matches `round_00.json`, the registry (`C0001`–`C0018`) and the console.
- **The falsifiers really ran.** The gate reported 17 CONFIRMED and 1 sent to the HIL (`C0017`), which the routing ladder then confirmed with a falsifier written by Codex-SIM. I re-ran four on private copies (`C0001`, `C0013`, `C0004`, and the original for `C0017`) and got the behaviour the harness recorded.
- **The target is untouched.** The pristine file, `logs/working`, the panel copy and the staged copy are byte-identical (`cmp`, 00:10).
- **Nothing is stuck or growing.** Round 1 was dispatched at 23:58:30 and all six had replied by 00:04:38. No overlay or sandbox folders from this run are left behind, and nothing is CONTESTED.
- **The run can still converge.** The state gate (`reference_runner_v3.py:10020-10110`) needs round 3 or later, few open criticals, at most 2 new findings and nothing contested, three rounds running. All 18 entries closed at the start of round 1.
- **The watch's TROUBLE line is harmless.** "Skin barrier: 1 failed" is DeepSeek-SIM_F001, which cited the caller `bench/reference_runner_v3.py:23691`. The barrier only recognises the target (`immune_agents.py:3853-3896`), so it logged "Cited file not found" for a file that exists. The finding skipped the immune pipeline only; it is in the registry as `C0017`, CONFIRMED.
- **The five "flagged for a human" lines are not harness faults.** For `C0004`, `C0005` and `C0007` the fix makes the constructor raise and the falsifier does not catch it; I reproduced this for `C0004`. `C0008` errors because its corrected copy is incomplete (below). `C0012` prints a random temporary path, so two runs differ.

## Defect A: a real demonstration read as an error because of one word

- **Where:** `bench/falsifier_verify.py:1634-1636` returns ERROR whenever the AssertionError line contains "setup", "precondition" or "guard".
- **What happened:** DeepSeek-SIM_F001's message says "the duplicate guard accepted exp47 again". "Guard" is this file's own vocabulary. The real verdict reader, run on that falsifier, gives ERROR on the original and REFUTED on the corrected copy, so the falsifier does discriminate.
- **Cost so far:** one extra ladder call of 105 seconds; the finding was then confirmed. It was 1 of the 18 round-0 falsifiers.
- **Risk:** a critical finding whose ladder attempt also fails would go to the irreducible queue, which halts the run above 2.
- **Candidate repair, tested:** skip the rule when the assertion line itself carries the literal token FALSIFIED. It has one break: "AssertionError: FALSIFIED setup failed" would flip from ERROR to CONFIRMED. I am not proposing it this turn.

## Defect B: only the first block of a multi-block fix is kept

- **Where:** `bench/runner_core.py:1092` uses `re.search`, which takes the first match, and lines 1160-1167 build the stored fix from that one match. Nothing is logged.
- **What happened:** CC2-SIM_F002 (`C0008`) wrote three SEARCH/REPLACE blocks. The registry holds only the first, which adds a parameter nothing uses.
- **What followed:** the remnant was scored 1.000 ADMISSIBLE and moved residual risk from 0.263 to 0.194. Round 1 measured `FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER` and in the same step logged "CLOSED C0008: verified fix".
- **Extent:** in round 0, 2 blocks were lost, from 1 of the 16 findings that carry a fix. In round 1, at least five of the six replies contain a two-block fix, so I expect more loss; that is not yet measured because `round_01.json` is not written.
- **A caution on `C0008`:** its falsifier is inverted (it asserts when the false alarm is gone), so even the full fix would read as "does not cure". The truncation is proven by the pattern itself, not by that outcome.
- **Not lost for good:** the reply files hold every block, and the stored fixes are only folded into the working copy at the close, behind the test suite (`reference_runner_v3.py:13742`, `14105`).

The obvious repair, keeping every block and joining them, works on the live case: the real parser reads 3 of 3 and the real applier applies 3 of 3. It breaks in two ways, though. The applier is all-or-nothing, so a repeated block, or an alternative fix on the same lines (which reviewers are told to supply), makes the whole fix fail where today one block applies. It also picks up a block quoted inside a falsifier string. It is not ready.

## Smaller things, no outcome moved

- **"Fix NOT verified … HARMFUL", 7 of 7:** the immune pipeline runs `pytest bench/tests/` (`immune_agents.py:6465`) in a sandbox that holds only the target (`endocrine.py:477-560`). I reproduced the result: return code 4, "file or directory not found". It can only withhold a flag that the falsifier gate sets anyway.
- **Fix scores rest on lint only:** the regression gate is unavailable all run ("source not under REPO_ROOT", `reference_runner_v3.py:16231-16235`), so a score of 1.000 means ruff and bandit are clean. The convergence gate does not read it.
- **The code-checking cell returned 0 verdicts in 101 seconds.** I could not trace the cause; its raw reply is not logged.
- **Correction to turn 1:** the "6 seats, 1 model" mismatch has a second consumer, `bench/routing.py:561-617`. The ladder order is the default every round, and the log says so.

Both probes and my notes are in `keep/`.

DECISION: GO ON
WHY: All 6 reviewers answered about the file, my re-runs of 4 falsifiers match the harness, the target copies are byte-identical, and round 1 is progressing with nothing contested. The two defects (`falsifier_verify.py:1634` and `runner_core.py:1092`) lose nothing that the reply files do not still hold, and neither blocks the convergence gate.
NOTE TO SELF: Read `keep/turn_002_notes.md` first, then run both `keep/turn_002_*probe.py` scripts (usage is in the notes). Check: (1) blocks lost in round 1 once `round_01.json` exists; (2) `C0026` MECHANICAL FAULT, and the 2 sent to the HIL in round 1 — did the ladder resolve them, and did any ERROR come from a "guard", "setup" or "precondition" message; (3) "corrected copy UNMATCHED from CC2-SIM … 'F101'"; (4) where the re-sent fixes for `C0011` and `C0016` went, since both were already CLOSED; (5) `cmp` the 3 target copies; (6) any `*_hil_*.json`, CONTESTED count, leftover `cdsfl_disc_*` folders.
FOR THE HIL: Repair proposed for `bench/runner_core.py:1092-1167`, to be made after this run rather than between rounds: when a finding's text holds more than one SEARCH/REPLACE block, keep the stored fix exactly as today but log one line naming the finding and "N blocks written, 1 kept". That changes no verdict and ends the silence; keeping every block needs a rule for alternative fixes first, because joining them made the real applier reject the whole fix in my test. Until then I will report the lost-block count each turn from the reply files.