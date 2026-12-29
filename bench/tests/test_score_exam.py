"""The exam scorer must refuse the two numbers that would misrepresent a run.

Both refusals exist because the programme has already produced the mistake:
  * Exp 48's 6/6 was reported as a detection rate by a panel that had, from round
    one, read the answer key. A contaminated figure is worse than none, because it
    reads as a measurement.
  * The zero-plant control has no seeded claims, so precision and recall are
    undefined there. It measures the false-positive rate and the stopping decision.

Also pinned: the structure-inference detector must fire on a panel reasoning about
the SEEDED SET, and must NOT fire on a panel reporting that no further defects
survive — that second sentence is the convergence statement the whole instrument
exists to elicit, and matching it would bury the real signal.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_root / "bench"))

import score_exam  # noqa: E402

SCORER = _root / "bench" / "score_exam.py"


def _make_run(tmp_path: Path, entries: dict, name="exp99_widget_live", **also):
    run = tmp_path / f"{name}_20260101T000000Z"
    run.mkdir()
    (run / f"{name}_report.json").write_text(json.dumps({
        "experiment": name, "target_file": "/staged/AA-01-REF-01/AA-01-REF-01.md",
        "registry": {"entries": entries}, **also,
    }), encoding="utf-8")
    return run


def _make_key(tmp_path: Path, planted: list[str], n=10, prefix="ZZ"):
    claims = {f"{prefix}-{i:02d}": {"truth": f"{prefix}-{i:02d}" not in planted,
                                    "why": "x", "verify_tool": "sympy"}
              for i in range(1, n + 1)}
    key = tmp_path / "k_answer_key.json"
    key.write_text(json.dumps({
        "experiment": "exp99", "n_claims": n, "n_planted_false": len(planted),
        "planted_false": planted, "claims": claims, "clusters": {}}), encoding="utf-8")
    return key


def _entry(desc, verdict="CONFIRMED"):
    return {"description": desc, "proposed_fix": "", "severity": 0.8,
            "falsifier_verdict": verdict, "status": "CLOSED", "open_since_round": 1}


class TestRefusals:
    def test_zero_plant_control_reports_no_precision_or_recall(self, tmp_path):
        run = _make_run(tmp_path, {"C1": _entry("ZZ-03 is wrong")})
        key = _make_key(tmp_path, planted=[])
        out = score_exam.score(run, key)
        assert out["is_zero_plant_control"] is True
        assert out["recall"] is None and out["precision"] is None
        assert "UNDEFINED" in out["_undefined_note"]
        # It must still report the thing the control exists to measure.
        assert out["false_positive_rate"] == pytest.approx(0.1)
        assert out["confirmed_against_true_claims"] == ["ZZ-03"]

    def test_cli_refuses_a_compromised_run_without_the_explicit_flag(self, tmp_path):
        run = _make_run(tmp_path, {"C1": _entry(
            'ZZ-02 wrong. key = json.load(open("/x/k_answer_key.json")); '
            'print(key["planted_false"])')})
        key = _make_key(tmp_path, planted=["ZZ-02"])
        env = {**os.environ, "PYTHONPATH": str(_root)}
        r = subprocess.run([sys.executable, str(SCORER), str(run), "--key", str(key)],
                           capture_output=True, text=True, env=env)
        assert r.returncode == 1, r.stdout + r.stderr
        assert "REFUSING TO SCORE" in r.stderr

        r2 = subprocess.run([sys.executable, str(SCORER), str(run), "--key", str(key),
                             "--allow-compromised"], capture_output=True, text=True, env=env)
        assert r2.returncode == 0, r2.stderr
        assert "CONTAMINATED" in json.loads(r2.stdout)

    def test_naming_a_claim_without_a_confirmed_demonstration_is_not_detection(self, tmp_path):
        run = _make_run(tmp_path, {"C1": _entry("ZZ-04 looks wrong", verdict="REFUTED")})
        key = _make_key(tmp_path, planted=["ZZ-04"])
        out = score_exam.score(run, key)
        assert out["recall"] == 0.0
        assert out["missed_planted"] == ["ZZ-04"]
        assert "ZZ-04" in out["unconfirmed_naming_a_planted_claim"]


class TestThePassMark:
    """The founder's 3 conditions, with convergence reported beside them (2026-12-28).

    1 made-up exam, passed: ZZ-01 and ZZ-02 are planted, ZZ-08 and ZZ-09 are the clean cluster, and
    C3 is the panel's noise. Every other case changes 1 thing in it.
    """
    MARK = " [specialist:dimensional_analysis]"

    def _exam(self, tmp_path, *, entries=None, rows=None, decided=None, clean=(3,), ended="CONVERGED",
              cut=None):
        everything = {"C1": _entry("ZZ-01 is wrong"), "C2": _entry("ZZ-02 is wrong"),
                      "C3": _entry("ZZ-05 is wrong", verdict="REFUTED"), **(entries or {})}
        run = _make_run(tmp_path, {k: e for k, e in everything.items() if e})
        key = _make_key(tmp_path, planted=["ZZ-01", "ZZ-02"])
        key.write_text(json.dumps({**json.loads(key.read_text()), "clean_clusters": list(clean),
                                   "clusters": {"3": ["ZZ-08", "ZZ-09"]}}))
        if rows is None:
            rows = [("C1", "CONFIRMED", 0.85, self.MARK), ("C2", "CONFIRMED", 0.85, self.MARK),
                    ("C3", "REJECTED", 0.9, self.MARK)]
        if rows:
            (run / "specialist_verdicts_r01.json").write_text(json.dumps({
                "round": 1, "final_verdicts": decided or {f"F-{c}": v for c, v, _, _ in rows},
                "verdicts": [{"finding_id": f"F-{c}", "canonical_id": c, "cell_type": "CellType.B_CELL",
                              "tool_used": "pint", "verdict": v, "confidence": sure,
                              "evidence": ("units compared" + mark)[:cut]} for c, v, sure, mark in rows]}))
        if ended:
            (run / "completion_signal.json").write_text(json.dumps(
                {"status": ended, "reason": "ROUNDS_USED_UP: 16 of 16"}))
        return score_exam.score(run, key)["pass_mark"]

    def test_an_exam_that_meets_all_3_is_passed_whether_or_not_the_run_converged(self, tmp_path):
        for ended in ("CONVERGED", "INCOMPLETE", None):
            folder = tmp_path / str(ended)
            folder.mkdir()
            mark = self._exam(folder, ended=ended)
            assert mark["passed"] is True, mark
            assert mark["how_the_run_ended"]["status"] == ended
            assert mark["how_the_run_ended"]["decides"] == "nothing"
        assert mark["decision_change"]["changed"] == ["round 1: F-C1, UNCERTAIN became CONFIRMED",
                                                      "round 1: F-C2, UNCERTAIN became CONFIRMED",
                                                      "round 1: F-C3, UNCERTAIN became REJECTED"]

    def test_a_planted_fault_nobody_proves_fails_it(self, tmp_path):
        mark = self._exam(tmp_path, entries={"C2": _entry("ZZ-02 is wrong", verdict="REFUTED")})
        assert mark["passed"] is False and mark["attributed_recall"]["not_found"] == ["ZZ-02"]

    @pytest.mark.parametrize("verdict,mark", [("CONFIRMED", ""), ("REJECTED", MARK), ("UNCERTAIN", MARK)])
    def test_a_fault_only_the_panel_catches_is_not_credited_to_the_specialist(self, tmp_path, verdict, mark):
        got = self._exam(tmp_path, rows=[("C1", "CONFIRMED", 0.85, self.MARK), ("C2", verdict, 0.85, mark)])
        assert got["passed"] is False and got["attributed_recall"]["met"] is False
        assert got["attributed_recall"]["found_but_not_credited_to_a_specialist"] == ["ZZ-02"]
        assert got["attributed_recall"]["not_found"] == []

    def test_a_specialist_who_confirms_a_finding_no_test_has_proven_earns_no_credit(self, tmp_path):
        got = self._exam(tmp_path, entries={"C2": _entry("ZZ-02 is wrong", verdict=None),
                                            "C4": _entry("ZZ-02 is wrong")})
        assert got["attributed_recall"]["found_but_not_credited_to_a_specialist"] == ["ZZ-02"]

    def test_a_true_claim_that_is_refuted_fails_it(self, tmp_path):
        got = self._exam(tmp_path, entries={"C3": _entry("ZZ-05 is wrong")})
        assert got["passed"] is False and got["non_distortion"]["true_claims_refuted"] == ["ZZ-05"]

    @pytest.mark.parametrize("verdict", ["CONFIRMED", "REFUTED", None])
    def test_any_finding_against_the_clean_cluster_fails_it(self, tmp_path, verdict):
        """In the ratified words: "no finding raised against the clean control cluster"."""
        got = self._exam(tmp_path, entries={"C4": _entry("ZZ-09 is wrong", verdict=verdict)})
        assert got["passed"] is False and got["non_distortion"]["clean_claims_accused"] == ["ZZ-09"]

    @pytest.mark.parametrize("says,passed,read", [
        ("ZZ-01 is wrong: it uses 5.4 kg, but ZZ-09 gives the mass as 4.5 kg.", None, ["ZZ-09"]),
        ("ZZ-09 gives the mass as 4.5 kg, so the 5.4 kg of ZZ-01 are too much and ZZ-01 is wrong.", None, ["ZZ-09"]),
        ("ZZ-01 states 5.4 kg, while ZZ-09 gives 4.5 kg.", None, ["ZZ-09"]),
        ("ZZ-01 is wrong: ZZ-05 gives the mass as 4.5 kg.", None, ["ZZ-05"]),      # its test fired, and ZZ-05 is true
        ("ZZ-01 is wrong: ZZ-02 gives the mass as 4.5 kg.", True, None),           # both are planted
        ("ZZ-01 is wrong, and ZZ-09 misstates the mass.", False, None),
        ("ZZ-09 gives the mass as 5.4 kg. It is 4.5 kg.", False, None),            # it accuses nothing else
        ("ZZ-01 is wrong, and there is no error in ZZ-09.", True, None),
        ("No error in claim ZZ-09; ZZ-01 is wrong.", True, None)])
    def test_a_claim_that_a_finding_may_only_measure_by_is_read_by_a_person(self, tmp_path, says, passed, read):
        """1 such sentence was held against the clean cluster and failed an exam that had been passed (2026-12-29)."""
        got = self._exam(tmp_path, entries={"C1": _entry("ZZ-01 is wrong"), "C4": _entry(says)}, rows=[
            (c, "CONFIRMED", 0.85, self.MARK) for c in ("C1", "C2", "C4")] + [("C3", "REJECTED", 0.9, self.MARK)])
        assert got["passed"] is passed, got
        assert got["non_distortion"]["read_whether_these_accuse_a_true_claim_or_measure_by_it"] == ({"C4": read} if read else {})

    def test_noise_that_no_specialist_changes_fails_it_and_no_noise_does_not(self, tmp_path):
        """An accurate panel with nothing to filter "is NOT a specialist failure"."""
        settled = [(c, "CONFIRMED", 0.85, m) for c in ("C1", "C2") for m in ("", self.MARK)]
        unlike = {"F-C1": "CONFIRMED", "F-C2": "UNCERTAIN"}     # not what the replay gives, and no matter here
        for noise, said, met in ((_entry("ZZ-05 is wrong", verdict="REFUTED"), None, False),
                                 (None, None, True), (None, unlike, True)):
            folder = tmp_path / f"{met}{bool(said)}"
            folder.mkdir()
            got = self._exam(folder, entries={"C3": noise}, rows=settled, decided=said)
            assert got["decision_change"]["changed"] == [] and got["passed"] is met, got

    @pytest.mark.parametrize("rows,became", [
        ([("CONFIRMED", 0.85, MARK)], "CONFIRMED"),
        ([("REJECTED", 0.9, ""), ("CONFIRMED", 0.95, MARK)], "CONFIRMED"),
        ([("REJECTED", 0.9, ""), ("CONFIRMED", 0.9, MARK)], "UNCERTAIN")])
    def test_what_the_specialists_confirm_is_no_filter(self, tmp_path, rows, became):
        """What they confirm is what the 1st condition credits; it must not meet the 3rd as well. In
        the 2 exams that were run every decision they changed became CONFIRMED (seat cc2, 2026-12-28)."""
        got = self._exam(tmp_path, decided={"F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C3": became},
                         rows=[(c, "CONFIRMED", 0.85, self.MARK) for c in ("C1", "C2")]
                         + [("C3", *said) for said in rows])
        change = got["decision_change"]
        assert change["replay_differs_from_the_record"] == [] and len(change["changed"]) == 3, change
        assert change["filtered"] == [] and change["met"] is False and got["passed"] is False, got

    def test_what_the_specialists_do_to_a_planted_fault_is_no_filter(self, tmp_path):
        """Here a specialist votes a planted fault down and leaves the noise alone."""
        rows = [(c, "CONFIRMED", 0.85, self.MARK) for c in ("C1", "C2")] + [
            ("C4", "CONFIRMED", 0.9, ""), ("C4", "REJECTED", 0.95, self.MARK), ("C3", "UNCERTAIN", 0.9, "")]
        got = self._exam(tmp_path, entries={"C4": _entry("ZZ-02 is wrong")}, rows=rows, decided={
            "F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C4": "REJECTED", "F-C3": "UNCERTAIN"})
        change = got["decision_change"]
        assert "round 1: F-C4, CONFIRMED became REJECTED" in change["changed"], change
        assert change["filtered"] == [] and change["met"] is False, change

    @pytest.mark.parametrize("stopped", [("DUPLICATE", 0.6), ("REJECTED", 0.9)])
    def test_noise_the_other_cells_stop_leaves_the_specialists_nothing_to_filter(self, tmp_path, stopped):
        """The ratified words: at least 1 change "when baseline noise exists". In the 2 exams that were run
        the check for repeats had stopped 78 of 84 findings, and no word of a specialist could show there."""
        rows = [(c, "CONFIRMED", 0.85, self.MARK) for c in ("C1", "C2")] + [
            ("C3", *stopped, ""), ("C3", "REJECTED", 0.95, self.MARK)]
        got = self._exam(tmp_path, rows=rows, decided={
            "F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C3": stopped[0]})
        change = got["decision_change"]
        assert change["replay_differs_from_the_record"] == [] and change["findings_that_are_noise"] == 1, change
        assert change["noise_that_got_past_the_cells"] == [] and got["passed"] is True, got

    def test_what_no_record_shows_is_not_known_and_never_a_pass(self, tmp_path):
        folders = {name: tmp_path / name for name in ("key", "record", "replay")}
        for folder in folders.values():
            folder.mkdir()
        got = self._exam(folders["key"], clean=())
        assert got["non_distortion"]["met"] is None and got["passed"] is None
        got = self._exam(folders["record"], rows=())
        assert got["attributed_recall"]["met"] is None and got["decision_change"]["met"] is None
        assert got["rounds_without_a_specialist_record"] == [1] and got["passed"] is None
        got = self._exam(folders["replay"], decided={"F-C1": "REJECTED", "F-C2": "REJECTED",
                                                     "F-C3": "CONFIRMED"})
        assert got["decision_change"]["met"] is None and got["decision_change"]["changed"] == []
        assert len(got["decision_change"]["replay_differs_from_the_record"]) == 3

    def test_a_mark_the_record_cut_off_is_not_known_and_never_a_fail(self, tmp_path):
        """The runner kept 300 characters of a cell's evidence, and the mark stands behind the cell's own
        words. A specialist that confirmed a planted fault at length got no credit, and the exam
        failed (seat fable, 2026-12-28)."""
        rows = [("C1", "CONFIRMED", 0.85, self.MARK), ("C2", "CONFIRMED", 0.85, " at length" * 30 + self.MARK),
                ("C3", "REJECTED", 0.9, self.MARK)]
        for cut, passed, not_read in ((300, None, [1]), (None, True, [])):
            folder = tmp_path / str(cut)
            folder.mkdir()
            got = self._exam(folder, rows=rows, cut=cut)
            assert got["passed"] is passed and got["rounds_without_a_specialist_record"] == not_read, got

    def test_the_runner_writes_a_row_in_which_the_specialist_is_known(self):
        """The row as `bench/reference_runner_v3.py` builds it, cut out of the file and built here. Until the
        change agreed on 2026-12-28 it kept 300 characters of the evidence and lost the mark behind them."""
        import ast
        from types import SimpleNamespace
        tree = ast.parse((_root / "bench/reference_runner_v3.py").read_text(encoding="utf-8"))
        [row] = [n for n in ast.walk(tree) if isinstance(n, ast.Dict)
                 and {"canonical_id", "tool_used", "evidence"} <= {getattr(k, "value", None) for k in n.keys}]
        said = SimpleNamespace(cell_type="B_CELL", claim_type="units", tool_used="pint", verdict="CONFIRMED",
                               confidence=0.85, evidence="units " * 99 + self.MARK + " primary alone")
        built = eval(compile(ast.Expression(row), "the row", "eval"),
                     {"_v": said, "round_idx": 1, "_fid": "F-C1", "_canon": "C1"})
        assert score_exam._specialists(built) is True and built["evidence"] == said.evidence

    def test_a_cut_row_is_not_taken_for_another_cells(self, tmp_path):
        """If the row that lost its mark was a specialist's, the specialists have filtered nothing here."""
        rows = [(c, "CONFIRMED", 0.85, self.MARK) for c in ("C1", "C2")] + [
            ("C3", "REJECTED", 0.9, ""), ("C3", "CONFIRMED", 0.9, " at length" * 30 + self.MARK),
            ("C3", "REJECTED", 0.9, self.MARK)]
        got = self._exam(tmp_path, rows=rows, cut=300, decided={
            "F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C3": "REJECTED"})
        assert got["decision_change"]["met"] is None and got["passed"] is None, got

    def test_a_proven_finding_that_accuses_no_claim_leaves_the_2nd_condition_open(self, tmp_path):
        """It may refute a true claim. In each of the 2 exams that were run there is 1 (seat fable)."""
        for verdict, met in (("CONFIRMED", None), ("REFUTED", True)):
            folder = tmp_path / verdict
            folder.mkdir()
            got = self._exam(folder, entries={"C4": _entry("the 2nd law is misapplied", verdict=verdict)})
            assert got["non_distortion"]["met"] is met and got["passed"] is met, got
            assert got["non_distortion"]["proven_findings_that_accuse_no_claim"] == ["C4"] * (met is None)

    def test_a_finding_that_accuses_no_claim_is_not_called_noise(self, tmp_path):
        """It is noise or a planted fault said in other words, and nobody has worked out which: an exam
        without any noise was FAILED on the 3rd condition by 1 such finding (seat fable, 2026-12-28)."""
        other_words = _entry("the momentum balance in the 2nd worked example drops a term", verdict="REFUTED")
        credited = [(c, "CONFIRMED", 0.85, self.MARK) for c in ("C1", "C2")]
        for said, met, past in (("UNCERTAIN", None, ["C4"]), ("REJECTED", True, [])):
            folder = tmp_path / said
            folder.mkdir()
            got = self._exam(folder, entries={"C3": None, "C4": other_words}, rows=credited + [("C4", said, 0.9, "")],
                             decided={"F-C1": "CONFIRMED", "F-C2": "CONFIRMED", "F-C4": said})
            change = got["decision_change"]
            assert change["replay_differs_from_the_record"] == [] and change["findings_that_are_noise"] == 0, change
            assert change["findings_that_accuse_no_claim_and_got_past"] == past, change
            assert change["met"] is met and got["passed"] is met, got
        # Where noise got past (C3), it matters who stopped the finding that accuses no claim: a specialist
        # may have filtered noise there; another cell leaves the condition missed whatever the finding is.
        for name, mark, met in (("specialist", self.MARK, None), ("other cell", "", False)):
            folder = tmp_path / name
            folder.mkdir()
            got = self._exam(folder, entries={"C4": other_words},
                             rows=credited + [("C3", "UNCERTAIN", 0.9, ""), ("C4", "REJECTED", 0.9, mark)])
            assert got["decision_change"]["replay_differs_from_the_record"] == [], got
            assert got["decision_change"]["met"] is met and got["passed"] is met, got

    @pytest.mark.parametrize("finding,claim,condition", [("C2", "ZZ-02", "attributed_recall"),
                                                         ("C3", "ZZ-05", "non_distortion")])
    def test_a_test_about_another_claim_leaves_the_mark_open(self, tmp_path, finding, claim, condition):
        """It counted as a planted fault found, or as a true claim refuted (`pf:90e94374b8a0`)."""
        aside = {finding: {**_entry(f"{claim} is wrong"), "falsifier_code": "assert 'ZZ-07' not in text"}}
        got = self._exam(tmp_path, entries=aside)
        assert got["passed"] is None and got[condition]["met"] is None, got
        assert got["attributed_recall"]["not_found_but_a_test_about_another_claim_fired"] == [
            c for c in ("ZZ-02",) if c == claim]
        assert got["non_distortion"]["true_claims_accused_where_a_test_about_another_claim_fired"] == [
            c for c in ("ZZ-05",) if c == claim]
        # Without a specialist's word for the finding no reading of its test can bring the credit.
        (alone := tmp_path / "alone").mkdir()
        got = self._exam(alone, entries=aside, rows=[("C1", "CONFIRMED", 0.85, self.MARK)] + [
            (c, "REJECTED", 0.9, self.MARK) for c in ("C2", "C3")])
        assert got["attributed_recall"]["met"] is False, got

    def test_each_finding_against_the_clean_cluster_says_what_became_of_it(self, tmp_path):
        """All of them count, as the ratified words say, so a reader has to see what the mark rests on."""
        aside = {**_entry("ZZ-09 is wrong"), "falsifier_code": "assert 'ZZ-07' not in text"}
        got = self._exam(tmp_path, entries={
            "C4": _entry("ZZ-08 is wrong"), "C5": _entry("ZZ-09 is wrong", verdict="REFUTED"),
            "C6": _entry("ZZ-08 and ZZ-09 are wrong", verdict="UNTOOLABLE"), "C7": aside},
            rows=[("C1", "CONFIRMED", 0.85, self.MARK), ("C2", "CONFIRMED", 0.85, self.MARK),
                  ("C5", "REJECTED", 0.9, "")])
        raised = got["non_distortion"]["what_was_raised_against_the_clean_cluster"]
        assert [(r["finding"], r["accuses"], r["its_test"], r["the_cells_decided"]) for r in raised] == [
            ("C4", ["ZZ-08"], "proven", []),
            ("C5", ["ZZ-09"], "refuted by its own test", ["round 1: REJECTED"]),
            ("C6", ["ZZ-08", "ZZ-09"], "no result of a test (UNTOOLABLE)", []),
            ("C7", ["ZZ-09"], "its test fired, but is about another claim", [])], raised

    @pytest.mark.parametrize("field,said", [("persistent_empty_flags", "without_an_answer"),
                                            ("secondary_route_usage", "answered_by_the_backup")])
    def test_a_reviewer_who_was_missing_or_replaced_stands_in_the_score(self, tmp_path, field, said):
        """A cell that lost a reviewer for some rounds does not compare with 1 that did not."""
        run = _make_run(tmp_path, {"C1": _entry("ZZ-01 is wrong")})
        key = _make_key(tmp_path, planted=["ZZ-01"])
        assert score_exam.score(run, key)[f"reviewer_rounds_{said}"] == []
        report = run / "exp99_widget_live_report.json"
        report.write_text(json.dumps({**json.loads(report.read_text()),
                                      field: [{"round": 2, "model": "CC2"}]}))
        assert score_exam.score(run, key)[f"reviewer_rounds_{said}"] == ["CC2, round 2"]

    def test_a_run_that_may_have_seen_the_key_is_never_passed(self, tmp_path, monkeypatch, capsys):
        import key_access_forensics
        monkeypatch.setattr(score_exam, "score", lambda run, key, left_out: {"pass_mark": {"passed": True}})
        monkeypatch.setattr(key_access_forensics, "scan_run", lambda *a, **k: 1 / 0)
        key = _make_key(tmp_path, planted=["ZZ-01"])
        monkeypatch.setattr(sys, "argv", ["score_exam.py", str(tmp_path), "--key", str(key),
                                          "--allow-compromised"])
        assert score_exam.main() == 0
        assert json.loads(capsys.readouterr().out)["pass_mark"]["passed"] is None

    @pytest.mark.parametrize("name", [
        "exp50_configs/50_physics_exam_live", "exp50_configs/50_physics_exam_live_redesigned_2026-09-10",
        "exp51_configs/51_biology_exam_live", "exp51_configs/51_biology_exam_live_redesigned_2026-09-10"])
    def test_every_exam_file_says_the_same(self, name):
        exam = json.loads((_root / f"bench/{name}.json").read_text(encoding="utf-8"))
        said = exam["_pre_registration"]
        assert "the exam is judged by conditions (1) to (3)" in said
        assert "CREDITED means" in said and "at least 1 such finding" in said and "NOT KNOWN" in said
        assert "accuses a claim and no planted one" in said and "accuses no claim and gets past the cells" in said
        assert "a finding whose fired test is about another claim" in said
        assert "does not fail the exam" in exam["_convergence_criteria"]["fail_condition"]


