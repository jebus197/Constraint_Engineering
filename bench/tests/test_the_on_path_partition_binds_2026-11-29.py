"""THE ON-PATH PREDICATE, THE APPROVED PARTITION AND THE STOPPING RULE.

Guards `bench/on_path.py`, which answers 3 of his open verdicts with 1
mechanism: `stm:238986130875` (focus on blocking and high-severity items),
`frx:6db8a4ca674c` (define and implement a termination condition) and
`stm:fc4fda08c1fb` (his approved partition -- panel on what would stop the
experiment, experiment on the rest).

★ EVERY TEST HERE CALLS THE MODULE. None reads its source text.
`execute-do-not-grep`: 4 defects in this project have been found by executing 2
forms against each other and 0 by reading, and the first version of `on_path.py`
RE-SPELLED the task-list predicate instead of loading it -- returning 1 entry
where the canonical predicate returns 2 -- which no text assertion would have
caught.
"""
from __future__ import annotations

import json
import pathlib

import pytest

from bench import on_path
from bench.ticket_store import TicketStore

REPO = pathlib.Path(__file__).resolve().parents[2]

#: A minimal master list. The goal entry must be present, because the canonical
#: predicate compares each entry's text against the GOAL ENTRY'S text.
MINI = """# scratch

**B20** The orchestrator run.
<!-- task: B20 | state: OPEN | status: PROPOSED -->

**Z1** A settled thing.
<!-- task: Z1 | state: DONE | status: COMMITTED | evidence: bench/tests/test_the_on_path_partition_binds_2026-11-29.py -->
"""


@pytest.fixture()
def mini_list(tmp_path) -> pathlib.Path:
    p = tmp_path / "MINI_TASK_LIST.md"
    p.write_text(MINI, encoding="utf-8")
    return p


@pytest.fixture()
def empty_store(tmp_path) -> TicketStore:
    return TicketStore(tmp_path / "tickets.jsonl")


@pytest.fixture()
def occupied_list(tmp_path) -> pathlib.Path:
    """2 open entries, and the first of them says that the run still waits for it."""
    p = tmp_path / "OCCUPIED_TASK_LIST.md"
    p.write_text(MINI.replace("The orchestrator run.", "The orchestrator run, before its ENABLEMENT.")
                 + "\n**B7** Some other work.\n<!-- task: B7 | state: OPEN | status: PROPOSED -->\n",
                 encoding="utf-8")
    return p


class TestThePartitionIsAPartition:
    """The name claims exhaustive and disjoint. That is asserted, not trusted."""

    def test_the_two_halves_are_disjoint_and_cover_every_open_entry(self):
        on, off = on_path.partition()
        assert set(on) & set(off) == set(), "an entry is in both halves"
        s = on_path.survey()
        assert len(on) + len(off) == s.open_entries, (
            f"{len(on)} + {len(off)} != {s.open_entries} open entries, so the "
            f"partition drops or duplicates work")

    def test_the_on_half_is_exactly_the_survey_set(self):
        on, _off = on_path.partition()
        assert set(on) == set(on_path.survey().entries)

    def test_nothing_is_dropped_on_an_injected_list(self, mini_list, empty_store):
        on, off = on_path.partition(store=empty_store, task_list=mini_list)
        assert set(on) & set(off) == set()
        assert len(on) + len(off) == 1, (on, off)   # B20 is the 1 OPEN entry


