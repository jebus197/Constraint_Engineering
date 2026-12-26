# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_joint_20261124T040156Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cd4b060bd83c6a058e7960c8ba6ee8f25a91059e5a31ab360ed4e65fbf777f99
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The closure-predicate producer runs, and its 2 predicates nest.

WHAT IS GATED AND WHAT IS ONLY REPORTED. Gated: the producer executes, the
population is non-empty, and the wider channel set cannot report FEWER
members than the narrower one -- which is what makes the pair a nesting and
not 2 unrelated scans. Reported only: the containment of each seat's quoted
rate in the matching interval. That containment is the finding, and gating on
it would make a commit refusable by a shift in the producer corpus that
nobody caused -- the failure mode entry B236 names.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve()
PRODUCER = "scripts/which_predicate_decides_a_producers_input_closure_2026-11-24.py"


def _repo() -> pathlib.Path:
    for cand in HERE.parents:
        if (cand / PRODUCER).exists():
            return cand
    raise AssertionError("cannot find %s above %s" % (PRODUCER, HERE))


def _module():
    repo = _repo()
    spec = importlib.util.spec_from_file_location("_closure_pred", repo / PRODUCER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return repo, mod


class TestTheProducerRunsAndThePredicatesNest:
    def test_the_producer_exits_zero_and_reports_both_predicates(self):
        repo = _repo()
        proc = subprocess.run([sys.executable, PRODUCER], cwd=repo,
                              capture_output=True, text=True, timeout=600)
        assert proc.returncode == 0, proc.stderr[-2000:]
        assert "walk_or_shell" in proc.stdout
        assert "any_channel" in proc.stdout

    def test_the_population_is_not_empty(self):
        repo, mod = _module()
        r = mod.measure(repo)
        assert r["present"] > 0
        assert r["board_guards"] > 0

    def test_the_wider_channel_set_cannot_report_fewer(self):
        repo, mod = _module()
        r = mod.measure(repo)
        narrow = [v for k, v in r["predicates"].items() if len(v["channels"]) == 2][0]
        wide = [v for k, v in r["predicates"].items() if len(v["channels"]) == 3][0]
        assert set(narrow["channels"]) < set(wide["channels"])
        assert narrow["k"] <= wide["k"], (narrow["k"], wide["k"])

    def test_each_channel_count_is_bounded_by_the_population(self):
        repo, mod = _module()
        r = mod.measure(repo)
        for ch, k in r["per_channel"].items():
            assert 0 <= k <= r["present"], (ch, k, r["present"])
