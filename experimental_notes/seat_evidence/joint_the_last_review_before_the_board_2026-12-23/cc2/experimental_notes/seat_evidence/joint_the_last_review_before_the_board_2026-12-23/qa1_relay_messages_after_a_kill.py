# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ac19e8a9d21f5f7a9eecf281eefc5602b8797eb6b0d224c06e9bd5a0dbf5eb90
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A1, relay topology: does a run killed after round K is judged lose round K's directed messages?

Drives the REAL InsectBrain in the order the runner calls it (reference_runner_v3.py:
persist at the end of the answers, extract_directed_messages later in the same round, the
brain checkpoint re-saved only at a pause or a halt). A new brain then loads the checkpoint,
as a carried-on run does. FALSIFIED is printed if the carried-on brain holds fewer messages
for round K+1's relay than the uninterrupted brain.
"""
import pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from insect_brain import InsectBrain                      # noqa: E402
from bench.dm._types import DynamicManagementConfig       # noqa: E402
import reference_runner_v3 as R                           # noqa: E402  (order of calls checked below)

src = (REPO / "bench/reference_runner_v3.py").read_text()
persist_at = src.index("brain.persist(round_idx, responses, findings")
extract_at = src.index("brain.extract_directed_messages(label, text, round_idx)")
state_at = src.index('"completed_round": round_idx,')
print(f"runner order: persist {src[:persist_at].count(chr(10))+1} < extract "
      f"{src[:extract_at].count(chr(10))+1} < runner_state {src[:state_at].count(chr(10))+1}")
assert persist_at < extract_at < state_at

d = pathlib.Path(tempfile.mkdtemp(prefix="relay_kill_"))
seats = ["CCX", "Codexy"]
def brain():
    b = InsectBrain(DynamicManagementConfig(), d, [])
    b.state.active_models = list(seats)
    return b

whole = brain()
for k in (0, 1):
    whole.persist(k, {s: "x" for s in seats}, [])
    whole.extract_directed_messages("CCX", f"@Codexy please re-read line {k}\n\n", k)
print("uninterrupted brain holds", len(whole.state.directed_messages), "message(s)")
# killed here: after round 1 was judged (runner_state.json written), during round 2's answers
carried = brain()
assert carried.load_checkpoint()
print("carried-on brain holds  ", len(carried.state.directed_messages), "message(s):",
      [m.round_idx for m in carried.state.directed_messages])
lost = len(whole.state.directed_messages) - len(carried.state.directed_messages)
print(("FALSIFIED: " if lost else "") + f"{lost} message(s) of the last judged round are lost")
