#!/usr/bin/env python3
"""Every decision put to him must argue against one of the 3 standards.

RULE 33 of note standard v1.9. The rule exists because the file he rejected on
2026-10-29 carried 0 recommendations across 6 open decisions and used the words
additive, composability and simplest sufficient 0 times each.

MEASURED 2026-11-06, BEFORE the repair: of 29 live decisions, 28 carried a
recommendation (Wilson 95% [0.828245, 0.993887]) but only 15 named a standard
(Wilson [0.344310, 0.686139]). B131 carried no recommendation at all, the only
one of the 29. After attaching an argued recommendation to the 13 that lacked
one: 29 of 29 on BOTH halves, Wilson [0.883030, 1.000000].

THE 2 HALVES ARE RATCHETED SEPARATELY because they fail independently: a
decision can carry a recommendation that argues nothing against any standard,
which is the weak form Rule 33 was written to stop. A FLOOR rather than an
exact pin, because the live decision count moves with every ruling he makes --
an exact pin here would fail with the passage of his rulings, which is the
defect this session already fixed twice tonight.
"""
from __future__ import annotations
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PROD = REPO / "scripts" / "does_every_decision_name_a_standard_2026-11-06.py"
DETAIL = REPO / "experimental_notes" / "data" / "morning_report_decisions.json"
SURFACES = REPO / "scripts" / "do_the_two_decision_surfaces_agree_2026-11-01.py"

STANDARD = re.compile(r"additive|simplest sufficient|composab", re.I)
RECOMMENDS = re.compile(r"this is the recommendation|\brecommend", re.I)


@pytest.fixture(scope="module")
def live():
    spec = importlib.util.spec_from_file_location("sf_r33t", SURFACES)
    sf = importlib.util.module_from_spec(spec)
    sys.modules["sf_r33t"] = sf
    spec.loader.exec_module(sf)
    detail = json.loads(DETAIL.read_text(encoding="utf-8"))

    def blob(ident):
        for k in (ident, f"task:{ident}", f"study:{ident}"):
            v = detail.get(k)
            if isinstance(v, dict):
                return json.dumps(v)
        return ""

    idents = [i for i, _h in sf.derived()]
    #: ★ 1 PLANTED ENTRY WITH NEITHER, 2026-12-23. Each test below must find it and
    #: nothing else, so none of them can pass on nothing, however few he owes.
    return idents + ["PLANTED"], {"PLANTED": json.dumps({"what": "It proposes nothing."}),
                                  **{i: blob(i) for i in idents}}


