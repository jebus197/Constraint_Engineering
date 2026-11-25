#!/usr/bin/env python3
"""The pre-board ladder, extended to files outside the repository, sees a moved surface.

An out-of-tree surface is a file this project writes outside the git tree.

DESTINATION `bench/tests/`. Entry B241, 2026-11-24. Subject:
`scripts/which_guards_read_outside_the_repo_2026-11-24.py`.

THE DEFECT IT REPAIRS. The pre-board ladder derives from `git diff --cached`, so it
is structurally blind to every change outside the repository. Measured on a batch
that edited the memory index, 2 Desktop mirrors and a spoken file: the gate carries
9 memory-related guards and a 63-guard ladder reached 2 of them, and those 2 only
because a TRACKED file happened to be staged. The board then found 5 failures where
the ladder found 2.

THE 2 PROPERTIES THAT MAKE IT USEFUL RATHER THAN NOISE, and both are asserted:
a surface that MOVED must contribute its guards, and a surface that did NOT move
must contribute none. Without the second, every run adds every guard and the
ladder stops being bounded -- which is the failure mode that would make this
addition worse than the blindness it cures.

A DIRECTORY DIGEST MUST SEE A FILE APPEAR, not only a file change, because a guard
that reads a folder is affected by a new file in it. That is asserted directly
rather than trusted from the docstring.

IT EXECUTES THE SUBJECT on constructed trees. No case depends on the live memory
folder or Desktop, so the guard cannot pass because the machine happens to be in a
particular state.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise AssertionError("cannot locate the repository root by marker")


REPO = _repo()
SUBJECT = REPO / "scripts" / "which_guards_read_outside_the_repo_2026-11-24.py"


@pytest.fixture(scope="module")
def mod():
    assert SUBJECT.is_file(), SUBJECT
    spec = importlib.util.spec_from_file_location("out_of_tree", SUBJECT)
    m = importlib.util.module_from_spec(spec)
    sys.modules["out_of_tree"] = m
    spec.loader.exec_module(m)
    return m


class TestTheDigestSeesWhatItMustSee:
    """A DIGEST THAT MISSES A CHANGE MAKES THE WHOLE MODULE SILENT."""

    def test_an_absent_path_is_reported_not_hashed(self, mod, tmp_path):
        assert mod.digest(tmp_path / "nothing-here") == "ABSENT"

    def test_a_file_change_moves_the_digest(self, mod, tmp_path):
        p = tmp_path / "f.md"
        p.write_text("a\n", encoding="utf-8")
        first = mod.digest(p)
        p.write_text("b\n", encoding="utf-8")
        assert mod.digest(p) != first, "a changed file left the digest unmoved"

    def test_the_same_bytes_give_the_same_digest(self, mod, tmp_path):
        p = tmp_path / "f.md"
        p.write_text("stable\n", encoding="utf-8")
        assert mod.digest(p) == mod.digest(p), "the digest is not deterministic"

    def test_a_directory_digest_sees_a_file_APPEAR(self, mod, tmp_path):
        d = tmp_path / "folder"
        d.mkdir()
        (d / "one.md").write_text("x\n", encoding="utf-8")
        before = mod.digest(d)
        (d / "two.md").write_text("y\n", encoding="utf-8")
        assert mod.digest(d) != before, (
            "a new file in the folder left the digest unmoved; a guard that reads "
            "the folder is affected by a file appearing as well as by one changing")

    def test_a_directory_digest_sees_a_rename(self, mod, tmp_path):
        d = tmp_path / "folder"
        d.mkdir()
        (d / "a.md").write_text("same bytes\n", encoding="utf-8")
        before = mod.digest(d)
        (d / "a.md").rename(d / "b.md")
        assert mod.digest(d) != before, (
            "a rename with identical bytes left the digest unmoved; the file NAME "
            "is part of what a folder-reading guard sees")


class TestItReadsTheGateRatherThanRespellingIt:
    def test_the_guard_list_comes_from_the_gate(self, mod):
        guards = mod.gate_guards()
        assert guards, "no guards were read from the gate"
        assert all(g.startswith("bench/tests/test_") for g in guards), guards[:3]
        assert len(guards) == len(set(guards)), "the gate list has duplicates"
        gate = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
        for g in guards[:5]:
            assert g in gate, f"{g} is not in the gate it was supposedly read from"

    def test_a_token_no_guard_names_returns_nothing(self, mod):
        #: ★ THE TOKEN IS ASSEMBLED AT RUNTIME AND NEVER APPEARS WHOLE IN THIS
        #: FILE. A first version spelt it as 1 literal, which passed only while
        #: this guard was OFF the board; the moment it was added to `GUARDS`,
        #: `guards_naming` searched this file, found the literal, and returned
        #: this very test as a guard naming the token. A detector that spells
        #: out its own pattern reads its own scar as a wound.
        tok = "zzz-no-guard" + "-names-this" + "-token-zzz"
        assert mod.guards_naming(tok) == [], (
            "a token no guard names must return nothing; if this returns this "
            "test file, the token has been spelt whole somewhere above")

    def test_a_token_returns_only_guards_that_name_it(self, mod):
        token = "CDSFL_tts"
        got = mod.guards_naming(token)
        for g in got:
            assert token in (REPO / g).read_text(encoding="utf-8", errors="replace"), (
                f"{g} was returned for {token!r} but does not contain it")


class TestTheSurfaceListIsUsable:
    def test_every_surface_declares_a_label_a_path_and_a_token(self, mod):
        assert mod.SURFACES, "no out-of-tree surfaces are declared"
        for row in mod.SURFACES:
            assert len(row) == 3, row
            label, path, token = row
            assert isinstance(label, str) and label
            assert isinstance(path, pathlib.Path)
            assert isinstance(token, str) and token

    def test_no_token_is_a_bare_common_word(self, mod):
        """A LOOSE TOKEN IS THE FAILURE THAT MAKES THIS NOISE. The bare word
        `memory` matched 34 guard files, among them immune-memory and
        memory-baseline guards that never read the folder; the path prefix
        `.claude/projects` matched 9. Measured 2026-11-24 before narrowing."""
        for _label, _path, token in mod.SURFACES:
            assert token != "memory", (
                "the bare word `memory` over-matches by a factor of about 4; use "
                "the path prefix that every folder-reading guard must spell")
            assert len(token) >= 8, f"token {token!r} is short enough to over-match"


#: ════════════════════════════════════════════════════════════════════════════
#: ★ THE 2 PROPERTIES THIS FILE'S DOCSTRING CLAIMED TO ASSERT, NOW ACTUALLY
#: ASSERTED -- plus the 2 defects both free panel seats found on 2026-11-24.
#:
#: THE DOCSTRING SAID: "THE 2 PROPERTIES THAT MAKE IT USEFUL RATHER THAN NOISE,
#: and both are asserted: a surface that MOVED must contribute its guards, and a
#: surface that did NOT move must contribute none." Checked by AST on 2026-11-24:
#: `survey`, `guards_to_add` and `SIDECAR` appeared in 0 EXECUTABLE positions in
#: this file -- not even inside a string. The claim was false. An unwired addition
#: is bad; an unwired addition wearing a claim of coverage is worse, because the
#: docstring is what a reader checks instead of the code.
#: ════════════════════════════════════════════════════════════════════════════
import json as _json
import tempfile as _tempfile


def _producer():
    import importlib.util as _il
    src = REPO / "scripts" / "which_guards_read_outside_the_repo_2026-11-24.py"
    spec = _il.spec_from_file_location("_wg_under_test", src)
    m = _il.module_from_spec(spec)
    sys.modules["_wg_under_test"] = m
    spec.loader.exec_module(m)
    return m


class TestTheBaselineSemanticsAreActuallyAsserted:
    """The 2 properties the docstring above claims. Both EXECUTE `survey()`."""

    def test_a_surface_with_no_baseline_contributes_its_guards(self, tmp_path,
                                                               monkeypatch):
        m = _producer()
        monkeypatch.setattr(m, "SIDECAR", tmp_path / "absent.json")
        rows, add = m.survey()
        moved = [r for r in rows if r[4]]
        assert moved, "no surface reported as moved with no baseline at all"
        for _lab, tok, _now, was, _mv, guards in rows:
            assert was is None, "fixture leaked a baseline"
            for g in guards:
                assert g in add, (
                    f"{g} names a surface with NO baseline and so MOVED, but it "
                    f"is absent from the owed set -- the fail-safe did not widen")

    def test_a_surface_whose_digest_is_unchanged_contributes_nothing(
            self, tmp_path, monkeypatch):
        m = _producer()
        side = tmp_path / "recorded.json"
        rows, _first = m.survey()
        side.write_text(_json.dumps({r[0]: r[2] for r in rows}), encoding="utf-8")
        monkeypatch.setattr(m, "SIDECAR", side)
        rows2, add2 = m.survey()
        unmoved = [r for r in rows2 if not r[4]]
        assert unmoved, "recording every digest left nothing unmoved; fixture is wrong"
        assert add2 == set(), (
            f"every surface's digest was just recorded, so NOTHING moved, yet "
            f"{len(add2)} guard(s) are still owed: {sorted(add2)[:4]}")

    def test_a_surface_whose_digest_changes_contributes_again(self, tmp_path,
                                                             monkeypatch):
        """The pair to the test above: without this, 'contributes none' could
        pass by the survey never contributing anything at all."""
        m = _producer()
        side = tmp_path / "recorded.json"
        rows, _ = m.survey()
        stored = {r[0]: r[2] for r in rows}
        victim = rows[0][0]
        stored[victim] = "0" * len(stored[victim])      #: a digest that cannot match
        side.write_text(_json.dumps(stored), encoding="utf-8")
        monkeypatch.setattr(m, "SIDECAR", side)
        rows2, add2 = m.survey()
        moved = [r[0] for r in rows2 if r[4]]
        assert victim in moved, f"{victim}'s digest was falsified yet it reads unmoved"
        want = {g for r in rows2 if r[0] == victim for g in r[5]}
        assert want and want <= add2, (
            f"{victim} moved but its {len(want)} guard(s) are not all owed")


class TestTheDegradedPathWidensRatherThanEmptying:
    """Both seats' finding: the consumer's error path returned set()."""

    def test_the_consumers_fallback_tokens_equal_the_producers_surfaces(self):
        """The fallback is DUPLICATED in the consumer by necessity -- a producer
        that cannot import cannot supply its own table -- so the duplication is
        checked here rather than hoped for."""
        import importlib.util as _il
        src = REPO / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py"
        spec = _il.spec_from_file_location("_ladder_under_test", src)
        lad = _il.module_from_spec(spec)
        sys.modules["_ladder_under_test"] = lad
        spec.loader.exec_module(lad)
        prod = {tok for _l, _p, tok in _producer().SURFACES}
        fallback = set(lad._FALLBACK_OUT_OF_TREE_TOKENS)
        assert prod == fallback, (
            f"the consumer's declared fallback tokens have drifted from the "
            f"producer's SURFACES.\n  only in producer: {sorted(prod - fallback)}"
            f"\n  only in fallback: {sorted(fallback - prod)}\n"
            f"A fallback that can drift is not a fallback.")

    def test_a_producer_that_cannot_import_still_widens(self, tmp_path,
                                                        monkeypatch):
        import importlib.util as _il
        src = REPO / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py"
        spec = _il.spec_from_file_location("_ladder_widen", src)
        lad = _il.module_from_spec(spec)
        sys.modules["_ladder_widen"] = lad
        spec.loader.exec_module(lad)
        healthy = lad.out_of_tree_guards()
        assert healthy, "the healthy path returned nothing; fixture is vacuous"
        broken = tmp_path / "broken.py"
        broken.write_text("raise RuntimeError('planted')\n", encoding="utf-8")
        real = _il.spec_from_file_location

        def patched(name, path, *a, **k):
            if str(path).endswith("which_guards_read_outside_the_repo_2026-11-24.py"):
                return real(name, broken, *a, **k)
            return real(name, path, *a, **k)

        monkeypatch.setattr(_il, "spec_from_file_location", patched)
        degraded = lad.out_of_tree_guards()
        assert degraded, (
            "a producer that raises on import made the out-of-tree input return "
            "NOTHING. The stated fail-safe is that no baseline counts as MOVED, "
            "which can only WIDEN -- an exception must not be able to invert it.")
        assert degraded == healthy, (
            f"the degraded path returned {len(degraded)} guard(s) against "
            f"{len(healthy)} healthy; the fallback is meant to be the widest set")


class TestTheRecordingHalfIsReachedOrDeclaredUnreached:
    """fable's finding: --record has 0 callers and the sidecar never exists, so
    the no-baseline state is PERMANENT and the input is a constant, not a
    detector. This test PINS that as a known gap rather than letting it pass
    silently -- it fails the moment someone wires --record without also
    recording that the gap is closed."""

    def test_the_recording_half_is_still_unreached_and_that_is_recorded(self):
        import subprocess
        r = subprocess.run(
            ["grep", "-rn", "--include=*.py", "--include=pre-commit",
             "--record", "bench", "scripts", "hooks"],
            cwd=REPO, capture_output=True, text=True)
        callers = [l for l in r.stdout.splitlines()
                   if "which_guards_read_outside_the_repo" in l
                   and "add_argument" not in l]
        m = _producer()
        sidecar_exists = m.SIDECAR.is_file()
        if callers or sidecar_exists:
            pytest.fail(
                f"--record now has {len(callers)} caller(s) and the sidecar "
                f"exists={sidecar_exists}. That is the REPAIR, not a regression: "
                f"update entry B241 to record that the out-of-tree input is now a "
                f"detector rather than a constant, and retire this test.")


class TestThePublicEntryPointIsReached:
    """`guards_to_add()` is what the ladder actually calls, so it is what must
    be exercised. Asserting only on `survey()` would leave the public surface
    untested while the docstring claimed coverage of it."""

    def test_guards_to_add_agrees_with_survey(self, tmp_path, monkeypatch):
        m = _producer()
        monkeypatch.setattr(m, "SIDECAR", tmp_path / "absent.json")
        _rows, owed = m.survey()
        got = m.guards_to_add()
        assert got == sorted(owed), (
            f"guards_to_add() returned {len(got)} guard(s) against survey()'s "
            f"{len(owed)}; the public entry point has drifted from the function "
            f"that decides")
        assert got == sorted(set(got)), "guards_to_add() returned duplicates"

    def test_guards_to_add_is_sorted_so_a_caller_can_diff_two_runs(self, tmp_path,
                                                                   monkeypatch):
        m = _producer()
        monkeypatch.setattr(m, "SIDECAR", tmp_path / "absent.json")
        got = m.guards_to_add()
        assert got == sorted(got), "guards_to_add() is unsorted; set order would "
        "make 2 runs differ for no reason, which this project has recorded as "
        "making a measurement non-deterministic"
