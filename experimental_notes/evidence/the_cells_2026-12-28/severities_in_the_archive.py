"""Every stored answer once: how many findings state no severity, and which severities would count otherwise if the run had
had the scale of engineering (`count_severities_by`). It takes about 2 minutes. usage: severities_in_the_archive.py"""
import collections
import contextlib
import functools
import io
import json
import multiprocessing
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT), str(ROOT / "bench")]
NONE = 0.123456789


def part(paths):
    from bench import runner_core
    from bench.ordinal_gate import counted_severity
    ways = ({"unstated": NONE}, {"counts_as": functools.partial(counted_severity, domain="engineering"), "unstated": NONE})
    rows = []
    for path in paths:
        answer = json.loads(Path(path).read_text(errors="replace"))
        text, who = answer.get("response") or "", answer.get("model_label") or "a reviewer"
        read = []
        for way in ways:
            runner_core.count_severities_by(**way)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                read.append([(f.finding_id, f.severity) for f in runner_core.parse_findings(who, 1, text)] if text else [])
        rows.append((Path(path).parent.name, *read))
    return rows


if __name__ == "__main__":
    os.chdir(ROOT)
    import registers
    paths = [str(p) for p in registers.answers()]
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        rows = [r for rows in pool.map(part, [paths[i::40] for i in range(40)], chunksize=1) for r in rows]
    late = [r for r in rows if (d := re.search(r"_(2026\d{4})T", r[0])) and d[1] >= "20260701"]
    for when, some in (("the whole archive", rows), ("runs since July 2026", late)):
        filed = [(f, s) for _, plain, _ in some for f, s in plain]
        whole = [s for f, s in filed if not f.endswith("_UNSTRUCTURED")]
        print(f"{when}: {len(some)} answers, {len(whole)} findings, {sum(s == NONE for s in whole)} without a severity")
    print("lists of another length or order:", sum([f for f, _ in a] != [f for f, _ in b] for _, a, b in rows))
    moved = collections.Counter((round(a, 3), round(b, 3)) for _, x, y in rows for (_, a), (_, b) in zip(x, y)
                                if a != b and NONE not in (a, b))
    print("severities that count otherwise on the scale of engineering (as read before, on the scale):", moved.most_common())
    print("read only on the scale:", sum(a == NONE != b for _, x, y in rows for (_, a), (_, b) in zip(x, y)),
          "and only without one:", sum(b == NONE != a for _, x, y in rows for (_, a), (_, b) in zip(x, y)))
