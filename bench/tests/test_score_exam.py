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


def _make_run(tmp_path: Path, entries: dict, name="exp99_widget_live"):
    run = tmp_path / f"{name}_20260101T000000Z"
    run.mkdir()
    (run / f"{name}_report.json").write_text(json.dumps({
        "experiment": name, "target_file": "/staged/AA-01-REF-01/AA-01-REF-01.md",
        "registry": {"entries": entries},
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
        monkeypatch.setattr(score_exam, "score", lambda run, key: {"pass_mark": {"passed": True}})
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
        assert "does not fail the exam" in exam["_convergence_criteria"]["fail_condition"]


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
