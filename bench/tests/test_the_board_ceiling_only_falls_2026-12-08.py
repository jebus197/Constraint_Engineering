"""The commit board's ceiling is NON-INCREASING, and de-wiring it goes red here.

★ HIS INSTRUCTION, 2026-12-08: an unbreakable enforcement of the measured
development best practices. `bench/board_budget.py` is the mechanism and
`hooks/pre-commit` is where it refuses. This file is the SECOND lock: without
it the hook's block could be deleted in the same commit that grows the board,
and nothing would notice.

THE 2 LOCKS COMPOSE, which is the whole design:
  * the HOOK refuses a commit whose board exceeds the ceiling, or whose ceiling
    ROSE against HEAD;
  * this GUARD refuses a commit that removes the hook's block, or that raises
    the ceiling, or whose board exceeds it.
So growing the board requires removing a guard, or editing the module AND the
hook AND this file AND getting all 3 past a board that runs this file.

★ THE WIRING IS TESTED BY EXECUTION, NOT BY A NAME SEARCH. The hook's block is
self-contained between `# >>> CDSFL board budget` and `# <<< CDSFL board
budget`; `TestTheWiringRefuses` extracts it, writes it to a temporary script and
RUNS it against a doctored module. A test that merely asserted the hook
mentions `board_budget` would pass a block that had been commented out, which is
this project's recorded `a substring is not a call`.
"""
from __future__ import annotations

import ast
import importlib.util
import pathlib
import re
import json
import shutil
import subprocess
import sys

import pytest
import textwrap
import time
import os
import signal

from _drive_the_runner import GREEN, drive, needs_vm_stat

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "pre-commit"
MODULE = REPO / "bench" / "board_budget.py"
_OPEN = "# >>> CDSFL board budget"
_CLOSE = "# <<< CDSFL board budget"


@pytest.fixture(scope="module")
def bb(tmp_path_factory):
    spec = importlib.util.spec_from_file_location("board_budget_under_test",
                                                  MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    #: ★ SEALED FROM THIS MACHINE'S OWN RECORDS, 2026-12-23. 4 tests below ask what
    #: happens when no lane was recorded, and they read the LIVE record to do it. The
    #: day somebody recorded a real lane -- which is what a start now requires -- they
    #: would have turned the board red for a correct file.
    nowhere = tmp_path_factory.mktemp("no_records")
    mod.LANE_RECORD = nowhere / "lane_record.json"
    mod.BOARD_RECORD = nowhere / "board_record.json"
    return mod


def _fake_repo(tmp_path, *, guards: int, ceiling: int,
               head_ceiling: int | None) -> pathlib.Path:
    """A real git repo with a declared board and a committed ceiling.

    A REAL repo, not a stub: `ceiling_at_head` shells out to git, so a fake
    would test the fake. `head_ceiling=None` leaves the module uncommitted,
    which is the FIRST-LANDING state.
    """
    r = tmp_path / f"repo_{guards}_{ceiling}_{head_ceiling}"
    (r / "hooks").mkdir(parents=True)
    (r / "bench").mkdir(parents=True)
    names = " ".join(f"bench/tests/test_g{i}.py" for i in range(guards))
    (r / "hooks" / "pre-commit").write_text(
        f'#!/bin/sh\nGUARDS="{names}"\n', encoding="utf-8")
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin:/usr/local/bin"}
    def git(*a):
        subprocess.run(["git", *a], cwd=str(r), check=True,
                       capture_output=True, env=env)
    git("init", "-q")
    if head_ceiling is not None:
        (r / "bench" / "board_budget.py").write_text(
            f"BOARD_CEILING = {head_ceiling}\n", encoding="utf-8")
        git("add", "-A")
        git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed",
            "--no-verify")
    else:
        (r / "x").write_text("x", encoding="utf-8")
        git("add", "-A")
        git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed",
            "--no-verify")
    #: the WORKING-TREE ceiling, which is what `check()` compares
    (r / "bench" / "board_budget.py").write_text(
        f"BOARD_CEILING = {ceiling}\n", encoding="utf-8")
    return r


class TestTheRatchetIsOneWay:
    """EXECUTED against real git repositories, 1 per case."""

    def test_a_raised_ceiling_is_refused(self, bb, tmp_path, monkeypatch):
        r = _fake_repo(tmp_path, guards=10, ceiling=500, head_ceiling=382)
        monkeypatch.setattr(bb, "BOARD_CEILING", 500)
        ok, why = bb.check(r)
        assert ok is False, why
        assert "RAISED" in why and "382" in why and "500" in why, why

    def test_the_same_ceiling_is_allowed(self, bb, tmp_path, monkeypatch):
        r = _fake_repo(tmp_path, guards=382, ceiling=382, head_ceiling=382)
        monkeypatch.setattr(bb, "BOARD_CEILING", 382)
        ok, why = bb.check(r)
        assert ok is True, why
        assert "one-in-one-out" in why, why

    def test_a_lowered_ceiling_is_allowed_and_asks_for_more(self, bb, tmp_path,
                                                            monkeypatch):
        r = _fake_repo(tmp_path, guards=100, ceiling=200, head_ceiling=382)
        monkeypatch.setattr(bb, "BOARD_CEILING", 200)
        ok, why = bb.check(r)
        assert ok is True, why
        assert "should now be lowered to 100" in why, why

    def test_a_board_over_the_ceiling_is_refused(self, bb, tmp_path,
                                                 monkeypatch):
        r = _fake_repo(tmp_path, guards=400, ceiling=382, head_ceiling=382)
        monkeypatch.setattr(bb, "BOARD_CEILING", 382)
        ok, why = bb.check(r)
        assert ok is False, why
        assert "400 FILES AGAINST A CEILING OF 382" in why, why
        assert "Move 18 guard(s)" in why, why

    def test_the_first_landing_seeds_rather_than_refusing(self, bb, tmp_path,
                                                          monkeypatch):
        """★ THE P-PASS THAT SAVED THIS MECHANISM FROM DYING ON DAY 1.

        The first version returned None both for "not committed yet" and for
        "git unavailable", and refused on None -- so it refused the very commit
        that would have introduced it. A gate whose first act is to block its
        own adoption gets an escape set immediately and never unset.
        """
        r = _fake_repo(tmp_path, guards=382, ceiling=382, head_ceiling=None)
        monkeypatch.setattr(bb, "BOARD_CEILING", 382)
        ok, why = bb.check(r)
        assert ok is True, why
        assert "FIRST LANDING" in why, why

    def test_a_first_landing_seeded_too_low_is_still_refused(self, bb, tmp_path,
                                                             monkeypatch):
        """Seeding is not a blank cheque: the board-size check still applies."""
        r = _fake_repo(tmp_path, guards=400, ceiling=382, head_ceiling=None)
        monkeypatch.setattr(bb, "BOARD_CEILING", 382)
        ok, why = bb.check(r)
        assert ok is False, why
        assert "FIRST LANDING" in why and "already below" in why, why

    def test_an_unparseable_board_refuses_rather_than_reading_as_empty(
            self, bb, tmp_path, monkeypatch):
        r = tmp_path / "noguards"
        (r / "hooks").mkdir(parents=True)
        (r / "hooks" / "pre-commit").write_text("#!/bin/sh\n", encoding="utf-8")
        ok, why = bb.check(r)
        assert ok is False, why
        assert "0 guard files" in why, why

    def test_no_git_refuses_rather_than_failing_open(self, bb, tmp_path,
                                                     monkeypatch):
        r = tmp_path / "nogit"
        (r / "hooks").mkdir(parents=True)
        names = " ".join(f"bench/tests/test_g{i}.py" for i in range(5))
        (r / "hooks" / "pre-commit").write_text(
            f'#!/bin/sh\nGUARDS="{names}"\n', encoding="utf-8")
        head, state = bb.ceiling_at_head(r)
        assert state == "no-git", (head, state)
        ok, why = bb.check(r)
        assert ok is False, why
        assert "git could not be reached" in why, why


class TestTheLiveBoardIsWithinItsCeiling:
    def test_the_real_board_passes_its_own_check(self, bb):
        ok, why = bb.check(REPO)
        assert ok is True, why

    def test_the_ceiling_is_not_above_the_value_at_head(self, bb):
        head, state = bb.ceiling_at_head(REPO)
        if state != "read":
            pytest.skip(f"no committed ceiling yet (state={state})")
        assert bb.BOARD_CEILING <= head, (
            f"the ceiling rose from {head} to {bb.BOARD_CEILING}; it is "
            f"NON-INCREASING by {bb.CEILING_RULED_BY}")

    def test_the_board_list_comes_from_the_hook_not_a_second_derivation(self,
                                                                        bb):
        """pf:81726586134b: cy_resume keeps its own list and answers 384."""
        from_hook = bb.board_files(REPO)
        raw = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
        m = re.search(r'GUARDS="(.*?)"', raw, re.S)
        assert m, "the hook has no GUARDS block"
        assert from_hook == [x.strip() for x in m.group(1).split() if x.strip()]

    def test_the_low_water_mark_never_exceeds_the_ceiling(self, bb):
        assert bb.low_water(REPO) <= bb.BOARD_CEILING


class TestTheWiringRefuses:
    """★ THE BLOCK IS EXTRACTED AND RUN. A name search would pass a block that
    had been commented out."""

    def _block(self) -> str:
        """★ THE MARKERS ARE MATCHED AS WHOLE LINES, and that is a P-PASS
        repair of this very file, 2026-12-08.

        It used `t.count(_OPEN) == 1`, a SUBSTRING test. The mutation harness
        renamed the marker to `# >>> CDSFL board budget REMOVED` -- which still
        CONTAINS the opener -- so the count stayed 1, the split still worked,
        and deleting the wiring went GREEN. That is this project's recorded
        `a prefix is not an identity`, committed inside the guard written to
        prevent exactly this class.
        """
        lines = HOOK.read_text(encoding="utf-8").splitlines()
        opens = [i for i, l in enumerate(lines) if l.strip() == _OPEN]
        closes = [i for i, l in enumerate(lines) if l.strip() == _CLOSE]
        assert len(opens) == 1 and len(closes) == 1, (
            f"the hook's board-budget markers must each appear EXACTLY once as "
            f"their own line; found {len(opens)} opener(s) and "
            f"{len(closes)} closer(s). The ceiling is not wired into the gate "
            f"that refuses.")
        assert closes[0] > opens[0], "the markers are inverted"
        return "\n".join(lines[opens[0] + 1:closes[0]])

    def test_the_block_is_present_exactly_once(self):
        assert "board_budget" in self._block()

    def _run(self, tmp_path, module_body: str, env_extra=None):
        d = tmp_path / "run"
        (d / "bench").mkdir(parents=True, exist_ok=True)
        (d / "bench" / "__init__.py").write_text("", encoding="utf-8")
        if module_body is not None:          # None = the FILE is absent
            (d / "bench" / "board_budget.py").write_text(module_body,
                                                         encoding="utf-8")
        script = d / "block.sh"
        script.write_text("#!/bin/sh\n" + self._block() + "\nexit 0\n",
                          encoding="utf-8")
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin",
               "HOME": str(d)}
        if env_extra:
            env.update(env_extra)
        return subprocess.run([ "sh", str(script)], cwd=str(d),
                              capture_output=True, text=True, env=env,
                              timeout=120)

    def test_the_block_EXITS_1_when_the_budget_refuses(self, tmp_path):
        r = self._run(tmp_path, "def main(argv=None):\n"
                                "    print('REFUSES: over budget')\n"
                                "    return 1\n")
        assert r.returncode == 1, (r.returncode, r.stdout, r.stderr)
        assert "NOTHING IS DELETED" in r.stderr, r.stderr

    def test_the_block_EXITS_0_when_the_budget_allows(self, tmp_path):
        r = self._run(tmp_path, "def main(argv=None):\n"
                                "    print('OK')\n"
                                "    return 0\n")
        assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)

    def test_the_escape_is_honoured_and_is_the_ONLY_escape(self, tmp_path):
        r = self._run(tmp_path, "def main(argv=None):\n    return 1\n",
                      env_extra={"CDSFL_BOARD_BUDGET_OK": "1"})
        assert r.returncode == 0, (
            "CDSFL_BOARD_BUDGET_OK=1 must bypass the check, so a genuine "
            "emergency is not blocked by it")

    def test_a_module_that_CRASHES_still_refuses(self, tmp_path):
        """FAIL CLOSED. An import error must not read as permission."""
        r = self._run(tmp_path, "raise RuntimeError('boom')\n")
        assert r.returncode == 1, (r.returncode, r.stderr)

    #: 2026-12-23, from the free panel of 2026-12-15. The absent arm shipped with
    #: 0 tests reaching it, and its probe read any import error whose name began
    #: with `bench` as absence, so a PRESENT but broken control was skipped. The
    #: case above raises RuntimeError, the 1 class that probe could not misread.
    @pytest.mark.parametrize("head", (
        "import bench.a_sibling_that_was_renamed\n",
        "import benchmark_helpers_that_are_not_installed\n",
        "from bench.a_module_that_is_gone import a_name\n",
        "def (\n"))
    def test_a_PRESENT_module_that_cannot_be_imported_still_refuses(
            self, tmp_path, head):
        r = self._run(tmp_path, head + "def main(argv=None):\n    return 0\n")
        assert r.returncode == 1, (r.returncode, r.stderr[-400:])
        assert "NOT APPLICABLE" not in r.stderr, r.stderr[-400:]

    def test_an_ABSENT_module_is_skipped_and_the_gate_SAYS_SO(self, tmp_path):
        r = self._run(tmp_path, None)
        assert r.returncode == 0, (r.returncode, r.stderr[-400:])
        assert "NOT APPLICABLE" in r.stderr, r.stderr[-400:]

    def test_this_guard_is_itself_declared_on_the_board(self, bb):
        """An enforcement guard the board does not run is an unwired addition,
        which is `additive-standard`'s symmetric half.

        ★ MEMBERSHIP IN THE PARSED LIST, NOT A MENTION ANYWHERE IN THE FILE,
        and that is the 3rd P-PASS repair of this same class tonight. The first
        version asked whether this file's name appeared in the hook's TEXT --
        and it does, in the block comment at line 1444 that names this very
        test. So dropping the guard from GUARDS went GREEN. A mention is not
        membership, exactly as a substring is not a call.
        """
        mine = pathlib.Path(__file__).name
        declared = [pathlib.Path(x).name for x in bb.board_files(REPO)]
        assert mine in declared, (
            f"{mine} is not in the hook's GUARDS list ({len(declared)} "
            f"entries), so removing the hook's budget block would not turn "
            f"the board red. It may still be MENTIONED in a comment, which is "
            f"not membership.")


_TIER_OPEN = "# >>> CDSFL tier gate"
_TIER_CLOSE = "# <<< CDSFL tier gate"


class TestTheTierGateDecidesTheBoardsScope:
    """★ ADVISORY RULE 1 MECHANISED, and tested by RUNNING the block.

    The Test-Suite Inversion advisory of 2026-12-08 is a compulsory standing
    rule: the full board is a MILESTONE GATE ONLY, and between gates full-board
    runs are out of scope. The hook now writes the board's file set from the
    DIFF-DERIVED ladder between milestones and from all of `GUARDS` at a
    milestone.

    ★ THESE TESTS LIVE IN THIS FILE RATHER THAN A NEW ONE BECAUSE THE CEILING
    THIS FILE GUARDS FORBIDS A NEW BOARD FILE WITHOUT REMOVING ONE. The
    mechanism bound its own author within an hour of being built, and the
    correct response was to consolidate: the tier gate and the ceiling are the
    same concern -- control of the board's scope -- so 1 guard covers both.

    THE SCOPED GATE IS INCOMPLETE BY DESIGN. 68 of 332 board guards derive
    their subjects at runtime, so no diff can select them. That is why a
    milestone gate exists at all, and `test_the_scoped_tier_states_its_own_
    incompleteness` asserts the hook SAYS so rather than implying it.
    """

    def _block(self) -> str:
        lines = HOOK.read_text(encoding="utf-8").splitlines()
        o = [i for i, l in enumerate(lines) if l.strip() == _TIER_OPEN]
        c = [i for i, l in enumerate(lines) if l.strip() == _TIER_CLOSE]
        assert len(o) == 1 and len(c) == 1, (
            f"the tier-gate markers must each appear EXACTLY once as their own "
            f"line; found {len(o)} opener(s), {len(c)} closer(s). Advisory "
            f"rule 1 is not wired.")
        assert c[0] > o[0], "the tier markers are inverted"
        return "\n".join(lines[o[0] + 1:c[0]])

    def _run(self, tmp_path, *, guards, ladder, env_extra=None, asks=""):
        """Execute the block and report which set it wrote. `asks` runs just before it."""
        d = tmp_path / f"tier_{len(guards)}_{len(ladder)}_{bool(env_extra)}"
        d.mkdir(parents=True, exist_ok=True)
        out = d / "list.txt"
        script = d / "block.sh"
        script.write_text(
            "#!/bin/sh\n"
            f'GUARDS="{guards}"\n'
            f'_CDSFL_LADDER="{ladder}"\n'
            f'_CDSFL_BOARD_LIST="{out}"\n'
            + asks + "\n" + self._block() + "\nexit 0\n", encoding="utf-8")
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(d)}
        if env_extra:
            env.update(env_extra)
        r = subprocess.run(["sh", str(script)], cwd=str(d), env=env,
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, (r.returncode, r.stderr)
        written = [x.strip() for x in out.read_text(encoding="utf-8").split()
                   if x.strip()]
        return written, r.stderr

    GUARDS = "a.py b.py c.py d.py e.py"
    LADDER = "b.py d.py"

    def test_a_milestone_gate_runs_the_FULL_board(self, tmp_path):
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder=self.LADDER,
                             env_extra={"CDSFL_MILESTONE_GATE": "1"})
        assert got == self.GUARDS.split(), got
        assert "MILESTONE GATE" in err, err

    def test_a_FAILED_ladder_runs_the_full_board_not_smoke(self, tmp_path):
        """2026-12-09 joint round. The ladder's exit code was discarded, so a
        CRASHED ladder (empty stdout, exit 1) read as a 0-selection and the
        commit got the 4-guard smoke tier. Fail closed instead."""
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder="",
                             env_extra={"_CDSFL_LADDER_RC": "1"})
        assert got == self.GUARDS.split(), got
        assert "ladder FAILED" in err, err

    @pytest.mark.parametrize(("rc", "says", "runs"), [(3, "", GUARDS), (0, LADDER, LADDER)],
                             ids=["it failed", "it answered"])
    def test_the_ladder_exit_code_is_captured_by_the_hook(self, tmp_path, rc, says, runs):
        """The hook's own lines, from asking the ladder to choosing the files, with a
        stand-in for the ladder. The tests around this one SET the exit code; here the hook
        has to read it."""
        asks = re.search(r'^if \[ -z "\$\{CDSFL_SKIP_LADDER:-\}" \]; then\n.*?^fi$',
                         HOOK.read_text(encoding="utf-8"), re.M | re.S).group()
        ladder = tmp_path / "python3"
        ladder.write_text('#!/bin/sh\ncase "$*" in *--paths-only*) '
                          f'echo "{says}"; exit {rc};; esac\n', encoding="utf-8")
        ladder.chmod(0o755)
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder="", asks=asks,
                             env_extra={"PATH": f"{tmp_path}:/usr/bin:/bin"})
        assert got == runs.split(), err

    def test_between_milestones_the_gate_is_the_diff_derived_set(self,
                                                                 tmp_path):
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder=self.LADDER)
        assert got == self.LADDER.split(), got
        assert "BETWEEN MILESTONES" in err, err

    def test_the_scoped_tier_states_its_own_incompleteness(self, tmp_path):
        """A fast gate that implies completeness is worse than a slow one."""
        _, err = self._run(tmp_path, guards=self.GUARDS, ladder=self.LADDER)
        assert "INCOMPLETE BY DESIGN" in err, err
        assert "glob at runtime" in err, err
        assert "CDSFL_MILESTONE_GATE=1" in err, (
            "the scoped tier must name the route to a full board, or an "
            "operator who needs one cannot find it")

    def test_a_skipped_ladder_FAILS_CLOSED_to_the_full_board(self, tmp_path):
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder=self.LADDER,
                             env_extra={"CDSFL_SKIP_LADDER": "1"})
        assert got == self.GUARDS.split(), got
        assert "SKIPPED" in err, err

    def test_an_empty_ladder_RUNS_THE_SMOKE_TIER(self, tmp_path):
        """★ THIS ASSERTION WAS CHANGED ON 2026-12-08 BECAUSE THE RULE CHANGED,
        NOT BECAUSE THE TEST WAS INCONVENIENT, and the distinction is the whole
        reason this docstring is long.

        It previously read `test_an_empty_ladder_FAILS_CLOSED_to_the_full_board`
        and asserted the hook wrote ALL of `GUARDS`. His ruling of 2026-12-08 on
        Orchestrator_Advisory_Milestone_Only_Boards_Cy_Monitoring_Final_2026-12-08.md
        reserves full-board runs for milestone events, so the old fallback is now
        the forbidden action and the old assertion pinned it as required.

        THE SAFETY HALF IS KEPT, which is what stops this being a weakening: a
        gate of 0 files is still not a gate, so the branch must write a NON-EMPTY
        set, and it must be the declared smoke set rather than whatever happens
        to be lying around. 3 properties, each asserted separately:
          1. the set written is non-empty -- nothing runs unverified;
          2. it is EXACTLY the hook's own SMOKE_GUARDS, parsed by the module that
             declares the board, so the 2 cannot drift;
          3. it is STRICTLY SMALLER than the full board -- otherwise "smoke" is
             the full board under a new name, which is the inversion the advisory
             exists to reverse.
        """
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder="")
        assert got, "the empty-ladder branch wrote NO files: a gate of 0 is not a gate"
        assert "SMOKE" in err, err
        assert got != self.GUARDS.split(), (
            "the empty-ladder branch still wrote the whole board, which advisory "
            "rule 1 reserves for milestone events")

    def test_the_smoke_tier_is_the_hooks_own_and_is_smaller_than_the_board(self, bb):
        """2nd route, against the LIVE hook rather than a fixture: the smoke set
        is parsed from the hook by the module that parses the board, it is a
        SUBSET of the board, and it is far smaller."""
        smoke = bb.smoke_files(REPO)
        board = bb.board_files(REPO)
        assert smoke, "the live hook declares no SMOKE_GUARDS"
        assert set(smoke) <= set(board), (
            f"smoke files not declared on the board: {sorted(set(smoke) - set(board))}")
        assert len(smoke) < len(board), (len(smoke), len(board))
        assert bb.smoke_findings(REPO) == [], bb.smoke_findings(REPO)

    def test_an_empty_smoke_tier_is_refused(self, bb, monkeypatch):
        """DRIVEN. An empty smoke set would turn the one commit nothing else
        watches into the least verified one."""
        monkeypatch.setattr(bb, "smoke_files", lambda *a, **k: [])
        assert any("EMPTY" in f for f in bb.smoke_findings(REPO))

    def test_a_smoke_file_off_the_board_is_refused(self, bb, monkeypatch):
        """DRIVEN. The 2 sets drifting apart is how a smoke guard stops being
        covered by the milestone board as well."""
        monkeypatch.setattr(bb, "smoke_files",
                            lambda *a, **k: ["bench/board_budget.py"])
        assert any("NOT declared on the board" in f for f in bb.smoke_findings(REPO))

    def test_a_smoke_tier_that_has_become_a_board_is_refused(self, bb, monkeypatch):
        """DRIVEN. Above about 12 files it is a small board wearing the word
        smoke, and the cost it was built to avoid comes back."""
        monkeypatch.setattr(bb, "smoke_files",
                            lambda *a, **k: bb.board_files(REPO)[:20])
        assert any("wearing the word smoke" in f for f in bb.smoke_findings(REPO))

    def test_the_tier_gate_precedes_the_chunked_runner(self):
        src = HOOK.read_text(encoding="utf-8")
        tier = src.index(_TIER_CLOSE)
        runner = src.index("scripts/chunked_suite_2026-11-30.py >>")
        assert tier < runner, (
            "the tier gate must write the file set BEFORE the runner reads it")

    def test_the_advisory_is_cited_by_name_so_adoption_is_checkable(self):
        """scripts/which_advisories_are_unadopted_2026-11-26.py exits 1 while an
        advisory is uncited, and it reported this one unadopted until now."""
        src = HOOK.read_text(encoding="utf-8")
        blk = self._block()
        assert "milestone gate only" in blk.lower(), blk[:200]
        assert "Test-Suite Inversion" in blk, (
            "the advisory this block implements is not named in it, so nothing "
            "can tell an implemented rule from a coincidence")