class TestTheStoppingRule:
    """Entry B274. The rule is: stop when nothing on the path remains."""

    def test_it_is_false_while_the_path_is_occupied(self, occupied_list, empty_store):
        """On a made-up list since 26 December 2026: the live path empties one day."""
        s = on_path.survey(store=empty_store, task_list=occupied_list)
        assert s.entries == ("B20",) and s.terminated() is False

    def test_the_live_list_is_still_read(self):
        """What the older form caught beside it: a live list of which nothing is read looks
        exactly like a path that is empty, and the rule would say stop."""
        read = {e.ident for e in on_path._task_list_markers().parse_entries()}
        assert "B20" in read and len(read) > 100, len(read)

    def test_it_is_true_when_both_surfaces_are_empty(self, tmp_path, empty_store):
        done_only = tmp_path / "DONE_ONLY.md"
        done_only.write_text(
            "# scratch\n\n**Z1** A settled thing.\n"
            "<!-- task: Z1 | state: DONE | status: COMMITTED | evidence: "
            "bench/tests/test_the_on_path_partition_binds_2026-11-29.py -->\n",
            encoding="utf-8")
        s = on_path.survey(store=empty_store, task_list=done_only)
        assert s.entries == () and s.tickets == ()
        assert s.terminated() is True

    def test_an_occupied_ticket_surface_alone_blocks_the_stop(self, tmp_path,
                                                              empty_store):
        """ANTI-VACUITY ON THE `and`. A rule reading only the entry surface
        would stop with 15 blocking tickets outstanding."""
        done_only = tmp_path / "DONE_ONLY.md"
        done_only.write_text(
            "# scratch\n\n**Z1** A settled thing.\n"
            "<!-- task: Z1 | state: DONE | status: COMMITTED | evidence: "
            "bench/tests/test_the_on_path_partition_binds_2026-11-29.py -->\n",
            encoding="utf-8")
        t, _note = empty_store.propose(
            "pf", "a blocking thing",
            "a blocking thing that stops the run", "test")
        empty_store.set_blocks(t.tid, "B20", "it stops the run outright")
        s = on_path.survey(store=empty_store, task_list=done_only)
        assert s.entries == (), s.entries
        assert len(s.tickets) == 1
        assert s.terminated() is False, (
            "the stop fired with an open blocking ticket outstanding")


class TestTheTaskListSurfaceIsTheCanonicalPredicate:
    """★ THE REGRESSION THAT ALREADY HAPPENED ONCE.

    `on_path.py`'s first version hand-wrote a phrase list and returned 1 where
    `what_actually_blocks_the_orchestrator_run_2026-11-24.blocks_the_run`
    returns 2. This runs BOTH and compares, so a 4th on-path count cannot be
    minted -- `do_not_re_derive_a_population_a_helper_defines`.
    """

    def test_it_equals_the_existing_falsifiers_answer(self):
        import importlib.util
        import sys
        blk_path = REPO / "scripts/what_actually_blocks_the_orchestrator_run_2026-11-24.py"
        if not blk_path.is_file():
            pytest.skip("the canonical predicate is not in this checkout")
        spec = importlib.util.spec_from_file_location("_blk_probe", blk_path)
        blk = importlib.util.module_from_spec(spec)
        sys.modules.setdefault("_blk_probe", blk)
        sys.path.insert(0, str(REPO / "scripts"))
        spec.loader.exec_module(blk)

        from task_list_markers import parse_entries
        ents = parse_entries()
        goal = next(e.text for e in ents if e.ident == blk.GOAL_ENTRY)
        unbuilt = blk.unbuilt(blk.component_verdicts())
        theirs = {e.ident for e in ents if (e.state or "") == "OPEN"
                  and blk.blocks_the_run(e.text, goal, e.ident, unbuilt)[0]}
        mine = set(on_path.survey().from_task_list)
        assert mine >= theirs, (
            f"the module's task-list surface LOST entries the canonical "
            f"predicate finds: {sorted(theirs - mine)}")
        extra = mine - theirs
        assert all(
            (next(e for e in ents if e.ident == i).state or "") == "BLOCKED"
            for i in extra), (
            f"the module's task-list surface INVENTED entries the canonical "
            f"predicate does not find, and they are not BLOCKED: {sorted(extra)}")