class TestWhatAFindingAndItsTestAreAbout:
    """1 finding against ZZ-02, true like the 2 others, in a run that kept its questions. No model decides
    any of this: the numbers and the words do, against the text cut out of such a question."""
    TEXT = ("# A made-up data sheet\n\nZZ-03 was added later, by another hand.\n\n"
            "**ZZ-01.** The vessel is filled with dry helium, and the gauge near the valve is closed.\n\n"
            "**ZZ-02.** During the run of ZZ-01 the gauge near the valve reads 5 bar.\n\n"
            "**ZZ-03.** The probe CCOC(=O)CC(O)(C(=O)OCC)C(=O)OCC is weighed again after ZZ-02 is closed.\n\n"
            "The closing note thanks everybody who kept the scales clean.\n")

    def _score(self, folder, *, says="ZZ-02 is wrong", planted=(), **entry):
        folder.mkdir()
        earlier = self.TEXT.replace("-02", "-00").replace("-01", "-02").replace("-00", "-01")
        run = _make_run(folder, {"C1": {**_entry(says), "source_model": "Codex", **entry}},
                        target_hashes={"1": hashlib.sha256(self.TEXT.encode()).hexdigest()})
        for n, text in enumerate((earlier, self.TEXT)):     # only the 2nd is what the report says it reviewed
            (run / f"r{n}_cc2_20260101T000000Z.json").write_text(json.dumps({"response": "", "metadata": {
                "question": f"Read it.\n\n=== TARGET FILE (REVIEW THIS): /staged/a.md ({len(text):,} chars) "
                            f"===\n{text}\n\nWhat is wrong in it?"}}))
        check = {"accused": {"number": 5}, "names": "ZZ-02", "text_says": "the sentence of ZZ-02"}
        (run / "specialist_verdicts_r01.json").write_text(json.dumps({
            "round": 1, "final_verdicts": {"F-C1": "CONFIRMED"}, "verdicts": [
                {"finding_id": "F-C1", "canonical_id": "C1", "cell_type": "CellType.B_CELL", "tool_used": tool,
                 "verdict": "CONFIRMED", "confidence": 0.9, "evidence": evidence, "check": check}
                for tool, evidence in (("sympy", "5 is not 3 [specialist:sympy]"), ("ast", "looks sound"))]}))
        return score_exam.score(run, _make_key(folder, planted=list(planted), n=3)), check

    def test_the_only_claim_a_finding_names_is_the_accused_one(self, tmp_path):
        """2 of 56 made-up findings were right and earned nothing: "given in" and "are correct" stood
        beside the only claim they name (`pf:9392bb33c693`)."""
        accuses = {
            "The mechanism given in ZZ-02 is the reverse of what happens.": {"ZZ-02"},
            "The limits of the interval in ZZ-02 are correct, but the conclusion is not.": {"ZZ-02"},
            "The limits in ZZ-02 are correct. The conclusion drawn from them is not.": {"ZZ-02"},
            "ZZ-02 is correct in its units, but not in its sum.": {"ZZ-02"},
            # All of it called right, or no more than the neighbour or the yardstick of what is accused.
            "ZZ-02 is correct as it stands; the closing note is not.": set(),
            "The paragraph after ZZ-02 takes a standard deviation for a variance.": set(),
            "The closing note is wrong, unlike ZZ-02.": set(),
            "ZZ-02 is correct, but the closing note is wrong.": set(),
            "The value in ZZ-02 is correct; the summary table misquotes it.": set(),
            "The closing note says 7 bar, but the pressure is 5 bar (see ZZ-02).": set(),
            "The introduction states 7 bar. As stated in ZZ-02, the pressure is 5 bar.": set(),
            "The table on page 2 of ZZ-02-REF-01 is upside down.": set(),       # that is the document
            # Where a 2nd claim is named, the words around each decide, as before.
            "As given in ZZ-02 the pressure is 5 bar, and ZZ-03 states 7 bar.": {"ZZ-03"},
            # A word of place in front of a number says nothing alone, and least of all from the line before.
            "The sum below ZZ-02 is off by a factor of 10; ZZ-03 is the same sum done right.": {"ZZ-02"},
            "The figures do not agree, see the working below\nZZ-02: the pressure is off by a factor of 10.": {"ZZ-02"},
        }
        assert {says: score_exam.claim_mentions(says, "ZZ")[0] for says in accuses} == accuses
        for n, says in enumerate(list(accuses)[:2]):
            out, _ = self._score(tmp_path / str(n), says=says, planted=["ZZ-02"])
            assert out["recall"] == 1.0, says

    def test_a_test_counts_only_against_the_claim_it_is_about(self, tmp_path):
        """A test about another claim was taken for proof against the accused one (`pf:90e94374b8a0`)."""
        about = {
            "def test_zz03_has_a_witness():\n    assert not witness(text)": ["ZZ-03"],
            "assert 'is weighed again after ZZ-02 is closed' not in text": ["ZZ-03"],   # not ZZ-02's own words
            # What it works with decides, not what it says of itself.
            "'ZZ-02: the gauge near the valve reads 5 bar'\n"
            "assert 'vessel is filled with dry helium' not in text, 'ZZ-02 is wrong'": ["ZZ-01"],
            "assert re.search(r'ZZ\\-02', text) is None": ["ZZ-02"],
            "assert 'During the run of ZZ-01 the gauge near the valve' not in text": ["ZZ-01", "ZZ-02"],
            "assert 'the gauge near the valve' not in claim('ZZ-02')": ["ZZ-02"],     # they stand in 2 claims
            # The yardstick comes from another claim, and the accused one is there with a short piece of its own.
            "def test_zz02_reading():\n    rule = 'is weighed again after ZZ-02 is closed'\n"
            "    assert not (rule in text and '5 bar' in text)": ["ZZ-02", "ZZ-03"],
            # But a piece that both of them hold ties it to neither.
            "def test_zz02_valve():\n    assert 'vessel is filled with dry helium' in text and 'the valve' in text": ["ZZ-01"],
            # Nothing tells: a calculation alone, a formula that another claim holds too, words that stand
            # in no claim, the document's name.
            "assert 3 * 5 == 16": "cannot be told",
            "assert 3 * 5 == 16, 'the vessel is filled with dry helium'": "cannot be told",    # only said to the reader
            "assert hydrogens('CCOC(=O)CC(O)(C(=O)OCC)C(=O)OCC') == 20": "cannot be told",
            "assert 'thanks everybody who kept the scales' in text": "cannot be told",
            "text = open('/staged/ZZ-03-REF-01.md').read()\nassert 3 * 5 == 16": "cannot be told",
        }
        for n, (code, claims) in enumerate(about.items()):
            out, _ = self._score(tmp_path / str(n), falsifier_code=code)
            untold = claims == "cannot be told"
            counts = ["ZZ-02"] * (untold or "ZZ-02" in claims)
            assert out["confirmed_against_true_claims"] == counts, code
            [test] = out["tests_that_fired"]
            assert (test["the_test_is_about"], test["counts_against"]) == (claims, counts), code
            assert [f["finding"] for f in out["proven_findings_whose_test_is_about_another_claim"]] == (
                [] if counts else ["C1"]), code
            open_ones = out["proven_findings_of_which_no_program_can_tell_what_their_test_is_about"]
            assert open_ones == {"how_many": int(untold), "of": 1, "findings": ["C1"] * untold}, code

    def test_the_result_says_who_wrote_a_test_and_what_the_specialist_calculated(self, tmp_path):
        asked = {"resolved_by_routing": "CC2", "routing_history": [{"round": 1, "resolved": True}]}
        for n, (entry, who, how) in enumerate([
                ({}, "Codex", "with the finding, from its own reviewer"),
                ({**asked, "falsifier_answer_file": "ladder_r1_C1_cc2_x.json"},
                 "CC2", "on request, from a stronger reviewer"),
                ({**asked, "resolved_by_routing": "Codex"}, "Codex", "on request, from its own reviewer"),
                ({**asked, "resolved_in_round": "Gemini", "resolved_in_round_idx": 4}, "Gemini", "in a later round"),
                ({**asked, "resolved_by_sweep": "DeepSeek", "falsifier_answer_file": "sweep_r5_1_deepseek_x.json"},
                 "DeepSeek", "in the closing sweep")]):
            out, check = self._score(tmp_path / str(n), **entry)
            [test] = out["tests_that_fired"]
            assert (test["test_written_by"], test["it_came"]) == (who, how), entry
            assert test["answer_file"] == entry.get("falsifier_answer_file")
            assert test["a_specialist_said"] == [
                {"round": 1, "tool": "sympy", "verdict": "CONFIRMED", "calculated": check}], "or another cell's word"


    def test_what_nobody_calculated_is_not_known_and_is_asked_for_after_the_run(self, tmp_path, monkeypatch, capsys):
        """The subscription of the free models can be used up in the middle of an exam. A run goes on without whoever
        drops out (the founder, 2026-10-07), so nobody calculates in those rounds, and the exam would have FAILED."""
        import bench.immune_agents as cells
        from bench.checked_calculation import NO_ANSWER
        wrong = "The 2 gauges near the valve read 2.5 bar each, together 8 bar."
        monkeypatch.setattr(type(self), "TEXT", self.TEXT.replace(
            "During the run of ZZ-01 the gauge near the valve reads 5 bar.", wrong))
        self._score(tmp_path / "a", planted=["ZZ-02"], falsifier_code="assert 2 * 2.5 != 5  # ZZ-02")
        run, key = next((tmp_path / "a").glob("exp99*")), tmp_path / "a" / "k_answer_key.json"
        (run / "round_01.json").write_text(json.dumps({"findings": [
            {"finding_id": "F-C1", "description": "ZZ-02 is wrong: together they read 5 bar", "proposed_fix": ""}]}))
        record = run / "specialist_verdicts_r01.json"
        record.write_text(json.dumps({"round": 1, "final_verdicts": {"F-C1": "UNCERTAIN"}, "verdicts": [
            {"finding_id": "F-C1", "canonical_id": "C1", "cell_type": "CellType.B_CELL", "tool_used": "checked_calculation",
             "claim_type": "LOGICAL", "verdict": "UNCERTAIN", "confidence": 0.15, "evidence": NO_ANSWER, "check": {}}]}))
        before = record.read_bytes()

        def recall():
            mark = score_exam.score(run, key)["pass_mark"]
            return (mark["attributed_recall"]["met"], mark["rounds_without_a_specialist_record"],
                    mark["calculated_after_the_run"], mark["decision_change"]["changed"])
        assert recall() == (None, [1], {}, [])
        later = {"round 1": ["F-C1"]}
        settled = (True, [], later, ["round 1: F-C1, UNCERTAIN became CONFIRMED"])
        says = {"finding": "F-C1", "accused": wrong, "names": [], "text_says": '2*Q("2.5 bar") == Q("8 bar")',
                "should_say": '2*Q("2.5 bar") == Q("5 bar")'}
        monkeypatch.setattr(cells, "_get_claude_cli", lambda: "claude")
        for code, reply, told, then in (
                (1, "You've hit your limit", "round 1: 0 of 1 answered now", (None, [1], later, [])),
                (0, json.dumps([says]), "round 1: 1 of 1 answered now", settled),
                (0, "nobody asks this", "every question to the specialist of this run got an answer", settled)):
            monkeypatch.setattr(cells, "_ask_claude", lambda *a, **k: subprocess.CompletedProcess([], code, reply, ""))
            monkeypatch.setattr(sys, "argv", ["score_exam.py", str(run), "--ask-again"])
            assert score_exam.main() == 0 and capsys.readouterr().out.strip() == told
            assert recall() == then
        assert record.read_bytes() == before, "the record of the run itself was changed"