def _repo_with_board(tmp_path, *, head_guards: int, tree_guards: int,
                     ceiling: int, seed_in_tree: bool = False,
                     seed_at_head: bool = False) -> pathlib.Path:
    """A real git repo whose board size DIFFERS between HEAD and the tree.

    `_fake_repo` above commits the hook at the same size it leaves in the tree,
    so it cannot express the case both free seats demonstrated: a board that
    dipped at HEAD and refilled in the tree. This helper separates the 2.

    `seed_at_head` / `seed_in_tree` place `RATCHET_SEED_FILE` on the respective
    board, which is what the self-retiring allowance keys on.
    """
    import bench.board_budget as _bb_for_name
    seed = _bb_for_name.RATCHET_SEED_FILE
    r = (tmp_path / f"brd_{head_guards}_{tree_guards}_{ceiling}"
                    f"_{int(seed_at_head)}{int(seed_in_tree)}")
    (r / "hooks").mkdir(parents=True)
    (r / "bench").mkdir(parents=True)

    def names(n, with_seed):
        out = [f"bench/tests/test_g{i}.py" for i in range(n - (1 if with_seed else 0))]
        if with_seed:
            out.append(seed)
        return " ".join(out)

    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin:/usr/local/bin"}

    def git(*a):
        subprocess.run(["git", *a], cwd=str(r), check=True,
                       capture_output=True, env=env)

    (r / "hooks" / "pre-commit").write_text(
        f'#!/bin/sh\nGUARDS="{names(head_guards, seed_at_head)}"\n',
        encoding="utf-8")
    (r / "bench" / "board_budget.py").write_text(
        f"BOARD_CEILING = {ceiling}\n", encoding="utf-8")
    git("init", "-q")
    git("add", "-A")
    git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed", "--no-verify")
    #: now the WORKING TREE board, which is what `check()` counts
    (r / "hooks" / "pre-commit").write_text(
        f'#!/bin/sh\nGUARDS="{names(tree_guards, seed_in_tree)}"\n',
        encoding="utf-8")
    return r


class TestTheBoardSizeRatchetAdoptedFromThePanel:
    """★ BOTH FREE SEATS FOUND THIS INDEPENDENTLY ON 2026-12-08 and each
    delivered the same repair with a falsifier run against the real module.

    `check()` compared the board against `BOARD_CEILING` and the CEILING at
    HEAD. Neither bounds the BOARD at HEAD, so 383 -> 380 -> 383 was admitted
    while this module's docstring claimed headroom once given up cannot return.
    `low_water()` was read by NO deciding path -- confirmed by walking
    `check()`'s AST, which called only `board_files`, `ceiling_at_head`, `len`
    and `repo_root`. The z3 result was a property of the MODEL, not the code.

    That 2 independent readers both read the claim the same way is the argument
    for IMPLEMENTING it rather than withdrawing it, which `fable` offered as the
    alternative.

    ★ THE ALLOWANCE IS NARROW AND SELF-RETIRING, and these tests exist to pin
    that rather than to pin the allowance. It admits exactly 1 growth: the file
    that lands the mechanism's own guard, and only while that file is absent at
    HEAD, because a mechanism that forbids its own test cannot be adopted at
    all.
    """

    def test_a_refill_after_a_dip_is_refused(self, bb, tmp_path, monkeypatch):
        """The case both seats demonstrated: 380 at HEAD, 383 in the tree."""
        r = _repo_with_board(tmp_path, head_guards=380, tree_guards=383,
                             ceiling=383)
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert not ok, f"headroom given up at HEAD was recovered: {why}"
        assert "GREW from 380" in why, why
        assert "low-water" in why, why

    def test_one_in_one_out_below_the_constant_is_allowed(self, bb, tmp_path,
                                                          monkeypatch):
        """The ratchet must not forbid a swap at a LOWER level."""
        r = _repo_with_board(tmp_path, head_guards=380, tree_guards=380,
                             ceiling=383)
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert ok, f"a one-in-one-out at 380 was refused: {why}"

    def test_a_fall_is_always_allowed(self, bb, tmp_path, monkeypatch):
        r = _repo_with_board(tmp_path, head_guards=383, tree_guards=380,
                             ceiling=383)
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert ok, f"a FALL was refused: {why}"

    def test_the_seed_allowance_admits_the_mechanisms_own_guard(
            self, bb, tmp_path, monkeypatch):
        r = _repo_with_board(tmp_path, head_guards=382, tree_guards=383,
                             ceiling=383, seed_in_tree=True,
                             seed_at_head=False)
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert ok, f"the landing that introduces the ceiling's guard was refused: {why}"

    def test_the_seed_allowance_admits_NOTHING_ELSE(self, bb, tmp_path,
                                                    monkeypatch):
        """★ THE TEST THAT MAKES THE ALLOWANCE SAFE. Same +1 growth, but the
        new file is NOT the mechanism's guard."""
        r = _repo_with_board(tmp_path, head_guards=382, tree_guards=383,
                             ceiling=383, seed_in_tree=False,
                             seed_at_head=False)
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert not ok, (
            "a +1 growth of an ORDINARY guard was admitted by the seed "
            f"allowance, which makes it a standing hole: {why}")
        assert "GREW from 382" in why, why

    def test_the_seed_allowance_does_not_admit_a_growth_of_two(
            self, bb, tmp_path, monkeypatch):
        """★ THE FIRST VERSION OF THIS TEST WAS VACUOUS AND THE MUTATION
        HARNESS SAID SO. It used 384 files against a live BOARD_CEILING of 383,
        so `n > BOARD_CEILING` refused FIRST and the +1 bound never ran:
        mutating `n == head_n + 1` to `n >= head_n + 1` left it GREEN. Both
        sizes now sit UNDER the cap, so only the clause under test can decide.
        """
        #: ★ THE CEILING IS PINNED FOR THIS CASE RATHER THAN READ FROM THE
        #: LIVE MODULE. The first version asserted `382 <= bb.BOARD_CEILING`
        #: to keep both sizes under the cap, which coupled the case to a
        #: number that was always going to move -- and it moved on 2026-12-08
        #: when 10 files went to the quarantine lane and the ceiling fell to
        #: 373, turning 4 of these cases red for no reason connected to what
        #: they test. Pinning the scenario's own ceiling makes the case
        #: independent of the board's size for ever.
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        r = _repo_with_board(tmp_path, head_guards=380, tree_guards=382,
                             ceiling=383, seed_in_tree=True,
                             seed_at_head=False)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert not ok, f"a growth of 2 rode in on the 1-file allowance: {why}"
        assert "GREW from 380" in why, (
            f"it was refused, but not by the ratchet, so this proves nothing: "
            f"{why}")

    def test_the_seed_allowance_RETIRES_once_the_guard_is_at_head(
            self, bb, tmp_path, monkeypatch):
        """★ SELF-RETIRING: with the guard committed, the allowance is gone.

        ALSO VACUOUS IN ITS FIRST VERSION, same cause: 384 against a cap of
        383. Mutating the `seed_file_is_new_at_head` precondition to `True`
        left it GREEN, so the self-retiring property was asserted by nothing.
        Both sizes now sit under the cap.
        """
        monkeypatch.setattr(bb, "BOARD_CEILING", 383)
        r = _repo_with_board(tmp_path, head_guards=381, tree_guards=382,
                             ceiling=383, seed_in_tree=True,
                             seed_at_head=True)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        assert not bb.seed_file_is_new_at_head(r), (
            "the guard is on the board at HEAD, so the allowance must have "
            "retired itself")
        ok, why = bb.check(r)
        assert not ok, f"the retired allowance still admitted growth: {why}"
        assert "GREW from 381" in why, (
            f"refused by some other clause, so the retirement is untested: {why}")

    def test_board_at_head_reads_the_committed_board_not_the_tree(
            self, bb, tmp_path):
        r = _repo_with_board(tmp_path, head_guards=380, tree_guards=383,
                             ceiling=383)
        assert bb.board_at_head(r) == 380, (
            f"board_at_head returned {bb.board_at_head(r)}; it must read HEAD, "
            f"not the working tree, or the ratchet compares a value with itself")
        assert len(bb.board_files(r)) == 383

    def test_an_unreadable_head_is_None_rather_than_zero(self, bb, tmp_path):
        """0 would make every growth look like a fall. This covers the
        EXCEPTION path: git cannot run at all."""
        r = tmp_path / "nogit"
        (r / "hooks").mkdir(parents=True)
        (r / "hooks" / "pre-commit").write_text('GUARDS="a b"\n', encoding="utf-8")
        assert bb.board_at_head(r) is None

    def test_an_EMPTY_guards_block_at_head_is_None_rather_than_zero(
            self, bb, tmp_path, monkeypatch):
        """★ THE 3rd HOLE THE MUTATION HARNESS FOUND. The test above reaches
        None through the `except` branch, so `return n or None` was never
        exercised and mutating it to `return n` stayed GREEN. This drives the
        case where git ANSWERS and the committed GUARDS block parses to 0
        names, which is the only input that distinguishes the 2 forms.

        0 is not merely cosmetic: it makes the ratchet refuse every commit with
        a nonsense `GREW from 0`, so the fail-closed value must be None.
        """
        import subprocess as _sp
        r = tmp_path / "emptyguards"
        (r / "hooks").mkdir(parents=True)
        (r / "bench").mkdir(parents=True)
        (r / "hooks" / "pre-commit").write_text('#!/bin/sh\nGUARDS=""\n',
                                                encoding="utf-8")
        (r / "bench" / "board_budget.py").write_text(
            f"BOARD_CEILING = {bb.BOARD_CEILING}\n", encoding="utf-8")
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
               "PATH": "/usr/bin:/bin:/usr/local/bin"}
        for a in (("init", "-q"), ("add", "-A"),
                  ("-c", "commit.gpgsign=false", "commit", "-q", "-m", "s",
                   "--no-verify")):
            _sp.run(["git", *a], cwd=str(r), check=True, capture_output=True,
                    env=env)
        assert bb.board_at_head(r) is None, (
            f"an EMPTY committed GUARDS block returned "
            f"{bb.board_at_head(r)!r}; 0 would make the ratchet refuse every "
            f"commit with a nonsense 'GREW from 0'")
        #: and the consequence, driven rather than asserted about
        names = " ".join(f"bench/tests/test_g{i}.py" for i in range(10))
        (r / "hooks" / "pre-commit").write_text(
            f'#!/bin/sh\nGUARDS="{names}"\n', encoding="utf-8")
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert "GREW from 0" not in why, (
            f"the ratchet fired against an unparseable HEAD board: {why}")

    def test_the_ratchet_runs_BEFORE_the_first_landing_branch(self, bb):
        """★ THE PLACEMENT DEFECT, FOUND BY RUNNING check() RATHER THAN READING.

        Placed after the `state` dispatch, the ratchet was unreachable on the
        very commit that lands this module, because `ceiling_at_head` reports
        "absent" and the first-landing branch returns first.
        """
        import ast
        src = (REPO / "bench" / "board_budget.py").read_text(encoding="utf-8")
        fn = next(n for n in ast.parse(src).body
                  if isinstance(n, ast.FunctionDef) and n.name == "check")
        ratchet = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call)
                   and getattr(n.func, "id", None) == "board_at_head"]
        dispatch = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call)
                    and getattr(n.func, "id", None) == "ceiling_at_head"]
        assert len(ratchet) == 1, f"board_at_head called {len(ratchet)} times"
        assert dispatch, "ceiling_at_head is no longer called"
        assert ratchet[0] < min(dispatch), (
            f"the board-size ratchet at line {ratchet[0]} runs after the "
            f"ceiling dispatch at {min(dispatch)}, so the first-landing branch "
            f"returns before it")

    def test_the_ceiling_number_is_not_attributed_to_him(self, bb):
        """★ HE AUTHORISED THE PRINCIPLE AND DID NOT NAME A NUMBER.

        `CEILING_RULED_BY` read "founder, 2026-12-08", which put his name on a
        figure I measured. That is the recorded shape `rejected advice acquires
        authority`, and he has struck it twice before.
        """
        assert hasattr(bb, "CEILING_PRINCIPLE_RULED_BY")
        assert hasattr(bb, "CEILING_NUMBER_MEASURED_BY")
        assert "founder" in bb.CEILING_PRINCIPLE_RULED_BY
        assert "founder" not in bb.CEILING_NUMBER_MEASURED_BY, (
            "the NUMBER is attributed to him again: "
            f"{bb.CEILING_NUMBER_MEASURED_BY!r}")
        assert "CC1" in bb.CEILING_NUMBER_MEASURED_BY
        #: and the combined string must still name both, so no caller loses it
        assert bb.CEILING_PRINCIPLE_RULED_BY in bb.CEILING_RULED_BY
        assert bb.CEILING_NUMBER_MEASURED_BY in bb.CEILING_RULED_BY


# ===========================================================================
# THE DEVELOPMENT STANDARD IS THE HARD GATE ALL WORK PASSES -- 2026-12-08
# ===========================================================================
#: ★ HIS INSTRUCTION, 2026-12-08, verbatim: *"ensure that you fully mechanise
#: this and that it doesn't conflict with your previous Grok inspired best
#: practice advisory machinery. This should be considered (and constructed as) a
#: hard gate that all future work must go through, to prevent you from drifting
#: again."*
#:
#: ★ WHY THE TESTS LIVE HERE AND NOT IN A NEW FILE. A new guard costs 16.9 s on
#: every later suite run for ever, and the board sits AT its ceiling, so adding
#: one would force a removal under the ratchet this very file guards. This file
#: is already on the board and already asserts the tier gate, which is the
#: standard's P1 enforcement point -- so the subject is the same and the cost is
#: 0. `simplicity-default`: the single change is preferred where it performs as
#: well as the composed one.
#:
#: ★ AND IT DOES NOT TOUCH `hooks/material_impact_gate.py` AT ALL. The standard
#: NAMES that gate in `EXTERNAL_ENFORCEMENT` for advisory rules R2, R4 and R5
#: rather than re-implementing them. 0 edits to the Grok-inspired machinery, so
#: there is nothing for the 2 to disagree about: that gate decides whether an
#: ACTION may proceed, the standard decides whether the STANDARD is still
#: mechanised, and they read disjoint populations.
_DS = REPO / "bench" / "development_standard.py"


def _load_standard():
    spec = importlib.util.spec_from_file_location("_ds_guard", _DS)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestTheDevelopmentStandardIsMechanised:
    """EXECUTES the standard's own contract check. Not a name search."""

    def test_the_module_exists_and_loads(self):
        assert _DS.exists(), f"{_DS} is missing: the standard has no home"
        ds = _load_standard()
        assert len(ds.PRINCIPLES) >= 5, (
            f"the standard declares {len(ds.PRINCIPLES)} principle(s); the 5 "
            "measured industry practices are the floor, not the target")

    def test_check_reports_no_violation_of_its_own_contract(self):
        """The operative test. Every claimed enforcement point must EXIST and be
        REACHED, and every principle not enforced must say why.

        This is what makes the standard a gate rather than a 6th restatement: a
        principle cannot decay into prose, because the commit is refused the
        moment its named mechanism stops existing or stops being called.
        """
        ds = _load_standard()
        findings = ds.check()
        assert findings == [], (
            "the development standard's own contract is violated:\n  "
            + "\n  ".join(findings))

    def test_every_advisory_rule_is_claimed_by_something(self):
        """The join with the Grok-inspired machinery. A rule of the advisory
        that no principle claims and no external gate enforces is a rule nothing
        answers -- which is the state measured on 2026-12-08, when 0 tracked
        files cited this advisory at all.
        """
        ds = _load_standard()
        cov = ds.advisory_rule_coverage()
        #: ★ all_rules() AND NOT ADVISORY_RULES, corrected 2026-12-08 when a
        #: 2nd advisory was adopted. This line read `set(ds.ADVISORY_RULES)` and
        #: so pinned the single-advisory structure: the moment a 2nd advisory's
        #: rules entered the coverage map the assertion failed, though nothing
        #: was wrong. `do not re-derive a population a helper defines`.
        assert set(cov) == set(ds.all_rules()), (
            f"coverage map keys {sorted(cov)} do not match the rule ids "
            f"{sorted(ds.all_rules())}")
        nowhere = [r for r, where in cov.items() if not where]
        assert nowhere == [], (
            f"advisory rule(s) {nowhere} are enforced NOWHERE")

    def test_the_advisory_stem_is_citable_by_the_adoption_checker(self):
        """`scripts/which_advisories_are_unadopted_2026-11-26.py` requires the
        FILENAME STEM in a tracked file. The hook names the advisory by its
        TITLE, "Test-Suite Inversion", which that checker cannot see -- measured
        2026-12-08. The stem lives in the standard so the citation is real.
        """
        ds = _load_standard()
        r = subprocess.run(["git", "grep", "-l", "-F", ds.ADVISORY_STEM],
                           cwd=REPO, capture_output=True, text=True)
        hits = [h for h in r.stdout.splitlines()
                if not h.startswith("bench/logs/")]
        assert hits, (
            f"no tracked file cites {ds.ADVISORY_STEM}, so the adoption checker "
            "will keep reporting it unadopted")

    def test_an_unenforced_principle_must_give_its_reason(self):
        """DRIVEN, not asserted. Blanking the gap reason must be caught, or the
        standard could mark everything UNENFORCED and say nothing.
        """
        import dataclasses
        ds = _load_standard()
        #: ★ SYNTHESISED, NOT FOUND IN THE LIVE DATA -- 2026-12-09. This read
        #: `next(p for p in ds.PRINCIPLES if p.status == ds.UNENFORCED)`, so it
        #: raised StopIteration the moment the standard had nothing left
        #: UNENFORCED: the test would have BROKEN ON SUCCESS, which is the
        #: shape of a guard that pins the defect as current behaviour. A
        #: negative case must be constructed, never borrowed from the
        #: population under test.
        victim = dataclasses.replace(ds.PRINCIPLES[0], pid="PZ",
                                     status=ds.UNENFORCED, enforced_at=(),
                                     verified_by=(), gap="")
        ds.PRINCIPLES = tuple(list(ds.PRINCIPLES) + [victim])
        assert any("needs a gap reason" in f for f in ds.check()), (
            "an UNENFORCED principle with no reason was accepted")

    def test_a_point_nothing_reaches_is_refused(self):
        """DRIVEN. The clause that stops the standard naming a mechanism which
        exists and is called by nobody -- the `additive-standard` symmetric
        failure, which is 11 of this project's confirmed defects.
        """
        import dataclasses
        ds = _load_standard()
        lst = list(ds.PRINCIPLES)
        lst[0] = dataclasses.replace(
            lst[0], enforced_at=("bench/development_standard.py::_literal_present",))
        ds.PRINCIPLES = tuple(lst)
        assert any("NO other tracked file calls it" in f for f in ds.check()), (
            "an enforcement point nothing calls was accepted as enforcement")

    def test_a_name_collision_is_not_a_caller(self):
        """REGRESSION, and it is the defect this standard's own mutation harness
        found in it on 2026-12-08. `_has_caller` matched the bare NAME, so
        `status_counts` read as REACHED because `bench/reprocess_exp33.py`
        independently defines a function of that name. The names actually
        declared are `check` and `main`, among the commonest in the tree, so the
        clause was VACUOUS for every real point while appearing to pass.
        """
        import dataclasses
        ds = _load_standard()
        lst = list(ds.PRINCIPLES)
        lst[0] = dataclasses.replace(
            lst[0], enforced_at=("bench/development_standard.py::status_counts",))
        ds.PRINCIPLES = tuple(lst)
        assert any("NO other tracked file calls it" in f for f in ds.check()), (
            "a same-named function in an unrelated module counted as a caller")

    def test_a_mentioned_path_is_not_an_invoked_path(self):
        """REGRESSION, mutation M11. `_path_is_invoked` accepted the bare
        presence of the path, and the standard's own mutation harness names this
        module's path in its DOCSTRING -- so a docstring counted as an
        invocation. Both directions are asserted, because a predicate that
        answers False to everything would pass the negative half alone.
        """
        ds = _load_standard()
        reached, _ = ds._path_is_invoked(
            "scripts/which_guards_does_this_commit_risk_2026-11-22.py")
        assert reached, (
            "the ladder script IS invoked from the hook's command line; the "
            "entry-point predicate has become too strict to see it")
        mentioned, where = ds._path_is_invoked("bench/development_standard.py")
        assert not mentioned, (
            "a path only MENTIONED counted as invoked, via "
            f"{where!r} -- the M11 defect is back")