class TestTheProducerExists:
    def test_the_figure_has_a_producer(self):
        assert PROD.exists(), f"the 29-of-29 figure has no producer: {PROD}"

    def test_help_costs_nothing(self):
        """A --help must never run the measurement. 15 of 17 runners once billed."""
        r = subprocess.run([sys.executable, str(PROD), "--help"], cwd=REPO,
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr[-600:]
        assert "live decisions awaiting him" not in r.stdout, \
            "--help ran the measurement"

    def test_the_producer_runs_and_reports_both_halves(self):
        r = subprocess.run([sys.executable, str(PROD)], cwd=REPO,
                           capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stderr[-1500:]
        assert "carry a recommendation" in r.stdout
        assert "name one of the 3 standards" in r.stdout

    @pytest.mark.parametrize("owed, says", [
        ((), "0 of 0: he owes none, so there is no rate to give"),
        (("GOOD", "BAD"), "1 of 2 = 0.500000")])
    def test_what_it_says_of_a_queue_of_known_size(self, monkeypatch, capsys, tmp_path,
                                                   owed, says):
        """ON FIXED QUEUES, the empty one included. It used to be run on the live queue
        alone and raised on 0, so it failed on the day he had answered everything."""
        spec = importlib.util.spec_from_file_location("std_probe", PROD)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        (tmp_path / "detail.json").write_text(json.dumps({
            "task:GOOD": {"options": ["This is the recommendation: the simplest "
                                      "sufficient one."]},
            "task:BAD": {"what": "It proposes nothing."}}))
        monkeypatch.setattr(m, "DETAIL", tmp_path / "detail.json")
        monkeypatch.setattr(m, "queue", lambda: list(owed))
        assert m.main() == 0
        out = capsys.readouterr().out
        assert out.count(says) == 2, out
        assert ("Clopper-Pearson" in out) is bool(owed), "a rate needs its 2 intervals"
        assert ("BAD" in out) is bool(owed)


class TestTheRatchet:
    def test_every_live_decision_carries_a_recommendation(self, live):
        idents, blobs = live
        gaps = sorted(i for i in idents if not RECOMMENDS.search(blobs[i]))
        assert gaps == ["PLANTED"], (
            f"{len(gaps)} of {len(idents)} live decision(s) carry no "
            f"recommendation: {gaps}. Rule 33 requires one, and he cannot rule "
            f"quickly on an item that states a problem and proposes nothing.")

    def test_every_live_decision_names_one_of_the_three_standards(self, live):
        idents, blobs = live
        gaps = sorted(i for i in idents if not STANDARD.search(blobs[i]))
        assert gaps == ["PLANTED"], (
            f"{len(gaps)} of {len(idents)} live decision(s) name none of "
            f"additive, simplest sufficient or composability: {gaps}. A "
            f"recommendation that argues against no standard is the weak form "
            f"Rule 33 exists to stop.")


class TestTheWeakFormIsActuallyDistinguished:
    def test_a_recommendation_without_a_standard_is_caught(self):
        """EXECUTED, not asserted: the 2 predicates must disagree on a case
        that carries a recommendation and names no standard. Without this the
        2 tests above could be 1 test wearing 2 names."""
        weak = json.dumps({"options": ["**Do X. This is the recommendation.**"]})
        assert RECOMMENDS.search(weak), "the recommendation predicate missed one"
        assert not STANDARD.search(weak), (
            "the standard predicate fires on text naming no standard, so the 2 "
            "halves are not independent and 1 of them is decorative")


# ─────────────────────────────────────────────────────────────────────────────
# ★ RULE 36 -- THE HIL-CONSEQUENCE CLAUSE, WIRED. Added 2026-12-12.
#
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-12, "y to all four, and
# adopt the relevant item as merged as you suggest. Proceed", adopting his own
# proposal of 2026-11-13 as a SCOPE-CORRECTION to `simplicity-default`.
#
# WHAT THE CLAUSE SAYS. A change is SUFFICIENT only if it reaches the consequence
# the defect actually has for the human in the loop. It binds only where such a
# consequence exists, the consequence is ORDINAL -- silent omission before visible
# over-report before cosmetic, critical level at silent omission -- and every
# invocation must (1) NAME the consequence and (2) SHIP A RUNNABLE INVARIANT.
#
# ★ WHY THESE TESTS EXIST AT ALL, AND IT IS THE CLAUSE APPLIED TO ITSELF. Clause 2
# is `additive-standard`'s symmetric form: a standard about consequence that
# nothing checks would be the project's 12th unwired addition, which is the exact
# objection the `fable` seat raised and the reason the clause was adoptable. So
# the checker is CALLED by `note_vagueness_lint` on every note and EXECUTED here.
#
# MEASURED BEFORE PINNING, over every note in `experimental_notes`: the rule
# accuses 0 of 851 documents, Wilson [0.000000, 0.004494] on 2 routes agreeing to
# 1.735e-18, Clopper-Pearson [0.000000, 0.004325]. It is purely forward-looking.
#
# ★ AND THE HONEST LIMIT, STATED RATHER THAN LEFT TO BE FOUND. 0 existing
# documents INVOKE the clause, because it was adopted today, so the rule has 0
# live subjects. That is why the 4 synthetic cases below are the evidence that it
# is not vacuous: without them a 0 firing rate and a dead rule are
# indistinguishable, which is `the passing input cannot test a defence`.
# ─────────────────────────────────────────────────────────────────────────────

_R36_CASES = [
    ("invokes the clause, names NEITHER", 2,
     "Recommendation, and why. Adopt it under real world applicability: there is "
     "a meaningful consequence for the HIL here."),
    ("invokes, names the consequence and an invariant", 0,
     "Recommendation, and why. Adopt under real world applicability. The "
     "consequence named: 8 of 10 phrasings are silently omitted from the gate's "
     "naming, so he is never shown the briefs that passed. Runnable invariant: "
     "bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py fails if the "
     "omission returns."),
    ("does NOT invoke the clause", 0,
     "Recommendation, and why. Adopt it: it is the simplest sufficient change and "
     "is additive."),
    ("invokes, names the consequence but NO invariant", 1,
     "Recommendation, and why. Adopt under real world applicability. The "
     "consequence: a silent omission, invisible to him at the refusal surface."),
]


@pytest.fixture(scope="module")
def lint():
    """The LIVE lint module, loaded by path -- not a copy of its patterns."""
    path = REPO / "scripts" / "note_vagueness_lint.py"
    assert path.is_file(), f"the note lint is missing: {path}"
    spec = importlib.util.spec_from_file_location("nvl_r36", path)
    m = importlib.util.module_from_spec(spec)
    sys.modules["nvl_r36"] = m
    spec.loader.exec_module(m)
    return m


class TestRule36TheHilConsequenceClauseIsWired:
    def test_the_checker_exists_and_is_callable(self, lint):
        fn = getattr(lint, "hil_consequence_invocations_carry_their_invariant", None)
        assert callable(fn), (
            "Rule 36's checker is absent; the HIL-consequence clause adopted "
            "2026-12-12 would then be a standard nothing can reach")

    def test_the_checker_is_actually_CALLED_by_the_lint(self, lint, tmp_path):
        """A document that owes both halves goes through `partition`, the function that the
        linter's own `main` calls, and both findings have to be among those that count."""
        doc = tmp_path / "Decisions_Rule36_2026-12-12.md"
        doc.write_text("# probe\n\n## WHAT NEEDS YOUR VERDICT\n\n**1.** A question?\n\n"
                       + _R36_CASES[0][2] + "\n", encoding="utf-8")
        counted, _exempted = lint.partition(doc)
        assert {"consequence", "invariant"} <= {found[2] for found in counted}, (
            "Rule 36's checker is defined and never called, which is precisely "
            "the unwired addition the clause's own invariant requirement forbids", counted)

    @pytest.mark.parametrize("why,want,body", _R36_CASES,
                             ids=[c[0].replace(" ", "_") for c in _R36_CASES])
    def test_the_rule_decides_each_case_correctly(self, lint, tmp_path, why, want, body):
        """EXECUTED over 4 documents, including 2 that must produce NOTHING.

        The 2 zero-cases are the anti-vacuity half: a rule that fires on every
        invocation is as useless as one that fires on none, and the no-invocation
        case pins the clause's SCOPE -- it is silent where it does not bind.
        """
        doc = tmp_path / "Decisions_Rule36_2026-12-12.md"
        doc.write_text("# probe\n\n## WHAT NEEDS YOUR VERDICT\n\n**1.** A question?\n\n"
                       + body + "\n", encoding="utf-8")
        lint._LOGICAL_PATH = str(doc)
        try:
            got = lint.hil_consequence_invocations_carry_their_invariant(doc, doc.read_text())
        finally:
            lint._LOGICAL_PATH = None
        assert len(got) == want, f"{why}: got {len(got)} finding(s), wanted {want}: {got}"

    def test_naming_a_consequence_is_not_asserting_one(self, lint, tmp_path):
        """★ CLAUSE 1's WHOLE POINT, pinned separately because it is the half a
        loose reading drops. 'This has a meaningful consequence for the HIL' is an
        ASSERTION that a consequence exists; it names no error direction and no
        surface, so it must still be refused even when an invariant is present."""
        doc = tmp_path / "Decisions_Assert_2026-12-12.md"
        doc.write_text(
            "# probe\n\n## WHAT NEEDS YOUR VERDICT\n\n**1.** A question?\n\n"
            "Recommendation, and why. Adopt under real world applicability, since "
            "this plainly has a meaningful consequence for the HIL. Invariant: "
            "bench/tests/test_every_decision_names_a_standard_2026-11-06.py.\n",
            encoding="utf-8")
        lint._LOGICAL_PATH = str(doc)
        try:
            got = lint.hil_consequence_invocations_carry_their_invariant(doc, doc.read_text())
        finally:
            lint._LOGICAL_PATH = None
        kinds = {g[2] for g in got}
        assert "consequence" in kinds, (
            "a bare assertion that a consequence exists satisfied clause 1; the "
            f"clause then checks nothing. findings: {got}")
        assert "invariant" not in kinds, (
            "the invariant half fired although a test file was named, so the 2 "
            f"halves are not independent. findings: {got}")

    def test_the_rule_accuses_no_existing_note(self, lint):
        """It is forward-looking, and that was MEASURED rather than hoped for.

        An unscoped identifier rule was measured firing on 412 of 1,187 notes, so
        a new document-level rule must be shown not to accuse the corpus it
        arrives into before it is allowed to gate anything.
        """
        notes = sorted((REPO / "experimental_notes").rglob("*.md"))
        assert len(notes) > 100, f"only {len(notes)} notes found; the scan is wrong"
        accused = []
        for p in notes:
            try:
                t = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:                                  # noqa: BLE001
                continue
            lint._LOGICAL_PATH = str(p)
            try:
                if lint.hil_consequence_invocations_carry_their_invariant(p, t):
                    accused.append(p.name)
            finally:
                lint._LOGICAL_PATH = None
        assert accused == [], (
            f"Rule 36 accuses {len(accused)} existing note(s) of {len(notes)}: "
            f"{accused[:5]}. Either the corpus genuinely invokes the clause without "
            f"satisfying it -- which is a finding, not a bug -- or the trigger "
            f"over-matches and must be narrowed before it gates anything.")

    def test_the_ordinal_ranking_is_recorded_in_both_instruction_files(self):
        """The ranking is HIS DECISION, so both files must carry it identically.

        Checked because 2 declarations of 1 standard that disagree is a defect this
        project has already measured: the composability standard reached every
        panel seat in its strong form while the brief TEMPLATE stated the weak one.
        """
        glob = pathlib.Path.home() / ".claude" / "CLAUDE.md"
        files = [("project", (REPO / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))]
        if glob.is_file():
            files.append(("global", glob.read_text(encoding="utf-8")))
        for name, text in files:
            low = text.lower()
            assert "silent omission" in low, f"{name}: the ordering's top level is unstated"
            assert "over-report" in low or "over report" in low, (
                f"{name}: the ordering's middle level is unstated")
            assert "cosmetic" in low, f"{name}: the ordering's bottom level is unstated"
            assert "runnable invariant" in low, (
                f"{name}: clause 2 is unstated, so the clause could be invoked "
                f"without owing an executable check")