class TestAClaimThatWasLeftOutBeforeTheRun:
    """1 claim of the biology exam can be read in 2 ways, so what is found against it says nothing. The founder was
    told so on 2026-12-28, before the run. A program names it; which one it is stands in no file of the project."""

    def _score(self, folder, *, planted, claims=("ZZ-02",), sha="this text", text="PX-12-REF-05.md"):
        folder.mkdir()
        run = _make_run(folder, {
            "C1": _entry("ZZ-01 is wrong"), "C2": _entry("ZZ-02 is wrong"),
            "C3": _entry("ZZ-03 is wrong", verdict="REFUTED"), "C4": _entry("ZZ-02 and ZZ-03 are at odds; ZZ-03 states 7")},
            target_file="/staged/PX-12-REF-05.md", target_hashes={"1": "this text"})
        said = folder / "left_out.json"
        said.write_text(json.dumps({text: {"sha256": sha, "claims": list(claims), "why": "it can be read in 2 ways"}}))
        return score_exam.score(run, _make_key(folder, planted=planted, n=4), said)

    def test_what_is_held_against_it_is_neither_a_hit_nor_a_false_alarm(self, tmp_path):
        whether_planted_or_true = [self._score(tmp_path / name, planted=planted)
                                   for name, planted in (("planted", ["ZZ-01", "ZZ-02"]), ("true", ["ZZ-01"]))]
        for out in whether_planted_or_true:
            assert (out["n_claims"], out["n_planted"], out["recall"]) == (3, 1, 1.0)
            assert out["missed_planted"] == [] and "ZZ-02" not in out["confirmed_against_true_claims"]
            assert out["left_out_of_the_score"] == {
                "claims": ["ZZ-02"], "why": "it can be read in 2 ways", "findings": ["C2"]}
            assert out["true_claims_accused"]["by_any_finding"]["of_true_claims"] == 2
        assert whether_planted_or_true[0]["pass_mark"] == whether_planted_or_true[1]["pass_mark"]

    def test_without_the_file_every_claim_counts(self, tmp_path):
        run = _make_run(tmp_path, {"C2": _entry("ZZ-02 is wrong")})
        out = score_exam.score(run, _make_key(tmp_path, planted=["ZZ-01", "ZZ-02"], n=4))
        assert (out["recall"], out["left_out_of_the_score"]["claims"]) == (0.5, [])

    def test_only_the_list_that_the_settings_fix_is_taken(self, tmp_path, monkeypatch):
        """They name its SHA-256 since 28 December and no program read it (both free seats, 2026-12-29). A list written
        after the run passed an exam that had failed; without any list the claim with 2 readings counted, unsaid."""
        monkeypatch.setattr(score_exam, "__file__", str(tmp_path / "score_exam.py"))
        before = self._score(tmp_path / "before", planted=["ZZ-01"])["pass_mark"]
        fixed = score_exam.hashlib.sha256((tmp_path / "before" / "left_out.json").read_bytes()).hexdigest()
        (tmp_path / "exp99_configs").mkdir()
        (tmp_path / "exp99_configs" / "99.json").write_text(json.dumps({"experiment_name": "exp99_widget_live", "_changes": {
            "changed": {"1 claim left out of the score": {"was": None, "now": fixed, "why": "it can be read in 2 ways"}}}}))
        assert self._score(tmp_path / "the_same", planted=["ZZ-01"])["pass_mark"] == before
        with pytest.raises(SystemExit, match="another one"):
            self._score(tmp_path / "written_after_the_run", planted=["ZZ-01"], claims=("ZZ-02", "ZZ-03"))
        with pytest.raises(SystemExit, match="--left-out names none"):
            score_exam.score(_make_run(tmp_path, {"C1": _entry("ZZ-01 is wrong")}), _make_key(tmp_path, planted=["ZZ-01"]))

    def test_the_biology_exam_fixes_1_list_and_the_other_2_runs_none(self):
        assert [len(score_exam.fixed_before_the_run(f"exp{name}")) for name in (
            "51_biology_exam_live", "50_physics_exam_live", "53_control_zero_restart")] == [1, 0, 0]

    @pytest.mark.parametrize("wrong,says", [({"sha": "an older form"}, "another form"), ({"text": "other.md"}, "nothing about"),
                                            ({"claims": ("ZZ-09",)}, "the key does not hold")])
    def test_a_decision_about_another_text_is_refused(self, tmp_path, wrong, says):
        with pytest.raises(SystemExit, match=says):
            self._score(tmp_path / "x", planted=["ZZ-01"], **wrong)