# ===========================================================================
# THE QUARANTINE LANE -- P4, AND THE FIRST ROUTE OFF THIS BOARD -- 2026-12-08
# ===========================================================================
#: ★ HIS INSTRUCTION: item 3 of the agreed list, "3 I already agree to" --
#: de-board the most expensive files into a declared lane.
#:
#: ★ WHY IT CANNOT BE A DELETION, CHECKED RATHER THAN PROMISED. The full
#: collection is a GLOB: `scripts/chunked_suite_2026-11-30.py` builds it from
#: `(REPO / "bench" / "tests").glob("test_*.py")`, so a file off the board still
#: runs there. `quarantine_findings()` refuses a lane entry that is absent, that
#: is still declared on the board, or that the glob would not collect -- the 3
#: distinct ways "quarantine, never delete" can be a lie.
class TestTheQuarantineLaneIsHonest:

    def test_the_lane_exists_and_is_not_empty(self, bb):
        assert hasattr(bb, "QUARANTINE"), (
            "the quarantine lane is gone; the board has no route DOWN again")
        assert len(bb.QUARANTINE) >= 1, bb.QUARANTINE

    def test_the_lane_passes_its_own_three_properties(self, bb):
        """THE OPERATIVE TEST. Executes the predicate, does not read the data."""
        findings = bb.quarantine_findings(REPO)
        assert findings == [], (
            "the quarantine lane is dishonest:\n  " + "\n  ".join(findings))

    def test_no_quarantined_file_is_still_on_the_board(self, bb):
        """2nd route, independent of the predicate above: set intersection
        against the hook's own parsed list."""
        declared = set(bb.board_files(REPO))
        both = sorted(set(bb.QUARANTINE) & declared)
        assert both == [], (
            f"{len(both)} file(s) are in the lane AND on the board, so the gate "
            f"still pays for them: {both}")

    def test_every_quarantined_file_still_runs_in_the_full_collection(self, bb):
        """NOTHING IS DELETED. Asserted against the glob the suite runner uses,
        not against a list, because the runner derives its population that way.
        """
        collected = {f"bench/tests/{p.name}"
                     for p in (REPO / "bench" / "tests").glob("test_*.py")}
        lost = sorted(set(bb.QUARANTINE) - collected)
        assert lost == [], (
            f"{len(lost)} quarantined file(s) are collected by nothing and so "
            f"run NOWHERE -- that is deletion by another route: {lost}")

    def test_the_ceiling_fell_with_the_board(self, bb):
        """★ THE HALF THAT IS EASY TO FORGET AND MAKES THE RATCHET A LIE.
        `low_water()` is `min(board, ceiling)`. A board of 373 under a ceiling of
        383 leaves 10 recoverable slots, so the docstring's claim that headroom
        once given up cannot return would be false. The ceiling must not exceed
        the board once files have been moved off it.
        """
        n = len(bb.board_files(REPO))
        assert bb.BOARD_CEILING <= n, (
            f"the board is {n} and the ceiling is {bb.BOARD_CEILING}: "
            f"{bb.BOARD_CEILING - n} slot(s) of headroom survived the "
            f"de-boarding, so the growth it bought back is recoverable")

    # ---- 7a: the quarantine control, 2026-12-10 -------------------------
    #: Both free seats put this FIRST, before any further quarantine. Measured
    #: the same day: 0 references to the lane in any start-side check, so a
    #: quarantined guard's fault could reach a milestone result undetected.
    def test_the_control_refuses_while_the_collection_record_is_not_green(self, bb):
        ok, why = bb.launch_precondition()
        if "is RED" in why or "MISSING" in why or "UNREADABLE" in why:
            assert not ok, (
                "the full-collection record is not green yet the control "
                f"permitted a milestone start: {why}")
            assert "record is" in why, why

    def test_the_control_refuses_a_lane_the_record_never_covered(self, bb, monkeypatch):
        """The 3rd conjunct: a green record that EXCLUDED the lane proves nothing."""
        monkeypatch.setattr(bb, "lane_check", lambda: (True, "stubbed honest"))
        #: the record conjunct is evaluated FIRST and is RED today, so it must
        #: be stubbed GREEN or this test passes whether the population conjunct
        #: exists or not -- which is exactly what the first reversion showed.
        ok, why = bb.launch_precondition(
            record_population=["bench/tests/PLACEHOLDER_NOT_IN_THE_LANE"],
            state_reader=lambda: ("GREEN", "stubbed for this conjunct only"))
        assert not ok, f"a population omitting the whole lane was accepted: {why}"
        assert "NOT in the recorded population" in why, why

    def test_the_population_conjunct_is_satisfiable(self, bb, monkeypatch):
        """It must be able to PASS, or it is an alarm that always fires."""
        monkeypatch.setattr(bb, "lane_check", lambda: (True, "stubbed honest"))
        ok, why = bb.launch_precondition(
            record_population=list(bb.QUARANTINE),
            state_reader=lambda: ("GREEN", "stubbed for this conjunct only"))
        #: ★ AMENDED 2026-12-10 AFTER THE PANEL ADDED CONJUNCT 4. This used to
        #: assert `ok`. With the staleness conjunct in force a green record 15
        #: commits behind HEAD correctly refuses, so asserting `ok` here would
        #: pin the ABSENCE of conjunct 4 as correct behaviour -- `a guard can
        #: pin the defect as current behaviour`. It now asserts the POPULATION
        #: conjunct specifically did not fire.
        assert "NOT in the recorded population" not in why, why
        assert "covers" not in why or "not the full" not in why, why

    # ---- the panel's repair of 7a, 2026-12-10 ---------------------------
    #: ★ BOTH FREE SEATS SHOWED CONJUNCT 3 WAS DEAD ON THE PRODUCTION PATH and
    #: these 3 tests exist because MY OWN 2 did not catch it: both passed
    #: `record_population=` explicitly, so the NO-ARGUMENT path `verify()`
    #: actually uses was never exercised. `the passing input cannot test a
    #: defence`, inside a falsifier.
    A_BOARD_RUN = "python3 scripts/chunked_suite_2026-11-30.py  # 2 chunk(s), NOT the full suite"

    @staticmethod
    def _just_passed(tmp_path, command=""):
        """A project of its own whose last run has just passed and been recorded, as the
        full suite or as what `command` says.

        ★ 2026-12-24: the 3 tests that use this asked about THIS project's record, and
        passed only because that record was old. The 1st green full suite would have
        turned them red, and every board after it, over a correct file.
        """
        r, _git, _run, load, _ = _tiny_project(tmp_path)
        bb = load()
        bb.lane_check = lambda: (True, "stubbed honest")
        sr = TestTheTwoRoutesToAStart._tiny_record_module(r)
        sr._board_budget = lambda: bb
        log = tmp_path / "run.log"
        log.write_text((f"CDSFL_RUN_COMMAND: {command}\n" if command else "")
                       + "3 passed in 1.00s\nPYTEST_EXIT=0\n", encoding="utf-8")
        sr.record(log, None, None)
        return r, bb, sr

    def test_the_NO_ARGUMENT_path_is_exercised_and_refuses(self, tmp_path):
        """The path a start uses: no argument at all, so the record itself is read.
        Before the repair this returned ok=True."""
        _r, bb, _sr = self._just_passed(tmp_path, self.A_BOARD_RUN)
        ok, why = bb.launch_precondition()
        assert not ok and "not the full" in why, (
            "with a GREEN record and no population argument the control "
            f"permitted a milestone start: {why}. That is the vacuous state "
            "both free seats found on 2026-12-10")

    def test_a_board_scoped_record_is_refused(self, bb, monkeypatch):
        """A board sweep excludes the lane BY CONSTRUCTION."""
        monkeypatch.setattr(bb, "_record_scope", lambda m: "board")
        ok, why = bb.launch_precondition(
            state_reader=lambda: ("GREEN", "stubbed green"))
        assert not ok and "not the full" in why, why

    def test_a_stale_green_record_is_refused(self, tmp_path):
        """Conjunct 4, both ways. validity_state returns GREEN whatever stale() says."""
        r, bb, _sr = self._just_passed(tmp_path)
        ok, why = bb.launch_precondition()
        assert ok, f"a full suite that passed on these very files was refused: {why}"
        (r / "scripts" / "repaired.py").write_text("fixed = 1", encoding="utf-8")
        ok, why = bb.launch_precondition()
        assert not ok and "STALE" in why, why

    def test_the_scope_reader_FAILS_CLOSED_on_an_ABSENT_record(self, bb):
        """The early branch: no record file at all."""
        class _Absent:
            RECORD = pathlib.Path("/nonexistent/record.json")
        assert bb._record_scope(_Absent) == "unknown"

    def test_the_scope_reader_FAILS_CLOSED_on_a_RAISING_record(self, bb):
        """★ THE EXCEPT BRANCH, AND A REVERSION PROVED IT WAS UNREACHED.

        The test above returns on the `is_file()` early branch, so flipping the
        `except` to return 'suite' -- failing OPEN -- left it GREEN. A fixture
        that merely omits the file cannot reach the handler that catches a
        CORRUPT one. Same shape as the 2 earlier holes tonight: the passing
        input cannot test the defence.
        """
        class _Raises:
            class RECORD:
                @staticmethod
                def is_file():
                    raise OSError("simulated unreadable record")
        assert bb._record_scope(_Raises) == "unknown", (
            "an unreadable record read as the full collection: the scope "
            "reader fails OPEN")

    # ---- 7b and 7d, 2026-12-11 ------------------------------------------
    #: 7b: the lane's REACH is measured, not judged. The producer carries its
    #: own sensitivity control, measured at 3 of 5, so an empty intersection is
    #: weak evidence rather than proof.
    # ---- F15, 2026-12-11: every new producer is REACHED ------------------
    #: ★ F15 IS NOT VACUOUS AND THIS IS ITS ONE REAL ITEM. Measured 2026-12-11:
    #: of the 3 producers this batch added, `does_footprint_tighten_the_gate`
    #: was executed by **0** tests -- an addition no test reaches, which
    #: `additive-standard`'s symmetric half forbids. (This note said the other 2
    #: were each executed by 1. `which_peak_field_sees_the_children` was not, and
    #: both reviewers of 2026-12-23 found it; it is the test below.)
    #:
    #: IT IS REACHED BY `--help` AND BY ITS PURE HELPERS, NOT BY RUNNING IT.
    #: The measurement runs 8 real guard files twice and costs about 170 s; a
    #: test that paid that would add it to every later run for ever. The
    #: precedent is this project's own
    #: `test_the_second_route_harness_is_reached_by_help`, whose docstring gives
    #: the same reason. So the SHAPE is checked here and the MEASUREMENT stays a
    #: deliberate manual run.
    def test_1_of_the_2_memory_fields_cannot_see_children(self):
        """Why `peak_mib` is the larger of the 2. Held at 64 MiB here, about 4 s."""
        r = subprocess.run(
            [sys.executable, "scripts/which_peak_field_sees_the_children_2026-12-10.py", "64"],
            cwd=str(REPO), capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stdout[-900:] + r.stderr[-300:]
        assert "is BLIND to children : True" in r.stdout
        assert "SEES children    : True" in r.stdout

    def test_the_footprint_producer_is_reached_without_paying_for_it(self):
        prod = REPO / "scripts" / "does_footprint_tighten_the_gate_2026-12-10.py"
        assert prod.is_file(), prod
        r = subprocess.run([sys.executable, str(prod), "--help"],
                           cwd=str(REPO), capture_output=True, text=True,
                           timeout=120)
        assert r.returncode == 0, (r.returncode, r.stderr[-300:])
        assert "--files" in r.stdout, r.stdout[-300:]

        #: and its pure helpers are DRIVEN, so the reach is behavioural rather
        #: than a bare `--help` smoke check
        spec = importlib.util.spec_from_file_location("_fp_prod", prod)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        lo, hi = m.wilson(2, 8)
        assert 0.0 <= lo < 0.25 < hi <= 1.0, (lo, hi)
        assert m.wilson(0, 0) == (0.0, 1.0), "n=0 must not divide by zero"
        board = m.board_files()
        assert len(board) > 300, len(board)
        assert m.HEAVIEST in board, "the forced-in heaviest file left the board"
        picked = m.sample(8)
        assert len(picked) == 8 and picked[0] == m.HEAVIEST, picked[:2]
        assert len(set(picked)) == 8, "the systematic sample repeated a file"

    def test_the_reach_producer_runs_and_is_not_vacuous(self):
        r = subprocess.run([sys.executable, str(REPO / "scripts"
                            / "does_the_lane_reach_the_run_path_2026-12-11.py")],
                           cwd=str(REPO), capture_output=True, text=True,
                           timeout=600)
        assert r.returncode == 0, (r.returncode, r.stdout[-600:], r.stderr[-400:])
        assert "THE DETECTOR'S OWN SENSITIVITY" in r.stdout, r.stdout[-500:]
        assert "LANE ENTRIES THAT REACH" in r.stdout, r.stdout[-500:]
        #: a detector that detected nothing on its own control must FAIL, and
        #: the script returns 1 in that case -- so returncode 0 already proves
        #: the sensitivity is non-zero. This asserts the warning is absent.
        assert "VERDICT IS VACUOUS" not in r.stdout.upper(), r.stdout[-500:]

    #: 7d: the lane route, and the real start predicate.
    def test_the_lane_record_FAILS_CLOSED_on_every_route(self, bb, tmp_path):
        import json
        absent = tmp_path / "nope.json"
        assert not bb.lane_record_state(path=absent)[0]
        bad = tmp_path / "bad.json"; bad.write_text("{not json")
        assert not bb.lane_record_state(path=bad)[0]
        red = tmp_path / "red.json"
        red.write_text(json.dumps({"exit_code": 1, "commit": "deadbeef",
                                   "files": list(bb.QUARANTINE)}))
        assert not bb.lane_record_state(path=red, head="deadbeef")[0]
        stale = tmp_path / "stale.json"
        stale.write_text(json.dumps({"exit_code": 0, "commit": "0123456789ab",
                                     "tree_clean": True,
                                     "files": list(bb.QUARANTINE)}))
        ok, why = bb.lane_record_state(path=stale, head="ffffffffffff")
        assert not ok and "HEAD is" in why, why
        #: ★ tree_clean ADDED 2026-12-11 on the `cc2` seat's finding, and these
        #: fixtures needed it: without the stamp the reader refuses on the
        #: CLEANLINESS conjunct and never reaches the staleness or population
        #: ones, so the assertions below would have passed for the wrong reason.
        dirty = tmp_path / "dirty2.json"
        dirty.write_text(json.dumps({"exit_code": 0, "commit": "0123456789ab",
                                     "tree_clean": False,
                                     "files": list(bb.QUARANTINE)}))
        ok, why = bb.lane_record_state(path=dirty, head="0123456789ab")
        assert not ok and "clean tree" in why, why
        thin = tmp_path / "thin.json"
        thin.write_text(json.dumps({"exit_code": 0, "commit": "0123456789ab",
                                    "tree_clean": True, "files": []}))
        ok, why = bb.lane_record_state(path=thin, head="0123456789ab")
        assert not ok and "misses" in why, why

    # ---- cc2's 3 findings on 7d, adopted 2026-12-11 ---------------------
    #: ★ THE SEAT FOUND THE CHEAP ROUTE DEAD AND MY OWN TEST COULD NOT HAVE.
    #: `lane_record_state` read `cwd=str(REPO)` and the module defines no
    #: `REPO`, so the head-reading branch raised NameError, the bare `except`
    #: swallowed it, and the answer was always "HEAD could not be read" -- so
    #: the 12.4367x (14.9240x is the UPPER BOUND: it sums only the 10 of 12 lane files that carry a recorded cost) cheaper route NEVER fired. The sibling test below passes
    #: `head=` explicitly, so it never reached that branch: the 4th
    #: `the passing input cannot test a defence` of this batch.
    def test_the_head_READING_branch_is_exercised_and_works(self, bb, tmp_path):
        """head=None must read git HEAD, not raise and be swallowed."""
        import json
        import subprocess
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(REPO),
                              capture_output=True, text=True).stdout.strip()
        assert head, "git HEAD unreadable in this tree; cannot test the branch"
        f = tmp_path / "lane.json"
        f.write_text(json.dumps({"exit_code": 0, "commit": head,
                                 "tree_clean": True,
                                 "files": list(bb.QUARANTINE)}))
        ok, why = bb.lane_record_state(path=f)        # head=None on purpose
        assert ok, (
            f"the head-reading branch did not succeed: {why}. If this says "
            f"NameError the cheap route is dead again")
        assert "NameError" not in why, why

    def test_a_lane_record_from_a_DIRTY_tree_is_refused(self, bb, tmp_path):
        """A HEAD sha does not name the content when the tree has moved."""
        import json
        import subprocess
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(REPO),
                              capture_output=True, text=True).stdout.strip()
        f = tmp_path / "dirty.json"
        f.write_text(json.dumps({"exit_code": 0, "commit": head,
                                 "tree_clean": False,
                                 "files": list(bb.QUARANTINE)}))
        ok, why = bb.lane_record_state(path=f)
        assert not ok and "clean tree" in why, why

    def test_a_GREEN_RECORD_IS_REQUIRED_BEFORE_THE_LANE_ROUTE(self, bb, monkeypatch):
        """★ `fable`'s ordering finding, 2026-12-11, pinned.

        The lane route used to run FIRST, so on the `verify()` path an honest
        lane at HEAD could satisfy the control while the full-collection record
        was RED -- and a RED record means the harness itself is unverified,
        which no amount of lane evidence answers.
        """
        monkeypatch.setattr(bb, "lane_record_state",
                            lambda *a, **k: (True, "stubbed lane pass at HEAD"))
        ok, why = bb.launch_precondition(state_reader=lambda: ("RED", "18 failed"))
        assert not ok, (
            f"a green lane satisfied the control while the full-collection "
            f"record was RED: {why}")
        assert "record is RED" in why, why
        #: and with the record GREEN the cheap route must still fire
        ok2, why2 = bb.launch_precondition(state_reader=lambda: ("GREEN", "stub"))
        assert ok2 and "lane" in why2.lower(), why2

    def test_a_WRITER_exists_for_the_lane_record(self, bb):
        """★ REWRITTEN 2026-12-11. THE PREVIOUS VERSION OF THIS TEST WAS THE
        DEFECT BOTH FREE SEATS NAMED, and it failed in 2 separate ways at once.

        It asserted on `inspect.getsource` -- so it proved only that the writer
        DESCRIBES itself consistently, which is `execute-do-not-grep` broken by
        a guard written while citing that rule. And its last assertion,
        `whole.count("record_lane(") <= 1`, PINNED "the writer has no caller"
        AS CORRECT BEHAVIOUR: adding the operator entry point both seats asked
        for turned this test red. That is `a guard can pin the defect as
        current behaviour`, and the red was the guard defending the bug.

        The replacement checks the same 2 properties BY BEHAVIOUR: the writer
        is callable and its output satisfies the reader, and no GATE path runs
        it.
        """
        assert callable(getattr(bb, "record_lane", None)), (
            "nothing writes resources/lane_record.json, so the cheap route is "
            "satisfiable only by a hand-written file -- an addition nothing "
            "reaches")
        #: THE GATE PATH IS CHECKED BY WHAT IT DOES, NOT BY A SUBSTRING COUNT.
        #: `main([])` is what `hooks/pre-commit` calls; if it ran the lane it
        #: would pay the cost the lane exists to avoid. A sentinel replaces the
        #: writer so the assertion cannot pass merely because the lane is fast.
        called = []
        orig = bb.record_lane
        try:
            bb.record_lane = lambda *a, **k: called.append(1) or {
                "exit_code": 0, "files": [], "tree_clean": True, "seconds": 0.0}
            bb.main([])
        finally:
            bb.record_lane = orig
        assert called == [], (
            "the GATE path main([]) ran the quarantine lane; a gate must not "
            "run the lane to satisfy itself")

    def test_record_lane_is_EXECUTED_and_its_record_satisfies_the_READER(
            self, bb, tmp_path):
        """The round trip, in a real git repository. Both seats asked for this.

        A writer and a reader that were never run against each other are 2
        descriptions of a format, and 2 descriptions drift. This is the 5th
        defect in this project found by executing 2 forms against each other.
        """
        import json
        import subprocess
        repo = tmp_path / "r"
        (repo / "tests").mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        (repo / "tests" / "test_one.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        subprocess.run(["git", "-c", "user.email=a@b", "-c", "user.name=t",
                        "commit", "-qm", "x"], cwd=repo, check=True)
        out = tmp_path / "lane.json"
        orig = bb.BOARD_BUDGET_REPO
        try:
            bb.BOARD_BUDGET_REPO = repo
            rec = bb.record_lane(files=["tests/test_one.py"], out=out)
            assert rec["exit_code"] == 0, rec
            assert rec["passed"] == 1, f"the passed count is wrong: {rec}"
            assert rec["tree_clean"] is True, rec
            #: THE READER MUST ACCEPT WHAT THE WRITER WROTE
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo,
                                  capture_output=True, text=True).stdout.strip()
            #: ★ REPAIRED 2026-12-13. This line read
            #:     `bb.lane_record_state(path=out, head=head) if False else (None, None)`
            #: so the reader was NEVER CALLED and `ok`/`why` were dead bindings,
            #: directly under a comment claiming the reader must accept what the
            #: writer wrote. Found by the `cc2` seat in the free round of
            #: 2026-12-12 (finding G1) and confirmed here before repair. The
            #: lane record feeds `launch_precondition`, which is B20's launch
            #: gate, so a format the reader rejects passed this guard.
            #:
            #: THE CAUSE WAS REAL AND THE REMEDY WAS WRONG. The reader's 7th
            #: condition requires the record to COVER the live lane, and this
            #: fixture's lane is 1 synthetic file. The old comment concluded
            #: that the round trip therefore could not be tested. It can: patch
            #: the lane to the fixture's OWN population and the conjunct is
            #: satisfiable by construction. Nothing is weakened -- the real
            #: lane's coverage has its own test above, and the NEGATIVE half
            #: below drives this conjunct through the round trip as well.
            _orig_q = bb.QUARANTINE
            try:
                bb.QUARANTINE = {"tests/test_one.py": "fixture lane"}
                ok, why = bb.lane_record_state(path=out, head=head)
                assert ok is True, (
                    f"the READER REFUSED what the WRITER wrote: {why}. The 2 "
                    f"forms have drifted, which is exactly what this test "
                    f"exists to catch.")
                assert "passed on these exact files" in why, why
                #: AND THE POPULATION CONJUNCT, through the same round trip: a
                #: lane the record does not cover must be REFUSED.
                bb.QUARANTINE = {"tests/test_one.py": "fixture lane",
                                 "tests/test_absent.py": "not in the record"}
                ok2, why2 = bb.lane_record_state(path=out, head=head)
                assert ok2 is False, (
                    "the reader ACCEPTED a record that misses a file currently "
                    f"in the lane: {why2}")
                assert "misses" in why2, why2
            finally:
                bb.QUARANTINE = _orig_q
            st = json.loads(out.read_text(encoding="utf-8"))
            for key in ("commit", "tree_clean", "exit_code", "passed", "files"):
                assert key in st, f"the writer omitted {key!r}, so the reader cannot read it"
            #: AND A DIRTY TREE MUST BE STAMPED DIRTY
            (repo / "tests" / "test_two.py").write_text("x = 1\n", encoding="utf-8")
            rec2 = bb.record_lane(files=["tests/test_one.py"], out=out)
            assert rec2["tree_clean"] is False, (
                f"an uncommitted file did not make the record dirty: {rec2}")
        finally:
            bb.BOARD_BUDGET_REPO = orig

    def test_record_lane_FAILS_CLOSED_when_git_cannot_answer(self, bb, tmp_path):
        """cc2's CRITICAL finding: an empty git output read as a CLEAN tree.

        The opposite polarity from the panel brief validator's visibility
        check, deliberately: there an unknown answer blocks a dispatch and
        costs nothing, here an unknown answer RELEASES a milestone launch.
        """
        import pytest as _pt
        orig = bb.BOARD_BUDGET_REPO
        bare = tmp_path / "not_a_repo"
        bare.mkdir()
        try:
            bb.BOARD_BUDGET_REPO = bare
            with _pt.raises(RuntimeError, match="git could not be reached"):
                bb.record_lane(files=["anything.py"], out=tmp_path / "x.json")
        finally:
            bb.BOARD_BUDGET_REPO = orig

    def test_record_lane_REFUSES_an_empty_selection(self, bb, tmp_path):
        """pytest with no paths collects the DEFAULT population: 4.77 h."""
        import pytest as _pt
        with _pt.raises(ValueError, match="EMPTY file selection"):
            bb.record_lane(files=[], out=tmp_path / "x.json")

    def test_an_ALL_SKIPPED_lane_is_not_a_pass(self, bb, tmp_path):
        """fable's finding: pytest EXITS 0 when every test skips.

        3 cases, because the middle one is the control and the third is the
        back-compatibility case an older record depends on.
        """
        import json
        base = {"exit_code": 0, "commit": "0" * 12, "tree_clean": True,
                "files": list(bb.QUARANTINE)}
        for label, extra, want in (("all skipped", {"passed": 0}, False),
                                   ("57 passed", {"passed": 57}, True),
                                   ("old record, no count", {}, True)):
            f = tmp_path / f"{label.replace(' ', '_')}.json"
            f.write_text(json.dumps({**base, **extra}), encoding="utf-8")
            ok, why = bb.lane_record_state(path=f, head="0" * 12)
            assert ok is want, f"{label}: got {ok} ({why})"

    def test_the_lane_route_does_NOT_release_over_a_BOARD_scope_record(self, bb):
        """★ fable's CRITICAL finding, and it broke his own 2026-12-09 ruling.

        With a GREEN record of scope "board" and an honest lane,
        `launch_precondition` returned True -- so 633 of 1016 test files were
        in no record and the launch was released. `board-is-not-the-suite`
        clause 1 forbids any sentence that makes a board result satisfy a
        requirement written for the suite, and the alias arrived as CONTROL
        FLOW rather than as a constant, which is why searching for a named
        constant would never have found it.

        THE POSITIVE CONTROL IS THE SECOND HALF OF THIS TEST. Without it the
        fix could be a blanket refusal that passes this test while breaking
        every valid launch.
        """
        o1, o2 = bb.lane_record_state, bb._record_scope
        try:
            bb.lane_record_state = lambda *a, **k: (True, "stubbed lane pass")
            bb._record_scope = lambda m: "board"
            ok, why = bb.launch_precondition(state_reader=lambda: ("GREEN", "stub"))
            assert ok is False, f"a BOARD-scope record released a launch: {why}"
            assert "board" in why.lower(), why
            bb._record_scope = lambda m: "suite"
            ok2, why2 = bb.launch_precondition(state_reader=lambda: ("GREEN", "stub"))
            assert ok2 is True, (
                f"the fix refuses a VALID suite-scope record, so it is a "
                f"blanket refusal rather than a scope check: {why2}")
        finally:
            bb.lane_record_state, bb._record_scope = o1, o2

    def test_a_green_lane_record_at_head_SATISFIES_the_control(self, bb, tmp_path):
        """The cheap route must actually WORK, or it is an unreachable escape."""
        import json
        good = tmp_path / "good.json"
        good.write_text(json.dumps({"exit_code": 0, "commit": "0123456789ab",
                                    "tree_clean": True,
                                    "files": list(bb.QUARANTINE)}))
        ok, why = bb.lane_record_state(path=good, head="0123456789ab")
        assert ok, why
        assert "passed at HEAD" in why, why

    def test_the_lane_route_is_WIRED_into_the_precondition(self, bb, monkeypatch):
        """The cheap route must be REACHED, not merely defined.

        Today's full-collection record is RED, so if the lane route were not
        wired this call would refuse. It passing on a stubbed lane record is the
        proof the route is consulted -- `a guarded mechanism can reach no
        caller` otherwise.
        """
        monkeypatch.setattr(bb, "lane_record_state",
                            lambda *a, **k: (True, "stubbed lane pass at HEAD"))
        #: ★ A GREEN RECORD IS SUPPLIED, 2026-12-11. The lane route no longer
        #: runs before the GREEN conjunct -- `fable`'s ordering finding -- so
        #: this test used to pass only because the route short-circuited a RED
        #: record, which is the very hole that was closed.
        ok, why = bb.launch_precondition(state_reader=lambda: ("GREEN", "stub"))
        assert ok, (
            f"a green lane record did not satisfy the control, so the cheaper "
            f"route is not wired: {why}")
        #: The words of the lane's own answer, not only "lane": a fresh green suite
        #: record is accepted without this route, and its reason names the lane too.
        assert "stubbed lane pass at HEAD" in why, why

    def test_the_start_predicate_REFUSES_a_green_record_with_an_uncovered_lane(
            self, tmp_path):
        """★ 7d's whole point. Before this, GREEN returned None unconditionally. A board's
        record leaves the lane out; the full suite's holds it and lets the start through."""
        *_, sr = self._just_passed(tmp_path / "board", self.A_BOARD_RUN)
        refusal = sr.validity_refusal()
        assert refusal is not None, (
            "a GREEN record with no lane coverage permitted a start: that is "
            "the hole the free panel named and 7d exists to close")
        assert "QUARANTINE LANE is not covered" in refusal, refusal
        assert "CHEAPEST FIX" in refusal, refusal
        *_, sr = self._just_passed(tmp_path / "suite")
        assert sr.validity_refusal() is None

    def test_the_start_predicate_FAILS_CLOSED_if_the_control_raises(self):
        import importlib.util
        sp = importlib.util.spec_from_file_location(
            "_sr_7d2", REPO / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(sp); sp.loader.exec_module(sr)
        sr.validity_state = lambda: ("GREEN", "stubbed")
        sr._PATH_FOR_LANE = pathlib.Path("/nonexistent/board_budget.py")
        refusal = sr.validity_refusal()
        assert refusal is not None and "could not be evaluated" in refusal, refusal

    def test_the_verifier_ACTUALLY_CONSULTS_the_control(self, tmp_path):
        """It must be reached, or it is an addition no caller uses.

        DRIVEN, 2026-12-23. This read the source for the name `launch_precondition`,
        so it would have refused the correct move to the 1 rule every start asks. The
        verifier now runs beside a stand-in for that rule, in both directions.
        """
        path = REPO / "scripts" / "the_b20_target_is_declared_and_verified_2026-12-01.py"
        sp = importlib.util.spec_from_file_location("_target_verifier", path)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m.derive = lambda *_a: {"target": [], "blockers": []}   # not what is asked here
        m.__file__ = str(tmp_path / path.name)       # where verify() looks for the rule
        rule = tmp_path / "suite_record.py"

        def _asked(body: str) -> list:
            rule.write_text(f"def validity_refusal():\n    {body}\n", encoding="utf-8")
            return [x for x in m.verify()[1] if x.startswith("quarantine control")]

        assert _asked("return 'THE RULE SAYS NO'") == [
            "quarantine control: THE RULE SAYS NO"]
        assert _asked("return None") == []
        broken = _asked("raise OSError('gone')")
        assert len(broken) == 1 and "could not be evaluated" in broken[0], broken

    def test_a_lane_entry_carries_a_reason(self, bb):
        """A removal without a stated reason is an undocumented removal, which
        is what the additive standard's removal clause exists to prevent."""
        thin = {k: len(v) for k, v in bb.QUARANTINE.items() if len(v) < 30}
        assert thin == {}, f"lane entries with no real reason: {thin}"


# ===========================================================================
# THE LANE'S CLAUSES ARE DRIVEN, NOT ASSUMED -- 2026-12-08
# ===========================================================================
#: ★ WHY THIS CLASS EXISTS, AND IT IS THE SAME ERROR TWICE IN ONE EVENING.
#: `TestTheQuarantineLaneIsHonest` asserts `quarantine_findings() == []` on a
#: HEALTHY tree. Deleting a clause can only REDUCE the findings, so every one of
#: the 4 clauses could be removed and that assertion stayed GREEN:
#: `scripts/the_board_ceiling_mutations_2026-12-08.py` reported 29 of 33 with
#: exactly those 4 as holes. `the_passing_input_cannot_test_a_defence`, and the
#: identical mistake had been fixed in `bench/development_standard.py` hours
#: earlier by driving each clause with a violating input.
#:
#: ★ EACH CASE ISOLATES ONE CLAUSE. The fixture is chosen so the other 3 cannot
#: fire, because a mutation caught through the wrong clause is a vacuous pass --
#: which is how 3 of the 28 earlier mutations in this very harness passed for
#: the wrong reason this morning.
class TestEachLaneClauseIsDriven:

    def _long(self):
        return ("a reason long enough to satisfy the documented-removal clause, "
                "which demands at least 30 characters")

    def test_the_ABSENT_file_clause_fires(self, bb, monkeypatch):
        """A quarantined file that no longer exists is a DELETION."""
        monkeypatch.setattr(bb, "QUARANTINE", {
            "bench/tests/test_no_such_guard_2026-12-08.py": self._long()})
        found = bb.quarantine_findings(REPO)
        assert any("ABSENT" in f for f in found), (
            f"the absent-file clause decided nothing: {found}")

    def test_the_STILL_ON_THE_BOARD_clause_fires(self, bb, monkeypatch):
        """A file in the lane AND on the board: the gate still pays for it."""
        on_board = bb.board_files(REPO)[0]
        monkeypatch.setattr(bb, "QUARANTINE", {on_board: self._long()})
        found = bb.quarantine_findings(REPO)
        assert any("still declared" in f for f in found), (
            f"the staleness clause decided nothing for {on_board}: {found}")

    def test_the_STILL_COLLECTED_clause_fires(self, bb, monkeypatch):
        """A path that EXISTS, is NOT on the board, and the suite glob would not
        collect -- so it runs nowhere. `bench/board_budget.py` satisfies all 3,
        which is what isolates this clause from the other 2."""
        monkeypatch.setattr(bb, "QUARANTINE", {
            "bench/board_budget.py": self._long()})
        found = bb.quarantine_findings(REPO)
        assert any("runs NOWHERE" in f for f in found), (
            f"the still-collected clause decided nothing: {found}")

    def test_the_REASON_clause_fires(self, bb, monkeypatch):
        """A real lane member with a reason too short to document anything."""
        real = sorted(bb.QUARANTINE)[0]
        monkeypatch.setattr(bb, "QUARANTINE", {real: "too short"})
        found = bb.quarantine_findings(REPO)
        assert any("reason is" in f for f in found), (
            f"the documented-removal clause decided nothing: {found}")

    def test_the_healthy_tree_still_reports_nothing(self, bb):
        """ANTI-OVER-CORRECTION. A predicate that answered findings to
        EVERYTHING would pass all 4 cases above and be useless."""
        assert bb.quarantine_findings(REPO) == []



def _composition_producer():
    """`scripts/does_the_composed_lane_ratchet_dominate_2026-12-09.py`, loaded."""
    import importlib.util
    path = REPO / "scripts" / "does_the_composed_lane_ratchet_dominate_2026-12-09.py"
    spec = importlib.util.spec_from_file_location("_lane_composition", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestTheLaneRatchetRefusesAnUnrecordedDeparture:
    """★ THE HOLE THE 5 MUTATIONS DID NOT FIND, AND A FORMAL MODEL DID.

    z3 and an exhaustive enumeration over all 18 states agreed on 2026-12-08
    that 1 coverage-losing state survives `quarantine_findings`: before=LANE,
    after=GONE -- a quarantined file deleted together with its own lane entry.
    The lane is the record that the file still runs; removing the record and the
    file in one commit is invisible to a check that iterates the lane.
    Ticket pf:13ae32f1b033, the quarantine lane has no ratchet against its own
    shrinkage.
    """

    def test_an_entry_that_vanished_without_returning_is_refused(
            self, bb, monkeypatch):
        head = set(bb.QUARANTINE) | {"bench/tests/test_gone_2026-12-08.py"}
        monkeypatch.setattr(bb, "lane_at_head", lambda *a, **k: head)
        found = bb.lane_ratchet_findings(REPO)
        assert any("LEFT THE QUARANTINE LANE" in f for f in found), (
            f"an entry disappeared from the lane and nothing refused it: {found}")

    def test_an_entry_that_RETURNED_to_the_board_is_allowed(
            self, bb, monkeypatch):
        """A departure is not forbidden; only an UNRECORDED one is. A file back
        on the board has lost no coverage, which is the one-in-one-out the
        ceiling already permits."""
        back = bb.board_files(REPO)[0]
        head = set(bb.QUARANTINE) | {back}
        monkeypatch.setattr(bb, "lane_at_head", lambda *a, **k: head)
        found = bb.lane_ratchet_findings(REPO)
        assert found == [], (
            f"a file that returned to the board was refused: {found}")

    def test_it_is_self_seeding_when_head_has_no_lane(self, bb, monkeypatch):
        """At the commit that INTRODUCES the lane, HEAD has no QUARANTINE, so
        nothing is owed. Same shape as the board-size ratchet's seed allowance.
        """
        monkeypatch.setattr(bb, "lane_at_head", lambda *a, **k: set())
        assert bb.lane_ratchet_findings(REPO) == []

    def test_a_head_without_the_module_does_not_refuse(self, bb, tmp_path):
        """No git / module absent at HEAD is the FIRST landing: nothing owed.
        (Was `test_an_unreadable_head_does_not_refuse`, which monkeypatched
        `lane_at_head` to None against the real REPO -- and None also meant an
        unparseable lane at a reachable HEAD, the fail-open repaired
        2026-12-09. Driven in a real scratch repository instead.)"""
        import shutil
        r = tmp_path / "r"
        (r / "bench").mkdir(parents=True)
        (r / "hooks").mkdir()
        shutil.copy(REPO / "hooks" / "pre-commit", r / "hooks" / "pre-commit")
        subprocess.run(["git", "init", "-q"], cwd=r, check=True)
        shutil.copy(MODULE, r / "bench" / "board_budget.py")
        assert bb.lane_ratchet_findings(r) == []

    def test_an_unreadable_lane_cannot_be_used_to_delete_a_quarantined_file(
            self, bb, tmp_path):
        """2026-12-09 joint round, seat `cc2`'s replay; re-driven in joint round
        2 against the COMPOSED module. Commit A rewrites the lane as a
        non-literal with identical keys; commit B restores a literal with 1
        entry dropped and deletes its file. A is refused in the tree
        (`lane_literal_findings`, seat `fable`); B is refused against the
        unreadable HEAD (seat `cc2`'s clause in `lane_ratchet_findings`).
        Neither seat's module alone refuses both this and a board guard deleted
        outright: `test_the_composed_ratchet_admits_no_coverage_loss`."""
        p = _composition_producer()
        hook = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
        src = MODULE.read_text(encoding="utf-8")
        r, m = p.build(src, hook, tmp_path)
        (r / "bench" / "board_budget.py").write_text(
            p.with_lane(src, dict(m.QUARANTINE), literal=False))
        assert bb.lane_literal_findings(r), "commit A must be refused in the tree"
        ok, why = p._load(r / "bench" / "board_budget.py", "a").lane_check(r)
        assert not ok, f"lane_check, the path main() calls, let commit A in: {why}"
        p._commit(r, "A, landed by a bypass")
        lane = dict(m.QUARANTINE)
        gone = sorted(lane)[0]
        lane.pop(gone)
        (r / gone).unlink()
        (r / "bench" / "board_budget.py").write_text(p.with_lane(src, lane))
        assert bb.lane_literal_findings(r) == [], "the tree is a literal again"
        #: ★ THE ASSERTION IS STRONGER THAN IT WAS, NOT WEAKER -- 2026-12-09.
        #: It required the refusal to say `at HEAD could not be read`, which is
        #: a statement about the INSTRUMENT'S BLINDNESS. With `cc2` round 2's
        #: `last_readable_lane()` composed in, commit B is still REFUSED but for
        #: the ACCURATE reason: the ratchet compares against the last committed
        #: lane that parses and names the entry that actually went. Pinning the
        #: blindness text would have made this guard red for an improvement --
        #: the second instance in this file of `a guard can pin the defect as
        #: current behaviour`. So the refusal must now NAME THE DROPPED FILE,
        #: which the old message could not do.
        #: ★ THE SCRATCH MODULE, NOT THE REPO'S -- 2026-12-09. This line read
        #: `bb.lane_ratchet_findings(r)`, which runs the REPO's module against
        #: the SCRATCH repository, so `now = set(QUARANTINE)` was the real
        #: tree's 10-entry lane while `head` came from the scratch git. The
        #: dropped entry was therefore invisible, and the test passed only
        #: because the old clause refused on HEAD being UNREADABLE -- a verdict
        #: that does not consult `QUARANTINE` at all. It was green for a reason
        #: unrelated to what it claims to measure, which is why composing in a
        #: clause that CAN read the lane turned it red. The producer had this
        #: right from the start: it loads the module out of the scratch tree.
        found = p._load(r / "bench" / "board_budget.py",
                        "b").lane_ratchet_findings(r)
        assert found, "commit B must be refused against an unreadable HEAD"
        assert any(gone in f for f in found), (
            f"the refusal must name the entry that left; got {found}")

    def test_the_composed_ratchet_admits_no_coverage_loss(self):
        """JOINT ROUND 2, 2026-12-09. The composability standard wants a
        MEASUREMENT, so the producer's scenarios are the guard: every scenario
        in which a guard leaves both the board and the lane is REFUSED, and the
        4 that lose nothing and cost nothing are ALLOWED. The 2 scenarios marked
        COST are refused by design and are asserted as such, so that removing
        either cost is a deliberate edit here and not a silent drift."""
        p = _composition_producer()
        got = p.measure({"composed": str(MODULE)})["composed"]
        #: ★ 1 OF THE 2 COSTS WAS RECOVERED ON 2026-12-09 AND THIS ASSERTION HAD
        #: TO CHANGE TO LET IT BE. It read `if name.startswith("COST"): assert
        #: g == "REFUSE"`, which PINS BOTH COSTS AS COSTS -- so composing seat
        #: `cc2`'s round-2 `last_readable_lane()` on top, which makes the
        #: non-literal REPAIR commit pass, turned this guard RED for an
        #: IMPROVEMENT. That is the shape recorded as `a guard can pin the
        #: defect as current behaviour`, and it is why the 2 costs are now named
        #: INDIVIDUALLY: a regression that reinstates the recovered one goes red
        #: here, and so does a drift that silently drops the one still paid.
        COST_RECOVERED = "COST: the commit that repairs a non-literal HEAD"
        COST_STILL_PAID = "COST: a board guard renamed, nothing lost"
        for (name, want, _), g in zip(p.SCENARIOS, got):
            if name == COST_RECOVERED:
                assert g == "ALLOW", (
                    f"{name}: RECOVERED by last_readable_lane() on 2026-12-09 "
                    f"and must stay recovered; the module says {g}")
            elif name == COST_STILL_PAID:
                #: PAID, and measured worth paying: renames are 2 of 2225
                #: path-changes ever made under `bench/tests` = 0.000899,
                #: Wilson [0.000247, 0.003272], Clopper-Pearson
                #: [0.000109, 0.003243], and both were in 1 commit. Detecting
                #: them would add a `git log` to every commit's gate to save
                #: 1 `CDSFL_BOARD_BUDGET_OK=1` per 853 commits.
                assert g == "REFUSE", f"{name}: the stated cost changed to {g}"
            else:
                assert g == want, f"{name}: required {want}, the module says {g}"
        assert sum(w == "REFUSE" for _, w, _ in p.SCENARIOS) >= 5
        losses = sum(w == "REFUSE" and g == "ALLOW"
                     for (_, w, _), g in zip(p.SCENARIOS, got))
        spurious = sum(w == "ALLOW" and g == "REFUSE"
                       for (_, w, _), g in zip(p.SCENARIOS, got))
        assert (losses, spurious) == (0, 1), (
            f"the adopted module admits {losses} coverage loss(es) and pays "
            f"{spurious} spurious refusal(s); the 3-way composition measured "
            f"(0, 1) on 2026-12-09 and Pareto-dominates all 4 single arms "
            f"(cc2 r1 (2,1), fable r1 (2,1), cc2 r2 (1,1), fable r2 (0,2)) "
            f"on 2 routes, z3 and SymPy. A change here is a regression.")

    def test_the_real_tree_passes_the_ratchet(self, bb):
        assert bb.lane_ratchet_findings(REPO) == []


class TestTheThirdCauseOfNoneIsSeparated:
    """★ `None` HAS 3 CAUSES AND THE DELIVERED MODULE SEPARATED ONLY 2.

    Joint round 2 delivered a lane clause discriminating on `_head_has(rel)` --
    does the FILE exist at HEAD -- under a comment that itself says `None` HAS
    3 CAUSES AND ONLY 2 OF THEM ARE SEEDING. The 3rd, the file IS at HEAD and
    the SYMBOL is absent, therefore landed in the refusing branch, and
    `lane_ratchet_findings(REPO)` REFUSED THE REAL TREE with the false reason
    `QUARANTINE at HEAD could not be read as a literal dict` -- HEAD declares
    `QUARANTINE` exactly 0 times. The ratchet refused the commit that CREATES
    the lane it guards.

    THE LADDER IN FORCE IS 3-WAY AND EACH ARM OWNS 1 CASE:
      1. HISTORY has a readable lane  -> compare against it (`cc2` round 2's
         `last_readable_lane`, which also removes a spurious refusal of the
         clean repair commit).
      2. No readable lane anywhere AND the symbol is NOT declared at HEAD
         -> genuine FIRST landing, allow.
      3. No readable lane anywhere AND the symbol IS declared at HEAD
         -> present and unreadable throughout, REFUSE.
    Case 3 is the one no scenario in either seat's set reached, and it is the
    one a `last_readable_lane`-only module FAILS OPEN on.
    """

    def test_head_declares_separates_absent_from_unreadable_from_missing(self, bb,
                                                                         tmp_path):
        """The 3 answers, on a small repository. It asked this project's last commit
        until 2026-12-24 and expected no lane there, so it would have failed the moment
        the lane itself was committed."""
        r = tmp_path / "three"
        (r / "bench").mkdir(parents=True)
        (r / "hooks").mkdir()
        module = r / "bench" / "board_budget.py"
        module.write_text("BOARD_CEILING = 3\n", encoding="utf-8")
        (r / "hooks" / "pre-commit").write_text('#!/bin/sh\nGUARDS="a.py b.py"\n',
                                                encoding="utf-8")
        _git_init(r)
        ask = lambda rel, name: bb._head_declares(r, rel, name)  # noqa: E731
        assert ask("bench/board_budget.py", "QUARANTINE") is False
        assert ask("hooks/pre-commit", "GUARDS") is True
        assert ask("no/such/path/at/head.py", "X") is None
        module.write_text("QUARANTINE = {}\n", encoding="utf-8")
        assert ask("bench/board_budget.py", "QUARANTINE") is False, (
            "it answered for the file on disk; the question is about the last commit")

    def test_a_docstring_mention_is_not_a_declaration(self, bb, tmp_path):
        """IT PARSES RATHER THAN GREPS. The identical defect the development
        standard's own `_path_is_invoked` carried: a path NAMED in a docstring
        counted as a path INVOKED."""
        r = tmp_path / "mention"
        (r / "bench").mkdir(parents=True)
        (r / "bench" / "m.py").write_text("\n".join([
            '"""This module talks about QUARANTINE at length."""',
            "# QUARANTINE = {} would be a declaration, but it is a comment",
            "OTHER = 1",
            "",
        ]), encoding="utf-8")
        _git_init(r)
        assert bb._head_declares(r, "bench/m.py", "QUARANTINE") is False
        assert bb._head_declares(r, "bench/m.py", "OTHER") is True

    def test_a_lane_unreadable_in_EVERY_commit_is_REFUSED_not_allowed(self):
        """CASE 3, and the one that fails open without `_head_declares`.

        A `last_readable_lane`-only module returns None here and allows, which
        is a coverage loss: the lane has been unreadable since it landed, so no
        departure from it can ever be checked.
        """
        p = _composition_producer()
        import tempfile
        import shutil
        src = MODULE.read_text(encoding="utf-8")
        hook = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="lane_case3_"))
        try:
            #: ★ THE SEED ITSELF MUST BE NON-LITERAL. `build()` commits the
            #: module it is given, so passing the real source leaves a READABLE
            #: lane in commit 1 and `last_readable_lane` finds it -- which is
            #: exactly what the first version of this test did, and it failed
            #: saying so. Case 3 needs a history with NO readable lane at all.
            lane = dict(_lane_of(src))
            r, m = p.build(p.with_lane(src, lane, literal=False), hook, tmp)
            #: a 2nd commit, which must change BYTES or `git commit` exits 1 on
            #: "nothing to commit", while changing nothing about readability.
            (r / "bench" / "board_budget.py").write_text(
                p.with_lane(src, lane, literal=False)
                + "\n#: a 2nd commit: different bytes, same unreadability\n",
                encoding="utf-8")
            p._commit(r, "still non-literal, different bytes")
            mod = p._load(r / "bench" / "board_budget.py", "case3")
            assert mod.lane_at_head(r) is None, "the scenario did not take"
            assert mod.last_readable_lane(r) is None, (
                "history offered a readable lane; the scenario did not take")
            assert mod._head_declares(
                r, "bench/board_budget.py", "QUARANTINE") is True
            got = mod.lane_ratchet_findings(r)
            assert got and "could not be read as a literal dict" in got[0], (
                "CASE 3 FAILED OPEN: the lane is unreadable in every commit and "
                f"the ratchet owed nothing. got={got}")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_a_lane_is_found_only_where_one_was_committed(self, bb, tmp_path):
        """ANTI-OVER-CORRECTION: it must not invent a lane from nowhere. A small
        repository since 2026-12-24, for the reason given at the first test above."""
        import subprocess
        r = tmp_path / "lane"
        (r / "bench").mkdir(parents=True)
        module = r / "bench" / "board_budget.py"

        def commit(text):
            module.write_text(text, encoding="utf-8")
            subprocess.run(["git", "commit", "-qam", "next", "--no-verify"],
                           cwd=str(r), capture_output=True, check=True)

        module.write_text("BOARD_CEILING = 3\n", encoding="utf-8")
        _git_init(r)
        assert bb.last_readable_lane(r) is None
        commit('QUARANTINE = {"slow.py": "why"}\n')
        assert bb.last_readable_lane(r) == {"slow.py"}
        commit("QUARANTINE = dict(slow=1)\n")
        assert bb.last_readable_lane(r) == {"slow.py"}, (
            "an unreadable lane in the newest commit must not hide the last readable one")


