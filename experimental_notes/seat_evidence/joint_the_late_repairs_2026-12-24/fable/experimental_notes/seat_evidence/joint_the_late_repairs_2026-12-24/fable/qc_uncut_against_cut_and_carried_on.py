# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9bcaa449f4e76d13d8511f73926199c061d17c1ccdfef0793f80c1120713d1c2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: is a run cut off in its close and carried on the SAME run as the one never cut?

usage: python3 -B qc_uncut_against_cut_and_carried_on.py <REPO> <folder with the played runs>

Uses the test module's own `_differs` and `_CLOCK` (taken out by `ast`, not retyped), and reads
the records as the fixture's `record` does: the run's own folder name replaced by <RUN>, and
`merkle_chain` left out (each answer is sealed with its own time), as
test_a_run_cut_off_after_its_sweep_is_closed_the_same does.
"""
import ast
import json
import pathlib
import re
import sys

REPO, RUNS = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
src = (REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py").read_text()
tree = ast.parse(src)
ns = {"re": re}
for node in tree.body:
    if (isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "_CLOCK") or (
            isinstance(node, ast.FunctionDef) and node.name == "_differs"):
        exec(compile(ast.Module([node], []), "from the test", "exec"), ns)
_differs = ns["_differs"]


def record(name, file):
    text = (RUNS / name / file).read_text().replace(str(RUNS / name), "<RUN>")
    # the sibling folders (<RUN>_memory.json, <RUN>_home ...) carry the run's name too
    return json.loads(text)


PAIRS = [("conv_uncut", "closed", "converged: never cut / cut where the close begins"),
         ("closed", "swept", "converged: cut where the close begins / cut after the sweep (the test's pair)"),
         ("conv_uncut", "swept", "converged: never cut / cut twice"),
         ("halted_uncut", "halted", "halted by the alarm: never cut / cut where the close begins"),
         ("whole", "rounds_cut", "out of rounds: never cut / cut where the close begins"),
         ("clocked", "clocked_cut", "stopped by the clock: never cut / cut where the close begins"),
         ("clocked_cut", "clocked_on", "stopped by the clock: cut in the close / closed, then carried on"),
         ("whole", "clocked_on", "3 rounds straight through / clock stop after round 0, carried on"),
         ("whole", "paused", "3 rounds straight through / paused in round 1, carried on"),
         ("whole", "carried", "3 rounds straight through / stopped 4 times (the test's pair)")]
ALLOWED = {"carried_on_at", "hil_paused_at"}
out = {}
for a, b, what in PAIRS:
    print(f"== {what}  [{a} against {b}]")
    for file in ("played_report.json", "runner_state.json", "completion_signal.json"):
        x, y = record(a, file), record(b, file)
        for r in (x, y):
            r.pop("merkle_chain", None)
        d = _differs(x, y)
        rest = [s for s in d if not any(s.startswith(f"/{k}") for k in ALLOWED)]
        out[f"{a}|{b}|{file}"] = d
        print(f"   {file:24s} {len(d):3d} difference(s), {len(rest)} besides carried_on_at and hil_paused_at")
        for s in d[:6]:
            print(f"        {s[:230]}")
        if len(d) > 6:
            print(f"        ... and {len(d) - 6} more")
pathlib.Path(__file__).with_name("qc_uncut_against_cut_and_carried_on.json").write_text(
    json.dumps(out, indent=1))
