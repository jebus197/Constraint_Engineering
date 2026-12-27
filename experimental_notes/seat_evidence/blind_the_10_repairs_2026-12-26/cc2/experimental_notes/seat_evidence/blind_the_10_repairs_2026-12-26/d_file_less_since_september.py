# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5247333a3c0252a1a9b052fe06cd2ade7c6803a9af60750f1cfcbb0b4aa4ddc6
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D, counted: replies with a repair block whose header names no file (bare `<<<< SEARCH`,
`<<<< OLD`, bare `<<<<`), split at 2026-09-01 by the run stamp. Each reply text once.
A reply counts as LOST when the real repair_of + parse_search_replace_blocks stores a 1st block
whose SEARCH text is not the text the reply wrote."""
import json, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from runner_core import repair_of, _REPAIR_BLOCK
from reference_runner_v3 import parse_search_replace_blocks
from statsmodels.stats.proportion import proportion_confint
HEAD = re.compile(r"(?m)^<{4,}[ \t]*(?:SEARCH|OLD)?[ \t]*$")
def stamp(name):
    m = re.search(r"(20\d{6})T", name)
    return m.group(1) if m else ""
seen = set(); c = collections.Counter()
for f in sorted((ROOT / "bench/logs").glob("*/r*_*.json")):
    try:
        d = json.loads(f.read_text(errors="replace"))
    except ValueError:
        continue
    t = (d.get("response") or d.get("text") or "") if isinstance(d, dict) else ""
    if not isinstance(t, str) or t in seen or not _REPAIR_BLOCK.search(t):
        continue
    seen.add(t)
    late = stamp(f.parent.name) >= "20260901"
    c["block", late] += 1
    m = HEAD.search(t)
    if not m:
        continue
    c["file-less", late] += 1
    first = re.search(r"(?ms)^<{4,}[^\n]*\n(.*?)\n={4,}", t[m.start():])
    blocks = parse_search_replace_blocks(repair_of(t[m.start():])[0])
    if not blocks or not first or blocks[0].search.strip() != first.group(1).strip():
        c["lost", late] += 1
for late in (False, True):
    n = c["block", late]
    for k in ("file-less", "lost"):
        lo, hi = proportion_confint(c[k, late], n, method="wilson") if n else (0, 0)
        print(f"{'since 2026-09-01' if late else 'before         '}: replies with a block {n}; "
              f"{k} {c[k, late]} = {c[k, late]/max(n,1):.4f}, Wilson [{lo:.4f}, {hi:.4f}]")