def _lane_of(src: str) -> dict:
    """QUARANTINE's literal value, parsed out of module SOURCE.

    Needed because the case-3 fixture must hand `build()` a module whose lane
    is ALREADY non-literal, so it cannot get the dict by importing the module
    that `build()` has not written yet.
    """
    import ast as _a
    for node in _a.parse(src).body:
        tgts = ([node.target] if isinstance(node, _a.AnnAssign)
                else getattr(node, "targets", []))
        if any(getattr(t, "id", "") == "QUARANTINE" for t in tgts):
            return _a.literal_eval(node.value)
    raise AssertionError("QUARANTINE is not a literal in the source given")


def _git_init(r: pathlib.Path) -> None:
    """A scratch repository with 1 commit. Local identity only."""
    import subprocess
    for a in (("init", "-q"), ("config", "user.email", "t@t"),
              ("config", "user.name", "t"), ("add", "-A"),
              ("commit", "-qm", "seed", "--no-verify")):
        subprocess.run(["git", *a], cwd=str(r), capture_output=True, check=True)


# ===========================================================================
# THE 2nd ADVISORY IS IN THE STANDARD -- MILESTONE-ONLY BOARDS, 2026-12-08
# ===========================================================================
#: ★ HIS RULING, verbatim: "we will adopt the attached Grok advisory as our
#: working methodology for the rest of the project, so the board only runs at the
#: start of each major experiment. This needs to be added to your current best
#: developer practice machinery."
class TestBothAdvisoriesAreCarriedByTheStandard:

    def test_both_stems_are_declared_and_citable(self):
        """The adoption checker's CITED half searches for the FILENAME STEM, so a
        stem that is not in a tracked file reports unadopted however thoroughly
        it was implemented -- which is how the first advisory sat uncited for a
        whole day while the hook named it by TITLE."""
        ds = _load_standard()
        assert len(ds.ADVISORY_STEMS) >= 2, ds.ADVISORY_STEMS
        for stem in ds.ADVISORY_STEMS:
            r = subprocess.run(["git", "grep", "-l", "-F", stem], cwd=REPO,
                               capture_output=True, text=True)
            hits = [h for h in r.stdout.splitlines()
                    if not h.startswith("bench/logs/")]
            assert hits, f"no tracked file cites {stem}"

    def test_every_rule_of_both_advisories_resolves(self):
        ds = _load_standard()
        cov = ds.advisory_rule_coverage()
        assert set(cov) == set(ds.all_rules()), (sorted(cov), sorted(ds.all_rules()))
        nowhere = sorted(r for r, w in cov.items() if not w)
        assert nowhere == [], f"rule(s) enforced NOWHERE: {nowhere}"
        assert any(r.startswith("M") for r in cov), (
            "no M rule present, so the 2nd advisory is not carried at all")

    def test_a_rule_id_collision_across_advisories_is_refused(self):
        """DRIVEN. 2 dicts merged by `update` would let an M id silently
        overwrite an R id, and one advisory's rule would vanish without a word.
        """
        import pytest as _pytest
        ds = _load_standard()
        ds.ADVISORY_RULES_2 = dict(ds.ADVISORY_RULES_2)
        ds.ADVISORY_RULES_2["R1"] = "a colliding id"
        with _pytest.raises(AssertionError):
            ds.all_rules()

    def test_the_cy_principle_exists_and_names_a_live_gate(self):
        """Rule M2 had NO counterpart among the original 5 principles: they are
        all about WHAT IS VERIFIED and none about HOW A RUNNING EXPERIMENT IS
        WATCHED."""
        ds = _load_standard()
        p6 = next((p for p in ds.PRINCIPLES if p.pid == "P6"), None)
        assert p6 is not None, "P6, the cy principle, is absent"
        assert "M2" in p6.rules, p6.rules
        assert p6.enforced_at, "P6 names no enforcement point"
        assert len(p6.gap) >= 40, "P6 is PARTIAL and must say what is missing"


