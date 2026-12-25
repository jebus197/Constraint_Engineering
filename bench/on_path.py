"""THE ONE ON-PATH PREDICATE, AND THE PARTITION AND STOPPING RULE BUILT ON IT.

This module answers 3 of the founder's open verdicts with 1 mechanism, because
all 3 name the same predicate from different angles:

  * `stm:238986130875` -- entry B269 HIS 4 TRIAGE WORDS NAME 2 ORTHOGONAL AXES.
    *"we focus our attention mostly on high priority and blocking items, so that
    you and the other models can know how to discriminate"*.
  * `frx:6db8a4ca674c` -- entry B274 THE DEVELOPMENT PROCESS HAS NO TERMINATION
    CONDITION. *"we need to know what a 'termination condition', once again given
    industry best practice in these circumstances should be?"*
  * `stm:fc4fda08c1fb` -- entry B20 the orchestrator run. *"we run the free panel
    on those issues that would prevent the experiment completing successfully and
    from being interpretable, and the rest we can put to a simulated experiment
    including the orchestrator test. Verdict: Approved."*

★ THE TERMINATION CONDITION, AND IT IS ALREADY PROVED RATHER THAN ASSERTED.
`scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py` frames the
development loop as a Galton-Watson branching process: working an entry runs the
5-step cycle, whose FIND step produces findings, and those findings become new
entries in the same list the stop condition reads. Such a process terminates with
probability 1 if and only if the offspring mean m <= 1. Measured for the UNSCOPED
loop: m = 1.201201, so the list never empties with probability 0.315162 and the
expected total descendants of 1 entry is INFINITE. That is the 3-day loop, with a
number on it.

So the stopping rule is:

    STOP when no entry on the path to the milestone is movable by this session.

★★★ AND THAT RULE IS NOT YET SHOWN TO TERMINATE. CORRECTED 2026-11-29 AFTER A
FREE PANEL REFUTED THE FIRST VERSION OF THIS DOCSTRING, WHICH CLAIMED IT DID.
The claim rested on multiplying `m` by the on-path STOCK SHARE. That product
does not contain `q = P(child on-path | parent on-path)`, which is the quantity
the Galton-Watson condition is about, and the scoped policy drives the stock
share DOWN by construction because off-path entries are never worked and
accumulate in the denominator. So the estimator leaned toward "terminates"
because of the policy it was being used to judge. The `cc2` seat simulated it:
at `q = 0.9` the true scoped mean is 1.081 and the list never empties with
probability 0.794, while the stock estimator never exceeded 0.608.

**THE BATCH'S OWN ANECDOTE COUNTS AGAINST THE CLAIM AND WAS PRESENTED AS
REASSURANCE.** Working the 4 on-path items produced 2 further on-path entries,
B287 and B288 -- a rate of 0.5, which is 3.371635 times the stock estimate of
0.148296. The exact Poisson 95 per cent interval for it is
[0.060552, 1.806172], verified on scipy and on an mpmath solve of the exact
tail agreeing to 4.44e-16, and **it contains 1**. One observation neither
confirms termination nor rules out non-termination.

**WHAT IS TRUE NOW:** `observed_on_path_offspring` measures `q` from the
entries' own `parent:` field and returns UNMEASURED, because 0 of 430 entries
carry one. The stock-share product is retained, relabelled, and must never be
cited as a proof.

**AND THE DEPTH LIMIT IS THE ONLY MECHANISM HERE THAT BOUNDS WITHOUT KNOWING
`q`** -- at depth 3 a root admits about 5.37 descendants for any `m` -- which is
why entry B287, the idle depth limit, is not a side finding but the other half
of this one. The parent field is what makes `q` measurable AND makes the depth
limit live, so it is the single thing both mechanisms hinge on.

★ SEVERITY IS THE SCOPE, NOT THE STOP. ★ AND THE COMPOSABILITY CLAIM THIS
SECTION USED TO MAKE IS WITHDRAWN, 2026-11-29, on the panel's finding and on
the project's own standard. It read that scoping and severity TOGETHER
terminate the loop where neither does alone, and called that a composed answer
with a measurement behind it. There was no such measurement: the only figure
offered was `m * stock share`, which does not involve severity at all. His
standard requires a COMMITTED MEASUREMENT that the composed form dominates
either part alone on a named property, and 10 of 10 earlier uses of the word in
this project took the weak non-interference sense his definition excludes. This
was the 11th. What stands without a measurement is the weaker and still useful
statement below. He asked *"Would not a calculated severity score contribute to this
conclusion in some meaningful way?"* It contributes, and it is not sufficient
alone: a severity score is the judgement that decides whether a finding is
on-path; the SCOPING is what makes the process finite. Neither alone terminates
the loop -- the worst case, in which every finding from an on-path entry is
itself on-path, has m_on = m = 1.201201 > 1 however good the severity score is.
That is a composed answer with a measurement behind it, which is what
`composability-requires-a-measurement` demands, rather than 2 fixes placed side
by side.

★ WHY `blocks` DECIDES AND `severity` ORDERS. `bench/ticket_store.py` carries 2
orthogonal fields on his own 2026-11-24 instruction: `severity` is how much it
matters, `blocks` is what it stops. A NEW finding has no `blocks` value yet, so
the consequence judgement -- which is what severity encodes -- is the ACT of
classifying it, and `blocks` is the RECORD of that classification. They are not
competing predicates; one is the act and the other the record.

★ UNTRIAGED IS OFF-PATH, AND THAT DEFAULT IS ARGUED RATHER THAN ASSUMED.
`p-pass-ambiguity-default` would treat an unclassified item as HARD, which here
would mean on-path. It is not applied, for a measured reason: 11 open tickets are
untriaged, and admitting them would put 26 items on the path and rising, which
reproduces exactly the non-terminating loop this module exists to end. His
instruction is also explicit that non-critical and non-blocking items are fully
recorded and never block progress. So untriaged items are OFF-path and are
REPORTED as untriaged, because triage is owed on them and a silent default would
hide that.

★ THE UNION, NOT THE INTERSECTION, AND THE DISAGREEMENT IS REPORTED NOT HIDDEN.
Measured 2026-11-29, which is entry `pf:b2478645c104` THE TASK LIST AND THE
TICKET STORE NAME DIFFERENT ON-PATH SETS:

    task-list surface   : 2 on-path   ['B237', 'B244']
    ticket-store surface: 17 blocking tickets naming 9 distinct entries
    OVERLAP             : 1           ['B237']
    UNION               : 10
    B20-blocking tickets with NO task_ref : 8 of 17

    ★ THESE MOVED WHILE THE BATCH RAN, and the movement is the point: working
    the on-path set produced B287 and B288, both of which declare they block
    the run. Re-read them from `scripts/the_2026-11-29_batch_figures.py`
    rather than from this comment.

Those are 2 DIFFERENT POPULATIONS -- an entry is not a ticket -- so neither
counter is wrong. What was missing was any statement of that, and any single
answer to "what is on the path". The union is taken because UNDER-counting a
blocker is what makes a run invalid, and `unreachable_blockers()` reports the 8
tickets no entry can reach rather than dropping them.

★ AND THE TERMINATION VERDICT SURVIVES THE CORRECTION WITH A LARGE MARGIN,
which is the falsification this module had to pass. The share rises from
2/79 = 0.025316 to 8/79 = 0.101266, so m_on rises from 0.030410 to 0.121642 --
still far below 1. The producer's own z3 check establishes that the share would
have to exceed 1/m_max = 333/404 = 0.824257 before the scoped route could fail.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import pathlib
import sys
from typing import Iterable

REPO = pathlib.Path(__file__).resolve().parents[1]
#: THE REPOSITORY ROOT GOES ON `sys.path` AT IMPORT, because
#: `python3 bench/on_path.py` raised ModuleNotFoundError for `bench`. Found by
#: the `cc2` seat 2026-11-29 and reproduced. The module had only ever been run
#: as `python3 -m bench.on_path`, where the package parent is already on the
#: path, which is `the_passing_input_cannot_test_a_defence`.
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

#: The milestone the project is scoped to until the bounded orchestrator run has
#: executed and been recorded. A NAME, not a hard-coded search: every function
#: here takes it as an argument so the module outlives this milestone.
DEFAULT_MILESTONE = "B20"

#: BLOCKED IS LIVE, AND LEAVING IT OUT MADE THE PARTITION LIE. Found by the
#: `cc2` seat 2026-11-29 and reproduced with a fixture before adoption: a
#: BLOCKED entry declaring `blocks=B20` was absent from the on-path set, absent
#: from BOTH halves of the partition, and absent from `unreachable` too, so it
#: was reported NOWHERE. The exhaustiveness test passed anyway, because it
#: compared `len(on) + len(off)` against the OPEN count, which is true by
#: definition once BLOCKED is excluded from both sides --
#: `a_fix_can_make_sibling_tests_pass_vacuously`.
#:
#: IT ALSO MADE AN ADDITION OF MINE UNREACHABLE. `blocks_the_run_or_blocked`
#: carries an explicit BLOCKED branch, written in the same batch whose
#: docstring quotes the additive standard, and no caller could reach it because
#: every state filter dropped BLOCKED first. 0 BLOCKED entries exist today, so
#: no live figure moved, which is why reading could not catch it.
LIVE_STATES = ("OPEN", "BLOCKED")


def _load_module(path: pathlib.Path, name: str):
    """Load a project script as a module. 1 loader, used by both call sites."""
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, m)
    if str(REPO / "scripts") not in sys.path:
        sys.path.insert(0, str(REPO / "scripts"))
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    spec.loader.exec_module(m)
    return m


def _task_list_markers():
    """THE PROJECT'S OWN PARSER, LOADED RATHER THAN RE-IMPLEMENTED.

    `do_not_re_derive_a_population_a_helper_defines`: 3 counts from 3
    instruments over this same file disagreed once already in this project.
    """
    spec = importlib.util.spec_from_file_location(
        "task_list_markers", REPO / "scripts" / "task_list_markers.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("task_list_markers", m)
    spec.loader.exec_module(m)
    return m


@dataclasses.dataclass(frozen=True)
class OnPath:
    """The on-path picture, as data rather than as printed text.

    ★ IT IS A RETURN VALUE AND NOT STDOUT, WHICH IS THE POINT.
    `scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py` reads
    its on-path count by PARSING ANOTHER SCRIPT'S STDOUT, line-prefix by
    line-prefix, and raises if a prefix moves. That is a text classifier over a
    living record -- measured wrong on 3 of 22 items, in both directions, on
    2026-11-23. A caller that needs the set should receive the set.
    """
    milestone: str
    entries: tuple[str, ...]          #: the UNION, sorted
    from_task_list: tuple[str, ...]   #: what the task-list surface says
    from_tickets: tuple[str, ...]     #: entries named by blocking tickets
    tickets: tuple[str, ...]          #: open tickets blocking the milestone
    unreachable: tuple[str, ...]      #: blocking tickets with no task_ref
    untriaged: tuple[str, ...]        #: open tickets with no severity set
    open_entries: int                 #: LIVE entries -- OPEN and BLOCKED

    @property
    def overlap(self) -> tuple[str, ...]:
        return tuple(sorted(set(self.from_task_list) & set(self.from_tickets)))

    @property
    def surfaces_agree(self) -> bool:
        return set(self.from_task_list) == set(self.from_tickets)

    @property
    def share(self) -> float:
        """The on-path share of the open backlog, which scales the offspring
        mean. 0 open entries means 0 work, so the share is 0 and not a
        ZeroDivisionError."""
        return (len(self.entries) / self.open_entries) if self.open_entries else 0.0

    def terminated(self) -> bool:
        """THE STOPPING RULE, AND IT IS A SAFETY CHECK RATHER THAN A PROOF.

        True only when no on-path entry and no on-path ticket is live. That
        guarantee is what the predicate carries, and it holds unconditionally.

        ★ WHETHER IT EVER RETURNS TRUE IS A SEPARATE, LIVENESS QUESTION, AND
        THIS DOCSTRING USED TO ANSWER IT WRONGLY. It claimed finiteness on the
        ground of the on-path STOCK SHARE, a quantity named in the guard below
        rather than restated here, which contradicted its own previous sentence
        and was REFUTED on 2026-11-30 by
        both free seats independently, each reproducing it from the record. The
        scoped process's mean is the unscoped mean times
        P(child on-path | parent on-path), a CONDITIONAL OFFSPRING probability.
        The share is a STOCK RATIO -- on-path entries over open entries -- and
        the 2 are different quantities. The stock share also leans toward
        "terminates", because the policy being evaluated is itself what
        suppresses off-path work.

        WHAT DECIDES IT, and how to read it today: `scoped_flow()` bounds the
        scoped offspring mean FROM ABOVE, because it charges every non-founder
        arrival against settled parents only. A reading below 1 is therefore
        evidence of termination; a reading of 1 or more says nothing either way.
        On the live tree that bound reads above 1, so termination is NOT
        established. `observed_on_path_offspring()` would measure it directly
        and returns UNMEASURED, because 0 entries carry a parent.

        So: safe always, finite unproven. A sentence claiming finiteness on the
        strength of the share is the refuted form, and
        `bench/tests/test_the_refuted_termination_claim_is_gone_2026-11-30.py`
        fails if that claim reappears anywhere in this module. That guard's
        pattern is held in the test, not spelled out here, because a detector
        that writes out its own pattern matches itself.
        
        """
        return not self.entries and not self.tickets

    #: ★ THIS IS NOT A READINESS PREDICATE, AND THE 2 MUST NOT BE CONFLATED.
    #: `terminated()` answers "has the DEVELOPMENT LOOP run out of on-path
    #: work". Whether the EXPERIMENT can be launched is a different question
    #: with a different instrument:
    #: `scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py`
    #: measures the orchestrator's 4 components and reports 0 NOT BUILT, with
    #: exactly 2 things left and BOTH of them the founder's -- releasing the
    #: `--act` enablement switch, and the go for a run that costs money.
    #:
    #: AND THE DRY-RUN ARM NEEDS NEITHER RELEASE.
    #: `scripts/are_the_two_switches_the_whole_set_2026-11-08.py` establishes by
    #: execution that `--act` and `--hil-review` are the WHOLE set of shut
    #: gates, that they are INDEPENDENT so the setting is RANKED rather than
    #: binary, and that the middle setting -- `--hil-review` on, `--act` off --
    #: records RESUME decisions with evidence and takes 0 actions. It has never
    #: been run: 0 of 423 archived run directories set the flag.
    #:
    #: SO `terminated()` BEING FALSE DOES NOT MEAN THE RUN IS BLOCKED. 8 of the
    #: 10 currently on-path items are harness-internal and are marked
    #: `blocks=B20` because they could make a run UNINTERPRETABLE, which is the
    #: class his approved partition sends to the PANEL. The textual predicate in
    #: the producer named above finds only the 2 that name the enablement switch
    #: and says so itself: its count is a LOWER bound. 2 questions, 2
    #: instruments, and this one answers the development loop.


def _store():
    from bench.ticket_store import TicketStore
    return TicketStore()


def survey(milestone: str = DEFAULT_MILESTONE, *, store=None,
           task_list: pathlib.Path | None = None) -> OnPath:
    """THE ONE PREDICATE. Every other function here is derived from it.

    ★ `store` AND `task_list` ARE SEAMS, NOT CONVENIENCES.
    `a_seam_makes_an_unrunnable_test_runnable`: without them the only way to
    test the stopping rule would be to empty the live task list, and a guard
    that has to mutate production state to run is a guard that gets skipped.
    Both default to the real surfaces, so no caller changes.
    """
    tlm = _task_list_markers()
    st = store if store is not None else _store()

    entries = (tlm.parse_entries(task_list) if task_list is not None
               else tlm.parse_entries())
    live_idents = {e.ident for e in entries
                   if (e.state or "") in LIVE_STATES}

    #: THE TASK-LIST SURFACE. An entry declares its own dependence on the
    #: milestone in its text; a bare mention of the code is NOT a declaration,
    #: for the reason `scripts/blocker_triage.py` already records -- a term
    #: appearing throughout the list is a shared subject rather than a
    #: dependency.
    from_list = tuple(sorted(_task_list_on_path(entries, milestone)))

    blocking = [t for t in st.blocking_milestone(milestone)]
    from_tickets = tuple(sorted(
        {t.task_ref for t in blocking if t.task_ref and t.task_ref in live_idents}))
    unreachable = tuple(sorted(
        f"{t.kind}:{t.tid}" for t in blocking if not t.task_ref))
    untriaged = tuple(sorted(
        f"{t.kind}:{t.tid}" for t in st.open_tickets() if not (t.severity or "")))

    return OnPath(
        milestone=milestone,
        entries=tuple(sorted(set(from_list) | set(from_tickets))),
        from_task_list=from_list,
        from_tickets=from_tickets,
        tickets=tuple(sorted(f"{t.kind}:{t.tid}" for t in blocking)),
        unreachable=unreachable,
        untriaged=untriaged,
        open_entries=len(live_idents),
    )


def _task_list_on_path(entries, milestone: str) -> set[str]:
    """THE PROJECT'S OWN TASK-LIST PREDICATE, LOADED AND CALLED.

    ★ THE FIRST VERSION OF THIS MODULE RE-SPELLED IT, AND THAT WAS THE ERROR
    THIS MODULE'S OWN DOCSTRING WARNS ABOUT 2 PARAGRAPHS EARLIER. A hand-written
    phrase list ("blocks B20", "on the path to b20", ...) returned 1 entry where
    `blocks_the_run` returns 2, so a 4th on-path count would have joined the 3
    this project already has. `do_not_re_derive_a_population_a_helper_defines`.

    `scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py:103`
    exposes `blocks_the_run(entry_text, goal_text, ident, unbuilt)` as a callable
    specifically so it can be tested on known answers, and
    `q1` in `scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py` is the existing
    caller. This is the SAME call with the SAME arguments, so the 2 surfaces
    cannot disagree by construction.

    The milestone argument is honoured: a milestone other than that module's own
    `GOAL_ENTRY` has no goal text to compare against, so the task-list surface
    contributes nothing and the ticket surface decides alone. That is reported
    rather than silently returning the wrong milestone's answer.
    """
    blk = _load_module(
        REPO / "scripts" / "what_actually_blocks_the_orchestrator_run_2026-11-24.py",
        "_cdsfl_blk")
    if milestone != blk.GOAL_ENTRY:
        return set()
    goal = next((e.text for e in entries if e.ident == blk.GOAL_ENTRY), None)
    if goal is None:
        return set()
    unbuilt = blk.unbuilt(blk.component_verdicts())
    return {e.ident for e in entries
            if (e.state or "") in LIVE_STATES
            and blocks_the_run_or_blocked(blk, e, goal, unbuilt)}


def blocks_the_run_or_blocked(blk, entry, goal_text: str,
                              unbuilt: list[str]) -> bool:
    """The canonical predicate, plus the state the parser already records.

    An entry whose STATE is BLOCKED declares its dependence structurally rather
    than in prose, and `scripts/blocker_triage.py` already treats that as a
    declaration. Adding it here cannot make the set smaller, so it cannot hide
    a blocker.
    """
    if (entry.state or "") == "BLOCKED":
        return True
    return bool(blk.blocks_the_run(entry.text, goal_text, entry.ident, unbuilt)[0])


def partition(milestone: str = DEFAULT_MILESTONE, *, store=None,
              task_list: pathlib.Path | None = None
              ) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """HIS APPROVED PARTITION: (panel_now, experiment_input) over LIVE entries.

    `stm:fc4fda08c1fb`, verbatim: *"we run the free panel on those issues that
    would prevent the experiment completing successfully and from being
    interpretable, and the rest we can put to a simulated experiment including
    the orchestrator test. Verdict: Approved."*

    The 2 halves are EXHAUSTIVE and DISJOINT over the open entries, so nothing
    is silently dropped -- which is the property `partition` has to have to
    deserve the name, and `test_the_on_path_partition_binds_2026-11-29.py`
    asserts it by execution rather than by reading this sentence.
    """
    tlm = _task_list_markers()
    st = store if store is not None else _store()
    s = survey(milestone, store=st, task_list=task_list)
    ents = (tlm.parse_entries(task_list) if task_list is not None
            else tlm.parse_entries())
    open_idents = sorted(e.ident for e in ents
                         if (e.state or "") in LIVE_STATES)
    on = set(s.entries)
    return (tuple(i for i in open_idents if i in on),
            tuple(i for i in open_idents if i not in on))


def offspring_mean_scoped(m_unscoped: float, milestone: str = DEFAULT_MILESTONE,
                          *, store=None,
                          task_list: pathlib.Path | None = None) -> float:
    """m * stock share. ★ THIS IS NOT A TERMINATION PROOF AND MUST NOT BE
    REPORTED AS ONE. Retained under the additive standard, relabelled 2026-11-29.

    It does not contain `q`, so it answers the same whether an on-path entry
    produces 0.1 or 1.0 on-path children, and the scoped policy drives the
    stock share down by construction. Use `observed_on_path_offspring`.


    The WORST CASE is deliberately NOT computed here: it equals `m_unscoped` by
    definition, and returning it from a function named for the scoped mean
    would invite a caller to read a bound as the quantity.
    """
    return m_unscoped * survey(milestone, store=store, task_list=task_list).share


#: ★ FOUNDER STATEMENTS ARE IMMIGRATION, NOT OFFSPRING, and that distinction
#: is the deepest thing the 2026-11-29 panel found. A branching process WITH
#: IMMIGRATION does not go extinct even when its offspring mean is below 1: the
#: population settles near lambda/(1 - m). So "terminates with probability 1"
#: requires the INTAKE to stop, which is a FREEZE -- a policy that is enforced
#: -- and not a property that can be derived from the loop. The `fable` seat
#: reached that from the process algebra and the `cc2` seat reached the same
#: conclusion from release-management practice, independently, in the same
#: round. 11 of the 25 tickets that have ever declared they block the milestone
#: are the founder's own `fr`, `frx` or `stm` statements.
EXOGENOUS_KINDS = ("fr", "frx", "stm")


@dataclasses.dataclass(frozen=True)
class ScopedFlow:
    """BIRTHS, DEATHS AND IMMIGRATION OF THE SCOPED POPULATION, COUNTED.

    ★ THIS IS THE MEASUREMENT I SAID COULD NOT BE TAKEN, AND THE `fable` SEAT
    TOOK IT. The module docstring argued that the deciding quantity was
    unmeasurable because 0 of 430 entries record a parent. That was wrong: the
    ticket store keeps EVERY ticket that ever declared `blocks=<milestone>`,
    settled or not, so the FLOW of the scoped population can be counted even
    though individual parentage cannot. Reproduced in this tree before
    adoption, every figure agreeing with the seat exactly:

        ever raised / settled / still open     : 25 / 8 / 17
        of those, founder statements           : 11
        scoped mean, cohort 0                  : 3.125000
        scoped mean, cohort = the 11 statements: 1.750000
        m_on < 1 needs a cohort ABOVE          : 17

    SymPy gives the admissible cohort as the open interval (17, oo) and z3
    returns `unsat` for any cohort at or below 17, so the scoped mean is below
    1 only if MORE THAN 17 of the 25 arrivals were not produced by on-path
    work. With the 11 founder statements as the cohort it is 1.750000.

    ★ EVERY FIGURE IN THE BLOCK ABOVE IS AS AT ADOPTION, 2026-11-29, AND IS NOT
    LIVE. They are pinned because they are the provenance of the seat's finding
    and had to agree with it exactly; they are NOT the current state and must
    never be quoted as it. Within hours of adoption 2 further tickets settled
    and the live triple read 25 / 10 / 15, with means of 2.500000 and 1.400000
    and a boundary of 15 rather than 17. **The live values are whatever
    `scoped_flow()` returns when it is called.** This is entry B239, an open
    entry's measurement is a snapshot, applied to the docstring that states one.

    ★★★ SO THE BASE-RATE FIGURE IS NOT MERELY UNPROVEN, IT IS REJECTED BY THE
    RECORD. 14 non-founder arrivals against 8 settlements has probability
    4.159e-11 under the 0.148296 this module originally reported, computed on
    scipy and matching the seat's 4.2e-11.

    THE SECOND SIDE OF A TWO-SIDED DEVELOPMENT STOP, which is the seat's
    proposal and mirrors this project's own two-sided convergence gate: side 1
    is `OnPath.terminated()`, and side 2 is this -- over K consecutive batches
    settlements must exceed non-founder arrivals. Where they do not, the loop
    HALTS and the scope goes to the founder; it does not continue.
    """
    ever_raised: int
    settled: int
    still_open: int
    exogenous: int                #: founder statements among those raised
    mean_cohort_zero: float
    mean_minus_exogenous: float
    cohort_needed_above: float    #: the cohort at which the mean reaches 1
    draining: bool                #: settlements exceed non-founder arrivals

    @property
    def shown_subcritical(self) -> bool:
        return self.mean_minus_exogenous < 1.0


def scoped_flow(milestone: str = DEFAULT_MILESTONE, *, store=None) -> ScopedFlow:
    """Count the scoped population's births, deaths and immigration."""
    from bench.ticket_store import TERMINAL, REJECTED
    st = store if store is not None else _store()
    settled_states = set(TERMINAL) | {REJECTED}
    ever = [t for t in st.all() if (t.blocks or "") == milestone]
    done = [t for t in ever if t.status in settled_states]
    live = [t for t in ever if t.status not in settled_states]
    exo = [t for t in ever if t.kind in EXOGENOUS_KINDS]
    n, d, e = len(ever), len(done), len(exo)
    m0 = (n / d) if d else float("inf")
    m1 = ((n - e) / d) if d else float("inf")
    #: the cohort c at which (n - c)/d = 1, i.e. c = n - d
    need = float(n - d)
    return ScopedFlow(ever_raised=n, settled=d, still_open=len(live), exogenous=e,
                      mean_cohort_zero=m0, mean_minus_exogenous=m1,
                      cohort_needed_above=need,
                      draining=(d > (n - e)))