class TestTheDisagreementIsReportedNotHidden:
    """Entry `pf:b2478645c104` THE TASK LIST AND THE TICKET STORE NAME
    DIFFERENT ON-PATH SETS. The union is taken; the disagreement is published."""

    def test_the_union_covers_both_surfaces(self):
        s = on_path.survey()
        assert set(s.entries) >= set(s.from_task_list)
        assert set(s.entries) >= set(s.from_tickets)

    def test_a_disagreement_of_the_surfaces_is_seen_and_the_union_taken(
            self, occupied_list, empty_store):
        """On a made-up list and store since 26 December 2026: the live ones agree as
        soon as the last entry on the way to the run is closed."""
        s = on_path.survey(store=empty_store, task_list=occupied_list)
        assert s.from_task_list == ("B20",) and s.surfaces_agree is False
        for ident in ("B20", "B7"):
            t, _ = empty_store.propose("pf", f"it blocks, for {ident}",
                                       f"a thing that stops the run, for {ident}", "test",
                                       task_ref=ident)
            empty_store.set_blocks(t.tid, "B20", "it stops the run outright")
            s = on_path.survey(store=empty_store, task_list=occupied_list)
            assert s.surfaces_agree is (ident == "B20")
        assert s.from_tickets == ("B20", "B7") == s.entries and s.overlap == ("B20",)

    def test_unreachable_blockers_are_counted_not_dropped(self, mini_list,
                                                          empty_store):
        """On a made-up store since 26 December 2026. The live one had to hold a
        blocking ticket that names no entry, and since the run is done it holds none."""
        lone, _ = empty_store.propose(
            "pf", "a blocker that nobody tied to an entry",
            "a blocker that nobody tied to an entry stops the run", "test")
        tied, _ = empty_store.propose(
            "pf", "a second blocker, tied to its entry",
            "a second blocker, tied to its entry, stops the run", "test",
            task_ref="B20")
        for t in (lone, tied):
            empty_store.set_blocks(t.tid, "B20", "it stops the run outright")
        s = on_path.survey(store=empty_store, task_list=mini_list)
        assert s.unreachable == (f"pf:{lone.tid}",), s.unreachable
        assert s.tickets == tuple(sorted((f"pf:{lone.tid}", f"pf:{tied.tid}")))
        assert s.from_tickets == ("B20",)
        assert all(":" in u for u in on_path.survey().unreachable)

    def test_untriaged_tickets_are_reported(self):
        s = on_path.survey()
        assert isinstance(s.untriaged, tuple)


class TestUntriagedIsOffPath:
    """The default that makes the process finite, argued in the module
    docstring rather than assumed."""

    def test_a_ticket_with_no_severity_and_no_blocks_is_not_on_path(
            self, mini_list, empty_store):
        t, _note = empty_store.propose(
            "pf", "an untriaged thing",
            "an untriaged thing nobody has judged yet", "test")
        s = on_path.survey(store=empty_store, task_list=mini_list)
        assert f"pf:{t.tid}" in s.untriaged
        assert f"pf:{t.tid}" not in s.tickets


class TestTheShareAndTheScopedMean:
    """The termination arithmetic, executed rather than quoted."""

    def test_the_share_is_zero_rather_than_an_exception_on_an_empty_list(
            self, tmp_path, empty_store):
        blank = tmp_path / "BLANK.md"
        blank.write_text("# nothing here\n", encoding="utf-8")
        s = on_path.survey(store=empty_store, task_list=blank)
        assert s.open_entries == 0
        assert s.share == 0.0

    def test_the_scoped_mean_is_the_product(self):
        s = on_path.survey()
        m = 1.201201
        assert on_path.offspring_mean_scoped(m) == pytest.approx(m * s.share,
                                                                 rel=1e-12)

    def test_the_stock_product_is_not_asserted_as_a_termination_proof(self):
        """★ THIS TEST USED TO ASSERT THE REFUTED CLAIM AND IS REWRITTEN,
        2026-11-29. It read `test_the_scoped_mean_is_below_one_so_the_loop_
        terminates` and asserted `offspring_mean_scoped(1.201201) < 1.0`,
        described in its own docstring as "THE CLAIM HIS VERDICT ASKED FOR, as
        an assertion".

        It was GREEN for exactly the wrong reason. The product omits
        `q = P(child on-path | parent on-path)` entirely, and the scoped policy
        drives the stock share down by construction because off-path entries
        are never worked and accumulate in the denominator. So the assertion
        was guaranteed to pass by the policy it claimed to validate -- a guard
        that cannot fail, which is the shape this project keeps catching, and
        `a_guard_can_pin_the_defect_as_current_behaviour`.

        What is asserted now is the HONEST pair: the number is still available
        under the additive standard, and it is not reportable as a proof.
        """
        m_on = on_path.offspring_mean_scoped(1.201201)
        assert m_on >= 0.0, "the stock product is still computable"
        doc = on_path.offspring_mean_scoped.__doc__ or ""
        assert "NOT A TERMINATION PROOF" in doc.upper(), (
            "the stock-share product is no longer labelled as not a proof, so "
            "a reader can cite it as one again")
        o = on_path.observed_on_path_offspring(1.201201)
        assert not o.terminates_shown or o.verdict == "SUBCRITICAL", (
            "termination may be claimed ONLY from a SUBCRITICAL measurement of "
            "q, never from the stock product")


