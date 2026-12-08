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

import importlib.util
import pathlib
import re
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
HOOK = REPO / "hooks" / "pre-commit"
MODULE = REPO / "bench" / "board_budget.py"
_OPEN = "# >>> CDSFL board budget"
_CLOSE = "# <<< CDSFL board budget"


@pytest.fixture(scope="module")
def bb():
    spec = importlib.util.spec_from_file_location("board_budget_under_test",
                                                  MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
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

    def _run(self, tmp_path, *, guards, ladder, env_extra=None):
        """Execute the block and report which set it wrote."""
        d = tmp_path / f"tier_{len(guards)}_{len(ladder)}_{bool(env_extra)}"
        d.mkdir(parents=True, exist_ok=True)
        out = d / "list.txt"
        script = d / "block.sh"
        script.write_text(
            "#!/bin/sh\n"
            f'GUARDS="{guards}"\n'
            f'_CDSFL_LADDER="{ladder}"\n'
            f'_CDSFL_BOARD_LIST="{out}"\n'
            + self._block() + "\nexit 0\n", encoding="utf-8")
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

    def test_an_empty_ladder_FAILS_CLOSED_to_the_full_board(self, tmp_path):
        """A gate of 0 files is not a gate."""
        got, err = self._run(tmp_path, guards=self.GUARDS, ladder="")
        assert got == self.GUARDS.split(), got
        assert "selected 0 guards" in err, err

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
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert ok, f"a one-in-one-out at 380 was refused: {why}"

    def test_a_fall_is_always_allowed(self, bb, tmp_path, monkeypatch):
        r = _repo_with_board(tmp_path, head_guards=383, tree_guards=380,
                             ceiling=383)
        monkeypatch.setattr(bb, "repo_root", lambda *a, **k: r)
        ok, why = bb.check(r)
        assert ok, f"a FALL was refused: {why}"

    def test_the_seed_allowance_admits_the_mechanisms_own_guard(
            self, bb, tmp_path, monkeypatch):
        r = _repo_with_board(tmp_path, head_guards=382, tree_guards=383,
                             ceiling=383, seed_in_tree=True,
                             seed_at_head=False)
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
        assert 382 <= bb.BOARD_CEILING, (
            "this case must stay under the cap or it tests the cap instead")
        r = _repo_with_board(tmp_path, head_guards=380, tree_guards=382,
                             ceiling=bb.BOARD_CEILING, seed_in_tree=True,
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
        r = _repo_with_board(tmp_path, head_guards=381, tree_guards=382,
                             ceiling=bb.BOARD_CEILING, seed_in_tree=True,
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
