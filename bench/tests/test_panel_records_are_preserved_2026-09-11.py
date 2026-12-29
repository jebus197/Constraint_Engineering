"""Panel output must survive the machine it was produced on.

THE DIRECTIVE, verbatim: *"All P-pass results, external reviews (human or
machine), and both potential and actual adversarial findings, must be presented
in full and in unfiltered format ... Always save these findings to an
appropriate user-defined resource. Never summarise in place of the full
output."*

THE EXPOSURE, MEASURED 2026-09-11 -- AND THE FIRST STATEMENT OF IT HERE WAS TOO
STRONG. This said `.gitignore:41` excludes `bench/logs/` "entirely, so it is
recoverable by no commit". **6,462 files under it are TRACKED**, committed before
that rule took effect, and a clone carries 159 subdirectories. What is true, and
is the finding, is narrower and sharper: of the 78 directories holding review
output, **64 were wholly untracked -- 82.0513%, Wilson [72.0976%, 88.9961%],
Clopper-Pearson [71.7227%, 89.8251%]** -- and **0 of the 14 that survive a clone
is a post-ruling round**. Every panel round run under Section P was recoverable
by no commit. None was partially tracked, which is the one good thing here: a
half-tracked record would look present and be incomplete. On 2026-09-10 rounds 4, 5 and 6 were rescued by hand and a
README was written explaining why. That rescue was an ACT, not a mechanism, so:

    panel rounds in bench/logs : 12
    fully mirrored             : 0
    preserved: 0/12 = 0.0000%  Wilson [0.0000%, 24.2494%]

Nine rounds had never been copied at all, and the 3 that had were INCOMPLETE --
each was missing its `seat_proposals.diff`, the file that records what the seats
actually wrote rather than what they said.

AND THE FIRST MECHANISM SELECTED BY NAME, SO ITS OWN 100% WAS A FALSE ZERO.
It matched `^panel_round\\d+`, the convention adopted on 2026-09-10, and reported
"12 of 12 preserved" an hour after it was written. Selecting instead by CONTENT
-- a directory holding a seat reply or a BRIEF.md -- the population is **78
directories totalling 9.98 MB, of which 12 were mirrored: 15.3846%, Wilson
[9.0255%, 24.9933%], Clopper-Pearson [8.2102%, 25.3321%]**. The other 66 are
every review run before the naming convention. The session's recurring defect
again: a scanner that resolves 1 form of a thing and reports a false zero for the
other. Now 78 of 78. `scripts/mirror_panel_records_2026-09-11.py`
does the rescue as a mechanism; this file keeps it done.

A RATCHET, NOT A ONE-OFF. The whole point is that the next round cannot slip
through the way 9 did.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "mirror_panel_records_2026-09-11.py"

#: Seat files that would prove a PAID dispatch. The founder reserves spending to
#: himself, so their absence is asserted rather than asserted about.
PAID_SEATS = ("cx.json", "cgpt.json", "ds.json")


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("mirror", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


#: The date Section P made a panel review a precondition on closing any entry.
RULING = "2026-09-09"


def _post_ruling(mod):
    """Post-ruling rounds present in THIS checkout's bench/logs.

    MY EARLIER CLAIM WAS WRONG AND IS CORRECTED HERE. This file said a clone has
    no `bench/logs/` at all. It has one: **6,462 files under it are TRACKED**,
    committed before `.gitignore:41` took effect, and a clone carries 159
    subdirectories. What a clone does NOT have is the recent record -- measured
    2026-09-11, **14 of the 78 review directories survive a clone, all `confer_*`
    and `pr_*` dated May to August, and 0 post-ruling rounds do**.

    So the skip condition is not "no archive" but "no post-ruling round", which
    is the population every comparison below is actually about. Asserting an
    absolute round count was a working-tree fact dressed as a universal, and it
    took 3 tests red in a clone.
    """
    return [d for d in mod.rounds()
            if (mod.round_date(d.name) or "") >= RULING]


def _requires_the_archive(mod):
    """Skip, with the reason, when this checkout has no panel archive.

    A CLONE HAS NO `bench/logs/` AT ALL -- `.gitignore:41` excludes it -- which
    is the whole reason this file exists. So in a clone there is nothing to
    compare the mirror against, and the comparison must SKIP rather than fail.

    IT WAS NOT WRITTEN THAT WAY AND THE CLONE CAUGHT IT WITHIN THE HOUR. The
    anti-vacuity assertion `len(rounds) >= 10` fired in a fresh clone at
    287c4ff with `only 0 panel round(s) found`, so a test written to close a
    clone-only defect became one. That is the 12th instance this session of a
    check that reads a legitimately absent thing as a fault.

    THE CLAIM AND ITS ANTI-VACUITY GUARD SKIP TOGETHER, which is the pattern
    `scripts/fresh_clone_census_2026-09-10.py` already records for
    `test_panel_conditions_are_met_2026-09-10.py`: if only the guard skipped,
    the claim would pass on an empty set and report success for doing nothing.
    `TestTheMirrorSurvivesInAClone` below is what a clone CAN check, so this
    file is not simply switched off there.
    """
    if not _post_ruling(mod):
        pytest.skip(
            "this checkout holds no POST-RULING round under bench/logs, which is "
            "the population these comparisons are about. The mirror itself is "
            "checked by TestTheMirrorSurvivesInAClone, which runs everywhere.")


class TestTheMirrorSurvivesInAClone:
    """What a clone CAN check: that the COPIES are here and carry content.

    Without this the file would skip entirely in a clone, and a test that is
    switched off wherever the artefact it protects actually matters is not a
    guard. The copies are tracked, so they are present in every checkout.
    """

    def test_the_mirror_holds_rounds(self):
        root = REPO / "experimental_notes" / "evidence"
        dirs = [d for parent in sorted(root.glob("panel_records_*"))
                for d in sorted(parent.iterdir()) if d.is_dir()]
        assert len(dirs) >= 70, (
            f"the tracked mirror holds {len(dirs)} round(s); the panel output "
            f"that survives a clone is only what is in here")

    def test_every_mirrored_round_carries_a_reply_or_a_brief(self):
        """A REPLY OR A BRIEF, because both are the record.

        This required `cc2.json` or `fable.json`, which was true of the 12
        rounds it was written against and false of the archive: the older
        reviews used `cx`, `cgpt`, `ds` and `ge`, and 1 directory
        (`panel_todays_fixes_20260906T175435Z`) holds a brief and no reply at
        all. A test that demands the current convention of a historical record
        is asking the past to have been the present."""
        root = REPO / "experimental_notes" / "evidence"
        wanted = ("cc2.json", "fable.json", "cx.json", "cgpt.json", "ds.json",
                  "ge.json", "BRIEF.md.txt", "BRIEF.md")
        empty = []
        for parent in sorted(root.glob("panel_records_*")):
            for d in sorted(parent.iterdir()):
                if not d.is_dir():
                    continue
                if not any((d / n).is_file() for n in wanted):
                    empty.append(d.name)
        assert not empty, (
            f"{empty} are mirrored directories holding neither a seat reply nor "
            f"a brief, so the copy preserves a shape rather than a record")


class TestEveryRoundIsPreserved:
    def test_nothing_is_unmirrored(self, mod):
        _requires_the_archive(mod)
        ok, missing, diverged = mod.state()
        assert not missing, (
            f"{len(missing)} panel artefact(s) exist only in the ignored "
            f"directory: {missing[:10]}. Run:\n"
            f"  python3 scripts/mirror_panel_records_2026-09-11.py")

    def test_no_copy_has_diverged_from_its_original(self, mod):
        """A mirror that silently diverged would be worse than no mirror: it
        would look like the record. Compared by sha256, not by size or mtime."""
        _requires_the_archive(mod)
        _ok, _missing, diverged = mod.state()
        assert not diverged, diverged

    def test_the_check_mode_agrees(self, mod):
        """EXECUTED. The assertions above call `state()`; this runs the script
        a reader would run, so the 2 cannot drift apart."""
        _requires_the_archive(mod)
        r = subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=REPO,
                           capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stdout[-1500:]
        assert "NOT mirrored   : 0" in r.stdout, r.stdout[-800:]


class TestTheSetIsNotEmpty:
    """ANTI-VACUITY. With no rounds at all, every assertion above passes."""

    def test_rounds_exist_to_check(self, mod):
        _requires_the_archive(mod)
        post = _post_ruling(mod)
        assert len(post) >= 10, (
            f"only {len(post)} post-ruling round(s) found under bench/logs; if "
            f"the archive has moved, point the script at its new home rather "
            f"than letting this test pass on an empty set")

    def test_each_mirrored_round_carries_real_content(self, mod):
        """A directory of empty files would satisfy sha256 equality on both
        sides and preserve nothing."""
        _requires_the_archive(mod)
        thin = []
        for r in mod.rounds():
            d = mod.dest_for(r)
            total = sum(f.stat().st_size for f in d.iterdir() if f.is_file())
            if total < 2000:
                thin.append(f"{d.name}: {total} bytes")
        assert not thin, thin


class TestThePaidRoundsArePreserved:
    """Whether a paid round was AUTHORISED is asked in `test_panel_conditions_are_met_2026-09-10.py`, beside the other
    checks that read the founder's ledger. The paid start of an experiment reads that ledger too since 2026-12-29, and a
    file that shares a module with the start may not stand in the slow list (`does_the_lane_reach_the_run_path`)."""

    def test_the_historical_paid_rounds_are_preserved_too(self, mod):
        """The 16 directories that DO hold a paid reply are part of the record
        and must be mirrored like any other. An exemption for them would lose
        exactly the runs that cost money."""
        _requires_the_archive(mod)
        ok, missing, _diverged = mod.state()
        paid_rounds = [r.name for r in mod.rounds()
                       if any((r / n).exists() for n in PAID_SEATS)]
        assert paid_rounds, "no paid round found; this test is checking nothing"
        unpreserved = [n for n in paid_rounds
                       if any(m.split("/")[0] == n for m in missing)]
        assert not unpreserved, unpreserved


class TestTheSuffixConventionIsFollowed:
    def test_markdown_is_stored_as_md_txt(self, mod):   # noqa: D401
        """The commit-time note linter refuses a verbatim archival brief, and
        satisfying it would mean EDITING the record. `.md.txt` keeps the brief
        out of the note scanner without changing 1 byte -- the same answer
        `experimental_notes/evidence/` already uses for seat-written `.py.txt`."""
        bad = []
        for r in mod.rounds():
            d = mod.dest_for(r)
            if not d.is_dir():
                continue
            bad += [str(f.relative_to(REPO)) for f in d.iterdir()
                    if f.suffix == ".md"]
        assert not bad, (
            f"{bad} are stored as .md, so the note linter will refuse the "
            f"commit that adds them and the only way to satisfy it is to edit "
            f"the record")