class TestAMilestoneOtherThanTheGoal:
    def test_the_task_list_surface_declines_rather_than_answering_for_b20(self):
        s = on_path.survey("NOT_A_MILESTONE")
        assert s.from_task_list == ()
        assert s.milestone == "NOT_A_MILESTONE"


class TestTheParentageSurfaceExists:
    """The 8th surface on the entry raiser, which makes the depth limit
    visible. Entry B274's second termination mechanism is inert at 0 of 430."""

    def test_the_raiser_reports_parentage_for_a_real_entry(self):
        import importlib.util
        import sys
        raiser = REPO / "scripts/raise_an_entry_2026-11-02.py"
        if not raiser.is_file():
            pytest.skip("the raiser is not in this checkout")
        spec = importlib.util.spec_from_file_location("_raise_probe", raiser)
        mod = importlib.util.module_from_spec(spec)
        sys.modules.setdefault("_raise_probe", mod)
        spec.loader.exec_module(mod)
        rows = mod.check("B20")
        names = [n for n, _ok, _d in rows]
        assert any(n.startswith("8.") for n in names), (
            f"the parentage surface is gone, so a new entry can be raised with "
            f"no parent and nothing says the depth limit cannot see it: {names}")
        detail = next(d for n, _ok, d in rows if n.startswith("8."))
        assert "depth" in detail.lower()


