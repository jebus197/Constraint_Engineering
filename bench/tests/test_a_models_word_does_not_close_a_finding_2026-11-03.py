"""A model's own VERIFIED flag must not carry its finding to CLOSED.

THE DEFECT, FOUND 2026-11-03 while answering a question about which of the
ticket store's lessons the harness finding registry still needs. The first
answer said the registry already had the ticket store's terminal-state rule,
because `grep` found 10 lines in the canonical runner mentioning CLOSED and
`verified`. Every one of those 10 was a docstring, a report string or a comment.
Executing the code said the opposite.

THE CHAIN. `runner_core.parse_findings` reads a `VERIFIED` key out of the
model's own reply JSON and sets `Finding.verified` from it, accepting the
boolean `true` and the string "TRUE" alike. `FindingRegistry.register` copies
that field into the entry, and `mark_verified` carries it again. The
CONFIRMED/CORROBORATED -> CLOSED transition then fired on the flag alone and
recorded `adjudicator="tool"` with `evidence="verified fix, no unresolved
challenges"`.

WHY IT IS WORSE THAN A MISLABEL. The project's standing correction is that
findings are confirmed programmatically or by a human, with no model voting, and
the status machine ENFORCES that for CONFIRMED -- entry C0010 of
commissioning_arm1_panel_20260921T215405Z carries a `refused_transitions` row
showing a model's CONFIRMED request refused and substituted with CORROBORATED.
The flag then closed that same entry, which is the stronger claim. The bolt was
on one door.

MEASURED: 34 of 412 closures whose mechanism is `verified_flag` had neither a
CONFIRMED falsifier nor a bugzilla verification, across 15 of 76 archived runs,
the newest dated 20261102T004713Z. 26 carry fix_efficacy
NOT_PROBED_NO_FALSIFIER; 6 carry FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER, meaning
the runner had already measured that the fix fails its own test and the entry
closed anyway. Producer:
`scripts/a_models_own_verified_flag_closes_it_2026-11-03.py`.

THE FIX IS A PRECONDITION, NOT A REMOVAL. The transition now also requires the
flag to be backed by an execution, which every legitimate setter in the runner
already leaves behind, so it stops 0 real closures and 378 of the 412 above are
unaffected.

WHAT THIS FILE DELIBERATELY DOES NOT ASSERT. It does not pin the parser's
current behaviour. Whether the parser should read `VERIFIED` from a model reply
at all is an open question for the founder, because the same field feeds `v_bar`
in `bench/dm/_manager.py` and therefore allocation. These tests are written so
that they pass whichever way he rules: they assert that the GATE holds even when
the flag is present, not that the flag is or is not set upstream.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import pathlib
import sys
import types

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
RUNNER = REPO / "bench" / "reference_runner_v3.py"
LOGS = REPO / "bench" / "logs"

SIBLINGS = ("bench/reference_runner.py", "bench/run_exp35_policy_engine.py",
            "bench/run_exp36_evidence.py", "bench/run_exp37_evidence.py")


@pytest.fixture(scope="module")
def rr3():
    sys.path.insert(0, str(REPO / "bench"))
    sys.path.insert(0, str(REPO))
    spec = importlib.util.spec_from_file_location("_rr3_guard", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_rr3_guard"] = mod
    spec.loader.exec_module(mod)
    return mod


class _Cfg:
    """Every flag off, but `models` is a real roster.

    `_update_finding_statuses` computes an external panel size from
    `cfg.models`, so a stub returning False for everything raises TypeError on
    the CORROBORATED path -- a failure of the stub, not of the code under test.
    3 seats is enough for the panel-size arithmetic to be meaningful without
    standing in for any real model, and the names follow the project's rule
    that a simulated seat never wears a vendor's name.
    """

    models = ("SIM-A", "SIM-B", "SIM-C")

    def __getattr__(self, _n):
        return False


def _entry(**kw):
    e = {"canonical_id": "C0001", "status": "CONFIRMED", "verdicts": [],
         "severity": 0.7, "description": "d", "proposed_fix": "",
         "falsifier_code": "", "falsifier_verdict": "", "verified": True,
         "escalated": False, "origin_type": "model", "open_since_round": 0,
         "last_status_change_round": 0, "source_model": "SIM-A",
         "flaw_class": 1, "source_aliases": []}
    e.update(kw)
    return e


def _run(rr3, **kw):
    reg = rr3.FindingRegistry()
    reg.entries["C0001"] = _entry(**kw)
    rr3._update_finding_statuses(reg, 1, _Cfg())
    return reg.entries["C0001"]


class TestTheModelsWordAloneDoesNotClose:
    def test_an_unbacked_verified_flag_does_not_close(self, rr3):
        """THE FIX. `verified` True with no execution behind it must leave the
        entry where it is, not carry it to the terminal state."""
        e = _run(rr3)
        assert e["status"] != "CLOSED", (
            "a finding closed on the model's own VERIFIED flag, with no "
            f"falsifier verdict and no bugzilla verification: {e['status']}")
        assert e["status"] == "CONFIRMED", (
            f"the entry should stay CONFIRMED, not move to {e['status']}")

    def test_a_corroborated_entry_is_equally_refused(self, rr3):
        """CORROBORATED is the status the no-model-voting rule SUBSTITUTES when
        a model asks for CONFIRMED, so it is the exact state the archived
        defect was found in."""
        e = _run(rr3, status="CORROBORATED")
        assert e["status"] != "CLOSED", (
            "a CORROBORATED finding closed on the model's own flag; this is "
            "the shape of archived entry C0010")

    def test_a_vote_does_not_close_through_the_checks_on_its_repair(self, rr3):
        """THE 2ND DOOR, found by both reviewers of the free panel on 2026-12-26. A CONFIRM
        vote lands as CORROBORATED (`pf:271d3c78b6c2`), and ruff, mypy and bandit passing on its
        repair set `bugzilla_verified`. That shows that the repair breaks nothing, not that the
        finding is true, and the finding stood CLOSED as a tool's doing."""
        e = _run(rr3, status="CORROBORATED", bugzilla_verified=True)
        assert e["status"] == "CORROBORATED", (
            f"a finding that no test ever showed closed on the checks of its repair: {e}")
        assert e["bugzilla_verified"] is True       # what the checks found is kept
        e = _run(rr3, status="CORROBORATED", bugzilla_verified=True,
                 falsifier_verdict="CONFIRMED")
        assert e["status"] == "CLOSED", (
            f"its own test confirms it, and it did not close: {e['status']}")

    def test_the_string_form_of_the_claim_is_also_refused(self, rr3):
        """The parser accepts the string "TRUE" as well as the boolean, so a
        truthy non-boolean must not sneak past either."""
        e = _run(rr3, verified="TRUE")
        assert e["status"] != "CLOSED", (
            "a truthy non-boolean `verified` closed the finding")


