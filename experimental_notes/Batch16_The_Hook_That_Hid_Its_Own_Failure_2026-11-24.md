# The hook that hid its own failure, and a panel that split and was right both ways

24 November 2026, Greenwich Mean Time

## Summary

The standing goal that governs this session was absent from about 40 minutes of
real turns, and the `except Exception: pass` meant to keep the turn alive was the
same clause that concealed the absence. The trigger was an amendment appended to
`experimental_notes/CDSFL_MASTER_TASK_LIST.md` on its own line rather than at the
end of its entry's body line. A 37 guard pre-board subset found it in 303.03 s,
having been missed by a 111 guard derived subset that passed 2920 tests.

## The panel round, and why 2 opposite verdicts both stand

The 3 repairs unblocking batch 16 were put to the free seats `cc2` and `fable`,
with `PANEL_ONLY` unset, so no paid seat was dispatched and the round cost 0. They
split on target 1 of 5. Full transcript:
`experimental_notes/Panel_Round_Batch16_Fixes_2026-11-24_FULL_RECORD.md`.

**`cc2`, UNSOUND on the arithmetic, and it reproduces exactly.** The break-even
catch rate is `cost / (refusal_rate x board_duration)`. Catching a defect before
the board skips a board that *would have refused*, so the saving is drawn from the
refused distribution. Measured over 121 determinate rows of
`.cdsfl_tmp/precommit_durations.jsonl`, with 30 excluded below the 120 s
indeterminate floor: `E[dur | refused]` 2302.916667 s over 60 rows,
`E[dur | passed]` 1975.295082 s over 61, `E[dur]` 2137.752066 s. Refusals run
longer by 327.62 s, real on 2 routes (Welch p = 1.216874e-02, Mann-Whitney
p = 1.965656e-02). Every published break-even was understated by 1.077261: narrow
0.115693 to 0.107396, wide 0.985008 to 0.914363, cross-checked against SymPy exact
rationals to 1.32e-10. The stated expiry headroom was overstated 3.2x, at
1.1163 against a corrected 1.0362.

**`fable`, SOUND on the direction, and that also stands.** It proved rather than
judged that the verdict pair is invariant across the catch rate, reproducing on 3
routes including Wolfram Language, whose figures are attributed to Wolfram Language
as its terms require. Re-proved here over the corrected break-evens and
generalised: the pair holds at every k of 5 strictly between 0 and 5.

**`cc2`'s second finding is upheld and narrows the producer's claim.** 1 catch
rate was applied to both candidates and it belongs to a third set, the derived
ladder's. `scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` records 0 file
paths for either candidate, so containment cannot be checked; the claim that the
wide subset *fails even optimistically* is withdrawn in favour of an argument
needing no containment assumption.

## A finding neither seat saw, and a first diagnosis that was wrong

`fable` raised that the 3-of-5 catch rate violated
`measured-rate-travels-with-its-script`. Confirmed: the figure appears in 2 files
and 0 producers. Following it: a pre-board subset's membership derives from the
STAGED SET, and no board manifest field records that set's composition, so for any
board but the live one the figure is unreproducible in principle.

The first stated cause was that `scripts/record_the_failing_set_2026-11-22.py:90`
stores `tree_dirty_files` as `len(...)`, breaking the rule its own docstring states
in capitals. **Reading
`bench/tests/test_the_failing_set_is_recorded_not_guessed_2026-11-22.py` refuted
it**: that field is pinned as property 5 of 5 and justified as the correct
cleanliness predicate, against a pattern keyed on `^ M` that would score a
staged-and-modified-since file at 0. Testing the proposed replacement first showed
it turns 2 pinned assertions red (`[] == 0` and `["a.py"] == 1` both False), which
is `additive-standard`'s removal clause caught in the act. So a separate
`staged_set` field was ADDED and nothing was replaced. Entry B252.

## The silent hook, in mechanism

`hooks/task_list_pulse.py` (hard-linked to `~/.claude/hooks/task_list_pulse.py`,
inode 503773640) injects 3 blocks per turn: `[tasks]`, `[entries]` and `[goal]`.
Its contract is `MUST ALWAYS EXIT 0`, priced honestly in its own words:
"the cost of silence is one absent context line, and the cost of noise is a
session that cannot accept input".