# ===========================================================================
# THE LANE BINDS ON EVERY COMMIT, AND THE BOARD HAS A DEPARTURE RECORD
# -- seat `fable`, joint round, 2026-12-09
# ===========================================================================
#: 3 defects, each driven by a violating input in a REAL git repository:
#:   1. `quarantine_findings` and `lane_ratchet_findings` had 0 callers outside
#:      this file, so they bound a commit only when the tier gate selected it;
#:   2. a guard could leave the BOARD and be deleted in 1 commit with no entry
#:      anywhere, and a lane file could do it in 2 by returning to the board;
#:   3. a non-literal `QUARANTINE` makes `lane_at_head` answer None for ever.
def _lane_repo(tmp_path, name, head_board, tree_board):
    r = tmp_path / name
    (r / "hooks").mkdir(parents=True)
    (r / "bench" / "tests").mkdir(parents=True)
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin:/usr/local/bin"}

    def git(*a):
        subprocess.run(["git", *a], cwd=str(r), check=True,
                       capture_output=True, env=env)

    for rel in head_board:
        (r / rel).write_text("def test_x():\n    pass\n", encoding="utf-8")
    (r / "hooks" / "pre-commit").write_text(
        '#!/bin/sh\nGUARDS="' + " ".join(head_board) + '"\n', encoding="utf-8")
    (r / "bench" / "board_budget.py").write_text(
        "BOARD_CEILING = 100000\nQUARANTINE: dict = {}\n", encoding="utf-8")
    git("init", "-q")
    git("add", "-A")
    git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed", "--no-verify")
    (r / "hooks" / "pre-commit").write_text(
        '#!/bin/sh\nGUARDS="' + " ".join(tree_board) + '"\n', encoding="utf-8")
    return r


class TestABoardDepartureIsRecorded:
    A = "bench/tests/test_ga.py"
    B = "bench/tests/test_gb.py"
    WHY = "a reason long enough to satisfy the documented-removal clause"

    def test_a_guard_deleted_off_the_board_in_one_commit_is_refused(
            self, bb, tmp_path, monkeypatch):
        r = _lane_repo(tmp_path, "gone", [self.A, self.B], [self.A])
        (r / self.B).unlink()
        monkeypatch.setattr(bb, "QUARANTINE", {})
        assert bb.check(r)[0], "the fixture must pass the ceiling on its own"
        found = bb.lane_ratchet_findings(r)
        assert any("LEFT THE BOARD" in f and self.B in f for f in found), found

    def test_a_guard_moved_into_the_lane_is_allowed(
            self, bb, tmp_path, monkeypatch):
        """ANTI-OVER-CORRECTION: de-boarding with a lane entry stays legal."""
        r = _lane_repo(tmp_path, "laned", [self.A, self.B], [self.A])
        monkeypatch.setattr(bb, "QUARANTINE", {self.B: self.WHY})
        assert bb.lane_ratchet_findings(r) == []
        assert bb.quarantine_findings(r) == []

    def test_a_swap_at_constant_size_is_still_a_departure(
            self, bb, tmp_path, monkeypatch):
        """The COUNT cannot see this, which is why names are compared."""
        c = "bench/tests/test_gc.py"
        r = _lane_repo(tmp_path, "swap", [self.A, self.B], [self.A, c])
        monkeypatch.setattr(bb, "QUARANTINE", {})
        assert any("LEFT THE BOARD" in f for f in bb.lane_ratchet_findings(r))

    def test_an_unchanged_board_owes_nothing(self, bb, tmp_path, monkeypatch):
        r = _lane_repo(tmp_path, "same", [self.A, self.B], [self.A, self.B])
        monkeypatch.setattr(bb, "QUARANTINE", {})
        assert bb.lane_ratchet_findings(r) == []


class TestTheLaneIsALiteral:

    def _write(self, tmp_path, body):
        r = tmp_path / "lit"
        (r / "bench").mkdir(parents=True, exist_ok=True)
        (r / "hooks").mkdir(parents=True, exist_ok=True)
        (r / "hooks" / "pre-commit").write_text('GUARDS="x"\n', encoding="utf-8")
        (r / "bench" / "board_budget.py").write_text(body, encoding="utf-8")
        return r

    def test_a_computed_lane_is_refused(self, bb, tmp_path):
        r = self._write(tmp_path, "_A = {'a': 'b'}\nQUARANTINE = {**_A}\n")
        assert any("not a literal" in f for f in bb.lane_literal_findings(r))
        #: and that is exactly the input `lane_at_head` cannot read
        r2 = self._write(tmp_path, "QUARANTINE = dict(a='b')\n")
        assert any("not a literal" in f for f in bb.lane_literal_findings(r2))

    def test_a_second_binding_is_refused(self, bb, tmp_path):
        r = self._write(tmp_path, "QUARANTINE = {'a': 'b'}\nQUARANTINE = {}\n")
        assert any("bound 2 times" in f for f in bb.lane_literal_findings(r))

    def test_the_real_module_is_a_literal(self, bb):
        assert bb.lane_literal_findings(REPO) == []


class TestTheLaneReachesTheDecidingPath:

    CHECKS = ("lane_literal_findings", "quarantine_findings",
              "lane_ratchet_findings", "smoke_findings")

    @pytest.mark.parametrize("finds", CHECKS)
    def test_main_calls_the_lane_check(self, bb, monkeypatch, capsys, finds):
        """`main` is what the hook runs on every commit. Each of the 4 checks must be able
        to stop it alone."""
        monkeypatch.setattr(bb, "check", lambda: (True, "ok"))
        monkeypatch.setattr(bb, "population_check", lambda: (True, "ok"))
        for name in self.CHECKS:
            monkeypatch.setattr(bb, name, lambda _r, name=name: ["X"] * (name == finds))
        assert bb.main([]) == 1
        assert "LANE REFUSES: X" in capsys.readouterr().out

    def test_main_refuses_when_the_lane_does(self, bb, monkeypatch, capsys):
        monkeypatch.setattr(bb, "check", lambda *a, **k: (True, "ok"))
        monkeypatch.setattr(bb, "lane_ratchet_findings",
                            lambda *a, **k: ["X LEFT THE BOARD"])
        assert bb.main([]) == 1
        assert "LANE REFUSES" in capsys.readouterr().out

    def test_main_passes_when_both_pass(self, bb, monkeypatch):
        monkeypatch.setattr(bb, "check", lambda *a, **k: (True, "ok"))
        monkeypatch.setattr(bb, "lane_ratchet_findings", lambda *a, **k: [])
        assert bb.main([]) == 0


class TestTheSmokeTierContainsItsOwnChecker:
    """Seat `fable`, joint round, 2026-12-09."""

    def test_dropping_the_checker_from_the_tier_is_refused(self, bb, monkeypatch):
        kept = [f for f in bb.smoke_files(REPO) if f != bb.RATCHET_SEED_FILE]
        assert kept, "the fixture needs a non-empty remainder to isolate the clause"
        monkeypatch.setattr(bb, "smoke_files", lambda *a, **k: kept)
        found = bb.smoke_findings(REPO)
        assert any("NOT in the SMOKE tier" in f for f in found), found
        assert len(found) == 1, f"another clause fired, so this is not isolated: {found}"

    def test_the_live_tier_contains_it(self, bb):
        assert bb.RATCHET_SEED_FILE in bb.smoke_files(REPO)


def _repo_with_guards(tmp_path, body: str, *, commit: bool = True,
                      declare: bool = True) -> pathlib.Path:
    """A REAL git repo whose committed hook declares `body` as its board.

    `_fake_repo` above takes a COUNT and so cannot express a duplicated entry,
    an empty declaration, or a missing one -- which are exactly the 3 states
    the extracted reader has to distinguish.
    """
    r = tmp_path / f"gr_{abs(hash((body, commit, declare))) % 10_000_000}"
    (r / "hooks").mkdir(parents=True)
    (r / "bench" / "tests").mkdir(parents=True)
    decl = f'GUARDS="{body}"\n' if declare else ""
    (r / "hooks" / "pre-commit").write_text(
        f"#!/bin/sh\nBOARD_CEILING = 9\n{decl}", encoding="utf-8")
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin:/usr/local/bin"}

    def git(*a):
        subprocess.run(["git", *a], cwd=str(r), check=True,
                       capture_output=True, env=env)
    git("init", "-q")
    git("add", "-A" if commit else "bench")
    if not commit:
        (r / "bench" / "x").write_text("x", encoding="utf-8")
        git("add", "bench/x")
    git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed",
        "--no-verify")
    return r


class TestTheBoardHasExactlyOneHeadReader:
    """pf:b7d6bdb3c970 -- the HEAD board reader existed in 3 identical copies.

    ★ WHY THIS CLASS EXISTS, and it is not tidiness. `board_names_at_head`,
    `board_at_head` and `seed_file_is_new_at_head` each carried a
    byte-identical `git show HEAD:hooks/pre-commit` plus `_GUARDS` body. 2 of
    the 3 matched down to the `return None`, so the mutation
    `the board reader reads the TREE, not HEAD` resolved n=2 in
    `scripts/the_board_ceiling_mutations_2026-12-08.py` and the harness
    reported it [UNRESOLVED]: 43 of 44 mutations tested something and that one
    tested NOTHING. The anchor was restored by DE-DUPLICATING rather than by
    widening the anchor, because widening leaves the duplication in place.

    The behavioural half of this class is what `additive-standard`'s symmetric
    clause requires: `_head_board_entries` is a new symbol, so a test must
    EXECUTE it, not merely observe that it exists.
    """

    def test_exactly_one_function_reads_the_board_at_head(self):
        """The ratchet. 2 readers is how the ambiguous anchor came back."""
        src = MODULE.read_text(encoding="utf-8")
        tree = ast.parse(src)
        readers = [n.name for n in ast.walk(tree)
                   if isinstance(n, ast.FunctionDef)
                   and "HEAD:hooks/pre-commit"
                   in (ast.get_source_segment(src, n) or "")]
        assert readers == ["_head_board_entries"], (
            f"{len(readers)} function(s) read the board at HEAD: {readers}. "
            f"Exactly 1 may, or a mutation anchored on that body resolves more "
            f"than once and tests nothing (pf:b7d6bdb3c970).")

    def test_all_three_public_readers_go_through_it(self):
        src = MODULE.read_text(encoding="utf-8")
        tree = ast.parse(src)
        got = {}
        for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
            got[fn.name] = len([c for c in ast.walk(fn)
                                if isinstance(c, ast.Call)
                                and getattr(c.func, "id", "")
                                == "_head_board_entries"])
        for name in ("board_names_at_head", "board_at_head",
                     "seed_file_is_new_at_head"):
            assert got.get(name) == 1, (
                f"{name} calls _head_board_entries {got.get(name)} time(s); "
                f"exactly 1 keeps the board's HEAD view single-sourced")

    def test_every_mutation_anchor_still_resolves_exactly_once(self):
        """An anchor that resolves 0 or 2 times is a mutation that tests nothing.

        The harness says so in its own output; this asserts it at COMMIT time,
        where a re-duplication is cheap to undo.
        """
        spec = importlib.util.spec_from_file_location(
            "_ceiling_mutations_under_test",
            REPO / "scripts" / "the_board_ceiling_mutations_2026-12-08.py")
        harness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(harness)
        seen, bad = {}, []
        for mut in harness.MUTATIONS:
            name, path, anchor = mut[0], pathlib.Path(mut[1]), mut[2]
            seen.setdefault(path, path.read_text(encoding="utf-8"))
            n = seen[path].count(anchor)
            if n != 1:
                bad.append(f"{name} -> n={n}")
        assert not bad, (
            f"{len(bad)} of {len(harness.MUTATIONS)} anchors do not resolve "
            f"exactly once, so those mutations test NOTHING: {bad}")

    def test_the_reader_answers_three_states_not_two(self, bb, tmp_path):
        """None is UNREADABLE; [] is READ AND EMPTY. Collapsing them is a bug."""
        normal = _repo_with_guards(tmp_path, "a.py b.py")
        assert bb._head_board_entries(normal) == ["a.py", "b.py"]
        empty = _repo_with_guards(tmp_path, "")
        assert bb._head_board_entries(empty) == [], (
            "an empty but READABLE declaration must be [], not None")
        missing = _repo_with_guards(tmp_path, "a.py", declare=False)
        assert bb._head_board_entries(missing) is None
        uncommitted = _repo_with_guards(tmp_path, "a.py", commit=False)
        assert bb._head_board_entries(uncommitted) is None
        assert bb._head_board_entries(tmp_path / "no_such_repo_at_all") is None

    def test_both_sides_of_the_ratchet_count_a_duplicate_the_same_way(
            self, bb, tmp_path):
        """★ THE PROPERTY NOTHING TESTED, and z3 found it before the edit.

        `check()` compares `len(board_files(r))` -- the TREE, a list -- against
        `board_at_head(r)` -- HEAD. If one de-duplicates and the other does
        not, a board declaring a path twice reads as GROWTH that never
        happened, and the ratchet refuses a commit that changed nothing. z3
        returns sat for exactly that disagreement at 2 raw and 1 distinct
        entry. So the invariant is RELATIONAL: the 2 sides must count alike.
        """
        r = _repo_with_guards(tmp_path, "a.py a.py b.py")
        assert bb.board_at_head(r) == len(bb.board_files(r)), (
            f"board_at_head says {bb.board_at_head(r)} where board_files says "
            f"{len(bb.board_files(r))} for identical content; the ratchet "
            f"compares these 2 numbers directly")
        assert bb.board_at_head(r) == 3
        assert bb.board_names_at_head(r) == {"a.py", "b.py"}, (
            "the NAMES view is a set by design -- it answers membership, and "
            "it is the count view that must stay comparable with the tree")

    def test_an_empty_readable_board_still_answers_the_seed_question(
            self, bb, tmp_path):
        """The first divergence an exhaustive enumeration found, pinned.

        A reader that collapsed [] to None would flip this from True to False,
        which silently CLOSES the self-retiring seed allowance on a board that
        was read successfully and happens to be empty.
        """
        empty = _repo_with_guards(tmp_path, "")
        assert bb.seed_file_is_new_at_head(empty) is True
        unreadable = _repo_with_guards(tmp_path, "a.py", declare=False)
        assert bb.seed_file_is_new_at_head(unreadable) is False, (
            "an UNREADABLE HEAD must not open the allowance")
        present = _repo_with_guards(tmp_path, f"a.py {bb.RATCHET_SEED_FILE}")
        assert bb.seed_file_is_new_at_head(present) is False


