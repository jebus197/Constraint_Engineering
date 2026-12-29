"""DeepSeek's stored answers of the paid runs since exp43: how many hold nothing but the form of the repair question (name,
severity, sentence, test). Until 28 December 2026 the answer to that question took the place of the review.
usage: repaired_answers.py"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT)]
import registers  # noqa: E402

rows = collections.defaultdict(collections.Counter)
for path in map(Path, registers.answers()):
    if not re.match(r"exp(4[3-9]|5[0-9])_", path.parent.name) or "_deepseek_" not in path.name.lower():
        continue
    answer = json.loads(path.read_text(errors="replace"))
    text = answer.get("response") or answer.get("text") or answer.get("raw") or ""
    n, row = len(re.findall(r"(?m)^\W*FINDING_ID", text)), rows[path.parent.name[:30]]
    if not n:
        row["answers without a finding"] += 1
        continue
    has = {f: bool(re.search(rf"(?m)^\W*{f}\b", text)) for f in ("FIX", "FOLLOW", "FLAW_CLASS", "FALSIFIER")}
    lost = has["FALSIFIER"] and not (has["FIX"] or has["FOLLOW"] or has["FLAW_CLASS"])
    row.update({"answers with findings": 1, "nothing but the repair's form": lost, "findings": n, "findings in that form": n * lost})
for run, row in sorted(rows.items()):
    print(run, dict(row))
print("ALL", dict(sum(rows.values(), collections.Counter())))
