<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c793bf99110e37594718a0ba4605d314d685421c1b9dc328c6f5d4fea92270ac
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Seat `fable`, question C: 2 proposals NOT applied, with the reason

## 1. The 4 texts change on 1 day (the repair I recommend)
`lands_now.diff` changes the system prompt (`bench/directives/universal/cdsfl_core_formal.md`) and the last 3
rounds (`bench/dm/_round_context.py`); the runner's question and its focus redirect wait in
`runner_waiting_new.patch`. Until that patch is in, 1 dispatch says "small ones included" (system prompt) and
"File MEDIUM only if quick to fix. Ignore LOW entirely." (question). Shown by `the_state_until_january.py`.
Simplest sufficient: move these 3 paths out of the landing and into the waiting patch, so that all 4 texts and
the NOTE's date change together:
  bench/directives/universal/cdsfl_core_formal.md
  bench/dm/_round_context.py
  bench/tests/test_round_context.py
Not applied by me: which half lands when is not a file's fault, and the landing is CC1's.

## 2. Otherwise, the NOTE in section 10 states the window (1 sentence, a SOFT block, no marker word)
-NOTE FOR ANYONE COMPARING RUNS ACROSS 2026-12-28: until that day this section
-asked for material defects only. Runs on either side of it were given different
-instructions and are not interchangeable.
+NOTE FOR ANYONE COMPARING RUNS ACROSS 2026-12-28: until that day this section
+asked for material defects only. Runs on either side of it were given different
+instructions and are not interchangeable. The runner's own question followed with
+a later patch; a run between the 2 was given both orders and belongs to neither side.
Not applied by me: it must not quote the old words (the waiting test
`test_every_reviewer_is_asked_to_file_the_small_faults_too` refuses them in every system text), and I could
not run a board over a changed system prompt in my time. UNTESTED.
