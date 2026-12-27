"""Which findings of the archive write a comparison of 2 numbers out, and what the check made of them.

`old` is the reading of bench/immune_agents.py:_verify_z3 until 2026-12-26: the first 2 numbers of
the text, wherever they stand, compared by any sign that occurs in it. `new` is the function in
force, taken from the program itself. Reads the archived registers; runs no model.
"""
import collections
import json
import os
import pathlib
import re
import sys
import tempfile

P = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())   # not into the tracked log
sys.path.insert(0, str(P))
sys.dont_write_bytecode = True
from bench.immune_agents import _NUMBER, _stated_comparison as new  # noqa: E402


def old(claim):
    n = re.findall(_NUMBER, claim)
    if len(n) >= 2 and (">=" in claim or "greater than or equal" in claim.lower()):
        return float(n[0]), ">=", float(n[1])
    if len(n) >= 2 and ("<=" in claim or "less than or equal" in claim.lower()):
        return float(n[0]), "<=", float(n[1])
    return None


def verdict(reading, claim):
    """What the check would say of a text: holds, does not hold, or nothing."""
    found = None if re.search(r"if\s+(.+?)\s+then\s+(.+)", claim, re.I) else reading(claim)
    if found is None:
        return "nothing"
    a, sign, b = found
    return "holds" if (a >= b if sign == ">=" else a <= b) else "does not hold"


if __name__ == "__main__":
    seen, table = set(), collections.Counter()
    for f in sorted({f.resolve() for f in (P / "bench/logs").glob("*/*_report.json")}):
        try:
            entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
        except (ValueError, KeyError, TypeError):
            continue
        for cid, e in entries.items() if isinstance(entries, dict) else ():
            text = e.get("description") if isinstance(e, dict) else None
            if not isinstance(text, str) or text in seen:
                continue
            seen.add(text)
            was, now = verdict(old, text), verdict(new, text)
            table[was, now] += 1
            if now != "nothing":
                print(f"{f.parent.name[:44]} {cid}: {now}, {new(text)}")
    print(f"{len(seen)} different texts; (old, new):")
    for (was, now), n in table.most_common():
        print(f"  {was:14} -> {now:14} {n}")
