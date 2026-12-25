<!-- PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9dec498a56f35c0ad3a8b83c24ceebad6c2146c0e7add7f05cd6fa35326013fc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Panel seat evidence: the failing class, the sanity question, and the 4 applied fixes

Round `joint_the_class_and_the_sanity_question_2026-12-15`. Every figure below
has a producer committed beside it; re-run the producer rather than quoting this
file.

## Fix 1, item 12's negation scoping: the guard file as committed pinned none of it

Producer: `scripts/the_negation_scope_mutants_the_committed_guard_misses_2026-12-15.py`.
5 single-feature reversions of the 2026-12-14 scoping, each located by AST in
`hooks/local_resource_budget.py`. Against the guard as committed, 0 of 5 were
killed, Wilson [0.000000, 0.434482]: 44 test calls, 0 failures on each. After 7
fixtures were added to `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py`,
5 of 5 are killed, Wilson [0.565518, 1.000000]. The run costs 1.86 s.

## Fix 2, budget absent against budget refused: the probe failed open

Producer: `scripts/the_budget_absent_probe_reads_a_crash_as_absence_2026-12-15.py`.
The probe treated any ModuleNotFoundError whose name starts with `bench` as an
absent module. A present module that imports a missing `bench.*` sibling, or a
missing `bench`-prefixed package, was reported NOT APPLICABLE and the commit
proceeded: 2 of 7 constructed cases broke the block's own contract. Repaired to
exact names; 0 of 7 break it. 3 tests added to
`bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` execute the skip
path and both crash forms.

## Fix 4, the orphan check: a name match sees none of the escapes

Producer: `scripts/which_orphan_check_sees_an_escaped_descendant_2026-12-15.py`.
Over 3 escaped descendants, the name match saw 0, a check of the killed root's process
group saw 0, an
environment marker saw 0, and a process-tree closure keyed by pid and start time
saw 2. The 1 it misses is a descendant whose parent exits at once.

## Criterion 2, test size, decided without a run

Producer: `scripts/how_many_guards_are_small_by_resource_2026-12-15.py`.
At most 441 of 1018 guard files are small by the resource definition, 0.433202.
That is an upper bound, because a spawn or sweep reached through a helper is
invisible to the scan. It runs in 2.73 s.

Written under CDSFL note standard v2.0.
