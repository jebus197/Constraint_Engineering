# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_joint_20261124T040156Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 08c63ab0439fa48d078f455442f546849afe60c64dca57c79e6d90772d78e2cd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The split-provenance producer runs, and what it asserts is an invariant.

WHAT THIS GUARD DOES AND DELIBERATELY DOES NOT DO. It executes
`scripts/does_a_split_ticket_name_its_original_2026-11-24.py` -- so the
producer is reached by a test, which `additive-standard` requires of every
addition -- and it asserts the invariants that hold TODAY:

  * the producer exits 0 and emits its headline line;
  * the population of declared splits is non-empty;
  * every entry a split names as its original EXISTS as an entry, so no split
    cites a code that is not there;
  * the counts partition (followable + unfollowable == population);
  * narrowing the declaration window cannot ADD members, which is what makes
    the narrowing a narrowing rather than a different measurement.

It does NOT assert that the provenance rate is 1. That rate is 3 of 14 today,
and a guard asserting otherwise would refuse every commit until 11 historical
ticket rows are amended -- on an append-only store, in files nobody is
editing. Entry B236 records that exact failure mode. The tightening belongs in
its own batch with its own measurement; this guard holds the instrument.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve()
PRODUCER = "scripts/does_a_split_ticket_name_its_original_2026-11-24.py"


def _repo() -> pathlib.Path:
    for cand in HERE.parents:
        if (cand / PRODUCER).exists():
            return cand
    raise AssertionError("cannot find %s above %s" % (PRODUCER, HERE))


def _module():
    repo = _repo()
    spec = importlib.util.spec_from_file_location("_split_prov", repo / PRODUCER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return repo, mod


class TestTheProducerRunsAndItsCountsPartition:
    def test_the_producer_exits_zero_and_reports(self):
        repo = _repo()
        proc = subprocess.run([sys.executable, PRODUCER], cwd=repo,
                              capture_output=True, text=True, timeout=240)
        assert proc.returncode == 0, proc.stderr[-2000:]
        assert "FOLLOWABLE FROM THE STORE ALONE:" in proc.stdout
        assert "split entries found" in proc.stdout

    def test_the_population_is_not_empty(self):
        repo, mod = _module()
        r = mod.measure(repo)
        assert len(r["splits"]) >= 1, "no entry declares itself a split"

    def test_every_named_original_is_an_entry(self):
        repo, mod = _module()
        r = mod.measure(repo)
        orphans = {k: v["original"] for k, v in r["splits"].items()
                   if not v["original_entry_exists"]}
        assert orphans == {}, "splits citing a non-existent entry: %s" % orphans

    def test_the_counts_partition(self):
        repo, mod = _module()
        r = mod.measure(repo)
        n = len(r["splits"])
        good = sum(1 for v in r["splits"].values() if v["followable"])
        bad = sum(1 for v in r["splits"].values() if not v["followable"])
        assert good + bad == n


class TestTheDeclarationWindowIsANarrowing:
    def test_narrowing_cannot_add_members(self):
        repo, mod = _module()
        wide = set(mod.measure(repo, window=0)["splits"])
        narrow = set(mod.measure(repo, window=mod.DECLARATION_WINDOW)["splits"])
        assert narrow <= wide, sorted(narrow - wide)

    def test_the_followable_predicate_is_word_boundaried(self):
        """B17 must not match inside B170, or every split off B17x reads clean."""
        _repo()
        _, mod = _module()
        row = {"verbatim": "split out of B170", "title": "", "source_ref": ""}
        assert mod.names_original(row, 170) is True
        assert mod.names_original(row, 17) is False
