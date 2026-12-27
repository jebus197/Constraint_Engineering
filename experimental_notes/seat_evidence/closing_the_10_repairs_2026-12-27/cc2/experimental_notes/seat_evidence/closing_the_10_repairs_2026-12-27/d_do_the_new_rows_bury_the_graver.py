# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2a88c4a9fd4234720caf8046fb86ae00dc47592c9668044f0591195179acbb7a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D: in every archived run (each once, registers.py) the list for a person as the tree
writes it, and how many rows that are NOT the new kind (`its test shows the fault, and no tool has
seen ...`) and are critical (severity >= 0.7) the new rows push below row 10. Run from the root."""
import contextlib, io, os, pathlib, sys
os.environ["CDSFL_SHADOW_LOG_DIR"] = "/tmp/opus_shadow"
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
from registers import registers  # noqa: E402
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from bench.reference_runner_v3 import findings_for_a_person  # noqa: E402
UNSEEN = "its test shows the fault, and no tool has seen that test fall silent"


class Reg:
    def __init__(self, entries):
        self.entries = entries


runs = with_new = pushed_runs = pushed = critical_old_total = 0
new_total = 0
for path, report, entries in registers():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        rows = findings_for_a_person(Reg(entries))
    runs += 1
    new = [r for r in rows if (r.get("message") or "").startswith(UNSEEN)]
    new_total += len(new)
    if not new:
        continue
    with_new += 1
    old = [r for r in rows if r not in new]
    crit = lambda r: (r.get("severity") or 0) >= 0.7  # noqa: E731
    critical_old_total += sum(map(crit, old))
    # the same list without the new rows: which critical old rows were in its first 10 and are not now
    before = set(r["finding"] for r in old[:10] if crit(r))
    after = set(r["finding"] for r in rows[:10] if crit(r))
    lost = before - after
    if lost:
        pushed_runs += 1
        pushed += len(lost)
print(f"runs: {runs}; runs with new rows: {with_new}; new rows: {new_total}")
print(f"critical rows of the older kind in those runs: {critical_old_total}; "
      f"pushed below row 10 by the new rows: {pushed} in {pushed_runs} runs")
