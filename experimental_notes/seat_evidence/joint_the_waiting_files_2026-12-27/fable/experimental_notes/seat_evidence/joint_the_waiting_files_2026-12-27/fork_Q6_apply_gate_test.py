# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 73657d6d08d1422a5ac64395212a450596f20238a445f0c8ac0e6f58443561f3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6: adds the test of the per-session count to the gate's existing test file (no new test file)."""
import pathlib
import sys

ANCHOR = '''def test_the_committed_hook_is_the_one_that_runs():
'''
NEW = '''class TestASecondSessionDoesNotRenewTheLimits:
    """★ WHY THIS GATE WAS PARKED ON 2026-11-25, AND IT STILL IS. Its state held the
    count of 1 session, so the Stop of a 2nd live session reset `n` and `total`
    alike and neither limit could bind: 795 refusals against a ceiling of 180 on
    his machine. Played on the code as dispatched on 2026-12-27, 400 of 400 Stop
    events were refused for each of 2 sessions taking turns. A gate that is to hold
    a paid run can be taken out of parking only if it lets a session go again.

    Each test plays MORE Stop events than the ceiling, so a gate that never lets
    go cannot pass by running out of events first.
    """

    def _play(self, gate, sessions, observation):
        refused = {s: 0 for s in sessions}
        for i in range(gate.MAX_REFUSALS_PER_SESSION + 40):
            for s in sessions:
                refuse, _used, _total = gate.decide({"session_id": s}, [], [], observation(i))
                refused[s] += bool(refuse)
        return refused

    @pytest.mark.parametrize("sessions", [("A", "B"), ("A", "B", "C")])
    def test_sessions_taking_turns_are_each_let_go_at_the_limit_of_1_activity(
            self, gate, tmp_path, monkeypatch, sessions):
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        refused = self._play(gate, sessions, lambda i: ["4242"])
        assert refused == {s: gate.MAX_REFUSALS for s in sessions}, refused

    def test_the_ceiling_of_a_session_holds_while_another_takes_turns(
            self, gate, tmp_path, monkeypatch):
        """A disjoint observation every time renews the count of the activity, by
        design. The ceiling of the session is then the only limit left."""
        monkeypatch.setenv("CDSFL_CY_STATE", str(tmp_path / "state.json"))
        refused = self._play(gate, ("A", "B"), lambda i: [str(50000 + i)])
        assert refused == {s: gate.MAX_REFUSALS_PER_SESSION for s in ("A", "B")}, refused

    def test_a_state_of_the_old_layout_is_carried_on_and_not_renewed(
            self, gate, tmp_path, monkeypatch):
        """The file on his machine is of the old layout. Its session goes on from
        its own count, and another session starts at 1."""
        state = tmp_path / "state.json"
        state.write_text('{"key": "S|e3", "n": 58, "act": ["pid:4242"], "epoch": 3, '
                         '"sess": "S", "total": 170}', encoding="utf-8")
        monkeypatch.setenv("CDSFL_CY_STATE", str(state))
        assert gate.decide({"session_id": "S"}, [], [], ["4242"]) == (True, 59, 171)
        assert gate.decide({"session_id": "T"}, [], [], ["4242"]) == (True, 1, 1)
        assert gate.decide({"session_id": "S"}, [], [], ["4242"]) == (True, 60, 172)
        assert gate.decide({"session_id": "S"}, [], [], ["4242"]) == (False, 61, 173)


'''
path = pathlib.Path(sys.argv[1])
src = path.read_text(encoding="utf-8")
assert src.count(ANCHOR) == 1 and "TestASecondSessionDoesNotRenewTheLimits" not in src
path.write_text(src.replace(ANCHOR, NEW + ANCHOR), encoding="utf-8")
print("test class added to", path)
