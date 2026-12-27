# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ea79ec2407433cfb135a7ed8c8615e1012bbd567b369c510f082ae657beda499
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question D(a): replies that write a bare `<<<< SEARCH` line (no file name), and what the real
`repair_of` makes of them. Corpus: every reply file r*_*.json under bench/logs (field `response`
or `text`), each reply text once. A merged block is one whose stored OLD text contains a marker
line, i.e. 2 blocks read as 1 with the 1st OLD line taken for the file name."""
import json, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from runner_core import repair_of, _REPAIR_BLOCK
from statsmodels.stats.proportion import proportion_confint
BARE = re.compile(r"(?m)^<{4,}\s*SEARCH\s*$")
seen, with_block, bare, merged, runs, newest = set(), 0, 0, 0, collections.Counter(), ""
for f in sorted((ROOT / "bench/logs").glob("*/r*_*.json")):
    try:
        d = json.loads(f.read_text(errors="replace"))
    except ValueError:
        continue
    t = d.get("response") or d.get("text") or d.get("raw_response") or "" if isinstance(d, dict) else ""
    if not isinstance(t, str) or "<<<<" not in t or t in seen:
        continue
    seen.add(t)
    if not _REPAIR_BLOCK.search(t):
        continue
    with_block += 1
    if BARE.search(t):
        bare += 1
        bad = [m for m in _REPAIR_BLOCK.finditer(t) if re.search(r"(?m)^(={4,}|>{4,}|<{4,})", m.group(2))]
        if bad:
            merged += 1; runs[f.parent.name] += 1; newest = max(newest, f.parent.name[-16:])
for k, label in ((bare, "write a bare <<<< SEARCH line"), (merged, "have 2 blocks merged into 1")):
    lo, hi = proportion_confint(k, with_block, method="wilson")
    print(f"replies with a block: {with_block}; {label}: {k} = {k/max(with_block,1):.4f}, Wilson [{lo:.4f}, {hi:.4f}]")
print("runs with a merged block:", len(runs)); [print("   ", r, n) for r, n in sorted(runs.items())]
if merged:
    print("FALSIFIED: a bare SEARCH line makes 2 blocks of a reply 1 block with a false file name")
