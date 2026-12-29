#!/usr/bin/env python3
"""Names of claims that reviewers write with another hyphen than the text does, and what that cost.

usage: python3 claim_names_with_another_hyphen.py [ROOT OF THE PROJECT, with its archive]

The names of the claims of a text look like CH-07. `finding_locations` in bench/convergence_location.py finds the place of a
finding by that name. A name with U+2011 for its hyphen names no place, and the live count of new places then takes the
finding's own words for a place of its own. Counted here: the stored answers that write such names; and, for each archived run
on a text that has a report, the new places of each round with the words as they were stored, and with the words as the reader
hands them over since 29 December 2026 (`_CLAIM_WITH_ANOTHER_HYPHEN` in bench/runner_core.py).
"""
import collections
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]).resolve()
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT), str(ROOT / "bench")]
import registers  # noqa: E402
from bench import reference_runner_v3 as R  # noqa: E402
from bench.convergence_location import finding_locations  # noqa: E402
from bench.runner_core import _CLAIM_WITH_ANOTHER_HYPHEN as ANOTHER  # noqa: E402

said, answers, by = 0, 0, collections.Counter()
for path in registers.answers():
    row = json.loads(Path(path).read_text(encoding="utf-8", errors="replace"))
    answers += 1
    words = row.get("response") or row.get("text") or row.get("raw") or ""
    if ANOTHER.search(words if isinstance(words, str) else json.dumps(words, ensure_ascii=False)):
        said += 1
        by[re.sub(r"_\d{8}T\d{6}Z.*", "", Path(path).parent.name) + " " + Path(path).parent.name[-16:-8],
           re.sub(r"^r\d+_|_\d{8}T.*", "", Path(path).name)] += 1
print(f"{answers} stored answers; {said} write the name of a claim with another hyphen:")
for (run, seat), n in sorted(by.items()):
    print(f"   {run}, {seat}: {n}")

for path, _report, entries in registers.registers():
    run = re.search(r"exp(?:48|49|53)_\w+?(?=_20\d{6}T)", str(path))
    if not run:
        continue
    plain = {k: {**e, "description": ANOTHER.sub(r"\1-", e.get("description") or "")} for k, e in entries.items()}
    names = frozenset(re.findall(r"\b[A-Z]{2}-\d{2}\b", " ".join(e["description"] for e in plain.values())))
    lost = [k for k, e in entries.items() if not finding_locations(e.get("description") or "", names) and finding_locations(plain[k]["description"], names)]
    last = max(e.get("open_since_round") or 0 for e in entries.values())
    count = [R._location_keyed_critical_series(SimpleNamespace(entries=which), last, names) for which in (entries, plain)]
    print(f"{run[0]}: {len(lost)} of {len(entries)} findings named no place for that alone; critical findings at new places in rounds 0 to {last}: "
          f"{count[0]} as stored, {count[1]} as read now")