def _load_adoption_checker():
    """The LIVE adoption checker, imported so a test can CALL its predicate."""
    spec = importlib.util.spec_from_file_location(
        "_adoption_checker_under_test",
        REPO / "scripts" / "which_advisories_are_unadopted_2026-11-26.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestTheAdvisorySectionCounterSeesMarkdown:
    """★ HIS QUESTION OF 2026-12-09: is the best-practice machinery still working?

    It was working in the half that bites and BLIND in the half that counts.
    `scripts/which_advisories_are_unadopted_2026-11-26.py` prints
    "ADOPTION NOW REQUIRES A VERDICT PER SECTION, not a mention", and its
    section pattern matched only the PLAIN-TEXT advisories -- `2. COMPULSORY
    PROCESS RULES` in capitals at a line start. A markdown heading,
    `## 2. Compulsory Process Rules`, begins with `#` and is mixed case, so it
    matched nothing. Measured over the 7 live advisories: 26 of 36 numbered
    sections seen, and all 10 missed were in the ONE advisory carrying the
    compulsory process rules. `assessed`'s `max(1, n_sections)` floor then
    reduced its requirement from 10 verdicts to 1.

    NOTHING WAS ACTUALLY LOST -- that assessment records 11 verdicts -- so this
    is a VACUOUS CHECK repaired, not a missed instruction recovered. Saying so
    is the point: a predicate weaker than the sentence printed beside it is the
    exact defect this checker exists to catch, and it was committed by the
    checker's own author.
    """

    def test_the_markdown_advisory_is_no_longer_seen_as_zero_sections(self):
        """The live file, not a fixture: the defect was in reading HIS directory."""
        mod = _load_adoption_checker()
        adv = [p for p in mod.advisories()
               if p.name.startswith("Orchestrator_Advisory_Standing_Rules")]
        if not adv:
            pytest.skip("his advisory directory is not on this machine")
        got = mod.section_numbers(adv[0].read_text(errors="replace"))
        assert len(got) >= 10, (
            f"the counter sees {len(got)} section(s) in {adv[0].name}: {sorted(got)}. "
            f"It carries 1, 2.1 to 2.5, 3, 4, 5 and 6, and reading it as 0 makes "
            f"`assessed`'s per-section requirement collapse to a single verdict.")
        assert "2.2" in got, (
            "section 2.2 is the chunked / stop-on-failure rule, the one the "
            "founder asks about most; a counter that cannot see it cannot "
            "require a verdict on it")

    def test_a_markdown_heading_counts_and_the_old_pattern_could_not_see_it(self):
        mod = _load_adoption_checker()
        md = ("# Advisory\n\n## 1. First Rule Here\n\nbody\n\n"
              "## 3. Third Rule Here\n\nbody\n")
        assert mod.section_numbers(md) == {"1", "3"}
        #: the REVERSION, run here so the repair cannot be mistaken for a no-op
        assert mod._SECTION_TEXT.findall(md) == [], (
            "the plain-text pattern must still see 0 here -- if it sees these "
            "headings then the measured 26-of-36 gap was never real")

    def test_a_container_heading_is_not_counted_as_an_instruction(self):
        """`## 2.` exists to introduce 2.1 to 2.5. It states no rule."""
        mod = _load_adoption_checker()
        md = ("## 2. Compulsory Rules\n\n### 2.1 One\n\nx\n\n"
              "### 2.2 Two\n\nx\n")
        assert mod.section_numbers(md) == {"2.1", "2.2"}, (
            "the container 2 must drop out, or the checker demands a verdict "
            "on a heading that carries no instruction")

    def test_the_dot_matters_so_one_is_not_a_container_of_eleven(self):
        mod = _load_adoption_checker()
        md = "## 1. First\n\nx\n\n## 11. Eleventh\n\nx\n"
        assert mod.section_numbers(md) == {"1", "11"}, (
            "a prefix test without the dot would swallow section 1 whenever "
            "section 11 exists")

    def test_the_plain_text_advisories_are_unchanged_by_the_repair(self):
        """Additive: the text form is RETAINED, so no .txt count may fall."""
        mod = _load_adoption_checker()
        txt = [p for p in mod.advisories() if p.suffix == ".txt"]
        if not txt:
            pytest.skip("his advisory directory is not on this machine")
        for p in txt:
            body = p.read_text(errors="replace")
            old = {m for m in mod._SECTION_TEXT.findall(body)}
            new = mod.section_numbers(body)
            assert old <= new, (
                f"{p.name}: the repair LOST section(s) {sorted(old - new)}; "
                f"widening a counter must never narrow it")

    def test_a_thin_assessment_is_now_REFUSED_where_it_used_to_pass(self, tmp_path):
        """THE BITE. Without this the repair is a hypothesis, not a fix.

        Drives `assessed` against a temporary assessment directory holding 1
        verdict, for an advisory the counter now reads as 10 sections.
        """
        mod = _load_adoption_checker()
        thin = tmp_path / "ASSESSMENT_Fake_Advisory.md"
        thin.write_text("## Section 1 — SOMETHING — ADOPTED\n\nbody\n",
                        encoding="utf-8")
        mod.ASSESSMENTS = tmp_path
        ok_old, why_old = mod.assessed("Fake_Advisory", 0)
        ok_new, why_new = mod.assessed("Fake_Advisory", 10)
        assert ok_old is True, (
            f"with 0 sections seen, 1 verdict passed: {why_old} -- this is the "
            f"state the markdown advisory was in")
        assert ok_new is False, (
            f"with 10 sections seen, 1 verdict must REFUSE, got: {why_new}")
        assert "10 section(s)" in why_new, why_new

    def test_the_CHECKER_ITSELF_reports_the_markdown_sections(self):
        """★ THE HOLE ITS OWN REVERSION HARNESS FOUND, 2026-12-09.

        Every test above calls `section_numbers` directly, so reverting the
        CALL SITE in `main` -- back to the text-only pattern -- left all of
        them GREEN while the live checker went blind again. A correct function
        nothing reaches is the additive standard's symmetric failure, and
        `a substring is not a call` is this project's name for it. So this
        test RUNS THE SCRIPT and reads what it prints.
        """
        checker = REPO / "scripts" / "which_advisories_are_unadopted_2026-11-26.py"
        r = subprocess.run([sys.executable, str(checker)], cwd=str(REPO),
                           capture_output=True, text=True, timeout=120)
        if "Standing_Rules" not in r.stdout:
            pytest.skip("his advisory directory is not on this machine")
        #: ★ ANCHOR ON THE VERDICT ROW, NOT ON THE BARE STEM. The first time
        #: this test was written it split on "Standing_Rules" and landed on a
        #: CITED-BY line under a DIFFERENT advisory, then read that advisory's
        #: section count -- 8 instead of 10. `a substring count is not a line
        #: anchor`, and it is the 3rd time this class of slip has been made in
        #: 2 days. The stem appears as a citation under several advisories; it
        #: appears ONCE on a bracketed verdict row.
        m = re.search(
            r"^\s*\[\w+\s*\]\s+Orchestrator_Advisory_Standing_Rules[^\n]*\n"
            r"\s+(\d+) numbered section\(s\)",
            r.stdout, re.M)
        assert m, ("the checker printed no section count on the advisory's own "
                   f"verdict row: {r.stdout[:400]}")
        assert int(m.group(1)) >= 10, (
            f"the LIVE checker reports {m.group(1)} section(s) for the advisory "
            f"carrying the compulsory process rules. The counter may be right "
            f"and the call site still blind -- that is what this asserts.")


class TestTheLadderHasACostBound:
    """P1 of the development standard, mechanised 2026-12-09.

    The principle states the per-commit gate is "seconds or low minutes". The
    LADDER tier measured 2975 s = 49.58 min on 2026-12-08 and nothing bounded
    it, which is what kept P1 at PARTIAL.

    ★ THE BOUND IS DERIVED, NOT TYPED. 600 s is the reading of "low minutes" and
    is the only typed number; the FILE bound comes from the board's own recorded
    cost per guard file, so it moves when the board does. Driven live on
    2026-12-09: the real ladder selected 84 files against a bound of 82, about
    608 s -- so this bites on the next commit rather than in theory.
    """

    @pytest.fixture(params=["made up", "this machine's own"])
    def recorded(self, request, tmp_path):
        """A project with recorded board times. Git does not carry this machine's own, so
        on any other machine only the made-up ones are there: 4 files, boards of 700 and
        900 s, and 1 of 30 s that was cut off and must not count. 200 s a file, so 3."""
        if request.param != "made up":
            if not (REPO / ".cdsfl_tmp" / "precommit_durations.jsonl").is_file():
                pytest.skip("this machine has recorded no board yet")
            return REPO
        for name in ("hooks", "bench", ".cdsfl_tmp"):
            (tmp_path / name).mkdir()
        shutil.copy(REPO / "bench" / "board_budget.py", tmp_path / "bench")
        (tmp_path / "hooks" / "pre-commit").write_text(
            '#!/bin/sh\nGUARDS="a.py b.py c.py d.py"\n', encoding="utf-8")
        (tmp_path / ".cdsfl_tmp" / "precommit_durations.jsonl").write_text(
            "".join(f'{{"seconds": {n}}}\n' for n in (700, 900, 30)), encoding="utf-8")
        return tmp_path

    def test_the_file_bound_is_derived_from_the_recorded_cost(self, bb, recorded):
        per = bb.ladder_seconds_per_file(recorded)
        cap = bb.max_ladder_files(recorded)
        assert per and per > 0, "no recorded board cost, so no bound can be derived"
        assert recorded == REPO or (per, cap) == (200.0, 3)
        assert cap == int(bb.LADDER_SECONDS_CEILING / per), (
            f"the bound {cap} is not {bb.LADDER_SECONDS_CEILING} / {per}; a typed "
            f"bound goes stale and this one must not be typed")
        assert 1 <= cap <= len(bb.board_files(recorded)), (
            f"a bound of {cap} against a board of {len(bb.board_files(recorded))} is "
            f"not a cheap tier")

    def test_it_allows_at_the_bound_and_refuses_one_over(self, bb, recorded):
        cap = bb.max_ladder_files(recorded)
        assert bb.ladder_cost_findings(["x"] * cap, recorded) == [], (
            "the selection exactly at the bound must be allowed, or the bound is "
            "off by one and the cheap tier is never reachable")
        over = bb.ladder_cost_findings(["x"] * (cap + 1), recorded)
        assert len(over) == 1, f"one file over the bound was not refused: {over}"
        assert "MILESTONE board" in over[0], (
            "the refusal must name the tier that should do the work instead; a "
            "refusal with no route is how an escape gets set on day 1")

    def test_an_absent_ledger_FAILS_OPEN_rather_than_blocking_every_commit(
            self, bb, tmp_path, monkeypatch):
        """A bound that refuses when it cannot measure is worse than no bound."""
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: tmp_path)
        (tmp_path / "hooks").mkdir()
        (tmp_path / "hooks" / "pre-commit").write_text(
            '#!/bin/sh\nGUARDS="a.py"\n', encoding="utf-8")
        assert bb.ladder_seconds_per_file(tmp_path) is None
        assert bb.max_ladder_files(tmp_path) is None
        assert bb.ladder_cost_findings(["x"] * 10_000, tmp_path) == [], (
            "with no ledger the bound must be silent, not absolute")

    def test_the_ladder_script_EXITS_3_when_over_and_the_hook_fails_closed(
            self, recorded, monkeypatch, capsys):
        """The script's own refusal, by running its `main`: exit 3, the reason on stderr,
        and NO path on stdout, or the hook would run part of a set. That the hook then runs
        the full board is driven in `TestTheTierGateDecidesTheBoardsScope`."""
        spec = importlib.util.spec_from_file_location(
            "_ladder_probe",
            REPO / "scripts" / "which_guards_does_this_commit_risk_2026-11-22.py")
        w = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(w)
        many = {f"guard_{n}" for n in range(10_000)}
        monkeypatch.setattr(w, "REPO", recorded)
        monkeypatch.setattr(w, "staged", lambda _r: ["a.py"])
        monkeypatch.setattr(w, "behaviour_changing", lambda paths: paths)
        monkeypatch.setattr(w, "out_of_tree_guards", set)
        monkeypatch.setattr(w, "board_guards", lambda _r: many)
        monkeypatch.setattr(w, "guards_naming", lambda _r, _c: set(many))
        assert w.main(["--paths-only"]) == 3
        out, err = capsys.readouterr()
        assert out == "" and "MILESTONE board" in err, (out[:200], err)
        monkeypatch.setattr(w, "guards_naming", lambda _r, _c: {"guard_7"})
        assert w.main(["--paths-only"]) == 0
        assert capsys.readouterr().out == "guard_7\n"


class TestThePopulationRatchetsBind:
    """P2 and P5 of the development standard, mechanised 2026-12-09.

    Both gaps ended in the same sentence -- nothing REFUSES a new violator --
    and this is the refusal. 2 ratchets, 1 shape: a measured count that may fall
    and may not rise. The ratchet does NOT claim the existing population
    complies; the counts are carried as data so the backlog cannot hide in prose.
    """

    def test_a_globbing_guard_is_detected_and_a_declared_one_is_not(
            self, bb, tmp_path):
        globbing = tmp_path / "g.py"
        globbing.write_text(
            "import pathlib\n"
            "def test_x():\n"
            "    for p in pathlib.Path('bench/tests').rglob('test_*.py'):\n"
            "        assert p\n", encoding="utf-8")
        declared = tmp_path / "d.py"
        declared.write_text(
            "import pathlib\n"
            "SUBJECTS = ('bench/x.py', 'bench/y.py')\n"
            "def test_x():\n"
            "    assert all(pathlib.Path(s) for s in SUBJECTS)\n", encoding="utf-8")
        assert bb.derives_subjects_at_runtime(tmp_path, "g.py") is True
        assert bb.derives_subjects_at_runtime(tmp_path, "d.py") is False, (
            "a guard that DECLARES its subjects must not be counted, or the "
            "ratchet accuses the very shape P2 asks for")

    def test_a_MENTION_of_the_living_record_is_not_a_READ(self, bb, tmp_path):
        """★ THE 6.2x LESSON, PINNED. A substring scan for the same markers
        returned 131 of 373 board files; an AST read-check returns 21. 110 of
        the 131 only MENTIONED a living-record path in a docstring or comment.
        Ratcheting on 131 would have begun accusing correct code.
        """
        mention = tmp_path / "m.py"
        mention.write_text(
            '"""This guard explains that experimental_notes and tickets.jsonl\n'
            'hold the living record, and deliberately reads NEITHER."""\n'
            "def test_x():\n    assert True\n", encoding="utf-8")
        reader = tmp_path / "r.py"
        reader.write_text(
            "import pathlib\n"
            "def test_x():\n"
            "    t = pathlib.Path('experimental_notes/CDSFL_MASTER_TASK_LIST.md')\n"
            "    assert t.read_text()\n", encoding="utf-8")
        assert bb.reads_the_living_record(tmp_path, "m.py") is False, (
            "a docstring mention was counted as a read -- that is the 6.2x "
            "over-count this test exists to stop coming back")
        assert bb.reads_the_living_record(tmp_path, "r.py") is True

    def test_the_live_board_is_AT_or_under_both_ceilings(self, bb):
        board = bb.board_files(REPO)
        runtime = sum(1 for f in board if bb.derives_subjects_at_runtime(REPO, f))
        living = sum(1 for f in board if bb.reads_the_living_record(REPO, f))
        assert runtime <= bb.RUNTIME_SUBJECT_CEILING, (
            f"{runtime} runtime-subject guards against a ceiling of "
            f"{bb.RUNTIME_SUBJECT_CEILING}")
        assert living <= bb.LIVING_RECORD_CEILING, (
            f"{living} living-record guards against a ceiling of "
            f"{bb.LIVING_RECORD_CEILING}")
        assert bb.population_findings(REPO) == []
        ok, why = bb.population_check(REPO)
        assert ok and "ceiling" in why, (ok, why)

    def test_one_over_either_ceiling_REFUSES(self, bb, monkeypatch):
        """DRIVEN against the real board by lowering the ceiling, which is the
        same arithmetic as the population rising and needs no fixture tree."""
        board = bb.board_files(REPO)
        runtime = sum(1 for f in board if bb.derives_subjects_at_runtime(REPO, f))
        living = sum(1 for f in board if bb.reads_the_living_record(REPO, f))
        monkeypatch.setattr(bb, "RUNTIME_SUBJECT_CEILING", runtime - 1)
        found = bb.population_findings(REPO)
        assert any(f.startswith("P2:") for f in found), found
        monkeypatch.setattr(bb, "RUNTIME_SUBJECT_CEILING", runtime)
        monkeypatch.setattr(bb, "LIVING_RECORD_CEILING", living - 1)
        found = bb.population_findings(REPO)
        assert any(f.startswith("P5:") for f in found), found
        ok, _ = bb.population_check(REPO)
        assert not ok, "population_check allowed a commit over the P5 ceiling"

    def test_main_CONSULTS_the_population_check(self, bb, monkeypatch, capsys):
        """`main` is what the hook runs, and it answers what this check answers."""
        monkeypatch.setattr(bb, "check", lambda: (True, "ok"))
        monkeypatch.setattr(bb, "lane_check", lambda: (True, "ok"))
        for ok in (True, False):
            monkeypatch.setattr(bb, "population_check", lambda ok=ok: (ok, "X"))
            assert bb.main([]) == (not ok)
        assert "board budget REFUSES: X" in capsys.readouterr().out


# ===========================================================================
# A PANEL ROUND NEVER GATES A COMMIT -- 2026-12-10, SEAT `fable`
# ===========================================================================
#: ★ HIS RULING, verbatim, 2026-12-10: "The panel should have no impact on a
#: commit. It is purely advisory! You need to fix this!"
#:
#: ★ THE MECHANISM IT CLOSES. 2 board files walked the LIVE `bench/logs/`
#: archive through `scripts/mirror_panel_records_2026-09-11.py::rounds`, so a
#: seat reply landing turned the commit gate red with no source change. A
#: dispatcher that mirrors as it goes would only narrow the window: between the
#: first seat reply and the hand-titled FULL RECORD note the round owes a
#: record that cannot yet exist. Off the commit tiers is the only state in
#: which the frequency is 0 rather than smaller.
#:
#: ★ NOTHING STOPS RUNNING. Both files are in `QUARANTINE`, so
#: `quarantine_findings` already holds them to existing and to being collected
#: by the full collection's glob. This class adds only the half nothing held:
#: that they, and any later file enumerating live rounds, stay OFF the tiers a
#: commit runs.
class TestNoCommitGateFileIsDecidedByThePanelArchive:

    #: The 1 module that enumerates live rounds. Both de-boarded guards say so
    #: in their own `_mirror()` docstring: "The 1 module that decides what a
    #: review round IS and when it ran."
    ENUMERATOR = "mirror_panel_records_2026-09-11.py"
    KNOWN = ("bench/tests/test_panel_records_are_preserved_2026-09-11.py",
             "bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py")

    def _commit_tiers(self, bb):
        return sorted(set(bb.board_files(REPO)) | set(bb.smoke_files(REPO)))

    def test_the_two_known_archive_guards_are_on_no_commit_tier(self, bb):
        on = sorted(set(self.KNOWN) & set(self._commit_tiers(bb)))
        assert on == [], (
            f"{on} decide(s) on the live panel archive and is/are back on a "
            f"commit tier, so dispatching a panel round reddens a commit again")

    def test_they_are_quarantined_not_deleted(self, bb):
        """The other half: off the board by the LANE, which is what keeps them
        existing and collected. Off the board with no lane entry is a removal."""
        missing = sorted(set(self.KNOWN) - set(bb.QUARANTINE))
        assert missing == [], missing
        for rel in self.KNOWN:
            assert (REPO / rel).is_file(), f"{rel} is gone: deleted, not moved"

    def test_no_commit_tier_file_names_the_round_enumerator(self, bb):
        """THE GENERAL FORM, so a 3rd such guard cannot be boarded tomorrow.

        A string constant, read with `ast`, never a substring of the source:
        a comment that merely discusses the script is not a dependency. ITS
        LIMIT, STATED: a file reaching the enumerator through an intermediate
        script is not seen here. Measured 2026-12-10 by moving the day's 2
        rounds out of `bench/logs/` and back: of the 54 board files naming the
        archive in any form, exactly the 2 above changed outcome.
        """
        import ast as _ast
        offenders = []
        for rel in self._commit_tiers(bb):
            p = REPO / rel
            if not p.is_file():
                continue
            if rel.endswith(pathlib.Path(__file__).name):
                continue          # this file names it in order to forbid it
            try:
                tree = _ast.parse(p.read_text(encoding="utf-8", errors="replace"))
            except SyntaxError:
                continue
            if any(isinstance(n, _ast.Constant) and isinstance(n.value, str)
                   and self.ENUMERATOR in n.value
                   and n.value != _ast.get_docstring(tree)
                   for n in _ast.walk(tree)):
                offenders.append(rel)
        assert offenders == [], (
            f"{offenders} name(s) {self.ENUMERATOR} in a string constant and "
            f"run(s) on a commit tier. A file that enumerates live panel rounds "
            f"is decided by the archive, not by the diff: put it in QUARANTINE.")

    def test_a_round_landing_changes_the_enumerators_answer_with_no_source_change(
            self, tmp_path, monkeypatch):
        """CONSTRUCTED GROUND TRUTH, and the anti-vacuity half: the reason the 2
        files are in the lane must stay TRUE. Empty archive -> nothing missing;
        1 seat reply lands -> 1 round missing; mirror runs -> nothing missing.
        3 known answers, built here, compared against no other instrument."""
        import importlib.util as _u
        spec = _u.spec_from_file_location(
            "mirror_under_construction", REPO / "scripts" / self.ENUMERATOR)
        m = _u.module_from_spec(spec)
        spec.loader.exec_module(m)
        src, dst = tmp_path / "bench" / "logs", tmp_path / "evidence"
        src.mkdir(parents=True)
        dst.mkdir()
        monkeypatch.setattr(m, "REPO", tmp_path)
        monkeypatch.setattr(m, "SOURCE", src)
        monkeypatch.setattr(m, "DEST_ROOT", dst)
        assert m.state() == ([], [], []), "an empty archive owes nothing"
        rnd = src / "constructed_round_2026-12-10"
        rnd.mkdir()
        (rnd / "fable.json").write_text('{"reply": "x"}', encoding="utf-8")
        ok, missing, diverged = m.state()
        assert missing == ["constructed_round_2026-12-10"] and not ok, (
            "a seat reply landed and the enumerator did not report the round "
            "unmirrored; if that is now true the lane entries' reason is stale")
        assert m.mirror() == 1
        assert m.state() == (["constructed_round_2026-12-10"], [], [])