That price held for its 4 inner swallows and failed for the outer one.
`mod.summarise(lst)` was the only unguarded call in `main()` while
`mod.open_roster(lst)` beside it had its own guard. So
`scripts/task_list_markers.py:874` raising
`AssertionError: state counts ... sum to 395, not 396` fell through to
`except Exception: pass`, and the hook exited 0 with 0 bytes of stdout and 0 bytes
of stderr. The whole 3812-character context vanished. Visible in the session
transcript: the 13:57 turn carried all 3 blocks, the 14:37 turn carried none.

The 396-against-395 arises because the parser binds a `<!-- task: ... -->` marker
to the body line immediately above it. B248's amendment is inline at the end of a
9178-character body line and works; the B249 amendment was a separate line, so it
took the marker and B249 parsed with `state=None`.

**2 additive repairs, both falsified.** `summarise` is guarded with a stated
fallback, so a parse error costs 1 line: forcing it to raise emits 3706 characters
with `[goal]` and `[entries]` intact and the `[tasks] ` prefix that
`bench/tests/test_task_list_markers_2026-09-09.py` asserts. The outer swallow stays
but appends the traceback and a timestamp to
`~/.claude/task_list_pulse_errors.log`, that write itself wrapped: forcing `main()`
to raise under a redirected HOME gives exit 0 and 335 bytes naming the exception,
message and time, while the real sidecar stays absent. Guard
`bench/tests/test_the_standing_goal_survives_compaction_2026-11-22.py` goes from 15
to 17 passed, including an end-to-end fake repo holding a deliberately severed
entry. Ruff on that file is 3 at HEAD and 3 now, all pre-existing. Entry B254.

## Why the cheap check beat the expensive one

`scripts/which_guards_does_this_commit_risk_2026-11-22.py` selects guards naming a
changed file. `bench/tests/test_a_cited_path_must_exist_2026-10-30.py` names the
task list 0 times: it loads
`scripts/a_cited_path_must_exist_2026-10-30.py` through
`importlib.util.spec_from_file_location`, and the producer names the task list. The
dependency is 2 hops and a 1-hop text predictor cannot see it. Measured over the
gate's 341 guards: 168 have such a dependency and 101 were unselected, 0.601190,
Wilson [0.525683, 0.672174], Clopper-Pearson [0.522923, 0.675821]. Entry B253.

## The same defect, inside the entry reporting it

B253's own break-evens came from an inline block in no committed file. Written out
as `scripts/which_guards_does_a_2_hop_dependency_risk_2026-11-24.py`, it refuted
the entry's central verdict within the hour. The driver is seconds-per-guard, which
is a property of the SUBSET and not of the board: 13.2120 s from
1440.11 s over 109 guards against 8.7223 s from 340.17 s over 39, a ratio of
1.514738 agreeing with a SymPy exact rational to 0.00e+00. Holding the saving at
1141.94 s, changing only the count 101 to 95 gives 1.099127, still above unity;
changing only the cost gives 0.725622, below it. The refusal of the wide cut is
withdrawn; the preference for the narrow cut survives on cost alone, being reachable
on both cost figures at 0.451221 and 0.282611. The producer now derives that figure
from the recorded run, prints its provenance, and refuses rather than inventing a
constant. The open measurement is `qs:e4689bd0195b`.

## What the pre-board checks were worth here

Both runs caught real failures that would have refused a board: 3 from the 109-guard
run, 4 from the 39-guard cut. A refused board averages 2302.916667 s and the gate
refuses 44 of 92 = 0.478261, Wilson [0.379121, 0.579143]. That evidence is 2
observations, post-hoc, and is stated as such rather than as a measured catch rate.

## Still owed to the founder

7 items carry forward undecided: the privacy finding; B219's digest half; B188's
layer-3 read; B235's branch question; B233's archive judgement; B173's CLI
selection; and the index-ceiling judgement. The branch is not pushed.

Written under CDSFL note standard v1.9 (1 November 2026).
