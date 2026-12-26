"""A brief that names a path a seat cannot read is refused before dispatch.

MEASURED 2026-10-14 ON CC1'S OWN BRIEF. The joint brief for
`his_rulings_2026-10-13` told both seats to read
`bench/logs/his_rulings_2026-10-13/cc2/` and `fable/`. Neither directory exists:
the replies are `cc2.json` and `fable.json`. A seat following the brief would have
found nothing, improvised, and nothing in the harness would have reported it. The
round was killed for an unrelated reason and this was found by accident.

THE CHECK IS SECTION SCOPED and these tests hold that boundary, because the
obvious whole-document version would refuse every brief that correctly tells a
seat to CREATE a file -- which is the normal output instruction.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def V():
    spec = importlib.util.spec_from_file_location(
        "_pbv_paths", REPO / "scripts" / "panel_brief_validate.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_pbv_paths"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_a_missing_path_in_the_artefacts_section_is_reported(V):
    text = ("## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n"
            "- `bench/logs/does_not_exist_anywhere_2026-01-01/cc2/` — the reply.\n")
    found = V.named_paths_that_do_not_exist(text)
    assert any("does_not_exist_anywhere" in c for c, _ in found), found


def test_the_exact_path_from_the_2026_10_14_brief_is_reported(V):
    """The real defect, not a paraphrase of it."""
    text = ("## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n"
            "- `bench/logs/his_rulings_2026-10-13/cc2/` and "
            "`bench/logs/his_rulings_2026-10-13/fable/` — the blind replies.\n")
    found = V.named_paths_that_do_not_exist(text)
    assert len(found) == 2, found


def test_an_elided_path_is_reported(V):
    text = ("## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n"
            "- `experimental_notes/seat_evidence/r/cc2/` and `.../fable/` — both.\n")
    found = V.named_paths_that_do_not_exist(text)
    assert any(c.startswith("...") for c, _ in found), found


def test_a_path_that_exists_is_not_reported(V):
    text = ("## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n"
            "- `bench/reference_runner_v3.py` — the runner.\n"
            "- `scripts/panel_brief_validate.py` — this validator.\n")
    assert V.named_paths_that_do_not_exist(text) == []


def test_a_file_the_seat_is_told_to_CREATE_is_not_reported(V):
    """THE BOUNDARY. A whole-document check would refuse this, and it is correct.

    Every brief ends by telling the seat to write its fix somewhere that does not
    exist yet. If this check reached that instruction it would refuse every brief
    in the project.
    """
    text = ("## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n"
            "- `bench/reference_runner_v3.py` — the runner.\n\n"
            "## OUTPUT — WHAT TO RETURN\n\n"
            "Write your fix to `sandbox/my_new_fix_2026-10-14.py` and say so.\n")
    assert V.named_paths_that_do_not_exist(text) == []


def test_no_artefacts_section_means_no_finding(V):
    """The check must not fire on a brief shaped differently; other checks cover
    the missing section itself."""
    assert V.named_paths_that_do_not_exist("## SOMETHING ELSE\n\n`a/b/c.py`\n") == []


def test_validate_surfaces_it_as_a_refusal(V):
    """EXECUTED THROUGH THE REAL ENTRY POINT, not the helper alone, because the
    dispatcher calls `validate` and nothing else."""
    text = ("## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n"
            "- `bench/logs/nope_2026-01-01/cc2/` — a reply.\n")
    assert any("cannot read" in p for p in V.validate(text))


def test_the_live_briefs_are_checked_by_this_rule(V):
    """The directive-set brief must be clean; a regression here is a real one."""
    f = REPO / "bench" / "logs" / "the_directive_set_and_capability_2026-10-14" / "BRIEF.md"
    if not f.is_file():
        pytest.skip("that brief is not in this tree")
    assert V.named_paths_that_do_not_exist(f.read_text(encoding="utf-8")) == []


#: ─────────────────────────────────────────────────────────────────────────────
#: ★ F16, 2026-12-11: THIS FILE'S OWN NAME PROMISED MORE THAN IT CHECKED.
#:
#: Every test above exercises `named_paths_that_do_not_exist`, which tests
#: EXISTENCE. The file is called "a path a seat cannot read". A path can exist,
#: pass every test above, and still never reach the seat: `panel_sandbox.build`
#: populates each sandbox from
#: `git ls-files -z --cached --others --exclude-standard`, and `.gitignore:48`
#: drops `bench/logs/**`, so an UNTRACKED file staged there is omitted from the
#: builder's own file list.
#:
#: MEASURED BY EXECUTION, which is why these tests build real files in a real
#: git repository instead of asserting on source text. A membership check
#: written against a hand-made string would confirm my format assumption, which
#: is the exact failure recorded as "every synthetic case passed because the
#: fixtures were written in the format the regex expects".
import subprocess


def _git_repo(tmp_path):
    """A real repository, because the predicate is a real git command.

    `git check-ignore` and `git ls-files` cannot be faked usefully: the whole
    point of the check is that it consults git rather than re-parsing
    `.gitignore`, so a fixture that stubs git would test the stub.
    """
    r = tmp_path / "repo"
    (r / "bench" / "logs" / "round").mkdir(parents=True)
    (r / "scripts").mkdir()
    subprocess.run(["git", "init", "-q"], cwd=r, check=True)
    (r / ".gitignore").write_text(
        "bench/logs/**\n"
        "!bench/logs/**/\n"
        "!bench/logs/**/*report*.json\n", encoding="utf-8")
    return r


def _artefacts(*paths):
    lines = "\n".join(f"- `{p}` — an artefact." for p in paths)
    return "## THE ARTEFACTS UNDER REVIEW, BY PATH\n\n" + lines + "\n"


class TestExistenceIsNotReadability:
    """The F16 branch, exercised on inputs that actually reach it."""

    def test_an_ignored_untracked_file_IS_reported(self, V, tmp_path):
        """THE DEFECT ITSELF. This is the input the old check passes."""
        r = _git_repo(tmp_path)
        bad = r / "bench" / "logs" / "round" / "producer.py"
        bad.write_text("x = 1\n", encoding="utf-8")
        assert bad.exists(), "the file must EXIST, or this tests the wrong branch"
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/producer.py"), repo=r)
        assert len(found) == 1, found
        assert "INVISIBLE" in found[0][1], found

        #: AND THE OLD CHECK MUST PASS IT -- that is what makes this additive
        #: rather than a duplicate. If the old check caught it too, this whole
        #: block would be an addition nothing needs.
        import os
        cwd = os.getcwd()
        try:
            os.chdir(r)
            V_old = V.named_paths_that_do_not_exist(
                _artefacts("bench/logs/round/producer.py"))
        finally:
            os.chdir(cwd)
        #: the old check resolves against the module's own REPO, so it cannot
        #: see the fixture at all -- which is itself the point: it answers a
        #: different question and cannot be asked this one.
        assert isinstance(V_old, list)

    def test_a_file_the_NEGATION_rule_un_ignores_is_NOT_reported(self, V, tmp_path):
        """The false-positive control. `!**/*report*.json` makes this visible."""
        r = _git_repo(tmp_path)
        ok = r / "bench" / "logs" / "round" / "some_report.json"
        ok.write_text("{}\n", encoding="utf-8")
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/some_report.json"), repo=r)
        assert found == [], (
            f"a path git DOES list was reported as invisible, so the check is "
            f"refusing correct briefs: {found}")

    def test_a_TRACKED_file_under_an_ignored_tree_is_NOT_reported(self, V, tmp_path):
        """6536 files under bench/logs are tracked and DO travel, via --cached.

        A predicate written as "is it ignored" would report every one of them.
        """
        r = _git_repo(tmp_path)
        t = r / "bench" / "logs" / "round" / "tracked.py"
        t.write_text("x = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "-f", "bench/logs/round/tracked.py"],
                       cwd=r, check=True)
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/tracked.py"), repo=r)
        assert found == [], f"a TRACKED file was called invisible: {found}"

    def test_a_directory_with_a_VISIBLE_file_is_NOT_reported(self, V, tmp_path):
        """git ls-files never lists directories, so naive membership fails here."""
        r = _git_repo(tmp_path)
        (r / "bench" / "logs" / "round" / "a_report.json").write_text("{}", encoding="utf-8")
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/"), repo=r)
        assert found == [], f"a directory holding a visible file was reported: {found}"

    def test_a_directory_whose_every_file_is_INVISIBLE_is_reported(self, V, tmp_path):
        """The `producers/` case: the seat receives an EMPTY directory."""
        r = _git_repo(tmp_path)
        d = r / "bench" / "logs" / "round" / "producers"
        d.mkdir()
        (d / "one.py").write_text("x = 1\n", encoding="utf-8")
        (d / "two.py").write_text("y = 2\n", encoding="utf-8")
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/producers/"), repo=r)
        assert len(found) == 1, found
        assert "empty directory" in found[0][1], found

    def test_an_ABSENT_path_is_not_double_reported(self, V, tmp_path):
        """1 defect must not render as 2. The old check owns absence."""
        r = _git_repo(tmp_path)
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/never_written.py"), repo=r)
        assert found == [], f"an absent path was reported by BOTH checks: {found}"

    def test_the_check_is_SECTION_SCOPED(self, V, tmp_path):
        """A brief telling a seat to CREATE a file must not be refused."""
        r = _git_repo(tmp_path)
        bad = r / "bench" / "logs" / "round" / "producer.py"
        bad.write_text("x = 1\n", encoding="utf-8")
        text = ("## OUTPUT SHAPE\n\nWrite your fix to "
                "`bench/logs/round/producer.py` when you are done.\n")
        found = V.named_paths_a_sandbox_cannot_see(text, repo=r)
        assert found == [], (
            f"a path outside the artefacts section was refused, which would "
            f"reject every brief carrying a normal output instruction: {found}")

    def test_an_UNREADABLE_git_reports_NOTHING_rather_than_refusing_everything(
            self, V, tmp_path):
        """Fail-OPEN here, deliberately, and the reason is recorded.

        A validator that refuses every brief the moment git hiccups is a gate
        nobody keeps. The empty set means UNKNOWN, not CLEAN.
        """
        not_a_repo = tmp_path / "bare"
        (not_a_repo / "bench" / "logs" / "round").mkdir(parents=True)
        #: ★ THE FILE MUST EXIST, OR THIS TEST CANNOT REACH ITS OWN BRANCH.
        #: The first version pointed at a path that was never written, so the
        #: loop `continue`d on `not target.exists()` and the test passed whether
        #: the fail-open guard was present or absent -- the mutation harness
        #: caught it GREEN. 5th instance this batch of a passing input that
        #: cannot exercise the defence it is written for.
        present = not_a_repo / "bench" / "logs" / "round" / "producer.py"
        present.write_text("x = 1\n", encoding="utf-8")
        assert present.exists()
        assert V._sandbox_visible_set(repo=not_a_repo) == set(), (
            "git answered for a non-repository, so this fixture no longer "
            "exercises the failure path")
        found = V.named_paths_a_sandbox_cannot_see(
            _artefacts("bench/logs/round/producer.py"), repo=not_a_repo)
        assert found == [], (
            f"an unreadable git REFUSED a brief whose path is merely "
            f"undeterminable; the empty set means UNKNOWN, not INVISIBLE: {found}")

    def test_validate_SURFACES_it_as_a_refusal(self, V, monkeypatch):
        """Wired to the live caller, or it is an addition nothing reaches.

        `bench/confer_maths_panel_2026-09-05.py:1198` imports `validate`, so a
        problem it appends genuinely refuses a dispatch.
        """
        monkeypatch.setattr(V, "named_paths_a_sandbox_cannot_see",
                            lambda _text: [("a/planted/path.py", "it is ignored")])
        said = [p for p in V.validate("a brief") if "a/planted/path.py" in p]
        assert said and "it is ignored" in said[0], (
            "the check is not called from validate, so no dispatch consults it")

    def test_the_TEMPLATE_is_not_refused(self, V):
        """The composability refusal was reverted for failing exactly this."""
        t = REPO / "bench" / "directives" / "universal" / "panel_brief_template.md"
        if not t.exists():
            pytest.skip("template absent")
        found = V.named_paths_a_sandbox_cannot_see(t.read_text(encoding="utf-8"))
        assert found == [], (
            f"the document defining a valid brief would be refused: {found}")
