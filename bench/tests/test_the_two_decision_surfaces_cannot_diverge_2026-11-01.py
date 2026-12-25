#!/usr/bin/env python3
"""The generated report and the spoken file must name the SAME decisions.

THE DEFECT THIS GUARDS, 2026-11-01. The generated report derived
{B21, B60, B61, B63}; the spoken file he was handed carried
{B21, B60, B61, B71}. Both said 4, so a count check passes and the sets differ:
1 real decision reached him and another did not. Nothing compared the 2
surfaces, which is the `execute-do-not-grep` shape -- 2 declarations of 1 fact
with no comparator.

AND THE SUPPRESSION THAT CAUSED HALF OF IT. B71 carries a ruling date of
2026-11-01 for the design he settled and was BLOCKED the same day on a
different question. The date comparison cannot separate 2 events on 1 day, so
the ruling was read as settling both. `ruling_is_spent` is the 1 predicate that
now decides this, in place of the same rule written out at 2 call sites.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
CHECK = REPO / "scripts" / "do_the_two_decision_surfaces_agree_2026-11-01.py"
BUILD = REPO / "scripts" / "morning_report_build_2026-10-12.py"


def _load(path: pathlib.Path, name: str):
    sys.path.insert(0, str(REPO / "scripts"))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def surfaces():
    return _load(CHECK, "surfaces_guard")


@pytest.fixture(scope="module")
def mrb():
    return _load(BUILD, "mrb_guard")


class TestTheSurfacesAgree:
    def test_the_checker_passes_on_the_committed_state(self):
        r = subprocess.run([sys.executable, str(CHECK)], capture_output=True,
                           text=True, cwd=REPO)
        assert r.returncode == 0, (
            "the generated report and the spoken file name different decisions:\n"
            + r.stdout[-2000:])
        assert "AGREE on all" in r.stdout

    def test_every_live_decision_carries_a_join(self, surfaces):
        """A decision with no `spoken_heading` can never be checked."""
        missing = [i for i, h in surfaces.derived() if not h]
        assert not missing, (
            f"no spoken_heading, so unverifiable against the spoken file: {missing}")

    def test_help_is_answered_for_free(self):
        r = subprocess.run([sys.executable, str(CHECK), "--help"],
                           capture_output=True, text=True, cwd=REPO)
        assert r.returncode == 0
        assert "DO THE 2 DECISION SURFACES AGREE?" not in r.stdout


class TestTheCheckerIsNotVacuous:
    """★ A CHECKER THAT CANNOT FAIL IS THE TRAP THIS PROJECT MET THE SAME DAY,
    when a rule written to stop vacuous decision reporting passed the first file
    it judged by finding 0 items. Each case below drives `main()` with a
    constructed disagreement and requires a non-zero exit."""

    def test_a_derived_decision_absent_from_the_spoken_file_is_caught(
            self, surfaces, monkeypatch, capsys):
        monkeypatch.setattr(surfaces, "derived",
                            lambda: [("B1", "ALPHA"), ("B2", "BETA")])
        monkeypatch.setattr(surfaces, "spoken",
                            lambda: (pathlib.Path("x.txt"), [(1, "ALPHA")]))
        assert surfaces.main() != 0
        assert "DERIVED BUT NOT SPOKEN: BETA" in capsys.readouterr().out

    def test_a_spoken_decision_absent_from_the_record_is_caught(
            self, surfaces, monkeypatch, capsys):
        monkeypatch.setattr(surfaces, "derived", lambda: [("B1", "ALPHA")])
        monkeypatch.setattr(surfaces, "spoken",
                            lambda: (pathlib.Path("x.txt"),
                                     [(1, "ALPHA"), (2, "GAMMA")]))
        assert surfaces.main() != 0
        assert "SPOKEN BUT NOT DERIVED: GAMMA" in capsys.readouterr().out

    def test_a_missing_join_is_caught(self, surfaces, monkeypatch, capsys):
        monkeypatch.setattr(surfaces, "derived", lambda: [("B1", None)])
        monkeypatch.setattr(surfaces, "spoken",
                            lambda: (pathlib.Path("x.txt"), []))
        assert surfaces.main() != 0
        assert "NO JOIN FOR B1" in capsys.readouterr().out

    def test_equal_sets_pass(self, surfaces, monkeypatch):
        monkeypatch.setattr(surfaces, "derived", lambda: [("B1", "ALPHA")])
        monkeypatch.setattr(surfaces, "spoken",
                            lambda: (pathlib.Path("x.txt"), [(1, "ALPHA")]))
        assert surfaces.main() == 0

    def test_the_heading_pattern_reads_both_spellings(self, surfaces):
        """The spoken file writes a bare heading; the markdown writes `### `."""
        found = surfaces._HEADING.findall(
            "DECISION 1. ONE\n### DECISION 2. TWO\nnot a heading\n")
        assert [n for n, _ in found] == ["1", "2"]
        assert [h for _, h in found] == ["ONE", "TWO"]


class TestARulingIsSpentWhenTheEntryStillAsks:
    def test_no_ruling_is_never_spent(self, mrb):
        assert mrb.ruling_is_spent("B71", None, "BLOCKED") is False

    def test_blocked_and_still_asking_is_spent(self, mrb, monkeypatch):
        """B71's own case, now driven SYNTHETICALLY rather than off live state.

        ★ CORRECTED 2026-11-09. This asserted on B71 itself, and B71 was closed
        DONE on 2026-11-08 once his permission arrived and the work was built.
        `ruling_is_spent` consults `still_asks`, which reads the LIVE entry, so
        the test went red the moment its subject was repaired -- a guard that
        needs a live defect, which this project has already recorded as a
        defect of its own. There is now NO blocked entry in the list at all, so
        no substitute ident would help either.

        The BRANCH is what matters and it is exercised directly: a ruled entry
        that is BLOCKED and still asking is spent, whatever the tree happens to
        hold today.
        """
        monkeypatch.setattr(mrb, "still_asks", lambda _i: True)
        monkeypatch.setattr(mrb, "asks_newer_than_the_ruling",
                            lambda _i, _r: False)
        assert mrb.ruling_is_spent("SYNTH", "2026-11-01", "BLOCKED") is True

    def test_not_blocked_is_not_spent_by_that_branch(self, mrb, monkeypatch):
        """ANTI-VACUITY for the monkeypatch. If the patched `still_asks` alone
        made it spent, the BLOCKED discriminator would be doing nothing."""
        monkeypatch.setattr(mrb, "still_asks", lambda _i: True)
        monkeypatch.setattr(mrb, "asks_newer_than_the_ruling",
                            lambda _i, _r: False)
        assert mrb.ruling_is_spent("SYNTH", "2026-11-01", "OPEN") is False

    def test_the_state_is_what_discriminates(self, mrb):
        """A bare still-asks test took the list from 4 to 12 earlier the same
        night, because a ruled entry keeps the sentence that was answered. Only
        BLOCKED entries are rescued by this branch.

        ★ THE SUBJECT IS DERIVED, NOT NAMED, 2026-11-10. This asserted on B71
        (the automatic local save) with the literal date 2026-11-01. B71 was
        closed DONE on 2026-11-08 and the assertion survived only because a
        document-level retirement flag was masking a SECOND asking sentence
        inside it: "His confirmation of that reading is owed, and if he meant a
        local commit the design changes", sitting 2,315 characters BELOW the
        stale marker that retired the entry's FIRST question. Once retirement
        was scoped to the sentences a marker can actually reach -- its own
        wording is "THE ASKING SENTENCE ABOVE IS STALE" -- B71 stopped being an
        example of "ruled and settled" and became an example of the opposite,
        so this test failed for the RIGHT reason and accused a correct repair.

        IT IS NOT WEAKENED. The property is identical and is now checked on
        whichever live entry currently exhibits it: a ruled entry that has
        STOPPED asking must not be spent merely for carrying a ruling, in any
        non-BLOCKED state. IT CANNOT PASS ON AN ABSENCE -- with no such entry
        the test says so and fails, exactly as its siblings do. The BLOCKED
        branch itself is proven synthetically above, so nothing here depends on
        the tree holding a blocked entry.
        """
        import sys as _sys
        import pathlib as _pl
        _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[2] / "scripts"))
        from task_list_markers import parse_entries as _pe    # noqa: E402
        settled = [e for e in _pe()
                   if e.ruled and not mrb.still_asks(e.ident)]
        assert settled, (
            "no live entry is both ruled and no longer asking, so the "
            "discriminator cannot be driven on real state at all. Either every "
            "ruled entry has accumulated a new question -- which is itself "
            "worth seeing -- or `still_asks` has stopped returning False.")
        for e in settled[:12]:
            for state in ("OPEN", "DONE", "PROPOSED", "COMMITTED"):
                assert mrb.ruling_is_spent(e.ident, e.ruled, state) is False, (
                    f"{e.ident} is ruled ({e.ruled}) and has stopped asking, "
                    f"yet its ruling reads as spent in state {state}. Only the "
                    f"BLOCKED branch may rescue an entry here.")

    def test_a_blocked_asking_entry_reaches_the_decision_list(self, mrb):
        """THE PROPERTY, not one entry's name.

        ★ CORRECTED 2026-11-09. This named B71 and asserted it was derived.
        B71 closed DONE on 2026-11-08, so the assertion failed for the best
        possible reason -- the entry it guarded had been repaired. The property
        it was protecting is general: an entry that is BLOCKED and still asking
        must appear in the decision list and must not be routed to the work
        section, where he would never be asked the permission it waits on.

        It holds VACUOUSLY when the list carries no such entry, and the live
        count is printed rather than asserted, so a reader can tell the
        difference between "none exist" and "the check stopped looking". The
        branch itself is proven synthetically in
        `TestARulingIsSpentWhenTheEntryStillAsks`.
        """
        items = mrb.task_items() + mrb.study_items()
        decs, missing, orphan = mrb.decisions(items)
        assert not missing and not orphan, (missing, orphan)
        blocked_asking = [
            d for d in decs
            if (d.get("state") or "").upper() == "BLOCKED"
            and mrb.still_asks(str(d["key"]).split(":")[-1])]
        print(f"blocked-and-asking entries in the decision list: "
              f"{len(blocked_asking)}")
        for d in blocked_asking:
            assert not d.get("no_ruling_needed"), (
                f"{d['key']} is BLOCKED and still asking, yet it is routed to "
                f"the work section, so he is never asked the permission it "
                f"waits on")

    def test_the_asking_pattern_reads_a_permission(self, mrb):
        """The pattern had only ruling words, so a permission went unseen."""
        probe = _load(REPO / "scripts"
                      / "how_many_decisions_actually_need_him_2026-11-01.py",
                      "probe_guard")
        for phrase in ("CANNOT BE INSTALLED WITHOUT HIS PERMISSION",
                       "His confirmation of that reading is owed.",
                       "this needs your permission"):
            assert probe.ASKS.search(phrase), phrase
        for phrase in ("the file permission bits were widened",
                       "chmod changed the permissions on his home directory"):
            assert not probe.ASKS.search(phrase), f"false positive: {phrase}"


class TestTheInverseDirectionAlsoHolds:
    """Authored detail with a heading must correspond to a decision the generator renders.

    THE DIRECTION THIS FILE ALREADY COVERED, and it is the loud one:
    `test_every_live_decision_carries_a_join` requires every live decision to
    carry a `spoken_heading`, so he is never asked about something the record
    does not track.

    THE DIRECTION IT DID NOT, found 2026-11-02 by auditing the queue rather than
    by a failure: authored detail that carries a heading while the generator
    renders nothing for it. 10 authored entries carried a heading, the generator
    derived 9, and the 1 difference was C0001 -- so the record said "this is a
    decision to put to him" while the generator said it was not, and he saw
    NEITHER. That direction produces SILENCE rather than a wrong question, which
    is why it survived a guard written to catch divergence, and silent
    under-reporting is the harder failure to see.

    WHY A PINNED SET AND NOT A TOLERANCE. The pin names each identifier allowed
    to carry authored detail without being rendered, with its reason, so a NEW
    one FAILS rather than being absorbed. The project's rule is to pin a set and
    not a count: 2 surfaces once both reported 4 and meant different 4s.
    """

    #: Authored entries that may carry a heading while the generator renders
    #: nothing, each because its SUBSTANCE is settled and only its STATE is open.
    #: C0001 -- his 2026-11-01 scope decision recorded it RECORDED-AND-NOT-
    #: REPAIRED and its subject `_prune_for_coherence` is already retired from
    #: the default path on his ruling of 2026-10-13, so what remains is 1 word on
    #: whether this list should say OPEN or DEFERRED. Raising it as a decision
    #: would ask him to decide again what he has already decided.
    #: B122 -- he RULED it on 2026-11-06 ("I never specified a cap"), so its
    #: substance is settled and only its state is open: it moves to DONE and
    #: COMMITTED when the commit carrying the repair lands. Rendering it as a
    #: decision would ask him to rule again what he has already ruled, which is
    #: the complaint he has now made 5 times. `test_the_pin_is_not_stale`
    #: removes it from here automatically if it is ever rendered again.
    #: ★ 4 ADDED 2026-11-09, EACH FOR THE SAME REASON IN HIS OWN WORDS.
    #: B107, B123 and B128 -- he annotated all 3 on 2026-11-08 with "I accept
    #: your recommendation", and in each case the recommendation was that NO
    #: ACTION is owed. So the substance is settled and only the state is open:
    #: B123 and B128 carry NO evidence path, so `set_marker` correctly refuses
    #: to mark them DONE, and there is no test to name because there is no work.
    #: Rendering them as decisions would ask him to accept again what he has
    #: already accepted, which is the complaint he has now made 5 times.
    #: B20 -- DEFERRED on his ruling of 2026-11-09, verbatim: "As for the
    #: orchestrator experiment, we will run this once everything is cleared."
    #: Its build is complete at 4 of 4 components and the simulated-and-
    #: resumable seam landed 2026-11-08, so what waits is the RUN and it waits
    #: on the queue rather than on him.
    #:
    #: WHY THEY ARE PINNED AND NOT ARCHIVED, which was tried first and was
    #: wrong: removing their authored detail made the report builder REFUSE
    #: with "NO AUTHORED DETAIL for a live item" for all 4, because an entry
    #: the task list still carries as live needs its detail to be reportable at
    #: all. Pinning says the same thing without breaking the builder, and
    #: `test_the_pin_is_not_stale` removes any of them automatically the moment
    #: it is rendered again.
    #: ★ 3 ADDED 2026-11-10, EACH WITH ITS REASON, which is what this test's
    #: own failure message asks for. All 3 carried a live `[NEEDS * RULING]`
    #: sentence that HIS RULING OF 2026-11-08 SETTLED, so the question is
    #: answered while the authored detail that posed it remains on record:
    #:
    #:   B79  — he asked for a way to "dynamically record what models do exist
    #:          and which are in use, rather than going back and renaming them
    #:          by hand", which is a decision NOT to rename. The dynamic record
    #:          was built 2026-11-10 (`model_catalogue.in_use`).
    #:   B104 — his accepted recommendation names the identifier per surface:
    #:          the spoken file cites the short code, the markdown twin cites
    #:          it beside the full 12-character identifier. What remains is
    #:          BUILD work, not a decision.
    #:   B131 — his accepted recommendation was option 3 ALONE, the fixed-width
    #:          arXiv check, which explicitly does not spend his lookups; both
    #:          named artefacts are committed.
    #:
    #: THE AUTHORED DETAIL IS KEPT RATHER THAN DELETED. The test offers removal
    #: as a remedy and a pin is the better one here: the detail records what was
    #: asked and what answered it, which a deletion would lose. `additive-
    #: standard` prefers retiring a spent artefact in place over removing it.
    #:
    #: AND `test_the_pin_is_not_stale` BELOW IS THE GUARD ON THIS PIN: if any of
    #: these starts rendering again, the pin must come off rather than silently
    #: widening the exemption.
    #: ★ B140, ADDED 2026-11-10, AND ITS REASON IS DIFFERENT FROM THE OTHERS
    #: IN THIS LIST. B79, B104, B131 and B105 are here because their asking
    #: sentences were RETIRED once his rulings settled them. B140 never had
    #: one: it records 2 routing rulings he gave on 2026-11-10 that nothing
    #: implements, and its recommendation -- build neither before the runway
    #: resumes -- is what happens if he says nothing. An asking sentence would
    #: have added an 8th item to the decision queue he asked to keep small,
    #: for a question that blocks neither the orchestrator work nor the
    #: zero-plant control. It carries authored detail so the 2 clauses are
    #: VISIBLE and trackable, which is the defect it was raised for -- they
    #: had been sitting in 1 paragraph of B56, reaching no ticket.
    #: ★ B22 (what "a fix" means outside code) JOINED THIS PIN ON 2026-11-11,
    #: WITH ITS REASON, which is what the assertion below demands. He ruled it
    #: that day -- widen the claim patterns, and mark the full-generality test
    #: on the runway for the B-cell builds -- and both halves were built the
    #: same day, so the decision LEFT the queue and is correctly rendered
    #: nowhere. Its authored detail is RETAINED rather than deleted, because
    #: that record now holds his verbatim words and what the ruling meant, and
    #: deleting it to satisfy a guard would destroy the only place either is
    #: written down. `test_the_pin_is_not_stale` below is the other direction:
    #: if B22 is ever rendered again, this pin must go.
    #:
    #: ★ B136 (the dimensional check reporting homogeneity as correctness) and
    #: B88 (the fold-back gate demanding exit 0 from a sandbox suite) JOINED ON
    #: THE SAME DAY AND FOR THE SAME REASON. He ruled both on 2026-11-11 -- the
    #: dimensional check to feed a repair route back to the harness and escalate
    #: to the human only on repeated failure, and the fold-back gate's exploit to
    #: be closed on the live path -- and both were built the same day, so both
    #: decisions left the queue. Their authored detail is retained for the same
    #: reason as B22's: it holds what the ruling meant, and nothing else does.
    #:
    #: ★ B144 (the critical cut of 0.7 not being a severity measurement) JOINED ON
    #: 2026-11-11 TOO. He ruled its recommendation in the words *"That is fine,
    #: please implement"* -- declare the scale and the critical level in each
    #: domain config -- so the decision left the queue the moment the ruling was
    #: recorded on its marker. The entry itself stays OPEN because the BUILD is
    #: still owed; what is settled is the question, not the work. That distinction
    #: is the whole reason this pin exists separately from the entry state.
    #: ★ A DICT SINCE 2026-11-12, BECAUSE THE ASSERTION BELOW ASKS FOR A REASON
    #: AND A BARE TUPLE CANNOT HOLD ONE. Its own message says "pin it WITH ITS
    #: REASON", and for 15 pins there was nowhere to put one -- so the rule the
    #: failure text states was unenforceable by the structure it pointed at.
    #: Both tests below iterate this, and iterating a dict yields its keys, so
    #: neither changes behaviour. Nothing is removed.
    #:
    #: THE 15 EXISTING PINS KEEP AN HONEST PLACEHOLDER rather than a reason
    #: invented for them now: their reasons were not recorded when they were
    #: pinned, and writing plausible ones today would be fabrication of exactly
    #: the kind this file exists to catch. They are left to be filled in by
    #: whoever can state them from the record.
    _UNRECORDED = "pinned before reasons were recorded; reason not in the record"
    RENDERED_NOWHERE_BY_DESIGN: dict[str, str] = {
        "C0001": _UNRECORDED, "B122": _UNRECORDED, "B107": _UNRECORDED,
        "B123": _UNRECORDED, "B128": _UNRECORDED, "B20": _UNRECORDED,
        "B79": _UNRECORDED, "B104": _UNRECORDED, "B131": _UNRECORDED,
        "B105": _UNRECORDED, "B140": _UNRECORDED, "B22": _UNRECORDED,
        "B136": _UNRECORDED, "B88": _UNRECORDED,
        #: B144 REMOVED FROM THE PIN, 2026-11-26. It was pinned as rendered
        #: nowhere, and the 2026-11-26 amendment to THE CRITICAL CUT OF 0.7 IS
        #: NOT A SEVERITY MEASUREMENT gave it authored detail the generator
        #: reads, so it is now rendered. The guard's own message names the right
        #: repair -- remove it rather than leave slack in the pin -- because a
        #: pin that still lists a rendered entry would stop detecting the next
        #: one that goes unrendered.
        #: Added 2026-11-12. Each carries authored detail because the generator
        #: owes him a REPORT on every live entry, and each is marked
        #: `no_ruling_needed` because it asks him nothing -- so it is routed to
        #: work and rendered as a decision nowhere. That is the intended state,
        #: not a divergence. Giving any of them an ask the generator reads would
        #: put a false decision in his queue, which is what he objected to on
        #: 2026-10-19: "Why are you presenting it as a decision required from me
        #: again?"
        "B145": "work: dispatch the joint half of the severity round; free seats, brief drafted",
        "B146": "work: write the per-domain severity form into the model and the seats' prompt",
        "B147": "work: run the 4 steering simulations with the orchestrator as human in the loop",
        "B148": "work: record the steering design in a user-experience resource",
        "B149": "work: enrich the 28 older expert encodings to 4 categories",
        "B150": "work: write the spoken report of the items awaiting him",
        "B155": "work: stop the triage classifier writing to the tree while a board runs",
        #: ★ ADDED 2026-12-07, AND THESE 3 CARRY A REAL REASON RATHER THAN THE
        #: PLACEHOLDER, because the record states it exactly. He RULED all 3 on
        #: 2026-12-07, so each left the decisions queue the moment the ruling
        #: was recorded -- the owed count fell 28 to 25 -- while the ENTRY stays
        #: OPEN because the WORK is still owed. That is the same distinction
        #: B144's pin note draws: what is settled is the question, not the work.
        #: Each keeps its authored detail, which now records his verbatim words
        #: and what the ruling means, so removing the detail (the guard's other
        #: remedy) would destroy the record of the ruling itself. Giving any of
        #: them an ask would put a decided question back in his queue, which is
        #: what he objected to on 2026-10-19.
        "B235": "ruled 2026-12-07: merge to main AFTER the orchestrator run B20; "
                "the entry stays OPEN because the merge is still owed",
        "B289": "ruled 2026-12-07 by his approval of the 8-item plan: freeze the "
                "on-path set now, bar = C2's predicate; OPEN because the 2nd side "
                "of a two-sided development stop is unbuilt",
        "B306": "ruled 2026-12-07 'adopted immediately' and the ladder is wired; "
                "OPEN because the 3 unassessed advisories and the 7 refuted "
                "scripts in B303 remain parked",
        #: ★ PINNED 2026-12-11, each with its reason, because all 4 stopped being
        #: decisions for him on evidence. Their authored detail is KEPT rather than
        #: deleted: the guard offers "remove its authored detail, or pin it WITH ITS
        #: REASON", and pinning preserves the write-up, so it is the additive choice.
        "B94": "RETIRED 2026-12-11: his 2026-11-08 ruling that capability "
               "fingerprinting needs no HIL, plus the standing no-model-voting "
               "correction, leave nothing to choose. The v_bar defect is CONFIRMED "
               "by execution and its proposed fix REFUTED on z3, SymPy and Wolfram "
               "-- it would zero a live scoring dimension -- so what remains is a "
               "design question for the free panel, not a ruling for him",
        "B160": "RETIRED 2026-12-11: both free seats routed it to me independently. "
                "first_seen is generalised and verified; the _later re-point is "
                "refused because nothing has validated the ask-set it would read, "
                "which is a measurement of mine and not a decision of his",
        "B219": "RETIRED 2026-12-11: the entry's text is TRUE as written and my "
                "proposed correction to it was refuted -- sibling entry B241 owns "
                "the built ladder. The post-experiment trigger that remains is "
                "Priority 3 board-cost work of mine",
        "B256": "RETIRED 2026-12-11: he ruled it inside this very entry on "
                "2026-11-26 -- shrink it once they are audited, do not wait for me "
                "-- and both free seats then routed it to me. The before/after "
                "reader executor that remains is work, not a decision",
    }

    @staticmethod
    def _authored(closed_too: bool = False) -> set[str]:
        import json
        p = (REPO / "experimental_notes" / "data" / "morning_report_decisions.json")
        d = json.loads(p.read_text(encoding="utf-8"))
        if closed_too:
            d = {**d["_archived_authored_detail"], **d}
        return {k[5:] for k, v in d.items()
                if k.startswith("task:") and isinstance(v, dict)
                and v.get("spoken_heading")}

    @staticmethod
    def _answered() -> set[str]:
        """Rows whose OWN data says he has ruled, with the date.

        ★ READ AND NOT TYPED, 2026-12-23. Each time he ruled, the entry left his queue
        and this file went red until its code was added to the list above: 6 of the
        rows it held that day carried the date of his ruling already.
        """
        import json
        d = json.loads((REPO / "experimental_notes" / "data"
                        / "morning_report_decisions.json").read_text(encoding="utf-8"))
        return {k[5:] for k, v in d.items()
                if isinstance(v, dict) and v.get("ruled")}

    def test_every_authored_heading_is_rendered_or_pinned(self, surfaces):
        rendered = {ident for ident, _ in surfaces.derived()}
        unrendered = sorted(self._authored() - rendered - self._answered())
        new = [u for u in unrendered if u not in self.RENDERED_NOWHERE_BY_DESIGN]
        assert not new, (
            f"{len(new)} authored decision(s) carry a spoken_heading and are "
            f"rendered nowhere, so the record says he should be asked and he "
            f"never is: {new}. Give the entry an ask the generator reads, or "
            f"remove its authored detail, or pin it WITH ITS REASON.")

    def test_the_pin_is_not_stale(self, surfaces):
        """A pinned identifier that is now rendered must leave the pin.

        Without this the pin accumulates slack by the width of every entry since
        fixed -- the shape the unreached ratchet's own source records, where an
        exemption duplicating a citation loosened the bound silently.
        """
        rendered = {ident for ident, _ in surfaces.derived()}
        stale = [u for u in self.RENDERED_NOWHERE_BY_DESIGN if u in rendered]
        assert not stale, (
            f"{stale} are pinned as rendered nowhere and are now rendered; "
            f"remove them from the pin rather than leaving slack in it")

    def test_the_check_is_not_vacuous(self, surfaces):
        """ANTI-VACUITY, ON THE LIVE SURFACES, through the SAME function the
        constructed cases below drive. The assertions used to be written inline
        here, so nothing could exercise them except the live data -- and live
        data that happens to pass cannot show that a defence works, which is
        `the_passing_input_cannot_test_a_defence`."""
        completed, rendered_pairs = _producer_completed(surfaces)
        rendered = {ident for ident, _ in rendered_pairs}
        #: ★ WITH THE CLOSED ENTRIES' WRITE-UPS, 2026-12-24. A finished list has no live 1,
        #: so the floor would have refused it. What is written stays in the file for good,
        #: so this number can only rise, and a reader that no longer reads still finds 0.
        found = vacuity_findings(self._authored(closed_too=True), rendered, completed)
        assert not found, "; ".join(found)


#: ★ F6, 2026-12-13: THE FLOORS WERE ASSERTED AND NEVER DRIVEN.
#:
#: Both free seats raised this in the round of 2026-12-12 and neither could test
#: it, because the report generator was exiting 3 on this tree and `derived()`
#: raised before any floor was reached. `fable` marked its own green result
#: [SPECULATIVE] for exactly that reason. With the generator at exit 0 the floors
#: are reachable, so they are now EXTRACTED into 1 function and driven over
#: constructed positives and negatives rather than over whatever the live record
#: happens to hold.
#:
#: ★ AND 1 CLAIM THE 2026-12-11 COMMENT MADE IS FALSE, corrected here rather than
#: left standing. It reads that `authored` "is an append-only record of decision
#: write-ups, so a floor on it IS on a monotone quantity and remains sound". The
#: store is NOT append-only: `test_no_authored_detail_survives_its_entry_closing`
#: REQUIRES a row to be removed when its entry closes, and measured on 2026-12-13
#: the file held 115 top-level rows at HEAD against 93 in the working tree, so 19
#: had been removed in a single batch. The floor of 5 was therefore sound only
#: because the store was far from empty, not because it could not fall. ★ SINCE 2026-12-24
#: it is asked of the live and the closed entries' write-ups together: closing an entry
#: MOVES its write-up and no longer deletes it, so that number cannot fall.
MIN_AUTHORED = 5


def _producer_completed(surfaces):
    """(completed, pairs). A refusal is a REPORTED state, never an exception
    escaping into a test error, because an error says nothing about which of the
    2 surfaces was absent."""
    try:
        return True, list(surfaces.derived())
    except surfaces.GeneratorRefused:
        return False, []


def vacuity_findings(authored: set, rendered: set, producer_completed: bool) -> list:
    """Every reason the agreement check above would be vacuous, as a list.

    A LIST AND NOT A BOOLEAN, so a caller can say WHICH property failed. The
    floors are named separately for the same reason 2 surfaces are compared by
    SET and not by COUNT: 2 different emptinesses are not 1 fact.
    """
    out = []
    if not producer_completed:
        out.append("the report generator did not run to completion, so the "
                   "derived surface is ABSENT rather than empty and no "
                   "agreement verdict exists to be checked")
    if len(authored) < MIN_AUTHORED:
        out.append(f"only {len(authored)} authored heading(s), under the floor "
                   f"of {MIN_AUTHORED}; the agreement tests would pass on "
                   f"almost nothing")
    if authored and rendered and not (authored & rendered):
        out.append("the 2 sets are disjoint, so the identifiers are not "
                   "comparable and the comparison is meaningless")
    return out


class TestTheFloorsThemselvesAreDriven:
    """★ THE FLOORS ARE EXERCISED, NOT MERELY SATISFIED.

    Each case below is a CONSTRUCTED state, so the test fails if the predicate
    stops deciding -- which is what a floor read only against a passing live
    record cannot show.
    """

    FULL = {f"B{i}" for i in range(1, 9)}

    def test_a_healthy_state_is_clean(self):
        assert vacuity_findings(self.FULL, {"B1", "B2"}, True) == []

    def test_a_refused_producer_is_caught(self):
        found = vacuity_findings(self.FULL, {"B1"}, False)
        assert any("did not run to completion" in f for f in found), found

    def test_an_empty_authored_store_is_caught(self):
        found = vacuity_findings(set(), {"B1"}, True)
        assert any("authored heading" in f for f in found), found

    def test_an_authored_store_one_under_the_floor_is_caught(self):
        found = vacuity_findings({f"B{i}" for i in range(1, MIN_AUTHORED)},
                                 {"B1"}, True)
        assert any("under the floor" in f for f in found), found

    def test_an_authored_store_exactly_at_the_floor_is_clean(self):
        """THE BOUNDARY, BOTH SIDES. A floor tested only from below passes for
        an off-by-one that moves it, which this project has measured 3 times in
        1 day: `a_decimal_literal_is_not_the_number_it_spells`."""
        at = {f"B{i}" for i in range(1, MIN_AUTHORED + 1)}
        assert len(at) == MIN_AUTHORED
        assert vacuity_findings(at, {"B1"}, True) == []

    def test_an_empty_queue_is_a_right_answer(self):
        """★ TURNED ROUND 2026-12-23. This used to demand that an empty surface be
        REPORTED, so the board was refused on the day he owed nothing. What it was for,
        a reader that has stopped reading, is asked of a fixed report just below."""
        assert vacuity_findings(self.FULL, set(), True) == []

    def test_the_reader_reads_a_fixed_report(self, surfaces):
        report = ("## 1. Decisions that need you\n\n### 1. B9001. One thing\n\ntext\n\n"
                  "### 2. B9002. Another\n\ntext\n\n## 2. Work done this session\n\n"
                  "### 3. B9003. Not a decision\n")
        detail = {"task:B9001": {"spoken_heading": "ONE THING"}}
        assert surfaces.decisions_in(report, detail) == [("B9001", "ONE THING"),
                                                         ("B9002", None)]
        with pytest.raises(ValueError):
            surfaces.decisions_in("a report without its sections", detail)

    def test_disjoint_sets_are_caught(self):
        found = vacuity_findings(self.FULL, {"B999"}, True)
        assert any("disjoint" in f for f in found), found

    def test_a_drained_rendered_surface_is_not_accused_above_one(self):
        """★ THE DIRECTION THE 2026-12-11 REPAIR PROTECTS, pinned so it cannot
        regress. `rendered` counts decisions STILL AWAITING HIM, which FALLS as
        the project succeeds, so a floor above 1 on it accuses correct work.
        1 rendered decision in the authored set is a healthy state."""
        assert vacuity_findings(self.FULL, {"B1"}, True) == []

    def test_the_floor_is_pinned_at_its_agreed_value(self):
        """★ THE HOLE A MUTATION FOUND, 2026-12-13, AND THE TEST THAT CLOSES IT.

        Lowering `MIN_AUTHORED` from 5 to 1 left all 9 cases GREEN, because
        `test_an_authored_store_one_under_the_floor_is_caught` builds its set as
        `range(1, MIN_AUTHORED)` -- it DERIVES the case from the constant, so the
        case moves with the constant and the test agrees with itself. That is
        `derive_the_anchor_never_the_expectation`, and the derived boundary tests
        are KEPT because they check the BEHAVIOUR at whatever the floor is; this
        one pins the VALUE, so a silent loosening fails.

        5 is not arbitrary. It is the count below which the agreement tests
        compare almost nothing, and it was chosen when this guard was written.
        Changing it is a decision, and a decision should cost a red test.
        """
        assert MIN_AUTHORED == 5, (
            f"the authored floor moved to {MIN_AUTHORED}; a floor may be changed, "
            f"but not silently -- say why in the comment above it and update this "
            f"pin in the same edit")

    def test_every_finding_names_what_failed(self):
        """A finding that does not say WHICH property failed is a refusal with
        no diagnosis, which this project records as costing a whole evening."""
        found = vacuity_findings(set(), set(), False)
        assert len(found) == 2, found
        assert all(len(f) > 40 for f in found), found
