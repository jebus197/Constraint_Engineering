#!/usr/bin/env python3
"""HIS QUESTION: which experiment have we run several times because it was short?

HYPOTHESIS: it is Experiment 45 on target `bench/dm/_memory.py`, re-run as the
standard short arm, converging at round 3 every time.

FALSIFIED BY: another target appearing in more archived runs, or _memory.py runs
NOT clustering at round 3.
"""
from __future__ import annotations
import collections, pathlib, re, sys

for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c/"_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
try:
    from _cli_help import answer_help
    answer_help(__doc__, __file__)
except ImportError:
    pass

ROOT = pathlib.Path(__file__).resolve().parents[1]
if not (ROOT/"bench").is_dir():
    ROOT = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
L = ROOT/"bench/logs"

#: count run directories whose own files NAME a dm/ target. Read, do not assume
#: a metadata filename -- checkpoint.json carries no target field, which is how
#: my first 2 attempts at this returned 0.
TGT = re.compile(r"bench/dm/(_[a-z0-9_]+)\.py")
per_target = collections.Counter()
dirs_per_target = collections.defaultdict(set)
for d in sorted(p for p in L.iterdir() if p.is_dir()):
    hits = set()
    for f in list(d.glob("*.json"))[:40] + list(d.glob("*.md"))[:10]:
        try: s = f.read_text(errors="replace")
        except Exception: continue
        hits |= set(TGT.findall(s))
    for h in hits:
        per_target[h] += 1
        dirs_per_target[h].add(d.name)

print(f"run directories scanned: {sum(1 for p in L.iterdir() if p.is_dir())}")
print()
print("RUN DIRECTORIES NAMING EACH bench/dm/ TARGET:")
for t, n in per_target.most_common(10):
    print(f"  {n:4d}  bench/dm/{t}.py")
print()
top = per_target.most_common(1)
if top:
    t, n = top[0]
    print(f"MOST RE-RUN dm TARGET: bench/dm/{t}.py in {n} run directories")
    ex = sorted(dirs_per_target[t])
    print(f"  examples: {', '.join(ex[:6])}")
    tot = sum(1 for p in L.iterdir() if p.is_dir())
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import beta as sbeta
    lw,hw = proportion_confint(n, tot, 0.05, 'wilson')
    lc,hc = proportion_confint(n, tot, 0.05, 'beta')
    ls = 0.0 if n==0 else float(sbeta.ppf(0.025,n,tot-n+1))
    hs = 1.0 if n==tot else float(sbeta.ppf(0.975,n+1,tot-n))
    print(f"  share of all archived runs: {n} of {tot} = {n/tot:.6f}")
    print(f"    Wilson [{lw:.6f}, {hw:.6f}]  Clopper-Pearson [{lc:.6f}, {hc:.6f}] "
          f"(2 routes agree {max(abs(lc-ls),abs(hc-hs)):.2e})")
    f = ROOT/f"bench/dm/{t}.py"
    if f.is_file():
        print(f"  the file itself: {len(f.read_text().splitlines())} lines, "
              f"{f.stat().st_size} bytes")