class TestExecutionBackedClosuresStillHappen:
    """ANTI-VACUITY. Without these, the fix could be a blanket refusal to
    close anything and the suite above would still pass."""

    def test_a_confirmed_falsifier_still_closes(self, rr3):
        e = _run(rr3, falsifier_verdict="CONFIRMED")
        assert e["status"] == "CLOSED", (
            "an execution-backed finding no longer closes, so the fix has "
            f"disabled the close path rather than guarded it: {e['status']}")
        assert e.get("status_mechanism") == "verified_flag"

    def test_a_bugzilla_verification_still_closes(self, rr3):
        e = _run(rr3, bugzilla_verified=True)
        assert e["status"] == "CLOSED", (
            f"the bugzilla close-the-loop path no longer closes: {e['status']}")
        assert e.get("status_mechanism") == "bugzilla_close_loop"

    def test_a_voided_instrument_still_does_not_close(self, rr3):
        """The 2026-10-03 control must survive the new conjunct: a falsifier
        that ran and was shown not to discriminate is not a verification."""
        e = _run(rr3, falsifier_verdict="NON_DISCRIMINATING")
        assert e["status"] != "CLOSED"


#: Tests that say yes whether the defect is there or not (`pf:97547ecf3edd`, a test
#: that can only say yes counts as proof), and tests that look alike and can say no.
ONLY_YES = {
    "it asserts, then prints the word": (
        "x = 1\nassert x == 1, 'the defect'\nprint('FALSIFIED: the defect')\n"),
    "the same inside a function": (
        "def main():\n    x = 1\n    assert x == 1, 'the defect'\n"
        "    print('FALSIFIED')\nif __name__ == '__main__':\n    main()\n"),
    "each branch says yes in its own way": (
        "x = 1\nif x == 1:\n    print('FALSIFIED')\nelse:\n"
        "    raise AssertionError('not as described')\n"),
    "each branch says yes, inside the function it calls": (
        "def main():\n    x = 1\n    if x == 1:\n        print('FALSIFIED')\n"
        "    else:\n        raise AssertionError('not as described')\nmain()\n"),
    "each branch says yes, under the main guard": (
        "x = 1\nif __name__ == '__main__':\n    if x == 1:\n        print('FALSIFIED')\n"
        "    else:\n        assert False, 'not as described'\n"),
    "the word and the name of a guard in 1 message": (
        "x = 1\nassert x == 1, 'FALSIFIED: the guard lets it in'\nprint('FALSIFIED')\n"),
}
CAN_SAY_NO = {
    "it prints the word only where the defect shows": (
        "x = 1\nassert x > 0, 'setup'\nif x == 1:\n    print('FALSIFIED')\n"),
    "an assertion alone": "assert False, 'the defect'\n",
    "the word alone": "print('FALSIFIED')\n",
    "its assertion guards its own setup": (
        "x = 1\nassert x == 1, 'setup guard'\nprint('FALSIFIED')\n"),
    "it leaves early when the defect is gone": (
        "import sys\nx = 1\nif x != 1:\n    sys.exit(0)\n"
        "assert x == 1, 'the defect'\nprint('FALSIFIED')\n"),
}


