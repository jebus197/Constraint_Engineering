# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 35df6d038cf7edfdd749e681347131d0b752fac910d4116f4d391d19ec9a646c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 2 producers of panel round `joint_the_class_and_the_sanity_question_2026-12-15`
are EXECUTED here, so neither is an addition that nothing reaches.

WHAT EACH PROTECTS, in 1 sentence, as the material-impact rule asks of a guard:

  `scripts/does_a_sealed_guard_still_detect_2026-12-15.py` -- a sealed fixture
  adopted for the failing class would report green on a tree it no longer reads;
  this holds the measurement that shows it, so the repair is not mistaken for
  the detection.

  `scripts/a_capped_run_leaves_nothing_behind_2026-12-15.py` -- a guard killed at
  a cap can leave a descendant running outside its process group, and a check by
  NAME reports 0 orphans; this holds the check by identity.

NOT ON THE COMMIT BOARD, and it must not be put there: it starts processes, so
it is not a small test. It reads no part of the living record and globs
nothing, and `measure()` builds its model tree in a temporary directory from
LITERAL members, so a batch that adds a script or a guard cannot move its
subject. The producer's `class_size()` does sweep the tree; nothing here calls
it.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SEALED = REPO / "scripts" / "does_a_sealed_guard_still_detect_2026-12-15.py"
CAPPED = REPO / "scripts" / "a_capped_run_leaves_nothing_behind_2026-12-15.py"


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def measured():
    return _load(SEALED, "sealed_or_silent").measure()


@pytest.fixture(scope="module")
def capped():
    mod = _load(CAPPED, "capped_run")
    t = mod.table()
    if t is None:
        pytest.skip("libproc cannot list processes on this host, so the runner "
                    "reports UNKNOWN by design and there is nothing to measure")
    return mod


class TestASealedGuardHasStoppedLooking:
    def test_something_was_planted(self, measured):
        """ANTI-VACUITY: 0 of 0 would satisfy every assertion below."""
        assert measured["planted"] == {"new_violators": 3, "broken_checkers": 2}

    def test_a_sealed_guard_alone_sees_no_violator_added_after_the_seal(self, measured):
        assert measured["shapes"]["SEALED"]["new_violators"] == 0, (
            "a sealed guard caught a member outside its fixture, so it is not "
            "sealed -- or the derivation in the producer's docstring is wrong")

    def test_only_the_sealed_half_catches_a_checker_that_flags_nothing(self, measured):
        s = measured["shapes"]
        assert s["SEALED"]["broken_checkers"] == 2
        assert s["DIFF"]["broken_checkers"] == 0 and s["LIVING"]["broken_checkers"] == 0, (
            "a shape with no known violator in its input noticed a dead checker; "
            "the reason for sealing would then need restating")

    def test_the_pair_beats_each_shape_alone(self, measured):
        """COMPOSITION ON A MEASUREMENT. If 1 shape alone scored as well, that
        shape should be preferred and this must go red to say so."""
        s = measured["shapes"]
        pair = lambda k: (s[k]["broken_checkers"], s[k]["new_violators"])  # noqa: E731
        assert pair("BOTH") == (2, 3)
        for k in ("LIVING", "SEALED", "DIFF"):
            assert pair(k) != pair("BOTH"), f"{k} alone matches the pair: prefer it"

    def test_an_exact_pin_on_a_living_count_fails_on_growth_with_no_defect(self, measured):
        s = measured["shapes"]
        assert s["LIVING"]["red_on_growth_pinned"] == 1
        assert s["LIVING"]["red_on_growth"] == 0, (
            "the conforming member was itself flagged, so the redness above is "
            "not attributable to the pin")
        assert s["SEALED"]["red_on_growth_pinned"] == 0

    def test_the_by_hand_member_really_does_answer_help(self, measured):
        """The control is EXECUTED. Whether the static predicate flags it is
        printed by the producer and deliberately NOT pinned here: pinning a
        known false alarm would turn its repair into a failure."""
        assert measured["by_hand_behaves"] is True


class TestACappedRunLeavesNothingBehind:
    def test_the_self_check_passes(self, capped):
        r = subprocess.run([sys.executable, str(CAPPED), "--self-check"],
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-500:]
        assert "SELF-CHECK PASSED" in r.stdout and "FALSIFIED" not in r.stdout

    def test_a_descendant_that_left_the_group_is_found_and_reaped(self, capped):
        child = ("import subprocess,sys,time;"
                 "subprocess.Popen([sys.executable,'-c','import time;time.sleep(20)'],"
                 "start_new_session=True);time.sleep(30)")
        r = capped.run_capped([sys.executable, "-c", child], cap_s=1.0)
        assert r["timed_out"] is True
        assert len(r["left_the_group"]) >= 1, "the descendant was never recorded"
        assert len(r["survived_the_group_kill"]) >= 1, (
            "the group kill reached a process outside the group, so this no "
            "longer shows why a group kill alone is not enough")
        assert r["survivors"] == []

    def test_an_unreadable_process_table_is_UNKNOWN_and_never_zero(self, capped,
                                                                   monkeypatch, capsys):
        monkeypatch.setattr(capped, "table", lambda: None)
        rc = capped.main(["x", "--cap", "5", "--", sys.executable, "-c", "pass"])
        assert rc == 3, f"a blind run exited {rc}; 0 would read as 0 orphans"
        assert "UNKNOWN" in capsys.readouterr().err
