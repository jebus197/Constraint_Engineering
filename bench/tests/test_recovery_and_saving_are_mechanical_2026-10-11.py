"""Compaction recovery RUNS itself, and a long save gap REFUSES the turn.

HIS RULING, 2026-10-11: *"You compacted, detected it after the compaction completed, and ran rs
without my intervention at all. If you could do this after every compaction event (again perhaps
mechanically?), with sv also ran at every significant milestone, that would be a significant
advancement in our working practices. So if you can implement these features mechanically
somehow, I would suggest that you do this too."*

WHY THE TWO HALVES DIFFER. The restore is READ-ONLY, so `compaction_watch.py` now executes it
unasked. `sv` WRITES, COMMITS AND PUSHES, so `sv_milestone_gate.py` refuses the turn instead of
running it -- pushing half-finished work on every turn end is worse than the gap it closes.

EVERY ASSERTION CALLS THE HOOK. A source-text assertion would only prove a hook describes itself
consistently (`execute-do-not-grep`), and this session has already caught one check that was
added where the command line never calls it.
"""
from __future__ import annotations

import datetime
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
HOOKS = Path.home() / ".claude" / "hooks"
WATCH = HOOKS / "compaction_watch.py"
SVGATE = HOOKS / "sv_milestone_gate.py"
SETTINGS = Path.home() / ".claude" / "settings.json"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestCompactionRecoveryRunsItself:
    def test_the_hook_exists(self):
        if not WATCH.is_file():
            pytest.skip(f"the compaction hook is not installed here: {WATCH}")

    def test_auto_restore_actually_executes_the_restore(self):
        if not WATCH.is_file():
            pytest.skip("hook not installed")
        m = _load(WATCH, "cw_guard")
        out = m._auto_restore(REPO)
        assert "AUTO-RESTORE RAN AND SUCCEEDED" in out, out[:400]
        assert "FIRST READ" in out, "the restore ran but named none of the canonical resources"

    def test_it_returns_a_message_rather_than_raising_when_the_script_is_absent(self):
        """A recovery mechanism that can fell the session it protects is worse than none."""
        if not WATCH.is_file():
            pytest.skip("hook not installed")
        m = _load(WATCH, "cw_guard2")
        with tempfile.TemporaryDirectory() as d:
            out = m._auto_restore(Path(d))
        assert "DID NOT RUN" in out and "owed manually" in out

    def test_a_simulated_compaction_fires_the_hook_and_restores(self, tmp_path):
        """End to end through the real entry point, with a transcript carrying the marker."""
        if not WATCH.is_file():
            pytest.skip("hook not installed")
        now = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        t = tmp_path / "transcript.jsonl"
        t.write_text(json.dumps(
            {"type": "user", "isCompactSummary": True, "timestamp": now}) + "\n",
            encoding="utf-8")
        state = Path.home() / ".claude" / ".compaction_watch"
        marker = state / "last_recovery"
        backup = marker.read_text(encoding="utf-8") if marker.is_file() else None
        sess = "pytest-compaction-guard"
        sf = state / sess
        try:
            if marker.exists():
                marker.unlink()
            if sf.exists():
                sf.unlink()
            r = subprocess.run([sys.executable, str(WATCH)],
                               input=json.dumps({"session_id": sess,
                                                 "transcript_path": str(t),
                                                 "prompt": "continue"}),
                               capture_output=True, text=True, timeout=400)
            assert r.returncode == 0
            ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
            assert "AUTO-RESTORE RAN AND SUCCEEDED" in ctx, (
                "a compaction fired the notice but did NOT run the restore")
            assert marker.is_file(), "the restore did not record itself, so it will repeat"
        finally:
            if sf.exists():
                sf.unlink()
            if backup is not None:
                marker.write_text(backup, encoding="utf-8")

    def test_it_stays_silent_when_no_compaction_is_outstanding(self, tmp_path):
        if not WATCH.is_file():
            pytest.skip("hook not installed")
        t = tmp_path / "quiet.jsonl"
        t.write_text(json.dumps({"type": "user", "timestamp": "2026-01-01T00:00:00Z"}) + "\n",
                     encoding="utf-8")
        r = subprocess.run([sys.executable, str(WATCH)],
                           input=json.dumps({"session_id": "pytest-quiet",
                                             "transcript_path": str(t), "prompt": "hi"}),
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0 and not r.stdout.strip()

    def test_malformed_input_never_fells_it(self):
        if not WATCH.is_file():
            pytest.skip("hook not installed")
        r = subprocess.run([sys.executable, str(WATCH)], input="not json",
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0


@pytest.fixture
def gate(tmp_path, monkeypatch):
    """This checkout's save gate, on a project and a memory store of its own.

    ★ 2026-12-25: the 2 tests that make it refuse used to run it on the real project. A
    refusal has regenerated the local state since 2026-11-08, so each full suite rewrote
    `docs/CURRENT_STATE.md` and put 1 or 2 session summaries into the founder's memory store.
    Nothing noticed until the runner began to compare the files before and after.
    """
    live = REPO / "docs" / "CURRENT_STATE.md"
    before = live.stat().st_mtime_ns if live.is_file() else None
    m = _load(REPO / "hooks" / "sv_milestone_gate.py", "svg_own_project")
    for args in (["init", "-q"], ["-c", "user.name=t", "-c", "user.email=t@t",
                                  "commit", "-q", "--allow-empty", "-m", "one"]):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)
    (tmp_path / "scripts").symlink_to(REPO / "scripts")
    m.stored = []

    def run(cmd, **kw):
        if cmd[0] == "git":
            return subprocess.run(cmd, **kw)
        m.stored.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(m, "subprocess", types.SimpleNamespace(run=run))
    monkeypatch.setattr(m, "REPO", tmp_path)
    monkeypatch.setattr(m, "STATE", tmp_path / "state")
    yield m
    assert (live.stat().st_mtime_ns if live.is_file() else None) == before, (
        "a test of the save gate wrote the real docs/CURRENT_STATE.md")


def _ask(m, monkeypatch, gaps, current) -> tuple:
    """The gate's exit code and what it said, for a made-up save history."""
    monkeypatch.setattr(m, "_gaps_and_current", lambda: (gaps, current))
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    said = io.StringIO()
    with contextlib.redirect_stderr(said):
        code = m.main()
    return code, said.getvalue()


class TestTheSaveGateIsDerivedNotShipped:
    def test_the_gate_exists_and_is_wired_as_a_stop_hook(self):
        if not SVGATE.is_file():
            pytest.skip("the sv gate is not installed here")
        if not SETTINGS.is_file():
            pytest.skip("no settings.json")
        d = json.loads(SETTINGS.read_text(encoding="utf-8"))
        cmds = [hk.get("command", "")
                for e in d.get("hooks", {}).get("Stop", []) for hk in e.get("hooks", [])]
        assert any("sv_milestone_gate.py" in c for c in cmds), (
            "an unwired gate is not a gate")

    def test_the_threshold_comes_from_the_repository_not_a_constant(self):
        """He objected to a shipped constant of 10 for the round cap on exactly this ground."""
        if not SVGATE.is_file():
            pytest.skip("gate not installed")
        m = _load(SVGATE, "svg_guard")
        assert m._threshold([1, 1, 1, 1]) != m._threshold([20, 30, 40, 50]), (
            "the threshold does not vary with the history, so it is a constant in disguise")

    def test_the_threshold_is_clamped_at_both_ends(self):
        if not SVGATE.is_file():
            pytest.skip("gate not installed")
        m = _load(SVGATE, "svg_guard2")
        assert m._threshold([]) == m.FLOOR
        assert m._threshold([0, 0, 0]) == m.FLOOR, "a tight history must not nag below the floor"
        assert m._threshold([500, 600, 700]) == m.CEILING, (
            "a pathological history must not disarm the gate")

    def test_it_refuses_when_the_gap_exceeds_the_derived_threshold(self, gate, monkeypatch):
        code, said = _ask(gate, monkeypatch, [1, 2, 3, 4, 5, 10, 11, 12], 25)
        assert code == 2, "a gap far past the threshold did not refuse"
        assert "sv-gate" in said
        assert "cdsfl_sv.py" in said, "the refusal must name the command to run"
        #: and the local save it makes on the way, read back from where it was put
        page = (gate.REPO / "docs" / "CURRENT_STATE.md").read_text(encoding="utf-8")
        assert "REGENERATED BY THE sv GATE AFTER COMMIT" in page
        assert "docs/CURRENT_STATE.md, Open Brain session summary" in said, said
        assert len(gate.stored) == 1 and "capture" in gate.stored[0], gate.stored

    def test_it_refuses_at_most_once_per_head(self, gate, monkeypatch):
        """A gate that refuses forever is a gate that gets switched off."""
        codes = [_ask(gate, monkeypatch, [1, 2, 3], 99)[0] for _ in range(2)]
        assert codes == [2, 0], codes
        assert len(gate.stored) == 1, "it saved again although it did not refuse again"

    def test_it_is_silent_when_the_save_rhythm_is_normal(self, gate, monkeypatch):
        code, said = _ask(gate, monkeypatch, [1, 2, 3, 4, 5, 10, 11, 12], 1)
        assert (code, said) == (0, ""), (
            f"the gate fired on a normal save gap, which makes it noise: {said[:200]}")
        assert not gate.stored and not (gate.REPO / "docs").exists(), "it saved unasked"