#: Support for TestTheCeilingHasAFloor, lifted with the class from the
#: seat's own file so the falsifier is self-contained here.
RUNNER_FOR_FLOOR = REPO / "scripts" / "chunked_suite_2026-11-30.py"


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("chunked_suite_fp", RUNNER_FOR_FLOOR)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ========================================================================
# THE GATE CEILING HAS A FLOOR -- 2026-12-10, seat `fable`, blind round
# ========================================================================
#: Appended to an EXISTING board file, not added as a new one: a new board
#: file costs 16.9 s on every later run for ever. This is the committed
#: falsifier for `gate_ceiling`; without it the floor is an addition no
#: test reaches, which the additive standard forbids.
class TestTheCeilingHasAFloor:
    def test_a_low_snapshot_cannot_lower_the_ceiling_below_the_floor(self, mod):
        # 806.9 MiB is pass 12's derived ceiling, the one that refused a commit
        assert mod.gate_ceiling(806.9, 2075.0) == 2075.0
        assert mod.gate_ceiling(3000.0, 2075.0) == 3000.0

    def test_the_floor_clears_the_heaviest_measured_healthy_file(self, mod):
        assert mod.GATE_CEILING_FLOOR_MIB >= mod.MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB

    def test_his_reserve_is_checked_on_the_stable_base(self, mod):
        assert mod.floor_fits_machine(8192.0, 1700.0, 2075.0)
        assert not mod.floor_fits_machine(8192.0, 8192.0 - 2075.0 - 430.0, 2075.0)

    def test_the_floor_is_his_authorised_value(self, mod):
        """★ ITEM 16, APPLIED 2026-12-13. The floor was 2075.0 = 2.0 x the
        heaviest measured single file. He authorised 4096.0 MiB on 2026-12-10
        and asked for it to be TESTED at this item rather than asserted at the
        one that proposed it, so this pin is that test.

        THE VALUE IS PINNED AND THE DERIVATION IS NOT REMOVED. The default is
        `max(2.0 x footprint, his authorised floor)`, so the measured rule can
        still RAISE the floor if the footprint ever grows past 2048.0 MiB, and
        his ruling sets the value until then.
        """
        assert mod.FOUNDER_AUTHORISED_FLOOR_MIB == 4096.0, (
            f"his authorised floor moved to {mod.FOUNDER_AUTHORISED_FLOOR_MIB}; "
            f"only he may change it, so say where he did")
        assert mod.GATE_CEILING_FLOOR_MIB == 4096.0, (
            f"the live floor is {mod.GATE_CEILING_FLOOR_MIB}, not the authorised "
            f"4096.0; an environment variable may LOWER it, and if that is "
            f"deliberate the run must say so")
        assert mod._DEFAULT_GATE_CEILING_FLOOR_MIB == max(
            2.0 * mod.MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB,
            mod.FOUNDER_AUTHORISED_FLOOR_MIB), (
            "the derived 2.0x rule was dropped rather than kept beside his "
            "value; a removal needs a measurement showing the replacement "
            "dominates, and the rule must still be able to raise the floor")

    def test_the_floor_clears_the_largest_peak_in_the_board_record(self, mod):
        """2 BARS, BOTH COMPUTED. 1846.8 MiB is the largest peak across 80 board
        logs, and 3693.6 is the project's own 2.0x rule applied to it rather
        than to the single heaviest file. The old 2075.0 floor cleared the peak
        by only 1.1236x and did NOT clear the 2.0x rule at all."""
        peak, rule = 1846.8, 3693.6
        assert mod.GATE_CEILING_FLOOR_MIB >= peak
        assert mod.GATE_CEILING_FLOOR_MIB >= rule
        assert 2075.0 < rule, "the superseded floor is below the 2.0x rule, which is why it moved"

    def test_his_reserve_still_fits_beside_the_raised_floor(self, mod):
        """★ THE TRAP. Raising BOTH the floor and his reserve to 4096.0 makes
        `main` refuse to start, so "4 GiB each" means 4 GiB for the work and the
        remainder for him. Driven on the machine's real numbers."""
        hw, wired = mod.machine_mib()
        assert mod.floor_fits_machine(hw, wired), (
            f"the authorised floor {mod.GATE_CEILING_FLOOR_MIB} plus his reserve "
            f"{mod.FOUNDER_RESERVE_MIB} plus wired {wired:.1f} exceeds hw {hw:.1f}")
        assert mod.FOUNDER_RESERVE_MIB < 1000.0, (
            "his reserve has grown; at 4096.0 both it and the floor cannot be "
            "4 GiB and the runner would refuse to start")
        assert not mod.floor_fits_machine(8192.0, 1940.0, 4096.0 + 4096.0)

    def test_the_derived_rule_can_still_raise_the_floor(self, mod):
        """★ THE HOLE A MUTATION FOUND, 2026-12-13. Replacing the derived term
        `2.0 x MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB` with 0.0 left all 8 cases
        GREEN, because while his 4096.0 dominates the derived term is INERT BY
        ARITHMETIC and no test on the VALUE can see it removed.

        SO THIS DRIVES IT INSTEAD OF READING IT. The module is re-executed with
        the footprint raised above 2048.0 MiB, where the derived rule must win.
        A source-text assertion would have been the easy answer and would only
        have proved the module describes itself consistently.
        """
        import importlib.util as _iu, types as _types
        src = RUNNER_FOR_FLOOR.read_text(encoding="utf-8")
        raised = src.replace("MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB = 1037.5",
                             "MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB = 3000.0", 1)
        assert raised != src, "the footprint constant was not found to raise"
        probe = _types.ModuleType("chunked_suite_raisedfootprint")
        probe.__file__ = str(RUNNER_FOR_FLOOR)
        exec(compile(raised, str(RUNNER_FOR_FLOOR), "exec"), probe.__dict__)
        assert probe.MEASURED_HEAVIEST_GROUP_FOOTPRINT_MIB == 3000.0
        assert probe.GATE_CEILING_FLOOR_MIB == 6000.0, (
            f"with the footprint at 3000.0 the derived rule should carry the "
            f"floor to 6000.0, not {probe.GATE_CEILING_FLOOR_MIB}; the 2.0x "
            f"derivation is no longer reaching the default")
        assert probe.FOUNDER_AUTHORISED_FLOOR_MIB == 4096.0, (
            "his authorised value must be unchanged by the footprint")

    def test_the_environment_may_lower_the_floor_and_may_never_raise_it(self, mod):
        """DRIVEN BOTH WAYS by re-importing under a set variable, because the
        clamp is evaluated at import and a test on the constant cannot see it."""
        import importlib.util as _iu, os as _os
        def _reload(val):
            _os.environ["CDSFL_GATE_CEILING_FLOOR"] = val
            try:
                sp = _iu.spec_from_file_location("chunked_suite_floorprobe",
                                                 RUNNER_FOR_FLOOR)
                mm = _iu.module_from_spec(sp)
                sp.loader.exec_module(mm)
                return mm.GATE_CEILING_FLOOR_MIB
            finally:
                _os.environ.pop("CDSFL_GATE_CEILING_FLOOR", None)
        assert _reload("9000.0") == 4096.0, "a raised floor was not clamped"
        assert _reload("1500.0") == 1500.0, "a lowered floor was not honoured"

    def test_main_reaches_the_floor_and_the_reserve_check(self):
        """An addition nothing reaches is not additive: `main` must call both."""
        tree = ast.parse(RUNNER_FOR_FLOOR.read_text())
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        called = {n.func.id for n in ast.walk(main)
                  if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        assert {"gate_ceiling", "floor_fits_machine"} <= called, called


#: Module-level support for the instrument classes, lifted with them.
#: ★ THE DARWIN SKIP IS SCOPED TO THE 2 INSTRUMENT CLASSES, NOT TO THIS FILE.
#: Lifted from the seat's own file it was `pytestmark`, which applies to the
#: WHOLE module -- and this module's other 119 tests are about board ceilings
#: and the quarantine lane, nothing platform-specific. Module-scoped it would
#: have skipped every one of them on any non-Darwin machine, silently, and
#: INERT HERE because this machine IS Darwin. Caught by following the edit.
_DARWIN_ONLY = pytest.mark.skipif(sys.platform != "darwin",
                                  reason="ri_phys_footprint is a Darwin ledger")

_LEADER = textwrap.dedent("""
    import subprocess, sys, time
    ps = [subprocess.Popen([sys.executable, "-c", sys.argv[1], *sys.argv[2:5]],
                           stdout=subprocess.PIPE) for _ in range(int(sys.argv[5]))]
    [p.stdout.readline() for p in ps]
    print("all", flush=True); time.sleep(300)
""")

def _group_footprint(mod, mode, k, n, path):
    lead = subprocess.Popen([sys.executable, "-c", _LEADER, _CHILD, mode, str(n),
                             str(path), str(k)],
                            stdout=subprocess.PIPE, start_new_session=True)
    try:
        lead.stdout.readline()
        time.sleep(0.5)
        return mod.group_footprint_mib(os.getpgid(lead.pid))
    finally:
        os.killpg(os.getpgid(lead.pid), signal.SIGKILL)
        lead.wait()


# ========================================================================
# THE WATCHDOG READS COMMITMENT, NOT RSS -- 2026-12-10, seat `fable`
# ========================================================================
#: Landed with the instrument (fix 3), not with the floor (fix 2): these
#: classes reference group_demand_mib, which did not exist until now.
#: Appended to an EXISTING board file so no new board file is created.
HOLD = 100
_CHILD = textwrap.dedent("""
    import mmap, os, sys, time
    mode, n, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    if mode == "anon":
        hold = [os.urandom(1 << 20) for _ in range(n)]
    elif mode == "shared":
        f = open(path, "rb"); m = mmap.mmap(f.fileno(), 0, prot=mmap.PROT_READ)
        s = sum(m[i] for i in range(0, len(m), 4096))
    print("ready", flush=True); time.sleep(300)
""")


@_DARWIN_ONLY
class TestTheInstrumentMeetsAConstructedAnswer:
    def test_private_memory_held_by_children_is_counted_in_full(self, mod, tmp_path):
        """2 children hold 100 MiB each more than 2 bare children: truth 200."""
        bare = _group_footprint(mod, "anon", 2, 0, tmp_path)
        held = _group_footprint(mod, "anon", 2, HOLD, tmp_path)
        assert bare is not None and held is not None, "no instrument on Darwin"
        got = held - bare
        assert abs(got - 2 * HOLD) <= 0.10 * 2 * HOLD, (
            f"children hold {2 * HOLD} MiB of private memory and the group "
            f"footprint moved by {got:.1f} MiB")

    def test_one_file_mapped_by_every_child_is_not_charged_per_child(self, mod, tmp_path):
        """3 children map the SAME 100 MiB file: truth per child is 0, not 100."""
        f = tmp_path / "shared.bin"
        f.write_bytes(os.urandom(HOLD << 20))
        bare = _group_footprint(mod, "anon", 3, 0, f)
        shared = _group_footprint(mod, "shared", 3, HOLD, f)
        assert abs(shared - bare) <= 0.10 * HOLD, (
            f"a shared read-only mapping moved the group footprint by "
            f"{shared - bare:.1f} MiB; it is being charged to its mappers")

    def test_no_instrument_is_none_and_not_zero(self, mod):
        """A group that does not exist must not read as a group using 0 MiB."""
        assert mod.group_footprint_mib(2 ** 30) is None


@_DARWIN_ONLY
class TestTheWatchdogDecidesOnIt:
    def _run(self, mod, tmp_path, cap):
        t = tmp_path / "test_child_holds.py"
        t.write_text(textwrap.dedent(f"""
            import subprocess, sys
            def test_a_child_holds_memory():
                subprocess.run([sys.executable, "-c",
                    "import os,time; h=[os.urandom(1<<20) for _ in range({3 * HOLD})]; time.sleep(4)"],
                    check=True)
        """))
        return mod.run_files([str(t)], cap, 120.0)

    def test_run_files_names_the_instrument_it_decided_on(self, mod, tmp_path):
        res = self._run(mod, tmp_path, 100000.0)
        assert res["instrument"] == "ri_phys_footprint", res.get("instrument")
        assert res["watched_max_mib"] >= 0.9 * 3 * HOLD, (
            f"a child held {3 * HOLD} MiB and the watchdog's maximum was "
            f"{res['watched_max_mib']:.1f} MiB: it is blind to that child")

    def test_a_child_over_the_ceiling_is_killed(self, mod, tmp_path):
        res = self._run(mod, tmp_path, 2.0 * HOLD)
        assert res["breached"], (
            f"a child held {3 * HOLD} MiB against a {2 * HOLD} MiB ceiling and "
            f"was not killed; watched {res['watched_max_mib']:.1f} MiB")

    # ====================================================================
    # F2' -- THE DECISION FOLLOWS THE INSTRUMENT IT NAMES, 2026-12-10
    # ====================================================================
    #: WHY THESE 2 EXIST AND THE 2 ABOVE ARE NOT ENOUGH. The reversion that
    #: makes the loop decide on `group_rss_mib` while still REPORTING
    #: "ri_phys_footprint" was driven on 2026-12-10: 1 of the 2 tests above
    #: went red and 1 stayed green. The red one caught it only by MAGNITUDE --
    #: summed rss read 182.6 MiB for a child holding 300 MiB, under the 270 MiB
    #: floor that test asserts -- so the discrimination rests on the compressor
    #: happening to hide enough of that child. These 2 make the 2 instruments
    #: DISAGREE BY CONSTRUCTION and assert which one the kill decision obeyed,
    #: so no accident of magnitude can carry it.
    #:
    #: AND THE SECOND ONE REACHES THE RETAINED FALLBACK THROUGH THE DECIDING
    #: PATH. `group_rss_mib` is kept so a host without libproc is watched
    #: exactly as before, but before this test 0 tests drove it from inside
    #: `run_files` -- a retained branch no test reaches is the additive
    #: standard's symmetric failure, arriving on the fallback rather than on
    #: the feature.
    def _trivial(self, tmp_path):
        t = tmp_path / "test_trivial_for_the_decision.py"
        t.write_text("def test_nothing():\n    assert True\n")
        return str(t)

    def test_the_decision_obeys_footprint_when_the_2_instruments_disagree(
            self, mod, tmp_path, monkeypatch):
        """Footprint says 10 MiB, rss says 1 TiB, ceiling 1000 MiB: no kill."""
        monkeypatch.setattr(mod, "group_footprint_mib", lambda pgid: 10.0)
        monkeypatch.setattr(mod, "group_rss_mib", lambda pgid: 1048576.0)
        res = mod.run_files([self._trivial(tmp_path)], 1000.0, 120.0)
        assert res["instrument"] == "ri_phys_footprint", res.get("instrument")
        assert not res["breached"], (
            "footprint read 10.0 MiB against a 1000.0 MiB ceiling and the run "
            f"was killed anyway: the decision read {res['watched_max_mib']:.1f} "
            "MiB, which is the rss figure, not the one it names")
        assert res["watched_max_mib"] == 10.0, res["watched_max_mib"]

    def test_the_rss_fallback_still_DECIDES_where_libproc_cannot_be_read(
            self, mod, tmp_path, monkeypatch):
        """No footprint available: rss must decide, and must say it did."""
        monkeypatch.setattr(mod, "group_footprint_mib", lambda pgid: None)
        monkeypatch.setattr(mod, "group_rss_mib", lambda pgid: 5000.0)
        res = mod.run_files([self._trivial(tmp_path)], 1000.0, 120.0)
        assert res["instrument"] == "ps rss", res.get("instrument")
        assert res["breached"], (
            "libproc was unreadable and summed rss read 5000.0 MiB against a "
            "1000.0 MiB ceiling, yet nothing was killed: the fallback is not "
            "reaching the decision")


# ========================================================================
# ITEM 19 -- A PROGRAM THAT LEAVES THE CHUNK'S GROUP, 2026-12-23
# ========================================================================
#: The watchdog read 1 process group and killed 1 process group, so a program a
#: test started in a session of its own was in neither sum and outlived the
#: kill: `fable` measured 207.9 MiB held and 8.8 MiB read. Each of the 2 shapes
#: below is visible to exactly 1 of the 2 routes that look outside the group: a
#: scrubbed environment leaves only parentage, and a parent that has gone leaves
#: only the token. So dropping either route turns 1 shape red.
@_DARWIN_ONLY
class TestAProgramThatLeavesTheGroupIsStillWatched:
    _SHAPES = {
        "its environment is scrubbed": """
            def test_it(tmp_path):
                p = subprocess.Popen(LEAF, start_new_session=True, env={})
                time.sleep(SECONDS)
        """,
        "its parent has gone": """
            def test_it(tmp_path):
                subprocess.run([sys.executable, "-c",
                    "import subprocess,sys; subprocess.Popen(%r, start_new_session=True)" % (LEAF,)],
                    check=True)
                time.sleep(SECONDS)
        """,
    }

    def _chunk(self, mod, tmp_path, shape, hold, seconds, cap):
        """Run 1 real chunk whose test starts a leaf that writes down its pid."""
        pidfile = tmp_path / "leaf.pid"
        leaf = [sys.executable, "-c",
                f"import os,time; open({str(pidfile)!r},'w').write(str(os.getpid())); "
                f"h=[os.urandom(1<<20) for _ in range({hold})]; time.sleep(60)"]
        t = tmp_path / "test_leaves_the_group.py"
        t.write_text(f"import subprocess, sys, time\nLEAF = {leaf!r}\n"
                     f"SECONDS = {seconds}\n" + textwrap.dedent(self._SHAPES[shape]))
        try:
            res = mod.run_files([str(t)], cap, 60.0)
            leaf_pid = int(pidfile.read_text())
            return res, leaf_pid, leaf_pid in mod.process_table()
        finally:
            if pidfile.is_file():
                try:
                    os.kill(int(pidfile.read_text()), signal.SIGKILL)
                except ProcessLookupError:
                    pass

    @pytest.mark.parametrize("shape", sorted(_SHAPES))
    def test_its_memory_counts_and_the_kill_reaches_it(self, mod, tmp_path, shape):
        res, _, alive = self._chunk(mod, tmp_path, shape, 2 * HOLD, 20, 1.5 * HOLD)
        assert res["breached"], (
            f"a program outside the chunk's group held {2 * HOLD} MiB against a "
            f"{1.5 * HOLD:.0f} MiB ceiling and nothing fired; the watchdog saw "
            f"{res['watched_max_mib']:.1f} MiB")
        assert not alive, "the chunk was killed and the program it started was not"

    @pytest.mark.parametrize("shape", sorted(_SHAPES))
    def test_a_GREEN_chunk_leaves_nothing_running_and_says_so(self, mod, tmp_path, shape):
        res, leaf_pid, alive = self._chunk(mod, tmp_path, shape, 0, 1.5, 100000.0)
        assert res["rc"] == 0 and not res["breached"], res["out"][-400:]
        assert not alive, "a passing chunk left a program running behind it"
        assert leaf_pid in res["left_behind"], (
            f"the leftover was stopped without being reported: {res['left_behind']}")

    def test_a_chunk_inside_a_chunk_keeps_the_outer_ones_token(self, mod, tmp_path, monkeypatch):
        """Board tests call `run_files`; the outer chunk must still know its own."""
        monkeypatch.setenv(mod.CHUNK_TOKEN_VAR, "outer-chunk")
        t = tmp_path / "test_nested.py"
        t.write_text("import os\ndef test_it():\n    outer, _, inner = "
                     f"os.environ[{mod.CHUNK_TOKEN_VAR!r}].partition(':')\n"
                     "    assert outer == 'outer-chunk' and inner\n")
        res = mod.run_files([str(t)], 100000.0, 60.0)
        assert res["rc"] == 0, res["out"][-400:]

    def test_a_program_the_chunk_did_not_start_is_never_touched(self, mod, tmp_path):
        """The kill follows identity, so his own programs cannot be hit."""
        other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"],
                                 start_new_session=True)
        try:
            res, _, _ = self._chunk(mod, tmp_path, "its parent has gone", 0, 1.5, 100000.0)
            assert other.pid not in res["left_behind"]
            assert other.poll() is None, "a program this chunk never started was stopped"
        finally:
            other.kill()
            other.wait()