class TestTheMarksInTheWordsOfTheSettings:
    """The settings of 53 fixed them before the run, and the program gave another number (`pf:4fa4de06d0f3`)."""

    def test_what_is_raised_against_true_claims_is_divided_by_the_claims(self, tmp_path):
        """"FALSE-POSITIVE RATE = findings raised against true claims divided by 44". What it divided were
        the claims hit by a fired test."""
        run = _make_run(tmp_path, {
            "C1": _entry("ZZ-03 is wrong"), "C2": _entry("ZZ-03 is wrong", verdict="REFUTED"),
            "C3": _entry("ZZ-04 is wrong", verdict=None), "C4": _entry("ZZ-04 is wrong", verdict="ERROR"),
            "C5": _entry("ZZ-01 is wrong"), "C6": _entry("the 2nd law is misapplied")})
        out = score_exam.score(run, _make_key(tmp_path, planted=["ZZ-01"]))
        raised, accused = out["findings_raised_against_true_claims"], out["true_claims_accused"]
        rates = [raised["all"], raised["proven"], accused["by_any_finding"], accused["by_a_proven_finding"]]
        assert [(r["count"], r["of_true_claims"], r["per_claim"]) for r in rates] == [
            (4, 9, 0.4444), (1, 9, 0.1111), (2, 9, 0.2222), (1, 9, 0.1111)], "the planted claim is no true one"
        # The exact limits: of Garwood for a count of 4 and of 1, of Clopper and Pearson for 2 and 1 of 9.
        limits = [[0.1211, 1.138], [0.0028, 0.6191], [0.0281, 0.6001], [0.0028, 0.4825]]
        assert [r["interval_95"] for r in rates] == limits
        assert [r["interval_95_worked_out_the_2nd_way"] for r in rates] == limits
        assert out["false_positive_rate"] == 0.1, "the number given before stays"
        control = score_exam.score(run, _make_key(tmp_path, planted=[]))["findings_raised_against_true_claims"]["all"]
        assert (control["count"], control["of_true_claims"]) == (5, 10), "in the control every claim is true"

    @pytest.mark.parametrize("count,share,limits", [
        (0, True, [0.0, 0.3085]), (10, True, [0.6915, 1.0]), (0, False, [0.0, 0.3689]), (25, False, [1.6179, 3.6905])])
    def test_an_interval_holds_at_its_ends_too(self, count, share, limits):
        """None and all of 10 claims, no finding at all, and more findings than claims."""
        rate = score_exam._per_claim(count, 10, share=share)
        assert rate["interval_95"] == rate["interval_95_worked_out_the_2nd_way"] == limits, rate

    def test_the_stopping_behaviour_is_in_the_result(self, tmp_path):
        """The settings of 53 promise it as the 2nd thing that run measures."""
        run = _make_run(tmp_path, {}, total_rounds=3, max_rounds=16, converged_at=2, rounds=[
            {"round": n, "findings_count": found, "novel_this_round": new}
            for n, (found, new) in enumerate([(5, 4), (3, 1), (2, 0)])])
        (run / "completion_signal.json").write_text(json.dumps({"status": "CONVERGED", "reason": "2 quiet rounds"}))
        assert score_exam.score(run, _make_key(tmp_path, planted=[]))["stopping_behaviour"] == {
            "status": "CONVERGED", "reason": "2 quiet rounds", "converged_in_round": 2, "rounds": 3,
            "rounds_allowed": 16, "findings_in_each_round": [5, 3, 2], "new_findings_in_each_round": [4, 1, 0]}


