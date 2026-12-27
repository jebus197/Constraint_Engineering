# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d0238681b45b1069d1b22681901423c4461c7868b8996164e996fd30fe6bcd23
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies what the repair of `wait_for_the_orchestrator` needs beside it: the 7 line numbers the
actuator cites in the runner (the repair moved them by 11), and the test of the wait in the file
that already covers it. Exact-match, once; a 2nd run changes nothing."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[3]

# 1. the citations: each number is looked up, not added to
act = ROOT / "bench/tools/cy_actuator_2026-11-03.py"
s = act.read_text(encoding="utf-8")
runner = (ROOT / "bench/reference_runner_v3.py").read_text(encoding="utf-8").splitlines()
def moved(m):
    key, line, words = m.group(1), int(m.group(2)), m.group(3)
    if words in runner[line - 1]:
        return m.group(0)
    near = [n for n in range(line - 40, line + 40) if words in runner[n - 1]]
    assert len(near) == 1, (key, line, near)
    return m.group(0).replace(str(line), str(near[0]))
t = re.sub(r'("A2\.[a-z.]+":\s+\("bench/reference_runner_v3\.py", )(\d+)(?=,\n\s+"([^"]+)"\))',
           lambda m: moved(re.match(r'(.*?)(\d+)$', m.group(0), re.S) and
                           type("M", (), {"group": lambda self, i, m=m: (m.group(0), m.group(1), m.group(2), m.group(3))[i] if i else m.group(0)})()),
           s)
if t != s:
    act.write_text(t, encoding="utf-8"); print("actuator: citations moved")
else:
    print("actuator: citations already right")

# 2. the test
test = ROOT / "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py"
s = test.read_text(encoding="utf-8")
old = '''        mark.write_text(f"{os.getpid()} then")
        sim.R.wait_for_the_orchestrator(tmp_path, 0, at_most_s=0.3, look_s=0.05)
        assert "so the run goes on" in "".join(capsys.readouterr())
        assert time.monotonic() - began < 20
'''
new = '''        mark.write_text(f"{os.getpid()} then")
        (tmp_path / "round_00.json").write_text("{}")    # a round was judged, and it says nothing
        sim.R.wait_for_the_orchestrator(tmp_path, 0, at_most_s=0.3, look_s=0.05)
        assert "so the run goes on" in "".join(capsys.readouterr())
        assert time.monotonic() - began < 20

    @pytest.mark.parametrize("played, answered, left_at, waits", [
        (21, 21, 21, False),    # all rounds used up below the extension cap: the defaults, 21 and 24
        (3, 3, 3, False),       # the wall clock cap before round 3 could start
        (0, 0, 0, False),       # every reviewer failed in round 0: no round has a file
        (3, 2, 3, True),        # and the last round that WAS played has no word yet
    ])
    def test_a_round_that_never_came_to_its_file_is_not_waited_for(
            self, sim, tmp_path, capsys, played, answered, left_at, waits):
        """Seat `fable`, 2026-12-26. The round loop leaves its counter 1 past the last round
        played where it stops at its top, and the orchestrator is told of a round by its file
        alone. The close asked for a word on round 21 of a run that had played 0 to 20, each
        answered GO ON, and waited its whole limit: 70 minutes in a run."""
        (sim.own(tmp_path) / "run.pid").write_text(f"{os.getpid()} then")
        for n in range(played):
            (tmp_path / f"round_{n:02d}.json").write_text("{}")
        for n in range(answered):
            sim.add(tmp_path, "decisions", {"happened": f"New: round_{n:02d}.json.",
                                            "decision": "GO ON"})
        began = time.monotonic()
        sim.R.wait_for_the_orchestrator(tmp_path, left_at, at_most_s=0.6, look_s=0.05)
        said = "".join(capsys.readouterr())
        assert ("so the run goes on" in said) is waits, said
        assert (time.monotonic() - began >= 0.6) is waits
        if waits:
            assert f"word on round {played - 1}," in said, said
'''
if "test_a_round_that_never_came_to_its_file_is_not_waited_for" not in s:
    assert s.count(old) == 1, s.count(old)
    test.write_text(s.replace(old, new), encoding="utf-8"); print("test: added")
else:
    print("test: already there")