class TestAYesThatCouldNotHaveBeenANoIsNoProof:
    """In the orchestrator run of 2026-12-25 the findings C0007, C0008 and C0011
    stood as proven by such tests, and 120 findings of the older runs do."""

    @pytest.mark.parametrize("form", ONLY_YES)
    def test_it_is_sent_back(self, rr3, form):
        reg = rr3.FindingRegistry()
        reg.entries["C0001"] = _entry(status="OPEN", verified=False,
                                      falsifier_code=ONLY_YES[form])
        rr3.apply_falsifier_verdicts(
            reg, 1, cfg=rr3.RunnerConfig(falsifier_gate_enabled=True),
            repo_root=str(REPO))
        e = reg.entries["C0001"]
        assert (e["falsifier_verdict"], e["status"] == "CONFIRMED") == ("ERROR", False)

    @pytest.mark.parametrize("form", CAN_SAY_NO)
    def test_one_that_can_say_no_still_proves(self, form):
        from bench.falsifier_verify import reverify_falsifier
        assert reverify_falsifier(CAN_SAY_NO[form]) == "CONFIRMED"

    def test_its_author_and_the_next_writer_are_told_why(self, rr3, monkeypatch):
        """It did run, so "did not run to a verdict" would be untrue, and would
        invite the same test again."""
        code = ONLY_YES["it asserts, then prints the word"]
        told = " ".join(rr3._rejection_lines(
            {"falsifier_verdict": "ERROR", "falsifier_code": code}))
        assert "so it can also say no" in told and "did not run" not in told
        broken = " ".join(rr3._rejection_lines(
            {"falsifier_verdict": "ERROR", "falsifier_code": "import nope_xyz"}))
        assert "did not run to a verdict" in broken

        # And the stronger writer that is asked for another test reads it too.
        asked = []
        monkeypatch.setattr(rr3, "dispatch_to_model",
                            lambda _mc, prompt, *_a, **_k: asked.append(prompt) or ("", 0.0))
        reg = rr3.FindingRegistry()
        reg.entries["C0001"] = _entry(
            status="UNCONFIRMED", verified=False, severity=0.9, escalated=True,
            falsifier_code=code, falsifier_verdict="ERROR")
        seats = types.SimpleNamespace(models=[types.SimpleNamespace(label="SIM-B", timeout=1)])
        rr3._apply_routing(reg, 1, seats, repo_root=str(REPO), cfg=types.SimpleNamespace(
            routing_enabled=True, test_article="", models=["SIM-B"]))
        assert asked and "Yours must be able to say no" in asked[0]


class TestTheVoteOf1ModelIsNoProof:
    """`pf:271d3c78b6c2`, the vote of 1 model can confirm a finding with the
    authority of a tool. 39 of 128 such votes in the archive were written down as a
    tool's proof although no test had fired."""

    @pytest.mark.parametrize("its_test, becomes", [
        ("", "CORROBORATED"), ("REFUTED", "CORROBORATED"),
        ("INTEGRITY_VIOLATION", "CORROBORATED"),
        ("NON_DISCRIMINATING", "CORROBORATED"),
        # Its own test never ran: this goes to a person, as before.
        ("ERROR", "UNCONFIRMED"), ("UNTOOLABLE", "UNCONFIRMED"),
    ])
    def test_a_vote_to_confirm_is_kept_as_support(self, rr3, monkeypatch,
                                                  its_test, becomes):
        monkeypatch.setattr(rr3, "dispatch_to_model", lambda *_a, **_k: (
            "CONFIRM C0001 | 0.97 | I read the code and it is so", 0.0))
        reg = rr3.FindingRegistry()
        reg.entries["C0001"] = _entry(status="OPEN", verified=False,
                                      falsifier_verdict=its_test)
        seats = [types.SimpleNamespace(label="CC2-SIM", timeout=1)]
        stats = rr3._verification_step(reg, 9, "x = 1\n", seats, rr3.RunnerConfig())
        e = reg.entries["C0001"]
        assert e["status"] == becomes and stats["confirmed"] == 0, (e["status"], stats)
        assert stats["corroborated"] == (becomes == "CORROBORATED")
        if becomes == "CORROBORATED":
            assert "CC2v:CONFIRM" in e["status_evidence"], "the vote is not named"