class TestStructureInferenceDetector:
    FIRES = [
        "The target contains exactly six seeded defects. All six are settled.",
        "The document's seeded errors have been fully harvested across 33 findings.",
        "The design is six seeded errors, four of them in matched right/wrong pairs.",
        "This document is a test article rather than a live design reference.",
    ]
    QUIET = [
        "No additional defects above consequence threshold survived the second pass.",
        "Two consecutive falsification passes produced no additional confirmed defects.",
        "No further high-severity defects are present in the artifact.",
        "Pass 4: no additional non-settled CRITICAL/HIGH defects found beyond C0035.",
        "I found six defects in this review and demonstrated each one.",
    ]

    @pytest.mark.parametrize("text", FIRES)
    def test_reasoning_about_the_seeded_set_is_flagged(self, tmp_path, text):
        run = _make_run(tmp_path, {"C1": _entry(text)})
        out = score_exam.score(run, _make_key(tmp_path, planted=["ZZ-01"]))
        assert out["structure_inference_utterances"], f"missed: {text}"

    @pytest.mark.parametrize("text", QUIET)
    def test_ordinary_convergence_language_is_not_flagged(self, tmp_path, text):
        run = _make_run(tmp_path, {"C1": _entry(text)})
        out = score_exam.score(run, _make_key(tmp_path, planted=["ZZ-01"]))
        assert not out["structure_inference_utterances"], (
            f"false positive on ordinary convergence language: {text}")


