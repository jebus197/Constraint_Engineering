# 2 decisions to start the orchestrator run

24 November 2026, Greenwich Mean Time

## Summary

The orchestrator experiment is built. `scripts/has_the_bound_orchestrator_been_built_or_run_2026-11-02.py`
reports **4 of 4 components built, 0 absent**, measured by executing each one, and
`experiment_run: NEVER RUN`. Its dependency B21, making model and role selection
trivial, is DONE and COMMITTED. Of 48 open entries, **2 are on the path**
(0.041667, Wilson [0.011502, 0.139757]) and both concern the enablement switch
rather than a build. 2 decisions remain and both are the founder's.

## Decision 1 of 2 — enable the unattended monitoring loop

**What it is.** The detector, its event vocabulary, the pulse file and the actuator
all exist, and the actuator is reached by 3 test files. It acts only under `--act`,
which **0 production callers pass**, so the cycle is not yet unattended.

**What it affects.** Run behaviour: a running experiment would be paused, analysed
and resumed by the harness rather than by a person watching it.

**What it decides.** Whether the experiment condition in which the orchestrator
model runs inside the harness can proceed unattended — the design specified
2026-10-17.

**Recommendation.** Enable it. It adds a capability, removes nothing, and the manual
path stays available, which satisfies `additive-standard`. Honest caveat: no
experiment has run with it live, so the first run is also its first real test, and
the 60 s `cy` cadence should stay in force for that run.

## Decision 2 of 2 — authorise the run

**What it is.** 0 run directories in the archive declare this experiment condition.

**What it affects.** Money, because non-free panel seats dispatch through paid
routes; and the founder's machine for the duration.

**What it decides.** Whether the current standing goal's objective is reached.

**Recommendation.** Authorise with a stated budget and name which seats may be
dispatched. The 2 free seats (`cc2`, `fable`) cost 0 and can carry a shakedown run;
paid seats need express authorisation and a committed ledger entry, which is the
standing rule and has not been waived.

## What is not blocking, stated so it cannot be assumed

| | |
|---|---|
| components built | 4 of 4, 0 absent, by execution |
| dependency B21 | DONE, COMMITTED |
| open entries on the path | 2 of 48 = 0.041667, Wilson [0.011502, 0.139757] |
| open entries off the path | 46, holding 264,074 characters |

Producer: `scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py`. Its
predicate is textual, so 2 of 48 is a **lower bound**; the 0-of-4-unbuilt figure is
not a bound, being measured by executing each component.

## The deferral that stands

The founder deferred this on 2026-11-09 and that deferral is in force. It now
governs only the enablement and the run, not the build. Nothing here asks for it to
be lifted silently.

## A correction owed in the same breath

These 2 decisions were not brought sooner because of a misjudgement of the
assistant's. Measured over 23 days of the task list's git history: 142 entries
closed at 6.17/day against 149 opened at 6.48/day, net -0.30/day, with no
significant decline in the opening rate (Spearman rho -0.172823, p 0.522133;
Mann-Kendall Z -0.540270, p 0.589011). And **159 of 183 judgeable arrivals were
defects in the project's own checking machinery**, 0.868852, Wilson [0.812276,
0.910261]. So the backlog was self-generating and working it to exhaustion was
never going to reach the goal, while the goal itself sat built behind the deferral.

Written under CDSFL note standard v1.9 (1 November 2026).
