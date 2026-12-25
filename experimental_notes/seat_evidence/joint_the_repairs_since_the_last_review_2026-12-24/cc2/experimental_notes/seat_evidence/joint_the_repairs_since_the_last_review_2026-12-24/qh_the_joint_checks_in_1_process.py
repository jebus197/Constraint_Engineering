# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 42ac6de7f42cf9e5564ae77adf3d88408301e10f76185e875509808ad5fd8a6f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""H: the start runs each settings file's test_cmd ONCE before any repair and refuses (exit 2)
if it fails, so a joint command whose parts pass alone but not together would end B20 in
its first minute. pytest runs every named file in 1 process; so does this, calling the
tests' functions directly (no pytest), in the command's own order, in a copy made like
B20's. Prints FALSIFIED if any part fails when run after the others.

    python3 -B <this> COPY memory|runner_core
"""
import json, runpy, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
COPY = Path(sys.argv[1]).resolve(); which = sys.argv[2]
s = json.loads((REPO / f"experimental_notes/data/b20_settings_proposal_{which}_joint.json").read_text())
toks = s["test_cmd"].split()[3:]
desel = [toks[i + 1] for i, t in enumerate(toks) if t == "--deselect"]
parts = [t for i, t in enumerate(toks) if t.startswith("bench/tests/") and (i == 0 or toks[i - 1] != "--deselect")]
import os; os.chdir(COPY); sys.path[:0] = [str(COPY), str(COPY / "bench"), str(COPY / "bench/tests")]
bad, t0 = [], time.time()
for part in parts:
    path, _, cls = part.partition("::")
    extra = [cls + "."] if cls else []
    extra += ["!" + d.partition("::")[2] for d in desel if d.partition("::")[0] == path]
    sys.argv = [str(HERE / "call_test_functions.py"), path, *extra]
    import io, contextlib
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(str(HERE / "call_test_functions.py"), run_name="__main__")
    except BaseException as e:  # noqa: BLE001
        bad.append(f"{part}: {type(e).__name__}: {e}")
    last = buf.getvalue().strip().splitlines()[-1] if buf.getvalue().strip() else ""
    print(f"  {part} {' '.join(extra)} -> {last[last.find('{'):]}")
    if "'FAIL': 0" not in last:
        bad.append(part)
print(f"{which}: {len(parts)} parts in 1 process, {time.time() - t0:.1f} s")
print("FALSIFIED:" if bad else "NOT FALSIFIED: every part passes after the others", bad if bad else "")