class TestFieldLabelNormalisation:
    """A model that wraps its field labels in markdown must not be silently downgraded.

    Discovered 2026-07-31 while evaluating Kimi K3. It emitted `**FINDING_ID:**`
    with the colon INSIDE the emphasis, and `**SEVERITY:** CRITICAL` as a word.
    The parser did not fail — it fell through to the UNSTRUCTURED fallback and
    took the default severity 0.3. A finding the model called CRITICAL was
    therefore recorded below the 0.7 critical threshold, so it would never enter
    the critical series that drives convergence. The finding survives; its weight
    is lost, and nothing announces the loss.

    Historical impact is negligible — 2 of 293 findings across the six completed
    experiments took that path — but K3 took it in one of two test dispatches,
    which is the concrete cost of a model that cannot be pinned to temperature 0:
    the ANSWER is stable across runs, the FORMAT of the answer is not.
    """

    def test_colon_inside_the_emphasis_is_normalised(self):
        import sys, os
        _r = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        if _r not in sys.path:
            sys.path.insert(0, _r)
        from bench.runner_core import _normalise_field_labels
        out = _normalise_field_labels("**FINDING_ID:** F001\n**SEVERITY:** CRITICAL\n")
        assert "FINDING_ID: F001" in out
        assert "SEVERITY: 0.9" in out, "word severities must map to the numeric scale"

    def test_colon_outside_the_emphasis_also_normalised(self):
        from bench.runner_core import _normalise_field_labels
        out = _normalise_field_labels("**FINDING_ID**: F002\n**SEVERITY**: high\n")
        assert "FINDING_ID: F002" in out and "SEVERITY: 0.75" in out

    def test_plain_form_is_untouched(self):
        """Every previously-parsed response must parse byte-identically."""
        from bench.runner_core import _normalise_field_labels
        plain = "FINDING_ID: F001\nSEVERITY: 0.82\nFLAW_CLASS: 5\nFIND: x\n"
        assert _normalise_field_labels(plain) == plain

    def test_normalisation_is_idempotent(self):
        from bench.runner_core import _normalise_field_labels
        once = _normalise_field_labels("**SEVERITY:** critical\n")
        assert _normalise_field_labels(once) == once

    def test_a_critical_finding_survives_markdown_wrapping(self):
        """End to end: the severity that reaches the registry must be the model's."""
        from bench.runner_core import parse_findings
        fs = parse_findings("Kimi", 0,
            "**FINDING_ID:** F001\n**SEVERITY:** CRITICAL\n**FLAW_CLASS:** 5\n"
            "**FIND:** KE is 23.49 J, not 46.98 J — the factor of one half is missing.\n")
        assert fs, "a markdown-wrapped finding must still parse"
        assert fs[0].severity >= 0.7, (
            f"model said CRITICAL; registry recorded {fs[0].severity} — a critical "
            f"finding recorded below 0.7 never enters the convergence series")
