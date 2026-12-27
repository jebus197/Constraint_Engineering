# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e713297001dfda0c7f6290f8182c086fe7acbce9a9f289636b8b4502faeff42c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D: over the archived replies, how often a repair of several blocks names its file on some
blocks and not on others, and what the applier then reads. Counted over a complete list (every
r<round>_<reviewer>_<time>.json directly in a run folder of bench/logs).
Run: python3 <this file>"""
import json, os, re, sys, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
from runner_core import _REPAIR_BLOCK, _same_repair
n_files = n_repairs = n_multi = 0
mixed, bare_search, why_cut = [], [], collections.Counter()
for f in sorted((ROOT / "bench/logs").glob("*/r[0-9]*_*_*.json")):
    try:
        d = json.loads(f.read_text(errors="replace"))
    except Exception:
        continue
    text = d.get("response") if isinstance(d, dict) else None
    if not isinstance(text, str) or "<<<<" not in text:
        continue
    n_files += 1
    groups, end = [], 0
    for b in _REPAIR_BLOCK.finditer(text):
        between = text[end:b.start()]
        if groups and _same_repair(between):
            groups[-1].append(b)
        else:
            if groups:
                lines = [ln for ln in between.split("\n") if ln.strip(" \t\r`")]
                if len(lines) == 1:
                    why_cut[re.sub(r"[^A-Za-z#]+", " ", lines[0]).split()[0].upper()[:12] if re.sub(r"[^A-Za-z#]+", " ", lines[0]).split() else "?"] += 1
            groups.append([b])
        end = b.end()
    for g in groups:
        n_repairs += 1
        names = [(b.group(1) or "").strip() for b in g]
        if any(n == "SEARCH" for n in names):
            bare_search.append((f.parent.name, f.name, names))
        if len(g) > 1:
            n_multi += 1
            real = {n for n in names if n and n != "SEARCH"}
            if real and len(real) < len(set(names)) or (real and any(n in ("", "SEARCH") for n in names)):
                mixed.append((f.parent.name, f.name, names))
print(f"reply files with a block: {n_files}; repairs (runs of blocks): {n_repairs}; of several blocks: {n_multi}")
print(f"repairs with a block whose file reads as the word SEARCH: {len(bare_search)}")
print(f"repairs of several blocks that name the file on some and not on others: {len(mixed)}")
for row in mixed[:8]:
    print("   ", row)
print("a single line between 2 blocks that ended a repair, by its first word:", why_cut.most_common(14))