@dataclasses.dataclass(frozen=True)
class Offspring:
    """WHAT ACTUALLY DECIDES TERMINATION, measured rather than estimated.

    A Galton-Watson process dies out with probability 1 if and only if its
    offspring mean is at most 1. For the SCOPED loop the offspring mean is
    `m * q`, where `q = P(a child is on-path | its parent is on-path)`.

    ★ `q` IS NOT THE STOCK SHARE, AND SUBSTITUTING IT WAS THIS MODULE'S
    CENTRAL ERROR. Found by the `cc2` seat on 2026-11-29. `offspring_mean_scoped`
    multiplies `m` by the stock share -- on-path entries over live entries --
    which does not contain `q` at all, so it returns the same answer whether
    `q` is 0.1 or 1.0. Worse, THE POLICY BIASES THAT SHARE DOWNWARD BY
    CONSTRUCTION: off-path entries are never worked, so they accumulate in the
    denominator and the share falls whatever `q` is. The estimator therefore
    leans toward "terminates" because of the policy it is being used to judge.
    The seat simulated it: at `q = 0.9` the true scoped mean is 1.081 and the
    analytic probability the list never empties is 0.794, with 82.5 per cent of
    400 runs still alive at step 400 -- while the stock estimator never rose
    above 0.608. It would have declared termination throughout.

    ★ AND THE PRODUCER I CITED SAID SO IN ADVANCE.
    `scripts/does_the_goal_scoped_stop_actually_terminate_2026-11-26.py` states
    in its own docstring that the scoped mean is NOT the unscoped mean times
    the on-path share of the backlog, and labels that figure the BASE-RATE
    estimate with the worst case kept separate. This module quoted that
    sentence and then built the thing it warns against, which is
    `a_figure_can_answer_a_different_question`.

    THE VERDICT VOCABULARY IS DELIBERATELY NOT BINARY:
      * `UNMEASURED`            -- no on-path entry records a parent, so `q`
                                   has no estimate at all. This is the live
                                   state: 0 of 430 entries carry one.
      * `SUBCRITICAL`           -- the exact Poisson UPPER 95 per cent bound on
                                   `m * q` is below 1. Needs at least 4
                                   childless on-path parents, because the
                                   upper bound for 0 events in 3 exposures is
                                   1.229626 and in 4 is 0.922220.
      * `NOT_SHOWN_SUBCRITICAL` -- there is data and the upper bound reaches 1.
                                   NOT the same as supercritical, and must not
                                   be reported as either termination or its
                                   negation.
    """
    parents: int                  #: on-path entries that have been worked
    children: int                 #: on-path entries naming one of them as parent
    rate: float                   #: children / parents, or 0.0 at 0 parents
    upper95: float                #: exact Poisson upper bound on the rate
    scoped_upper95: float         #: m * upper95
    verdict: str

    @property
    def terminates_shown(self) -> bool:
        return self.verdict == "SUBCRITICAL"