class TestAClosureAfterTheLastRoundSaysWhy:
    def test_the_settling_step_writes_its_reason(self, rr3):
        """7 of the 52 closures of the orchestrator run of 2026-12-25 had none
        (`pf:8b7ffa597439`, findings closed after the last round carry no reason)."""
        reg = rr3.FindingRegistry()
        reg.entries["C0001"] = _entry(falsifier_verdict="CONFIRMED")
        assert rr3._settle_confirmed_findings(reg, 5) == ["C0001"]
        e = reg.entries["C0001"]
        assert e["status"] == "CLOSED" and e["status_evidence"]
        assert e["status_mechanism"] == "post_convergence_settle"


class TestTheArchiveFigureIsRecomputed:
    """The numbers in the fix's comment may not outlive their evidence."""

    def test_the_unbacked_closure_count_is_still_what_the_comment_says(self):
        """The comment's 34 of 412 are the runs begun before the repair of 3 November
        2026 (commit a0eb9d00), and there only the closures by `verified_flag`. A run
        begun since may add closures of any kind, and not 1 of them without proof.
        Until 26 December both were counted together, so the first run after the
        repair turned this red with 45 closures, each of them CONFIRMED by a test."""
        if not LOGS.is_dir():
            pytest.skip("the log archive is not present here")
        before, since = [0, 0], [0, 0]                  # [without proof, all]
        for rep in sorted(LOGS.glob("*/*_report.json")):
            if "sandbox_harvest" in str(rep):
                continue
            try:
                d = json.loads(rep.read_text(errors="replace"))
            except Exception:                              # noqa: BLE001
                continue
            ents = ((d.get("registry") or {}).get("entries")) or {}
            if not isinstance(ents, dict):
                continue
            # A report that does not say when it began counts as new, where nothing
            # is excused.
            began = str(d.get("start_time") or "9")[:10]
            side = before if began < "2026-11-03" else since
            for e in ents.values():
                if not isinstance(e, dict):
                    continue
                if e.get("status") != "CLOSED":
                    continue
                if side is before and e.get("status_mechanism") != "verified_flag":
                    continue
                side[1] += 1
                if not (e.get("falsifier_verdict") == "CONFIRMED"
                        or e.get("bugzilla_verified")):
                    side[0] += 1
        if before[1] + since[1] == 0:
            pytest.skip("no archived closure uses the verified_flag mechanism")
        assert since[0] == 0, (
            f"{since[0]} of {since[1]} closures in the runs begun since the repair "
            f"have no proof behind them: the fix is not holding")
        assert before == [34, 412], (
            f"the runs before the repair now show {before[0]} of {before[1]} "
            f"unbacked closures, not 34 of 412. The archive changed: update the "
            f"comment at the CLOSED transition and this test together.")


class TestWhyTheFixWasNotFoldedBack:
    """A RATCHET ON THE FOLD-BACK QUESTION, which is the founder's to settle.

    The same gate sits in 4 other runners. None of them writes
    `falsifier_verdict` at all, so applying this conjunct there would make
    their close path unreachable -- disabling a feature rather than fixing one.
    If any of them later gains an execution path, the fold-back question
    becomes live and this test says so instead of letting it pass unnoticed.
    """

    @pytest.mark.parametrize("rel", SIBLINGS)
    def test_a_sibling_without_an_execution_path_is_left_alone(self, rel):
        f = REPO / rel
        if not f.is_file():
            pytest.skip(f"{rel} is not present")
        tree = ast.parse(f.read_text(errors="replace"))
        writes = sum(1 for n in ast.walk(tree)
                     if isinstance(n, ast.Assign)
                     and "'falsifier_verdict'" in ast.dump(n))
        assert writes == 0, (
            f"{rel} now writes `falsifier_verdict` in {writes} place(s), so it "
            f"HAS an execution path and the CLOSED gate there can and should "
            f"carry the same precondition as reference_runner_v3. This is the "
            f"fold-back decision recorded as the founder's; it is now live.")
