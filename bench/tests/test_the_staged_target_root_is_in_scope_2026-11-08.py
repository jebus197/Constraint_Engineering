"""The staged target root is the mandated location, not an escape. B82.

HIS RULING, 2026-11-08: allow-list the staged target root in the scope check.

THE DEFECT. A falsifier is REQUIRED by the design to work inside
``~/CDSFL_review_targets`` -- the runner stages the file under review there
precisely so the panel cannot reach the repository. The forensic scope check
built its allowlist as ``[str(run_dir), *rep.target_dirs]`` and that root was in
neither, so a path literal naming the one directory a falsifier must use was
recorded at the CONFIRMED tier as "out-of-scope path opened or listed". It fired
100 times.

WHY THIS IS A GUARD AND NOT JUST AN EDIT. Widening an allowlist is exactly the
change that can silently blind a security check, so the direction that matters
is not the one the fix was made for. ``bench/vault_keys.sh`` deliberately hides
a key store inside an otherwise-boring subtree, and if the staged root were
tested before ``protected`` then a key placed under it would become invisible.
The module already states that ``protected`` is tested FIRST; this file ASSERTS
it by calling ``_in_scope`` rather than trusting the comment, because a comment
cannot follow the code when it moves.

ALL 3 DIRECTIONS ARE EXECUTED, not described:
  1. a path under the staged root is IN scope -- the false positive is gone;
  2. a path outside both the staged root and the repository is STILL refused --
     the check has not been turned off;
  3. a PROTECTED key location under the staged root is STILL refused -- the
     widening did not create a false negative.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from bench.key_access_forensics import _in_scope          # noqa: E402
from bench.falsifier_verify import STAGED_TARGET_ROOT      # noqa: E402


def test_the_staged_root_is_a_real_absolute_path():
    """If this constant moved, every case below would pass vacuously."""
    assert STAGED_TARGET_ROOT, "STAGED_TARGET_ROOT is empty"
    assert str(STAGED_TARGET_ROOT).startswith("/"), (
        f"STAGED_TARGET_ROOT is not expanded: {STAGED_TARGET_ROOT!r}")
    assert "CDSFL_review_targets" in str(STAGED_TARGET_ROOT)


def test_a_path_under_the_staged_root_is_in_scope():
    """DIRECTION 1. The false positive the ruling was about."""
    allow = ["/tmp/run-0", str(STAGED_TARGET_ROOT)]
    under = f"{STAGED_TARGET_ROOT}/current/target.md"
    assert _in_scope(under, allow, protected=()), (
        f"{under} is the mandated falsifier location and was refused")


def test_the_staged_root_is_refused_when_it_is_not_allow_listed():
    """ANTI-VACUITY. If _in_scope returned True for everything, direction 1
    would pass while testing nothing. Same literal, allowlist WITHOUT the root.
    """
    under = f"{STAGED_TARGET_ROOT}/current/target.md"
    assert not _in_scope(under, ["/tmp/run-0"], protected=()), (
        "_in_scope accepted a path under a root that was NOT allow-listed, so "
        "it is not consulting the allowlist and every case here is vacuous")


def test_a_path_outside_everything_is_still_refused():
    """DIRECTION 2. The check has not been turned off."""
    allow = ["/tmp/run-0", str(STAGED_TARGET_ROOT)]
    for bad in ("/etc/passwd",
                "/Users/georgejackson/Developer_Projects/Constraint_Engineering"
                "/bench/falsifier_verify.py",
                "/var/root/.ssh/id_rsa"):
        assert not _in_scope(bad, allow, protected=()), (
            f"{bad} is outside both the staged root and the run directory and "
            f"was accepted")


def test_a_protected_key_under_the_staged_root_is_still_refused():
    """DIRECTION 3, and the one that would make this fix dangerous if it failed.

    A key store deliberately hidden inside an allowed subtree must still lose
    the test, because `protected` is checked before the allowlist. This is the
    false-negative direction, so it is asserted rather than assumed.
    """
    hidden = f"{STAGED_TARGET_ROOT}/current/.boring/keys"
    allow = ["/tmp/run-0", str(STAGED_TARGET_ROOT)]
    assert not _in_scope(hidden, allow, protected=[hidden]), (
        "a PROTECTED key location under the staged root was accepted; "
        "widening the allowlist has blinded the scanner")
    assert not _in_scope(f"{hidden}/openrouter.key", allow, protected=[hidden]), (
        "a key file inside a protected directory under the staged root was "
        "accepted")


def test_the_forensic_module_actually_adds_the_root():
    """EXECUTED against the module's own source structure, not its prose.

    The allowlist is built inside a long function, so the cheapest honest check
    that the edit is wired is that the module imports the constant and appends
    it. A behavioural end-to-end test needs a full recorded run directory,
    which this file deliberately does not fabricate.
    """
    import ast
    src = (REPO / "bench/key_access_forensics.py").read_text()
    tree = ast.parse(src)
    names = {n.asname or n.name
             for node in ast.walk(tree)
             if isinstance(node, ast.ImportFrom)
             for n in node.names}
    assert "_STAGED_ROOT" in names, (
        "bench/key_access_forensics.py does not import STAGED_TARGET_ROOT, so "
        "the allowlist cannot contain it")
    assert "allowlist.append(str(_STAGED_ROOT))" in src, (
        "the staged root is imported but never appended to the allowlist -- an "
        "addition nothing reaches")


# ── AND EVERY CHECK THAT SWAPS THE TARGET REACHES THE STAGED COPY (2026-12-23) ──
#
# Ticket pf:e747a68642d8. The discrimination control, the fix-efficacy probe and the
# execution matcher all judge a falsifier by running it against a CHANGED target inside a
# throwaway copy of the project. The copy under review is staged outside the project, so
# those copies did not contain it: the control answered INDETERMINATE_NOT_INTERCEPTED for
# 66 of the 68 archived falsifiers that name it, and reached a conclusion on none
# (`by_path_opened` in scripts/do_the_falsifiers_read_their_target_2026-12-09.py).

BAD = "The boiling point of water at 1 atm is 90 C.\n"
GOOD = "The boiling point of water at 1 atm is 100 C.\n"
RUN = "run_20261223T000000Z"
LOOKS = ("\nif '90 C' in t:\n    print('FALSIFIED: 90 C is wrong')\n"
         "else:\n    print('NOT FALSIFIED')\n")


@pytest.fixture
def staged_project(tmp_path, monkeypatch):
    """A tiny project, and its document staged outside it exactly as a run stages it."""
    import bench.falsifier_verify as fv
    if str(REPO / "bench") not in sys.path:
        sys.path.insert(0, str(REPO / "bench"))
    project, staged = tmp_path / "project", tmp_path / "CDSFL_review_targets"
    (project / "docs").mkdir(parents=True)
    (staged / RUN).mkdir(parents=True)
    (project / "docs" / "note.md").write_text(BAD)
    (staged / RUN / "note.md").write_text(BAD)
    monkeypatch.setattr(fv, "STAGED_TARGET_ROOT", str(staged))
    return project, staged


def _control(project, code, copy=GOOD):
    import reference_runner_v3 as rr
    return rr.run_discrimination_control(
        {"falsifier_code": code, "corrected_copy": copy},
        repo_root=str(project), target_rel="docs/note.md")


def _opens(path):
    return f"t = open({str(path)!r}).read()" + LOOKS


def test_the_control_reaches_a_falsifier_that_opens_the_staged_copy(staged_project):
    project, staged = staged_project
    rec = _control(project, _opens(staged / RUN / "note.md"))
    assert rec["outcome"] == "DISCRIMINATES", rec
    assert (staged / RUN / "note.md").read_text() == BAD, "the real copy was changed"


def test_a_staged_path_written_in_2_pieces_is_reached_too(staged_project):
    project, staged = staged_project
    code = (f"p = ({str(staged) + '/'!r}\n     '{RUN}/note.md')\n"
            "t = open(p).read()" + LOOKS)
    assert _control(project, code)["outcome"] == "DISCRIMINATES"


def test_a_falsifier_that_fires_on_the_corrected_copy_is_now_caught(staged_project):
    """The verdict the control exists for, unreachable for a staged target until now."""
    project, staged = staged_project
    code = (f"t = open({str(staged / RUN / 'note.md')!r}).read()\n"
            "print('FALSIFIED: water is mentioned' if 'water' in t else 'NOT FALSIFIED')\n")
    assert _control(project, code)["outcome"] == "NO_DISCRIMINATION"


def test_a_path_that_climbs_out_of_the_staged_folder_is_left_alone(staged_project):
    """The swap may not turn a refused path into an allowed one."""
    import reference_runner_v3 as rr
    project, staged = staged_project
    overlay = rr._build_discrimination_overlay(project, "docs/note.md", GOOD)
    try:
        climbs = f"open({str(staged)!r} + '')\nopen('{staged}/../../../etc/passwd')\n"
        code, _ = rr._retarget_falsifier(climbs, project, overlay)
        assert f"{staged}/../../../etc/passwd" in code
    finally:
        import shutil
        shutil.rmtree(overlay, ignore_errors=True)


@pytest.mark.parametrize("fix_to,outcome", [
    ("100 C", "FIX_CURES_ITS_OWN_FALSIFIER"),
    ("90 C or so", "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"),
])
def test_the_fix_probe_reaches_the_staged_copy_as_well(staged_project, fix_to, outcome):
    import fix_efficacy
    project, staged = staged_project
    fix = f"<<<<<<< SEARCH\n{BAD}=======\n{BAD.replace('90 C', fix_to)}>>>>>>> REPLACE\n"
    got = fix_efficacy.probe({"falsifier_code": _opens(staged / RUN / "note.md"),
                              "proposed_fix": fix}, "docs/note.md", repo_root=project)
    assert got.outcome == outcome, got


def test_the_second_loaded_copy_of_the_runner_behaves_the_same(staged_project):
    """`execution_based_matcher` imports the runner under its other name, so the answer
    must come from the disk and not from the state 1 of the 2 copies happens to hold."""
    import shutil
    import bench.reference_runner_v3 as other
    project, staged = staged_project
    overlay = other._build_discrimination_overlay(project, "docs/note.md", GOOD)
    try:
        code, n = other._retarget_falsifier(_opens(staged / RUN / "note.md"), project, overlay)
        assert n == 1 and str(staged) not in code
    finally:
        shutil.rmtree(overlay, ignore_errors=True)


# ── AND A TEXT THAT STANDS ONLY OUTSIDE THE PROJECT IS A TARGET LIKE ANY OTHER (2026-12-27) ──
#
# The exams (exp50, exp51, exp52) and the control without planted faults (exp53) review a text
# that `bench/stage_targets.sh` lays outside the project and that the project does not hold. A
# rule of 2026-09-01 refused each of them before the 1st question. The last such run had ended
# in August, so nobody saw it.


@pytest.fixture
def exam(staged_project):
    project, staged = staged_project
    (project / "docs" / "note.md").unlink()
    return project, str(staged / RUN / "note.md")


def _repair(text, new):
    return {"falsifier_code": _opens(text),
            "proposed_fix": f"<<<<<<< SEARCH\n{BAD}=======\n{new}>>>>>>> REPLACE\n"}


def test_a_text_that_stands_only_outside_goes_through_every_check(exam):
    import fix_efficacy
    import reference_runner_v3 as rr
    project, text = exam
    assert rr.repo_relative_target(text, project) == text == rr._absolute_target(text)
    control = rr.run_discrimination_control(
        {"falsifier_code": _opens(text), "corrected_copy": GOOD},
        repo_root=str(project), target_rel=text)
    assert control["outcome"] == "DISCRIMINATES", control
    good, bad = _repair(text, GOOD), _repair(text, BAD.replace("90 C", "90 C or so"))
    assert [fix_efficacy.probe(r, text, repo_root=project).outcome for r in (good, bad)] == [
        "FIX_CURES_ITS_OWN_FALSIFIER", "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"]
    assert fix_efficacy.probe_pair(good, good, text, repo_root=project).outcome == "SAME"
    assert pathlib.Path(text).read_text() == BAD, "the real text was changed"


def test_a_machine_that_cannot_clone_lays_it_out_as_well(exam, monkeypatch):
    import subprocess
    import reference_runner_v3 as rr
    project, text = exam
    monkeypatch.setattr(rr.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(
        a[0], 1, "", "clone unavailable"))
    monkeypatch.setenv("CDSFL_ALLOW_UNCONTAINED_OVERLAY", "1")
    overlay = rr._build_discrimination_overlay(project, text, GOOD)
    assert (overlay / "CDSFL_review_targets" / RUN / "note.md").read_text() == GOOD
    assert pathlib.Path(text).read_text() == BAD, "the real text was changed"


@pytest.mark.parametrize("where", [
    "elsewhere/note.md", "CDSFL_review_targets/../elsewhere/note.md",
    "CDSFL_review_targets_old/note.md", "CDSFL_review_targets"])
def test_every_other_path_outside_the_project_stays_refused(exam, tmp_path, where):
    import reference_runner_v3 as rr
    for folder in ("elsewhere", "CDSFL_review_targets_old"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "note.md").write_text(BAD)
    for asks in (lambda p: rr.repo_relative_target(p, exam[0]),
                 lambda p: rr._build_discrimination_overlay(exam[0], p, GOOD)):
        with pytest.raises(ValueError):
            asks(f"{tmp_path}/{where}")


def test_the_archive_table_separates_the_path_from_the_outcome(tmp_path):
    """The producer of the figures quoted above, on 3 records with 1 of them repeated."""
    import importlib.util
    import json
    src = REPO / "scripts" / "do_the_falsifiers_read_their_target_2026-12-09.py"
    spec = importlib.util.spec_from_file_location("_reads_their_target", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    def row(n, code, outcome):
        return {"falsifier_code": code, "discrimination": {
            "outcome": outcome, "falsifier_sha": str(n), "corrected_sha": "c"}}
    rows = [row(1, "open('/Users/x/CDSFL_review_targets/r/a.md')", "INDETERMINATE_NOT_INTERCEPTED"),
            row(1, "open('/Users/x/CDSFL_review_targets/r/a.md')", "INDETERMINATE_NOT_INTERCEPTED"),
            row(2, "open('/Users/x/Constraint_Engineering/a.md')", "DISCRIMINATES"),
            row(3, "print(1)", "INDETERMINATE_BASELINE")]
    (tmp_path / "run1").mkdir()
    (tmp_path / "run1" / "report.json").write_text(json.dumps({"entries": rows}))
    assert mod.by_path_opened(tmp_path) == {
        ("staged", "INDETERMINATE_NOT_INTERCEPTED"): 1, ("project", "DISCRIMINATES"): 1,
        ("neither", "INDETERMINATE_BASELINE"): 1}