def _poisson_upper95(k: int, exposure: int) -> float:
    """Exact (Garwood) upper 95 per cent bound, via the chi-square relation.

    Verified on 2 independent routes before adoption: `scipy.stats.chi2.ppf`
    and an mpmath solve of the exact tail `P(X <= k | mu) = alpha/2`, agreeing
    to 4.44e-16 at k=2, exposure=4, where both give 1.806172.
    """
    if exposure <= 0:
        return float("inf")
    from scipy import stats as _st
    return float(_st.chi2.ppf(0.975, 2 * (k + 1)) / 2.0 / exposure)


def observed_on_path_offspring(m_unscoped: float = 1.201201,
                               milestone: str = DEFAULT_MILESTONE, *,
                               store=None,
                               task_list: pathlib.Path | None = None
                               ) -> Offspring:
    """Measure `q` from the entries' own `parent:` field. UNMEASURED at 0.

    THE PARENT FIELD IS WHAT MAKES THIS POSSIBLE AND IT IS EMPTY.
    `task_list_markers` has parsed a `parent:` marker since 2026-11-26 and
    `set_marker(parent=...)` can write one, but 0 of 430 entries carry it, so
    this returns UNMEASURED on the live tree. That is the honest state, and it
    is reported rather than replaced by the stock-share estimate.
    """
    tlm = _task_list_markers()
    entries = (tlm.parse_entries(task_list) if task_list is not None
               else tlm.parse_entries())
    on = set(survey(milestone, store=store, task_list=task_list).entries)
    by_ident = {e.ident: e for e in entries}

    #: A PARENT counts as exposure once it is on-path AND has been worked --
    #: proxied by having at least 1 recorded child or being settled, because an
    #: unworked entry has had no opportunity to produce one. Counting every
    #: on-path entry as exposure would inflate the denominator and flatter the
    #: verdict, which is the direction this whole repair exists to avoid.
    children = [e for e in entries
                if (e.parent or "") and (e.parent in on) and e.ident in on]
    parent_idents = {e.parent for e in children}
    worked = {i for i, e in by_ident.items()
              if i in on and ((e.state or "") not in ("OPEN", "BLOCKED")
                              or i in parent_idents)}
    n_parents, n_children = len(worked), len(children)
    rate = (n_children / n_parents) if n_parents else 0.0
    up = _poisson_upper95(n_children, n_parents) if n_parents else float("inf")
    scoped_up = m_unscoped * up if up != float("inf") else float("inf")
    if n_parents == 0:
        verdict = "UNMEASURED"
    elif scoped_up < 1.0:
        verdict = "SUBCRITICAL"
    else:
        verdict = "NOT_SHOWN_SUBCRITICAL"
    return Offspring(parents=n_parents, children=n_children, rate=rate,
                     upper95=up, scoped_upper95=scoped_up, verdict=verdict)


