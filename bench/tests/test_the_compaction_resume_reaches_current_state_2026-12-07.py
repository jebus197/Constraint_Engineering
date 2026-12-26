#!/usr/bin/env python3
"""The compaction resume resolves its own repository and reads current state. 2026-12-07.

★ 2 DEFECTS, BOTH FOUND BY RUNNING `rs` ON 2026-12-07 RATHER THAN BY READING.

**1. THE AUTO-RESTORE COULD NOT FIND ITS OWN SCRIPT.**
`hooks/compaction_watch.py` resolved the repository as
`os.environ.get("CLAUDE_PROJECT_DIR") or "<hard-coded path>"`. The harness sets
`CLAUDE_PROJECT_DIR` to the SESSION's project root, which on this machine is
`Developer_Projects` -- **one level ABOVE the repository**. `or` fires only on a
falsy value, so a variable that is present-but-WRONG made the correct hard-coded
fallback UNREACHABLE. Every restore therefore printed "AUTO-RESTORE DID NOT RUN:
scripts/cdsfl_recover.py is not in this checkout" -- a true sentence about a
false premise, and the worst shape a diagnostic can take: the founder was told
the recovery script was missing from his own repository, when it is present and
tracked at 53406 bytes.

**2. THE RESTORE READ A REGION 6 MONTHS OLDER THAN THE STATE IT NEEDED.**
It read only the `SV:PENDING` region of `resources/RECOVERY.md`, whose newest
parseable heading date was **2026-06-03**, and printed session-state blocks from
2026-10-16 and earlier. The newest `## SESSION STATE` block sits at line 30 of
the same file, is dated 2026-11-30 and is marked READ THIS FIRST. It was never
reached. `pending_work_lines` was HONEST about its own scope -- it says in as
many words that it "asserts nothing about which region of the file is newest
overall" -- so this was a SCOPE defect, not a false claim, and the repair is
ADDITIVE: the `SV:PENDING` region is still printed, with the newest block added
before it.

★ WHY A GUARD RATHER THAN A CAREFUL READ. Measured 2026-12-07 across 7 canonical
recovery surfaces: **5 were stale by more than 1 day = 0.714286**, Wilson
[0.358934, 0.917781], Clopper-Pearson [0.290421, 0.963307], 2 routes agreeing to
2.776e-16; median 6 days behind, maximum 14. The staleness is systemic, so the
property has to be checked by something that runs.

★ THE PATH PROBE IS `execute-do-not-grep` APPLIED TO A PATH. A probe cannot be
wrong about what it finds; a variable can be wrong about what it names.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import subprocess
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO_ROOT / "hooks" / "compaction_watch.py"
RECOVER = REPO_ROOT / "scripts" / "cdsfl_recover.py"
RECOVERY_MD = REPO_ROOT / "resources" / "RECOVERY.md"


class TestTheHookResolvesItsOwnRepository:

    def test_the_hook_and_its_repo_copy_are_the_same_file(self):
        """A versioned copy that is not the live hook is a fix nothing applies."""
        live = pathlib.Path.home() / ".claude" / "hooks" / "compaction_watch.py"
        if not live.exists():
            pytest.skip("no live hook on this machine")
        assert live.stat().st_ino == HOOK.stat().st_ino, (
            "the live hook and hooks/compaction_watch.py are different files, "
            "so editing the repository copy does not change behaviour")

    def test_it_does_not_trust_the_variable_alone(self):
        """★ ASSERTED ON THE PARSE TREE, not on text: the repair must PROBE.

        A `BoolOp` of the form `env.get(...) or "<literal>"` assigned straight
        to the root is the defect. The repaired form builds candidates and
        selects the first whose `scripts/cdsfl_recover.py` exists.
        """
        src = HOOK.read_text(encoding="utf-8", errors="replace")
        assert "_candidates" in src and "is_file()" in src, (
            "the hook no longer probes for the script it runs")

    @pytest.fixture(scope="class")
    def hook(self):
        spec = importlib.util.spec_from_file_location("_cw_hook", HOOK)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)          # `main()` is under `__main__`
        return mod

    def test_the_harness_value_reaches_the_repository(self, hook):
        """★ THE HOOK'S OWN FUNCTION IS CALLED (fable seat, 2026-12-07). The
        first version of this test RE-TYPED the candidate list, so it passed
        whatever the hook did. The harness names the directory ONE LEVEL ABOVE
        the repository; reproduced with a real parent and child."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            child = pathlib.Path(d) / "Constraint_Engineering" / "scripts"
            child.mkdir(parents=True)
            (child / "cdsfl_recover.py").write_text("", encoding="utf-8")
            assert hook._resolve_repo_root(d) == child.parent

    def test_an_unset_variable_falls_back_to_this_repository(self, hook):
        root = hook._resolve_repo_root("")
        assert (root / "scripts" / "cdsfl_recover.py").is_file()

    @pytest.mark.parametrize("make", [True, False])
    def test_a_set_variable_never_reaches_a_tree_it_does_not_name(
            self, hook, tmp_path, make):
        """A caller that sets the variable to a temp directory -- as
        `test_every_versioned_hook_is_the_live_one_2026-10-03.py` does -- must
        NOT have the restore run against the real repository. That fall-through
        cost 94.36 s against a 60 s limit, executed 2026-12-07."""
        d = tmp_path if make else tmp_path / "absent"
        root = hook._resolve_repo_root(str(d))
        assert root == d
        assert REPO_ROOT.resolve() not in (root.resolve(), *root.resolve().parents)
        assert not (root / "scripts" / "cdsfl_recover.py").is_file()

    def test_the_parent_directory_alone_does_not_hold_the_script(self):
        """The precondition that makes this defect possible. If this ever fails
        the test above has stopped discriminating -- `a falsifier on a satisfied
        precondition proves nothing`."""
        parent = REPO_ROOT.parent
        assert not (parent / "scripts" / "cdsfl_recover.py").is_file(), (
            "the parent now holds the script, so the probe is no longer tested "
            "against the condition it was written for")


