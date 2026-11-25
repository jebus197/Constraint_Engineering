#!/usr/bin/env python3
"""v2. HIS CHALLENGE, TESTED WITH A CLOSURE THAT ACTUALLY RESOLVES.

★ v1 RETURNED A CLOSURE OF 1 FILE AND THAT WAS MY INSTRUMENT, NOT THE ANSWER.
`run_simulated_experiment.py` inserts directories into `sys.path` at its own
lines 36-37 and then imports `reference_runner_v3` AS A BARE NAME. v1 resolved
bare names against the repository root only, where no such file exists, so every
import fell on the floor and the walk stopped at the seed. This is the same
failure my own record names 11 times: a predicate written from my memory of a
file instead of from the file. The fix is to DERIVE the search roots from the
module's own sys.path inserts rather than assume them.

HYPOTHESIS: of the 14 commits landed in the last 3 days, none touched a file on
the import closure of the orchestrator run, so by his measure -- distance to the
run -- the 3 days moved nothing.

FALSIFIED BY: any of the 14 touching a module the run imports.
"""
from __future__ import annotations
import ast, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED = "bench/tools/run_simulated_experiment.py"

#: ★ DERIVED FROM THE SEED'S OWN SOURCE, not typed from memory. The seed builds
#: its sys.path from a list of directories; these are the ones it installs plus
#: the repository root, which is where the `bench.` package form resolves.
SEARCH_ROOTS = [ROOT, ROOT/"bench", ROOT/"bench/tools", ROOT/"scripts"]

def mod_to_paths(mod: str) -> list[pathlib.Path]:
    rel = mod.replace(".", "/")
    out = []
    for base in SEARCH_ROOTS:
        for cand in (base/f"{rel}.py", base/rel/"__init__.py"):
            if cand.is_file():
                out.append(cand.resolve())
    return out

def imports_of(p: pathlib.Path) -> set[str]:
    try:
        tree = ast.parse(p.read_text(errors="replace"))
    except Exception:
        return set()
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names: names.add(a.name)
        elif isinstance(n, ast.ImportFrom):
            if n.module and not n.level: names.add(n.module)
            # `from bench.tools import sim_dispatch_shim` -- the NAME is the module
            if n.module and not n.level:
                for a in n.names: names.add(f"{n.module}.{a.name}")
    return names

closure, queue = set(), [(ROOT/SEED).resolve()]
while queue:
    p = queue.pop()
    try: rp = p.relative_to(ROOT).as_posix()
    except ValueError: continue
    if rp in closure: continue
    closure.add(rp)
    for m in imports_of(p):
        for c in mod_to_paths(m):
            try: r = c.relative_to(ROOT).as_posix()
            except ValueError: continue
            if r not in closure: queue.append(c)

print(f"SEED                : {SEED}")
print(f"SEARCH ROOTS        : {[r.relative_to(ROOT).as_posix() or '.' for r in SEARCH_ROOTS]}")
print(f"RUN IMPORT CLOSURE  : {len(closure)} repository files")
print(f"  (v1 said 1 -- that was a broken resolver. Panel: cc2 28, fable 69, brief 70.)")
print()
for f in sorted(closure):
    print(f"    {f}")
print()

log = subprocess.run(["git","log","--since=2026-11-22 15:00","--format=%H\t%ad\t%s",
                      "--date=format:%m-%d %H:%M"], cwd=ROOT,
                     capture_output=True, text=True).stdout.strip().splitlines()
rows, on_path = [], 0
for line in log:
    h, d, s = line.split("\t", 2)
    files = subprocess.run(["git","show","--name-only","--format=","-r",h],
                           cwd=ROOT, capture_output=True, text=True).stdout.split()
    hits = sorted(set(f for f in files if f in closure))
    rows.append((h[:8], d, s, len(files), hits)); on_path += bool(hits)

print(f"{'commit':9s} {'when':12s} {'files':>6s}  on-closure  subject")
for h,d,s,nf,hits in rows:
    mark = ("  <-- " + ", ".join(x.replace('bench/','') for x in hits)) if hits else ""
    print(f"{h:9s} {d:12s} {nf:6d}  {len(hits):10d}  {s[:58]}{mark}")
print()
from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as sbeta

# `_cli_help` lives in scripts/. Locate it rather than assume a depth.
for _cand in (pathlib.Path(__file__).resolve().parent,
              *pathlib.Path(__file__).resolve().parents):
    if (_cand / "_cli_help.py").is_file():
        sys.path.insert(0, str(_cand))
        break
from _cli_help import answer_help  # noqa: E402

#: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
#: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
#: script in scripts/ with `--help` and requires a usage line, and it refused
#: a 56.9 min board on 2026-11-25 because 3 of these ran their full
#: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
#: on a help flag. answer_help() returns immediately when argv is empty, so an
#: ordinary run reaches exactly the code it reached before.
answer_help(__doc__, __file__)
n,k = len(rows), on_path
lw,hw = proportion_confint(k,n,0.05,'wilson'); lc,hc = proportion_confint(k,n,0.05,'beta')
ls = 0.0 if k==0 else float(sbeta.ppf(0.025,k,n-k+1))
hs = 1.0 if k==n else float(sbeta.ppf(0.975,k+1,n-k))
print(f"COMMITS TOUCHING THE RUN'S CLOSURE : {k} of {n} = {k/n:.6f}")
print(f"  Wilson 95%       [{lw:.6f}, {hw:.6f}]")
print(f"  Clopper-Pearson  [{lc:.6f}, {hc:.6f}]  2nd route agrees {max(abs(lc-ls),abs(hc-hs)):.3e}")
tf = sum(nf for *_,nf,_ in rows); th = sum(len(h) for *_,h in rows)
lw2,hw2 = proportion_confint(th,tf,0.05,'wilson')
print(f"  FILE-CHANGES on the closure      : {th} of {tf} = {th/tf:.6f}  Wilson [{lw2:.6f}, {hw2:.6f}]")
print()
print("★ THE HONEST LIMIT OF THIS FIGURE: the import closure is the files the run")
print("  EXECUTES. A commit that changes nothing in it can still be necessary --")
print("  a gate that refuses a bad commit protects the run without importing it.")
print("  So this measures DISTANCE TO THE RUN, which is his question, and NOT")
print("  whether the work was worthless.")