# ========================================================================
# F3 -- THE POST-HOC PEAK USES BOTH FIELDS, 2026-12-10
# ========================================================================
#: WHY THIS IS NOT MERELY A LABEL, which is how F3 was written.
#: `/usr/bin/time -l` prints 2 memory lines and the runner captured only 1.
#: Measured by `scripts/which_peak_field_sees_the_children_2026-12-10.py` over
#: 4 runs: a child holding 600 MiB moved `peak memory footprint` by -0.14 to
#: +0.19 MiB -- a share of the allocation between -0.000234 and +0.000313 --
#: while `maximum resident set size` moved by +197.3 to +490.3 MiB. 151 of 373
#: board files spawn subprocesses, 0.404826, Wilson [0.356227, 0.455365].
#:
#: AND NEITHER FIELD DOMINATES, so `max` is taken rather than a swap: this
#: repository holds a committed case at
#: `scripts/which_of_his_routing_clauses_are_unbuilt_2026-11-10.py:118-119`
#: with footprint 7566.7 MiB against max rss 1992.6 MiB, 3.7974x the other way.
#: z3 returns `unsat` for a breach the old field saw and the new one misses,
#: `unsat` for a warning where neither field exceeds, and `sat` for a
#: CHILD-ONLY breach the old field could not see -- which is the closed gap.
@_DARWIN_ONLY
class TestThePostHocPeakSeesChildren:
    def test_the_max_rss_pattern_matches_real_time_output(self, mod):
        """Driven against real `/usr/bin/time -l` output, never assumed."""
        r = subprocess.run(["/usr/bin/time", "-l", sys.executable, "-c",
                            "pass"], capture_output=True, text=True)
        assert mod.MAXRSS.search(r.stderr), (
            "the maximum-resident-set-size pattern does not match this "
            f"platform's /usr/bin/time -l output: {r.stderr[-300:]!r}")
        assert mod.PEAK.search(r.stderr), "the footprint pattern stopped matching"

    def test_run_files_reports_both_fields_and_their_max(self, mod, tmp_path):
        t = tmp_path / "test_trivial_for_peak.py"
        t.write_text("def test_nothing():\n    assert True\n")
        res = mod.run_files([str(t)], 100000.0, 120.0)
        for k in ("peak_mib", "peak_children_mib", "peak_demand_mib"):
            assert k in res, f"{k} absent from run_files: {sorted(res)}"
        assert res["peak_demand_mib"] == max(res["peak_mib"],
                                             res["peak_children_mib"]), (
            f"the demand figure {res['peak_demand_mib']} is not the max of "
            f"parent {res['peak_mib']} and children {res['peak_children_mib']}")
        assert res["peak_children_mib"] > 0.0, (
            "max rss came back 0.0, so the new field is reaching nothing")

    def test_the_demand_figure_follows_the_children_when_they_dominate(self, mod):
        """The whole point: a child-held peak must drive the shrink."""
        got = mod.peak_demand({"peak_mib": 8.8, "peak_children_mib": 508.0,
                               "peak_demand_mib": 508.0})
        assert got == 508.0, (
            f"a child held 508.0 MiB against a parent footprint of 8.8 MiB and "
            f"the post-hoc figure came back {got}: it is still parent-only")

    def test_a_stale_double_carrying_only_peak_mib_still_works(self, mod):
        """The committed doubles supply 1 key; demanding 3 would break them."""
        assert mod.peak_demand({"rc": 0, "out": "", "peak_mib": 40.0}) == 40.0

    def test_the_demand_figure_is_never_below_the_old_one(self, mod):
        """Non-weakening, driven over cases rather than argued."""
        for pa, pb in ((0.0, 0.0), (40.0, 0.0), (8.8, 508.0),
                       (7566.7, 1992.6), (1536.0, 1536.0)):
            res = {"peak_mib": pa, "peak_children_mib": pb,
                   "peak_demand_mib": max(pa, pb)}
            assert mod.peak_demand(res) >= pa, (pa, pb)

    def test_a_larger_peak_never_returns_a_larger_chunk(self, mod):
        """The shrink is non-increasing in peak: SymPy gives -cap*n/peak**2."""
        prev = None
        for pk in (100.0, 400.0, 508.0, 1536.0, 7566.7):
            got = mod.chunk_size_for_peak(12, pk, 400.0)
            if prev is not None:
                assert got <= prev, f"peak {pk} returned {got} after {prev}"
            prev = got

    #: What only a child held, and no machine's ceiling is this high.
    CHILD_HELD = {**GREEN, "peak_mib": 8.8, "peak_children_mib": 5e6, "peak_demand_mib": 5e6}

    @needs_vm_stat
    def test_main_ACTUALLY_CONSULTS_the_demand_figure(self, tmp_path, monkeypatch):
        """The largest peak that the run names at its end is the child's. Until 2026-12-24
        this asked only whether `main` calls `peak_demand` ANYWHERE."""
        ran = drive(tmp_path, monkeypatch, reports=self.CHILD_HELD)
        assert "MAX peak across chunks: 5000000.0 MiB" in ran.out, ran.out[-900:]

    def test_the_parent_only_field_is_NEVER_COMPARED_TO_THE_CEILING(self):
        """★ THE TEST ABOVE HAS A HOLE AND A REVERSION FOUND IT, 2026-12-10.

        Driving `_demand = peak_demand(res)` back to `float(res["peak_mib"])`
        left the sibling test GREEN, because `peak_demand` is ALSO called at
        `peaks.append(peak_demand(res))` -- so a membership check on main()'s
        called names is satisfied by a DIFFERENT call site than the one it was
        written to protect. That is this project's own
        `a substring is not a call`, arriving inside a guard rather than inside
        product code.

        This one targets the reversion directly: no comparison anywhere in
        main() may put the PARENT-ONLY field against the ceiling.
        """
        tree = ast.parse(RUNNER_FOR_FLOOR.read_text(encoding="utf-8"))
        main = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        offenders = []
        for node in ast.walk(main):
            if not isinstance(node, ast.Compare):
                continue
            for side in [node.left, *node.comparators]:
                if (isinstance(side, ast.Subscript)
                        and isinstance(side.value, ast.Name)
                        and isinstance(side.slice, ast.Constant)
                        and side.slice.value == "peak_mib"):
                    offenders.append(getattr(node, "lineno", -1))
        assert not offenders, (
            f"main() compares the parent-only peak_mib at line(s) {offenders}; "
            f"a child-held peak is invisible to that field, which is the whole "
            f"defect F3 closes")

    def test_the_breach_DECISION_sees_a_child_held_peak(self, mod):
        """★ THE TEST THAT CAUGHT THE REVERSION WHEN THE 2 ABOVE DID NOT. Both only
        read the program then, and stayed GREEN when the deciding line was driven back
        to the parent-only field, so the decision was extracted into
        `breach_report` to make it drivable. This is `a seam makes an unrunnable
        test runnable` applied to a guard that could not reach its subject.
        """
        over, demand, smaller, source = mod.breach_report(
            {"peak_mib": 8.8, "peak_children_mib": 508.0,
             "peak_demand_mib": 508.0}, 400.0, 12)
        assert over, (
            "a child held 508.0 MiB against a 400.0 MiB ceiling and the "
            "post-hoc check did not flag it: it is still parent-only")
        assert demand == 508.0, demand
        assert smaller < 12, f"the suggested chunk size did not shrink: {smaller}"
        assert "children" in source, source

    def test_the_breach_DECISION_still_sees_a_parent_held_peak(self, mod):
        """The other direction, so the repair cannot trade 1 blindness for another."""
        over, demand, _s, source = mod.breach_report(
            {"peak_mib": 7566.7, "peak_children_mib": 1992.6,
             "peak_demand_mib": 7566.7}, 2075.0, 12)
        assert over and demand == 7566.7, (over, demand)
        assert "parent" in source, source

    def test_the_breach_DECISION_is_quiet_below_the_ceiling(self, mod):
        """It must not become an alarm that always fires."""
        over, demand, smaller, source = mod.breach_report(
            {"peak_mib": 40.0, "peak_children_mib": 90.0,
             "peak_demand_mib": 90.0}, 400.0, 12)
        assert not over and source == "" and smaller == 12, (over, source, smaller)

    @needs_vm_stat
    def test_main_CONSULTS_the_seam(self, tmp_path, monkeypatch):
        """Each chunk that went over says so, and a chunk that did not says nothing."""
        over = drive(tmp_path, monkeypatch, reports=self.CHILD_HELD).out
        assert over.count("PEAK 5000000.0 MiB EXCEEDED THE CEILING") == 2, over[-900:]
        assert over.count("from the max rss including children") == 2, over[-900:]
        assert "EXCEEDED THE CEILING" not in drive(tmp_path, monkeypatch).out


# ===========================================================================
# THE BOARD'S OWN RECORD, AND THE 2 ROUTES TO A START -- 2026-12-23
# ===========================================================================
def _tiny_project(tmp_path):
    """A real git repository holding the REAL runner, recorder and budget module, and
    a board of 2 tests. `test_b` fails while `.cdsfl_tmp/break` exists, which is a path
    the content digest leaves out: the only way to get red and green on the SAME files.
    """
    import shutil
    import site
    r = tmp_path / "tiny"
    for d in ("scripts", "bench/tests", "hooks", ".cdsfl_tmp"):
        (r / d).mkdir(parents=True)
    for rel in ("scripts/chunked_suite_2026-11-30.py", "scripts/suite_record.py",
                "scripts/_cli_help.py", "bench/board_budget.py"):
        shutil.copy(REPO / rel, r / rel)
    names = ["bench/tests/test_a.py", "bench/tests/test_b.py"]
    (r / "hooks" / "pre-commit").write_text(
        f'#!/bin/sh\nGUARDS="{" ".join(names)}"\n', encoding="utf-8")
    (r / names[0]).write_text("def test_a():\n    assert True\n", encoding="utf-8")
    (r / names[1]).write_text(
        "import pathlib\n\n\ndef test_b():\n"
        "    assert not pathlib.Path('.cdsfl_tmp/break').exists()\n", encoding="utf-8")
    (r / ".gitignore").write_text(".cdsfl_tmp/\n__pycache__/\n", encoding="utf-8")
    listing = tmp_path / "board.txt"
    listing.write_text("\n".join(names) + "\n", encoding="utf-8")
    logs = tmp_path / "chunk_logs"
    logs.mkdir()

    def git(*a):
        p = subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                            "-c", "commit.gpgsign=false", *a], cwd=r,
                           capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        return p.stdout

    git("init", "-q")
    git("add", "-A")
    git("commit", "-qm", "base")

    def run(**extra):
        """1 leg of the board. HOME is moved so the leg cannot read this machine's
        memory folder, which is part of the source digest."""
        env = {k: v for k, v in os.environ.items() if not k.startswith("CDSFL_")}
        env.update({"CDSFL_CHUNK": "1", "CDSFL_CHUNK_STOP_ON_FAIL": "1",
                    "CDSFL_CHUNK_START": "1", "CDSFL_CHUNK_FILES": str(listing),
                    "CDSFL_CHUNK_LOGDIR": str(logs), "HOME": str(tmp_path),
                    "PYTHONUSERBASE": site.getuserbase(), **extra})
        return subprocess.run(
            [sys.executable, "scripts/chunked_suite_2026-11-30.py"], cwd=r, env=env,
            capture_output=True, text=True, timeout=300)

    def load():
        sp = importlib.util.spec_from_file_location(
            "_bb_tiny", r / "bench" / "board_budget.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m
    return r, git, run, load, listing


_needs_vm_stat = pytest.mark.skipif(not __import__("shutil").which("vm_stat"),
                                    reason="the runner reads memory through vm_stat")


class TestTheBoardLeavesItsOwnRecord:
    """Until 2026-12-23 a green board left nothing a start check could read, so every
    experiment asked for a full-suite record. The runner now leaves the board's own."""

    @_needs_vm_stat
    def test_the_real_runner_writes_it_and_the_reader_judges_it(self, tmp_path):
        r, git, run, load, _ = _tiny_project(tmp_path)
        bb = load()

        done = run()
        assert done.returncode == 0, done.stdout[-1500:] + done.stderr[-500:]
        assert bb.board_record_state()[0], bb.board_record_state()
        assert not (r / "resources").exists(), "a board run wrote a SUITE record"

        #: THE COMMIT CARRIES THE SAME CONTENT, so it must not cost another board.
        (r / "bench" / "tests" / "test_a.py").write_text(
            "def test_a():\n    assert 1\n", encoding="utf-8")
        ok, why = bb.board_record_state()
        assert not ok and "different files" in why, why
        assert run().returncode == 0
        git("commit", "-qam", "land it")
        assert bb.board_record_state()[0], bb.board_record_state()

        #: RED ON THE SAME FILES REPLACES THE GREEN, and re-running a chunk that was
        #: never in question does not bring the green back.
        (r / ".cdsfl_tmp" / "break").write_text("", encoding="utf-8")
        assert run().returncode != 0
        ok, why = bb.board_record_state()
        assert not ok and "not green" in why, why
        run(CDSFL_CHUNK_ONLY="1")
        ok, why = bb.board_record_state()
        assert not ok and "not green" in why, why

    @_needs_vm_stat
    def test_it_is_green_once_every_chunk_passed_SINCE_the_last_fix(self, tmp_path):
        """★ HIS PROTOCOL, AND NO RESTART. His words, 2026-12-23: "A green board is a
        green board, surely?" It is, when every chunk passed on the files as they now
        stand. So: pause, fix, re-check that chunk alone, carry on. `auto` runs only
        what has not passed since the fix, and the record is red until all of it has.
        """
        r, _git, run, load, _ = _tiny_project(tmp_path)
        bb = load()
        b = r / "bench" / "tests" / "test_b.py"
        good = b.read_text(encoding="utf-8")

        b.write_text("def test_b():\n    assert False\n", encoding="utf-8")
        assert "PAUSED AT CHUNK 2" in run().stdout
        assert not bb.board_record_state()[0]

        b.write_text(good, encoding="utf-8")                      # the fix
        alone = run(CDSFL_CHUNK_ONLY="2")                         # that chunk, alone
        assert "only part of the board ran" in alone.stdout, alone.stdout[-1500:]
        assert not bb.board_record_state()[0], (
            "chunk 1 last passed on the files as they were BEFORE the fix, and the "
            "board was called green without it")

        last = run(CDSFL_CHUNK_START="auto")                      # carry on
        assert last.returncode == 0, last.stdout[-1500:]
        assert "Order: 1 " in last.stderr, last.stderr[-600:]
        assert "chunk   2/2" not in last.stdout, "a chunk ran twice on the same files"
        assert bb.board_record_state()[0], bb.board_record_state()
        assert "2 passed" in last.stdout, "the counts are not the whole board's"

        #: AND ASKED AGAIN, IT OWES NOTHING: 0 chunks run, still green.
        again = run(CDSFL_CHUNK_START="auto")
        assert again.returncode == 0 and "chunk   " not in again.stdout, (
            again.stdout[-1500:])
        assert bb.board_record_state()[0], bb.board_record_state()

    @_needs_vm_stat
    def test_a_list_that_is_not_the_whole_board_leaves_none(self, tmp_path):
        r, _git, run, _load, listing = _tiny_project(tmp_path)
        listing.write_text("bench/tests/test_a.py\n", encoding="utf-8")
        done = run()
        assert done.returncode == 0, done.stdout[-1500:]
        assert "not the whole board" in done.stdout, done.stdout[-1500:]
        assert not (r / ".cdsfl_tmp" / "board_record.json").exists()

    @pytest.mark.parametrize("change, told", [
        ({"exit_code": 1, "failed": 2}, "not green"),
        ({"passed": 0}, "0 tests passed"),
        ({"harness": "0" * 64}, "different files"),
        ({"files": ["bench/tests/test_a.py"]}, "misses 1 of 2"),
        (None, "unreadable"),
    ])
    def test_every_way_a_record_can_fall_short_refuses(self, tmp_path, change, told):
        import json
        _r, _git, _run, load, _ = _tiny_project(tmp_path)
        bb = load()
        assert "no board record" in bb.board_record_state()[1]
        good = bb.record_board(bb.board_files(), passed=2, failed=0, exit_code=0)
        assert bb.board_record_state()[0], "the control: an unspoiled record is accepted"
        bb.BOARD_RECORD.write_text(
            "{" if change is None else json.dumps({**good, **change}), encoding="utf-8")
        ok, why = bb.board_record_state()
        assert not ok and told in why, why

    def test_a_write_that_fails_does_not_leave_the_old_green_standing(self, tmp_path):
        r, _git, _run, load, _ = _tiny_project(tmp_path)
        bb = load()
        bb.record_board(bb.board_files(), passed=2, failed=0, exit_code=0)
        (r / ".git").rename(r / "git_gone")
        with pytest.raises(RuntimeError, match="could not list the files"):
            bb.record_board(bb.board_files(), passed=1, failed=1, exit_code=1)
        assert not bb.BOARD_RECORD.exists()


class TestTheContentDigestNamesWhatAnExperimentRunsOn:

    def test_it_moves_on_every_change_that_matters_and_on_no_other(self, tmp_path):
        r, git, _run, load, _ = _tiny_project(tmp_path)
        bb = load()
        base = bb.harness_digest()
        a = r / "bench" / "tests" / "test_a.py"
        for rel in ("experimental_notes/n.md", "docs/d.md", "resources/s.json",
                    "bench/logs/run/r_report.json", "bench/state/memory.json",
                    "bench/fingerprints/f.json", "bench/tickets/t.jsonl",
                    ".cdsfl_tmp/x"):
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text("written by or about a run", encoding="utf-8")
        assert bb.harness_digest() == base, "a run's own output cancelled its release"
        git("add", "-A")
        git("commit", "-qm", "only notes")
        assert bb.harness_digest() == base, "a commit that changed no code moved it"

        text = a.read_text(encoding="utf-8")
        seen = {base}
        a.write_text(text + "# edited\n", encoding="utf-8")
        seen.add(bb.harness_digest())
        a.write_text(text, encoding="utf-8")
        assert bb.harness_digest() == base, "putting the file back did not restore it"
        (r / "bench" / "new.py").write_text("x = 1\n", encoding="utf-8")
        seen.add(bb.harness_digest())
        (r / "bench" / "new.py").unlink()
        a.chmod(0o755)
        seen.add(bb.harness_digest())
        a.chmod(0o644)
        a.unlink()
        seen.add(bb.harness_digest())
        assert len(seen) == 5, "an edit, a new file, a mode or a deletion was invisible"

    def test_without_git_there_is_no_answer(self, bb, tmp_path):
        assert bb.harness_digest(tmp_path) is None


class TestTheLaneRecordIsMatchedOnContentWhenItNamesIt:

    def test_it_survives_its_own_commit_and_dies_on_a_later_edit(self, tmp_path):
        """The commit rule had both backwards: it refused a lane that had just passed
        once its work was committed, and accepted 1 recorded clean after a later edit."""
        r, git, _run, load, _ = _tiny_project(tmp_path)
        bb = load()
        bb.QUARANTINE = {"bench/tests/test_a.py": "a lane of 1 for this test"}
        (r / "bench" / "work.py").write_text("x = 1\n", encoding="utf-8")
        assert bb.record_lane()["tree_clean"] is False
        assert bb.lane_record_state()[0], bb.lane_record_state()
        git("add", "-A")
        git("commit", "-qm", "the work itself")
        assert bb.lane_record_state()[0], bb.lane_record_state()
        (r / "bench" / "work.py").write_text("x = 2\n", encoding="utf-8")
        ok, why = bb.lane_record_state()
        assert not ok and "different files" in why, why

    def test_an_edit_WHILE_the_lane_runs_is_not_certified(self, tmp_path):
        r, _git, _run, load, _ = _tiny_project(tmp_path)
        (r / "bench" / "tests" / "test_a.py").write_text(
            "import pathlib\n\n\ndef test_a():\n"
            "    pathlib.Path('bench/made_during_the_run.py').write_text('x = 1')\n",
            encoding="utf-8")
        bb = load()
        bb.QUARANTINE = {"bench/tests/test_a.py": "a lane of 1 for this test"}
        assert bb.record_lane()["exit_code"] == 0
        assert not bb.lane_record_state()[0]

    def test_the_flag_is_heard_from_a_real_COMMAND_LINE(self, tmp_path):
        """★ It was tested by calling `main([...])`, and from a shell it did nothing:
        the arguments were read after the flag was looked for. The 13 lane files are
        absent from this small project, so the run is instant and red; what is proven is
        that the command reaches the writer and passes its verdict on."""
        r, *_ = _tiny_project(tmp_path)
        p = subprocess.run([sys.executable, "bench/board_budget.py", "--record-lane"],
                           cwd=r, capture_output=True, text=True, timeout=120)
        assert "lane recorded: exit" in p.stdout, p.stdout + p.stderr
        assert p.returncode == 1
        assert (r / "resources" / "lane_record.json").is_file()


class TestTheTwoRoutesToAStart:
    """`suite_record.validity_refusal`, the 1 question every experiment start asks."""

    def _rule(self, state, *, aged=True, suite_ok=False, pair_ok=False):
        import types
        sp = importlib.util.spec_from_file_location(
            "_sr_routes", REPO / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(sr)
        sr.validity_state = lambda: (state, "a stand-in record")
        sr.in_severed_copy = lambda: False
        sr.tested_files_changed_since_the_suite = lambda exclude: aged
        sr._board_budget = lambda: types.SimpleNamespace(
            HARNESS_EXCLUDE=(),
            launch_precondition=lambda state_reader: (suite_ok, "suite route"),
            board_and_lane_state=lambda: (pair_ok, "pair route"))
        return sr.validity_refusal()

    @pytest.mark.parametrize("state, facts", [
        ("GREEN", dict(suite_ok=True, aged=False)),
        ("GREEN", dict(suite_ok=True, pair_ok=True)),
        ("GREEN", dict(pair_ok=True)),
        ("MISSING", dict(pair_ok=True)),
        ("RED", dict(pair_ok=True)),
    ])
    def test_either_complete_route_is_enough(self, state, facts):
        assert self._rule(state, **facts) is None

    @pytest.mark.parametrize("state, facts", [
        ("GREEN", {}), ("MISSING", {}), ("RED", {}), ("UNREADABLE", {}),
        ("RED", dict(aged=False)),
        #: a full suite that FAILED ON THESE FILES holds the board and the lane and
        #: more, so 2 smaller greens do not answer it
        ("RED", dict(aged=False, pair_ok=True)),
        ("UNREADABLE", dict(pair_ok=True)),
        #: the suite route is only ever opened by a GREEN suite record
        ("RED", dict(suite_ok=True, aged=False)), ("MISSING", dict(suite_ok=True, aged=False)),
        #: and only by one about the files here now, with its slow files covered
        ("GREEN", dict(suite_ok=True)), ("GREEN", dict(aged=False)),
    ])
    def test_anything_less_refuses(self, state, facts):
        why = self._rule(state, **facts)
        assert why is not None and "QUARANTINE LANE" in why, why

    def test_a_refusal_names_both_routes_and_the_2_commands(self):
        why = self._rule("RED")
        for part in ("ROUTE 1", "ROUTE 2", "chunked_board_2026-11-30.py",
                     "board_budget.py --record-lane"):
            assert part in why, why
        for script in ("scripts/chunked_board_2026-11-30.py", "bench/board_budget.py"):
            assert (REPO / script).is_file(), "the advice names a file that is not there"

    @staticmethod
    def _tiny_record_module(root):
        sp = importlib.util.spec_from_file_location(
            "_sr_tiny", root / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(sr)
        return sr

    def test_a_failed_suite_counts_until_a_file_it_tested_changes(self, tmp_path):
        """Any later commit used to clear it, even a commit that only wrote a note."""
        r, git, _run, load, _ = _tiny_project(tmp_path)
        sr, exclude = self._tiny_record_module(r), load().HARNESS_EXCLUDE
        sr.RECORD = tmp_path / "suite.json"
        sr.RECORD.write_text(json.dumps({"commit": git("rev-parse", "HEAD").strip()}))

        def changed():
            return sr.tested_files_changed_since_the_suite(exclude)

        assert not changed()
        (r / "experimental_notes").mkdir()
        (r / "experimental_notes" / "target.json").write_text("{}")
        assert not changed()
        git("add", "-A")
        git("commit", "-qm", "the chosen target")
        assert not changed()
        (r / "scripts" / "new.py").write_text("")
        assert changed(), "a new file nobody has saved yet"
        git("add", "-A")
        git("commit", "-qm", "a repair")
        assert changed()
        sr.RECORD.write_text(json.dumps({"commit": "0" * 40}))
        with pytest.raises(subprocess.CalledProcessError):
            changed()

    def test_a_suite_record_says_what_it_tested_and_not_when(self, tmp_path):
        """The writer and the reader together: a repair made while the suite ran is saved
        AFTER its record, so the commit in that record never held the files it tested."""
        r, git, _run, load, _ = _tiny_project(tmp_path)
        sr, exclude = self._tiny_record_module(r), load().HARNESS_EXCLUDE
        (r / "scripts" / "repaired.py").write_text("fixed = 1")
        log = tmp_path / "suite.log"
        log.write_text("3 passed in 1.00s\nPYTEST_EXIT=0\n")
        sr.record(log, None, None)
        git("add", "-A")
        git("commit", "-qm", "the repair and the record of the run that tested it")
        assert not sr.tested_files_changed_since_the_suite(exclude)
        (r / "scripts" / "repaired.py").write_text("fixed = 2")
        assert sr.tested_files_changed_since_the_suite(exclude)

    def test_a_sandbox_copy_starts_only_on_the_answer_it_was_given(
            self, tmp_path, monkeypatch):
        import shutil
        r, *_ = _tiny_project(tmp_path)
        sr = self._tiny_record_module(r)
        monkeypatch.setenv("CDSFL_SANDBOX_ROOT", str(r))
        sr.START_RELEASE.write_text("yes")
        assert sr.validity_refusal(), "a repository with its history is not a copy"
        shutil.rmtree(r / ".git")
        for answer in (None, "\n"):
            sr.START_RELEASE.unlink(missing_ok=True)
            if answer:
                sr.START_RELEASE.write_text(answer)
            assert "carries no release" in sr.validity_refusal()
        sr.START_RELEASE.write_text("yes")
        assert sr.validity_refusal() is None

        def may_start(sandbox):
            return subprocess.run(
                [sys.executable, "scripts/suite_record.py", "may-start"], cwd=r,
                env={**os.environ, "CDSFL_SANDBOX_ROOT": str(sandbox)},
                capture_output=True, text=True)

        assert may_start(r).returncode == 0
        other = may_start(tmp_path)
        assert other.returncode == 1 and "REFUSED" in other.stderr and not other.stdout

    @pytest.mark.parametrize("missing", ["board", "lane", "honest", None])
    def test_the_pair_needs_the_board_the_lane_and_an_honest_lane(
            self, bb, monkeypatch, missing):
        monkeypatch.setattr(bb, "board_record_state", lambda: (missing != "board", "b"))
        monkeypatch.setattr(bb, "lane_record_state", lambda: (missing != "lane", "l"))
        monkeypatch.setattr(bb, "lane_check", lambda: (missing != "honest", "h"))
        assert bb.board_and_lane_state()[0] is (missing is None)
