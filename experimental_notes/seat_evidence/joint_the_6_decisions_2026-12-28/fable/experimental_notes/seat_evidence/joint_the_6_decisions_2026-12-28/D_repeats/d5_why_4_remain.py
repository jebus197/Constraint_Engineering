# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c2de6e769232133820c235946d9a534b68bd5457478ebbbe129c9502ee8e9eeb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: why does today's check still call some findings on another claim a repeat?
For every pair of findings of the 2 exams that accuse different claims and score at or above 0.50 today:
does the pair share the flaw class (bonus BETA * CLASS_BONUS = 0.06, `bench/dm/_similarity.py:37-38`)?
Run from the project: python3 -B <this file>
"""
import contextlib, io, itertools, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import d2_replay_on_the_archive as d2
from bench.dm import _similarity as backend

bonus = backend.BETA * backend.CLASS_BONUS
over = with_class = below_without = same_class_all = n_all = 0
for name in ("exp48_chemistry_exam_live", "exp49_engineering_exam_live"):
    run = next(p for p in sorted(d2.LOGS.glob(f"{name}_*")) if p.is_dir())
    everything = [f for _, fs in d2.rounds_of(run) for f in fs]
    for a, b in itertools.combinations(everything, 2):
        if d2.kind(a, b) != "another":
            continue
        n_all += 1
        same = a.flaw_class == b.flaw_class
        same_class_all += same
        s = d2.PRESENT(a, b)
        if s >= 0.5:
            over += 1
            with_class += same
            below_without += same and s - bonus < 0.5
print(f"pairs accusing another claim, both exams (complete list): {n_all}; with the same flaw class: {same_class_all}")
print(f"of these at or above 0.50 today: {over}; with the same flaw class: {with_class}; below 0.50 without the bonus of {bonus:.2f}: {below_without}")
