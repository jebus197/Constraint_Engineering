# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fa662e9abdb169596be131517d03f9d4bf53f6d769809fad48951640f1935f33
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The out-of-tree fail-safe widens on NO BASELINE but narrows to NOTHING on error.

DESTINATION `bench/tests/`. 2026-11-24, panel seat, batch-16 review target 2.
Subjects: `scripts/which_guards_read_outside_the_repo_2026-11-24.py` (producer)
and `scripts/which_guards_does_this_commit_risk_2026-11-22.py:out_of_tree_guards`
(the ladder's consumer).

THE INVERSION, each half executed here. The producer's rule is "no baseline
counts as MOVED" -- unknown state WIDENS the ladder. But an UNREADABLE file in
a surveyed directory makes `digest()` raise, `survey()` propagates, and the
consumer's `except Exception` converts the same unknown state into the EMPTY
set -- the ladder silently loses ALL out-of-tree guards, which is the opposite
fail-safe direction. The consumer's own comment says a broken producer "widens
the ladder"; executed below, it narrows it to zero.

AND THE PERMANENT NO-BASELINE STATE IS A FACT, NOT A HYPOTHETICAL. Measured at
dispatch 2026-11-24: `.cdsfl_tmp/out_of_tree_digests_2026-11-24.json` does not
exist and no file in the tree passes `--record` to the producer, so every run
reports every surface MOVED and the ladder carries all its out-of-tree guards
every time -- the unbounded behaviour the producer's docstring says the
sidecar exists to prevent. The recording half of the mechanism has 0 callers.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import sys

import pytest


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if (c / "bench").is_dir() and (c / "hooks").is_dir() and (c / "scripts").is_dir():
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture()
def producer():
    return _load("oot_producer_ro", "scripts/which_guards_read_outside_the_repo_2026-11-24.py")


@pytest.fixture()
def ladder():
    return _load("ladder_ro", "scripts/which_guards_does_this_commit_risk_2026-11-22.py")


class TestTheProducerRaisesOnAnUnreadableSurface:
    def test_digest_propagates_a_permission_error(self, producer, tmp_path):
        if os.geteuid() == 0:
            pytest.skip("root reads everything; the state is unconstructable")
        d = tmp_path / "surface"
        d.mkdir()
        f = d / "locked.md"
        f.write_text("x\n", encoding="utf-8")
        f.chmod(0)
        try:
            with pytest.raises(PermissionError):
                producer.digest(d)
        finally:
            f.chmod(0o644)

    def test_guards_to_add_propagates_it_too(self, producer, tmp_path, monkeypatch):
        if os.geteuid() == 0:
            pytest.skip("root reads everything; the state is unconstructable")
        d = tmp_path / "surface"
        d.mkdir()
        f = d / "locked.md"
        f.write_text("x\n", encoding="utf-8")
        f.chmod(0)
        monkeypatch.setattr(producer, "SURFACES", [("t", d, "zz-no-guard-zz")])
        try:
            with pytest.raises(PermissionError):
                producer.guards_to_add()
        finally:
            f.chmod(0o644)


class TestTheConsumerConvertsUnknownIntoEmpty:
    def test_a_raising_producer_yields_the_empty_set(self, ladder, tmp_path,
                                                     monkeypatch, capsys):
        """Executed proof of the inversion: the SAME unknown state that the
        producer maps to MOVED (add everything) is mapped by the consumer to
        set() (add nothing)."""
        stub_repo = tmp_path
        (stub_repo / "scripts").mkdir()
        (stub_repo / "scripts" / "which_guards_read_outside_the_repo_2026-11-24.py"
         ).write_text("def guards_to_add():\n"
                      "    raise PermissionError('surface unreadable')\n",
                      encoding="utf-8")
        monkeypatch.setattr(ladder, "REPO", stub_repo)
        got = ladder.out_of_tree_guards()
        assert got == set(), (
            "expected the documented behaviour (empty set) so the inversion "
            "is demonstrated; a non-empty set means the defect is repaired")
        #: ★ AFTER THE FIX the note must go to STDERR: in `--paths-only` mode
        #: stdout is consumed as 1 path per line, and a prose note on stdout
        #: corrupts exactly the machine-readable channel the subject built
        #: after the 2026-11-23 scrape failure (8 of 44 guards).
        out, err = capsys.readouterr()
        assert "out-of-tree input unavailable" not in out, (
            "the unavailability note is printed to STDOUT, where --paths-only "
            "consumers read guard paths; it must go to stderr")
        assert "out-of-tree input unavailable" in err


class TestTheTwoClaimedPropertiesAreActuallyAsserted:
    """`test_the_out_of_tree_ladder_binds_2026-11-24.py` SAYS 'a surface that
    MOVED must contribute its guards, and a surface that did NOT move must
    contribute none ... both are asserted' -- and neither is: no test there
    touches `survey()`, `guards_to_add()` or `SIDECAR`. These do. Measured at
    dispatch: the sidecar does not exist and nothing calls `--record`, so in
    the wired path the second property has never once held on a real run."""

    @pytest.fixture()
    def surf(self, producer, tmp_path, monkeypatch):
        d = tmp_path / "surface"
        d.mkdir()
        (d / "f.md").write_text("v1\n", encoding="utf-8")
        monkeypatch.setattr(producer, "SURFACES", [("t", d, "tok-under-test")])
        monkeypatch.setattr(producer, "SIDECAR", tmp_path / "digests.json")
        monkeypatch.setattr(producer, "guards_naming",
                            lambda token: ["bench/tests/test_fake_guard.py"])
        return producer, d

    def _record(self, producer):
        import json
        rows, _ = producer.survey()
        producer.SIDECAR.write_text(
            json.dumps({r[0]: r[2] for r in rows}), encoding="utf-8")

    def test_no_baseline_counts_as_moved(self, surf):
        producer, _ = surf
        assert producer.guards_to_add() == ["bench/tests/test_fake_guard.py"]

    def test_an_unmoved_surface_contributes_none(self, surf):
        producer, _ = surf
        self._record(producer)
        assert producer.guards_to_add() == []

    def test_a_moved_surface_contributes_its_guards(self, surf):
        producer, d = surf
        self._record(producer)
        (d / "f.md").write_text("v2\n", encoding="utf-8")
        assert producer.guards_to_add() == ["bench/tests/test_fake_guard.py"]