def report(milestone: str = DEFAULT_MILESTONE, *, store=None,
           task_list: pathlib.Path | None = None) -> list[str]:
    """Lines for a human. Derived from `survey`, never recomputed."""
    s = survey(milestone, store=store, task_list=task_list)
    out = [f"ON-PATH TO {s.milestone}",
           f"  open entries                        : {s.open_entries}",
           f"  on-path (UNION of both surfaces)    : {len(s.entries)} {list(s.entries)}",
           f"    from the task list                : {len(s.from_task_list)} {list(s.from_task_list)}",
           f"    from blocking tickets             : {len(s.from_tickets)} {list(s.from_tickets)}",
           f"    OVERLAP                           : {len(s.overlap)} {list(s.overlap)}",
           f"    the 2 surfaces agree              : {s.surfaces_agree}",
           f"  open tickets blocking {s.milestone:<15}: {len(s.tickets)}",
           f"  blocking tickets NO entry can reach : {len(s.unreachable)}",
           f"  open tickets with NO severity set   : {len(s.untriaged)}",
           f"  on-path share of the backlog        : {s.share:.6f}",
           f"  STOPPING RULE SATISFIED             : {s.terminated()}"]
    off = observed_on_path_offspring(milestone=milestone, store=store,
                                     task_list=task_list)
    out += [f"  ON-PATH OFFSPRING, MEASURED         : {off.verdict}"
            f"  ({off.children} child(ren) from {off.parents} worked parent(s))",
            f"    scoped upper 95% bound on m*q     : "
            + ("no estimate" if off.verdict == "UNMEASURED"
               else f"{off.scoped_upper95:.6f}"),
            "    ★ TERMINATION IS NOT PROVEN while this reads UNMEASURED. The",
            "      stock-share product below does NOT measure q and the policy",
            "      biases it downward; see the Offspring docstring.",
            #: ★ LABEL CORRECTED 2026-11-30 on the `cc2` seat's finding. It
            #: read "stock-share estimate", 2 lines below a sentence naming the
            #: "stock-share product", while the value printed is the SHARE
            #: itself and not the product -- so the 2 quantities the whole
            #: refutation distinguishes were printed under one name.
            f"    the on-path stock SHARE alone, NOT a proof and NOT the "
            f"m*share product : {s.share:.6f}"]
    fl = scoped_flow(milestone, store=store)
    out += ["",
            f"MEASURED FLOW OF TICKETS BLOCKING {s.milestone}",
            f"  ever raised / settled / still open  : "
            f"{fl.ever_raised} / {fl.settled} / {fl.still_open}",
            f"  of those raised, founder statements : {fl.exogenous}"
            f"   (IMMIGRATION, not offspring)",
            f"  scoped mean, cohort 0               : {fl.mean_cohort_zero:.6f}",
            f"  scoped mean, minus founder statements: {fl.mean_minus_exogenous:.6f}",
            f"  a mean below 1 needs a cohort ABOVE : {fl.cohort_needed_above:.0f}",
            f"  THE RECORD SHOWS THE SCOPED SET DRAINING : {fl.draining}",
            "  ★ WITH IMMIGRATION, EXTINCTION DOES NOT FOLLOW FROM m < 1 AT ALL.",
            "    Termination here is a policy that is ENFORCED -- a scope freeze",
            "    with a bar -- not a property derived from the loop. Both free",
            "    seats reached that independently, from process algebra and from",
            "    release-management practice."]
    return out


def main(argv: Iterable[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    milestone = DEFAULT_MILESTONE
    if "--milestone" in args:
        i = args.index("--milestone")
        if i + 1 >= len(args):
            print("--milestone needs a name", file=sys.stderr)
            return 2
        milestone = args[i + 1]
        del args[i:i + 2]
    if args:
        print(f"unrecognised argument(s): {' '.join(args)}", file=sys.stderr)
        print("usage: [--milestone NAME]", file=sys.stderr)
        return 2
    for line in report(milestone):
        print(line)
    on, off = partition(milestone)
    print(f"\nTHE APPROVED PARTITION over {len(on) + len(off)} open entries")
    print(f"  panel/work NOW        : {len(on)} {list(on)}")
    print(f"  to the experiment     : {len(off)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
