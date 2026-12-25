# The human-in-the-loop interaction specification

Date: 9 December 2026. Ticket: `fr:3599a74cc1aa`.

## Whose specification this is

The founder's instruction of 19 October 2026, in his own words: *"Perhaps
therefore, as well as drawing up a specification for the HIL, you should draw up
an interaction specification or me, and use this in your experiments that involve
the new orchestrator?"* (*"or me"* is *"for me"*.)

His worked example of the interaction, from the same message, is the content of
this specification rather than an illustration of it: tell the orchestrator to run
the onboarding document first while skipping tools already installed locally,
explain the purpose of the experiment, name which target to use, and where no
target exists explain the nature of the experiment — in his own words, "more or less
exactly the way I interact with you now."

His stated reason for conducting this through the orchestrating assistant rather
than through the orchestrator under test: these are simulated runs. *"They are
tests, just to see if everything will work as expected."*

## What this specification is for, and the defect it closes

`bench/hil_review_trigger.py` decides WHEN a human-review stop is warranted, on
evidence rather than on a bare flag. It does not say WHAT HAPPENS when 1 fires.
Before this file, a pause produced no defined record: the run halted, and what the
human was told and asked was whatever the session happened to say. So a paused run
could not be reproduced, and 2 paused runs could not be compared.

## The 5 elements of an interaction, in his order

An interaction record is INCOMPLETE unless all 5 are present. They are his, taken
from the worked example above and kept in his sequence.

1. **ONBOARDING FIRST, SKIPPING WHAT IS ALREADY INSTALLED.** The orchestrator is
   told to run the onboarding document before anything else, and to skip any tool
   already present on the machine. Naming the skip is part of element 1: a run
   that silently re-installs is not following it.
2. **THE PURPOSE OF THE EXPERIMENT.** What this run is for, in 1 or 2 sentences a
   reader who was not present can follow.
3. **WHICH TARGET TO USE.** Named explicitly, by path or identifier.
4. **WHERE NO TARGET EXISTS, THE NATURE OF THE EXPERIMENT.** Element 3 and
   element 4 are alternatives, and exactly 1 of them applies to any run. A record
   carrying neither is incomplete; a record carrying both is ambiguous about what
   was run.
5. **THE SAME REGISTER HE USES NOW.** Plain language, no internal shorthand
   unglossed, and no assumption that the reader has the session in front of them.

## What a pause must emit

When `assess()` returns a verdict that warrants a stop, the run emits an
interaction record carrying: the verdict and its reason, the round it fired at, and
the 5 elements above with the value supplied for each. An element with no value is
recorded as MISSING by name rather than omitted, because an omitted element and a
satisfied one must never look the same — which is this project's house defect.

## What this specification does NOT do

It does not decide when to pause; that is `assess()` and its evidence. It does not
authorise a pause: the facility has been off in every shipped configuration and 0
archived runs have ever paused. And it does not claim to be ratified — it is drawn
from his worked example and he should read it before a run uses it, which is the
1 caveat recorded against `fr:3599a74cc1aa`.

Written under CDSFL note standard v2.0 (26 November 2026).
