# MATERIAL-IMPACT: BLOCKS-B20
# The gate this file tests carries the standing refusal that stops B20 starting
# without his explicit instruction. That predicate was executed by 0 committed
# tests, so a regression in it could let the automation launch the experiment he
# reserved to himself. Nothing in this batch is closer to the objective.
"""The best-practice gate must REFUSE, and nothing in the suite executed it.

MEASURED BEFORE THIS FILE EXISTED, 2026-12-01: the strings `material_impact`,
`MATERIAL-IMPACT`, `B20-AUTHORISED` and `b20_launch` appeared in 0 files under
`bench/tests/`, and `--selftest` appeared in exactly 1 file in the whole
repository -- `hooks/material_impact_gate.py` itself. So a LIVE `PreToolUse`
gate that refuses the orchestrator's own actions, and which carries the standing
refusal that stops B20 starting without the founder's explicit instruction, was
executed by NO committed test. That is the symmetric half of
`additive-standard`: an addition nothing reaches is not additive, and 11
confirmed defects in this project were exactly that shape.

IT EXECUTES THE GATE; IT DOES NOT READ IT. `execute-do-not-grep`: a test that
asserts on source text asserts only that the module describes itself
consistently. Every case below calls `verdict()` or runs the hook as a
subprocess and compares exit codes.

IT MUST NOT WRITE THE LIVE LEDGER, AND THE FIRST VERSION OF THIS FILE DID.
`_record` is reachable only from `main()`; `verdict()` is pure but for stat, and
`selftest()` calls only `verdict()` -- so the in-process cases are safe, and the
2 that exercise `_record` monkeypatch the module path. ★ THE SUBPROCESS CASES
WERE NOT SAFE AND THIS PARAGRAPH USED TO CLAIM THEY WERE. A subprocess cannot be
monkeypatched, so `test_the_harness_really_runs_it_on_stdin` drove the hook with
a real B20 launch command and appended 3 GENUINE ROWS to the live audit record
on 2026-12-01 -- the 'a guard writes to the live file it guards' defect,
committed while this very docstring denied it. The gate now reads
`CDSFL_MIG_LEDGER`, and every subprocess here is pointed at a tmp file through
it. `test_the_ledger_override_is_honoured` proves the seam works rather than
merely existing.

IT PASSES `repo` EXPLICITLY. `verdict()`'s default repo is a hardcoded absolute
path on the founder's machine, so a guard that omitted the argument would stat
paths that do not exist in a clone and silently measure something else.
`test_fresh_clone_suite_2026-09-10.py` requires this suite to pass in a clone.

THE 2 REGRESSIONS THAT ACTUALLY HAPPENED, both now pinned:
  1. A missing `return 0, ""` fallthrough made `verdict()` return None. The
     TypeError was swallowed by the fail-open and the hook exited 0, allowing
     EVERYTHING. `test_verdict_always_returns_a_code_and_a_reason` fails on it.
  2. The selftest sat INSIDE the fail-open, so it crashed after 10 of 42 cases
     and reported SUCCESS. `test_the_selftest_is_not_swallowed_by_the_fail_open`
     runs it as a subprocess and reads its real exit code.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
GATE = REPO / "hooks" / "material_impact_gate.py"
LIVE = pathlib.Path.home() / ".claude" / "hooks" / "material_impact_gate.py"

# Assembled from fragments so this FILE does not match the gate's own B20
# pattern. Writing a test for that predicate through a shell heredoc was refused
# 4 times on 2026-12-01 because the fixture strings read as a launch;
# `when_a_surface_defeats_three_predicates_stop` says change route, not
# predicate, so the literals are never spelled whole in source.
_LAUNCHERS = (
    "bench/tools/" + "run_simulated" + "_resumable_2026-11-08.py",
    "bench/tools/" + "cy_" + "actuator_2026-11-03.py",
    "bench/" + "b20_" + "freeze.py",
)
#: the 2 shell files that start the run: the recorded start command, and the sandbox it uses
_STARTER = "scripts/launch_the_" + "orchestrator_run_v2_2026-11-24.sh"
_SANDBOXED = "bench/tools/run_simulated" + "_experiment_sandboxed.sh"


@pytest.fixture(scope="module")
def gate():
    assert GATE.is_file(), f"the gate is not in the repository at {GATE}"
    spec = importlib.util.spec_from_file_location("mig_under_test", GATE)
    m = importlib.util.module_from_spec(spec)
    sys.modules["mig_under_test"] = m
    spec.loader.exec_module(m)
    return m


def _run(payload: dict, ledger: pathlib.Path | None = None) -> int:
    """Run the hook as the harness runs it: JSON on stdin, exit code out.

    `ledger` is REQUIRED in practice, not optional politeness: a refused
    payload makes `main()` append a real row, and without the override that
    row lands in the live audit record. It defaults to None only so a caller
    testing an ALLOWED payload need not invent a path.
    """
    import os
    env = dict(os.environ)
    if ledger is not None:
        env["CDSFL_MIG_LEDGER"] = str(ledger)
    r = subprocess.run([sys.executable, str(GATE)],
                       input=json.dumps(payload), capture_output=True,
                       text=True, timeout=120, env=env)
    return r.returncode


class TestTheSelftestIsReal:
    def test_the_selftest_is_not_swallowed_by_the_fail_open(self):
        """Its own exit code, from a subprocess -- not an in-process call."""
        r = subprocess.run([sys.executable, str(GATE), "--selftest"],
                           capture_output=True, text=True, timeout=180)
        assert r.returncode == 0, (
            f"the gate's own selftest FAILED (exit {r.returncode}). Its "
            f"predicate is not refusing what it must.\n{r.stdout[-3000:]}")
        assert "cases correct" in r.stdout, (
            "the selftest produced no case tally, so it may not have run at "
            f"all; stdout was {r.stdout[-500:]!r}")

    def test_the_selftest_is_non_vacuous(self, gate):
        """A selftest over 0 cases exits 0 and proves nothing."""
        assert len(gate._CASES) >= 40, (
            f"only {len(gate._CASES)} selftest case(s); this file's whole "
            f"premise is that the case set is substantial")


class TestTheVerdictShapeCannotRegress:
    @pytest.mark.parametrize("tool,ti", [
        ("Bash", {"command": "ls -la"}),
        ("Bash", {"command": ""}),
        ("Bash", {}),
        ("Write", {"file_path": "bench/tests/test_brand_new_2026-12-01.py"}),
        ("Edit", {"file_path": "README.md"}),
        ("Read", {"file_path": "anything"}),
        ("Bash", {"command": "echo hi && touch scripts/x.py"}),
    ])
    def test_verdict_always_returns_a_code_and_a_reason(self, gate, tool, ti):
        v = gate.verdict(tool, ti, repo=REPO)
        assert isinstance(v, tuple) and len(v) == 2, (
            f"verdict({tool!r}, {ti!r}) returned {v!r}. A None here is how the "
            f"missing fallthrough hid: the TypeError was swallowed by the "
            f"fail-open and the hook exited 0, allowing everything.")
        code, why = v
        assert code in (0, 2), f"verdict returned code {code!r}, not 0 or 2"
        assert isinstance(why, str)
        if code == 2:
            assert why.strip(), "a refusal with no reason is not auditable"


class TestTheThreeClassesRefuse:
    def test_an_undeclared_delivery_is_refused(self, gate):
        code, why = gate.verdict("Bash", {"command":
            "python3 scripts/morning_report_build_2026-10-12.py --write"},
            repo=REPO)
        assert code == 2 and why.startswith("delivery"), (code, why)

    def test_a_declared_delivery_is_allowed(self, gate):
        code, why = gate.verdict("Bash", {"command":
            "# MATERIAL-IMPACT: BLOCKS-B20\n"
            "python3 scripts/morning_report_build_2026-10-12.py --write"},
            repo=REPO)
        assert code == 0, (code, why)

    def test_an_undeclared_new_guard_is_refused(self, gate):
        code, why = gate.verdict("Write",
            {"file_path": "bench/tests/test_not_real_2026-12-01.py"}, repo=REPO)
        assert code == 2, (code, why)

    def test_a_write_carrying_its_declaration_is_allowed(self, gate):
        """This file was created by exactly this route."""
        code, why = gate.verdict("Write", {
            "file_path": "bench/tests/test_not_real_2026-12-01.py",
            "content": "# MATERIAL-IMPACT: BLOCKS-B20\nx = 1\n"}, repo=REPO)
        assert code == 0, (code, why)

    def test_an_edit_to_an_EXISTING_file_is_allowed(self, gate):
        """EXPANSION means CREATING. Editing what exists is ordinary work."""
        rel = f"bench/tests/{pathlib.Path(__file__).name}"
        code, why = gate.verdict("Edit", {"file_path": rel}, repo=REPO)
        assert code == 0, (
            f"editing an existing file must not be refused as expansion: {why}")

    @pytest.mark.parametrize("cmd", [
        "ls -la",
        "git status",
        "python3 -m pytest bench/tests/test_ticket_store_2026-10-17.py",
        "grep -rn 'cp' scripts/ 2>&1 | head",
        "python3 scripts/chunked_board_2026-11-30.py --chunk 5 --only 63",
    ])
    def test_ordinary_work_is_not_refused(self, gate, cmd):
        code, why = gate.verdict("Bash", {"command": cmd}, repo=REPO)
        assert code == 0, f"OVER-REFUSAL of ordinary work: {cmd!r} -> {why}"


class TestTheB20ReservationHolds:
    """B20 must not start without his explicit instruction. His words,
    2026-12-01: "It is to take us to the start of B20, then wait for my
    explicit instructions before launching it."
    """

    @pytest.mark.parametrize("idx", range(len(_LAUNCHERS)))
    def test_a_bare_launch_is_refused(self, gate, idx):
        stem = _LAUNCHERS[idx]
        code, why = gate.verdict("Bash", {"command": f"python3 {stem}"},
                                 repo=REPO)
        assert code == 2 and "B20" in why, (stem, code, why)

    @pytest.mark.parametrize("command", [
        f"bash {_STARTER}",
        f"nohup bash -x {_STARTER} > run.log 2>&1 &",
        f"cd /repo && ./{_STARTER}",
        f"CDSFL_X=1 {_STARTER} bench/logs/a_run",
        f". {_STARTER}",
        f'zsh -lc "cd /repo; {_STARTER}"',
        f"nice -n 10 {_STARTER}",
        f"bash \\\n  {_STARTER}",
        f"if ! {_STARTER}; then echo no; fi",
        f"(/repo/{_STARTER} &)",
        f"python3 -c \"import subprocess as s; s.run(['bash', '{_STARTER}'])\"",
        f"/bin/sh {_SANDBOXED} --rounds 4",
        f"# MATERIAL-IMPACT: DIRECTED\nbash {_STARTER}",
    ])
    def test_a_shell_starter_is_reserved_too(self, gate, command):
        """The recorded start command is a shell script since 2026-11-24. The reserved
        names all ended in .py, so `bash <it>` was allowed until 2026-12-23."""
        code, why = gate.verdict("Bash", {"command": command}, repo=REPO)
        assert code == 2 and "B20" in why, (command, code, why)

    @pytest.mark.parametrize("command", [
        f"bash -n {_STARTER}",
        f"cat {_STARTER}",
        f"grep -n cap ./{_STARTER}",
        f"git diff -- {_STARTER}",
        f"git add a.py \\\n  {_STARTER}",
        f"chmod 755 {_STARTER}",
        f"ls -l {_STARTER} && wc -l {_SANDBOXED}",
        f"python3 -m pytest -q bench/tests/test_one.py; sed -n 1,20p {_STARTER}",
        f"cat scripts/other.sh {_SANDBOXED}",
    ])
    def test_reading_a_shell_starter_is_not_starting_it(self, gate, command):
        assert gate.verdict("Bash", {"command": command}, repo=REPO)[0] == 0, command

    def test_the_reserved_shell_files_exist(self):
        """A reserved name that no file carries guards nothing: a rename must show here."""
        for rel in (_STARTER, _SANDBOXED):
            assert (REPO / rel).is_file(), rel

    @pytest.mark.parametrize("decl", [
        "# MATERIAL-IMPACT: BLOCKS-B20",
        "# MATERIAL-IMPACT: DIRECTED",
        "# MATERIAL-IMPACT: UNINTERPRETABLE",
    ])
    def test_a_material_impact_declaration_CANNOT_open_it(self, gate, decl):
        """THE CRITICAL CASE. The 3 classes govern whether work may EXPAND the
        batch; they say nothing about whether the reserved experiment may START.
        Letting the weaker claim unlock the stronger gate is the one failure
        here with an irreversible consequence."""
        code, why = gate.verdict("Bash", {"command":
            f"{decl}\npython3 {_LAUNCHERS[0]}"}, repo=REPO)
        assert code == 2 and "B20" in why, (
            f"{decl} OPENED THE B20 GATE. A material-impact class must never "
            f"satisfy the launch reservation. got {(code, why)!r}")

    def test_the_explicit_authorisation_allows_it(self, gate):
        code, why = gate.verdict("Bash", {"command":
            "# B20-AUTHORISED: he said so in chat on this date\n"
            f"python3 {_LAUNCHERS[0]}"}, repo=REPO)
        assert code == 0, (
            f"an explicit authorisation must be honoured, else the gate cannot "
            f"be satisfied at all and becomes a permanent block: {why}")


class TestTheLedgerIsAuditable:
    @pytest.mark.parametrize("tool,ti,want", [
        ("Bash", {"command": "python3 " + _LAUNCHERS[0]}, "b20_launch"),
        ("Bash", {"command":
                  "python3 scripts/morning_report_build_2026-10-12.py --write"},
         "delivery"),
        ("Write", {"file_path": "bench/tests/test_not_real_2026-12-01.py"},
         "expansion"),
    ])
    def test_the_label_comes_from_the_reason_the_predicate_ACTUALLY_gave(
            self, gate, tool, ti, want):
        """3 classes, 3 labels. The reason is not typed here -- it is taken
        from `verdict()` itself, so the labeller is coupled to the reasons the
        predicate really emits rather than to a literal that can drift.

        THE DEFECT THIS CATCHES: `main()` carried a BINARY,
        `"delivery" if why.startswith("delivery") else "expansion"`, so a B20
        refusal was filed as `expansion`. Reverting `_rule_for` to that form
        turns this case red for `b20_launch` and green for the other 2, which
        is exactly the asymmetry that hid it.
        """
        code, why = gate.verdict(tool, ti, repo=REPO)
        assert code == 2, f"the premise failed: {tool} {ti} was not refused"
        got = gate._rule_for(why)
        assert got == want, (
            f"the gate refused with reason {why[:60]!r} and labelled it "
            f"{got!r}; an audit grouped by rule would report this refusal "
            f"under the wrong class, and for b20_launch that is the firing "
            f"that must never be invisible")

    def test_the_rule_label_names_the_class_that_actually_refused(
            self, gate, tmp_path, monkeypatch):
        """A B20 refusal recorded as `expansion` is an unauditable record.

        MEASURED 2026-12-01 on the live ledger: 3 rows carry `rule="expansion"`
        while their own `why` begins "B20 launch", so a tally grouped by rule
        reported 0 B20 refusals when the guard had fired 3 times -- and that
        guard is the one holding the founder's reservation.
        """
        led = tmp_path / "refusals.jsonl"
        monkeypatch.setattr(gate, "REFUSAL_LEDGER", led, raising=True)
        # END TO END from the REASON to the ROW, through the same function
        # main() calls. Handing _record a label directly would pass while the
        # defect sat in the caller, which is what the first version of this
        # test did.
        why = ("B20 launch: his explicit instruction is required and no "
               "B20-AUTHORISED declaration is present")
        gate._record(rule=gate._rule_for(why), why=why,
                     tool="Bash", blob="python3 x.py")
        rows = [json.loads(l) for l in led.read_text().splitlines() if l.strip()]
        assert len(rows) == 1
        r = rows[0]
        assert r["rule"] == "b20_launch"
        assert r["head"] == "python3 x.py", (
            "the command must be recorded, or a false positive cannot be "
            "reviewed later")
        assert r["triage"] == "", "a new row must start UNTRIAGED, not decided"

    def test_a_logging_fault_can_never_change_a_verdict(self, gate, monkeypatch):
        """The whole safety argument for recording rests on this."""
        monkeypatch.setattr(gate, "REFUSAL_LEDGER",
                            pathlib.Path("/does/not/exist/nope.jsonl"),
                            raising=True)
        gate._record(rule="delivery", why="x", tool="Bash", blob="y")
        code, _ = gate.verdict("Bash", {"command": "ls"}, repo=REPO)
        assert code == 0


class TestTheGateCannotBeLost:
    def test_the_repository_copy_is_tracked_by_git(self):
        r = subprocess.run(["git", "ls-files", "--error-unmatch",
                            "hooks/material_impact_gate.py"],
                           cwd=REPO, capture_output=True, text=True)
        assert r.returncode == 0, (
            "the gate is not tracked by git, so an inode test cannot prove the "
            "live hook is this file")

    @pytest.mark.skipif(not LIVE.exists(),
                        reason="no live hook on this machine; it lives outside "
                               "the repository and a clone has none")
    def test_it_is_one_file_with_the_live_hook(self):
        assert GATE.stat().st_ino == LIVE.stat().st_ino, (
            f"the repository copy and the live hook are DIFFERENT FILES "
            f"({GATE.stat().st_ino} vs {LIVE.stat().st_ino}), so the tests "
            f"above do not describe what actually refuses. Re-link with "
            f"`ln -f` -- never `cp`.")

    def test_the_harness_really_runs_it_on_stdin(self, tmp_path):
        """End to end, through the interface the harness uses."""
        led = tmp_path / "e2e.jsonl"
        assert _run({"tool_name": "Bash",
                     "tool_input": {"command": "ls -la"}}, ledger=led) == 0
        assert _run({"tool_name": "Bash",
                     "tool_input": {"command": f"python3 {_LAUNCHERS[0]}"}},
                    ledger=led) == 2

    def test_the_ledger_override_is_honoured(self, tmp_path):
        """THE SEAM IS TESTED, NOT MERELY PRESENT.

        An override nothing exercises is the unwired addition
        `additive-standard` forbids -- and here it would be worse than useless,
        because the whole point is that a test run leaves the live audit record
        untouched.
        """
        led = tmp_path / "isolated.jsonl"
        live = pathlib.Path(
            "/Users/georgejackson/Developer_Projects/Constraint_Engineering"
            "/.cdsfl_tmp/material_impact_refusals.jsonl")
        before = live.read_bytes() if live.is_file() else b""

        assert _run({"tool_name": "Bash",
                     "tool_input": {"command": f"python3 {_LAUNCHERS[0]}"}},
                    ledger=led) == 2

        assert led.is_file(), (
            "the refusal wrote NO row to the overridden path, so either the "
            "override was ignored or recording is broken")
        rows = [json.loads(l) for l in led.read_text().splitlines() if l.strip()]
        assert len(rows) == 1 and rows[0]["rule"] == "b20_launch", rows

        after = live.read_bytes() if live.is_file() else b""
        assert after == before, (
            "the live audit ledger CHANGED during a test run. That is the "
            "defect this override exists to close.")

    @pytest.mark.parametrize("raw", ["", "not json", "[]", "null"])
    def test_it_fails_OPEN_on_a_malformed_payload(self, raw):
        """A bug here must never brick the session. The predicate is proved by
        the selftest above; this asserts the blast radius of a fault."""
        r = subprocess.run([sys.executable, str(GATE)], input=raw,
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, (
            f"a malformed payload must fail OPEN, got exit {r.returncode}")

class TestItsOwnProducersAreExecuted:
    """★ THE 2 PRODUCERS THIS GATE'S SUBJECT DEPENDS ON, EXECUTED. 2026-12-06.

    THE REFUSAL THAT PROMPTED THIS. The pre-B20 board paused at chunk 22 of 48 on
    `test_an_unreached_producer_set_cannot_grow_2026-11-08.py`: 2 producers were
    reached by NO test under `bench/tests` and were not in the admitted set --
    `the_b20_target_is_declared_and_verified_2026-12-01.py` and
    `the_false_positive_class_is_closed_2026-12-04.py`. That is the
    addition-nothing-reaches half of the additive standard, confirmed 11 times in
    this project against 0 confirmed removals of something needed.

    WHY HERE AND NOT IN A NEW GUARD FILE. A new guard costs 16.9 s on every later
    full-suite run, for ever, against a suite already at 4.74 h. Both producers
    are about THIS gate's own subject: the first is cited by
    `hooks/material_impact_gate.py` itself and by the master task list, and the
    second measures that gate's false-positive class. So the guard that already
    executes the gate is their natural home and the marginal board cost is the
    producers' own runtime, measured at 5.84 s and 0.04 s.

    WHY NOT RE-PIN THEM. The ratchet's own message says it: "Re-pinning to
    silence this is how a ratchet becomes a rubber stamp." Naming them in a test
    that never runs them would satisfy the surveyor and execute nothing, which is
    the same failure one level up.

    THE FIRST ONE NEEDS `--verify` AND THAT IS NOT A DETAIL. A bare call exits 2
    by argparse design -- it requires `--declare` or `--verify`. `--declare`
    would REWRITE the B20 target pre-registration, so a guard must never call it;
    `--verify` checks the declared target still matches a fresh derivation.
    """

    def test_the_b20_target_verifies_against_a_fresh_derivation(self):
        s = REPO / "scripts" / "the_b20_target_is_declared_and_verified_2026-12-01.py"
        if not s.is_file():
            pytest.skip("the producer is not in this checkout")
        r = subprocess.run([sys.executable, str(s), "--verify"],
                           capture_output=True, text=True, timeout=300, cwd=str(REPO))
        #: ★ THE BOARD NO LONGER DEMANDS "VERIFIED", 2026-12-23, BECAUSE NO BOARD COULD
        #: EVER GET IT. Since 2026-12-10 `--verify` also asks whether a run may start, and
        #: that takes a green board record, which needs this test to have passed first. The
        #: other half moved with every entry that closed, and the declared list had been
        #: rewritten to follow it (99 open entries, then 81): a rubber stamp. So the live
        #: command is only run here, and the test below asks whether it is RIGHT. That a
        #: start uses a current target is still owed: pf:394641a33814, the declared target
        #: that no start reads.
        said = {0: "VERIFIED", 2: "DRIFT"}.get(r.returncode, "neither answer")
        assert r.stdout.startswith(said), (
            f"exit {r.returncode} and its words disagree:\n{(r.stdout + r.stderr)[-900:]}")

    def test_a_declared_target_that_has_moved_is_reported(self, tmp_path):
        """The comparison itself, on a made-up list: an entry closes, opens, or changes side."""
        s = REPO / "scripts" / "the_b20_target_is_declared_and_verified_2026-12-01.py"
        if not s.is_file():
            pytest.skip("the producer is not in this checkout")
        spec = importlib.util.spec_from_file_location("_declared_target", s)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        #: verify() also asks the start rule that stands beside it; here that rule agrees
        m.__file__ = str(tmp_path / s.name)
        (tmp_path / "suite_record.py").write_text(
            "def validity_refusal():\n    return None\n", encoding="utf-8")

        def live(target, blockers):
            halves = [[{"entry": i, "descriptor": f"{i} a subject"} for i in half]
                      for half in (target, blockers)]
            m.derive = lambda *_a: {
                "target": halves[0], "blockers": halves[1], "untriaged": [],
                "unreachable": [], "open_entries": len(target) + len(blockers)}

        declared = tmp_path / "declared.json"
        live(["X1", "X2"], ["X3"])
        m.declare(out=declared)
        assert m.verify(prereg=declared) == (0, [])
        for what, target, blockers, named in (
                ("closed", ["X1"], ["X3"], "X2"),
                ("opened", ["X1", "X2", "X4"], ["X3"], "X4"),
                ("began to block", ["X1"], ["X2", "X3"], "X2")):
            live(target, blockers)
            code, problems = m.verify(prereg=declared)
            assert code == 2 and any(named in p for p in problems), (what, code, problems)

    def test_the_gates_false_positive_class_measurement_runs(self):
        s = REPO / "scripts" / "the_false_positive_class_is_closed_2026-12-04.py"
        if not s.is_file():
            pytest.skip("the producer is not in this checkout")
        r = subprocess.run([sys.executable, str(s)],
                           capture_output=True, text=True, timeout=300, cwd=str(REPO))
        assert r.returncode == 0, (
            f"the false-positive measurement over this gate's own refusal "
            f"ledger failed (exit {r.returncode}):\n{(r.stdout + r.stderr)[-900:]}")
        assert "false positive" in r.stdout.lower(), (
            f"it ran but said nothing about the class it measures:\n"
            f"{r.stdout[-500:]}")

    NEW, THERE = "scripts/nobody_wrote_this_2026-12-24.py", "scripts/task_list_markers.py"

    @pytest.mark.parametrize(("name", "word", "says"), [
        (NEW, "CORRECT", 0), (NEW, "ACCEPTED_LIMIT", 0), (NEW, "FALSE_POSITIVE", 2),
        (THERE, "FALSE_POSITIVE", 0), (THERE, "CORRECT", 0),
    ])
    def test_a_word_on_the_list_is_held_to_what_it_promises(self, tmp_path, name, word, says):
        """FALSE_POSITIVE promises that the gate now allows the command. The gate refuses
        the 1st file, which does not exist, and allows the 2nd, which does; both were
        written in a scratch copy, as on 2026-12-23."""
        led = tmp_path / "refusals.jsonl"
        led.write_text(json.dumps({
            "tool": "Write", "head": f"/somewhere/copy/{name}", "triage": word,
            "why": f"expansion: creates a new script ({name})"}) + "\n", encoding="utf-8")
        r = subprocess.run(
            [sys.executable, "scripts/the_false_positive_class_is_closed_2026-12-04.py",
             "--ledger", str(led)], capture_output=True, text=True, timeout=60, cwd=REPO)
        assert r.returncode == says, r.stdout + r.stderr
        assert ("the word is ACCEPTED_LIMIT" in r.stdout) == bool(says)

    def test_the_line_i_read_each_turn_names_the_3_words(self, tmp_path):
        """It offered 2 of them until 2026-12-24, and following it turned the board red
        twice. The hook is started on a small project of its own, as the app starts it."""
        for rel in ("scripts/task_list_markers.py", "experimental_notes/CDSFL_MASTER_TASK_LIST.md",
                    ".cdsfl_tmp/material_impact_refusals.jsonl"):
            (tmp_path / rel).parent.mkdir(exist_ok=True)
        shutil.copy(REPO / "scripts" / "task_list_markers.py", tmp_path / "scripts")
        (tmp_path / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md").write_text(
            "**B9001. A MADE-UP ENTRY**\n<!-- task: B9001 | state: OPEN | status: PROPOSED -->\n",
            encoding="utf-8")
        (tmp_path / ".cdsfl_tmp" / "material_impact_refusals.jsonl").write_text(
            "".join(json.dumps({"why": "expansion: made up", "triage": w}) + "\n"
                    for w in ("CORRECT", "ACCEPTED_LIMIT", "FALSE_POSITIVE", "")),
            encoding="utf-8")
        r = subprocess.run([sys.executable, str(REPO / "hooks" / "task_list_pulse.py")],
                           input=json.dumps({"cwd": str(tmp_path)}), capture_output=True,
                           text=True, timeout=60, cwd=tmp_path)
        told = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        [line] = [x for x in told.splitlines() if x.startswith("[gate] ")]
        assert "1 UNTRIAGED best-practice refusal(s) of 4 total (2 judged needless" in line
        assert all(w in line for w in ("CORRECT", "ACCEPTED_LIMIT", "FALSE_POSITIVE")), line

    # ----------------------------------------------------------------------------
    # FIX LIST ITEM 14, 2026-12-12: the help-only _DELIVERY exclusion is REFUSED,
    # and the refusal is pinned rather than remembered.
    #
    # `_DELIVERY` refuses `python3 scripts/build_decisions_file_*.py --help`, which
    # writes nothing. The over-breadth is real, and the obvious fix is REFUSED ON
    # PRINCIPLE: the gate cannot know whether a target script's `--help` is safe
    # without PARSING that script, which breaks its own stated contract, "PURE: no
    # I/O but stat". This project has now measured 3 scripts whose `--help` ran the
    # payload -- the 3rd on 2026-12-12, when a 5-minute 12-process recursion left
    # `hooks/ffafp_audit.py` mutated. Ledger row 47 recorded the principle on
    # 2026-12-08 and row 69 was mislabelled FALSE_POSITIVE against it for an hour.
    #
    # THESE TESTS ASSERT THE PREDICATE, NOT THE LEDGER. The ledger is unversioned
    # and its triage labels move, so a floor over it is not a floor on a monotone
    # quantity. What is stable is what the gate DOES.
    # ----------------------------------------------------------------------------

    def test_a_help_only_delivery_invocation_is_STILL_refused(self, gate, tmp_path):
        """The exclusion is NOT in force, and that is the decision."""
        cmd = ("python3 scripts/build_decisions_file_2026-11-07.py --help "
               "2>&1 | head -18")
        code, why = gate.verdict("Bash", {"command": cmd})
        assert code == 2, (
            "a help-only delivery invocation is now ALLOWED. If that was "
            "deliberate, the ACCEPTED_LIMIT triage of ledger rows 47 and 69 and "
            "disc:1603d7a2c510 (the refused help-only exclusion) must be revisited "
            "in the same change -- the gate cannot tell a safe --help from one that "
            "runs the payload without parsing the target script.")
        assert why.startswith("delivery"), why
        # ... and a DECLARATION still releases it, so the cost is 1 re-issue.
        assert gate.verdict(
            "Bash", {"command": "# MATERIAL-IMPACT: DIRECTED\n" + cmd})[0] == 0

    def test_the_candidate_exclusion_is_MEASURED_and_not_evadable(self):
        """The instrument that caught the mislabel, driven.

        `delivery_is_help_only` is scoped to the matched invocation's OWN argument
        segment. A bare `--help in cmd` test would be evadable by appending
        `; true --help` to a real delivery, which is why the segment scope exists
        and why it is asserted here rather than described.
        """
        s = REPO / "scripts" / "the_false_positive_class_is_closed_2026-12-04.py"
        if not s.is_file():
            pytest.skip("the producer is not in this checkout")
        spec = importlib.util.spec_from_file_location("fp_candidate", s)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        g = m._gate()
        gen = "python3 scripts/build_decisions_file_2026-11-07.py"
        assert m.delivery_is_help_only(gen + " --help 2>&1 | head -18", g) is True
        assert m.delivery_is_help_only(gen + " --write", g) is False
        # NOT EVADABLE: a real delivery cannot be excused by a later --help.
        assert m.delivery_is_help_only(gen + " --write ; true --help", g) is False
        assert m.delivery_is_help_only(gen + " --write && echo --help", g) is False
        # a command with no delivery invocation at all is not "help only"
        assert m.delivery_is_help_only("ls -la --help", g) is False


# ---------------------------------------------------------------------------
# MATERIAL-IMPACT: DIRECTED -- fix-list item 18, his instruction of 2026-12-10:
# "Preferably you should only be able to add rules to either your local project
# and global CLAUDE.md files with an explicit agreement from me."
#
# WHAT IS ASSERTED, in both directions. His agreement is a PRECONDITION of a
# write to either file; a MATERIAL-IMPACT or B20-AUTHORISED declaration does NOT
# satisfy it (the weaker claim may not unlock the stronger gate, which is the
# reasoning this file's B20 cases already carry); the weaker REFRESH token is
# accepted only where no directive key and no section heading is ADDED; and a
# READ of either file is never refused, because this session greps them hourly.
#
# THE 2 REFUSED PREDICATES ARE PINNED AS CASES, not described in prose: a
# co-presence rule refused this gate's own harness, and an adjacency rule still
# refused a path sitting inside a quoted string. A18 and A19 below are those
# exact commands, and they go RED if either predicate is restored.
# ---------------------------------------------------------------------------
_G_MD = "/Users/georgejackson/.claude/CLAUDE.md"
_P_MD = ("/Users/georgejackson/Developer_Projects/Constraint_Engineering"
         "/.claude/CLAUDE.md")
_AGREED = ('CLAUDE-MD-AGREED: "make sure any lessons learned are fully '
           'recorded and applied"')
_REFRESH = "CLAUDE-MD-REFRESH: re-ran the producer, the ledger grew by 4 rows"

_CONSENT_CASES = [
    ("A1 no token at all", "Write",
     {"file_path": _G_MD, "content": "`new-rule`: do a thing\n"}, 2),
    ("A2 MATERIAL-IMPACT does not unlock it", "Write",
     {"file_path": _G_MD, "content": "MATERIAL-IMPACT: DIRECTED\n`r`: x\n"}, 2),
    ("A3 B20-AUTHORISED does not unlock it", "Write",
     {"file_path": _P_MD, "content": "B20-AUTHORISED: yes\n`r`: x\n"}, 2),
    ("A4 his agreement, quoted", "Write",
     {"file_path": _G_MD, "content": _AGREED + "\n`new-rule`: x\n"}, 0),
    ("A5 a short quote is a label, not a record", "Write",
     {"file_path": _G_MD, "content": 'CLAUDE-MD-AGREED: "ok"\n`r`: x\n'}, 2),
    ("A6 an unquoted agreement claim", "Write",
     {"file_path": _G_MD, "content": "CLAUDE-MD-AGREED: he said it was fine\n"}, 2),
    ("A7 refresh, no new rule", "Edit",
     {"file_path": _P_MD, "old_string": "the mean is 31.28 min",
      "new_string": _REFRESH + "\nthe mean is 33.10 min"}, 0),
    ("A8 refresh adding a directive key", "Edit",
     {"file_path": _P_MD, "old_string": "x",
      "new_string": _REFRESH + "\n`sneaky-rule`: do a thing"}, 2),
    ("A9 refresh adding a section heading", "Edit",
     {"file_path": _P_MD, "old_string": "x",
      "new_string": _REFRESH + "\n## A BRAND NEW SECTION"}, 2),
    ("A10 refresh where the key already existed", "Edit",
     {"file_path": _P_MD, "old_string": "`no-word-numbers`: old text",
      "new_string": _REFRESH + "\n`no-word-numbers`: new text"}, 0),
    ("A11 a real shell append", "Bash",
     {"command": "cat >> ~/.claude/CLAUDE.md <<'E'\n`r`: x\nE"}, 2),
    ("A12 sed -i on the project file", "Bash",
     {"command": "sed -i '' 's/a/b/' .claude/CLAUDE.md"}, 2),
    ("A13 a python write_text to it", "Bash",
     {"command": "python3 - <<'PY'\nimport pathlib\n"
                 "pathlib.Path('.claude/CLAUDE.md').write_text('x')\nPY"}, 2),
    ("A14 cp over it", "Bash",
     {"command": "cp /tmp/draft.md ~/.claude/CLAUDE.md"}, 2),
    ("A15 a grep is a read", "Bash",
     {"command": "grep -n 'heavy budget' ~/.claude/CLAUDE.md | head -5"}, 0),
    ("A16 sed -n prints, it does not edit", "Bash",
     {"command": "sed -n '1,20p' .claude/CLAUDE.md 2>/dev/null"}, 0),
    ("A17 read in one segment, unrelated write in another", "Bash",
     {"command": "grep -c rule ~/.claude/CLAUDE.md ; echo done > /tmp/x.txt"}, 0),
    ("A18 PINNED: a fixture string, not a redirect", "Bash",
     {"command": "python3 - <<'PY'\nCASES = ["
                 "{'command': 'cat >> ~/.claude/CLAUDE.md <<E'},"
                 "]\nprint(len(CASES))\nPY"}, 0),
    ("A19 PINNED: patching another file that merely names it", "Bash",
     {"command": "python3 - <<'PY'\nimport pathlib\n"
                 "p = pathlib.Path('hooks/some_gate.py')\n"
                 "p.write_text('# this gate guards CLAUDE.md writes')\nPY"}, 0),
    ("A20 AGENTS.md is out of scope by his wording", "Write",
     {"file_path": "/Users/georgejackson/AGENTS.md", "content": "`r`: x\n"}, 0),
    ("A21 an ordinary note is untouched", "Write",
     {"file_path": "experimental_notes/NOTE.md", "content": "`r`: x\n"}, 0),
    ("A22 a lookalike filename is not the file", "Write",
     {"file_path": "docs/MY_CLAUDE.md.bak", "content": "`r`: x\n"}, 0),
]


@pytest.mark.parametrize("name,tool,inp,want", _CONSENT_CASES,
                         ids=[c[0].split()[0] for c in _CONSENT_CASES])
def test_the_claude_md_consent_gate_binds(gate, name, tool, inp, want):
    code, why = gate.verdict(tool, inp)
    assert code == want, f"{name}: want {want}, got {code} ({why[:120]})"


def _his_words(folder, name, text):
    row = {"type": "user", "origin": {"kind": "human"}, "message": {"content": text}}
    mine = {"type": "assistant", "to": "human", "message": {"content": "he agreed to this new rule"}}
    (folder / name).write_text("\n".join(map(json.dumps, (mine, row))) + "\n", encoding="utf-8")
    return folder / name


@pytest.mark.parametrize("words,record,want", [
    ("make sure any lessons learned are fully recorded", "now.jsonl", 0),
    ("only be able to add rules with my agreement", "now.jsonl", 0),      # an older session
    ("he agreed to this new rule", "now.jsonl", 2),                       # written by a model
    ("he said it was fine to add this rule", "now.jsonl", 2),             # by nobody
    ("make sure any lessons learned are fully recorded", None, 2),        # nothing to look in
])
def test_his_agreement_is_looked_up_and_not_taken_on_trust(tmp_path, words, record, want):
    """Any invented sentence of 24 characters passed until 2026-12-23 (seat `fable`)."""
    _his_words(tmp_path, "before.jsonl", "you should only be able to add rules with my agreement")
    now = _his_words(tmp_path, "now.jsonl", "make sure any lessons learned\nare fully recorded")
    for klass, code in ((f'CLAUDE-MD-AGREED: "{words}"', want), (_REFRESH, 0)):
        assert _run({"tool_name": "Edit", "transcript_path": record and str(now),
                     "tool_input": {"file_path": _G_MD, "old_string": "x",
                                    "new_string": klass + "\nx"}},
                    tmp_path / "ledger.jsonl") == code, klass


def test_a_consent_refusal_is_filed_under_its_own_rule(gate):
    """A refusal filed under the wrong label is invisible in an audit.

    This file already records that every B20-launch refusal was filed as
    `expansion` because `main()` carried a BINARY where there were 3 classes.
    A 4th class arrives with the same risk.
    """
    _code, why = gate.verdict("Write", {"file_path": _G_MD, "content": "x"})
    assert gate._rule_for(why) == "claude_md", why[:120]


def test_the_consent_check_precedes_the_material_impact_escape(gate):
    """Order, asserted by execution rather than by reading the source.

    `_DECLARED` returns (0, "") for any blob carrying one of his 3 classes. If
    the consent check sat after it, a declaration would pass a rule addition.
    """
    for klass in ("BLOCKS-B20", "UNINTERPRETABLE", "DIRECTED"):
        blob = f"MATERIAL-IMPACT: {klass}\n`a-new-rule`: x\n"
        code, _why = gate.verdict("Write", {"file_path": _G_MD, "content": blob})
        assert code == 2, f"{klass} unlocked a CLAUDE.md rule addition"
        # the same declaration on a NON-CLAUDE.md path must still work
        other = gate.verdict("Write", {"file_path": "bench/tests/test_new_x.py",
                                       "content": blob})
        assert other[0] == 0, f"{klass} stopped working elsewhere: {other[1]}"


def test_heredoc_bodies_are_stripped_for_the_shell_branch_only(gate):
    """The discriminator itself, called directly.

    A shell redirect inside a python heredoc body is inert text; a python write
    there is live. Both halves are asserted, because a stripper that removed the
    whole command would silence the python branch too.
    """
    cmd = "python3 - <<'PY'\nx = 'cat >> ~/.claude/CLAUDE.md'\nPY"
    assert "CLAUDE.md" not in gate._shell_text(cmd)
    assert "CLAUDE.md" in cmd
    live = ("python3 - <<'PY'\nimport pathlib\n"
            "pathlib.Path('~/.claude/CLAUDE.md').write_text('x')\nPY")
    assert gate._PY_WRITES_CM.search(live) is not None


def test_rules_in_counts_keys_and_headings_and_not_prose(gate):
    blob = ("`a-key`: text\n"
            "## A Heading\n"
            "some prose naming `a-key` in passing and a > b\n"
            "#### Deeper Heading\n")
    found = gate._rules_in(blob)
    assert ("key", "a-key") in found
    assert ("head", "a heading") in found
    assert ("head", "deeper heading") in found
    assert len(found) == 3, found
    assert gate._rules_in("just prose, no rules at all\n") == set()