class TestWhatTheFreePanelRefuted:
    """★ THE PANEL REFUTED THIS MODULE'S CENTRAL CLAIM AND THESE ARE THE TESTS
    THAT STOP IT COMING BACK.

    Round `batch_the_on_path_partition_2026-11-29`, seat `cc2`. Every finding
    below was REPRODUCED by execution in this tree before any of it was
    adopted, and the seat's Poisson arithmetic was re-verified on 2 independent
    routes agreeing to 4.44e-16.
    """

    def test_a_blocked_entry_is_on_path_and_inside_the_partition(self, tmp_path):
        """THE CRITICAL ONE. A BLOCKED entry declaring it blocks the milestone
        used to be absent from the on-path set, from BOTH halves of the
        partition, AND from `unreachable` -- reported nowhere at all."""
        tl = tmp_path / "TL.md"
        tl.write_text(
            "# scratch\n\n**B20** The orchestrator run.\n"
            "<!-- task: B20 | state: OPEN | status: PROPOSED -->\n\n"
            "**B900** A thing that is BLOCKED.\n"
            "<!-- task: B900 | state: BLOCKED | status: PROPOSED -->\n",
            encoding="utf-8")
        st = TicketStore(tmp_path / "t.jsonl")
        tk, _ = st.propose("pf", "blocker",
                           "a thing that blocks the bounded run outright",
                           "test", task_ref="B900")
        st.set_blocks(tk.tid, "B20", "it stops the run outright")
        s = on_path.survey(store=st, task_list=tl)
        on, off = on_path.partition(store=st, task_list=tl)
        assert "B900" in s.entries, "a BLOCKED blocker is not on the path"
        assert "B900" in set(on) | set(off), (
            "a BLOCKED entry is in NEITHER half of an 'exhaustive' partition")
        assert len(on) + len(off) == s.open_entries

    def test_the_exhaustiveness_denominator_counts_blocked_too(self, tmp_path):
        """ANTI-VACUITY ON THE TEST ABOVE. The original exhaustiveness check
        compared against the OPEN count, so it was true BY DEFINITION once
        BLOCKED was excluded from both sides."""
        assert "BLOCKED" in on_path.LIVE_STATES
        assert "OPEN" in on_path.LIVE_STATES

    def test_the_module_runs_as_a_script(self):
        """`python3 bench/on_path.py` raised ModuleNotFoundError for `bench`.
        Only `python3 -m bench.on_path` had ever been tried."""
        import subprocess
        import sys as _s
        r = subprocess.run([_s.executable, str(REPO / "bench/on_path.py")],
                           cwd=REPO, capture_output=True, text=True, timeout=180)
        assert r.returncode == 0, f"the script form exits {r.returncode}\n{r.stderr[-900:]}"
        assert "ON-PATH TO" in r.stdout

    def test_q_is_reported_as_unmeasured_rather_than_estimated(self):
        """★ THE REFUTATION ITSELF. The stock-share product omits q entirely,
        and the policy biases it downward because off-path entries are never
        worked and pile up in the denominator. With 0 entries recording a
        parent, the honest answer is UNMEASURED, not a number."""
        o = on_path.observed_on_path_offspring()
        assert o.verdict in ("UNMEASURED", "SUBCRITICAL", "NOT_SHOWN_SUBCRITICAL")
        assert o.verdict == "UNMEASURED", (
            f"q now has an estimate ({o.verdict}); if entries have begun "
            f"recording parents that is progress and this assertion is what "
            f"to change")
        assert not o.terminates_shown, "termination may not be claimed from no data"

    def test_four_childless_parents_are_needed_before_subcritical(self):
        """The exact Poisson upper bound for 0 events in 3 exposures is
        1.229626 and in 4 is 0.922220, both verified on scipy and on an mpmath
        solve of the exact tail. So 3 childless parents must NOT suffice."""
        assert on_path._poisson_upper95(0, 3) > 1.0
        assert on_path._poisson_upper95(0, 4) < 1.0
        assert on_path._poisson_upper95(2, 4) == pytest.approx(1.806172, abs=1e-5)

    def test_the_stock_estimate_is_labelled_not_a_proof(self):
        """It is RETAINED under the additive standard and must not be citable
        as a termination proof. The label is in the docstring, and the report
        says so in the line beside the number."""
        lines = on_path.report()
        assert any("NOT a proof" in ln for ln in lines), lines
        assert any("TERMINATION IS NOT PROVEN" in ln for ln in lines), lines
        assert any("UNMEASURED" in ln for ln in lines), lines


