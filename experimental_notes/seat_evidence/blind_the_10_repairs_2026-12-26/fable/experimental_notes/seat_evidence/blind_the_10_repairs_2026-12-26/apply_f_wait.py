# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9b935ec597b1a5322392ff5827ed93fd4d23fd77d556fd6c65aa6db0f5ec686b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies the repair of `wait_for_the_orchestrator` to bench/reference_runner_v3.py, and the
matching line to its test. Exact-match, once; a 2nd run changes nothing."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
f = ROOT / "bench/reference_runner_v3.py"
s = f.read_text(encoding="utf-8")
old = '''    limit is 2 turns of the orchestrator at their own limit of 30 minutes, and some room.
    """
    home, began, told = Path(folder) / "orchestrator", time.monotonic(), -1
    try:
        if (home / "run.pid").read_text(encoding="utf-8").split()[0] != str(os.getpid()):
            return
    except (OSError, IndexError):
        return
    while (waited := time.monotonic() - began) < at_most_s:
'''
new = '''    limit is 2 turns of the orchestrator at their own limit of 30 minutes, and some room.

    THE WORD WAITED FOR IS ON THE LAST ROUND THAT HAS ITS FILE (seat `fable`, 2026-12-26). The
    orchestrator is told of a round by its file `round_NN.json` and of nothing else. The round
    loop leaves `round_idx` 1 past the last round played where it stops at its top: all rounds
    used up while `extension_cap` is above `max_rounds` (the defaults, 21 and 24), and the wall
    clock cap. A round whose reviewers all failed has no file either. Asked for a word on such a
    round, the close waited its whole limit, 70 minutes, for something nobody could say.
    """
    home, began, told = Path(folder) / "orchestrator", time.monotonic(), -1
    try:
        if (home / "run.pid").read_text(encoding="utf-8").split()[0] != str(os.getpid()):
            return
    except (OSError, IndexError):
        return
    while round_idx >= 0 and not (Path(folder) / f"round_{round_idx:02d}.json").exists():
        round_idx -= 1
    if round_idx < 0:
        return                                  # no round was judged: there is nothing to speak on
    while (waited := time.monotonic() - began) < at_most_s:
'''
if new not in s:
    assert s.count(old) == 1, s.count(old)
    f.write_text(s.replace(old, new), encoding="utf-8")
    print("runner: repaired")
else:
    print("runner: already repaired")
