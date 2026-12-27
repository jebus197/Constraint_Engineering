# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1d08f8c40e4bbc0ae3123554365b5f3b73b83121770845954c6862036437780f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(b): every archived answer that holds field marks, parsed by `bench/runner_core.py` as it was
before the guard (the copy in the scratch folder) and as it stands. Counts the findings whose
stored repair differs, and the findings of 1 answer that are filed with the very same repair.
Each archived answer once. Nothing is written. Needs CDSFL_SHADOW_LOG_DIR."""
import collections
import contextlib
import io
import json
import os
import pathlib
import re
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
from registers import answers  # noqa: E402
import runner_core as now  # noqa: E402

before = types.ModuleType("runner_core_before")
before.__file__ = str(REPO / "bench/runner_core.py")
exec(compile((pathlib.Path(os.environ["CDSFL_SHADOW_LOG_DIR"]) / "runner_core.before.py").read_text(),
             before.__file__, "exec"), before.__dict__)
n = marked = findings = with_beside = 0
differ, same_in_1 = [], collections.Counter()
for path in answers():
    p = pathlib.Path(path)
    try:
        d = json.loads(p.read_text(errors="replace"))
    except (OSError, ValueError):
        continue
    reply = d.get("response")
    if not isinstance(reply, str):
        continue
    n += 1
    if "CDSFL_FIELD" not in reply:
        continue
    marked += 1
    seat = d.get("model_label") or "S"
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        a = {f.finding_id: f.proposed_fix or "" for f in before.parse_findings(seat, 1, reply)}
        b = {f.finding_id: f.proposed_fix or "" for f in now.parse_findings(seat, 1, reply)}
    findings += len(b)
    for fid in a.keys() | b.keys():
        if a.get(fid) != b.get(fid):
            differ.append((p.parent.name[:36], seat, fid, len(a.get(fid) or ""), len(b.get(fid) or "")))
    for name, got in (("before", a), ("now", b)):
        fixes = collections.Counter(v for v in got.values() if "<<<<" in v)
        same_in_1[name] += sum(c - 1 for c in fixes.values() if c > 1)
print(f"{n} stored answers, {marked} with field marks, {findings} findings read from them")
print(f"findings whose stored repair differs with the guard: {len(differ)}")
for row in differ[:20]:
    print("   ", row)
print("findings filed with the very same repair as another finding of their answer:", dict(same_in_1))