class TestTheScopedFlowIsCountedNotModelled:
    """★ THE MEASUREMENT I SAID COULD NOT BE TAKEN, AND THE `fable` SEAT TOOK IT.

    This module's docstring argued the deciding quantity was unmeasurable
    because 0 of 430 entries record a parent. The ticket store keeps every
    ticket that ever declared `blocks=<milestone>`, so the FLOW is countable
    even where individual parentage is not. Every figure below was reproduced
    in this tree before adoption, and the cohort threshold was checked on
    SymPy and z3 as well.
    """

    def test_the_live_flow_is_counted_and_reported_as_it_stands(self):
        """RESTATED 2026-12-25. Until then it asserted that the live set was NOT
        draining, and said of itself that real progress would turn it red and that
        this would be the line to change. That day 75 tickets were settled against
        66 arrivals that were not founder statements. An answer that is right today
        and wrong tomorrow is no test of the code, so it now asks 3 things that hold
        in either state: the answer equals a 2nd count made straight from the rows
        of the store, its 2 readings agree with each other, and the report says it.
        """
        from bench.ticket_store import REJECTED, TERMINAL
        fl = on_path.scoped_flow()
        last = {}
        for line in (REPO / "bench/tickets/tickets.jsonl").read_text(
                encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                last[row["tid"]] = row
        ever = [r for r in last.values() if r.get("blocks") == "B20"]
        done = [r for r in ever if r["status"] in {*TERMINAL, REJECTED}]
        others = [r for r in ever if r["kind"] not in ("fr", "frx", "stm")]
        assert (fl.ever_raised, fl.settled, fl.still_open, fl.exogenous) == (
            len(ever), len(done), len(ever) - len(done), len(ever) - len(others))
        assert fl.draining is (len(done) > len(others)), (fl,)
        assert fl.shown_subcritical is fl.draining, (
            "more settled than arrived, and a mean below 1, are 1 statement")
        assert any(f"SCOPED SET DRAINING : {fl.draining}" in line
                   for line in on_path.report())

    @pytest.mark.parametrize("settled, draining", [(2, False), (3, False), (4, True)])
    def test_a_made_up_store_reads_not_draining_until_more_settled_than_arrived(
            self, tmp_path, settled, draining):
        """5 tickets, 2 of them founder statements, so 3 arrivals. At 3 settled the
        set only keeps pace, and keeping pace is not draining."""
        st = TicketStore(tmp_path / "t.jsonl")
        for i, kind in enumerate(("pf", "pf", "pf", "frx", "stm")):
            tk, _ = st.propose(kind, f"thing {i}", f"a distinct thing number {i}",
                               "test", anchor=f"a{i}")
            st.set_blocks(tk.tid, "B20", "it stops the run outright")
            if i < settled:
                st.close(tk.tid, "done",
                         "bench/tests/test_the_on_path_partition_binds_2026-11-29.py")
        fl = on_path.scoped_flow(store=st)
        assert (fl.ever_raised, fl.settled, fl.exogenous) == (5, settled, 2), (fl,)
        assert fl.draining is draining and fl.shown_subcritical is draining, (fl,)

    def test_founder_statements_are_counted_as_immigration(self):
        """A branching process WITH IMMIGRATION does not go extinct at m < 1.
        Treating the founder's own statements as offspring would hide the
        intake that keeps the population alive."""
        assert set(on_path.EXOGENOUS_KINDS) == {"fr", "frx", "stm"}
        fl = on_path.scoped_flow()
        assert fl.exogenous > 0, (
            "no founder statement is counted among the scoped arrivals, so the "
            "immigration term is vacuous and the cohort argument untested")
        assert fl.mean_minus_exogenous < fl.mean_cohort_zero, (
            "removing the immigration term did not lower the mean, so the 2 "
            "cohorts are not actually different")

    def test_the_cohort_threshold_is_arrivals_minus_settlements(self, tmp_path):
        """Derived on an injected store so the arithmetic is exercised rather
        than read: the mean reaches 1 at cohort = raised - settled."""
        st = TicketStore(tmp_path / "t.jsonl")
        for i in range(5):
            tk, _ = st.propose("pf", f"thing {i}", f"a distinct thing number {i}",
                               "test", anchor=f"a{i}")
            st.set_blocks(tk.tid, "B20", "it stops the run outright")
        for i in range(2):
            tk = [x for x in st.all() if (x.blocks or "") == "B20"][i]
            st.close(tk.tid, "done", "bench/tests/test_the_on_path_partition_binds_2026-11-29.py")
        fl = on_path.scoped_flow(store=st)
        assert fl.ever_raised == 5 and fl.settled == 2, (fl,)
        assert fl.cohort_needed_above == 3.0, fl.cohort_needed_above
        assert fl.mean_cohort_zero == pytest.approx(2.5)

    def test_zero_settlements_does_not_divide_by_zero(self, tmp_path):
        st = TicketStore(tmp_path / "t.jsonl")
        tk, _ = st.propose("pf", "x", "an unsettled thing that blocks", "test",
                           anchor="z1")
        st.set_blocks(tk.tid, "B20", "it stops the run outright")
        fl = on_path.scoped_flow(store=st)
        assert fl.settled == 0
        assert fl.mean_cohort_zero == float("inf")
        assert not fl.shown_subcritical

    def test_the_report_states_that_termination_is_a_policy(self):
        """Both seats converged on this from opposite directions and it is the
        answer to his 3-day-loop question, so it must reach the reader."""
        lines = on_path.report()
        joined = " ".join(lines)
        assert "IMMIGRATION" in joined
        assert "ENFORCED" in joined
        assert "DRAINING" in joined
