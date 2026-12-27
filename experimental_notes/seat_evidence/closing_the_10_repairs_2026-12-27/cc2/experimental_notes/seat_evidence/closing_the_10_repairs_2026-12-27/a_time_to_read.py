# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 25b9a46c33b486608de45a735565c95a1d15de71166379f0eaa9616c10a20f61
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: seconds the reader needs for replies that are long in the ways its new steps scan:
blocks that never close, many JSON openings in a reply cut off, many names behind words.
Prints the time of each; a reply of a paid model is at most some 100 KB."""
import contextlib, io, json, os, pathlib, sys, time
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
from bench.runner_core import parse_findings  # noqa: E402
row = {"FINDING_ID": "F001", "SEVERITY": 0.5, "DESCRIPTION": "x", "STEPS": [{"n": 1}, {"n": 2}],
       "FIX": "<<<< SEARCH m.py\na\n====\nb\n>>>> REPLACE"}
cut = json.dumps([dict(row, FINDING_ID=f"F{i:03d}") for i in range(400)], indent=2)
replies = {
    "2,000 blocks that never close (120 KB)": "FINDING_ID: F001\nSEVERITY: 0.5\nFIX:\n" + "<<<< SEARCH m.py\nx = 1 ** 2\n" * 2000,
    "400 JSON findings cut off at the end": cut[: len(cut) - 50],
    "3,000 names behind words": "".join(f"see FINDING_ID: F{i % 900 + 1:03d} here\n" for i in range(3000)),
}
for label, reply in replies.items():
    t0 = time.perf_counter()
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        n = len(parse_findings("S", 0, reply))
    print(f"{label}: {len(reply)/1000:.0f} KB, {n} stored, {time.perf_counter() - t0:.2f} s")