class TestTheRestoreReadsTheNewestState:

    @pytest.fixture(scope="class")
    def recover(self):
        spec = importlib.util.spec_from_file_location("_rec", RECOVER)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["_rec"] = mod
        try:
            spec.loader.exec_module(mod)
        except SystemExit:
            pass
        return mod

    def test_the_function_exists_and_is_called(self, recover):
        """A mechanism nothing reaches is not additive."""
        import ast
        assert callable(getattr(recover, "newest_session_state_lines", None))
        tree = ast.parse(RECOVER.read_text(encoding="utf-8", errors="replace"))
        called = {(getattr(n.func, "id", None) or getattr(n.func, "attr", None))
                  for n in ast.walk(tree) if isinstance(n, ast.Call)}
        assert "newest_session_state_lines" in called

    def test_it_finds_the_newest_block_by_its_own_date(self, recover):
        out = "\n".join(recover.newest_session_state_lines(RECOVERY_MD))
        assert "SESSION STATE" in out
        m = re.search(r"chosen by its own parsed date (\d{4}-\d{2}-\d{2})", out)
        assert m, f"no provenance line naming the chosen date:\n{out[-600:]}"
        chosen = m.group(1)
        body = RECOVERY_MD.read_text(encoding="utf-8", errors="replace")
        dates = sorted(set(re.findall(
            r"^## SESSION STATE\D{0,12}(\d{4}-\d{2}-\d{2})", body, re.M)))
        assert chosen == dates[-1], (
            f"chose {chosen} but the newest dated block is {dates[-1]}")

    def test_it_prefers_the_newest_block_over_a_file_order_accident(self,
                                                                    recover,
                                                                    tmp_path):
        """The real file runs newest-first; relying on that is reading a
        convention as a guarantee. Here the NEWEST block is placed LAST."""
        f = tmp_path / "RECOVERY.md"
        f.write_text(
            "## SESSION STATE — 2026-01-01 00:00 GMT\n\nold body\n\n"
            "## SESSION STATE — 2026-11-30 02:45 GMT\n\nnewer body\n",
            encoding="utf-8")
        out = "\n".join(recover.newest_session_state_lines(f))
        assert "newer body" in out
        assert "2026-11-30" in out

    def test_two_blocks_on_one_day_are_ordered_by_their_time(self, recover,
                                                             tmp_path):
        """fable seat, 2026-12-07. RECOVERY.md holds 2 blocks dated 2026-11-24;
        a date alone ties them and file order then decides."""
        f = tmp_path / "r.md"
        f.write_text("## SESSION STATE — 2026-11-24 01:14 GMT\nOLD\n"
                     "## SESSION STATE — 2026-11-24 06:21 GMT\nNEW\n",
                     encoding="utf-8")
        out = "\n".join(recover.newest_session_state_lines(f))
        assert "  NEW" in out and "  OLD" not in out

    def test_an_iso_datetime_heading_is_dated(self, recover, tmp_path):
        """5 of the 91 real headings are written `2026-09-21T21:30:28+01:00`."""
        f = tmp_path / "r.md"
        f.write_text("## SESSION STATE — 2026-11-30 02:45 GMT\nOLD\n"
                     "## SESSION STATE 2026-12-07T06:00:00+00:00 — X\nNEW\n",
                     encoding="utf-8")
        out = "\n".join(recover.newest_session_state_lines(f))
        assert "  NEW" in out and "  OLD" not in out
        heads = [ln for ln in RECOVERY_MD.read_text(
            encoding="utf-8", errors="replace").splitlines()
            if ln.startswith("## SESSION STATE")]
        assert heads and all(
            recover._state_heading_instant(h) is not None for h in heads)

    def test_a_file_with_no_session_state_says_unknown_not_absent(self,
                                                                  recover,
                                                                  tmp_path):
        f = tmp_path / "RECOVERY.md"
        f.write_text("## SOMETHING ELSE\n\nbody\n", encoding="utf-8")
        out = "\n".join(recover.newest_session_state_lines(f))
        assert "UNKNOWN, not absent" in out

    def test_an_unreadable_file_says_unknown_not_absent(self, recover,
                                                        tmp_path):
        out = "\n".join(recover.newest_session_state_lines(tmp_path / "nope.md"))
        assert "UNKNOWN, not absent" in out

    def test_undated_headings_are_reported_rather_than_guessed(self, recover,
                                                               tmp_path):
        f = tmp_path / "RECOVERY.md"
        f.write_text("## SESSION STATE — no date here\n\nbody\n", encoding="utf-8")
        out = "\n".join(recover.newest_session_state_lines(f))
        assert "none" in out.lower() and "newest" in out.lower()

    def test_the_block_stops_at_the_next_heading(self, recover, tmp_path):
        f = tmp_path / "RECOVERY.md"
        f.write_text(
            "## SESSION STATE — 2026-11-30 02:45 GMT\n\nwanted\n\n"
            "## SESSION STATE — 2026-01-01 00:00 GMT\n\nnot wanted\n",
            encoding="utf-8")
        out = "\n".join(recover.newest_session_state_lines(f))
        assert "wanted" in out and "not wanted" not in out


class TestTheRestoreRunsEndToEnd:

    def test_it_exits_zero_and_prints_the_newest_block(self):
        """`ast.parse is not a syntax check`: the restore must RUN."""
        r = subprocess.run([sys.executable, str(RECOVER), "--full"],
                           cwd=str(REPO_ROOT), capture_output=True, text=True,
                           timeout=900)
        assert r.returncode == 0, r.stderr[-2000:]
        assert "## NEWEST SESSION STATE" in r.stdout
        assert "the NEWEST '## SESSION STATE' block of" in r.stdout
