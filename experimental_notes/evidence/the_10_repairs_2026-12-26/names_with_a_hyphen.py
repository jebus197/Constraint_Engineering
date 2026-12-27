"""Whole findings that were dropped for the form of their name (found on 26 December 2026 while the tickets of this batch were written).

A reviewer may call its finding `D-F004`, `DS-R2-F002`, `F-CC1-001` or `IM_F001` in backticks. The reader wants 1 plain word and dropped such a
finding; only the log said so. Every stored answer is read by the present reader and by the same reader without its rule for such names
(`_plain_name`). Counted are findings that hold words.
Run from the project folder; 4 processes, about 1 minute. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.gettempdir())


def load(name):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile((ROOT / "bench/runner_core.py").read_text(), m.__file__, "exec"), m.__dict__)
    return m


BEFORE, NOW = load("reader_before"), load("reader_now")
BEFORE._plain_name = lambda fid: fid


def compared(path):
    """1 answer: (run, file, day, [names that came back], [findings that are gone])."""
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = d.get("response") or "", d.get("model_label") or "X"
    if not isinstance(reply, str):
        return None
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        b, n = ([(f.finding_id, f.description, f.proposed_fix, f.falsifier_code) for f in m.parse_findings(seat, 0, reply)] for m in (BEFORE, NOW))
    p = pathlib.Path(path)
    day = re.search(r"20\d{6}", p.name) or re.search(r"20\d{6}", p.parent.name)
    return (p.parent.name, p.name, day[0] if day else "", [x for x in n if x not in b and x[1].strip()], [x[0] for x in b if x not in n])


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        rows = [r for r in pool.imap_unordered(compared, answers(), chunksize=32) if r]
    hit = sorted(r for r in rows if r[3] or r[4])
    back = [(r[0], r[2], x) for r in hit for x in r[3]]
    print(f"{len(rows)} stored answers; findings that come back: {len(back)} in {sum(bool(r[3]) for r in hit)} answers of {len({r[0] for r in hit if r[3]})} runs,",
          f"{sum(day >= '20260901' for _, day, _ in back)} of them since September, {sum(bool(x[3]) for *_, x in back)} with a test of their own")
    print("gone:", dict(collections.Counter("the catch-all entry of an answer of which nothing could be read" if g.endswith("UNSTRUCTURED") else g for r in hit for g in r[4])))
    for r in hit:
        print(f"  {r[0][:46]:46s} {r[1][:26]:26s}", ", ".join(x[0] for x in r[3])[:120])
